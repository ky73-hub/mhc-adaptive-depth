# Handoff

## Current status (Wed 2026-12-09, evening, WSL): everything but the slides is done

- **Compute is finished; results are final** (10 seeds, 3 penalties): `docs/RESULTS.md`. Checkpoints stay
  on the Ubuntu machine; nothing else needs them.
- **Verified on WSL after `git pull`:** tests pass; `analyze.py` reproduces `results_slots/analysis/`
  exactly from the committed JSONs (needs `--budgets 0.6 0.7 0.8 0.9`, now in RESULTS.md's commands);
  `make_figures.py` reproduces the main figures.
- **Figures for the talk:** `docs/figures/main/` (headline, accuracy vs. compute, block usage, backbone
  curves; `acc_vs_flops_id.png` now draws each router as a staircase instead of interpolating across
  the cliffs) and `docs/figures/findings/` (`scripts/make_findings_figures.py`: plateau of the old task,
  length generalization, mHC stream separation, frozen-backbone gates).
- **Stream-symmetry question answered:** the mHC streams separate in every seed (stream spread ≈ 0.43,
  read/write-weight spread ≈ 0.20/0.29 at 20k steps, ≈ 0 at init). No initialization change needed.
- **Slide plan:** `docs/TALK_PLAN.md`, one entry per slide with the figure, numbers and talking points,
  in the course's section timings, plus backup slides and likely questions.
- Plan: slides Thu 2026-12-10, recording Fri 2026-12-11. No open decisions.

The rest of this file is the history of the GPU session, kept for reference.

## History: the move to native Ubuntu + AMD RX 6600 (from Mon 2026-12-07)

## Deadline: the presentation is recorded by Friday 2026-12-11

21 minutes, no written report (intro 3', models and datasets 4', methodology 6', experiments 7',
conclusion 1'). Results must be final by Thursday evening, so every GPU hour counts:

| when | goal |
|---|---|
| Mon night / Tue morning | Steps 1–2: machine set up, `check_env.py` passes, smoke runs; measure s/step for A and C |
| Tue | Step 3: launch the pilot backbones A and C, which **are** the sweep's seed-0 backbones, plus the 1-hop check alongside |
| Tue night | Cutoff: if A's id accuracy is still at chance, apply the pre-approved fallback (add 1-hop to training, see "Decisions") |
| Wed | Step 4: routers B and D for seed 0, evaluate, analyze → first complete 2x2 result. Start seed 1 |
| Thu | More seeds if time allows, final analysis and figures, slides |
| Fri | Record |

Priorities if time runs short: one complete seed of A–D with the threshold sweep beats several
half-finished seeds; then more seeds at one penalty; a second penalty comes last. A clear partial
result (e.g. "backbones learn id but not OOD; streams stay symmetric") is still presentable:
keep every curve and diagnostic plot.

## Native Ubuntu session log (Mon 2026-12-07 evening)

Steps 1–2 are done. The machine (Ubuntu 24.04.4, kernel 7.0, RX 6600 = gfx1032, 8 GiB, system ROCm
7.1.1, user already in `render`/`video`) runs `torch 2.13.0+rocm7.1` in `.venv` (Python 3.12).
`check_env.py` passes (reports gfx1030 via the override; fp32 6.8, fp16 13.5 TFLOP/s), 44 tests pass,
GPU smoke runs of C and D are fine (no NaN under fp16). Commits go out as `ky73-hub` (repo-local git
config; the remote URL carries `ky73-hub@` so `gh` uses that account's token).

Setup lessons:
- The ROCm torch wheel is 5.9 GB and unpacks to 13 GB. `/` is a 100 GB partition, so the first
  install hit "No space left on device" (and left a half-installed torch). Install with `--no-cache-dir`.
- Do **not** set `PYTORCH_HIP_ALLOC_CONF=expandable_segments:True`: the process spins at 100% CPU
  and never reaches step 0.
- GPU memory per pilot-size run: standard ≈ 2.7–3.1 GB, mHC ≈ 5.1 GB (fp32 multi-stream activations).
  Two standard runs, or one standard + one mHC, fit; two standard + one mHC run out of memory.
- Non-interactive shells (e.g. scripts started from tools) do not read `~/.bashrc`: without
  `export HSA_OVERRIDE_GFX_VERSION=10.3.0` torch segfaults on the GPU. The queue inherits it.
- `pkill -f <pattern>` from a shell whose own command line contains the pattern kills that shell: kill by PID.
- **Do not run CPU training jobs next to GPU jobs.** On 2026-12-07 two CPU probes plus two GPU runs pushed
  the 16 GB machine into swap (17:50–18:00); both GPU runs then froze (100% CPU, no progress, no kernel
  errors) for 56 minutes until the CPU probes exited. `keep_running.sh` now kills and resumes a run whose
  `log.jsonl` has not changed for `STALL_MIN` minutes (default 15).

Speed (s/step at pilot size, batch 256): A 0.19 alone / 0.22 shared; C 0.48 alone / 0.93 next to an A.
So a 20k-step backbone is ≈ 65–75 min for A and ≈ 2.7 h for C alone; one seed of A–D ≈ 5 GPU-hours.

Pilot status: A (`runs/A_standard_s0`, hops 2–5) plateaued: by step 5000 the loss was ≈ 2.91 (just above
ln 16) and id accuracy was at chance (0.05–0.06), as on CPU. C (hops 2–5) was stopped at step 1500 (also at
chance) to free the GPU for the pre-approved fallback, `configs/pilot_fb.yaml` (train hops 1–5, eval splits
unchanged), started as `runs_fb/A_standard_s0` while A keeps running in case its plateau breaks.
If adopted, all fallback runs go under `runs_fb/` (`OUT=runs_fb CONFIG=configs/pilot_fb.yaml` for the scripts).
Update: the hops 2–5 A was stopped at step 7150, still at chance (kept as
`runs/A_standard_s0_stopped_hops2-5` for the slides); `runs_fb/C_mhc_s0` was started in its slot so that,
if the fallback works, the slowest backbone is already under way.

Crash safety (added while the user was away): `train.py --resume` continues a run from `ckpt.pt`
(model, optimizer, loss scaler, data-stream RNG; tested to match an uninterrupted run), checkpoints
are written atomically, and `scripts/keep_running.sh` restarts a crashed run from its checkpoint.
`run_2x2.sh` uses it, so re-running the script also skips finished runs. **Before killing a run on
purpose, kill its `keep_running.sh` wrapper first** (`pgrep -af keep_running`), or it restarts the run.

### Mon 2026-12-07, 17:00–18:30: both approved fallbacks triggered

- `runs_fb/A_standard_s0` (train hops 1–5) was still at chance at step 10k (id 0.067, loss 2.85):
  the trigger for the per-hop auxiliary loss was met. Branch `aux-loss` is merged (`train.aux_weight`,
  `configs/pilot_aux.yaml`). Stopped runs are kept with a `_stopped_stepN` suffix.
- GPU now: `runs_aux/A_standard_s0` (pilot_aux, lr 5e-4; launched from the `../mhc-aux` worktree,
  same code as main) and `runs_aux_lr2e-3/A_standard_s0` (pilot_aux with lr 2e-3, allowed knob).
- Diagnosis from CPU probes (scratchpad, not committed): the model copies a token from a *fixed*
  position to the answer position within 100–200 steps, but does not learn a single content-based
  lookup (1 hop) in 3000 steps even with 4 links (stuck at 25% = random among the 4 prompt entities).
  So the bottleneck is forming the induction-style match circuit from one supervised token per
  example, independent of the number of links, not a bug and not model size.

### Mon 2026-12-07, 18:30–19:45: diagnosis of the plateau (GPU probes, scratchpad scripts)

Every run so far stalls at the "uniform over prompt entities" loss (ln 16 ≈ 2.77) and never learns
a single lookup. Probes with the repo's model (d128, 4 layers unless noted), all answer-only:

| probe | result |
|---|---|
| copy token from a fixed position to the answer position | 100% in 100–200 steps |
| textbook induction (repeated random sequence, dense loss, 2 layers) | 100% in 250 steps (solvable by a fixed relative offset) |
| 1 hop, 16 links / 4 links, lr 1e-3 (CPU) | chance after 3000 steps (4 links: stuck at 25%) |
| 1 hop, 16 links, lr 2e-3 / 3e-3, no weight decay, 8000 steps (CPU) | chance |
| 1 hop with RoPE instead of learned positions (branch `probe-rope`, not merged) | chance after 3000 steps |
| 1 hop with 16 queries per prompt (16x denser supervision) | reaches ln 16, no lookup after 2000 steps |
| same, keys and values from disjoint vocabularies (associative-recall style) | same |
| pointer chasing over *positions* (16-slot successor array; answer-only) | first sign of learning: loss 2.56–2.65 < ln 16, 1-hop acc 0.12 at 3000 steps |
| pilot size, aux loss, lr 5e-4 / 2e-3 | chance at 10.7k / 6.8k steps |

Reading: the model, optimizer and loop are fine (position-based attention is learned in a few hundred
steps); content-based lookups have a very long plateau in this setup, which no allowed knob shortened.
A task change is the user's decision (see the options reported to the user on 2026-12-07 evening).

### Mon 2026-12-07, ~19:55: switched to the slot format (the run that learns)

User decision (19:50): switch to pointer chasing over positions if multi-hop learning shows.
`runs_slots/A_standard_s0` (`configs/pilot_slots.yaml`: format slots, 16 slots, train hops 1–5,
aux loss 1.0, pilot model size) left the plateau at once: at step 1000, 2-hop accuracy 0.54
(chance 0.0625), id 0.18, aux loss 1.19. The small probe *without* the aux loss was still slow
(8.5k steps, barely below ln 16), so format + per-hop supervision together are what works.
`runs_slots/C_mhc_s0` started at ~19:56. All old-format runs are stopped (`*_stopped*`).
Slot prompts are 32 tokens (vs 64): C ≈ 0.43 s/step sharing the GPU with A; both together ≈ 4.9 GB.
**From here on the sweep uses `CONFIG=configs/pilot_slots.yaml OUT=runs_slots`.**

Progress at 20:15: A reached 99–100% on id (2–5 hops) by step 7000; C follows the same path a bit
later (2-hop 0.99, 3-hop rising at step 3000). **OOD finding:** A's near/far accuracy fell to 0.00
(below chance 0.0625) once it solved id, i.e. it answers something systematically wrong for 6–12 hops,
most likely ignoring STEP tokens in never-seen slots 6–12 and answering the 5-hop entity (never correct
on a single cycle). This is the unary-encoding risk README flagged. Consequence: near/far are at the
floor for every model, so the skip comparison rests on the id split. Changing the hop encoding is a
task-design decision for the user (not done).

**Sweep queue running** (20:17): `scripts/sweep_queue.py --config configs/pilot_slots.yaml --out runs_slots
--results results_slots --seeds 0 1 2 3 4 --penalty 0.05`, log `logs/sweep_queue.out`, per-job logs
`logs/queue_*.out`; analysis refreshes into `results_slots/analysis/` after each seed. Re-running the
same command resumes. To stop it: kill the queue process, then the `keep_running.sh` wrappers, then the
python runs (by PID).

**Router gates switched from soft to STE (20:57), per the plan in README/proposal ("switch to ste if the
soft-hard gap is large").** The soft-gate B_s0 drove every gate probability to ≈0.03 while keeping soft
accuracy 1.00 (the blocks learned to scale their outputs up), but hard gates collapsed to id 0.02 at 38%
executed: the compute penalty was gamed. Kept as `runs_slots/B_standard_gated_s0_pen0.05_softgates`
(a soft-hard-gap example for the slides). The queue now runs with `--router-set train.gate_mode=ste`
for B and D alike. STE B_s0: hard id 0.998 at 72% executed at step 4000, but noisy at the end
(final checkpoint hard id 0.85 at 72%; gate probabilities sit near the 0.5 threshold and training
oscillated around step 3450). Same procedure for D, so the comparison stays matched.

**Backbones at 20k steps (22:16):** A_s0 id 1.000; C_s0 id 0.960 (C_s1: 0.962), still rising slowly (0.95 at 19k).
mHC learns the slot task more slowly than the standard residual at this size (C_s1 shows the same:
0.83 at 9k vs A ≈ 1.0 by 7k). The 2x2 contrast is relative to each backbone's own full-compute
accuracy, but the weaker C is a caveat: a backbone that is not saturated has less slack to give up
when blocks are skipped. C near/far stays 0.02–0.03 (A: 0.00), also below chance 0.0625.

**D_s0 (STE, 22:56):** hard gates id 0.985 at 73% executed (soft 0.957), stable at the end, unlike
B_s0 (hard 0.851 at 72%). **Sinkhorn, layer 0:** `h_res_row_err_max` = 1.0 (mean 0.05–0.06) in C_s0,
C_s1 and D_s0 from mid-training on; layers 1–6 have max 0.05–0.09, mean ≈ 0.01. A few tokens in
layer 0 get an H_res that is far from doubly stochastic (logits too sharp for 20 iterations). Raising
`sinkhorn_iters` or bounding the logits changes the mHC parameterization: proposal for the user, not
done. Report it as a limitation.

**First 2x2 result, seed 0, penalty 0.05 (23:05)** in `results_slots/analysis/` (queue default,
`--curve all`) and `results_slots/analysis_frontier/` (`--curve frontier`, budgets incl. 0.75; use
this one: B's thresholds are non-monotone, e.g. 0.715 → 0.06, 0.717 → 0.86, 0.75 → 1.00, 0.79 → 0.06,
and `all` interpolates through that zigzag). Id split:
- Learned routers far beat the heuristics at ~73% FLOPs: B 1.00 (threshold 0.3, 0.75 FLOPs),
  D 0.98 (0.73) vs. fixed/random skipping 0.25–0.39 for both families.
- Router contrast loss(A−B) − loss(C−D): +0.027 at budget 0.75 (mHC loses slightly less; D's loss is
  −0.026, i.e. it beats its own backbone). At 0.5–0.7 the contrast (+0.07…+0.83) is an artifact:
  each router curve is a cliff around its one operating point and the budget is interpolated across it.
  Real points at other budgets need more penalties. Queue layout since 05:34 Tue (at most 2 GPU jobs):
  main queue (seeds 0–4, 0.05, finishing seed 4) + `--seeds 0 1 2 --penalty 0.1 --workers 1`
  (`logs/sweep_queue_pen0.1.out`), then the frozen pass below, chained in one shell; a second chain
  waits for the main queue to exit, then runs `--penalty 0.02 --workers 1` (`logs/sweep_queue_pen0.02.out`).
  All with `--router-set train.gate_mode=ste`. Router runs of all penalties on one backbone form one
  B or D curve in analyze.py.
- D is robust to the threshold (0.98 at 0.3 and at 0.5); B is not (1.00 at 0.3, 0.86 at 0.5).
- Random skipping: mHC loses 0.01–0.04 *more* than standard; fixed skipping mixed (−0.06…+0.20).
- near/far: all at or below chance, no signal (see the OOD finding).

**Seeds 0–1 (00:20 Tue) and a confound in the router contrast.** With seed 1 the frontier contrast at
budget 0.75 is +0.104 ± 0.110 (n=2), but most of it is not skipping robustness:
- B_s1 settled at 84% FLOPs (id 0.996 at threshold 0.5), D_s1 at 72% (0.997); at 0.75 B's frontier
  is interpolated across its cliff (0.34 → 0.06, 0.84 → 0.996), so B's "loss" there is an artifact.
- **Router training also fine-tunes the backbone** (`train.freeze_backbone` defaults to False) for
  5k more steps. A is saturated (1.00), C is not (0.96), so D gains from extra training: router
  checkpoints run with every block executed (`evaluate --mode full`, in `results_slots_routerfull/`)
  score B_s0 1.000, B_s1 0.999, D_s0 0.984, D_s1 0.998 vs. backbones A 1.000/1.000, C 0.960/0.962.
  D's negative loss (−0.03) vs. C is that extra training, not skipping.
- Against each router model's own full-compute accuracy, B and D both lose ≈0 on id at their
  operating points (B 0.75–0.84 FLOPs, D 0.72–0.73). So far: **no measurable mHC advantage**;
  both routers keep full accuracy at ~25% fewer FLOPs, the heuristics do not.
- **Proposal for the user (not done, it changes the adaptation procedure for both families):**
  (a) router runs with `train.freeze_backbone=true`, so B/D differ from A/C only by the gates; or
  (b) report loss vs. the router model's own full-compute accuracy as the headline (an analysis
  change); or (c) train backbones to saturation (C needs > 20k steps). (a) is cheap: router runs
  take 15–40 min each.
  Exploratory data for (a) is queued after the 0.02 pass: `--out runs_slots_frozen --results
  results_slots_frozen --seeds 0 1 2 --penalty 0.05 --router-set train.gate_mode=ste
  train.freeze_backbone=true` (log `logs/sweep_queue_frozen.out`); `runs_slots_frozen/` holds symlinks
  to the `runs_slots` backbones. It does not touch the main sweep; delete it if (a) is not chosen.

**Seeds 0–2 (03:15 Tue): candidate headline, compute at full accuracy.** For each router, the lowest
measured FLOP fraction (hard thresholds 0.3–0.95) at which id accuracy stays within 0.01 of that router
model's own full-compute accuracy (`results_slots_routerfull/`):

| seed | backbone A / C | B router-full / D router-full | B min FLOPs | D min FLOPs | B − D |
|---|---|---|---|---|---|
| 0 | 1.000 / 0.958 | 1.000 / 0.984 | 0.75 | 0.73 | +0.02 |
| 1 | 0.998 / 0.964 | 0.999 / 0.998 | 0.84 | 0.72 | +0.12 |
| 2 | 0.999 / 0.995 | 1.000 / 0.995 | 0.81 | 0.64 | +0.17 |
| 3 | 0.858 / 0.889 | 0.929 / 0.987 | 0.90 | 0.52 | +0.39 |
| 4 | 0.991 / 0.958 | 0.998 / 0.964 | 0.81 | 0.67 | +0.15 |

Seed 3 (added 04:35) learned slowly in both families (A 0.86, C 0.89 at 20k), so both routers get the
fine-tuning gain; B_s3 never recovers full accuracy. **All 5 seeds (07:30): mean B − D = +0.17 ± 0.14, 5/5 positive**
(mean min FLOPs B 0.82, D 0.66).
Reproduce with `python scripts/iso_accuracy.py results_slots results_slots_routerfull 0.05`
(after `evaluate.py --mode full` on each router checkpoint into `results_slots_routerfull/`).

**Penalty 0.1 (07:10 Tue): D_s1 collapsed in training.** Fine until step 4000 (hard 0.990 at 70%
FLOPs), then the loss jumped to 2.7 between 4000 and 4500 and even full compute fell to 0.057: the
fine-tuned backbone weights broke (STE gate noise + joint backbone training; B_s0 at 0.05 had a
transient version of this at step 3450 and recovered). Only the final checkpoint is kept, so the
run is unusable. Not rerun (a reseed would be cherry-picking); report it. `iso_accuracy.py` skips
runs whose router-model full-compute accuracy is > 0.10 below the backbone. Another argument for
proposal (a), `freeze_backbone=true`, which cannot break the backbone. Other 0.1 results so far:
D_s0 0.991 at 0.60 FLOPs, B_s0 0.931 at 0.68.

Seeds 0–2: the mHC router keeps full accuracy at ~10 points less compute (mean 0.80 vs 0.70).
Seed 2 has saturated backbones on both sides (no fine-tuning confound). This is an analysis-only
view (same runs, same penalty) and needs the user's OK before it becomes the headline; the
pre-registered matched-budget contrast (frontier, budget 0.75: +0.098 ± 0.079, n=3) points the same
way but is dominated by interpolation across the router cliffs.

## Where things stand (end of WSL session)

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

Plots: [docs/figures/cpu_check/](docs/figures/cpu_check/) (`curves_hops2-5.png`,
`curves_hop1.png`, `diag_hop1_C.png`). Loss fell steadily but stayed above ln 16 ≈ 2.77, the loss of "uniform over the 16 prompt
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

## Step 3: pilot backbones = seed-0 backbones, plus a 1-hop check

The pilot uses the exact sweep config (`configs/pilot.yaml`, seed 0) and writes to the directories
`run_2x2.sh` expects, so the routers can start from these backbones without retraining them. Run long
jobs with `nohup ... &` (or tmux) and read progress from `log.jsonl`, which is flushed every log step.
Several small runs fit on the GPU at once; check memory with `rocm-smi`.

```bash
mkdir -p runs logs
nohup python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/A_standard_s0 \
  --set model.arch=standard train.seed=0 > logs/A_s0.out 2>&1 &
nohup python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/C_mhc_s0 \
  --set model.arch=mhc train.seed=0 > logs/C_s0.out 2>&1 &
# Diagnostic only (the split override just lets eval report 1 hop): is the lookup learnable at all?
nohup python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/diag_hop1_A \
  --set model.arch=standard 'train.train_hops=[1]' 'task.splits={id: [1, 1], near: [2, 3], far: [4, 5]}' \
  train.steps=15000 train.eval_every=1000 > logs/hop1_A.out 2>&1 &

python scripts/plot_logs.py runs/A_standard_s0 runs/C_mhc_s0 --out results/pilot_curves.png
python scripts/plot_logs.py runs/C_mhc_s0 --diag --out results/pilot_C_diag.png
```

Check after the first evals (`eval_every` 1000) and report to the user:
1. Whether A and C learn the id split (2–5 hops); training loss below ln 16 ≈ 2.77 is the first sign.
2. near (6–8) and far (9–12) stay clearly harder than id, otherwise there is no extrapolation effect.
   README flags that the unary hop encoding puts STEP tokens in never-seen slots; check that isn't the only reason OOD fails.
3. In C, whether the streams separate (`stream_spread`, `h_pre_spread` well above their ≈ 0.01 / 0.001 levels) once it learns.
4. Sinkhorn row error stays below the known ≈ 0.03 (`h_res_row_err_max`).
5. Wall-clock per step for A and C, to plan how many seeds fit by Thursday.

If A is still at chance by Tuesday night: apply the pre-approved fallback (add 1-hop to
`train_hops`, see "Decisions"). Changes that don't alter what is measured (lr 3e-4 or 2e-3, warmup,
batch size) are also allowed, but there is little time to try them one at a time.

## Step 4: routers, evaluation, analysis (per seed)

```bash
# Seed 0: backbones exist from step 3, so train only the routers B and D
SEED=0 PENALTY=0.05 SKIP_BACKBONES=1 bash scripts/run_2x2.sh
SEED=0 PENALTY=0.05 bash scripts/eval_2x2.sh       # all evaluations analyze.py needs, into results/
python -m mhc_adaptive_depth.analyze results/*.json --out results/analysis --budgets 0.5 0.6 0.7 0.8 0.9

# Further seeds: full 2x2 including backbones
SEED=1 PENALTY=0.05 bash scripts/run_2x2.sh && SEED=1 PENALTY=0.05 bash scripts/eval_2x2.sh
# A second penalty on an existing seed reuses its backbones
SEED=0 PENALTY=0.1 SKIP_BACKBONES=1 bash scripts/run_2x2.sh && SEED=0 PENALTY=0.1 bash scripts/eval_2x2.sh
```

`eval_2x2.sh` evaluates A and C in full mode (the reference analyze.py needs), with random skipping
(p = 0.25/0.5/0.75) and fixed skipping of the last 1–4 blocks, and B and D at hard thresholds
0.3–0.95 plus soft (all overridable by env vars, see the script header). Run `analyze.py` from the
repo root: it pairs router runs with backbones through the checkpoint path recorded in `init_from`.
Main outputs: `results/analysis/acc_vs_flops.png` and the contrast table in `summary.md`.
If the hard-threshold sweep leaves gaps in the FLOP range, add thresholds rather than penalties: it
needs no training. The whole chain (run_2x2 → eval_2x2 → analyze) was dry-run on CPU with the smoke config.

For the slides, copy final figures into `docs/figures/` (tracked) since `results/` is gitignored.

## Decisions

**Final numbers (Tue 21:45, all runs done: unfrozen routers at penalties 0.05/0.1/0.02, 5 seeds,
router-full references for all 30 checkpoints):** compute at full accuracy, pooled over penalties:
B 0.74, D 0.61, B−D +0.13 ± 0.16, 4/5 seeds (p = 0.38; seed 1 goes the other way, 0.68 vs 0.72).
Per penalty B−D: 0.05 +0.17 (5/5), 0.1 +0.05 (3/4; D_s1 collapsed), 0.02 +0.03 (2/5).
Analysis: `results_slots/analysis/` (pooled) and `results_slots/analysis_pen*/`; figures
`docs/figures/main/` (old penalty-0.05-only figures removed); write-up `docs/RESULTS.md`.

**FINAL, 10 seeds (Wed 2026-12-09 13:20, all runs done, GPU idle): no reliable mHC advantage.**
Compute at full accuracy, pooled over penalties: B 0.71, D 0.67, B−D +0.04 ± 0.19, 7/10 (p = 0.34).
Seeds 0–4: +0.13 (4/5); seeds 5–9 alone: −0.06 ± 0.18 (3/5, one tie). Per penalty: 0.05 +0.08 (8/9),
0.1 +0.05 (6/8), 0.02 −0.02 (2/9). Excluded as collapsed: B_s6@0.02, B_s8@0.1, D_s1@0.1. Learned
routers still beat fixed/random skipping by far; block-usage pattern differs (mHC skips late blocks
more, standard skips blocks 3–4 more) but total compute is the same. `docs/RESULTS.md` and
`docs/figures/main/` are updated with 10 seeds.
Compute is finished. Results, logs and run metadata are now **committed** (user decision, Wed
2026-12-09), so a `git pull` on WSL is enough to rerun `analyze.py` and `scripts/make_figures.py`
(commands in `docs/RESULTS.md`). Checkpoints (`runs_slots/`, 5.9 GB) stay on the Ubuntu machine; the
slides need none of them (every figure comes from the evaluation JSONs and `log.jsonl`). Next: slides
on WSL, from `docs/RESULTS.md` and `docs/figures/main/`.

**Seeds 5–9 (user approved Tue ~21:50; started 21:54):** new A/C backbones plus unfrozen routers at
0.05 → 0.1 → 0.02, then `scripts/routerfull_evals.sh`; one chain (logs `logs/seeds59_*.out`, per-job
logs `logs/seeds59/`). Expected to finish around Wed 13:00–14:00. Configs match seeds 0–4 except the
seed. Seeds were added after seeing the 5-seed results: say so in the write-up and report the 5-seed
and 10-seed numbers side by side. Afterwards rerun the pooled and per-penalty analysis and the figures
(commands in `docs/RESULTS.md`).

**Decided by the user on Tue 2026-12-08 (~17:30), revising the morning's backbone decision:**
headline = the **unfrozen** router runs (`runs_slots/`, reference = `results_slots_routerfull/`);
the frozen-backbone runs are a reported finding ("without adaptation neither backbone can skip").
Queue since ~17:30: frozen 0.02 seed 0 only (as a check), then unfrozen penalty 0.1 (seeds 2–4 left)
and 0.02 for seeds 0–4 (`logs/unfrozen_pen*.out`, per-job logs `logs/unfrozen/`). New router
checkpoints still need `--mode full` evaluations into `results_slots_routerfull/` for the reference.

**Decided by the user on Tue 2026-12-08 (~07:45), after the 5-seed unfrozen sweep:**

- **Headline metric: compute at full accuracy** (`analyze.py` `compute_iso`, top of `summary.md`,
  `iso_accuracy.csv` / `iso_contrast.csv`); the matched-budget contrast stays as a secondary view.
- ~~Router runs freeze the backbone~~ (superseded at ~17:30, see above) (`train.freeze_backbone=true`, B and D alike). Main results:
  `runs_slots_frozen/` (symlinks to the `runs_slots` backbones) and `results_slots_frozen/`. The
  unfrozen router runs in `runs_slots/` are supplementary.
- **6–12-hop failure stays a reported finding**; no hop-encoding change.

Queue since 07:25 Tue: frozen routers for seeds 0–4 at penalty 0.05, then 0.1, then 0.02 (one chained
shell; logs `logs/frozen_pen*.out`, per-job logs `logs/frozen/`). The unfrozen 0.1 and 0.02 passes
were stopped (partial: unfrozen 0.1 has seeds 0–1 evaluated, D_s2/D_s0@0.02 interrupted; resumable).
Write-up draft: `docs/RESULTS.md`; figures: `scripts/make_figures.py` → `docs/figures/{unfrozen,frozen}/`.

**Frozen penalty 0.05, all 5 seeds (Tue 17:10): the routers barely skip anything.**
- Iso min FLOPs: B 1.000 / 0.994 / – / – / – (seeds 2–4 never reach full accuracy at any threshold);
  D 0.997 / 1.000 / 1.000 / 1.000 / 0.925 (mean 0.98). Paired iso contrast only n=2 → no result.
  Matched-budget contrast: noise (e.g. +0.05 ± 0.26 at 0.6). Fixed/random skipping of frozen
  backbones collapses for both families (dropping only block 7 → id 0.17–0.57).
- Mechanism (per-block `gate_prob` in `log.jsonl`): CE is ~0 at the start, so the penalty pulls every
  gate toward 0.5. In B, the block-0 gate crosses 0.5 around step 450, CE jumps to 5–10, and that
  gate's p falls to ~0 and stays there: the sigmoid saturates and STE never recovers it (B_s4: block 0
  = 0.00 from step 500 to 5000, loss ~5). This is a dead router, not the oscillation guessed earlier.
  D routers stay near p≈0.5–0.6 with intermittent spikes and recover (4/5 seeds), but end up keeping
  ~all blocks at threshold 0.5.
- Without backbone adaptation, neither family has blocks it can skip for free; the unfrozen gains
  came from the backbone reorganizing under the gates.
- Lost ~7 GPU hours: the `C_s0_fixed_last4` evaluation hung at 100% CPU from 08:02 to 17:05 (killed;
  the retry finished in 2 min). Watchers must also flag jobs that run far longer than expected.
- 17:07: queue order changed to penalty **0.02 next**, then 0.1 (chain pid in `logs/frozen_chain.out`).
- Frozen penalty 0.02, seed 0 only (then stopped): same picture. B: hard@0.5 id 0.68 at 0.96 FLOPs
  (full accuracy only at 1.00); D: 0.958 at 0.997.
- 17:43–17:45 the unfrozen chain killed itself: `pkill -f '<pattern>'` matched the chain's own bash
  command line. Never pkill -f by a pattern that appears in the calling shell's command; kill by PID.
  Restarted 17:45 from a script file (unfrozen 0.1 → 0.02 → `scripts/routerfull_evals.sh`).
- Router-full references, unfrozen penalty 0.1: B_s0 0.999, B_s1 0.968, D_s0 0.994, D_s1 0.580
  (the collapsed run; excluded by the 0.10 collapse guard).

**Decided by the user on 2026-12-07:**

- **Fallback if the backbone doesn't learn: add 1-hop to training.** If A is still at chance on the
  id split (2–5 hops) by Tuesday night, retrain both backbones with `'train.train_hops=[1,2,3,4,5]'`,
  keeping the evaluation splits unchanged (id 2–5, near 6–8, far 9–12). Use the same setting for A
  and C and for every seed, and say so on the slides. Pre-approved; no need to ask again. Note that
  1-hop alone did not learn on CPU in 1,500 steps either, so this is not guaranteed to work; if it
  fails too, go back to the user (shrinking the task, e.g. num_links 8, was *not* approved).
- **Second fallback (decided 2026-12-07 evening): per-hop auxiliary loss.** If the 1–5 hop
  fallback (`runs_fb/A_standard_s0`) is still at chance on id by about step 10k, add intermediate
  supervision during training: the i-th STEP position also predicts the entity reached after i hops
  (cross-entropy, averaged over the k STEP positions, added to the answer loss). Keep train hops 1–5.
  Evaluation stays answer-only and unchanged; the router input never contains targets. Same setting
  for A–D and every seed; one line on the slides. Not built ahead of time: implement only if needed.
- **Budget axis: FLOP fraction of each model's own full-compute backbone** for the main result
  (`analyze.py` default, `--x frac`). Show absolute FLOPs (`--x mflops`) as a robustness check.
  At pilot size mHC's full compute is 3.9% above standard's (854 vs. 822 MFLOPs per example).

**Still need the user (propose, don't implement).** Anything else that changes what the 2x2
comparison measures: task design (hop encoding, splits, training hops), model math (gate formulas,
mHC parameterization, router input), FLOP accounting. Pending:

- ~~**Stream symmetry fix**~~ not needed: the streams separate in every C seed (see "Current status").
- (Original note) **Stream symmetry fix**, only if the pilot shows C's streams stay near-copies after learning.
  Options: Hyper-Connections-style init where layer k reads mainly from stream k mod n (check
  what the mHC paper does before citing it); per-stream embedding offsets. Given the deadline, it
  may be better to present near-symmetric streams as a finding than to retrain.
- **Further task changes** beyond adding 1-hop (fewer links, curriculum, intermediate-hop supervision).

## Known gaps

- `evaluate.py` runs without autocast, so its measured latency is fp32 even though training uses fp16.
- The CPU runs above used code from before the stream diagnostics for the hops 2–5 runs; only
  the 1-hop C run logged `stream_spread`.
