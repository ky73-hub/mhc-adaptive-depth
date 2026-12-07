# mhc-adaptive-depth

**Adaptive Depth Routing in Hyper-Connected Transformers** (COMP 640 project).

At matched inference-compute budgets, does manifold-constrained Hyper-Connections (mHC)
reduce the accuracy penalty of learned Transformer block skipping relative to standard
residual connections, especially on compositional reasoning chains longer than those
seen in training?

## The 2×2 design

| Residual path | Full computation | Learned block skipping |
|---|---|---|
| Standard | **A** `model.arch=standard` | **B** A + router (`train.stage=router`) |
| mHC (multi-stream) | **C** `model.arch=mhc` | **D** C + router (`train.stage=router`) |

The main comparison is whether the D-vs-C loss is smaller than the B-vs-A loss at the same
measured FLOP budget.

```
standard:              h_next = h + z · F(h)
gated mHC:             X_next = R(X) + z · W(F(P(X)))           model.skip_path=mix
identity ablation:     X_next = z · (R(X) + W(F(P(X)))) + (1−z) · X   model.skip_path=identity
```

## Layout

```
src/mhc_adaptive_depth/
  data.py      pointer-chasing generator (fixed-length prompts, single-cycle graphs)
  model.py     standard / mHC layers, Sinkhorn-constrained mixing, per-block routers
  flops.py     analytic inference FLOPs, including mHC and router overhead
  train.py     stage 1: full-compute backbone; stage 2: router adaptation
  evaluate.py  accuracy by hop count, executed blocks, FLOPs, latency per gate setting
  analyze.py   tables, accuracy-vs-FLOPs plots, loss vs. own backbone and 2x2 contrast
configs/       smoke.yaml (CPU, seconds), pilot.yaml (GPU)
scripts/       check_env.py (GPU check), run_2x2.sh (one seed of A–D), eval_2x2.sh (all evaluations for one seed),
               plot_logs.py (training curves, diagnostics)
tests/         pytest suite
```

## Setup

PyTorch is installed first from the index that matches your hardware, then the project.

**WSL / CPU (development):**
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -e ".[dev]"
pytest
```

**Native Ubuntu 24.04 + AMD RX 6600 (ROCm):**
```bash
# 1. Install the ROCm driver stack per AMD's docs, then:
sudo usermod -aG render,video $USER   # log out and back in
# 2. Python env with ROCm PyTorch (take the current index URL from pytorch.org/get-started)
python3 -m venv .venv && source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/rocmX.Y
pip install -e ".[dev]"
# 3. The RX 6600 is gfx1032, which ROCm doesn't officially support; present it as gfx1030
echo 'export HSA_OVERRIDE_GFX_VERSION=10.3.0' >> ~/.bashrc && source ~/.bashrc
python scripts/check_env.py
```
ROCm PyTorch uses the `cuda` device name, so the same code runs on NVIDIA clusters.
On RDNA2, use fp16 autocast (`train.amp=true`, the default); there is no fast bf16.

## Usage

```bash
# End-to-end smoke test (CPU, seconds)
python -m mhc_adaptive_depth.train --config configs/smoke.yaml --out runs/smoke_C --set model.arch=mhc
python -m mhc_adaptive_depth.train --config configs/smoke.yaml --out runs/smoke_D \
  --init-from runs/smoke_C/ckpt.pt --set model.arch=mhc train.stage=router train.compute_penalty=0.1

# One seed of the full 2x2 design
SEED=0 PENALTY=0.05 bash scripts/run_2x2.sh
# Resume a crashed run from its checkpoint (run_2x2.sh does this automatically via scripts/keep_running.sh)
python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/C_mhc_s0 --resume --set model.arch=mhc

# Accuracy-compute points
python -m mhc_adaptive_depth.evaluate --ckpt runs/D_mhc_gated_s0_pen0.05/ckpt.pt --mode hard --thresholds 0.3 0.5 0.7 --out results/D_s0.json
# Baselines at similar budgets: fixed and random skip patterns on the full-compute backbone
python -m mhc_adaptive_depth.evaluate --ckpt runs/C_mhc_s0/ckpt.pt --mode fixed --skip-layers 5 6 7
python -m mhc_adaptive_depth.evaluate --ckpt runs/C_mhc_s0/ckpt.pt --mode random --random-p 0.5 0.75
# Collect evaluation JSONs (each backbone also needs a --mode full evaluation), plot accuracy vs. FLOPs
# per split, and compute each curve's loss vs. its own backbone plus the 2x2 contrast at matched budgets
python -m mhc_adaptive_depth.analyze results/*.json --out results/analysis --budgets 0.5 0.6 0.7 0.8 0.9
```

Each run writes `config.json`, `meta.json` (which backbone a router run started from), `log.jsonl`
(training, periodic evaluation and per-layer diagnostics: Sinkhorn row-sum error and diagonal mass
of H_res for mHC, mean router probability for router runs) and `ckpt.pt`.
Evaluation reports accuracy per hop and per split (`id`, `near`, `far`), the executed-block
fraction, per-layer execution frequency, FLOPs (absolute and relative to the full-compute
backbone) and measured latency.

## Design decisions to revisit after the pilot

- **Hop encoding.** The hop count is unary (`STEP`×k, padded with `NOSTEP` to a fixed length).
  Out-of-distribution hop counts put `STEP` tokens in slots never seen during training.
  That's part of the extrapolation test, but check it isn't the only reason OOD accuracy fails.
- **mHC granularity.** One mHC connection wraps the whole block (attention + MLP). The mHC
  paper wraps each sublayer separately. Per-block wrapping matches the per-block skip decision.
- **Router input.** Mean of the hidden state (streams averaged for mHC) over the whole prompt,
  one decision per sequence per block. The input never contains the answer, so this is causal
  for the answer-only task, but it's not a token-level router.
- **Soft vs. hard gates.** Train with `train.gate_mode=soft`. Report both `soft` and `hard`
  evaluation to measure the gap, and switch to `ste` (straight-through) fine-tuning if the gap is large.
- **FLOPs.** `flops.py` counts matmul work plus mHC/router overhead and ignores norms and
  elementwise ops. Report measured latency alongside it.

## References

1. Raposo et al., *Mixture-of-Depths* (2024).
2. Laitenberger et al., *What Layers When: Learning to Skip Compute in LLMs with Residual Gates* (ICLR 2026).
3. Zhu et al., *Hyper-Connections* (ICLR 2025).
4. Xie et al., *mHC: Manifold-Constrained Hyper-Connections* (2025).
5. *PoLar: Programs of Layers for Reasoning* (2026).
