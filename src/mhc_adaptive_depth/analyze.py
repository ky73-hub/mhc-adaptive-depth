"""Collect evaluate.py outputs, plot accuracy against compute, and compute the 2x2 contrast.

    python -m mhc_adaptive_depth.analyze results/*.json --out results/analysis

Every evaluate.py JSON is one checkpoint evaluated under one mode (full, soft, hard,
fixed or random), possibly at several settings. Each setting is one measured point.
Points are grouped into curves:

    A, C                  full-compute backbones (gate_mode=full on an ungated model)
    B, D                  learned routers (gate_mode=hard on a gated model; soft is tabled only)
    A+fixed, C+fixed      fixed skip patterns on the backbone
    A+random, C+random    random skipping on the backbone

A replicate is one backbone checkpoint. B and D find theirs through ``init_from`` (recorded
in the checkpoint and in the run's meta.json); fixed and random use the evaluated checkpoint.

For each curve, replicate and split, accuracy is linearly interpolated between measured
points at each requested budget (no extrapolation: budgets outside the measured range are
empty). The loss at a budget is

    loss = acc(backbone, full compute) - acc(curve, budget)

and the 2x2 contrast, per method (router, fixed, random) and paired by backbone seed, is

    contrast = loss(standard) - loss(mHC)      # > 0: mHC loses less when blocks are skipped

so for the router method it is (A - B) - (C - D) at matched budgets.

The headline (user decision 2026-12-08) is compute at full accuracy, see ``compute_iso``: per
learned-router curve the lowest measured FLOP fraction that keeps full-compute accuracy, paired by
seed as min_frac(standard) - min_frac(mHC) (> 0: mHC needs less compute). Evaluate each router
checkpoint with ``--mode full`` as well and pass those JSONs in, so unfrozen routers are compared
with their own (further trained) full-compute accuracy.

Budgets are FLOP fractions of each model's own full-compute backbone (``--x frac``, the
default) or absolute analytic MFLOPs per example (``--x mflops``).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

SPLITS = ("id", "near", "far")
CELL = {("standard", False): "A", ("standard", True): "B", ("mhc", False): "C", ("mhc", True): "D"}
FAMILY_BACKBONE = {"standard": "A", "mhc": "C"}
METHODS = ("router", "fixed", "random")


@dataclass
class Point:
    file: str
    ckpt: str
    run: str
    family: str  # "standard" | "mhc"
    cell: str  # A | B | C | D: the evaluated checkpoint's cell
    group: str  # curve label: A, B, C, D, A+fixed, ...
    method: str  # "full" | "router" | "soft" | "fixed" | "random"
    backbone: str  # normalized path of the replicate's backbone checkpoint
    seed: int  # the evaluated run's train.seed
    setting: str
    penalty: float
    flops: float
    flops_frac: float
    exec_frac: float
    eval_n: int | None
    eval_seed: int | None
    acc: dict = field(default_factory=dict)  # split -> accuracy
    per_hop: dict = field(default_factory=dict)  # hop -> accuracy


def norm_path(p: str | None) -> str | None:
    """Canonical checkpoint path, relative to the current directory (run from the repo root).

    Relative so that the written CSVs do not contain the machine's home directory."""
    return None if p is None else os.path.relpath(os.path.abspath(p))


def _setting_label(s: dict) -> str:
    mode = s.get("gate_mode", "?")
    if mode == "hard":
        return f"hard@{s.get('threshold', 0.5):g}"
    if mode == "random":
        return f"random@{s.get('random_p', 0.5):g}"
    if mode == "fixed":
        skipped = [i for i, keep in enumerate(s.get("fixed_mask") or []) if not keep]
        return "fixed-skip[" + ",".join(map(str, skipped)) + "]"
    return mode


def _read_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def load_points(files: list[str | Path], warn=print) -> list[Point]:
    """Read evaluate.py JSON files into one Point per evaluated setting."""
    points = []
    for f in files:
        f = Path(f)
        payload = _read_json(f)
        if not payload or "results" not in payload or "ckpt" not in payload:
            warn(f"skipping {f}: not an evaluate.py output")
            continue
        ckpt = norm_path(payload["ckpt"])
        run_dir = Path(payload["ckpt"]).parent
        config = payload.get("config") or _read_json(run_dir / "config.json")
        if config is None:
            warn(f"skipping {f}: no config in the JSON and none at {run_dir / 'config.json'}")
            continue
        init_from = payload.get("init_from")
        if init_from is None:
            init_from = (_read_json(run_dir / "meta.json") or {}).get("init_from")
        arch, gated = config["model"]["arch"], bool(config["model"]["gated"])
        family, cell = arch, CELL[(arch, gated)]
        if gated:
            if init_from is None:
                warn(f"skipping {f}: gated run without init_from (re-train, or add meta.json to {run_dir})")
                continue
            backbone = norm_path(init_from)
        else:
            backbone = ckpt
        ev = payload.get("eval") or {}
        for r in payload["results"]:
            s = r.get("setting", {})
            mode = s.get("gate_mode", payload.get("mode", "full"))
            if mode == "full":
                method, group = "full", cell
            elif mode in ("hard", "ste"):
                method, group = "router", cell
            elif mode == "soft":
                method, group = "soft", cell
            else:  # fixed / random
                method, group = mode, f"{cell}+{mode}"
            points.append(Point(
                file=str(f), ckpt=ckpt, run=run_dir.name, family=family, cell=cell, group=group,
                method=method, backbone=backbone, seed=int(config["train"]["seed"]),
                setting=_setting_label(s), penalty=float(config["train"].get("compute_penalty", 0.0)),
                flops=float(r["flops"]), flops_frac=float(r["flops_frac"]), exec_frac=float(r["exec_frac"]),
                eval_n=ev.get("n"), eval_seed=ev.get("seed"),
                acc={k: float(v) for k, v in r["splits"].items()},
                per_hop={int(k): float(v["acc"]) for k, v in r["per_hop"].items()},
            ))
    return points


def x_of(p: Point, x: str) -> float:
    return p.flops_frac if x == "frac" else p.flops / 1e6


def build_curve(pts: list[Point], split: str, x: str, curve: str, select_split: str = "id"):
    """Sorted (xs, accs) for one curve/replicate. Exact ties in x are averaged.

    curve="all": every measured point. curve="frontier": the Pareto frontier on
    ``select_split`` (no point dominated in cost and accuracy), applied to every split.
    """
    pts = [p for p in pts if split in p.acc]
    if curve == "frontier":
        chosen, best = [], -math.inf
        for p in sorted(pts, key=lambda p: (x_of(p, x), -p.acc.get(select_split, -math.inf))):
            a = p.acc.get(select_split, -math.inf)
            if a > best:
                chosen.append(p)
                best = a
        pts = chosen
    by_x = defaultdict(list)
    for p in pts:
        by_x[x_of(p, x)].append(p.acc[split])
    xs = np.array(sorted(by_x))
    return xs, np.array([np.mean(by_x[v]) for v in xs])


def interp(xs: np.ndarray, ys: np.ndarray, budget: float, tol: float = 1e-9) -> float:
    """Linear interpolation between measured points; NaN outside the measured range."""
    if len(xs) == 0 or budget < xs[0] - tol or budget > xs[-1] + tol:
        return math.nan
    return float(np.interp(budget, xs, ys))


def backbone_reference(points: list[Point], warn=print) -> dict:
    """backbone path -> {"seed", "family", "acc": {split: acc}, "eval": (n, seed)} from full-mode points."""
    refs = {}
    for bb, pts in _group_by(points, lambda p: p.backbone if p.method == "full" and p.cell in "AC" else None).items():
        evals = {(p.eval_n, p.eval_seed) for p in pts}
        if len(evals) > 1:
            warn(f"backbone {bb} has full-compute evaluations on different eval sets {sorted(evals, key=str)}; averaging")
        refs[bb] = {
            "seed": pts[0].seed, "family": pts[0].family,
            "acc": {s: float(np.mean([p.acc[s] for p in pts if s in p.acc])) for s in SPLITS
                    if any(s in p.acc for p in pts)},
            "eval": next(iter(evals)),
        }
    return refs


def _group_by(items, key):
    out = defaultdict(list)
    for it in items:
        k = key(it)
        if k is not None:
            out[k].append(it)
    return out


def curve_points(points: list[Point]) -> dict:
    """(group, backbone) -> points of each skipping curve.

    Fixed and random skipping with nothing skipped is exactly the backbone, so those curves
    include the backbone's full-compute point. Router curves do not: the router adds overhead
    and router training may have changed the backbone weights.
    """
    full = _group_by(points, lambda p: p.backbone if p.method == "full" and p.cell in ("A", "C") else None)
    curves = _group_by(points, lambda p: (p.group, p.backbone) if p.method in METHODS else None)
    for (group, bb), pts in curves.items():
        if pts[0].method in ("fixed", "random"):
            pts.extend(full.get(bb, []))
    return curves


def compute_losses(points, budgets, x="frac", curve="all", select_split="id", warn=print) -> list[dict]:
    refs = backbone_reference(points, warn)
    rows = []
    for (group, bb), pts in sorted(curve_points(points).items()):
        ref = refs.get(bb)
        if ref is None:
            warn(f"no full-compute evaluation of backbone {bb}: run evaluate.py --mode full on it; skipping {group}")
            continue
        method = pts[0].method
        mismatched = {(p.eval_n, p.eval_seed) for p in pts} - {ref["eval"]}
        if mismatched and ref["eval"] != (None, None):
            warn(f"{group} on {bb}: eval set {sorted(mismatched, key=str)} differs from the backbone's {ref['eval']}")
        for split in SPLITS:
            if split not in ref["acc"]:
                continue
            xs, ys = build_curve(pts, split, x, curve, select_split)
            for b in budgets:
                acc = interp(xs, ys, b)
                rows.append({
                    "group": group, "family": pts[0].family, "method": method, "backbone": bb,
                    "seed": ref["seed"], "split": split, "budget": b, "acc": acc,
                    "acc_backbone": ref["acc"][split], "loss": ref["acc"][split] - acc,
                })
    return rows


def compute_contrast(loss_rows: list[dict]) -> list[dict]:
    """Per method, split and budget: loss(standard) - loss(mHC), paired by backbone seed."""
    idx = {(r["method"], r["family"], r["split"], r["budget"], r["seed"]): r["loss"] for r in loss_rows}
    out = []
    keys = sorted({(r["method"], r["split"], r["budget"]) for r in loss_rows},
                  key=lambda k: (METHODS.index(k[0]), SPLITS.index(k[1]), k[2]))
    for method, split, b in keys:
        seeds = sorted({s for (m, _, sp, bb, s) in idx if (m, sp, bb) == (method, split, b)})
        diffs = {}
        for s in seeds:
            ls, lm = idx.get((method, "standard", split, b, s)), idx.get((method, "mhc", split, b, s))
            if ls is not None and lm is not None and not (math.isnan(ls) or math.isnan(lm)):
                diffs[s] = ls - lm
        vals = np.array(list(diffs.values()))
        out.append({
            "method": method, "split": split, "budget": b, "n_seeds": len(vals),
            "contrast_mean": float(vals.mean()) if len(vals) else math.nan,
            "contrast_std": float(vals.std(ddof=1)) if len(vals) > 1 else math.nan,
            "per_seed": json.dumps(diffs),
        })
    return out


def sign_test_p(n_pos: int, n: int) -> float:
    """Two-sided exact sign test: P(a split at least as uneven as n_pos of n under p = 1/2)."""
    if n == 0:
        return math.nan
    k = max(n_pos, n - n_pos)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def compute_iso(points: list[Point], tol: float = 0.01, split: str = "id", collapse: float = 0.10,
                warn=print) -> tuple[list[dict], list[dict]]:
    """Compute at full accuracy (the headline metric, user decision 2026-12-08).

    Per curve and backbone: the lowest measured FLOP fraction whose ``split`` accuracy is within
    ``tol`` of the reference. For a learned router the reference is the evaluated router model with
    every block executed (an ``evaluate.py --mode full`` JSON of that router checkpoint), else its
    backbone (identical when the router was trained with a frozen backbone). Router checkpoints of
    all penalties on one backbone form one curve; a checkpoint whose own full-compute accuracy is
    more than ``collapse`` below its backbone's is skipped as collapsed. Fixed and random curves use
    the backbone as reference and include it (frac 1.0), so they always have an answer.

    Returns (rows, contrast): rows per (group, backbone), and per method the paired difference
    min_frac(standard) - min_frac(mHC) by seed (> 0: mHC needs less compute) with a sign test.
    """
    refs = backbone_reference(points, warn=lambda m: None)
    router_full = {p.ckpt: p.acc[split] for p in points
                   if p.method == "full" and p.cell in ("B", "D") and split in p.acc}
    rows = []
    for (group, bb), pts in sorted(curve_points(points).items()):
        ref = refs.get(bb)
        if ref is None or split not in ref["acc"]:
            continue
        bb_acc, method = ref["acc"][split], pts[0].method
        ok, skipped = [], set()
        for p in pts:
            if split not in p.acc:
                continue
            target = router_full.get(p.ckpt, bb_acc) if method == "router" else bb_acc
            if method == "router" and target < bb_acc - collapse:
                skipped.add(p.run)
                continue
            if p.acc[split] >= target - tol:
                ok.append((p.flops_frac, p.acc[split], target, p.run, p.setting))
        for run in sorted(skipped):
            warn(f"iso-accuracy: skipping {run}: full-compute accuracy more than {collapse} below its backbone (collapsed)")
        best = min(ok) if ok else None
        rows.append({
            "group": group, "family": pts[0].family, "method": method, "backbone": bb, "seed": ref["seed"],
            "split": split, "tol": tol, "acc_backbone": bb_acc,
            "min_frac": best[0] if best else math.nan, "acc_at_min": best[1] if best else math.nan,
            "reference": best[2] if best else math.nan, "run": best[3] if best else "",
            "setting": best[4] if best else "", "skipped": ",".join(sorted(skipped)),
        })
    contrast = []
    for method in METHODS:
        by_seed = defaultdict(dict)
        for r in rows:
            if r["method"] == method and not math.isnan(r["min_frac"]):
                by_seed[r["seed"]][r["family"]] = r["min_frac"]
        diffs = {s: v["standard"] - v["mhc"] for s, v in sorted(by_seed.items()) if len(v) == 2}
        if not diffs:
            continue
        vals = np.array(list(diffs.values()))
        n_pos, n_neg = int((vals > 0).sum()), int((vals < 0).sum())
        contrast.append({
            "method": method, "split": split, "n_seeds": len(vals),
            "contrast_mean": float(vals.mean()), "contrast_std": float(vals.std(ddof=1)) if len(vals) > 1 else math.nan,
            "n_positive": n_pos, "n_negative": n_neg, "sign_test_p": sign_test_p(n_pos, n_pos + n_neg),
            "per_seed": json.dumps(diffs),
        })
    return rows, contrast


def iso_markdown(rows: list[dict], contrast: list[dict]) -> list[str]:
    if not rows:
        return []
    tol, split = rows[0]["tol"], rows[0]["split"]
    lines = [f"## Headline: compute at full accuracy ({split} split, within {tol:g} of the reference)", "",
             "Lowest measured FLOP fraction that keeps full-compute accuracy (lower is better). Reference: the",
             "router model with every block executed (if evaluated), else the backbone.", ""]
    seeds = sorted({r["seed"] for r in rows})
    groups = sorted({r["group"] for r in rows})
    lines += ["| group | " + " | ".join(f"seed {s}" for s in seeds) + " | mean |", "|---|" + "---|" * (len(seeds) + 1)]
    for g in groups:
        vals = {r["seed"]: r["min_frac"] for r in rows if r["group"] == g}
        v = np.array([x for x in vals.values() if not math.isnan(x)])
        cells = ["–" if math.isnan(vals.get(s, math.nan)) else f"{vals[s]:.3f}" for s in seeds]
        mean = f"{v.mean():.3f}" if len(v) else "–"
        lines.append(f"| {g} | " + " | ".join(cells) + f" | {mean} |")
    lines += ["", "Paired by seed: min_frac(standard) − min_frac(mHC) (> 0: mHC needs less compute).", "",
              "| method | mean ± std | n | positive / negative | sign test p (two-sided) |", "|---|---|---|---|---|"]
    for c in contrast:
        lines.append(f"| {c['method']} | {_fmt(c['contrast_mean'], c['contrast_std'])} | {c['n_seeds']} | "
                     f"{c['n_positive']} / {c['n_negative']} | " + ("–" if math.isnan(c['sign_test_p']) else f"{c['sign_test_p']:.3f}") + " |")
    skipped = sorted({s for r in rows for s in r["skipped"].split(",") if s})
    if skipped:
        lines += ["", "Skipped as collapsed: " + ", ".join(skipped) + "."]
    return lines + [""]


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def point_rows(points: list[Point]) -> list[dict]:
    rows = []
    hops = sorted({h for p in points for h in p.per_hop})
    for p in points:
        d = {k: v for k, v in asdict(p).items() if k not in ("acc", "per_hop")}
        d.update({f"acc_{s}": p.acc.get(s, math.nan) for s in SPLITS})
        d.update({f"acc_hop{h}": p.per_hop.get(h, math.nan) for h in hops})
        rows.append(d)
    return rows


def _fmt(mean: float, std: float = math.nan) -> str:
    if math.isnan(mean):
        return "–"
    return f"{mean:+.3f}" + ("" if math.isnan(std) else f" ± {std:.3f}")


def summary_markdown(points, loss_rows, contrast_rows, x, iso_lines=()) -> str:
    unit = "FLOP fraction" if x == "frac" else "MFLOPs"
    lines = ["# Accuracy-compute summary", "", *iso_lines, f"Budget axis: {unit}.", "", "## Measured points", "",
             "| group | run | setting | flops_frac | exec_frac | " + " | ".join(SPLITS) + " |",
             "|---|---|---|---|---|" + "---|" * len(SPLITS)]
    for p in sorted(points, key=lambda p: (p.group, p.run, -p.flops_frac)):
        lines.append(f"| {p.group} | {p.run} | {p.setting} | {p.flops_frac:.3f} | {p.exec_frac:.3f} | "
                     + " | ".join(f"{p.acc[s]:.3f}" if s in p.acc else "–" for s in SPLITS) + " |")

    lines += ["", "## Accuracy loss vs. own full-compute backbone (mean ± std over seeds)", ""]
    budgets = sorted({r["budget"] for r in loss_rows})
    for split in SPLITS:
        rows = [r for r in loss_rows if r["split"] == split]
        if not rows:
            continue
        lines += [f"**{split}**", "", "| group | " + " | ".join(f"{b:g}" for b in budgets) + " |",
                  "|---|" + "---|" * len(budgets)]
        for g in sorted({r["group"] for r in rows}):
            cells = []
            for b in budgets:
                v = np.array([r["loss"] for r in rows if r["group"] == g and r["budget"] == b and not math.isnan(r["loss"])])
                cells.append(_fmt(v.mean(), v.std(ddof=1) if len(v) > 1 else math.nan) if len(v) else "–")
            lines.append(f"| {g} | " + " | ".join(cells) + " |")
        lines.append("")

    lines += ["## 2x2 contrast: loss(standard) − loss(mHC), paired by seed (> 0: mHC loses less)", ""]
    for method in METHODS:
        rows = [r for r in contrast_rows if r["method"] == method]
        if not rows:
            continue
        lines += [f"**{method}**", "", "| split | " + " | ".join(f"{b:g}" for b in budgets) + " |",
                  "|---|" + "---|" * len(budgets)]
        for split in SPLITS:
            cells = []
            for b in budgets:
                r = next((r for r in rows if r["split"] == split and r["budget"] == b), None)
                cells.append("–" if r is None or r["n_seeds"] == 0
                             else _fmt(r["contrast_mean"], r["contrast_std"]) + f" (n={r['n_seeds']})")
            lines.append(f"| {split} | " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)


# Plot styling: color = residual family, line style + marker = skipping method.
FAMILY_COLOR = {"standard": "#257de0", "mhc": "#f47230"}
METHOD_STYLE = {"router": ("-", "o"), "fixed": ("--", "s"), "random": (":", "^")}
FAMILY_NAME = {"standard": "standard", "mhc": "mHC"}


def plot(points: list[Point], path: Path, x: str = "frac", curve: str = "all", select_split: str = "id") -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    splits = [s for s in SPLITS if any(s in p.acc for p in points)]
    fig, axes = plt.subplots(1, len(splits), figsize=(4.6 * len(splits), 4.0), sharey=True, squeeze=False)
    for ax, split in zip(axes[0], splits):
        for p in points:
            if p.method == "full" and p.cell in ("A", "C") and split in p.acc:
                ax.plot(x_of(p, x), p.acc[split], marker="*", ms=14, color=FAMILY_COLOR[p.family], ls="none",
                        mec="white", mew=1.0, zorder=4)
        for (group, bb), pts in sorted(curve_points(points).items()):
            color = FAMILY_COLOR[pts[0].family]
            ls, mk = METHOD_STYLE[pts[0].method]
            xs, ys = build_curve(pts, split, x, curve, select_split)
            ax.plot(xs, ys, ls=ls, marker=mk, ms=6, lw=2, color=color, mec="white", mew=1.0, zorder=3)
        ax.set_title(f"{split} split", fontsize=11, loc="left")
        ax.set_xlabel("FLOP fraction of own full-compute backbone" if x == "frac" else "MFLOPs per example")
        ax.grid(True, color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#999999")
        ax.tick_params(colors="#666666")
    axes[0][0].set_ylabel("accuracy")
    axes[0][0].set_ylim(-0.02, 1.02)

    handles = []
    for fam in ("standard", "mhc"):
        c = FAMILY_COLOR[fam]
        bb = FAMILY_BACKBONE[fam]
        handles.append(Line2D([], [], color=c, marker="*", ms=12, ls="none", mec="white",
                              label=f"{bb}: {FAMILY_NAME[fam]}, full compute"))
        for method, (ls, mk) in METHOD_STYLE.items():
            name = {"router": f"{'B' if fam == 'standard' else 'D'}: learned router",
                    "fixed": f"{bb}+fixed skip", "random": f"{bb}+random skip"}[method]
            handles.append(Line2D([], [], color=c, ls=ls, marker=mk, lw=2, mec="white", label=name))
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Accuracy vs. inference compute", x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="evaluate.py JSON outputs")
    ap.add_argument("--out", default="results/analysis")
    ap.add_argument("--x", choices=["frac", "mflops"], default="frac", help="budget axis")
    ap.add_argument("--budgets", type=float, nargs="*", default=None,
                    help="matched budgets (default: 0.4..1.0 step 0.1 for frac; 8 even steps over the data for mflops)")
    ap.add_argument("--curve", choices=["all", "frontier"], default="all",
                    help="all: interpolate through every measured point; frontier: Pareto points chosen on --select-split")
    ap.add_argument("--select-split", default="id")
    ap.add_argument("--iso-tol", type=float, default=0.01, help="compute at full accuracy: tolerance below the reference")
    ap.add_argument("--iso-collapse", type=float, default=0.10,
                    help="skip router checkpoints whose full-compute accuracy is this far below their backbone")
    ap.add_argument("--no-plot", action="store_true")
    args = ap.parse_args(argv)

    warn = lambda msg: print(f"warning: {msg}", file=sys.stderr)  # noqa: E731
    points = load_points(args.files, warn)
    if not points:
        raise SystemExit("no evaluate.py results found")
    budgets = args.budgets
    if budgets is None:
        if args.x == "frac":
            budgets = [round(0.4 + 0.1 * i, 2) for i in range(7)]
        else:
            xs = [x_of(p, "mflops") for p in points if p.method in METHODS]
            budgets = list(np.linspace(min(xs), max(xs), 8).round(3)) if xs else []

    loss_rows = compute_losses(points, budgets, args.x, args.curve, args.select_split, warn)
    contrast_rows = compute_contrast(loss_rows)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "points.csv", point_rows(points))
    write_csv(out / "losses.csv", loss_rows)
    write_csv(out / "contrast.csv", contrast_rows)
    iso_rows, iso_contrast = compute_iso(points, args.iso_tol, args.select_split, args.iso_collapse, warn)
    write_csv(out / "iso_accuracy.csv", iso_rows)
    write_csv(out / "iso_contrast.csv", iso_contrast)
    md = summary_markdown(points, loss_rows, contrast_rows, args.x, iso_markdown(iso_rows, iso_contrast))
    (out / "summary.md").write_text(md)
    if not args.no_plot:
        plot(points, out / "acc_vs_flops.png", args.x, args.curve, args.select_split)
    print(md)
    print(f"\nwrote {out}/points.csv, losses.csv, contrast.csv, iso_accuracy.csv, iso_contrast.csv, summary.md" + ("" if args.no_plot else ", acc_vs_flops.png"))


if __name__ == "__main__":
    main()
