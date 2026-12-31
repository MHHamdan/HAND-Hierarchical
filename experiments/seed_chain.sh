#!/usr/bin/env bash
# Central comparison (protocol s.5): B1 vs H1-doc, seeds 1 and 2, run as two chains on one GPU.
cd "$(dirname "$0")/.."
chain() {  # chain <gpu> <name-prefix> <extra flags...>
  local gpu=$1 pre=$2; shift 2
  for s in 1 2; do
    experiments/launch.sh $gpu ${pre}_s$s 60 $s --experiment phase1-seeds "$@"
    until grep -qs '"status": "complete"\|"status": "failed"' experiments/registry/*_${pre}_s${s}_*.json; do sleep 120; done
    CUDA_VISIBLE_DEVICES=$gpu python3 tools/hier_eval.py --run outputs/${pre}_s$s --ckpt best --split valid \
      --levels page double_page triple_page quad_page --out experiments/results/valid_${pre}_s$s \
      > experiments/logs/eval_valid_${pre}_s$s.log 2>&1
    [ -d experiments/results/valid_${pre}_s$s/routing ] && python3 tools/routing_analysis.py experiments/results/valid_${pre}_s$s >> experiments/logs/eval_valid_${pre}_s$s.log 2>&1
  done
}
chain 0 p1_B1_flat --notes "B1 seed replicate" &
chain 0 p1_H1doc_gate --arch hier --hier-levels region doc --hier-fusion gate --notes "H1-doc seed replicate" &
wait
