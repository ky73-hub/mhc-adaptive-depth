"""Slide figures for the 2x2 results (static PNGs; run from the repo root).

    python scripts/make_figures.py --results results_slots_frozen --runs runs_slots --out docs/figures/frozen \
        [--extra results_slots_routerfull/*.json]

1. iso_accuracy.png   headline: FLOP fraction each router needs to keep full accuracy, per seed (dumbbell)
2. acc_vs_flops_id.png  id-split accuracy vs. FLOP fraction: router frontiers and the fixed/random baselines
3. backbone_curves.png  id accuracy of the A and C backbones during training (from runs/<cell>_s*/log.jsonl)
4. layer_exec.png     share of examples executing each block, at each router's full-accuracy operating point
Colors follow analyze.py: blue = standard residual, orange = mHC. Identity is also given by direct labels.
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

from mhc_adaptive_depth.analyze import (FAMILY_COLOR, build_curve, compute_iso, curve_points,  # noqa: E402
                                        load_points)

TEXT, TEXT2, GRID, AXIS = "#191919", "#666666", "#e6e6e6", "#999999"
NAME = {"standard": "standard residual", "mhc": "mHC"}
ROUTER = {"standard": "B", "mhc": "D"}


def style(ax):
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=TEXT2, labelsize=9)


def fig_iso(rows, contrast, path):
    router = [r for r in rows if r["method"] == "router"]
    seeds = sorted({r["seed"] for r in router})
    val = {(r["family"], r["seed"]): r["min_frac"] for r in router}
    fig, ax = plt.subplots(figsize=(6.4, 0.55 * (len(seeds) + 1) + 1.4))
    ys = list(range(len(seeds) + 1))[::-1]
    labels = [f"seed {s}" for s in seeds] + ["mean"]
    for y, s in zip(ys, seeds + ["mean"]):
        if s == "mean":
            b = np.nanmean([val.get(("standard", t), math.nan) for t in seeds])
            d = np.nanmean([val.get(("mhc", t), math.nan) for t in seeds])
        else:
            b, d = val.get(("standard", s), math.nan), val.get(("mhc", s), math.nan)
        ax.plot([d, b], [y, y], color=AXIS, lw=2, zorder=1)
        ms = 11 if s == "mean" else 9
        ax.plot(b, y, "o", ms=ms, color=FAMILY_COLOR["standard"], mec="white", mew=1.5, zorder=3)
        ax.plot(d, y, "o", ms=ms, color=FAMILY_COLOR["mhc"], mec="white", mew=1.5, zorder=3)
        if y == ys[0]:  # direct labels on the first row
            ax.annotate(f"B: {NAME['standard']}", (b, y), xytext=(0, 10), textcoords="offset points",
                        ha="center", fontsize=9, color=TEXT)
            ax.annotate(f"D: {NAME['mhc']}", (d, y), xytext=(0, 10), textcoords="offset points",
                        ha="center", fontsize=9, color=TEXT)
    ax.axhline(0.5, color=GRID, lw=1)
    ax.set_yticks(ys, labels)
    ax.set_ylim(-0.6, len(seeds) + 0.9)
    ax.set_xlim(0.4, 1.02)
    ax.set_xlabel("FLOP fraction needed to keep full-compute accuracy (lower is better)", color=TEXT, fontsize=10)
    style(ax)
    ax.grid(False, axis="y")
    c = next((c for c in contrast if c["method"] == "router"), None)
    sub = "" if c is None else (f"mHC needs {c['contrast_mean']:.2f} ± {c['contrast_std']:.2f} less compute; "
                                f"{c['n_positive']} of {c['n_seeds']} seeds, sign test p = {c['sign_test_p']:.2f}. "
                                "Fixed/random skipping: 1.00 for both.")
    fig.suptitle("Compute a learned router needs to keep full accuracy", x=0.02, ha="left", fontsize=12, color=TEXT)
    fig.text(0.02, 0.9, sub, fontsize=8.5, color=TEXT2, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_acc(points, path):
    """Small multiples: one panel per residual family. Router frontier per seed; baselines as the seed mean."""
    curves = curve_points(points)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.9), sharey=True)
    grid = np.linspace(0, 1, 101)
    for ax, fam in zip(axes, ("standard", "mhc")):
        color = FAMILY_COLOR[fam]
        base = {"fixed": [], "random": []}
        for (group, bb), pts in sorted(curves.items()):
            if pts[0].family != fam:
                continue
            m = pts[0].method
            if m == "router":
                # Staircase: best accuracy reachable within each budget (no interpolation across the cliffs)
                xs, ys = build_curve(pts, "id", "frac", "frontier", "id")
                ax.step(np.append(xs, 1.0), np.append(ys, ys[-1]), where="post", lw=1.6, color=color, alpha=0.75)
                ax.plot(xs, ys, "o", ms=4, color=color, mec="white", mew=0.6)
            else:
                xs, ys = build_curve(pts, "id", "frac", "all", "id")
                base[m].append(np.interp(grid, xs, ys, left=np.nan))
        for m, ls in (("fixed", "--"), ("random", ":")):
            if base[m]:
                with np.errstate(all="ignore"):
                    y = np.nanmean(np.array(base[m]), 0)
                ax.plot(grid, y, ls=ls, lw=1.8, color=TEXT2)
        ax.set_title(f"{NAME[fam]}: {ROUTER[fam]} router (one staircase per seed)", fontsize=10, color=TEXT, loc="left")
        ax.set_xlim(0, 1.02)
        ax.set_ylim(-0.02, 1.05)
        ax.set_xlabel("FLOP fraction of the full-compute backbone", color=TEXT, fontsize=10)
        style(ax)
    # key for the gray baselines (same in both panels)
    axes[0].set_ylabel("accuracy, 2–5 hops (id)", color=TEXT, fontsize=10)
    fig.suptitle("Accuracy vs. inference compute: learned routers vs. skipping heuristics", x=0.02, ha="left",
                 fontsize=12, color=TEXT)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.text(0.02, 0.905, "Staircase = best accuracy within each budget (dots: measured). Gray, seed mean: "
             "dashed = skip the last blocks, dotted = random blocks.",
             fontsize=8.5, color=TEXT2, ha="left")
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_backbones(runs, path):
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for fam, cell in (("standard", "A_standard"), ("mhc", "C_mhc")):
        curves = []
        for f in sorted(glob.glob(f"{runs}/{cell}_s*/log.jsonl")):
            pts = [(d["step"] + 1, d["splits"]["id"]) for d in map(json.loads, open(f)) if "splits" in d]
            if pts:
                x, y = zip(*pts)
                ax.plot(x, y, color=FAMILY_COLOR[fam], lw=1, alpha=0.35)
                curves.append(dict(pts))
        if curves:
            steps = sorted(set.intersection(*(set(c) for c in curves)))
            mean = [np.mean([c[s] for c in curves]) for s in steps]
            ax.plot(steps, mean, color=FAMILY_COLOR[fam], lw=2.4)
            k = len(steps) // 2
            ax.annotate(f"{'A' if fam == 'standard' else 'C'}: {NAME[fam]} (bold: mean of {len(curves)} seeds)",
                        (steps[k], mean[k]), xytext=(-6, 10) if fam == "standard" else (8, -16),
                        textcoords="offset points", ha="right" if fam == "standard" else "left", fontsize=9, color=TEXT)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("training step", color=TEXT, fontsize=10)
    ax.set_ylabel("accuracy, 2–5 hops (id)", color=TEXT, fontsize=10)
    style(ax)
    fig.suptitle("Backbone training: mHC learns the task more slowly", x=0.02, ha="left", fontsize=12, color=TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def fig_layers(rows, points, path):
    by_file = {}
    freqs = {"standard": [], "mhc": []}
    for r in rows:
        if r["method"] != "router" or not r["run"]:
            continue
        p = next(p for p in points if p.run == r["run"] and p.setting == r["setting"] and p.method == "router")
        payload = by_file.setdefault(p.file, json.load(open(p.file)))
        thr = float(r["setting"].split("@")[1])
        res = next(x for x in payload["results"] if x["setting"].get("threshold") == thr)
        freqs[r["family"]].append(res["layer_exec_freq"])
    if not freqs["standard"] or not freqs["mhc"]:
        return
    n = len(freqs["standard"][0])
    x = np.arange(n)
    w = 0.38
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for i, fam in enumerate(("standard", "mhc")):
        f = np.array(freqs[fam])
        ax.bar(x + (i - 0.5) * w, f.mean(0), width=w - 0.04, color=FAMILY_COLOR[fam],
               label=f"{ROUTER[fam]}: {NAME[fam]} (bar: mean of {len(f)} seeds; dots: seeds)")
        for row in f:  # each seed as a dot
            ax.plot(x + (i - 0.5) * w, row, "o", ms=3.5, color=TEXT, alpha=0.45, mew=0)
    ax.set_xticks(x, [f"{i + 1}" for i in x])
    ax.set_xlabel("block (layer)", color=TEXT, fontsize=10)
    ax.set_ylabel("share of examples executing it", color=TEXT, fontsize=10)
    ax.set_ylim(0, 1.08)
    style(ax)
    ax.grid(False, axis="x")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", ncol=1, bbox_to_anchor=(0, 1.2))
    fig.suptitle("Which blocks the routers keep (at their full-accuracy operating point)", x=0.02, ha="left",
                 fontsize=12, color=TEXT, y=1.04)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", required=True, help="directory of evaluate.py JSONs (A-D of one sweep)")
    ap.add_argument("--extra", nargs="*", default=[], help="more JSONs, e.g. --mode full of router checkpoints")
    ap.add_argument("--glob", default="*.json", help="which files in --results to use")
    ap.add_argument("--runs", required=True, help="runs directory holding the A/C backbone logs")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tol", type=float, default=0.01)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(glob.glob(f"{a.results}/{a.glob}")) + list(a.extra)
    points = load_points(files, warn=lambda m: None)
    rows, contrast = compute_iso(points, tol=a.tol, warn=print)
    fig_iso(rows, contrast, out / "iso_accuracy.png")
    fig_acc(points, out / "acc_vs_flops_id.png")
    fig_backbones(a.runs, out / "backbone_curves.png")
    fig_layers(rows, points, out / "layer_exec.png")
    print(f"wrote {out}/iso_accuracy.png, acc_vs_flops_id.png, backbone_curves.png, layer_exec.png")


if __name__ == "__main__":
    main()
