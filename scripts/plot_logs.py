"""Plot training curves and per-layer diagnostics from one or more runs' log.jsonl.

    python scripts/plot_logs.py runs/A runs/C --out results/curves.png
    python scripts/plot_logs.py runs/D --diag --out results/D_diag.png

Curves figure: smoothed training loss, then held-out accuracy per split (id, near, far).
--diag figure (one row per run): Sinkhorn max row-sum error, H_res diagonal mass, stream spread,
read-weight spread and mean router probability per layer over training, layers shaded light
(first) to dark (last).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]  # categorical slots 1-4, fixed order
LAYER_RAMP = ("#c6dbf7", "#0b3d7a")  # sequential blue, first layer -> last layer
SPLITS = ("id", "near", "far")


def read_log(run: Path) -> tuple[list[dict], list[dict]]:
    recs = [json.loads(line) for line in (run / "log.jsonl").read_text().splitlines() if line.strip()]
    return [r for r in recs if "eval" not in r], [r for r in recs if "eval" in r]


def smooth(y: np.ndarray, k: int) -> np.ndarray:
    """Trailing moving average over up to k values (fewer at the start), same length as y."""
    c = np.concatenate([[0.0], np.cumsum(y)])
    idx = np.arange(1, len(y) + 1)
    lo = np.maximum(0, idx - k)
    return (c[idx] - c[lo]) / (idx - lo)


def style(ax, title: str) -> None:
    ax.set_title(title, loc="left", fontsize=10)
    ax.grid(True, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#999999")
    ax.tick_params(colors="#666666", labelsize=8)
    ax.set_xlabel("step", fontsize=9)


def plot_curves(runs: list[Path], out: Path, smooth_k: int, eval_mode: str) -> None:
    fig, axes = plt.subplots(1, 4, figsize=(16, 3.6), sharex=True)
    for i, run in enumerate(runs):
        color, label = SERIES[i % len(SERIES)], run.name
        train, evals = read_log(run)
        steps = np.array([r["step"] for r in train])
        loss = np.array([r["loss"] for r in train])
        axes[0].plot(steps, smooth(loss, smooth_k), color=color, lw=2, label=label)
        evals = [r for r in evals if r["eval"].get("gate_mode") == eval_mode]
        for ax, split in zip(axes[1:], SPLITS):
            pts = [(r["step"] + 1, r["splits"][split]) for r in evals if split in r["splits"]]
            if pts:
                xs, ac = zip(*pts)
                ax.plot(xs, ac, color=color, lw=2, marker="o", ms=5, mec="white", label=label)
    style(axes[0], f"training loss (moving average of {smooth_k} logs)")
    axes[0].axhline(np.log(16), color="#999999", lw=1, ls="--")
    axes[0].annotate("ln 16: uniform over prompt entities", (0.98, np.log(16)), xycoords=("axes fraction", "data"),
                     ha="right", va="bottom", fontsize=8, color="#666666")
    for ax, split in zip(axes[1:], SPLITS):
        style(ax, f"{split} accuracy ({eval_mode})")
        ax.set_ylim(-0.02, 1.02)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=len(runs), frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_diag(runs: list[Path], out: Path) -> None:
    keys = [("h_res_row_err_max", "Sinkhorn max |row sum − 1|"), ("h_res_diag_mass", "H_res diagonal mass"),
            ("stream_spread", "stream spread (0 = identical streams)"),
            ("h_pre_spread", "read-weight spread across streams"), ("gate_prob", "mean router probability")]
    fig, axes = plt.subplots(len(runs), len(keys), figsize=(5 * len(keys), 3.4 * len(runs)), squeeze=False)
    lo, hi = (np.array(matplotlib.colors.to_rgb(c)) for c in LAYER_RAMP)
    for row, run in zip(axes, runs):
        train, _ = read_log(run)
        recs = [r for r in train if "diag" in r]
        for ax, (key, title) in zip(row, keys):
            style(ax, f"{run.name}: {title}")
            rs = [r for r in recs if key in r["diag"]]
            if not rs:
                ax.text(0.5, 0.5, "not logged for this run", ha="center", va="center", color="#666666",
                        transform=ax.transAxes, fontsize=9)
                continue
            vals = np.array([r["diag"][key] for r in rs], dtype=float)  # [steps, layers]
            steps = [r["step"] for r in rs]
            L = vals.shape[1]
            for layer in range(L):
                t = layer / max(1, L - 1)
                ax.plot(steps, vals[:, layer], color=lo + t * (hi - lo), lw=1.6,
                        label=f"layer {layer}" if layer in (0, L - 1) else None)
            ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path, help="run directories containing log.jsonl")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--diag", action="store_true", help="plot per-layer diagnostics instead of curves")
    ap.add_argument("--smooth", type=int, default=5)
    ap.add_argument("--eval-mode", default="full", help="eval records to plot: full | soft | hard")
    args = ap.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.diag:
        plot_diag(args.runs, args.out)
    else:
        plot_curves(args.runs, args.out, args.smooth, args.eval_mode)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
