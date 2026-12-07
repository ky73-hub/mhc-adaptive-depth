#!/usr/bin/env bash
# Every evaluation analyze.py needs for one seed and penalty of the 2x2 design:
#   A, C: full compute (the reference), random skipping, fixed skipping of the last k blocks
#   B, D: hard gates at several thresholds, and soft gates (to report the soft-hard gap)
# Run from the repo root after scripts/run_2x2.sh, e.g.
#   SEED=0 PENALTY=0.05 bash scripts/eval_2x2.sh
#   python -m mhc_adaptive_depth.analyze results/*.json --out results/analysis
set -euo pipefail

SEED=${SEED:-0}
PENALTY=${PENALTY:-0.05}
OUT=${OUT:-runs}
RES=${RES:-results}
N=${N:-1000}                                  # examples per hop
THRESHOLDS=${THRESHOLDS:-"0.3 0.5 0.7 0.8 0.9 0.95"}
RANDOM_P=${RANDOM_P:-"0.25 0.5 0.75"}
FIXED_MAX=${FIXED_MAX:-4}                     # fixed baselines skip the last 1..FIXED_MAX blocks

ev() { python -m mhc_adaptive_depth.evaluate --n "$N" "$@"; }
mkdir -p "$RES"

for cell in A_standard C_mhc; do
  ckpt="$OUT/${cell}_s$SEED/ckpt.pt"
  tag="${cell%%_*}_s$SEED"
  # Backbone evaluations depend only on the seed: skip them if a previous penalty already made them.
  [ -f "$RES/${tag}_full.json" ] || ev --ckpt "$ckpt" --mode full --out "$RES/${tag}_full.json"
  [ -f "$RES/${tag}_random.json" ] || ev --ckpt "$ckpt" --mode random --random-p $RANDOM_P --out "$RES/${tag}_random.json"
  L=$(python -c "import json,sys; print(json.load(open(sys.argv[1]))['model']['n_layers'])" "$OUT/${cell}_s$SEED/config.json")
  for k in $(seq 1 "$FIXED_MAX"); do
    [ -f "$RES/${tag}_fixed_last$k.json" ] || ev --ckpt "$ckpt" --mode fixed --skip-layers $(seq $((L - k)) $((L - 1))) \
      --out "$RES/${tag}_fixed_last$k.json"
  done
done

for cell in B_standard_gated D_mhc_gated; do
  ckpt="$OUT/${cell}_s${SEED}_pen$PENALTY/ckpt.pt"
  tag="${cell%%_*}_s${SEED}_pen$PENALTY"
  ev --ckpt "$ckpt" --mode hard --thresholds $THRESHOLDS --out "$RES/${tag}_hard.json"
  ev --ckpt "$ckpt" --mode soft --out "$RES/${tag}_soft.json"
done
