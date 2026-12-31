# Experimental protocol (RED-I) — fixed before any screening result was seen

Written 2026-10-03, before the first Phase-1 run. Changes after that date are appended in
section 9 with the reason; nothing above section 9 is edited after results exist.

## 1. Question and order of tests

1. Does the fixed-page model fail across page counts? (B0, and the HAND-Decoding sequentially
   adapted double/triple models, re-evaluated with the same tool.)
2. Does mixed 1/2/3-page training ALONE give one model that reads 1, 2 and 3 pages and stops
   correctly? (B1: flat architecture + mixed training + ordinary EOS.)
3. Does a hierarchical visual memory add anything beyond mixed training? (H1-V variants vs B1,
   same initialisation, data, schedule and number of samples.)
4. Only if 2 leaves measurable stopping errors: a completion mechanism.
5. Only after an architecture is selected: shared K/V, speculative heads, other corpora.

## 2. Common training recipe (every Phase-1 run)

| item | value |
|---|---|
| initialisation | e14 page model, `best_3580.pt`, sha256 d94af141...632f5f (1,258,600 samples) |
| data | `READ_2016_mixed_page_sem_dan` train: 350 single + 169 double + 116 triple real documents |
| synthetic | typed READ pages, page count uniform in {1,2,3}, 5->30 lines/page (curr-step 100), ratio 0.5 -> 0.2 over 20k samples |
| augmentation | inherited `aug_config(0.9, 0.1)` |
| input normalisation | pinned to e14's training statistics (configs/baseline/e14_norm.json) |
| optimiser | Adam 1e-4, batch 1, grad clip 1.0, AMP, teacher-forcing error 0.2 (inherited) |
| budget | 60 epochs x 635 = 38,100 samples (Phase 1) |
| validation | mixed valid (50 + 24 + 16 = 90 documents), every 5 epochs, focus metric CER; best checkpoint kept |
| seed | 0 in Phase 1; 3 seeds (0, 1, 2) for the finalists |

Hierarchical runs differ ONLY in `--arch hier` and the `--hier-*` flags. Their training-time
cross-attention uses PyTorch's fused SDPA (memory); the flat run uses the inherited explicit
attention. Both compute the same function (tests/test_hierarchical.py::test_sdpa_*).

## 3. Evaluation (tools/hier_eval.py)

Greedy, batch 1, cached visual K/V, fp16 autocast, token budget 3000/6000/9000, line cap 1000,
per-line cap 150, 2 warm-up documents. Separately on the page, double and triple splits.
Reported: CER, WER, LOER, mAP-CER (harness MetricManager), page-count confusion
(reference vs number of opening page tokens), under/over-generation, stop reasons, mean
length ratio, latency, peak memory, parameters.

Test-set discipline: model selection uses VALID only. The test split is opened once per
frozen model (`--split test --i-am-final-test`). B0 and the HAND-Decoding adapted models are
existing published references and may be evaluated on test for the baseline rows.

## 4. Phase-1 candidates

| id | architecture | levels | fusion |
|---|---|---|---|
| B1 | flat (inherited) | region | - |
| H1 | hierarchical | local + region + doc | per-token softmax gate per layer |
| H1-cat | hierarchical | local + region + doc | single softmax over the union (level embeddings) |
| H1-doc | hierarchical | region + doc | gate |
| H1-loc | hierarchical | local + region | gate |

H3 ("structure-aware routing") has the same formulation as H1's gate; it is treated as the
routing ANALYSIS of H1, not a separate model, unless that analysis motivates a variant.
H2 (coarse-to-fine) is run only if some H1 variant beats B1 (escalation order).

## 5. Decision rules (on VALID)

Primary capability metric: page-count accuracy over the 90 valid documents; primary
recognition metric: CER over all 90 (character-weighted), plus per-level CER.

- B1 "solves" variable-page reading if page-count accuracy >= 0.95 on each of the three levels
  and per-level CER is within 0.5 pp of the level-specific references (e14 on single pages,
  HAND-Decoding adapted models on double/triple). Then no completion module is built.
- A hierarchical candidate is promoted only if, against B1 at equal samples, it improves
  valid CER by more than 0.12 pp (the smallest effect three seeds resolve on this valid split,
  HAND-Decoding docs/reproducibility.md s.5) or improves page-count accuracy, without
  latency > +50 % or memory > 2x. A gain at one seed is confirmed with seeds 1 and 2 before
  it is believed.
- Kill: NaN/unstable loss, valid CER > B1 + 1 pp at the same epoch, routing collapse to one
  level with no gain, inability to decode a page count.

## 6. Statistics

Per-document paired bootstrap (10,000 resamples, documents as units) for CER differences
between two models on the same split; seed mean +- sd for finalists. No test is run on a
comparison that was not listed here first.

## 7. Known limits stated in advance

Valid has 16 triple documents (test 16); triple pages are this project's own construction
(consecutive scans), not an external benchmark. Fine-tuning from a flat page model favours
the flat architecture (its weights were trained for it); a from-scratch comparison is out of
the compute budget and is named as a limitation unless Phase 2 makes room for it.

## 8. Compute

Every run is logged in docs/research/compute_ledger.md (GPU, hours, samples, peak memory).

## 9. Amendments

- A1 (2026-10-03, before any Phase-1 result): added a 4-page STRESS set
  (`READ_2016_quad_page_sem_dan`, valid 12 / test 12, tools/build_quad_page_dataset.py), never
  used for training or selection. Purpose: does a model trained on 1-3 pages learn to read until
  the content is exhausted, or a 1-3 page-count prior? Reported as page-count confusion and CER;
  token budget 12,000. Images are re-encoded JPEG (quality 95) from the formatted single pages.
- A2 (same time): in-training validation now uses the cached visual K/V path
  (trainer_std_hand.py; token-identical). Applied before the Phase-1 launch; only the smoke runs validated uncached;
  only speed differs.
- A3 (after the first two Phase-1 results, both showing a 3-page ceiling on the 4-page set):
  two extrapolation controls, flat architecture, same recipe/budget: (i) p1_B1x12 trained on
  1-2 real + 1-2 synthetic pages (evaluated on 3 and 4 pages); (ii) p2_B1syn5 trained on 1-3
  real + 1-5 synthetic pages. The 4-page set stays evaluation-only. Hypothesis written before
  either result: the ceiling equals the largest page count seen in training, synthetic pages
  included.
- A4 (after the C2 result on the 4-page VALID set, which has now informed design decisions):
  a 5-page stress set (READ_2016_quint_page_sem_dan, 10 valid / 10 test, same construction)
  is added as FRESH extrapolation evidence. Confirmation of the completion mechanism uses the
  5-page valid set and, once frozen, the 4- and 5-page TEST sets. Head variants are fixed to
  C2-cov (selected) and C2-full (reported as the ablation); no further head design is tuned on
  4- or 5-page data.
