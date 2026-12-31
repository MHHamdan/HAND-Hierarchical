#!/usr/bin/env bash
# One-time TEST evaluation of the frozen mixed-page models (B1, seeds 0-2) and the fixed-page
# references, same tool and protocol as the VALID screening (protocol s.3).
cd "$(dirname "$0")/.."
for n in p1_B1_flat_s0 p1_B1_flat_s1 p1_B1_flat_s2 ref_e14_page ref_ft_double ref_ft_triple; do
  CUDA_VISIBLE_DEVICES=1 python3 tools/hier_eval.py --run outputs/$n --ckpt best --split test \
    --levels page double_page triple_page --out experiments/results/test_$n --i-am-final-test \
    > experiments/logs/eval_test_$n.log 2>&1
  echo "TEST_DONE $n $?"
done
