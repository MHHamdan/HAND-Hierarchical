#!/usr/bin/env bash
cd "$(dirname "$0")/.."
for v in cov_u cov_stats; do
  CUDA_VISIBLE_DEVICES=1 python3 tools/hier_eval.py --run outputs/p2_B1syn5_flat_s0 --ckpt best --split valid \
    --levels page double_page triple_page quad_page quint_page --no-routing --completion-head outputs/p2_B1syn5_flat_s0/completion_$v.pt \
    --out experiments/results/valid_p2_B1syn5_C2$v > experiments/logs/eval_valid_C2$v.log 2>&1
done
