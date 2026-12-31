#!/usr/bin/env python3
"""Paired bootstrap of the CER difference between two tools/hier_eval.py result directories.

Documents are the resampling unit (10,000 resamples, seed 0). CER = sum(edits) / sum(chars) over
the resampled documents, the corpus definition used everywhere. Reports B - A in percentage
points with a 95 % percentile interval and the two-sided bootstrap p-value of "no difference".
  paired_bootstrap.py A_dir B_dir [--levels page double_page triple_page]
"""
import argparse
import json

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--levels", nargs="+", default=["page", "double_page", "triple_page"])
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    A = {(r["level"], r["name"]): r for r in json.load(open(a.a + "/per_doc.json"))}
    B = {(r["level"], r["name"]): r for r in json.load(open(a.b + "/per_doc.json"))}
    out = {}
    for group in [[l] for l in a.levels] + [a.levels]:
        keys = sorted(k for k in A if k in B and k[0] in group)
        ea = np.array([A[k]["edit_chars"] for k in keys], float)
        eb = np.array([B[k]["edit_chars"] for k in keys], float)
        n = np.array([A[k]["nb_chars"] for k in keys], float)
        assert np.array_equal(n, [B[k]["nb_chars"] for k in keys])
        rng = np.random.default_rng(0)
        idx = rng.integers(0, len(keys), size=(a.n, len(keys)))
        d = (eb[idx].sum(1) - ea[idx].sum(1)) / n[idx].sum(1) * 100
        obs = (eb.sum() - ea.sum()) / n.sum() * 100
        p = min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))
        name = "+".join(group)
        out[name] = {"n_docs": len(keys), "cer_a": ea.sum() / n.sum() * 100, "cer_b": eb.sum() / n.sum() * 100,
                     "diff_pp": obs, "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], "p": p}
        print("%-32s n=%3d  A %.3f  B %.3f  B-A %+.3f pp  95%% CI [%+.3f, %+.3f]  p=%.3f" % (
            name, len(keys), out[name]["cer_a"], out[name]["cer_b"], obs, *out[name]["ci95"], p))
    if a.json:
        json.dump({"a": a.a, "b": a.b, "resamples": a.n, "results": out}, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
