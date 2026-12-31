#!/usr/bin/env python3
"""Read a handwritten document of one, two or three pages with the released mixed-page model.

Give it either one image that already holds the pages side by side, or the page scans in
reading order; scans are placed side by side the way the training images were built (shorter
pages padded at the bottom with their own median colour). The model is not told how many pages
there are: it reads them one after the other and decides from the image where the document
ends. Output: the transcription per page on stdout, a JSON file with the raw token stream and
the layout regions, and a figure with the image above one text column per page read, layout
regions coloured (page number, section, annotation, body).

    # the bundled example: three consecutive READ 2016 test pages (150 dpi)
    python demo/read_pages.py demo/examples/read2016_Seite040{5,6,7}.jpg --out demo/output/example

    # your own 300-dpi scans
    python demo/read_pages.py p1.jpg p2.jpg --source-dpi 300 --out my_document

    # another seed of the paper (branches seed-0, seed-1, seed-2 of the model repository)
    python demo/read_pages.py pages.jpg --revision seed-0

The weights are downloaded from https://huggingface.co/MHamdan/hand-read2016-mixed-page on first
use; `--model` also accepts a local directory, e.g. an unpacked copy of the Zenodo archive.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from PIL import Image  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "release"))
from hand_release.inference import HANDRecognizer, LAYOUT_CLASS, LAYOUT_TOKENS  # noqa: E402

PAGE_OPEN, PAGE_CLOSE = "ⓟ", "Ⓟ"
CLASS_COLOR = {"page_number": "#008300", "section": "#4a3aa7", "annotation": "#eb6834",
               "body": "#0b0b0b"}
CLOSE_TO_OPEN = {"Ⓑ": "ⓑ", "Ⓐ": "ⓐ", "Ⓟ": "ⓟ", "Ⓝ": "ⓝ", "Ⓢ": "ⓢ"}


def side_by_side(paths):
    imgs = [np.asarray(Image.open(p).convert("RGB")) for p in paths]
    h = max(i.shape[0] for i in imgs)
    out = []
    for i in imgs:
        if i.shape[0] < h:
            med = np.median(i.reshape(-1, 3), axis=0).astype(np.uint8)
            i = np.concatenate([i, np.tile(med, (h - i.shape[0], i.shape[1], 1))], axis=0)
        out.append(i)
    return Image.fromarray(np.concatenate(out, axis=1))


def split_pages(raw):
    """The token stream cut at page openings: one string per page, layout tokens kept."""
    pages, cur = [], None
    for ch in raw:
        if ch == PAGE_OPEN:
            cur = []
            pages.append(cur)
        elif cur is not None and ch != PAGE_CLOSE:
            cur.append(ch)
    return ["".join(p) for p in pages] or [raw]


def coloured_runs(page_raw):
    """[(text, layout class of the innermost open region)] for one page."""
    stack, runs = [], []
    for ch in page_raw:
        if ch in LAYOUT_TOKENS:
            if ch in LAYOUT_CLASS:
                stack.append(LAYOUT_CLASS[ch])
            elif stack and LAYOUT_CLASS.get(CLOSE_TO_OPEN.get(ch)) in stack:
                stack.remove(LAYOUT_CLASS[CLOSE_TO_OPEN[ch]])
            continue
        cls = stack[-1] if stack else "body"
        if runs and runs[-1][1] == cls:
            runs[-1][0] += ch
        else:
            runs.append([ch, cls])
    return runs


def wrapped_lines(page_raw, width):
    """Page text as display lines, each a list of [text, layout class] runs, wrapped at `width`."""
    lines, cur, n = [], [], 0
    for text, cls in coloured_runs(page_raw):
        for ch in text:
            if ch == "\n" or n >= width:
                lines.append(cur)
                cur, n = [], 0
                if ch == "\n":
                    continue
            if cur and cur[-1][1] == cls:
                cur[-1][0] += ch
            else:
                cur.append([ch, cls])
            n += 1
    if cur:
        lines.append(cur)
    while lines and not lines[0]:
        lines.pop(0)
    return lines


def render(img, pages, out_png, title, fs=7.0, max_lines=48):
    W, H = img.size
    n = max(len(pages), 1)
    fig_w = 4.2 * n
    col_w = fig_w / n - 0.25
    char_w, line_h = 0.6 * fs / 72, 1.35 * fs / 72         # DejaVu Sans Mono advance, in inches
    width = int(col_w / char_w)
    all_lines = [wrapped_lines(p, width) for p in pages]
    rows = min(max(len(ls) for ls in all_lines), max_lines) + 2
    img_h = fig_w * H / W
    head, text_h = 0.5, rows * line_h + 0.15
    tot = head + img_h + text_h
    fig = plt.figure(figsize=(fig_w, tot), facecolor="white")
    fig.text(0.1 / fig_w, 1 - 0.22 / tot, title, fontsize=10.5, fontweight="bold", va="center")
    ax = fig.add_axes((0, text_h / tot, 1, img_h / tot))
    ax.imshow(img)
    ax.set_axis_off()
    for k, lines in enumerate(all_lines):
        x0 = (k * fig_w / n + 0.12) / fig_w
        y = (text_h - 0.08) / tot
        fig.text(x0, y, "page %d of %d" % (k + 1, n), fontsize=fs + 1, fontweight="bold", va="top")
        for i, runs in enumerate(lines[:max_lines]):
            y = (text_h - 0.08 - (i + 1.3) * line_h) / tot
            col = 0
            for text, cls in runs:
                fig.text(x0 + col * char_w / fig_w, y, text, fontsize=fs, family="DejaVu Sans Mono",
                         va="top", color=CLASS_COLOR.get(cls, "#0b0b0b"))
                col += len(text)
        if len(lines) > max_lines:
            fig.text(x0, y - line_h / tot, "… (%d more lines)" % (len(lines) - max_lines),
                     fontsize=fs, va="top", color="#898781")
    handles = [Line2D([], [], color=c, lw=4) for c in CLASS_COLOR.values()]
    fig.legend(handles, [k.replace("_", " ") for k in CLASS_COLOR], loc="upper right", ncol=4,
               frameon=False, fontsize=8, bbox_to_anchor=(0.995, 1 - 0.04 / tot))
    fig.savefig(out_png, dpi=160)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+", help="one image with the pages side by side, or the page scans in order")
    ap.add_argument("--model", default="MHamdan/hand-read2016-mixed-page",
                    help="Hugging Face repo id or local directory")
    ap.add_argument("--revision", default=None, help="seed-0 | seed-1 | seed-2 (Hugging Face only)")
    ap.add_argument("--source-dpi", type=int, default=None,
                    help="resolution of the input; pass 300 for raw READ 2016 scans, nothing for 150-dpi images")
    ap.add_argument("--device", default=None)
    ap.add_argument("--amp", action="store_true",
                    help="fp16 autocast on CUDA (faster; the default fp32 path is the one verified "
                         "token-identical to the reported test predictions)")
    ap.add_argument("--out", default="read_pages", help="output base path (.json and .png are written)")
    a = ap.parse_args()

    img = side_by_side(a.images) if len(a.images) > 1 else Image.open(a.images[0]).convert("RGB")
    model = HANDRecognizer.from_pretrained(a.model, device=a.device, kv_cache=True, revision=a.revision)
    res = model.read(img, source_dpi=a.source_dpi, amp=a.amp)
    if a.source_dpi and model.working_dpi and int(a.source_dpi) != int(model.working_dpi):
        r = model.working_dpi / float(a.source_dpi)
        img = img.resize((int(img.width * r), int(img.height * r)), Image.BILINEAR)

    pages = split_pages(res.raw)
    n_open = res.raw.count(PAGE_OPEN)
    print("%d input file(s); %d page(s) read; %d tokens in %.1f s%s" % (
        len(a.images), n_open, res.n_tokens, res.latency_s, " (token budget reached)" if res.truncated else ""))
    for k, p in enumerate(pages):
        print("\n--- page %d " % (k + 1) + "-" * 60)
        print("".join(c for c in p if c not in LAYOUT_TOKENS).strip())

    os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
    out = res.to_dict()
    out.update({"inputs": a.images, "model": a.model, "revision": a.revision, "pages_read": n_open,
                "pages": ["".join(c for c in p if c not in LAYOUT_TOKENS).strip() for p in pages]})
    json.dump(out, open(a.out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    title = "%s  →  %d page%s read" % (textwrap.shorten(", ".join(os.path.basename(p) for p in a.images), 70),
                                       n_open, "" if n_open == 1 else "s")
    render(img, pages, a.out + ".png", title)
    print("\n-> %s.json, %s.png" % (a.out, a.out))


if __name__ == "__main__":
    main()
