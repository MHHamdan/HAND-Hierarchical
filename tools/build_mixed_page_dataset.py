#!/usr/bin/env python3
"""Build the mixed-page READ 2016 dataset (one directory, 1/2/3-page documents).

New in HAND-Hierarchical. Nothing is copied or re-encoded: every image is a symlink to the
verified single-, double- and triple-page datasets (DAN pairing for double pages; the
consecutive-scan triple construction of HAND-Decoding), and the label dictionaries are merged
unchanged. All three sources share the 99-symbol charset, which is asserted.

Split discipline: train/valid/test of the mixed set are the unions of the same splits of the
three sources, so no scan crosses a split boundary (the double and triple constructions are
built within each split of the single-page set).

Output: formatted/READ_2016_mixed_page_sem_dan/{train,valid,test}/<split>_<k>.jpeg,
labels.pkl (ground_truth[split][name] gains "nb_pages" and "source"), provenance.json.
"""
import hashlib
import json
import os
import pickle
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = [("page", 1, "READ_2016_page_sem_dan"),
           ("double_page", 2, "READ_2016_double_page_sem_dan"),
           ("triple_page", 3, "READ_2016_triple_page_sem_dan")]
OUT = os.path.join(ROOT, "formatted", "READ_2016_mixed_page_sem_dan")
# --max-pages 2 builds the 1/2-page extrapolation control READ_2016_mixed_page_sem_dan12
MAX_PAGES = int(sys.argv[sys.argv.index("--max-pages") + 1]) if "--max-pages" in sys.argv else 3
if MAX_PAGES != 3:
    OUT = OUT + "%d" % int("".join(str(k) for k in range(1, MAX_PAGES + 1)))


def nkey(n):
    return int(n.split("_")[1].split(".")[0])


def main():
    if os.path.exists(OUT):
        sys.exit("refusing to overwrite %s" % OUT)
    charset, merged, prov = None, {"train": {}, "valid": {}, "test": {}}, {}
    for level, n_pages, d in SOURCES:
        if n_pages > MAX_PAGES:
            continue
        src = os.path.join(ROOT, "formatted", d)
        lab = pickle.load(open(os.path.join(src, "labels.pkl"), "rb"))
        if charset is None:
            charset = lab["charset"]
        assert lab["charset"] == charset, "charset mismatch in %s" % d
        for split in merged:
            for name in sorted(lab["ground_truth"][split], key=nkey):
                gt = dict(lab["ground_truth"][split][name])
                assert gt["text"].count("ⓟ") == n_pages, (d, name, gt["text"].count("ⓟ"))
                new = "%s_%d.jpeg" % (split, len(merged[split]))
                gt["nb_pages"], gt["source"] = n_pages, "%s/%s/%s" % (d, split, name)
                merged[split][new] = gt
                prov.setdefault(split, {})[new] = {"level": level, "nb_pages": n_pages,
                                                   "source": os.path.realpath(os.path.join(src, split, name))}
    for split in merged:
        os.makedirs(os.path.join(OUT, split))
        for new, p in prov[split].items():
            os.symlink(p["source"], os.path.join(OUT, split, new))
    with open(os.path.join(OUT, "labels.pkl"), "wb") as f:
        pickle.dump({"ground_truth": merged, "charset": charset}, f)
    counts = {s: {k: sum(1 for p in prov[s].values() if p["nb_pages"] == k) for k in range(1, MAX_PAGES + 1)} for s in merged}
    sha = hashlib.sha256(open(os.path.join(OUT, "labels.pkl"), "rb").read()).hexdigest()
    json.dump({"counts": counts, "labels_sha256": sha, "files": prov}, open(os.path.join(OUT, "provenance.json"), "w"), indent=1)
    print(json.dumps(counts), sha)


if __name__ == "__main__":
    main()
