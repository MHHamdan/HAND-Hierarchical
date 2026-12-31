#!/usr/bin/env python3
"""Print the per-level VALID summary of one or more tools/hier_eval.py result directories."""
import json
import sys

for r in sys.argv[1:]:
    try:
        s = json.load(open(r + "/summary.json"))
    except FileNotFoundError:
        print(r, "(not finished)")
        continue
    print("%s  params %d  ckpt epoch %s  pages-ok %.3f  %s" % (r.split("/")[-1], s["n_params"]["total"], s["ckpt"]["epoch"],
                                                      s["page_count_acc_all"], json.dumps(s["page_count_confusion"])))
    for l, a in s["levels"].items():
        print("   %-12s CER %.4f WER %.4f LOER %.4f mAP %.4f pages-ok %.2f lat %.1fs mem %.0fMiB %s" % (
            l, a["cer"], a["wer"], a["loer"] or float("nan"), a["map_cer"] or float("nan"), a["page_count_acc"],
            a["latency_s_mean"], a["peak_mem_MiB_max"], a["stop_reasons"]))
