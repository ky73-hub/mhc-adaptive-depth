#!/usr/bin/env bash
# Evaluate every finished router checkpoint in RUNS with all blocks executed (--mode full), into
# OUT/{B,D}_s<seed>_pen<p>_full.json. That accuracy is the reference for compute at full accuracy
# (analyze.py compute_iso). Skips results that already exist, so it can be re-run at any time.
# Usage: scripts/routerfull_evals.sh [RUNS=runs_slots] [OUT=results_slots_routerfull]
set -u
RUNS=${1:-runs_slots}
OUT=${2:-results_slots_routerfull}
mkdir -p "$OUT"
for d in "$RUNS"/*_gated_s*_pen*; do
  name=$(basename "$d")
  case "$name" in *softgates*) continue ;; esac
  [ -f "$d/ckpt.pt" ] || continue
  # only finished runs: the last log line reaches the configured number of steps
  steps=$(python -c "import json; print(json.load(open('$d/config.json'))['train']['steps'])")
  last=$(tail -n 50 "$d/log.jsonl" | python -c "import sys, json; print(max(json.loads(l).get('step', 0) for l in sys.stdin))")
  [ "$last" -ge $((steps - 1)) ] || { echo "skip unfinished: $name (step $last of $steps)"; continue; }
  cell=${name:0:1}
  seed=$(echo "$name" | sed -E 's/.*_s([0-9]+)_pen.*/\1/')
  pen=$(echo "$name" | sed -E 's/.*_pen([0-9.]+)$/\1/')
  out="$OUT/${cell}_s${seed}_pen${pen}_full.json"
  [ -f "$out" ] && continue
  echo "eval: $name -> $out"
  [ -n "${DRY:-}" ] && continue
  timeout 20m python -m mhc_adaptive_depth.evaluate --n 1000 --ckpt "$d/ckpt.pt" --mode full --out "$out" \
    || echo "FAILED: $name"
done
echo "routerfull evals finished"
