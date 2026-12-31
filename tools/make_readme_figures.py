#!/usr/bin/env python3
"""The README figures, drawn only from the recorded evaluation files in experiments/results/.

Nothing is decoded here: every count and CER is read from `summary.json` / `per_doc.json` as
written by `tools/hier_eval.py`, so the figures cannot drift from the reported numbers.

  docs/assets/page_count_confusion.png   pages read vs pages in the image (validation), for the
                                         single-, double- and triple-page models and the
                                         mixed-page model
  docs/assets/test_cer.png               test CER per scale: single-page model vs mixed-page
                                         model (mean and per-seed values over seeds 0, 1, 2)
  docs/assets/trained_range.png          pages read on 1-4-page validation images by models
                                         trained on 1-2 and on 1-3 pages (the ceiling)

    python tools/make_readme_figures.py            # writes docs/assets/*.png
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(REPO, "experiments", "results")

LEVELS = ["page", "double_page", "triple_page", "quad_page"]
LEVEL_PAGES = {"page": 1, "double_page": 2, "triple_page": 3, "quad_page": 4}
SCALE_NAME = {"page": "Single", "double_page": "Double", "triple_page": "Triple"}

INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#898781", "#e4e3df"
BLUE, ORANGE = "#2a78d6", "#eb6834"
RAMP = LinearSegmentedColormap.from_list("blue", ["#fcfcfb", "#cde2fb", "#86b6ef", "#2a78d6", "#104281"])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK, "axes.titlesize": 10,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
})


def per_doc(run):
    return json.load(open(os.path.join(RES, run, "per_doc.json"), encoding="utf-8"))


def summary(run):
    return json.load(open(os.path.join(RES, run, "summary.json"), encoding="utf-8"))


def page_counts(run, levels):
    """{true page count: Counter(pages read)} over the given levels."""
    out = {}
    for d in per_doc(run):
        if d["level"] in levels:
            out.setdefault(LEVEL_PAGES[d["level"]], Counter())[d["pred_pages"]] += 1
    return out


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def fig_confusion(out):
    """Rows: pages in the image; columns: pages read (opening page tokens in the output)."""
    models = [("valid_ref_e14_page", "Single-page model"),
              ("valid_ref_ft_double", "Double-page model"),
              ("valid_ref_ft_triple", "Triple-page model"),
              ("valid_p1_B1_flat_s1", "Mixed-page model\n(this work, seed 1)")]
    cols = ["1", "2", "3", "4", "5–9", "≥10"]

    def col(k):
        return min(k, 4) - 1 if k <= 4 else (4 if k < 10 else 5)

    fig, axes = plt.subplots(1, 4, figsize=(11.2, 3.0), sharey=True)
    for ax, (run, title) in zip(axes, models):
        pc = page_counts(run, ["page", "double_page", "triple_page"])
        m = np.zeros((3, len(cols)), dtype=int)
        for true, cnt in pc.items():
            for k, v in cnt.items():
                m[true - 1, col(max(k, 1))] += v
        frac = m / m.sum(1, keepdims=True)
        ax.imshow(frac, cmap=RAMP, vmin=0, vmax=1, aspect="auto")
        for i in range(3):
            for j in range(len(cols)):
                if m[i, j]:
                    ax.text(j, i, str(m[i, j]), ha="center", va="center", fontsize=9,
                            color="white" if frac[i, j] > 0.55 else INK)
        for i in range(3):   # the correct cell of each row
            ax.add_patch(Rectangle((i - 0.5, i - 0.5), 1, 1, fill=False, ec=INK, lw=1.2))
        ok = sum(m[i, i] for i in range(3))
        ax.set_title("%s\n%d of %d correct" % (title, ok, m.sum()), fontsize=9.5, loc="left")
        ax.set_xticks(range(len(cols)), cols)
        ax.set_yticks(range(3), ["1 page", "2 pages", "3 pages"])
        ax.set_xlabel("pages read")
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_ylabel("pages in the image")
    fig.suptitle("Page counts on READ 2016 validation (50 single, 24 double, 16 triple images)",
                 x=0.01, ha="left", fontsize=10.5, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(out, dpi=200)
    plt.close(fig)


def fig_test_cer(out):
    levels = ["page", "double_page", "triple_page"]
    ref = summary("test_ref_e14_page")["levels"]
    seeds = [summary("test_p1_B1_flat_s%d" % s)["levels"] for s in (0, 1, 2)]
    ymax = 8.0
    x = np.arange(3)
    w = 0.36
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    _style(ax)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    r = [100 * ref[lv]["cer"] for lv in levels]
    ax.bar(x - w / 2 - 0.01, [min(v, ymax) for v in r], w, color=ORANGE, label="Single-page model")
    for xi, v, lv in zip(x, r, levels):
        pages = ref[lv]["page_count_acc"] * ref[lv]["n"]
        lab = "%.1f %%" % v if v > ymax else "%.2f %%" % v
        ax.text(xi - w / 2 - 0.01, min(v, ymax) + 0.15, lab + ("  ↑" if v > ymax else ""),
                ha="center", va="bottom", fontsize=8.5, color=INK)
        ax.text(xi - w / 2 - 0.01, 0.2, "%d/%d\npages ok" % (round(pages), ref[lv]["n"]),
                ha="center", va="bottom", fontsize=7.5, color="white")
    mix = np.array([[100 * s[lv]["cer"] for lv in levels] for s in seeds])
    mean, sd = mix.mean(0), mix.std(0, ddof=1)
    ax.bar(x + w / 2 + 0.01, mean, w, color=BLUE, label="Mixed-page model (mean of 3 seeds)")
    ax.errorbar(x + w / 2 + 0.01, mean, yerr=sd, fmt="none", ecolor=INK, capsize=3, lw=1)
    for xi, lv, mu, s_ in zip(x, levels, mean, sd):
        ax.scatter([xi + w / 2 + 0.01] * 3, mix[:, list(levels).index(lv)], s=10, color="white",
                   edgecolor=INK, lw=0.6, zorder=3)
        n = seeds[0][lv]["n"]
        ok = [round(s[lv]["page_count_acc"] * n) for s in seeds]
        ax.text(xi + w / 2 + 0.01, mu + s_ + 0.15, "%.2f %%" % mu, ha="center", va="bottom",
                fontsize=8.5, color=INK)
        ax.text(xi + w / 2 + 0.01, 0.2, "%d/%d\npages ok" % (min(ok), n), ha="center", va="bottom",
                fontsize=7.5, color="white")
    ax.set_xticks(x, ["Single page (50)", "Double page (24)", "Triple page (16)"])
    ax.set_ylabel("CER (%), lower is better")
    ax.set_title("READ 2016 test: one model for one, two and three pages", loc="left",
                 fontweight="bold")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=8.5)
    ax.set_ylim(0, ymax + 1.6)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def fig_trained_range(out):
    runs = [("valid_p1_B1x12_flat_s0", "trained on 1–2 pages", ORANGE, -0.13),
            ("valid_p1_B1_flat_s0", "trained on 1–3 pages", BLUE, 0.13)]
    fig, ax = plt.subplots(figsize=(5.4, 3.5))
    _style(ax)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.plot([0.6, 4.4], [0.6, 4.4], color=MUTED, lw=1, ls="--", zorder=1)
    ax.text(3.45, 3.6, "correct", color=MUTED, fontsize=8, ha="right", rotation=34)
    for run, label, color, dx in runs:
        pc = page_counts(run, LEVELS)
        first = True
        for true, cnt in sorted(pc.items()):
            total = sum(cnt.values())
            for k, v in cnt.items():
                ax.scatter(true + dx, k, s=18 + 260 * v / total, color=color, alpha=0.9,
                           edgecolor="white", lw=1.5, zorder=3, label=label if first else None)
                first = False
    ax.axvspan(3.5, 4.5, color="#f0efec", zorder=0)
    ax.text(4.0, 4.42, "4 pages: unseen\nby both models", ha="center", va="top", fontsize=7.5, color=INK2)
    ax.set_xticks([1, 2, 3, 4], ["1\n(50)", "2\n(24)", "3\n(16)", "4\n(12)"])
    ax.set_yticks([1, 2, 3, 4])
    ax.set_xlim(0.5, 4.5)
    ax.set_ylim(0.5, 4.5)
    ax.set_xlabel("pages in the image (validation images)")
    ax.set_ylabel("pages read")
    ax.set_title("The model stops at the largest page count it was trained on", loc="left",
                 fontweight="bold", fontsize=9.5)
    ax.legend(frameon=False, loc="upper left", fontsize=8.5, markerscale=0.6)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", default=os.path.join(REPO, "docs", "assets"))
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    for name, fn in (("page_count_confusion.png", fig_confusion), ("test_cer.png", fig_test_cer),
                     ("trained_range.png", fig_trained_range)):
        fn(os.path.join(a.out_dir, name))
        print("->", os.path.relpath(os.path.join(a.out_dir, name), REPO))


if __name__ == "__main__":
    main()
