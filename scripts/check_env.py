"""Check that PyTorch sees the GPU (ROCm or CUDA) and can train this project's models.

Run on native Ubuntu with an RX 6600 (gfx1032) as:
    HSA_OVERRIDE_GFX_VERSION=10.3.0 python scripts/check_env.py
"""

from __future__ import annotations

import os
import platform
import time

import torch
import torch.nn.functional as F

from mhc_adaptive_depth.config import load_config
from mhc_adaptive_depth.data import generate_batch
from mhc_adaptive_depth.model import AdaptiveDepthTransformer
from mhc_adaptive_depth.utils import backend_name, get_device, sync


def matmul_tflops(device: torch.device, dtype: torch.dtype, n: int, iters: int = 10) -> float:
    a = torch.randn(n, n, device=device, dtype=dtype)
    b = torch.randn(n, n, device=device, dtype=dtype)
    for _ in range(2):
        a @ b
    sync(device)
    t0 = time.perf_counter()
    for _ in range(iters):
        a @ b
    sync(device)
    return 2 * n**3 * iters / (time.perf_counter() - t0) / 1e12


def main() -> None:
    print(f"python {platform.python_version()}  torch {torch.__version__}  backend {backend_name()}")
    print(f"HSA_OVERRIDE_GFX_VERSION={os.environ.get('HSA_OVERRIDE_GFX_VERSION')}")
    device = get_device()
    if device.type == "cuda":
        p = torch.cuda.get_device_properties(0)
        arch = getattr(p, "gcnArchName", "")
        print(f"GPU: {p.name}  {p.total_memory / 2**30:.1f} GiB  {arch}")
    else:
        print("No GPU visible to PyTorch: running on CPU.")

    n = 4096 if device.type == "cuda" else 1024
    dtypes = [torch.float32] + ([torch.float16] if device.type == "cuda" else [])
    for dt in dtypes:
        print(f"matmul {str(dt):14s} {matmul_tflops(device, dt, n):6.2f} TFLOP/s")

    q = torch.randn(8, 8, 64, 32, device=device)
    y = F.scaled_dot_product_attention(q, q, q, is_causal=True)
    assert torch.isfinite(y).all(), "SDPA produced non-finite values"
    print("scaled_dot_product_attention: ok")

    cfg = load_config(None, ["model.arch=mhc", "model.gated=true", "model.d_model=64", "model.n_layers=4",
                             "model.n_heads=4"])
    model = AdaptiveDepthTransformer(cfg.model).to(device)
    x, yb = generate_batch(cfg.task, torch.full((16,), 3))
    x, yb = x.to(device), yb.to(device)
    use_amp = device.type == "cuda"
    with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=use_amp):
        out = model(x, gate_mode="soft")
    F.cross_entropy(out.logits.float(), yb).backward()
    with torch.no_grad():
        model(x, gate_mode="hard")
    print(f"gated mHC forward/backward (amp={use_amp}): ok")


if __name__ == "__main__":
    main()
