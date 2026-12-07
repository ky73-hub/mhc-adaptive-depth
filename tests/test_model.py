import pytest
import torch

from mhc_adaptive_depth.config import load_config
from mhc_adaptive_depth.data import generate_batch
from mhc_adaptive_depth.model import AdaptiveDepthTransformer, MHCLayer, ResidualLayer, load_backbone, sinkhorn

SMALL = ["model.d_model=32", "model.n_layers=3", "model.n_heads=4", "model.n_streams=3",
         "task.num_entities=24", "task.num_links=10", "task.max_hops=6",
         "task.splits={id: [1, 3], far: [4, 6]}"]


def make(arch="standard", gated=False, skip_path="mix", seed=0):
    torch.manual_seed(seed)
    cfg = load_config(None, SMALL + [f"model.arch={arch}", f"model.gated={str(gated).lower()}",
                                     f"model.skip_path={skip_path}"])
    return AdaptiveDepthTransformer(cfg.model).eval(), cfg


def batch(cfg, n=8):
    return generate_batch(cfg.task, torch.randint(1, cfg.task.max_hops + 1, (n,)))


def test_sinkhorn_is_doubly_stochastic():
    torch.manual_seed(0)
    logits = torch.randn(64, 4, 4)
    H = sinkhorn(logits, iters=20)
    assert (H >= 0).all()
    # Finite Sinkhorn iterations: columns are exact (normalized last), rows approximate.
    assert torch.allclose(H.sum(-2), torch.ones(64, 4), atol=1e-5)
    assert torch.allclose(H.sum(-1), torch.ones(64, 4), atol=1e-3)


def test_sinkhorn_row_error_shrinks_with_iterations():
    torch.manual_seed(0)
    logits = torch.randn(256, 4, 4) * 3  # peaked logits converge slowly
    err = [(sinkhorn(logits, k).sum(-1) - 1).abs().max().item() for k in (5, 20, 100)]
    assert err[0] > err[1] > err[2]


def test_mhc_mixing_starts_near_identity():
    model, cfg = make("mhc")
    conn = model.layers[0].conn
    X = torch.randn(2, 5, cfg.model.n_streams, cfg.model.d_model)
    H = conn.h_res(conn.normalize(X))
    assert (H.diagonal(dim1=-2, dim2=-1) > 0.8).all()


@pytest.mark.parametrize("arch", ["standard", "mhc"])
@pytest.mark.parametrize("mode", ["full", "soft", "ste", "hard", "fixed", "random"])
def test_forward_shapes(arch, mode):
    model, cfg = make(arch, gated=True)
    x, _ = batch(cfg)
    kw = {"fixed_mask": [1, 0, 1]} if mode == "fixed" else {}
    out = model(x, gate_mode=mode, **kw)
    assert out.logits.shape == (8, cfg.model.vocab_size)
    assert out.executed.shape == (8, cfg.model.n_layers)
    assert (out.gate_probs is not None) == (mode in ("soft", "ste", "hard"))


@pytest.mark.parametrize("layer_kind", ["standard", "mhc-mix", "mhc-identity"])
def test_sparse_execution_matches_dense_masking(layer_kind):
    """Computing F only for executed rows must equal computing it everywhere and masking."""
    arch, _, skip = layer_kind.partition("-")
    _, cfg = make(arch, skip_path=skip or "mix")
    torch.manual_seed(1)
    layer = (MHCLayer if arch == "mhc" else ResidualLayer)(cfg.model).eval()
    shape = (6, 7, cfg.model.n_streams, cfg.model.d_model) if arch == "mhc" else (6, 7, cfg.model.d_model)
    state = torch.randn(shape)
    for z in (torch.tensor([1.0, 0, 1, 0, 0, 1]), torch.zeros(6), torch.ones(6)):
        torch.testing.assert_close(layer(state, z, sparse=True), layer(state, z, sparse=False))


def test_fixed_mask_skipping_every_block_executes_nothing():
    for arch in ("standard", "mhc"):
        model, cfg = make(arch)
        x, _ = batch(cfg)
        none = model(x, gate_mode="fixed", fixed_mask=[0, 0, 0])
        assert none.executed.sum() == 0
        full = model(x, gate_mode="full")
        assert not torch.allclose(none.logits, full.logits)


def test_hard_mode_counts_skipped_blocks():
    model, cfg = make("mhc", gated=True)
    for r in model.routers:
        r.proj.bias.data.fill_(-5.0)  # router says skip
    x, _ = batch(cfg)
    out = model(x, gate_mode="hard")
    assert out.executed.sum() == 0


def test_backbone_loads_into_gated_model():
    base, _ = make("mhc", gated=False)
    gated, _ = make("mhc", gated=True, seed=1)
    load_backbone(gated, base.state_dict())
    x, _ = batch(make("mhc")[1])
    torch.testing.assert_close(gated(x, gate_mode="full").logits, base(x, gate_mode="full").logits)


def test_gradients_reach_router_in_soft_and_ste_modes():
    model, cfg = make("mhc", gated=True)
    model.train()
    x, y = batch(cfg)
    for mode in ("soft", "ste"):
        model.zero_grad()
        out = model(x, gate_mode=mode)
        (torch.nn.functional.cross_entropy(out.logits, y) + out.gate_probs.mean()).backward()
        assert model.routers[0].proj.bias.grad is not None and model.routers[0].proj.bias.grad.abs() > 0
