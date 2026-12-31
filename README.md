# HAND-Hierarchical

**One handwritten-document recognizer for one, two or three pages: training, evaluation and
released weights**

[![Model on Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20model-hand--read2016--mixed--page-yellow)](https://huggingface.co/MHamdan/hand-read2016-mixed-page)
[![Weights: GitHub release](https://img.shields.io/badge/weights-GitHub%20release%20v1.2.0-555)](https://github.com/MHHamdan/Faster-HAND/releases/tag/v1.2.0)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Weights: CC BY 4.0](https://img.shields.io/badge/weights-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

<p align="center">
  <img src="docs/assets/triple_page_decoding.gif" width="760"
       alt="Two models decode the same three-page READ 2016 test image token by token. The single-page model stops after the first page; the mixed-page model reads all three pages and stops.">
</p>
<p align="center"><sub>The same three-page READ 2016 test image, decoded token by token (blue: attention
mass so far; red: the current token's attention). <b>Top:</b> the single-page model reads page 1
and emits its end-of-sequence symbol. <b>Bottom:</b> the mixed-page model reads all three pages and
stops. Real greedy decodes of the released weights (<code>tools/compare_decoding.py</code>); the
bottom stream is token-identical to the reported test prediction.</sub></p>

A handwritten-document recognizer trained on single pages reads only the first page of a wider
image and stops. This repository asks how one model can read a document whose number of pages is
not fixed in advance, and answers it on READ 2016 with one to three pages:

1. **Mixed-page training alone solves it.** The [Faster-HAND](https://github.com/MHHamdan/Faster-HAND)
   page architecture, unchanged, trained on a mixture of single-, double- and triple-page images
   (plus synthetic documents of one to three pages) reads every test image with the correct
   number of pages, for each of three seeds, at an accuracy comparable to scale-specific models.
2. **A hierarchical visual memory adds nothing measurable.** Five hierarchical variants (local,
   region and document-level memories fused per layer) were screened against the flat model on
   validation; none improves recognition or page counting.
3. **The limit follows the training data.** No model reads more pages than it was trained on:
   trained on one to three pages, it reads three pages of a four-page image and stops.

## Contents

[Quick start](#quick-start) ·
[Released weights](#released-weights) ·
[Results](#results) ·
[Installation](#installation) ·
[Data](#data) ·
[Training](#training) ·
[Evaluation](#evaluation) ·
[Figures](#reproducing-the-figures) ·
[Layout](#repository-layout) ·
[Citation](#citation) ·
[License](#license)

## Quick start

Read the three bundled READ 2016 example pages (consecutive test scans). The weights download
from Hugging Face on first use (28 MB); a GPU is optional (three pages: about 7 s on one RTX PRO
6000, about 45 s on CPU).

```bash
git clone https://github.com/MHHamdan/HAND-Hierarchical && cd HAND-Hierarchical
pip install -r requirements.txt
python demo/read_pages.py demo/examples/read2016_Seite040{5,6,7}.jpg --out demo/output/example
```

The pages are placed side by side, as in training; the model is not told how many there are.
The script prints one transcription per page read, writes the raw token stream and the layout
regions to `example.json`, and draws `example.png`:

<p align="center">
  <img src="docs/assets/demo_three_pages.jpg" width="760"
       alt="Three READ 2016 pages side by side above three text columns, one per page read, with page numbers in green and marginal annotations in orange.">
</p>

Pass one page, two or three; your own scans need `--source-dpi` (300 for raw READ 2016 scans).
`--revision seed-0|seed-1|seed-2` selects a seed of the paper, `--model <dir>` a local copy.

From Python:

```python
import sys; sys.path.insert(0, "release")          # in a clone of this repository
from hand_release.inference import HANDRecognizer

model = HANDRecognizer.from_pretrained("MHamdan/hand-read2016-mixed-page", kv_cache=True)  # seed 1
# other seeds: from_pretrained("MHamdan/hand-read2016-mixed-page", revision="seed-0", kv_cache=True)
doc = model.read("two_pages.jpg", source_dpi=300)   # one, two or three pages side by side
print(doc.raw.count("ⓟ"), "pages")                  # opening page tokens = pages read
print(doc.text)                                     # transcription, layout tokens removed
for r in doc.regions:                               # page / page_number / section / annotation / body
    print(r.cls, r.char_span)
```

## Released weights

Three seeds, one model each: the Faster-HAND page architecture (fully convolutional encoder,
eight-layer transformer decoder, 7,033,700 parameters), fp32 weights only, CC BY 4.0. The same
`model.safetensors` (byte-identical, SHA-256 below) is served from two independent hosts.

| Seed | Selected epoch (valid CER) | Hugging Face | GitHub release asset | `model.safetensors` SHA-256 |
|---|---|---|---|---|
| 0 | 35 (4.3 %) | [`seed-0`](https://huggingface.co/MHamdan/hand-read2016-mixed-page/tree/seed-0) | [`hand-read2016-mixed-page-s0.zip`](https://github.com/MHHamdan/Faster-HAND/releases/download/v1.2.0/hand-read2016-mixed-page-s0.zip) | `2709b42e…2fa5` |
| 1 (default) | 35 (4.23 %) | [`main`](https://huggingface.co/MHamdan/hand-read2016-mixed-page), [`seed-1`](https://huggingface.co/MHamdan/hand-read2016-mixed-page/tree/seed-1) | [`hand-read2016-mixed-page-s1.zip`](https://github.com/MHHamdan/Faster-HAND/releases/download/v1.2.0/hand-read2016-mixed-page-s1.zip) | `a37314ed…7736` |
| 2 | 55 (4.4 %) | [`seed-2`](https://huggingface.co/MHamdan/hand-read2016-mixed-page/tree/seed-2) | [`hand-read2016-mixed-page-s2.zip`](https://github.com/MHHamdan/Faster-HAND/releases/download/v1.2.0/hand-read2016-mixed-page-s2.zip) | `bc8ff2c0…ad30` |

The zips are checked by the release's
[`SHA256SUMS`](https://github.com/MHHamdan/Faster-HAND/releases/download/v1.2.0/SHA256SUMS); each
unpacks to a directory that `from_pretrained` and `demo/read_pages.py --model` load directly.
Every export reproduced, token for token, the test predictions recorded in
`experiments/results/` (see [`PROVENANCE.md`](PROVENANCE.md)). `release/tools/zenodo_upload.py`
archives the same files on Zenodo with the metadata in `release/zenodo/metadata.json`.

## Results

**READ 2016 test** (greedy decoding, batch size 1, mixed precision; mean ± sample standard
deviation over seeds 0, 1, 2; pages = images whose output has the correct number of opening and
closing page tokens).

| Scale | Images | CER (%) | WER (%) | LOER | mAP-CER | Pages, per seed |
|---|---:|---:|---:|---:|---:|---|
| Single page | 50 | 3.44 ± 0.18 | 13.05 ± 0.41 | 0.0435 | 0.940 | 50/50, 50/50, 50/50 |
| Double page | 24 | 3.63 ± 0.06 | 13.29 ± 0.17 | 0.0404 | 0.938 | 24/24, 24/24, 24/24 |
| Triple page | 16 | 3.67 ± 0.11 | 13.40 ± 0.17 | 0.0503 | 0.917 | 16/16, 16/16, 16/16 |

<p align="center">
  <img src="docs/assets/test_cer.png" width="600"
       alt="Bar chart of READ 2016 test CER per scale. Single-page model: 3.55, 54.4 and 68.7 percent on single, double and triple pages, with 50/50, 0/24 and 0/16 correct page counts. Mixed-page model: 3.44, 3.63 and 3.67 percent with all page counts correct.">
</p>

For comparison, the single-page model reads 3.55 % CER on single pages but 54.4 % and 68.7 % on
double and triple pages, because it stops after the first page; the double- and triple-page
adapted models reach 3.60 % and 3.48 % on their own scale but fail on the others. On triple pages
the mixed-page model is 0.19 pp above the triple-page model on average (paired per-image 95 % CI
[−0.11, +0.51] pp): no detectable difference, not shown to be equivalent. The 24 double- and 16
triple-page test images are built from the same 50 test scans.

**Why one model is needed.** A model adapted to one page count reads that count and no other:
the double- and triple-page models do not stop on shorter images and re-read them until the
token budget runs out. The mixed-page model gets every page count right:

<p align="center">
  <img src="docs/assets/page_count_confusion.png" width="900"
       alt="Four page-count confusion matrices on READ 2016 validation. Single-page model: always reads 1 page, 50 of 90 correct. Double-page model: 26 of 90 correct, reads 4 to more than 10 pages on single pages. Triple-page model: 15 of 90 correct. Mixed-page model: 90 of 90 correct.">
</p>

**Validation screening** (`docs/research/protocol.md`, fixed before any result; CER in percent on
the 50/24/16 validation images; every model reads all 90 validation images with the correct page
count unless shown otherwise).

| Model | Parameters | Single | Double | Triple | Four-page stress set (pages read) |
|---|---:|---:|---:|---:|---|
| B1, flat, seed 0 / 1 / 2 | 7,033,700 | 4.10 / 3.92 / 4.20 | 4.16 / 4.10 / 4.33 | 4.64 / 4.69 / 4.68 | 3 on 12/12, every seed |
| H1, hierarchical, gate | 7,072,892 | 4.05 | 4.13 | 4.99 | 3 on 11/12 |
| H1-cat, single softmax over levels | 7,067,492 | 4.11 | 4.22 | 4.72 | 3 on 12/12 |
| H1-doc, region + document, seed 0 / 1 / 2 | 7,037,812 | 3.96 / 4.30 / 4.31 | 4.20 / 4.14 / 4.18 | 4.53 / 4.51 / 5.09 | 3 on 11–12/12 |
| H1-loc, local + region | 7,070,836 | 3.92 | 4.10 | 4.50 | 3 on 12/12 |
| B1x12, trained on 1–2 pages | 7,033,700 | 4.13 | 4.15 | 37.01 (2 pages read on 16/16) | 2 on 9/12 |

**The ceiling.** The four-page stress set (12 validation images of four consecutive pages, never
used for training or model selection) shows that a model stops at the largest page count it was
trained on:

<p align="center">
  <img src="docs/assets/trained_range.png" width="520"
       alt="Pages read against pages in the image on validation. The model trained on 1 to 2 pages reads 2 pages of every triple-page image; the model trained on 1 to 3 pages reads 3 pages of every four-page image.">
</p>

Every flat model reads three pages of a four-page image and stops with its end-of-sequence
symbol, far below the decoding budget. Forced past that point (end-of-sequence refused; seed 0),
the fourth page is read at 89 % CER; the four-page images are also wider than any training image
(601 against at most 461 encoder columns), so page count and width are not separated by these
experiments. Exploratory follow-ups in the code (synthetic documents of up to five pages,
`p2_B1syn5`, and a coverage-conditioned completion head, `--completion-head`) read a fourth page
but over-generate without the head; they were evaluated on validation only and are not part of
the released model.

Every number above is in `experiments/results/<run>/summary.json` with per-image records in
`per_doc.json` (page counts, stop reason, tokens, latency, peak memory, edit counts; no
transcriptions).

## Installation

```bash
git clone https://github.com/MHHamdan/HAND-Hierarchical && cd HAND-Hierarchical
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-pinned.txt     # Python 3.11, PyTorch 2.9.1+cu128 (the measured environment)
pip install -e .
python -m pytest tests hand_v2/tests -q
```

`requirements.txt` holds the unpinned ranges, enough for inference and the demo.

## Data

No dataset is redistributed (the three example pages in `demo/examples/` excepted, with
attribution). Prepare READ 2016 (CC BY 4.0, Zenodo
[10.5281/zenodo.1297399](https://doi.org/10.5281/zenodo.1297399)) as in
[Faster-HAND's `data/README.md`](https://github.com/MHHamdan/Faster-HAND/blob/main/data/README.md),
then build the single-, double- and triple-page partitions, the mixed set and the stress sets:

```bash
python hand_v2/data/format_read_dan_splits.py --levels page double_page triple_page
python tools/build_mixed_page_dataset.py           # formatted/READ_2016_mixed_page_sem_dan (635 / 90 / 90)
python tools/build_quad_page_dataset.py            # four-page stress set (valid 12 / test 12)
python tools/build_quad_page_dataset.py --pages 5  # five-page stress set (valid 10 / test 10)
bash scripts/setup_dan_fonts.sh                    # fonts for the synthetic documents
```

Splits never cross: double-, triple- and four-page images are built from consecutive scans of the
same split, and the mixed set is the union of the three sources per split.

## Training

The model starts from the Faster-HAND page model. Its weights are public; this rebuilds the exact
initialisation checkpoint from them (tensor for tensor identical to the private training
checkpoint, sha256 `d94af141…`):

```bash
python tools/init_from_release.py --out weights/e14_page_best_3580.pt
```

Then, for seed `S` in 0, 1, 2 (one GPU; 4.5–8.8 hours per seed on an RTX PRO 6000):

```bash
python hand_v2/train.py --dataset READ_2016 --level mixed_page --variant _sem_dan --encoder fcn \
  --init-from weights/e14_page_best_3580.pt --norm-stats configs/baseline/e14_norm.json \
  --no-hand-encoding --additional-tokens 1 --batch-size 1 --lr 1e-4 --fonts-dir fonts_dan_read \
  --curr-step 100 --syn-min-lines 5 --syn-max-lines 30 --syn-init-proba 0.5 --syn-end-proba 0.2 \
  --syn-proba-steps 20000 --start-valid-from-steps 0 --workers 4 --max-line-pred 300 \
  --eval-interval 5 --max-hours 48 --max-epochs 60 --seed S --output p1_B1_flat_sS
```

60 epochs over the 635 real training images (38,100 samples); validation every five epochs on the
90-image mixed validation set; the checkpoint with the lowest validation CER is kept (epochs 35,
35 and 55 for seeds 0, 1, 2). Hierarchical variants add `--arch hier` and the `--hier-*` flags
(`python hand_v2/train.py --help`).

To export a trained checkpoint to the release format, use Faster-HAND's
`release/tools/export_release_checkpoint.py`; `HANDRecognizer.from_pretrained` also loads a
training checkpoint (`.pt`) directly.

## Evaluation

```bash
# validation, including the four-page stress set
python tools/hier_eval.py --run outputs/p1_B1_flat_s0 --ckpt best --split valid \
  --levels page double_page triple_page quad_page --out experiments/results/valid_p1_B1_flat_s0

# test: opened once per frozen model
python tools/hier_eval.py --run outputs/p1_B1_flat_s0 --ckpt best --split test \
  --levels page double_page triple_page --out experiments/results/test_p1_B1_flat_s0 --i-am-final-test

# paired per-image bootstrap between two result directories (10,000 resamples)
python tools/paired_bootstrap.py experiments/results/<A> experiments/results/<B>
```

Protocol (fixed for every model): greedy decoding, batch size 1, cached visual keys and values,
fp16 autocast, token budget 3,000 / 6,000 / 9,000 / 12,000 for 1 / 2 / 3 / 4 pages, line cap
1,000, 150 symbols per line, two warm-up images. The page count is the number of opening page
tokens in the output; closing tokens and stop reasons are recorded separately.

## Reproducing the figures

The result figures are drawn only from the recorded files in `experiments/results/`; nothing is
decoded:

```bash
python tools/make_readme_figures.py     # docs/assets/{page_count_confusion,test_cer,trained_range}.png
```

The decoding animation runs both released models on the triple-page test image `test_0.jpeg`,
records the last-layer cross-attention of every token, and renders the two decodes side by side:

```bash
python tools/decoding_animation.py --export-dir <hand-read2016-page dir> \
  --image formatted/READ_2016_triple_page_sem_dan/test/test_0.jpeg --out scratch/page --device cuda --max-tokens 9000
python tools/decoding_animation.py --export-dir <hand-read2016-mixed-page dir> \
  --image formatted/READ_2016_triple_page_sem_dan/test/test_0.jpeg --out scratch/mixed --device cuda --max-tokens 9000
python tools/compare_decoding.py --image formatted/READ_2016_triple_page_sem_dan/test/test_0.jpeg \
  --steps scratch/page_steps.npz scratch/mixed_steps.npz --true-pages 3 \
  --labels "Single-page model (Faster-HAND)" "Mixed-page model (this work)" \
  --width-px 760 --stride 40 --colors 64 --out docs/assets/triple_page_decoding.gif
```

`<… dir>` is a Hugging Face snapshot (`huggingface_hub.snapshot_download("MHamdan/hand-read2016-mixed-page")`)
or an unpacked release zip. `decoding_animation.py` also writes a static multi-panel figure with
the model's reading order (`scratch/mixed.png`).

## Repository layout

| Path | Contents |
|---|---|
| `hand/` | model, data pipeline and trainer (Faster-HAND code base); `hand/models/hierarchical/` holds the hierarchical memory, gate fusion and completion head |
| `hand_v2/` | training entry point (`train.py`), run recording, data formatters |
| `tools/` | evaluation (`hier_eval.py`), dataset builders, paired bootstrap, initialisation from the release, figures (`make_readme_figures.py`, `decoding_animation.py`, `compare_decoding.py`) |
| `demo/` | `read_pages.py` (read one to three pages, draw the result) and three example pages |
| `release/` | inference package (`hand_release`), licences and notices, Zenodo upload script and metadata |
| `experiments/` | launch scripts and the per-run result records |
| `docs/research/protocol.md` | the experimental protocol, written before the first run, with dated amendments |
| `docs/assets/` | README figures |
| `PROVENANCE.md` | how this snapshot relates to the code the reported models were trained with |

## Relation to Faster-HAND

This repository started as a copy of the [Faster-HAND](https://github.com/MHHamdan/Faster-HAND)
code base and adds the mixed-page data, training and evaluation, the hierarchical variants, the
stress tests and the demo. The released model uses Faster-HAND's architecture unchanged; its
inference package is included here (`release/hand_release`), so no second clone is needed.

## Citation

If you use the code or the weights, please cite the software ([`CITATION.cff`](CITATION.cff);
GitHub's "Cite this repository" button gives BibTeX):

```bibtex
@software{hamdan_hand_hierarchical_2026,
  author  = {Hamdan, Mohammed},
  title   = {{HAND-Hierarchical}: training and evaluation code for variable-page
             (one to three pages) handwritten document recognition},
  year    = {2026},
  version = {1.0.0},
  url     = {https://github.com/MHHamdan/HAND-Hierarchical}
}
```

## License

The author's own code is MIT ([`LICENSE`](LICENSE)). Files derived from DAN /
VerticalAttentionOCR (Denis Coquenet) are CeCILL-C and carry the upstream notice; see
[`release/NOTICE.md`](release/NOTICE.md). Released weights are CC BY 4.0 and are Adapted Material
of Coquenet's READ 2016 line checkpoint (Zenodo
[10.5281/zenodo.7244382](https://doi.org/10.5281/zenodo.7244382)). READ 2016 is CC BY 4.0 and
is not redistributed beyond the three example pages in `demo/examples/`.
