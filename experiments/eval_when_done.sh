#!/usr/bin/env bash
# Wait for a training run to finish, then evaluate its best checkpoint on VALID
# (page, double, triple, and the 4-page stress set).   eval_when_done.sh <run> <gpu>
cd "$(dirname "$0")/.."
RUN=$1; GPU=$2
until grep -qs '"status": "complete"\|"status": "failed"' experiments/registry/*_${RUN}_*.json; do sleep 120; done
CUDA_VISIBLE_DEVICES=$GPU python3 tools/hier_eval.py --run outputs/$RUN --ckpt best --split valid \
  --levels page double_page triple_page quad_page --out experiments/results/valid_$RUN \
  > experiments/logs/eval_valid_$RUN.log 2>&1
[ -d experiments/results/valid_$RUN/routing ] && python3 tools/routing_analysis.py experiments/results/valid_$RUN >> experiments/logs/eval_valid_$RUN.log 2>&1
echo "EVAL_DONE $RUN"
