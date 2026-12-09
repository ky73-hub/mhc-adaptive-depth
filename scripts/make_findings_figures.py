"""Slide figures for the secondary findings, from committed log.jsonl files only (run from the repo root).

    python scripts/make_findings_figures.py --out docs/figures/findings

1. plateau.png           answer loss of the old link-list task (three attempts) vs. the slot task: why the task changed
2. length_generalization.png  final full-compute accuracy per hop count of the A and C backbones (train 1-5, eval 2-12)
3. mhc_streams.png       do the 4 mHC streams separate? stream spread and read/write-weight spread during training (C)
4. frozen_gates.png      per-block gate probability of a frozen-backbone router: standard (dead block-0 gate) vs. mHC
Colors follow make_figures.py: blue = standard residual, orange = mHC.
"""

from __future__ import annotations

import argparse
import glob
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from mhc_adaptive_depth.analyze import FAMILY_COLOR  # noqa: E402

TEXT, TEXT2, GRID, AXIS = "#191919", "#666666", "#e6e6e6", "#999999"
GRAY3 = ("#9a9a9a", "#6f6f6f", "#444444")


def style(ax):
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=TEXT2, labelsize=9)


def finish(fig, path, text, sub=None, top=0.88):
    """Title (and optional subtitle) in a band above the axes, then save."""
    fig.tight_layout(rect=(0, 0, 1, top if sub else top + 0.04))
    fig.suptitle(text, x=0.02, y=0.99, ha="left", va="top", fontsize=12, color=TEXT)
    if sub:
        fig.text(0.02, 0.99 - 0.075 * (4.0 / fig.get_figheight()), sub, fontsize=8.5, color=TEXT2,
                 ha="left", va="top")
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def read(path):
    return [json.loads(line) for line in open(path)]


def train_rows(log):
    return [d for d in log if "loss" in d and "eval" not in d]


def last_full_eval(log):
    ev = [d for d in log if d.get("eval", {}).get("gate_mode") == "full" and "per_hop" in d]
    return ev[-1] if ev else None


def smooth(y, k=5):
    y = np.asarray(y, float)
    if len(y) < k:
        return y
    pad = np.pad(y, (k // 2, k - 1 - k // 2), mode="edge")
    return np.convolve(pad, np.ones(k) / k, mode="valid")


def fig_plateau(path):
    old = [("runs/A_standard_s0_stopped_hops2-5", "link list, train 2–5 hops"),
           ("runs_fb/A_standard_s0_stopped_step10k", "link list, + 1-hop examples"),
           ("runs_aux/A_standard_s0_stopped", "link list, + 1-hop + per-hop loss")]
    new = ("runs_slots/A_standard_s0", "slot array, + 1-hop + per-hop loss (final task)")
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for (run, label), c in zip(old, GRAY3):
        rows = train_rows(read(f"{run}/log.jsonl"))
        x = [r["step"] for r in rows]
        ax.plot(x, smooth([r["loss"] for r in rows]), color=c, lw=1.6, label=label)
    rows = train_rows(read(f"{new[0]}/log.jsonl"))
    ax.plot([r["step"] for r in rows], smooth([r["loss"] for r in rows]), color=FAMILY_COLOR["standard"], lw=2.2,
            label=new[1])
    ax.axhline(math.log(16), color=TEXT2, lw=1, ls="--")
    ax.annotate("ln 16: uniform guess over the 16 candidates", (19800, math.log(16)), xytext=(0, -12),
                textcoords="offset points", fontsize=8, color=TEXT2, ha="right")
    ax.legend(frameon=False, fontsize=8.5, loc="center right", bbox_to_anchor=(1, 0.38))
    ax.set_xlim(0, 20000)
    ax.set_ylim(0, 4.2)
    ax.set_xlabel("training step (standard model, seed 0)", color=TEXT, fontsize=10)
    ax.set_ylabel("answer loss (cross-entropy)", color=TEXT, fontsize=10)
    style(ax)
    finish(fig, path, "The original task never left the chance plateau; the slot task learns at once")


def fig_length(runs, path):
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    hops = None
    for fam, cell, off in (("standard", "A_standard", -0.12), ("mhc", "C_mhc", 0.12)):
        per = []
        for f in sorted(glob.glob(f"{runs}/{cell}_s*/log.jsonl")):
            ev = last_full_eval(read(f))
            if ev:
                hops = sorted(int(h) for h in ev["per_hop"])
                per.append([ev["per_hop"][str(h)]["acc"] for h in hops])
        per = np.array(per)
        for row in per:
            ax.plot(np.array(hops) + off, row, "o", ms=3, color=FAMILY_COLOR[fam], alpha=0.35, mew=0)
        ax.plot(hops, per.mean(0), "-o", ms=5, lw=2, color=FAMILY_COLOR[fam], mec="white", mew=1,
                label=f"{'A: standard residual' if fam == 'standard' else 'C: mHC'} (line: mean of {len(per)} seeds)")
    ax.axvspan(min(hops) - 0.5, 5.5, color="#f2f2f2", zorder=0)
    ax.annotate("trained on ≤ 5 hops", (2.0, 0.5), fontsize=9, color=TEXT2)
    ax.axhline(1 / 16, color=TEXT2, lw=1, ls="--")
    ax.annotate("chance 1/16", (11.1, 1 / 16), xytext=(0, 4), textcoords="offset points", fontsize=8, color=TEXT2)
    ax.set_xticks(hops)
    ax.set_xlim(min(hops) - 0.5, max(hops) + 0.5)
    ax.set_ylim(-0.02, 1.05)
    ax.set_xlabel("hops in the test chain", color=TEXT, fontsize=10)
    ax.set_ylabel("accuracy (all blocks executed)", color=TEXT, fontsize=10)
    ax.legend(frameon=False, fontsize=8.5, loc="center right")
    style(ax)
    finish(fig, path, "No length generalization: below chance beyond the trained hop counts")


def fig_streams(runs, path):
    keys = [("stream_spread", "stream spread\n(distance of each stream from the mean)"),
            ("h_pre_spread", "read-weight spread\n(how differently streams are read)"),
            ("h_post_spread", "write-weight spread\n(how differently streams are written)")]
    logs = [read(f) for f in sorted(glob.glob(f"{runs}/C_mhc_s*/log.jsonl"))]
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.2), sharey=False)
    for ax, (k, label) in zip(axes, keys):
        series = []
        for log in logs:
            rows = [r for r in train_rows(log) if "diag" in r and k in r["diag"]]
            xs = [r["step"] for r in rows]
            ys = [float(np.mean(r["diag"][k])) for r in rows]
            ax.plot(xs, ys, color=FAMILY_COLOR["mhc"], lw=1, alpha=0.3)
            series.append(dict(zip(xs, ys)))
        steps = sorted(set.intersection(*(set(s) for s in series)))
        ax.plot(steps, [np.mean([s[t] for s in series]) for t in steps], color=FAMILY_COLOR["mhc"], lw=2.2)
        ax.set_title(label, fontsize=9.5, color=TEXT, loc="left")
        ax.set_xlabel("training step", color=TEXT, fontsize=9)
        ax.set_ylim(bottom=0)
        style(ax)
    axes[0].set_ylabel("mean over the 8 layers", color=TEXT, fontsize=9.5)
    finish(fig, path, "mHC: the 4 residual streams separate during training (they start as identical copies)",
           f"C backbones, {len(logs)} seeds (bold: mean). At initialization all three are ≈ 0.", top=0.84)


def fig_frozen_gates(runs, seed, path):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.6), sharey=True)
    for ax, (fam, cell) in zip(axes, (("standard", "B_standard_gated"), ("mhc", "D_mhc_gated"))):
        rows = [r for r in train_rows(read(f"{runs}/{cell}_s{seed}_pen0.05/log.jsonl"))
                if "gate_prob" in r.get("diag", {})]
        xs = [r["step"] for r in rows]
        g = np.array([r["diag"]["gate_prob"] for r in rows])
        for i in range(g.shape[1] - 1, -1, -1):
            ax.plot(xs, g[:, i], lw=2 if i == 0 else 1, color="#d62728" if i == 0 else AXIS,
                    alpha=1 if i == 0 else 0.8, label="block 1" if i == 0 else ("blocks 2–8" if i == 1 else None))
        ax.axhline(0.5, color=TEXT2, lw=1, ls="--")
        name = "B: standard residual" if fam == "standard" else "D: mHC"
        ax.set_title(f"{name}, frozen backbone (seed {seed}, penalty 0.05)", fontsize=10, color=TEXT, loc="left")
        ax.set_xlabel("router training step", color=TEXT, fontsize=10)
        ax.set_ylim(-0.02, 1.02)
        style(ax)
    axes[0].set_ylabel("mean gate probability (execute)", color=TEXT, fontsize=10)
    axes[0].annotate("block 1 drops below 0.5 at step ~450: accuracy collapses,\n"
                     "the gate saturates at 0 and never recovers", (5000, 0.04), ha="right", va="bottom",
                     fontsize=8.5, color="#d62728", bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
    h, lab = axes[1].get_legend_handles_labels()
    axes[1].legend(h[::-1], lab[::-1], frameon=False, fontsize=8.5, loc="lower right")
    finish(fig, path, "Frozen backbones: the compute penalty pushes every gate toward the 0.5 threshold",
           "Hard gates execute a block when its probability is above 0.5 (dashed).", top=0.84)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", default="runs_slots")
    ap.add_argument("--frozen-runs", default="runs_slots_frozen")
    ap.add_argument("--frozen-seed", type=int, default=4)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    fig_plateau(out / "plateau.png")
    fig_length(a.runs, out / "length_generalization.png")
    fig_streams(a.runs, out / "mhc_streams.png")
    fig_frozen_gates(a.frozen_runs, a.frozen_seed, out / "frozen_gates.png")
    print(f"wrote {out}/plateau.png, length_generalization.png, mhc_streams.png, frozen_gates.png")


if __name__ == "__main__":
    main()
