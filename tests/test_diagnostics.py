import json
import math
import sys

import pytest
import torch

from mhc_adaptive_depth.model import h_res_stats
from test_model import SMALL, batch, make


def test_h_res_stats_on_identity_and_uniform():
    n = 4
    s = h_res_stats(torch.eye(n).expand(2, 5, n, n))
    assert s["diag_mass"] == pytest.approx(1.0) and s["row_err_max"] == pytest.approx(0.0)
    s = h_res_stats(torch.full((2, n, n), 1.0 / n))
    assert s["diag_mass"] == pytest.approx(1.0 / n)
    H = torch.eye(n)
    H[0, 0] = 1.05
    assert h_res_stats(H)["row_err_max"] == pytest.approx(0.05)


@pytest.mark.parametrize("gate_mode", ["full", "soft", "hard"])
def test_diagnostics_do_not_change_outputs_and_report_every_layer(gate_mode):
    model, cfg = make("mhc", gated=True)
    x, _ = batch(cfg)
    ref = model(x, gate_mode=gate_mode).logits
    model.set_diagnostics(True)
    out = model(x, gate_mode=gate_mode).logits
    diag = model.pop_diagnostics()
    assert torch.equal(ref, out)
    L = cfg.model.n_layers
    assert set(diag) == {"h_res_row_err_max", "h_res_row_err_mean", "h_res_diag_mass",
                         "stream_spread", "h_pre_spread", "h_post_spread"}
    assert all(len(v) == L for v in diag.values())
    # R starts near the identity (res_init_diag=4) and Sinkhorn has converged at init.
    assert all(0.8 < d <= 1.0 for d in diag["h_res_diag_mass"])
    assert all(e < 1e-3 for e in diag["h_res_row_err_max"])
    assert all(layer.conn.stats is None for layer in model.layers)  # recording turned off


def test_standard_model_has_no_h_res_diagnostics():
    model, _ = make("standard")
    model.set_diagnostics(True)
    assert model.pop_diagnostics() == {}


def test_training_log_contains_per_layer_diagnostics(tmp_path, monkeypatch):
    from mhc_adaptive_depth import train

    common = ["--set", *SMALL, "train.batch_size=8", "train.warmup_steps=1", "train.log_every=1",
              "train.eval_every=100", "train.eval_examples_per_hop=4", "model.arch=mhc"]
    monkeypatch.setattr(sys, "argv", ["train", "--out", str(tmp_path / "C"), *common, "train.steps=2"])
    train.main()
    recs = [json.loads(l) for l in (tmp_path / "C/log.jsonl").read_text().splitlines()]
    diag = [r["diag"] for r in recs if "eval" not in r]
    assert len(diag) == 2 and len(diag[0]["h_res_diag_mass"]) == 3 and "gate_prob" not in diag[0]

    monkeypatch.setattr(sys, "argv", ["train", "--out", str(tmp_path / "D"), "--init-from", str(tmp_path / "C/ckpt.pt"),
                                      *common, "train.steps=1", "train.stage=router"])
    train.main()
    rec = json.loads((tmp_path / "D/log.jsonl").read_text().splitlines()[0])
    assert len(rec["diag"]["gate_prob"]) == 3
    assert all(not math.isnan(p) and 0 < p < 1 for p in rec["diag"]["gate_prob"])
    assert json.loads((tmp_path / "D/meta.json").read_text())["init_from"].endswith("ckpt.pt")


def test_stream_spread_detects_identical_and_distinct_streams():
    from mhc_adaptive_depth.model import stream_spread

    x = torch.randn(2, 5, 1, 8)
    assert stream_spread(x.expand(-1, -1, 4, -1)) == pytest.approx(0.0, abs=1e-6)
    X = torch.cat([x + 1, x - 1], dim=2)  # streams = mean +/- 1
    m = x.norm(dim=-1)
    expected = (torch.ones(8).norm() / m).mean().item()
    assert stream_spread(X) == pytest.approx(expected, rel=1e-5)


def test_symmetric_init_gives_nearly_identical_streams():
    # Documents the current parameterization: streams start as copies and stay near-copies at init.
    model, cfg = make("mhc")
    x, _ = batch(cfg)
    model.set_diagnostics(True)
    model(x)
    diag = model.pop_diagnostics()
    assert all(s < 0.05 for s in diag["stream_spread"])
    assert all(s < 0.01 for s in diag["h_pre_spread"])
