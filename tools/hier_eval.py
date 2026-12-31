#!/usr/bin/env python3
"""Evaluate a flat or hierarchical HAND training checkpoint on single/double/triple pages.

New in HAND-Hierarchical (author's own code, MIT). Metric code is the training harness's
MetricManager (CER, WER, LOER, mAP-CER with the READ post-processing), i.e. the definitions of
every HAND-Decoding number; per-document logic follows tools/multipage_eval.py of HAND-Decoding.

Protocol (fixed for every model, never tuned): greedy decoding, batch 1, cached visual K/V,
fp16 autocast unless --fp32, token budget 3000/6000/9000 per page count, line cap 1000,
per-line cap 150, 2 warm-up documents (decoded and discarded, then scored in order).

Per document it records: reference and decoded page count (number of opening page tokens),
stop reason, tokens, latency, peak memory, encoder positions per level, and -- for a
hierarchical model -- the gate (or attention mass) of every decoder layer at every step,
saved to <out>/routing/<level>_<name>.npz for the routing analysis.

Usage:
  CUDA_VISIBLE_DEVICES=0 python3 tools/hier_eval.py --run outputs/<run> --ckpt best \
      --split valid --levels page double_page triple_page --out experiments/results/<id>
"""
import argparse
import glob
import json
import os
import pickle
import signal
import subprocess
import sys
import time
import traceback

import numpy as np
import torch
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "release"))

from hand.basic.metric_manager import MetricManager, compute_global_mAP  # noqa: E402
from hand.models.baseline.dan_decoder import GlobalHTADecoder  # noqa: E402
from hand.models.baseline.fcn_encoder import FCN_Encoder  # noqa: E402
from hand.models.hierarchical import HierFCNEncoder, HierHTADecoder  # noqa: E402
from hand_release.inference import strip_layout  # noqa: E402
from hand.models.hierarchical.stopping import CompletionHead, coverage_features  # noqa: E402

LEVELS = {"page": ("READ_2016_page_sem_dan", 1, 3000),
          "double_page": ("READ_2016_double_page_sem_dan", 2, 6000),
          "triple_page": ("READ_2016_triple_page_sem_dan", 3, 9000),
          # 4-page stress set, never trained on (tools/build_quad_page_dataset.py)
          "quad_page": ("READ_2016_quad_page_sem_dan", 4, 12000),
          "quint_page": ("READ_2016_quint_page_sem_dan", 5, 15000)}
METRICS = ["cer", "wer", "time", "loer", "map_cer"]
LOER_TIMEOUT_S = 120


class _time_limit:
    def __init__(self, s):
        self.s = s

    def _h(self, *a):
        raise TimeoutError

    def __enter__(self):
        self.old = signal.signal(signal.SIGALRM, self._h)
        signal.alarm(self.s)

    def __exit__(self, *a):
        signal.alarm(0)
        signal.signal(signal.SIGALRM, self.old)


def model_params(args, vocab):
    p = {"input_channels": 3, "dropout": 0.5, "enc_dim": 256, "pe_h_max": 500, "pe_w_max": 1000,
         "l_max": 15000, "dec_num_layers": args.get("dec_layers", 8), "dec_num_heads": 4,
         "dec_res_dropout": 0.1, "dec_pred_dropout": 0.1, "dec_att_dropout": 0.1,
         "dec_dim_feedforward": 256, "attention_win": 100, "use_line_indices": False,
         "two_step_pos_enc_mode": "cat", "vocab_size": vocab,
         "additional_tokens": args.get("additional_tokens", 1), "device": "cpu",
         "dec_share_memory_kv": args.get("share_memory_kv", False),
         "hier_levels": args.get("hier_levels", ["local", "region", "doc"]),
         "hier_fusion": args.get("hier_fusion", "gate"),
         "hier_region_bias": args.get("hier_region_bias", 3.0),
         "hier_doc_pool": args.get("hier_doc_pool", 4), "hier_local_tap": 4,
         "hier_local_channels": 128, "hier_separate_kv": args.get("hier_separate_kv", False)}
    return p


def resolve_ckpt(run, which):
    if os.path.isfile(which):
        return which
    c = sorted(glob.glob(os.path.join(run, "checkpoints", "%s_*.pt" % which)))
    if not c:
        raise FileNotFoundError("no %s checkpoint in %s" % (which, run))
    return c[-1]


class Reader:
    def __init__(self, run, ckpt, device, amp, max_lines=1000, max_per_line=150, record_routing=True):
        rc = json.load(open(os.path.join(run, "run_command.json")))
        self.args = rc["args"]
        ck = torch.load(ckpt, map_location="cpu", weights_only=False)
        self.ckpt_meta = {"path": ckpt, "epoch": ck.get("epoch"), "step": ck.get("step"), "best": ck.get("best")}
        self.charset = list(ck["charset"])
        self.vocab = len(self.charset)
        p = model_params(self.args, self.vocab)
        p["device"] = device
        self.hier = self.args.get("arch", "flat") == "hier"
        self.encoder = (HierFCNEncoder if self.hier else FCN_Encoder)(p)
        self.decoder = (HierHTADecoder if self.hier else GlobalHTADecoder)(p)
        self.encoder.load_state_dict(ck["encoder_state_dict"], strict=True)
        self.decoder.load_state_dict(ck["decoder_state_dict"], strict=True)
        self.device = torch.device(device)
        self.encoder.to(self.device).eval()
        self.decoder.to(self.device).eval()
        self.decoder.features_updater.pe_2d.pe = self.decoder.features_updater.pe_2d.pe.to(self.device)
        self.decoder.pe_1d.pe = self.decoder.pe_1d.pe.to(self.device)
        params_txt = json.load(open(os.path.join(run, "results", "params.txt")))
        cfg = params_txt["dataset_params"]["config"]
        self.mean, self.std = np.array(cfg["mean"]), np.array(cfg["std"])
        self.tok_end, self.tok_start, self.tok_pad = self.vocab, self.vocab + 1, self.vocab + 2
        self.amp, self.max_lines, self.max_per_line = amp, max_lines, max_per_line
        self.nl = self.charset.index("\n")
        self.tok_page_open, self.tok_page_close = self.charset.index("ⓟ"), self.charset.index("Ⓟ")
        self.force_pages, self.forced = 0, 0
        self.completion = None
        self.record_routing = record_routing and self.hier
        if self.hier:
            self.decoder.att_decoder.record_routing = self.record_routing
        self.n_params = {"encoder": sum(x.numel() for x in self.encoder.parameters()),
                         "decoder": sum(x.numel() for x in self.decoder.parameters())}
        self.n_params["total"] = self.n_params["encoder"] + self.n_params["decoder"]

    def preprocess(self, path):
        img = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
        img = (img - self.mean) / self.std
        return torch.from_numpy(img).permute(2, 0, 1).unsqueeze(0).float().to(self.device)

    @torch.no_grad()
    def read(self, path, budget):
        x = self.preprocess(path)
        h_img, w_img = x.shape[-2:]
        reduced = [[int(np.ceil(h_img / 32)), int(np.ceil(w_img / 8))]]
        ctx = torch.autocast(device_type="cuda", dtype=torch.float16) if (self.amp and self.device.type == "cuda") \
            else torch.autocast(device_type="cpu", enabled=False)
        dec = self.decoder
        routing, passes = [], 0
        with ctx:
            feats = self.encoder(x)
            fsize = feats.size()
            if self.hier:
                dec.set_memories(feats, self.encoder.taps, reduced)
            pf = dec.features_updater.get_pos_features(feats)
            pf = torch.flatten(pf, start_dim=2, end_dim=3).permute(2, 0, 1)
            dec.reset_mem_kv_cache()
            seq = [self.tok_start]
            ids, conf, cache = [], [], None
            cov = None
            if self.completion is not None:
                mem = torch.flatten(feats[0].float(), 1).t()
                hw = feats.shape[2:]
            self.head_decisions = []
            line_count = char_in_line = 0
            stop = "token_budget"
            for _ in range(budget):
                toks = torch.tensor([seq], dtype=torch.long, device=self.device)
                plen = torch.tensor([len(seq)], dtype=torch.int, device=self.device)
                out, pred, cache, w = dec(pf, pf, toks, reduced, plen, fsize, start=0, cache=cache, num_pred=1,
                                          padding_value=self.tok_pad, use_mem_cache=True)
                passes += 1
                t = int(torch.argmax(pred[0, :, -1]))
                if self.completion is not None:
                    wl = w[0].reshape(-1).float()
                    cov = wl if cov is None else cov + wl
                    if seq[-1] == self.tok_page_close:
                        # the head owns the decision taken right after a page close
                        f = coverage_features(cov, mem, hw).unsqueeze(0)
                        p_done = float(torch.sigmoid(self.completion(f, out[-1, :, :].float())))
                        self.head_decisions.append(p_done)
                        t = self.tok_end if p_done > 0.5 else self.tok_page_open
                if t != self.tok_end:
                    conf.append(float(torch.softmax(pred[0, :, -1].float(), dim=0)[t]))
                if self.record_routing:
                    r = dec.att_decoder.routing()          # (layers, 1, 1, L)
                    routing.append(r[:, -1, 0].float().cpu().numpy())
                if t == self.tok_end:
                    if self.force_pages and sum(1 for i in ids if i == self.tok_page_close) < self.force_pages:
                        # diagnostic only: refuse <eot> and open a new page instead
                        t = self.tok_page_open
                        self.forced += 1
                        conf.append(0.0)
                    else:
                        stop = "end_token"
                        break
                ids.append(t)
                seq.append(t)
                if t == self.nl:
                    line_count += 1
                    char_in_line = 0
                else:
                    char_in_line += 1
                if line_count >= self.max_lines:
                    stop = "line_cap"
                    break
                if char_in_line >= self.max_per_line:
                    stop = "per_line_cap"
                    break
        raw = "".join(self.charset[i] for i in ids if 0 <= i < self.vocab)
        grid = {"region": int(fsize[2] * fsize[3])}
        if self.hier:
            for k, (m, _) in dec._extra.items():
                grid[k] = int(m.size(0))
        conf = [c for i, c in zip(ids, conf) if 0 <= i < self.vocab]
        return raw, ids, conf, stop, passes, grid, (np.stack(routing) if routing else None)


def load_split(level, split):
    d = os.path.join(ROOT, "formatted", LEVELS[level][0])
    lab = pickle.load(open(os.path.join(d, "labels.pkl"), "rb"))["ground_truth"][split]
    names = sorted(lab, key=lambda n: int(n.split("_")[1].split(".")[0]))
    return d, names, lab


def evaluate_level(r, level, split, out_dir, warmup, limit):
    d, names, gts = load_split(level, split)
    if limit:
        names = names[:limit]
    n_ref_pages, budget = LEVELS[level][1], LEVELS[level][2]
    mm = MetricManager(METRICS, "READ_2016-%s" % split)
    rows = []
    os.makedirs(os.path.join(out_dir, "pred"), exist_ok=True)
    if r.record_routing:
        os.makedirs(os.path.join(out_dir, "routing"), exist_ok=True)
    order = [("warm", n) for n in names[:warmup]] + [("score", n) for n in names]
    for kind, name in order:
        path = os.path.join(d, split, name)
        gt = gts[name]["text"]
        if r.device.type == "cuda":
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        t0 = time.perf_counter()
        err = None
        try:
            raw, ids, conf, stop, passes, grid, routing = r.read(path, budget)
        except Exception:
            err = traceback.format_exc()[-2000:]
            raw, ids, conf, stop, passes, grid, routing = "", [], [], "exception", 0, {}, None
        if r.device.type == "cuda":
            torch.cuda.synchronize()
        dt = time.perf_counter() - t0
        peak = torch.cuda.max_memory_allocated() / 2 ** 20 if r.device.type == "cuda" else float("nan")
        if kind == "warm":
            continue
        vals = {"nb_samples": 1, "str_y": [gt], "str_x": [raw], "confidence_score": [conf], "time": dt,
                "names": ["READ_2016_" + name]}
        m = mm.compute_metrics(vals, [x for x in METRICS if x != "loer"])
        loer_to = False
        try:
            with _time_limit(LOER_TIMEOUT_S):
                ml = mm.compute_metrics(vals, ["loer"])
            m.update({k: ml[k] for k in ("edit_graph", "nb_nodes_and_edges", "nb_pp_op_layout", "nb_gt_layout_token") if k in ml})
        except TimeoutError:
            loer_to = True
        mm.update_metrics({k: v for k, v in m.items() if not (loer_to and k in ("edit_graph", "nb_nodes_and_edges"))})
        row = {"name": name, "level": level, "ref_pages": n_ref_pages, "pred_pages": raw.count("ⓟ"),
               "pred_page_close": raw.count("Ⓟ"), "stop_reason": stop, "tokens": len(ids), "passes": passes,
               "latency_s": dt, "peak_mem_MiB": peak, "grid": grid, "error": err,
               "gt_chars": len(strip_layout(gt)), "pred_chars": len(strip_layout(raw)),
               "edit_chars": int(m["edit_chars"][0]), "nb_chars": int(m["nb_chars"][0]),
               "edit_words": int(m["edit_words"][0]), "nb_words": int(m["nb_words"][0]),
               "loer": None if loer_to else (float(m["edit_graph"][0]) / float(m["nb_nodes_and_edges"][0])
                                             if m["nb_nodes_and_edges"][0] else None),
               "loer_timeout": loer_to, "map_cer": float(compute_global_mAP([m["map_cer"][0]]))}
        row["cer"] = row["edit_chars"] / max(1, row["nb_chars"])
        rows.append(row)
        with open(os.path.join(out_dir, "pred", "%s_%s.txt" % (level, os.path.splitext(name)[0])), "w", encoding="utf-8") as f:
            f.write(raw)
        if routing is not None:
            np.savez_compressed(os.path.join(out_dir, "routing", "%s_%s.npz" % (level, os.path.splitext(name)[0])),
                                gates=routing.astype(np.float16), tokens=np.array(ids, dtype=np.int16),
                                levels=np.array(r.decoder.levels))
        print("  %-12s %-14s CER %.4f pages %d/%d %-12s tok %5d %.2fs %6.0fMiB" % (
            level, name, row["cer"], row["pred_pages"], n_ref_pages, stop, row["tokens"], dt, peak), flush=True)
    dsp = mm.get_display_values(output=True)
    agg = {"n": len(rows), "cer": float(dsp["cer"]), "wer": float(dsp["wer"]),
           "loer": float(dsp["loer"]) if "loer" in dsp else None,
           "map_cer": float(dsp["map_cer"]) if "map_cer" in dsp else None,
           "edit_chars": sum(x["edit_chars"] for x in rows), "nb_chars": sum(x["nb_chars"] for x in rows),
           "edit_words": sum(x["edit_words"] for x in rows), "nb_words": sum(x["nb_words"] for x in rows),
           "page_count_acc": float(np.mean([x["pred_pages"] == n_ref_pages for x in rows])),
           "under_gen": int(sum(x["pred_pages"] < n_ref_pages for x in rows)),
           "over_gen": int(sum(x["pred_pages"] > n_ref_pages for x in rows)),
           "pred_pages_hist": {str(k): int(sum(x["pred_pages"] == k for x in rows)) for k in sorted(set(x["pred_pages"] for x in rows))},
           "stop_reasons": {k: int(sum(x["stop_reason"] == k for x in rows)) for k in sorted(set(x["stop_reason"] for x in rows))},
           "len_ratio_mean": float(np.mean([x["pred_chars"] / max(1, x["gt_chars"]) for x in rows])),
           "tokens_mean": float(np.mean([x["tokens"] for x in rows])),
           "latency_s_mean": float(np.mean([x["latency_s"] for x in rows])),
           "latency_s_median": float(np.median([x["latency_s"] for x in rows])),
           "peak_mem_MiB_max": float(np.max([x["peak_mem_MiB"] for x in rows])),
           "loer_timeouts": int(sum(x["loer_timeout"] for x in rows)),
           "errors": int(sum(1 for x in rows if x["error"]))}
    return agg, rows


def gpu_snapshot():
    try:
        return subprocess.check_output(["nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used",
                                        "--format=csv,noheader"]).decode().strip().splitlines()
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--ckpt", default="best", help="best | last | path")
    ap.add_argument("--split", default="valid", choices=["valid", "test"])
    ap.add_argument("--levels", nargs="+", default=["page", "double_page", "triple_page"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--fp32", action="store_true")
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--no-routing", action="store_true")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--completion-head", default=None, help="tools/train_completion_head.py output (.pt)")
    ap.add_argument("--force-pages", type=int, default=0,
                    help="DIAGNOSTIC: refuse <eot> until this many pages are closed (opens a page instead)")
    ap.add_argument("--drop-level", default=None,
                    help="intervention: give this memory level zero gate weight at every step "
                         "(gate fusion; the remaining levels are renormalised)")
    ap.add_argument("--i-am-final-test", action="store_true",
                    help="required with --split test: the test split is opened only for frozen models")
    a = ap.parse_args()
    if a.split == "test" and not a.i_am_final_test:
        sys.exit("refusing to evaluate test without --i-am-final-test (test-set discipline)")
    if os.path.exists(os.path.join(a.out, "summary.json")):
        sys.exit("refusing to overwrite %s" % a.out)
    os.makedirs(a.out, exist_ok=True)
    ckpt = resolve_ckpt(a.run, a.ckpt)
    r = Reader(a.run, ckpt, a.device, amp=not a.fp32, record_routing=not a.no_routing)
    r.force_pages = a.force_pages
    if a.completion_head:
        ch = torch.load(a.completion_head, map_location="cpu", weights_only=False)
        r.completion = CompletionHead(use_state=ch["variant"] == "full",
                                      inputs={"cov_u": "u", "cov_stats": "stats"}.get(ch["variant"], "all"))
        r.completion.load_state_dict(ch["state_dict"])
        r.completion.to(r.device).eval()
    if a.drop_level:
        lv = r.decoder.levels.index(a.drop_level)
        for layer in r.decoder.att_decoder.decoder_layers:
            layer.att_gate.bias.data[lv] = -1e4      # softmax weight exp(-1e4) = 0
    import hashlib
    sha = hashlib.sha256(open(ckpt, "rb").read()).hexdigest()
    summary = {"run": a.run, "ckpt": r.ckpt_meta, "ckpt_sha256": sha, "split": a.split, "amp": not a.fp32,
               "n_params": r.n_params, "arch": r.args.get("arch", "flat"), "args": r.args,
               "intervention": {"drop_level": a.drop_level, "force_pages": a.force_pages, "completion_head": a.completion_head}, "protocol": "greedy, batch 1, cached K/V, budget 3000/6000/9000, line cap 1000, per-line 150",
               "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "gpu_start": gpu_snapshot(), "device": torch.cuda.get_device_name(0) if a.device == "cuda" else "cpu",
               "levels": {}}
    all_rows = []
    for lv in a.levels:
        print("== %s (%s)" % (lv, a.split), flush=True)
        agg, rows = evaluate_level(r, lv, a.split, a.out, a.warmup, a.limit)
        summary["levels"][lv] = agg
        all_rows += rows
        print("   %s" % json.dumps({k: agg[k] for k in ("cer", "wer", "loer", "map_cer", "page_count_acc", "pred_pages_hist", "latency_s_mean")}), flush=True)
    # page-count confusion over all levels
    conf = {}
    for x in all_rows:
        conf.setdefault(str(x["ref_pages"]), {}).setdefault(str(x["pred_pages"]), 0)
        conf[str(x["ref_pages"])][str(x["pred_pages"])] += 1
    summary["page_count_confusion"] = conf
    summary["page_count_acc_all"] = float(np.mean([x["pred_pages"] == x["ref_pages"] for x in all_rows]))
    tot_e, tot_n = sum(x["edit_chars"] for x in all_rows), sum(x["nb_chars"] for x in all_rows)
    summary["cer_all"] = tot_e / max(1, tot_n)
    summary["gpu_end"] = gpu_snapshot()
    summary["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    json.dump(all_rows, open(os.path.join(a.out, "per_doc.json"), "w"), indent=1)
    json.dump(summary, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    print("CER_ALL %.4f PAGECOUNT_ACC %.3f CONF %s" % (summary["cer_all"], summary["page_count_acc_all"], json.dumps(conf)), flush=True)


if __name__ == "__main__":
    main()
