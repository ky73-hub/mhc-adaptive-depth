"""Analytic inference-FLOP accounting (forward pass, 1 multiply-add = 2 FLOPs).

Counts the matmul-dominated work, including the mHC and router overheads that
make a skipped block cheaper but not free. Norms, softmax and elementwise ops are
ignored except Sinkhorn, which is approximated. Report measured latency alongside
these numbers; they are a hardware-independent budget, not a wall-clock proxy.
"""

from __future__ import annotations

import torch

from .model import ModelConfig


def block_flops(cfg: ModelConfig, T: int) -> int:
    """F: attention + MLP for one sequence of length T."""
    d, r = cfg.d_model, cfg.mlp_ratio
    projections = 2 * T * 4 * d * d  # q, k, v, out
    mlp = 2 * T * 2 * r * d * d
    attention = 2 * 2 * d * (T * (T + 1) // 2)  # QK^T and AV over causal pairs
    return projections + mlp + attention


def mhc_mix_flops(cfg: ModelConfig, T: int) -> int:
    """R: H_res projection, Sinkhorn (approximate) and stream mixing."""
    n, d = cfg.n_streams, cfg.d_model
    proj = 2 * n * d * n * n
    sinkhorn = cfg.sinkhorn_iters * 4 * n * n
    mixing = 2 * n * n * d
    return T * (proj + sinkhorn + mixing)


def mhc_read_write_flops(cfg: ModelConfig, T: int) -> int:
    """P and W: H_pre / H_post projections plus the read and write contractions."""
    n, d = cfg.n_streams, cfg.d_model
    return T * (2 * n * d * 2 * n + 2 * 2 * n * d)


def router_flops(cfg: ModelConfig, T: int) -> int:
    return T * cfg.d_model + 2 * cfg.d_model


def head_flops(cfg: ModelConfig) -> int:
    return 2 * cfg.d_model * cfg.vocab_size  # answer position only


def inference_flops(cfg: ModelConfig, T: int, executed: torch.Tensor, router_used: bool) -> torch.Tensor:
    """FLOPs per example. ``executed`` is [B, L] with 1.0 where F was computed."""
    per_executed = block_flops(cfg, T)
    per_layer = 0
    if cfg.arch == "mhc":
        per_executed += mhc_read_write_flops(cfg, T)
        if cfg.skip_path == "mix":
            per_layer += mhc_mix_flops(cfg, T)
        else:
            per_executed += mhc_mix_flops(cfg, T)
    if router_used:
        per_layer += router_flops(cfg, T)
    executed = executed.double()
    return executed.sum(dim=1) * per_executed + executed.shape[1] * per_layer + head_flops(cfg)


def full_flops(cfg: ModelConfig, T: int) -> float:
    """FLOPs of the same backbone with every block executed and no router."""
    return float(inference_flops(cfg, T, torch.ones(1, cfg.n_layers), router_used=False)[0])
