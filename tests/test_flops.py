import torch

from mhc_adaptive_depth.config import load_config
from mhc_adaptive_depth.data import seq_len
from mhc_adaptive_depth.flops import full_flops, inference_flops


def cfg_for(arch, skip_path="mix"):
    return load_config(None, [f"model.arch={arch}", f"model.skip_path={skip_path}"])


def test_skipping_reduces_flops_but_mhc_skip_is_not_free():
    cfg = cfg_for("mhc")
    T, L = seq_len(cfg.task), cfg.model.n_layers
    none = inference_flops(cfg.model, T, torch.zeros(1, L), router_used=True)
    half = inference_flops(cfg.model, T, torch.tensor([[1.0, 0] * (L // 2)]), router_used=True)
    full = inference_flops(cfg.model, T, torch.ones(1, L), router_used=True)
    head_only = 2 * cfg.model.d_model * cfg.model.vocab_size
    assert head_only < none < half < full


def test_identity_skip_path_is_cheaper_when_everything_is_skipped():
    T = seq_len(cfg_for("mhc").task)
    mix, ident = cfg_for("mhc", "mix").model, cfg_for("mhc", "identity").model
    zeros = torch.zeros(1, mix.n_layers)
    assert inference_flops(ident, T, zeros, False) < inference_flops(mix, T, zeros, False)


def test_mhc_full_compute_costs_more_than_standard():
    s, m = cfg_for("standard"), cfg_for("mhc")
    T = seq_len(s.task)
    assert full_flops(s.model, T) < full_flops(m.model, T) < 1.2 * full_flops(s.model, T)
