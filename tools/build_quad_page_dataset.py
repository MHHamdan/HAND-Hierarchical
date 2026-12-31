#!/usr/bin/env python3
"""Build a 4-page READ 2016 STRESS set (valid/test only) for page-count extrapolation.

New in HAND-Hierarchical. No model is ever trained on it. Four consecutive single pages of
READ_2016_page_sem_dan (index order k, k+1, k+2, k+3 of the split; remainder dropped) are
concatenated horizontally; shorter pages are padded at the bottom with their own median colour
(the convention of the HAND-Decoding triple-page construction). The label is the concatenation
of the four page labels, so reading order is page 1..4, left to right. 50 pages -> 12 documents.
"""
import json
import os
import pickle
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "formatted", "READ_2016_page_sem_dan")
N = int(sys.argv[sys.argv.index("--pages") + 1]) if "--pages" in sys.argv else 4
OUT = os.path.join(ROOT, "formatted", "READ_2016_%s_page_sem_dan" % {4: "quad", 5: "quint"}[N])


def main():
    if os.path.exists(OUT):
        sys.exit("refusing to overwrite %s" % OUT)
    lab = pickle.load(open(os.path.join(SRC, "labels.pkl"), "rb"))
    gt_out, prov = {"train": {}, "valid": {}, "test": {}}, {}
    for split in ("valid", "test"):
        os.makedirs(os.path.join(OUT, split))
        names = sorted(lab["ground_truth"][split], key=lambda n: int(n.split("_")[1].split(".")[0]))
        for q in range(len(names) // N):
            group = names[N * q:N * q + N]
            imgs = [np.asarray(Image.open(os.path.join(SRC, split, n)).convert("RGB")) for n in group]
            h = max(i.shape[0] for i in imgs)
            padded = []
            for i in imgs:
                if i.shape[0] < h:
                    med = np.median(i.reshape(-1, 3), axis=0).astype(np.uint8)
                    i = np.concatenate([i, np.tile(med, (h - i.shape[0], i.shape[1], 1))], axis=0)
                padded.append(i)
            name = "%s_%d.jpeg" % (split, q)
            Image.fromarray(np.concatenate(padded, axis=1)).save(os.path.join(OUT, split, name), quality=95)
            text = "".join(lab["ground_truth"][split][n]["text"] for n in group)
            assert text.count("ⓟ") == N
            gt_out[split][name] = {"text": text, "nb_cols": N, "nb_pages": N}
            prov.setdefault(split, {})[name] = group
    pickle.dump({"ground_truth": gt_out, "charset": lab["charset"]}, open(os.path.join(OUT, "labels.pkl"), "wb"))
    json.dump(prov, open(os.path.join(OUT, "provenance.json"), "w"), indent=1)
    print({s: len(v) for s, v in gt_out.items()})


if __name__ == "__main__":
    main()
