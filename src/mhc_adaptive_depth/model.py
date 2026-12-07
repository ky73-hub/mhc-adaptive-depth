"""Decoder-only Transformers with standard or mHC residual paths and per-block skipping.

The four cells of the 2x2 design are configurations of one class:

    A. standard, full compute   arch="standard", gated=False
    B. gated standard           arch="standard", gated=True
    C. mHC, full compute        arch="mhc",      gated=False
    D. gated mHC                arch="mhc",      gated=True

Per-block updates (z is the execute/skip decision for the whole block):

    standard:            h_next = h + z * F(h)
    mHC, skip_path=mix:  X_next = R(X) + z * W(F(P(X)))
    mHC, skip_path=identity (ablation):
                         X_next = z * (R(X) + W(F(P(X)))) + (1 - z) * X

F is the expensive attention + MLP computation, returned as an update. P (read),
W (write) and R (residual mixing) follow mHC (Xie et al., 2025): token-dependent
coefficients from a normalized view of all streams; R is projected onto the
doubly stochastic matrices with Sinkhorn-Knopp. Unlike the paper, which wraps each
sublayer, one connection wraps the whole block, so a skip omits attention and MLP
together (matches the proposal's per-block decision).
"""

from __future__ import annotations

import contextlib
import math
from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F

GATE_MODES = ("full", "soft", "ste", "hard", "fixed", "random")


@dataclass
class ModelConfig:
    vocab_size: int = 0  # filled in from the task
    max_seq_len: int = 0  # filled in from the task
    d_model: int = 256
    n_layers: int = 8
    n_heads: int = 8
    mlp_ratio: int = 4
    dropout: float = 0.0
    arch: str = "standard"  # "standard" | "mhc"
    # mHC
    n_streams: int = 4
    sinkhorn_iters: int = 20
    res_init_diag: float = 4.0  # R starts close to the identity
    coeff_alpha_init: float = 0.01  # small input-dependent part at init
    skip_path: str = "mix"  # "mix" (keep R when skipped) | "identity" (ablation)
    # Routing
    gated: bool = False
    router_bias_init: float = 3.0  # sigmoid(3) ~ 0.95: gates start open


@dataclass
class ModelOutput:
    logits: torch.Tensor  # [B, V], answer prediction at the final position
    gate_probs: torch.Tensor | None  # [B, L] router probabilities; None if no router ran
    executed: torch.Tensor  # [B, L] 1.0 where the block's F was actually computed
    aux_logits: torch.Tensor | None = None  # [B, P, V] at aux_positions (training-only auxiliary readout)


def _fp32(device_type: str):
    """Run a region in fp32 even inside an autocast block."""
    if device_type in ("cuda", "cpu"):
        return torch.autocast(device_type=device_type, enabled=False)
    return contextlib.nullcontext()


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x32 = x.float()
        y = x32 * torch.rsqrt(x32.pow(2).mean(-1, keepdim=True) + self.eps)
        return (y * self.weight).to(x.dtype)


def sinkhorn(logits: torch.Tensor, iters: int) -> torch.Tensor:
    """Project exp(logits) toward the doubly stochastic matrices (log-space Sinkhorn-Knopp)."""
    log_p = logits
    for _ in range(iters):
        log_p = log_p - torch.logsumexp(log_p, dim=-1, keepdim=True)
        log_p = log_p - torch.logsumexp(log_p, dim=-2, keepdim=True)
    return log_p.exp()


@torch.no_grad()
def h_res_stats(H: torch.Tensor) -> dict:
    """Diagnostics of a batch of mixing matrices H [..., n, n] (no effect on the forward pass).

    row_err_*: |row sum - 1| (Sinkhorn ends with the column step, so columns are exact and
    rows carry the residual error). diag_mass: mean of trace(H)/n, 1.0 for the identity and
    1/n for uniform mixing.
    """
    H = H.detach().float()
    row_err = (H.sum(dim=-1) - 1).abs()
    return {
        "row_err_max": row_err.max().item(),
        "row_err_mean": row_err.mean().item(),
        "diag_mass": H.diagonal(dim1=-2, dim2=-1).mean().item(),
    }


@torch.no_grad()
def stream_spread(X: torch.Tensor) -> float:
    """Mean over streams/tokens of ||X_i - mean_j X_j|| / ||mean_j X_j|| for X [B, T, n, d].

    0 means every stream is identical, so mHC carries one effective stream.
    """
    X = X.detach().float()
    m = X.mean(dim=2, keepdim=True)
    return ((X - m).norm(dim=-1) / m.norm(dim=-1).clamp_min(1e-8)).mean().item()


class CausalSelfAttention(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        if cfg.d_model % cfg.n_heads:
            raise ValueError("d_model must be divisible by n_heads")
        self.n_heads = cfg.n_heads
        self.dropout = cfg.dropout
        self.qkv = nn.Linear(cfg.d_model, 3 * cfg.d_model, bias=False)
        self.proj = nn.Linear(cfg.d_model, cfg.d_model, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, T, C = x.shape
        q, k, v = (
            t.view(B, T, self.n_heads, C // self.n_heads).transpose(1, 2)
            for t in self.qkv(x).split(C, dim=-1)
        )
        y = F.scaled_dot_product_attention(
            q, k, v, is_causal=True, dropout_p=self.dropout if self.training else 0.0
        )
        return self.proj(y.transpose(1, 2).reshape(B, T, C))


class MLP(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.fc = nn.Linear(cfg.d_model, cfg.mlp_ratio * cfg.d_model, bias=False)
        self.proj = nn.Linear(cfg.mlp_ratio * cfg.d_model, cfg.d_model, bias=False)
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.drop(self.proj(F.gelu(self.fc(x))))


class BlockTransform(nn.Module):
    """F(u): the expensive attention + MLP computation of one block, as an update."""

    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.ln1 = RMSNorm(cfg.d_model)
        self.attn = CausalSelfAttention(cfg)
        self.ln2 = RMSNorm(cfg.d_model)
        self.mlp = MLP(cfg)

    def forward(self, u: torch.Tensor) -> torch.Tensor:
        a = self.attn(self.ln1(u))
        return a + self.mlp(self.ln2(u + a))


class Router(nn.Module):
    """One execute/skip logit per sequence, from the mean hidden state over the prompt."""

    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.norm = RMSNorm(cfg.d_model)
        self.proj = nn.Linear(cfg.d_model, 1)

    def reset_parameters(self, bias: float) -> None:
        nn.init.zeros_(self.proj.weight)
        nn.init.constant_(self.proj.bias, bias)

    def forward(self, h: torch.Tensor) -> torch.Tensor:  # h: [B, T, d] -> [B]
        return self.proj(self.norm(h.float().mean(dim=1))).squeeze(-1).float()


class ResidualLayer(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.f = BlockTransform(cfg)

    def forward(self, h: torch.Tensor, z: torch.Tensor | None = None, sparse: bool = False) -> torch.Tensor:
        if z is None:
            return h + self.f(h)
        if not sparse:  # soft/STE gates: compute F for every row and scale it
            return h + z.view(-1, 1, 1).to(h.dtype) * self.f(h)
        idx = torch.nonzero(z > 0.5, as_tuple=True)[0]
        if idx.numel() == 0:
            return h
        if idx.numel() == h.shape[0]:
            return h + self.f(h)
        return h.index_add(0, idx, self.f(h[idx]).to(h.dtype))


class MHCConnection(nn.Module):
    """Token-dependent read (H_pre), write (H_post) and mixing (H_res) coefficients."""

    def __init__(self, cfg: ModelConfig):
        super().__init__()
        n, d = cfg.n_streams, cfg.d_model
        self.n, self.iters = n, cfg.sinkhorn_iters
        self.norm = RMSNorm(n * d)
        self.phi_pre = nn.Linear(n * d, n, bias=False)
        self.phi_post = nn.Linear(n * d, n, bias=False)
        self.phi_res = nn.Linear(n * d, n * n, bias=False)
        a = cfg.coeff_alpha_init
        self.alpha_pre = nn.Parameter(torch.tensor(a))
        self.alpha_post = nn.Parameter(torch.tensor(a))
        self.alpha_res = nn.Parameter(torch.tensor(a))
        self.b_pre = nn.Parameter(torch.full((n,), math.log(1.0 / (n - 1))))  # sigmoid -> 1/n
        self.b_post = nn.Parameter(torch.zeros(n))  # 2 * sigmoid -> 1
        self.b_res = nn.Parameter(cfg.res_init_diag * torch.eye(n))  # Sinkhorn -> ~identity
        self.stats: dict | None = None  # filled while diagnostics are on (read-only)

    def normalize(self, X: torch.Tensor) -> torch.Tensor:  # [B, T, n, d] -> fp32 [B, T, n*d]
        with _fp32(X.device.type):
            return self.norm(X.float().flatten(-2))

    def h_res(self, xn: torch.Tensor) -> torch.Tensor:
        with _fp32(xn.device.type):
            logits = F.linear(xn, self.phi_res.weight.float()).unflatten(-1, (self.n, self.n))
            H = sinkhorn(self.alpha_res * logits + self.b_res, self.iters)
        if self.stats is not None:
            self.stats.update(h_res_stats(H))
        return H

    def mix(self, X: torch.Tensor, xn: torch.Tensor) -> torch.Tensor:
        """R(X): constrained residual mixing among the streams."""
        H = self.h_res(xn)
        with _fp32(X.device.type):
            return torch.einsum("btij,btjd->btid", H, X.float())

    def read_write(self, xn: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        with _fp32(xn.device.type):
            h_pre = torch.sigmoid(self.alpha_pre * F.linear(xn, self.phi_pre.weight.float()) + self.b_pre)
            h_post = 2 * torch.sigmoid(self.alpha_post * F.linear(xn, self.phi_post.weight.float()) + self.b_post)
        if self.stats is not None:  # how differently the streams are read and written
            self.stats["h_pre_spread"] = h_pre.detach().std(dim=-1).mean().item()
            self.stats["h_post_spread"] = h_post.detach().std(dim=-1).mean().item()
        return h_pre, h_post


class MHCLayer(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.conn = MHCConnection(cfg)
        self.f = BlockTransform(cfg)
        self.skip_path = cfg.skip_path

    def update(self, X: torch.Tensor, xn: torch.Tensor) -> torch.Tensor:
        """W(F(P(X)))."""
        h_pre, h_post = self.conn.read_write(xn)
        with _fp32(X.device.type):
            u = torch.einsum("btn,btnd->btd", h_pre, X.float())
        y = self.f(u)
        with _fp32(X.device.type):
            return torch.einsum("btn,btd->btnd", h_post, y.float())

    def forward(self, X: torch.Tensor, z: torch.Tensor | None = None, sparse: bool = False) -> torch.Tensor:
        if z is None:
            xn = self.conn.normalize(X)
            return self.conn.mix(X, xn) + self.update(X, xn)
        if not sparse:  # soft/STE gates
            xn = self.conn.normalize(X)
            zz = z.view(-1, 1, 1, 1).float()
            upd = self.update(X, xn)
            if self.skip_path == "mix":
                return self.conn.mix(X, xn) + zz * upd
            return zz * (self.conn.mix(X, xn) + upd) + (1 - zz) * X
        idx = torch.nonzero(z > 0.5, as_tuple=True)[0]
        if self.skip_path == "mix":
            xn = self.conn.normalize(X)
            out = self.conn.mix(X, xn)
            if idx.numel():
                out = out.index_add(0, idx, self.update(X[idx], xn[idx]))
            return out
        if idx.numel() == 0:
            return X
        Xi = X[idx]
        xni = self.conn.normalize(Xi)
        return X.index_copy(0, idx, (self.conn.mix(Xi, xni) + self.update(Xi, xni)).to(X.dtype))


class AdaptiveDepthTransformer(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        if cfg.arch not in ("standard", "mhc"):
            raise ValueError(f"unknown arch {cfg.arch!r}")
        if cfg.arch == "mhc" and cfg.n_streams < 2:
            raise ValueError("mHC needs n_streams >= 2")
        if cfg.skip_path not in ("mix", "identity"):
            raise ValueError(f"unknown skip_path {cfg.skip_path!r}")
        if cfg.vocab_size <= 0 or cfg.max_seq_len <= 0:
            raise ValueError("vocab_size and max_seq_len must be set (see config.finalize)")
        self.cfg = cfg
        self.is_mhc = cfg.arch == "mhc"
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.d_model)
        self.pos_emb = nn.Embedding(cfg.max_seq_len, cfg.d_model)
        self.drop = nn.Dropout(cfg.dropout)
        layer_cls = MHCLayer if self.is_mhc else ResidualLayer
        self.layers = nn.ModuleList(layer_cls(cfg) for _ in range(cfg.n_layers))
        self.routers = nn.ModuleList(Router(cfg) for _ in range(cfg.n_layers)) if cfg.gated else None
        self.ln_f = RMSNorm(cfg.d_model)
        self._diagnostics = False
        self.head = nn.Linear(cfg.d_model, cfg.vocab_size, bias=False)

        self.apply(self._init_weights)
        for name, p in self.named_parameters():
            if name.endswith(("attn.proj.weight", "mlp.proj.weight")):
                nn.init.normal_(p, std=0.02 / math.sqrt(2 * cfg.n_layers))
        if self.routers is not None:
            for r in self.routers:
                r.reset_parameters(cfg.router_bias_init)

    @staticmethod
    def _init_weights(m: nn.Module) -> None:
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, std=0.02)
            if getattr(m, "bias", None) is not None:
                nn.init.zeros_(m.bias)

    def _gate(self, i, state, mode, threshold, fixed_mask, random_p, generator):
        """Return (z [B] or None, sparse, router_prob [B] or None) for block i."""
        if mode == "full":
            return None, False, None
        B, dev = state.shape[0], state.device
        if mode == "fixed":
            return torch.full((B,), float(bool(fixed_mask[i])), device=dev), True, None
        if mode == "random":
            u = torch.rand(B, generator=generator).to(dev) if generator is not None else torch.rand(B, device=dev)
            return (u < random_p).float(), True, None
        router_in = state.mean(dim=2) if self.is_mhc else state
        p = torch.sigmoid(self.routers[i](router_in))
        if mode == "soft":
            return p, False, p
        hard = (p > threshold).float()
        if mode == "ste":  # hard forward, sigmoid gradient
            return hard + p - p.detach(), False, p
        return hard, True, p  # "hard": skipped blocks are not computed

    def forward(
        self,
        idx: torch.Tensor,
        gate_mode: str = "full",
        threshold: float = 0.5,
        fixed_mask=None,
        random_p: float = 0.5,
        generator: torch.Generator | None = None,
        aux_positions: torch.Tensor | None = None,
    ) -> ModelOutput:
        """Predict the answer token from the final position.

        gate_mode: full (no skipping, no router) | soft | ste | hard (learned router)
                   | fixed (``fixed_mask[i]`` truthy = execute block i) | random (execute w.p. random_p)
        aux_positions: also return logits at these token positions (``aux_logits``), with the same
                   final norm and head; used for the per-hop auxiliary loss during training only.
        """
        if gate_mode not in GATE_MODES:
            raise ValueError(f"gate_mode must be one of {GATE_MODES}")
        if gate_mode in ("soft", "ste", "hard") and self.routers is None:
            raise ValueError(f"gate_mode={gate_mode!r} needs a gated model")
        if gate_mode == "fixed" and (fixed_mask is None or len(fixed_mask) != self.cfg.n_layers):
            raise ValueError("fixed mode needs fixed_mask with one entry per layer")

        B, T = idx.shape
        pos = torch.arange(T, device=idx.device)
        h = self.drop(self.tok_emb(idx) + self.pos_emb(pos))
        state = h.unsqueeze(2).expand(-1, -1, self.cfg.n_streams, -1).contiguous() if self.is_mhc else h

        probs, executed = [], []
        ones = torch.ones(B, device=idx.device)
        for i, layer in enumerate(self.layers):
            z, sparse, p = self._gate(i, state, gate_mode, threshold, fixed_mask, random_p, generator)
            state = layer(state, z, sparse)
            if self._diagnostics and self.is_mhc:
                layer.conn.stats["stream_spread"] = stream_spread(state)
            if p is not None:
                probs.append(p)
            executed.append((z > 0.5).float() if sparse else ones)

        final = state.sum(dim=2) if self.is_mhc else state
        logits = self.head(self.ln_f(final[:, -1]))
        aux_logits = None if aux_positions is None else self.head(self.ln_f(final[:, aux_positions]))
        return ModelOutput(
            logits=logits,
            gate_probs=torch.stack(probs, dim=1) if probs else None,
            executed=torch.stack(executed, dim=1),
            aux_logits=aux_logits,
        )

    def set_diagnostics(self, on: bool) -> None:
        """Record per-layer mHC statistics on the following forward passes (mHC only)."""
        self._diagnostics = on
        if self.is_mhc:
            for layer in self.layers:
                layer.conn.stats = {} if on else None

    def pop_diagnostics(self) -> dict:
        """Per-layer lists of the mHC statistics recorded by the last forward pass; turns recording off.

        h_res_*: see h_res_stats. stream_spread: see stream_spread (layer output). h_pre_spread /
        h_post_spread: std across streams of the read / write weights, averaged over tokens (0 when
        every stream is read / written alike). A statistic a layer did not compute (identity skip
        path, every row skipped) is NaN.
        """
        if not self.is_mhc:
            self.set_diagnostics(False)
            return {}
        per_layer = [layer.conn.stats or {} for layer in self.layers]
        self.set_diagnostics(False)
        keys = ["h_res_row_err_max", "h_res_row_err_mean", "h_res_diag_mass",
                "stream_spread", "h_pre_spread", "h_post_spread"]
        return {k: [s.get(k.removeprefix("h_res_") if k.startswith("h_res_") else k, float("nan"))
                    for s in per_layer] for k in keys}


def load_backbone(model: AdaptiveDepthTransformer, state_dict: dict) -> None:
    """Load full-compute weights into a (possibly gated) model; only router weights may be new."""
    missing, unexpected = model.load_state_dict(state_dict, strict=False)
    bad = [k for k in missing if not k.startswith("routers.")]
    if bad or unexpected:
        raise RuntimeError(f"backbone mismatch: missing={bad} unexpected={unexpected}")


def count_params(model: nn.Module, include_routers: bool = True) -> int:
    return sum(
        p.numel() for n, p in model.named_parameters() if include_routers or not n.startswith("routers.")
    )
