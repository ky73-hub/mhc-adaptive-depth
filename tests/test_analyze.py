import json
import math

import pytest

from mhc_adaptive_depth.analyze import build_curve, compute_contrast, compute_losses, interp, load_points, main

EVAL = {"hops": [2, 3], "n": 100, "seed": 1234}


def _config(arch, gated, seed=0, penalty=0.0):
    return {"model": {"arch": arch, "gated": gated}, "train": {"seed": seed, "compute_penalty": penalty}}


def _result(setting, frac, acc, full=1e6):
    return {"setting": setting, "flops": frac * full, "flops_frac": frac, "exec_frac": frac,
            "splits": {"id": acc[0], "near": acc[1], "far": acc[2]},
            "per_hop": {"2": {"acc": acc[0]}, "3": {"acc": acc[0]}}}


def _write(tmp_path, name, ckpt, config, results, init_from=None):
    path = tmp_path / f"{name}.json"
    path.write_text(json.dumps({"ckpt": str(ckpt), "config": config, "init_from": init_from and str(init_from),
                                "eval": EVAL, "results": results}))
    return path


@pytest.fixture
def two_seeds(tmp_path):
    """Synthetic 2x2 results for two seeds. mHC loses 0.1 at frac 0.5; standard loses 0.3."""
    files = []
    for seed in (0, 1):
        a, c = tmp_path / f"A{seed}/ckpt.pt", tmp_path / f"C{seed}/ckpt.pt"
        full = {"gate_mode": "full"}
        files.append(_write(tmp_path, f"A{seed}", a, _config("standard", False, seed), [_result(full, 1.0, (0.9, 0.5, 0.3))]))
        files.append(_write(tmp_path, f"C{seed}", c, _config("mhc", False, seed), [_result(full, 1.0, (0.9, 0.6, 0.4))]))
        hard = lambda t: {"gate_mode": "hard", "threshold": t}  # noqa: E731
        files.append(_write(tmp_path, f"B{seed}", tmp_path / f"B{seed}/ckpt.pt", _config("standard", True, seed, 0.05),
                            [_result(hard(0.5), 1.0, (0.9, 0.5, 0.3)), _result(hard(0.9), 0.4, (0.5, 0.1, 0.0))], a))
        files.append(_write(tmp_path, f"D{seed}", tmp_path / f"D{seed}/ckpt.pt", _config("mhc", True, seed, 0.05),
                            [_result(hard(0.5), 1.0, (0.9, 0.6, 0.4)), _result(hard(0.9), 0.4, (0.78, 0.48, 0.28))], c))
        files.append(_write(tmp_path, f"A{seed}_rand", a, _config("standard", False, seed),
                            [_result({"gate_mode": "random", "random_p": 0.5}, 0.5, (0.2, 0.1, 0.05))]))
    return files


def test_cells_and_backbones_are_assigned(two_seeds):
    pts = load_points(two_seeds)
    groups = {p.group for p in pts}
    assert groups == {"A", "B", "C", "D", "A+random"}
    b = next(p for p in pts if p.group == "B")
    a = next(p for p in pts if p.group == "A" and p.seed == b.seed)
    assert b.backbone == a.ckpt and b.method == "router"


def test_interpolation_is_linear_and_does_not_extrapolate():
    import numpy as np

    xs, ys = np.array([0.4, 1.0]), np.array([0.5, 0.9])
    assert interp(xs, ys, 0.7) == pytest.approx(0.7)
    assert math.isnan(interp(xs, ys, 0.3))


def test_losses_and_contrast_at_matched_budget(two_seeds):
    pts = load_points(two_seeds)
    rows = compute_losses(pts, [0.5], warn=lambda m: None)
    loss = {(r["group"], r["seed"], r["split"]): r["loss"] for r in rows}
    # B at 0.5: 0.5 + (0.9-0.5)*(0.1/0.6) on id; A full = 0.9.
    assert loss[("B", 0, "id")] == pytest.approx(0.9 - (0.5 + 0.4 / 6))
    assert loss[("D", 0, "id")] == pytest.approx(0.9 - (0.78 + 0.12 / 6))
    contrast = {(r["method"], r["split"]): r for r in compute_contrast(rows)}
    c = contrast[("router", "id")]
    assert c["n_seeds"] == 2
    assert c["contrast_mean"] == pytest.approx(loss[("B", 0, "id")] - loss[("D", 0, "id")])
    assert c["contrast_mean"] > 0  # mHC loses less
    # Random skip exists only for standard: no pairs, no contrast.
    assert contrast[("random", "id")]["n_seeds"] == 0


def test_frontier_selects_on_id_and_applies_to_all_splits(two_seeds):
    pts = [p for p in load_points(two_seeds) if p.group == "B" and p.seed == 0]
    # Add a dominated point: more FLOPs, lower id accuracy, but higher far accuracy.
    import copy

    extra = copy.deepcopy(pts[1])
    extra.flops_frac, extra.acc = 0.6, {"id": 0.4, "near": 0.4, "far": 0.9}
    xs, ys = build_curve(pts + [extra], "far", "frac", "frontier")
    assert list(xs) == [0.4, 1.0]
    xs, _ = build_curve(pts + [extra], "far", "frac", "all")
    assert list(xs) == [0.4, 0.6, 1.0]


def test_missing_backbone_is_reported(tmp_path, two_seeds):
    msgs = []
    pts = [p for p in load_points(two_seeds) if p.group != "A"]
    rows = compute_losses(pts, [0.5], warn=msgs.append)
    assert not any(r["group"] == "B" for r in rows)
    assert any("no full-compute evaluation" in m for m in msgs)


def test_cli_writes_outputs(tmp_path, two_seeds):
    pytest.importorskip("matplotlib")
    out = tmp_path / "analysis"
    main([*map(str, two_seeds), "--out", str(out), "--budgets", "0.5", "0.8"])
    for name in ("points.csv", "losses.csv", "contrast.csv", "summary.md", "acc_vs_flops.png"):
        assert (out / name).exists(), name


def test_random_and_fixed_curves_are_anchored_at_the_backbone(two_seeds):
    # A+random was measured only at frac 0.5; with the backbone anchor, 0.75 interpolates to the midpoint.
    rows = compute_losses(load_points(two_seeds), [0.75], warn=lambda m: None)
    r = next(r for r in rows if r["group"] == "A+random" and r["seed"] == 0 and r["split"] == "id")
    assert r["acc"] == pytest.approx((0.2 + 0.9) / 2)
    # Router curves are not anchored: D was measured at 0.4 and 1.0 only, so 1.0 is its own point.
    rows = compute_losses(load_points(two_seeds), [1.0], warn=lambda m: None)
    assert next(r for r in rows if r["group"] == "D" and r["seed"] == 0 and r["split"] == "id")["loss"] == pytest.approx(0.0)
