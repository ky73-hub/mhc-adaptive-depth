import json

import torch

from mhc_adaptive_depth import train
from mhc_adaptive_depth.data import STEP, TaskConfig, generate_batch, solve, step_positions
from test_model import SMALL, batch, make


def test_path_targets_follow_the_links_and_do_not_change_the_batch():
    task = TaskConfig(num_entities=24, num_links=10, max_hops=6)
    hops = torch.tensor([1, 2, 3, 4, 5, 6] * 4)
    x0, y0 = generate_batch(task, hops, torch.Generator().manual_seed(0))
    x, y, path = generate_batch(task, hops, torch.Generator().manual_seed(0), return_path=True)
    assert torch.equal(x, x0) and torch.equal(y, y0)  # no extra randomness drawn
    assert path.shape == (len(hops), task.max_hops)
    assert torch.equal(path[torch.arange(len(hops)), hops - 1], y)
    pos = step_positions(task)
    for b in range(len(hops)):
        assert (x[b, pos[: hops[b]]] == STEP).all()
        for i in range(1, task.max_hops + 1):  # path[i-1] = answer of the same prompt with i hops
            xi = x[b].clone()
            xi[pos] = torch.where(torch.arange(task.max_hops) < i, STEP, STEP + 1)
            assert solve(xi) == path[b, i - 1].item()


def test_aux_positions_add_logits_without_changing_the_answer_logits():
    for arch in ("standard", "mhc"):
        model, cfg = make(arch)
        x, _ = batch(cfg)
        pos = step_positions(cfg.task)
        ref = model(x)
        out = model(x, aux_positions=pos)
        assert ref.aux_logits is None
        assert torch.equal(out.logits, ref.logits)
        assert out.aux_logits.shape == (x.shape[0], len(pos), cfg.model.vocab_size)


def test_training_with_aux_loss_logs_it_and_default_is_off(tmp_path):
    common = ["--set", *SMALL, "train.batch_size=8", "train.warmup_steps=1", "train.log_every=1",
              "train.eval_every=100", "train.eval_examples_per_hop=4", "train.steps=2", "train.device=cpu"]
    train.main(["--out", str(tmp_path / "aux"), *common, "train.aux_weight=1.0", "model.arch=mhc"])
    recs = [json.loads(l) for l in (tmp_path / "aux/log.jsonl").read_text().splitlines() if '"eval"' not in l]
    assert all(r["aux_loss"] > 0 for r in recs)
    train.main(["--out", str(tmp_path / "plain"), *common])
    recs = [json.loads(l) for l in (tmp_path / "plain/log.jsonl").read_text().splitlines()]
    assert not any("aux_loss" in r for r in recs)
