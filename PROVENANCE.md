# Provenance

This public repository is a **sanitized snapshot** of the private research repository in which
the reported models were trained. Internal planning notes and the private history are not
published; the code is. This file states exactly how the snapshot relates to the code each
reported model was trained with, so the relation can be checked without the private history.

## Snapshot

- Built from private commit `7f65f00` (2026-12-29), the state in which the test evaluation of the
  three mixed-page seeds was run (`experiments/run_test_variable_page.sh`).
- Removed: four internal notes under `docs/research/` (planning log, novelty analysis, baseline
  forensics, an empty compute ledger). Kept: `docs/research/protocol.md`, the experimental
  protocol written before the first run.
- Added: this file, `README.md`, `tools/init_from_release.py`, and the per-run result records
  `experiments/results/*/{summary,per_doc}.json` (no transcriptions; machine paths in two
  tracebacks replaced by placeholders).

## Training runs

Every training run recorded the SHA-256 of every source file it could import (roots `hand/`,
`hand_v2/`, `tools/`; 117 files).

| Seed | Run id | Launched at | Uncommitted changes | Checkpoint (sha256) | Training time |
|---|---|---|---|---|---|
| 0 | `20261003T070318Z_p1_B1_flat_s0` | `312dc07` | yes (in-training validation uses the cached visual K/V; token-identical) | `best_35.pt` (`2f92b221…`) | 8.8 h |
| 1 | `20261003T180905Z_p1_B1_flat_s1` | `312dc07` | yes (as seed 0, plus evaluation and dataset-builder options) | `best_35.pt` (`0fe4fab9…`) | 4.7 h |
| 2 | `20261003T231244Z_p1_B1_flat_s2` | `1f40b03` | no | `best_55.pt` (`ec212c3e…`) | 4.5 h |

Files of this snapshot identical to the recorded training-time file: seed 0 107/117,
seed 1 113/117, seed 2 117/117 (the snapshot equals seed 2's training code exactly).
The files that differ for seeds 0 and 1:

| File | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| `hand/models/hierarchical/stopping.py` | absent | absent | = |
| `tools/build_mixed_page_dataset.py` | ≠ | = | = |
| `tools/build_quad_page_dataset.py` | absent | ≠ | = |
| `tools/compute_ledger.py` | absent | = | = |
| `tools/hier_eval.py` | ≠ | ≠ | = |
| `tools/paired_bootstrap.py` | absent | = | = |
| `tools/routing_analysis.py` | absent | = | = |
| `tools/show_valid.py` | absent | = | = |
| `tools/train_completion_head.py` | absent | absent | = |
| `tools/train_hand.py` | ≠ | = | = |

(`=` identical, `≠` different, `absent` not present at training time.) None of these files is
imported by training except `tools/train_hand.py`, where the difference is argument plumbing:
seed 0 hard-codes `mixed_page_choices = [1, 2, 3]`, seeds 1 and 2 read the same value from a new
flag whose default is `[1, 2, 3]`; no run passed the flag. The model, data pipeline, synthetic
generator, trainer, loss and checkpoint selection (`hand/`, `hand_v2/`) are byte-identical in all
three runs. Same environment for all three: Python 3.11.14, PyTorch 2.9.1+cu128, CUDA 12.8,
cuDNN 9.10.2, `cudnn.deterministic = True`.

## Released weights

`MHamdan/hand-read2016-mixed-page` (Hugging Face; seed 1 on `main`, branches `seed-0`, `seed-1`,
`seed-2`) and `hand-read2016-mixed-page-s{0,1,2}.zip` (GitHub release v1.2.0 of
MHHamdan/Faster-HAND) are exports of the three checkpoints above (weights only, fp32). Each
reproduced, token for token, the test predictions recorded in `experiments/results/`.

## Changes after the snapshot

None of these touches training, evaluation or any recorded result.

- `release/hand_release/inference.py`: `from_pretrained(..., revision=...)` selects a Hugging Face
  branch (ported from Faster-HAND; the seed branches above). Decoding is unchanged.
- `tools/decoding_animation.py`: the static figure names the device the decode ran on instead of
  always printing "CPU".
- Added `demo/` (command-line reader and three READ 2016 example pages), `tools/compare_decoding.py`,
  `tools/make_readme_figures.py`, the README figures in `docs/assets/`, `CITATION.cff`, and the
  Zenodo upload script and metadata (`release/tools/zenodo_upload.py`, `release/zenodo/`).
- Removed `release/MANIFEST.md` and its generator, which described the Faster-HAND tree rather
  than this one.
