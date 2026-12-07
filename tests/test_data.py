import torch

from mhc_adaptive_depth.data import NUM_SPECIAL, TaskConfig, generate_batch, make_eval_set, seq_len, solve


def test_answers_match_reference_solver():
    task = TaskConfig()
    g = torch.Generator().manual_seed(0)
    hops = torch.randint(1, task.max_hops + 1, (200,), generator=g)
    x, y = generate_batch(task, hops, g)
    for i in range(len(y)):
        assert solve(x[i]) == y[i].item()


def test_length_is_independent_of_hops():
    task = TaskConfig()
    for k in (1, 5, task.max_hops):
        x, _ = generate_batch(task, [k] * 4)
        assert x.shape == (4, seq_len(task))


def test_every_entity_has_one_outgoing_link():
    task = TaskConfig()
    x, _ = generate_batch(task, [3] * 16)
    for row in x:
        links = row[1 : 1 + 3 * task.num_links].view(-1, 3)
        assert links[:, 0].unique().numel() == task.num_links
        assert set(links[:, 0].tolist()) == set(links[:, 1].tolist())
        assert (links[:, :2] >= NUM_SPECIAL).all()


def test_eval_sets_are_deterministic_and_differ_by_seed():
    task = TaskConfig()
    a, _ = make_eval_set(task, 4, 8, seed=1)
    b, _ = make_eval_set(task, 4, 8, seed=1)
    c, _ = make_eval_set(task, 4, 8, seed=2)
    assert torch.equal(a, b) and not torch.equal(a, c)
