# CLAUDE.md

COMP 640 research project: at matched inference FLOPs, does mHC (multi-stream residuals mixed by
Sinkhorn-constrained matrices) lose less accuracy than standard residuals when a learned router
skips Transformer blocks, especially on pointer-chasing chains longer than those seen in training?
README.md has the layout, usage and the open design decisions.

**Current status: read the top of HANDOFF.md first.** As of 2026-12-09 the experiments are finished and
the results final (`docs/RESULTS.md`); what remains is the recorded talk (`docs/TALK_PLAN.md`).

## Setup and tests

```bash
source .venv/bin/activate          # Python 3.14, CPU-only PyTorch (WSL dev box)
pip install -e ".[dev]"            # after installing torch from the right index (see README)
python -m pytest -q                # full suite, a few seconds on CPU
```

- Install packages with `pip` inside the venv. Do not install tools with `curl | sh`.
- The real experiments run on native Ubuntu 24.04 with an AMD RX 6600 (ROCm,
  `HSA_OVERRIDE_GFX_VERSION=10.3.0`, fp16 autocast, no bf16). Keep all code device-agnostic:
  ROCm PyTorch uses the `cuda` device name, so use `utils.get_device` and never hard-code a device.
- The project uses only procedurally generated data (`data.py`). Do not add external datasets.

## The 2x2 design as config settings

| Cell | What | Settings |
|---|---|---|
| A | standard, full compute | `model.arch=standard` (stage `backbone`) |
| B | A + router | `model.arch=standard train.stage=router train.compute_penalty=λ`, `--init-from` A's `ckpt.pt` |
| C | mHC, full compute | `model.arch=mhc` (stage `backbone`) |
| D | C + router | `model.arch=mhc train.stage=router train.compute_penalty=λ`, `--init-from` C's `ckpt.pt` |

`train.stage=router` sets `model.gated=True` (see `config.finalize`). B and D must use the same
adaptation procedure (penalty, steps, lr, gate mode); `scripts/run_2x2.sh` runs one seed of all four.
The main test is D-vs-C loss against B-vs-A loss at the same measured FLOP budget, not D vs. B.
Fixed-skip and random-skip baselines come from `evaluate.py --mode fixed|random` on A and C.
`analyze.py` pairs B and D with their backbones through `init_from` (checkpoint / `meta.json`) and
needs a `--mode full` evaluation of every backbone; its contrast is loss(standard) − loss(mHC),
paired by seed (> 0 means mHC loses less).

## Conventions

- **Config overrides**: `--set section.key=value ...` (sections `task`, `model`, `train`; values
  are parsed as YAML). Unknown keys are errors. Start from `configs/smoke.yaml` or `configs/pilot.yaml`.
- **Precision**: the residual stream stays fp32 (embeddings are fp32; block outputs are added to it,
  and sparse paths cast back to the stream's dtype). All mHC coefficient math (normalization, H_pre,
  H_post, H_res, Sinkhorn, stream mixing) runs in fp32 under autocast via `model._fp32`.
  Only the block transform F runs in fp16 under autocast.
- **Outputs**: runs go to `runs/<name>/` (`config.json`, `log.jsonl`, `ckpt.pt`), evaluation JSON
  and analysis to `results/`. Checkpoints (`*.pt`) are never committed. Exception decided by the user
  on 2026-12-09: the final sweep's results (`results_slots*/`), `logs/` and run metadata
  (`log.jsonl`, `config.json`, `meta.json` under `runs*/`) are committed so the slides can be made on
  another machine (see `.gitignore`). The repo is public: keep absolute home paths out of committed
  files (`analyze.py` writes repo-relative paths).
- **Changes that need the user's approval first** (write a proposal instead of editing): anything
  that changes what the 2x2 comparison measures, i.e. the task design (hop encoding, splits), the
  model math (gate formulas, mHC parameterization, router input) or the FLOP accounting.

## Committing

pytest must pass before every commit. Decide on pytest's exit code, not on its output:

```bash
python -m pytest -q; echo "exit=$?"     # commit only if exit=0
```

Never pipe pytest through `tail`, `head` or `grep` when deciding whether to commit: the pipeline's
exit code is the last command's, so a failing suite looks like success. Make small commits with
clear messages, and push to `origin main` once the tests pass.

## Known issues

- Sinkhorn with sharp logits converges slowly at `sinkhorn_iters=20`: row sums can be off by about
  0.03 (columns are exact because the column step runs last). Training logs per-layer
  diagnostics on every `log_every` step under `"diag"` in `log.jsonl`: `h_res_row_err_max/mean`,
  `h_res_diag_mass` (trace(H_res)/n: 1 = identity, 1/n = uniform) and, for router runs, `gate_prob`
  (mean router probability). They are read-only (`model.set_diagnostics` / `pop_diagnostics`).
- Stream symmetry: all mHC streams start as copies of the embedding and every static coefficient
  (`b_pre`, `b_post`, `b_res`) is the same for each stream; only the input-dependent terms
  (`alpha` = 0.01 at init) differ per stream. If the streams never separate, C is effectively A plus
  overhead. Watch `stream_spread` (relative distance of each stream from the mean stream) and
  `h_pre_spread` / `h_post_spread` (how differently streams are read and written) in the diagnostics.
  Changing the initialization changes the mHC parameterization: propose it, don't just do it.
  Final sweep: the streams do separate in every seed (`docs/figures/findings/mhc_streams.png`).
