# Handoff: moving to native Ubuntu + AMD RX 6600

Status as of 2026-12-07, written at the end of the WSL (CPU-only) session. Read this first,
then CLAUDE.md and README.md. Update this file as steps get done; delete it once the 2x2
sweep is running and its contents live elsewhere.

## Where things stand

Done on WSL, all on `main`, 44 tests passing:

- Pipeline: data generator, standard and mHC models with per-block routers, training (backbone
  and router stages), evaluation (full / soft / hard / fixed / random), FLOP accounting.
- `analyze.py`: collects `evaluate.py` JSONs, plots accuracy vs. FLOP fraction per split for
  A–D plus fixed/random baselines, and computes loss vs. own backbone and the 2x2 contrast
  (A−B) − (C−D) at matched budgets.
- Training diagnostics in `log.jsonl` under `"diag"`: Sinkhorn row error, H_res diagonal mass,
  stream spread, read/write-weight spread (mHC), mean router probability per layer (router runs).
- `scripts/plot_logs.py`: training curves and per-layer diagnostic plots.

**CPU learnability check (`configs/cpu_check.yaml`: d_model 128, 6 layers, batch 128, lr 1e-3).**
Nothing learned within the CPU budget:

| run | steps | final train loss | held-out accuracy |
|---|---|---|---|
| A, hops 2–5 | 4000 | 3.51 | ≈ 0.06 on id/near/far (chance = 1/16) |
| C, hops 2–5 | 700 (stopped) | 3.91 | ≈ 0.04 |
| A, 1 hop | 1500 | 3.89 | 0.047 |
| C, 1 hop | 1500 | 3.85 | 0.074 |

Loss fell steadily but stayed above ln 16 ≈ 2.77, the loss of "uniform over the 16 prompt
entities", so the models had not even learned that the answer is a prompt entity.
A bug check passed: both architectures memorize one fixed batch of 64 examples to 100% within
50 steps, so data, loss and gradient flow (including through Sinkhorn) work. This looks like the
usual long plateau before a lookup circuit forms, which the CPU could not run long enough to get past.

**Open question: mHC stream symmetry.** All streams start as copies of the embedding, and
`b_pre`, `b_post`, `b_res` are identical per stream; only the input-dependent terms (alpha 0.01
at init) differ. In the 1-hop C run, `stream_spread` rose to ≈ 0.6–0.9% and plateaued, read
weights stayed ≈ uniform (`h_pre_spread` ≤ 0.004), H_res diagonal mass stayed ≈ 0.948. That is
inconclusive because the model never learned. If streams stay near-copies once C learns, C is
effectively A plus overhead and the 2x2 comparison is uninformative. Fixes change the mHC
parameterization: **propose, don't implement** (see "Decisions that need the user").

## Step 1: set up the machine

```bash
# ROCm driver stack per AMD's docs for Ubuntu 24.04, then:
sudo usermod -aG render,video $USER          # log out and back in
rocminfo | grep -i gfx                        # expect gfx1032 (RX 6600)

git clone https://github.com/ky73-hub/mhc-adaptive-depth.git && cd mhc-adaptive-depth
git config user.name ky73-hub
git config user.email 328845885+ky73-hub@users.noreply.github.com
python3 -m venv .venv && source .venv/bin/activate
# Take the current ROCm index URL from pytorch.org/get-started (e.g. .../whl/rocmX.Y)
pip install torch --index-url https://download.pytorch.org/whl/rocmX.Y
pip install -e ".[dev]"                       # includes matplotlib for analysis/plots

echo 'export HSA_OVERRIDE_GFX_VERSION=10.3.0' >> ~/.bashrc && source ~/.bashrc
```

Notes:
- The WSL venv used Python 3.14; on Ubuntu use the system `python3` (3.12), which ROCm wheels support.
- `HSA_OVERRIDE_GFX_VERSION=10.3.0` presents the gfx1032 card as gfx1030, which ROCm supports.
  Without it PyTorch usually doesn't see the GPU or fails at the first kernel.
- Install Python packages with pip inside `.venv`; don't install tools with `curl | sh`.

## Step 2: check the environment

```bash
python scripts/check_env.py     # expect: backend rocm ..., GPU: ... gfx1030/gfx1032, fp16 matmul TFLOP/s,
                                # "scaled_dot_product_attention: ok", "gated mHC forward/backward (amp=True): ok"
python -m pytest -q; echo "exit=$?"     # must be exit=0 (tests run on CPU)
```

If `No GPU visible to PyTorch`: check the override is exported in this shell, the user is in
`render`/`video` (log out/in), and `torch.version.hip` is set (the ROCm wheel, not the CPU one).

Then a GPU smoke run of both architectures (seconds), and note the speed:

```bash
python -m mhc_adaptive_depth.train --config configs/smoke.yaml --out runs/smoke_C --set model.arch=mhc
python -m mhc_adaptive_depth.train --config configs/smoke.yaml --out runs/smoke_D \
  --init-from runs/smoke_C/ckpt.pt --set model.arch=mhc train.stage=router train.compute_penalty=0.1
```

The first line should say `device=cuda backend=rocm ... amp=True`. Watch for NaN/inf losses
under fp16; if they appear, rerun with `--set train.amp=false` to tell an fp16 problem from a model problem.

## Step 3: is the lookup learnable at all? (1-hop backbone, pilot model size)

The question the CPU could not answer. Run long jobs with `nohup ... &` (or tmux), and read
progress from `log.jsonl`, which is flushed every log step (stdout is block-buffered in a file).

```bash
HOP1='train.train_hops=[1]'
SPLITS='task.splits={id: [1, 1], near: [2, 3], far: [4, 5]}'
nohup python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/gpu_hop1/A \
  --set model.arch=standard "$HOP1" "$SPLITS" train.steps=15000 train.eval_every=1000 > runs/gpu_hop1_A.out 2>&1 &
```

The split override exists only to evaluate 1-hop in this diagnostic run; it is not a design change.
Plot with `python scripts/plot_logs.py runs/gpu_hop1/A --out results/gpu_hop1_curves.png`.

Decision rule:
- **1-hop accuracy clearly above chance (e.g. > 0.5) within 15k steps** → go to step 4.
  Also run the same for `model.arch=mhc` (`runs/gpu_hop1/C`) and look at `stream_spread` /
  `h_pre_spread` once it learns (`plot_logs.py --diag`).
- **Still at chance at 15k steps** → first try changes that don't alter what is measured:
  lr (3e-4, 1e-3), batch size, warmup, model size. If those fail too, write up task-design
  proposals for the user (see below). Don't change the task on your own.

## Step 4: pilot backbones A and C (hops 2–5)

```bash
nohup python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/pilot/A --set model.arch=standard > runs/pilot_A.out 2>&1 &
# after A, or concurrently if memory and speed allow:
nohup python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/pilot/C --set model.arch=mhc > runs/pilot_C.out 2>&1 &
python scripts/plot_logs.py runs/pilot/A runs/pilot/C --out results/pilot_curves.png
python scripts/plot_logs.py runs/pilot/C --diag --out results/pilot_C_diag.png
```

What the pilot must establish (report each to the user):
1. Both backbones learn the id split (2–5 hops) well. If not, how many steps or how big a model it takes.
2. near (6–8) and far (9–12) stay clearly harder than id, otherwise there is no extrapolation effect to study.
   README flags that unary hop encoding puts STEP tokens in never-seen slots; check that isn't the only reason OOD fails.
3. In C, whether the streams separate (`stream_spread`, `h_pre_spread` well above their init values) once it learns.
4. Sinkhorn row error stays below the known ≈ 0.03 (`h_res_row_err_max`).
5. Wall-clock per step for A and C, to budget the sweep.

## Step 5: the 2x2 sweep (after the pilot settles config and steps)

```bash
for SEED in 0 1 2; do SEED=$SEED PENALTY=0.05 bash scripts/run_2x2.sh; done   # also other penalties, e.g. 0.02 0.1
# Evaluate: every backbone needs a full-mode evaluation (analyze.py uses it as the reference)
python -m mhc_adaptive_depth.evaluate --ckpt runs/A_standard_s0/ckpt.pt --mode full --out results/A_s0_full.json
python -m mhc_adaptive_depth.evaluate --ckpt runs/A_standard_s0/ckpt.pt --mode random --random-p 0.25 0.5 0.75 --out results/A_s0_random.json
python -m mhc_adaptive_depth.evaluate --ckpt runs/A_standard_s0/ckpt.pt --mode fixed --skip-layers 5 6 7 --out results/A_s0_fixed.json
python -m mhc_adaptive_depth.evaluate --ckpt runs/B_standard_gated_s0_pen0.05/ckpt.pt --mode hard --thresholds 0.3 0.5 0.7 0.9 --out results/B_s0_pen0.05_hard.json
python -m mhc_adaptive_depth.evaluate --ckpt runs/B_standard_gated_s0_pen0.05/ckpt.pt --mode soft --out results/B_s0_pen0.05_soft.json
# ... same for C (as A) and D (as B), per seed and penalty, then:
python -m mhc_adaptive_depth.analyze results/*.json --out results/analysis --budgets 0.5 0.6 0.7 0.8 0.9
```

Run `analyze.py` from the repo root: it pairs router runs to backbones by the checkpoint path
recorded in `init_from`, taken relative to the current directory. Its main outputs are
`results/analysis/acc_vs_flops.png` and the contrast table in `summary.md`.

## Decisions that need the user (propose, don't implement)

Anything that changes what the 2x2 comparison measures: task design (hop encoding, splits,
training hops), model math (gate formulas, mHC parameterization, router input), FLOP accounting.
Pending ones:

- **Stream symmetry fix**, only if the pilot shows C's streams stay near-copies after learning.
  Options: Hyper-Connections-style init where layer k reads mainly from stream k mod n (check
  what the mHC paper does before citing it); per-stream embedding offsets.
- **Task-design changes**, only if the 1-hop / pilot runs stay at chance after reasonable lr and
  batch-size tuning: include 1-hop in `train_hops` or a hop curriculum; fewer links (e.g. 8);
  supervision of intermediate hops.
- **Budget axis in analysis**: default is the FLOP fraction of each model's own full-compute
  backbone; `--x mflops` gives absolute FLOPs (mHC's full compute costs more than standard's).
  Confirm which one the main result uses.

## Known gaps

- `evaluate.py` runs without autocast, so its measured latency is fp32 even though training uses fp16.
- The CPU runs above used code from before the stream diagnostics for the hops 2–5 runs; only
  the 1-hop C run logged `stream_spread`.
- Presentation (21 min, no report) date not recorded yet: ask, since it sets how many seeds and
  penalties the sweep can afford.
