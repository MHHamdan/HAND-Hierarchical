#!/usr/bin/env python3
"""Train the coverage-conditioned completion head on a FROZEN base model.

New in HAND-Hierarchical. For every training document the frozen model is run once with teacher
forcing; at each page close Ⓟ in the input the coverage features (stopping.coverage_features of
the accumulated last-layer cross-attention) and the decoder state are stored with the label
"this was the last page". The head is trained with BCE on the train split (real 1/2/3-page
documents of READ_2016_mixed_page_sem_dan); the epoch with the lowest VALID loss is kept.

  CUDA_VISIBLE_DEVICES=0 python3 tools/train_completion_head.py --run outputs/<base> \
      --variant cov|full --out outputs/<base>/completion_<variant>.pt
"""
import argparse
import json
import os
import pickle
import sys
import time

import numpy as np
import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from hier_eval import Reader, resolve_ckpt  # noqa: E402
from hand.models.hierarchical.stopping import CompletionHead, coverage_features  # noqa: E402

DATA = os.path.join(ROOT, "formatted", "READ_2016_mixed_page_sem_dan")


@torch.no_grad()
def features(r, path, text):
    x = r.preprocess(path)
    h_img, w_img = x.shape[-2:]
    reduced = [[int(np.ceil(h_img / 32)), int(np.ceil(w_img / 8))]]
    ids = [r.charset.index(c) for c in text]
    toks = torch.tensor([[r.tok_start] + ids], device=r.device)
    with torch.autocast(device_type="cuda", dtype=torch.float16):
        feats = r.encoder(x)
        if r.hier:
            r.decoder.set_memories(feats, r.encoder.taps, reduced)
        pf = torch.flatten(r.decoder.features_updater.get_pos_features(feats), 2, 3).permute(2, 0, 1)
        out, _, _, w = r.decoder(pf, pf, toks, reduced, [toks.size(1)], feats.size(), start=0,
                                 keep_all_weights=True, padding_value=r.tok_pad)
    att = w["mix"][-1][0].float()                       # (T, S) last layer
    cov = torch.cumsum(att, dim=0)
    mem = torch.flatten(feats[0].float(), 1).t()        # (S, C) raw, no position code
    hw = feats.shape[2:]
    close = [i for i, t in enumerate(toks[0].tolist()) if t == r.tok_page_close]
    rows = []
    for k, i in enumerate(close):
        rows.append((coverage_features(cov[i], mem, hw).cpu(), out[i, 0].float().cpu(), float(k == len(close) - 1)))
    return rows


def collect(r, split):
    gts = pickle.load(open(os.path.join(DATA, "labels.pkl"), "rb"))["ground_truth"][split]
    X, H, Y, P = [], [], [], []
    for n, g in gts.items():
        for f, h, y in features(r, os.path.join(DATA, split, n), g["text"]):
            X.append(f); H.append(h); Y.append(y); P.append(g["nb_pages"])
    return torch.stack(X), torch.stack(H), torch.tensor(Y), torch.tensor(P)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--ckpt", default="best")
    ap.add_argument("--variant", choices=["cov", "full", "cov_u", "cov_stats"], required=True)
    ap.add_argument("--epochs", type=int, default=300)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    torch.manual_seed(a.seed)
    ckpt = resolve_ckpt(a.run, a.ckpt)
    r = Reader(a.run, ckpt, "cuda", amp=True, record_routing=False)
    r.tok_page_close = r.charset.index("Ⓟ")
    t0 = time.time()
    cache = a.out + ".features.pt"
    if os.path.exists(cache):
        data = torch.load(cache)
    else:
        data = {s: collect(r, s) for s in ("train", "valid")}
        torch.save(data, cache)
    t_feat = time.time() - t0
    Xtr, Htr, Ytr, _ = data["train"]
    Xva, Hva, Yva, Pva = data["valid"]
    head = CompletionHead(use_state=a.variant == "full",
                          inputs={"cov_u": "u", "cov_stats": "stats"}.get(a.variant, "all"))
    opt = torch.optim.Adam(head.parameters(), lr=1e-3, weight_decay=1e-4)
    pos_w = torch.tensor((Ytr == 0).sum().item() / max(1, (Ytr == 1).sum().item()))
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pos_w)
    best, best_state, log = 1e9, None, []
    for ep in range(a.epochs):
        head.train()
        perm = torch.randperm(len(Ytr))
        for b in range(0, len(perm), 64):
            idx = perm[b:b + 64]
            loss = lossf(head(Xtr[idx], Htr[idx]), Ytr[idx])
            opt.zero_grad(); loss.backward(); opt.step()
        head.eval()
        with torch.no_grad():
            lv = lossf(head(Xva, Hva), Yva).item()
            acc = ((head(Xva, Hva) > 0).float() == Yva).float().mean().item()
        log.append({"epoch": ep, "valid_loss": lv, "valid_acc": acc})
        if lv < best:
            best, best_state = lv, {k: v.clone() for k, v in head.state_dict().items()}
            best_ep, best_acc = ep, acc
    head.load_state_dict(best_state)
    torch.save({"state_dict": best_state, "variant": a.variant, "base_ckpt": ckpt, "best_epoch": best_ep,
                "valid_loss": best, "valid_acc": best_acc, "n_train": len(Ytr), "n_valid": len(Yva),
                "n_params": sum(p.numel() for p in head.parameters())}, a.out)
    json.dump({"log": log, "best_epoch": best_ep, "valid_loss": best, "valid_acc": best_acc,
               "feature_seconds": t_feat, "n_train": len(Ytr), "pos_train": int(Ytr.sum())},
              open(a.out + ".json", "w"), indent=1)
    print("head %s: %d params, best epoch %d, valid BCE %.4f acc %.3f (n=%d page closes)" % (
        a.variant, sum(p.numel() for p in head.parameters()), best_ep, best, best_acc, len(Yva)))


if __name__ == "__main__":
    main()
