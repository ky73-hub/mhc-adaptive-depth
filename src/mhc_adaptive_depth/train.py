"""Train a full-compute backbone, or adapt routers on top of one.

Stage 1, backbone (cells A and C):
    python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/A --set model.arch=standard
    python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/C --set model.arch=mhc

Stage 2, router (cells B and D), with the same adaptation procedure for both:
    python -m mhc_adaptive_depth.train --config configs/pilot.yaml --out runs/D --init-from runs/C/ckpt.pt \
        --set model.arch=mhc train.stage=router train.compute_penalty=0.05

--resume continues an interrupted run from <out>/ckpt.pt (model, optimizer, loss scaler and
data-stream state), so the result matches an uninterrupted run; a finished run is left alone.
scripts/keep_running.sh uses it to restart a crashed job automatically.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from .config import config_from_dict, config_to_dict, load_config
from .data import generate_batch, sample_hops, split_hops, step_positions
from .evaluate import evaluate
from .model import AdaptiveDepthTransformer, count_params, load_backbone
from .utils import backend_name, get_device, set_seed


def lr_at(step: int, cfg) -> float:
    t = cfg.train
    if step < t.warmup_steps:
        return t.lr * (step + 1) / t.warmup_steps
    progress = (step - t.warmup_steps) / max(1, t.steps - t.warmup_steps)
    return t.lr * (t.min_lr_ratio + (1 - t.min_lr_ratio) * 0.5 * (1 + math.cos(math.pi * progress)))


def build_optimizer(model: AdaptiveDepthTransformer, cfg) -> torch.optim.Optimizer:
    if cfg.train.freeze_backbone:
        for name, p in model.named_parameters():
            p.requires_grad_(name.startswith("routers."))
    decay, no_decay = [], []
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        (decay if p.dim() >= 2 and not name.endswith("b_res") else no_decay).append(p)
    groups = [{"params": decay, "weight_decay": cfg.train.weight_decay}, {"params": no_decay, "weight_decay": 0.0}]
    return torch.optim.AdamW(groups, lr=cfg.train.lr, betas=(0.9, 0.95))


def save_checkpoint(obj: dict, path: Path) -> None:
    """Write atomically, so a crash during the write cannot leave a truncated checkpoint."""
    tmp = path.with_name(path.name + ".tmp")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--set", nargs="*", default=[], metavar="SECTION.KEY=VALUE")
    ap.add_argument("--init-from", default=None, help="backbone checkpoint (router stage)")
    ap.add_argument("--resume", action="store_true",
                    help="continue from <out>/ckpt.pt if it exists (the config must match); exit if finished")
    args = ap.parse_args(argv)

    cfg = load_config(args.config, args.set)
    t = cfg.train
    if t.stage == "router" and not args.init_from:
        raise SystemExit("router stage needs --init-from <backbone ckpt>")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    resumed = None
    if args.resume and (out / "ckpt.pt").exists():
        resumed = torch.load(out / "ckpt.pt", map_location="cpu", weights_only=False)
        # Compare after filling in defaults, so a checkpoint from before a new config key still resumes.
        if config_to_dict(config_from_dict(resumed["config"])) != config_to_dict(cfg):
            raise SystemExit(f"--resume: {out / 'ckpt.pt'} was trained with a different config")
        if resumed["step"] >= t.steps:
            print(f"{out}: already finished ({resumed['step']} steps), nothing to do")
            return
    start_step = resumed["step"] if resumed else 0
    set_seed(t.seed)
    device = get_device(t.device)
    use_amp = t.amp and device.type == "cuda"

    model = AdaptiveDepthTransformer(cfg.model)
    if args.init_from:
        ckpt = torch.load(args.init_from, map_location="cpu", weights_only=False)
        src = config_from_dict(ckpt["config"])
        if src.task != cfg.task:
            raise SystemExit("task config differs from the backbone's")
        load_backbone(model, ckpt["model"])
    model.to(device)
    opt = build_optimizer(model, cfg)
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    gen = torch.Generator().manual_seed(t.seed)
    if resumed:
        model.load_state_dict(resumed["model"])
        if "optimizer" in resumed:
            opt.load_state_dict(resumed["optimizer"])
            scaler.load_state_dict(resumed["scaler"])
            gen.set_state(resumed["data_rng"])
            torch.set_rng_state(resumed["torch_rng"])
        else:  # checkpoint written before --resume existed: weights only
            print("warning: checkpoint has no optimizer/data state; restarting AdamW and the data stream")
            gen.manual_seed(t.seed + 1_000_003 * start_step)
        print(f"resuming {out} from step {start_step}")

    (out / "config.json").write_text(json.dumps(config_to_dict(cfg), indent=2))
    # Provenance: which backbone a router run adapted (used by analyze.py to pair B->A, D->C).
    (out / "meta.json").write_text(json.dumps({"init_from": args.init_from}, indent=2))
    log_path = out / "log.jsonl"
    if resumed and log_path.exists():  # drop records written after the checkpoint (they will be redone)
        keep = [l for l in log_path.read_text().splitlines() if l.strip() and json.loads(l)["step"] < start_step]
        log_path.write_text("".join(l + "\n" for l in keep))
    log = log_path.open("a" if resumed else "w")
    print(
        f"device={device} backend={backend_name()} amp={use_amp} arch={cfg.model.arch} gated={cfg.model.gated} "
        f"params={count_params(model, include_routers=False):,} (+routers "
        f"{count_params(model) - count_params(model, include_routers=False):,})"
    )

    train_mode = "full" if t.stage == "backbone" else t.gate_mode
    use_aux = t.aux_weight > 0
    aux_pos = step_positions(cfg.task).to(device)
    slot = torch.arange(cfg.task.max_hops)
    eval_hops = sorted({k for s in cfg.task.splits for k in split_hops(cfg.task, s)})
    t0 = time.time() - (resumed.get("elapsed_s", 0.0) if resumed else 0.0)
    model.train()
    for step in range(start_step, t.steps):
        for g in opt.param_groups:
            g["lr"] = lr_at(step, cfg)
        hops = sample_hops(t.train_hops, t.batch_size, gen)
        x, y, *path = generate_batch(cfg.task, hops, gen, return_path=use_aux)
        x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
        log_now = step % t.log_every == 0 or step == t.steps - 1
        model.set_diagnostics(log_now)
        with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=use_amp):
            o = model(x, gate_mode=train_mode, aux_positions=aux_pos if use_aux else None)
        diag = model.pop_diagnostics() if log_now else {}
        ce = F.cross_entropy(o.logits.float(), y)
        exec_rate = o.gate_probs.mean() if o.gate_probs is not None else torch.tensor(1.0)
        loss = ce + t.compute_penalty * exec_rate if o.gate_probs is not None else ce
        if use_aux:  # entity after i hops at the i-th STEP, for i = 1..k
            target = path[0].to(device)
            mask = (slot[None, :] < hops[:, None]).float().to(device)
            aux_ce = F.cross_entropy(o.aux_logits.float().flatten(0, 1), target.flatten(), reduction="none")
            aux_loss = ((aux_ce.view_as(mask) * mask).sum(1) / mask.sum(1)).mean()
            loss = loss + t.aux_weight * aux_loss

        opt.zero_grad(set_to_none=True)
        scaler.scale(loss).backward()
        scaler.unscale_(opt)
        torch.nn.utils.clip_grad_norm_(model.parameters(), t.grad_clip)
        scaler.step(opt)
        scaler.update()

        if log_now:
            acc = (o.logits.argmax(-1) == y).float().mean().item()
            rec = {"step": step, "loss": ce.item(), "acc": acc, "exec_rate": exec_rate.item(),
                   "lr": opt.param_groups[0]["lr"], "elapsed_s": round(time.time() - t0, 1)}
            if use_aux:
                rec["aux_loss"] = aux_loss.item()
            if o.gate_probs is not None:
                diag["gate_prob"] = o.gate_probs.detach().float().mean(dim=0).tolist()
            line = " ".join(f"{k}={v:.4g}" if isinstance(v, float) else f"{k}={v}" for k, v in rec.items())
            if diag:
                rec["diag"] = diag  # per-layer lists, see model.h_res_stats
                shown = ("h_res_row_err_max", "h_res_diag_mass", "stream_spread", "gate_prob")
                line += " | " + " ".join(f"{k}=[{' '.join(f'{v:.3g}' for v in vs)}]" for k, vs in diag.items()
                                         if k in shown)
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(line, flush=True)

        if (step + 1) % t.eval_every == 0 or step == t.steps - 1:
            modes = [{"gate_mode": "full"}] if t.stage == "backbone" else [
                {"gate_mode": "soft"}, {"gate_mode": "hard", "threshold": 0.5}]
            for kw in modes:
                r = evaluate(model, cfg.task, eval_hops, t.eval_examples_per_hop, device, seed=t.eval_seed, **kw)
                log.write(json.dumps({"step": step, "eval": kw, **r}) + "\n")
                log.flush()
                print(f"  eval {kw['gate_mode']}: " + " ".join(f"{k}={v:.3f}" for k, v in r["splits"].items())
                      + f" exec={r['exec_frac']:.3f} flops_frac={r['flops_frac']:.3f}")
            save_checkpoint({"model": model.state_dict(), "config": config_to_dict(cfg), "step": step + 1,
                             "init_from": args.init_from, "optimizer": opt.state_dict(),
                             "scaler": scaler.state_dict(), "data_rng": gen.get_state(),
                             "torch_rng": torch.get_rng_state(), "elapsed_s": time.time() - t0},
                            out / "ckpt.pt")
    log.close()


if __name__ == "__main__":
    main()
