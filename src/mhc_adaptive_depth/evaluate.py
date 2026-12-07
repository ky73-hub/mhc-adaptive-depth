"""Accuracy by reasoning depth, executed blocks, FLOPs and latency for one gating setting.

Example:
    python -m mhc_adaptive_depth.evaluate --ckpt runs/D/ckpt.pt --mode hard --thresholds 0.3 0.5 0.7
    python -m mhc_adaptive_depth.evaluate --ckpt runs/C/ckpt.pt --mode fixed --skip-layers 6 7
    python -m mhc_adaptive_depth.evaluate --ckpt runs/C/ckpt.pt --mode random --random-p 0.5 0.75
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch

from .config import config_from_dict, config_to_dict
from .data import TaskConfig, make_eval_set, seq_len, split_hops
from .flops import full_flops, inference_flops
from .model import AdaptiveDepthTransformer
from .utils import get_device, sync


@torch.no_grad()
def evaluate(
    model: AdaptiveDepthTransformer,
    task: TaskConfig,
    hops: list[int],
    n_per_hop: int,
    device: torch.device,
    batch_size: int = 512,
    seed: int = 1234,
    **gate_kwargs,
) -> dict:
    was_training = model.training
    model.eval()
    cfg, T = model.cfg, seq_len(task)
    if gate_kwargs.get("gate_mode") == "random" and gate_kwargs.get("generator") is None:
        gate_kwargs["generator"] = torch.Generator().manual_seed(seed)

    per_hop, layer_exec, n_total, seconds, prob_sum = {}, torch.zeros(cfg.n_layers), 0, 0.0, 0.0
    for k in hops:
        x_all, y_all = make_eval_set(task, k, n_per_hop, seed)
        correct, flops, executed = 0, 0.0, 0.0
        for s in range(0, n_per_hop, batch_size):
            x, y = x_all[s : s + batch_size].to(device), y_all[s : s + batch_size].to(device)
            sync(device)
            t0 = time.perf_counter()
            out = model(x, **gate_kwargs)
            sync(device)
            seconds += time.perf_counter() - t0
            ex = out.executed.float().cpu()
            correct += (out.logits.argmax(-1) == y).sum().item()
            flops += inference_flops(cfg, T, ex, router_used=out.gate_probs is not None).sum().item()
            executed += ex.sum().item()
            layer_exec += ex.sum(dim=0)
            if out.gate_probs is not None:
                prob_sum += out.gate_probs.float().sum().item()
        per_hop[k] = {
            "acc": correct / n_per_hop,
            "flops": flops / n_per_hop,
            "exec_frac": executed / (n_per_hop * cfg.n_layers),
        }
        n_total += n_per_hop
    model.train(was_training)

    splits = {}
    for name in task.splits:
        ks = [k for k in split_hops(task, name) if k in per_hop]
        if ks:
            splits[name] = sum(per_hop[k]["acc"] for k in ks) / len(ks)
    mean_flops = sum(r["flops"] for r in per_hop.values()) / len(per_hop)
    base = full_flops(cfg, T)
    return {
        "per_hop": per_hop,
        "splits": splits,
        "flops": mean_flops,
        "full_flops": base,
        "flops_frac": mean_flops / base,
        "exec_frac": sum(r["exec_frac"] for r in per_hop.values()) / len(per_hop),
        "mean_gate_prob": prob_sum / (n_total * cfg.n_layers) if prob_sum else None,
        "layer_exec_freq": (layer_exec / n_total).tolist(),
        "seconds_per_1k": 1000 * seconds / n_total,
    }


def load_checkpoint(path: str | Path, device: torch.device, with_meta: bool = False):
    ckpt = torch.load(path, map_location="cpu", weights_only=False)
    cfg = config_from_dict(ckpt["config"])
    model = AdaptiveDepthTransformer(cfg.model)
    model.load_state_dict(ckpt["model"])
    if with_meta:
        return model.to(device), cfg, {"init_from": ckpt.get("init_from"), "step": ckpt.get("step")}
    return model.to(device), cfg


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--mode", default="full", choices=["full", "soft", "hard", "fixed", "random"])
    ap.add_argument("--thresholds", type=float, nargs="*", default=[0.5], help="hard mode")
    ap.add_argument("--skip-layers", type=int, nargs="*", default=[], help="fixed mode: 0-based blocks to skip")
    ap.add_argument("--random-p", type=float, nargs="*", default=[0.5], help="random mode: execute probability")
    ap.add_argument("--hops", type=int, nargs="*", default=None, help="default: all hops in the task splits")
    ap.add_argument("--n", type=int, default=1000, help="examples per hop")
    ap.add_argument("--batch-size", type=int, default=512)
    ap.add_argument("--seed", type=int, default=1234)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--out", default=None, help="JSON file to write (default: print)")
    args = ap.parse_args()

    device = get_device(args.device)
    model, cfg, meta = load_checkpoint(args.ckpt, device, with_meta=True)
    hops = args.hops or sorted({k for s in cfg.task.splits for k in split_hops(cfg.task, s)})

    settings = {
        "full": [{"gate_mode": "full"}],
        "soft": [{"gate_mode": "soft"}],
        "hard": [{"gate_mode": "hard", "threshold": t} for t in args.thresholds],
        "fixed": [{"gate_mode": "fixed", "fixed_mask": [i not in args.skip_layers for i in range(cfg.model.n_layers)]}],
        "random": [{"gate_mode": "random", "random_p": p} for p in args.random_p],
    }[args.mode]

    results = []
    for kw in settings:
        r = evaluate(model, cfg.task, hops, args.n, device, args.batch_size, args.seed, **kw)
        r["setting"] = kw
        results.append(r)
        print(
            f"{kw}: " + " ".join(f"{k}={v:.3f}" for k, v in r["splits"].items())
            + f" exec={r['exec_frac']:.3f} flops_frac={r['flops_frac']:.3f}"
        )
    payload = {
        "ckpt": str(args.ckpt),
        "mode": args.mode,
        "config": config_to_dict(cfg),
        "init_from": meta["init_from"],
        "ckpt_step": meta["step"],
        "eval": {"hops": hops, "n": args.n, "seed": args.seed},
        "results": results,
    }
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
