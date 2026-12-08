import json
import math

import pytest

from mhc_adaptive_depth.analyze import (build_curve, compute_contrast, compute_iso, compute_losses, interp, load_points,
                                        main, sign_test_p)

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
    for name in ("points.csv", "losses.csv", "contrast.csv", "iso_accuracy.csv", "iso_contrast.csv", "summary.md",
                 "acc_vs_flops.png"):
        assert (out / name).exists(), name


def test_random_and_fixed_curves_are_anchored_at_the_backbone(two_seeds):
    # A+random was measured only at frac 0.5; with the backbone anchor, 0.75 interpolates to the midpoint.
    rows = compute_losses(load_points(two_seeds), [0.75], warn=lambda m: None)
    r = next(r for r in rows if r["group"] == "A+random" and r["seed"] == 0 and r["split"] == "id")
    assert r["acc"] == pytest.approx((0.2 + 0.9) / 2)
    # Router curves are not anchored: D was measured at 0.4 and 1.0 only, so 1.0 is its own point.
    rows = compute_losses(load_points(two_seeds), [1.0], warn=lambda m: None)
    assert next(r for r in rows if r["group"] == "D" and r["seed"] == 0 and r["split"] == "id")["loss"] == pytest.approx(0.0)


def test_iso_accuracy_picks_lowest_frac_within_tolerance(two_seeds):
    # Backbones are 0.9 on id. B keeps 0.9 only at 1.0; D keeps 0.78 at 0.4, outside tol 0.01, so 1.0 too.
    rows, contrast = compute_iso(load_points(two_seeds), tol=0.01, warn=lambda m: None)
    r = {(r["group"], r["seed"]): r for r in rows}
    assert r[("B", 0)]["min_frac"] == pytest.approx(1.0)
    assert r[("D", 0)]["min_frac"] == pytest.approx(1.0)
    assert r[("A+random", 0)]["min_frac"] == pytest.approx(1.0)  # anchored at the backbone
    # With tol 0.15, D's 0.78 at frac 0.4 qualifies; B's 0.5 does not: mHC needs 0.6 less compute.
    rows, contrast = compute_iso(load_points(two_seeds), tol=0.15, warn=lambda m: None)
    r = {(r["group"], r["seed"]): r for r in rows}
    assert r[("D", 1)]["min_frac"] == pytest.approx(0.4)
    router = next(c for c in contrast if c["method"] == "router")
    assert router["contrast_mean"] == pytest.approx(0.6)
    assert (router["n_seeds"], router["n_positive"], router["n_negative"]) == (2, 2, 0)
    assert router["sign_test_p"] == pytest.approx(0.5)


def test_iso_accuracy_uses_router_full_reference_and_skips_collapsed(tmp_path, two_seeds):
    hard = {"gate_mode": "hard", "threshold": 0.9}
    full = {"gate_mode": "full"}
    c0 = tmp_path / "C0/ckpt.pt"
    # D0 was trained further: its own full-compute accuracy is 0.95, so 0.94 at frac 0.3 qualifies (tol 0.01).
    d2 = tmp_path / "D0b/ckpt.pt"
    extra = [
        _write(tmp_path, "D0b_hard", d2, _config("mhc", True, 0, 0.1), [_result(hard, 0.3, (0.94, 0.5, 0.3))], c0),
        _write(tmp_path, "D0b_full", d2, _config("mhc", True, 0, 0.1), [_result(full, 1.0, (0.95, 0.5, 0.3))], c0),
    ]
    rows, _ = compute_iso(load_points([*two_seeds, *extra]), tol=0.01, warn=lambda m: None)
    d0 = next(r for r in rows if r["group"] == "D" and r["seed"] == 0)
    assert d0["min_frac"] == pytest.approx(0.3) and d0["reference"] == pytest.approx(0.95)
    # A collapsed router checkpoint (full compute 0.06 vs backbone 0.9) is skipped, not counted as "full accuracy".
    d3 = tmp_path / "D0c/ckpt.pt"
    collapsed = [
        _write(tmp_path, "D0c_hard", d3, _config("mhc", True, 0, 0.2), [_result(hard, 0.2, (0.06, 0.06, 0.06))], c0),
        _write(tmp_path, "D0c_full", d3, _config("mhc", True, 0, 0.2), [_result(full, 1.0, (0.06, 0.06, 0.06))], c0),
    ]
    msgs = []
    rows, _ = compute_iso(load_points([*two_seeds, *collapsed]), tol=0.01, warn=msgs.append)
    d0 = next(r for r in rows if r["group"] == "D" and r["seed"] == 0)
    assert d0["min_frac"] == pytest.approx(1.0) and "D0c" in d0["skipped"] and msgs


def test_sign_test():
    assert sign_test_p(5, 5) == pytest.approx(2 / 32)
    assert sign_test_p(0, 5) == pytest.approx(2 / 32)
    assert sign_test_p(1, 2) == pytest.approx(1.0)
    assert math.isnan(sign_test_p(0, 0))
