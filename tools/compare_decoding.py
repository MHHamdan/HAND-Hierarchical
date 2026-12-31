#!/usr/bin/env python3
"""Two or more models decoding the same image, side by side, frame-synchronised by token index.

Reads the `<out>_steps.npz` files written by `tools/decoding_animation.py` (no decoding here),
so every frame shows the token stream and attention maps of a real greedy decode. Each row is
one model: the image with the accumulated attention mass (blue) and the current token's
attention (red contour), and a status line with the number of pages opened so far. A model
that emits its end-of-sequence symbol earlier than the others freezes on its last frame and is
marked as stopped.

    python tools/decoding_animation.py --export-dir <page model> --image triple.jpeg \
        --out scratch/page --device cuda --max-tokens 9000
    python tools/decoding_animation.py --export-dir <mixed-page model> --image triple.jpeg \
        --out scratch/mixed --device cuda --max-tokens 9000
    python tools/compare_decoding.py --image triple.jpeg \
        --steps scratch/page_steps.npz scratch/mixed_steps.npz \
        --labels "single-page model" "mixed-page model" --out docs/assets/compare.gif
"""
from __future__ import annotations

import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from decoding_animation import HEAT, accumulated_map, content_rows  # noqa: E402

PAGE_OPEN = "ⓟ"


def load_steps(path):
    z = np.load(path, allow_pickle=True)
    return {"raw": str(z["raw"]), "attention": z["attention"],
            "feature_grid": z["feature_grid"].tolist(), "image_hw": z["image_hw"].tolist()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--image", required=True)
    ap.add_argument("--steps", nargs="+", required=True, help="<out>_steps.npz, one per model")
    ap.add_argument("--labels", nargs="+", required=True)
    ap.add_argument("--true-pages", type=int, default=None, help="shown in the title when given")
    ap.add_argument("--out", required=True, help="output .gif")
    ap.add_argument("--stride", type=int, default=30, help="tokens per frame")
    ap.add_argument("--fps", type=float, default=8.0)
    ap.add_argument("--width-px", type=int, default=880)
    ap.add_argument("--hold-last", type=int, default=16)
    ap.add_argument("--colors", type=int, default=96, help="GIF palette size per frame")
    a = ap.parse_args()
    if len(a.steps) != len(a.labels):
        ap.error("--steps and --labels must have the same length")

    img = np.asarray(Image.open(a.image).convert("RGB"))
    runs = [load_steps(p) for p in a.steps]
    longest = max(runs, key=lambda r: len(r["raw"]))
    y0, y1 = content_rows(longest["attention"], longest["feature_grid"], longest["image_hw"])
    crop = img[y0:y1]
    H, W = crop.shape[:2]
    img_w = a.width_px / 100.0
    img_h = img_w * H / W
    head_h, title_h = 0.34, 0.42
    fig_h = title_h + len(runs) * (head_h + img_h) + 0.05

    n_max = len(longest["raw"])
    steps = list(range(a.stride, n_max + 1, a.stride))
    if steps[-1] != n_max:
        steps.append(n_max)

    frames = []
    for t in steps:
        fig = plt.figure(figsize=(img_w, fig_h), dpi=100, facecolor="white")
        title = "Same image, %d models, decoded token by token" % len(runs)
        if a.true_pages:
            title = "A %d-page image, decoded token by token" % a.true_pages
        fig.text(0.01, 1 - 0.21 / fig_h, title, fontsize=11, fontweight="bold", va="center")
        for i, (r, label) in enumerate(zip(runs, a.labels)):
            raw, att = r["raw"], r["attention"]
            n = len(raw)
            upto = min(t, n)
            done = t >= n
            pages = raw[:upto].count(PAGE_OPEN)
            top = title_h + i * (head_h + img_h)
            status = "token %d   pages read: %d" % (upto, pages)
            if done:
                status = "stopped after %d token%s: %d page%s read" % (
                    n, "" if n == 1 else "s", pages, "" if pages == 1 else "s")
            color = "#2e7d32" if (done and a.true_pages and pages == a.true_pages) else (
                "#c62828" if done else "#333333")
            fig.text(0.01, 1 - (top + head_h * 0.5) / fig_h, label, fontsize=10, fontweight="bold",
                     va="center", ha="left")
            fig.text(0.99, 1 - (top + head_h * 0.5) / fig_h, status, fontsize=9.5, va="center",
                     ha="right", color="white" if done else color, family="DejaVu Sans Mono",
                     fontweight="bold", bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="none") if done else None)
            ax = fig.add_axes([0, 1 - (top + head_h + img_h) / fig_h, 1, img_h / fig_h])
            ax.imshow(crop, interpolation="bilinear")
            ax.set_axis_off()
            heat = accumulated_map(att, upto, r["feature_grid"], r["image_hw"])[y0:y1]
            ax.imshow(heat, cmap=HEAT, vmin=0, vmax=1, interpolation="bilinear")
            if not done:
                cur = att[upto - 1]
                cur = np.asarray(Image.fromarray((cur / cur.max() * 255).astype(np.uint8))
                                 .resize((r["image_hw"][1], r["image_hw"][0]), Image.BILINEAR))[y0:y1] / 255.0
                ax.contour(cur, levels=[0.5], colors="#c62828", linewidths=1.4)
        fig.canvas.draw()
        frame = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
        plt.close(fig)
        frames.append(Image.fromarray(frame).convert("P", palette=Image.ADAPTIVE, colors=a.colors))
    frames += [frames[-1]] * a.hold_last
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    frames[0].save(a.out, save_all=True, append_images=frames[1:], duration=int(1000 / a.fps),
                   loop=0, optimize=True)
    print("gif -> %s  %d frames  %.1f MB" % (a.out, len(frames), os.path.getsize(a.out) / 1e6))


if __name__ == "__main__":
    main()
