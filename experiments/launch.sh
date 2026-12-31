#!/usr/bin/env bash
# Launch one Phase-1/2 training run with the common recipe of docs/research/protocol.md s.2.
#   experiments/launch.sh <gpu> <output-name> <epochs> <seed> [extra train.py flags...]
# Logs to experiments/logs/<output-name>.log; resumable with the same command + --resume.
set -euo pipefail
cd "$(dirname "$0")/.."
GPU=$1; OUT=$2; EPOCHS=$3; SEED=$4; shift 4
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
CUDA_VISIBLE_DEVICES=$GPU nohup python3 hand_v2/train.py \
  --dataset READ_2016 --level mixed_page --variant _sem_dan --encoder fcn \
  --init-from weights/e14_page_best_3580.pt --norm-stats configs/baseline/e14_norm.json \
  --no-hand-encoding --additional-tokens 1 --batch-size 1 --lr 1e-4 --fonts-dir fonts_dan_read \
  --curr-step 100 --syn-min-lines 5 --syn-max-lines 30 --syn-init-proba 0.5 --syn-end-proba 0.2 \
  --syn-proba-steps 20000 --start-valid-from-steps 0 --workers 4 --max-line-pred 300 \
  --eval-interval 5 --max-hours 48 --max-epochs "$EPOCHS" --seed "$SEED" \
  --output "$OUT" "$@" >> "experiments/logs/$OUT.log" 2>&1 &
echo "$OUT pid $! gpu $GPU"
