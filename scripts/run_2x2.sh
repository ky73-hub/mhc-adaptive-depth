#!/usr/bin/env bash
# One seed of the 2x2 design: backbones A (standard) and C (mHC), then routers B and D
# trained with the same adaptation procedure. Override with env vars, e.g.
#   SEED=1 PENALTY=0.1 CONFIG=configs/pilot.yaml bash scripts/run_2x2.sh
set -euo pipefail

CONFIG=${CONFIG:-configs/pilot.yaml}
SEED=${SEED:-0}
PENALTY=${PENALTY:-0.05}
ROUTER_STEPS=${ROUTER_STEPS:-5000}
ROUTER_LR=${ROUTER_LR:-0.0003}
OUT=${OUT:-runs}

train() { python -m mhc_adaptive_depth.train --config "$CONFIG" "$@"; }
router_args=(train.stage=router "train.compute_penalty=$PENALTY" "train.steps=$ROUTER_STEPS" "train.lr=$ROUTER_LR" "train.seed=$SEED")

train --out "$OUT/A_standard_s$SEED" --set model.arch=standard "train.seed=$SEED"
train --out "$OUT/C_mhc_s$SEED"      --set model.arch=mhc      "train.seed=$SEED"
train --out "$OUT/B_standard_gated_s${SEED}_pen$PENALTY" --init-from "$OUT/A_standard_s$SEED/ckpt.pt" \
  --set model.arch=standard "${router_args[@]}"
train --out "$OUT/D_mhc_gated_s${SEED}_pen$PENALTY" --init-from "$OUT/C_mhc_s$SEED/ckpt.pt" \
  --set model.arch=mhc "${router_args[@]}"
