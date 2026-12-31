#!/usr/bin/env python3
"""Routing analysis: memory-level weight by predicted-token class (from tools/hier_eval.py dumps).

Row t of a routing dump is the gate (or per-level attention mass, concat fusion) of every decoder
layer at the step that PREDICTS token t; the extra last row, when present, predicts <eot>.
Token classes: char_body, char_annotation, char_pagenum (characters inside the respective
regions), newline, page_open/page_close (ⓟ/Ⓟ), pagenum_open/close (ⓝ/Ⓝ), section_open/close
(ⓢ/Ⓢ), annotation_open/close (ⓐ/Ⓐ), body_open/close (ⓑ/Ⓑ), eot.

Output: <dump>/routing_by_class.json (mean, sd and n per class, per level, per layer and averaged
over layers) and routing_by_class.pdf/png.
"""
import argparse
import glob
import json
import os
import pickle
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPEN = {"ⓟ": "page", "ⓝ": "pagenum", "ⓢ": "section", "ⓐ": "annotation", "ⓑ": "body"}
CLOSE = {"Ⓟ": "page", "Ⓝ": "pagenum", "Ⓢ": "section", "Ⓐ": "annotation", "Ⓑ": "body"}


def classify(tokens, charset):
    out, stack = [], []
    for t in tokens:
        c = charset[t] if 0 <= t < len(charset) else None
        if c in OPEN:
            out.append(OPEN[c] + "_open"); stack.append(OPEN[c])
        elif c in CLOSE:
            out.append(CLOSE[c] + "_close")
            if CLOSE[c] in stack:
                while stack and stack.pop() != CLOSE[c]:
                    pass
        elif c == "\n":
            out.append("newline")
        else:
            inner = next((s for s in reversed(stack) if s in ("annotation", "body", "pagenum")), "other")
            out.append("char_" + inner)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump", help="tools/hier_eval.py output directory")
    a = ap.parse_args()
    charset = list(pickle.load(open(os.path.join(ROOT, "formatted", "READ_2016_page_sem_dan", "labels.pkl"), "rb"))["charset"])
    acc, levels = {}, None
    for f in sorted(glob.glob(os.path.join(a.dump, "routing", "*.npz"))):
        z = np.load(f)
        g, toks = z["gates"].astype(np.float32), list(z["tokens"])     # g: (steps, layers, L)
        levels = [str(x) for x in z["levels"]]
        cls = classify(toks, charset)
        if g.shape[0] == len(toks) + 1:
            cls = cls + ["eot"]
        for k, c in enumerate(cls[:g.shape[0]]):
            acc.setdefault(c, []).append(g[k])
    res = {"levels": levels, "classes": {}}
    for c, v in sorted(acc.items()):
        v = np.stack(v)                                             # (n, layers, L)
        res["classes"][c] = {"n": int(v.shape[0]),
                             "mean_over_layers": v.mean(axis=1).mean(axis=0).tolist(),
                             "sd_over_tokens": v.mean(axis=1).std(axis=0).tolist(),
                             "per_layer_mean": v.mean(axis=0).tolist()}
    json.dump(res, open(os.path.join(a.dump, "routing_by_class.json"), "w"), indent=1)
    for c, d in res["classes"].items():
        print("%-18s n=%7d  %s" % (c, d["n"], "  ".join("%s %.3f" % (l, m) for l, m in zip(levels, d["mean_over_layers"]))))
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        cl = [c for c in res["classes"] if res["classes"][c]["n"] >= 20]
        fig, ax = plt.subplots(figsize=(7, 0.32 * len(cl) + 1))
        left = np.zeros(len(cl))
        colors = {"local": "#4C72B0", "region": "#DD8452", "doc": "#55A868"}
        for i, l in enumerate(levels):
            w = np.array([res["classes"][c]["mean_over_layers"][i] for c in cl])
            ax.barh(cl, w, left=left, color=colors.get(l), label=l)
            left += w
        ax.set_xlabel("mean weight (averaged over layers)")
        ax.legend(loc="lower right", fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(a.dump, "routing_by_class.pdf"))
        fig.savefig(os.path.join(a.dump, "routing_by_class.png"), dpi=150)
    except Exception as e:  # pragma: no cover
        print("plot skipped:", e, file=sys.stderr)


if __name__ == "__main__":
    main()
