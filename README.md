# HAND-Hierarchical

**Training and evaluation code for the variable-page (mixed-page) Faster-HAND model**

[![Model on Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20model-hand--read2016--mixed--page-yellow)](https://huggingface.co/MHamdan/hand-read2016-mixed-page)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)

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

The trained model is released as
[`MHamdan/hand-read2016-mixed-page`](https://huggingface.co/MHamdan/hand-read2016-mixed-page)
(three seeds as branches) and loads with the Faster-HAND inference package.

## Results

**READ 2016 test** (greedy decoding, batch size 1, mixed precision; mean ± sample standard
deviation over seeds 0, 1, 2; pages = images whose output has the correct number of opening and
closing page tokens).

| Scale | Images | CER (%) | WER (%) | LOER | mAP-CER | Pages, per seed |
|---|---:|---:|---:|---:|---:|---|
| Single page | 50 | 3.44 ± 0.18 | 13.05 ± 0.41 | 0.0435 | 0.940 | 50/50, 50/50, 50/50 |
| Double page | 24 | 3.63 ± 0.06 | 13.29 ± 0.17 | 0.0404 | 0.938 | 24/24, 24/24, 24/24 |
| Triple page | 16 | 3.67 ± 0.11 | 13.40 ± 0.17 | 0.0503 | 0.917 | 16/16, 16/16, 16/16 |

For comparison, the single-page model reads 3.55 % CER on single pages but 54.4 % and 68.7 % on
double and triple pages, because it stops after the first page; the double- and triple-page
adapted models reach 3.60 % and 3.48 % on their own scale but fail on the others. On triple pages
the mixed-page model is 0.19 pp above the triple-page model on average (paired per-image 95 % CI
[−0.11, +0.51] pp): no detectable difference, not shown to be equivalent. The 24 double- and 16
triple-page test images are built from the same 50 test scans.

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

The four-page stress set (12 validation images of four consecutive pages, never used for training
or model selection) shows the ceiling: every flat model reads three pages and stops with its
end-of-sequence symbol, far below the decoding budget. Forced past that point (end-of-sequence
refused; seed 0), the fourth page is read at 89 % CER; the four-page images are also wider than any
training image (601 against at most 461 encoder columns), so page count and width are not
separated by these experiments. Exploratory follow-ups in the code (synthetic documents of up to
five pages, `p2_B1syn5`, and a coverage-conditioned completion head, `--completion-head`) read a
fourth page but over-generate without the head; they were evaluated on validation only and are
not part of the released model.

Every number above is in `experiments/results/<run>/summary.json` with per-image records in
`per_doc.json` (page counts, stop reason, tokens, latency, peak memory, edit counts; no
transcriptions).

## Installation

```bash
git clone https://github.com/MHHamdan/HAND-Hierarchical && cd HAND-Hierarchical
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-pinned.txt     # Python 3.11, PyTorch 2.9.1+cu128 (the measured environment)
pip install -e .
python -m pytest tests -q
```

## Data

No dataset is redistributed. Prepare READ 2016 (CC BY 4.0, Zenodo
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

To export a trained checkpoint to the release format and decode with it, use Faster-HAND's
`release/tools/export_release_checkpoint.py` and `hand_release.inference.HANDRecognizer`.

## Repository layout

| Path | Contents |
|---|---|
| `hand/` | model, data pipeline and trainer (Faster-HAND code base); `hand/models/hierarchical/` holds the hierarchical memory, gate fusion and completion head |
| `hand_v2/` | training entry point (`train.py`), run recording, data formatters |
| `tools/` | evaluation (`hier_eval.py`), dataset builders, paired bootstrap, initialisation from the release |
| `experiments/` | launch scripts and the per-run result records |
| `docs/research/protocol.md` | the experimental protocol, written before the first run, with dated amendments |
| `PROVENANCE.md` | how this snapshot relates to the code the reported models were trained with |

## Relation to Faster-HAND

This repository started as a copy of the Faster-HAND code base and adds the mixed-page data,
training and evaluation, the hierarchical variants and the stress tests. The released model
uses Faster-HAND's architecture unchanged and is loaded with Faster-HAND's inference package:

```python
# in a clone of https://github.com/MHHamdan/Faster-HAND
import sys; sys.path.insert(0, "release")
from hand_release.inference import HANDRecognizer
model = HANDRecognizer.from_pretrained("MHamdan/hand-read2016-mixed-page", kv_cache=True)
print(model.read("two_pages.jpg", source_dpi=300).text)
```

## License

The author's own code is MIT ([`LICENSE`](LICENSE)). Files derived from DAN /
VerticalAttentionOCR (Denis Coquenet) are CeCILL-C and carry the upstream notice; see
[`release/NOTICE.md`](release/NOTICE.md). Released weights are CC BY 4.0. READ 2016 is CC BY 4.0
and is not redistributed.
