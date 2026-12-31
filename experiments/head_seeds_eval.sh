#!/usr/bin/env bash
# Head-seed replicates (base p2_B1syn5_flat_s0 fixed) on the 4- and 5-page VALID stress sets.
cd "$(dirname "$0")/.."
for v in cov full; do for s in 1 2; do
  CUDA_VISIBLE_DEVICES=1 python3 tools/hier_eval.py --run outputs/p2_B1syn5_flat_s0 --ckpt best --split valid \
    --levels quad_page quint_page --no-routing --completion-head outputs/p2_B1syn5_flat_s0/completion_${v}_hs$s.pt \
    --out experiments/results/valid45_p2_B1syn5_C2${v}_hs$s > experiments/logs/eval_valid45_C2${v}_hs$s.log 2>&1
done; done
