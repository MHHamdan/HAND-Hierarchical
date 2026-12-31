#!/usr/bin/env bash
# Fixed-page references on VALID (B0 = e14 page model; HAND-Decoding sequentially adapted models).
cd "$(dirname "$0")/.."
for n in ref_e14_page ref_ft_double ref_ft_triple; do
  CUDA_VISIBLE_DEVICES=1 python3 tools/hier_eval.py --run outputs/$n --ckpt best --split valid \
    --out experiments/results/valid_$n > experiments/logs/eval_valid_$n.log 2>&1
done
