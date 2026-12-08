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


# --- format="slots": pointer chasing over positions -------------------------------------------

from mhc_adaptive_depth.data import QUERY, STEP, step_positions  # noqa: E402

SLOTS = dict(format="slots", num_entities=16, num_links=16, max_hops=12)


def test_slots_answers_and_paths_match_reference_solver():
    task = TaskConfig(**SLOTS)
    hops = torch.arange(1, 13).repeat(8)
    x, y, path = generate_batch(task, hops, torch.Generator().manual_seed(0), return_path=True)
    assert x.shape == (len(hops), seq_len(task)) == (len(hops), 1 + 16 + 2 + 12 + 1)
    pos = step_positions(task)
    for b in range(len(hops)):
        assert solve(x[b], "slots") == y[b].item() == path[b, hops[b] - 1].item()
        assert (x[b, pos[: hops[b]]] == STEP).all() and x[b, pos[0] - 2] == QUERY
        for i in range(1, task.max_hops + 1):
            xi = x[b].clone()
            xi[pos] = torch.where(torch.arange(task.max_hops) < i, STEP, STEP + 1)
            assert solve(xi, "slots") == path[b, i - 1].item()


def test_slots_form_one_cycle_without_fixed_points():
    task = TaskConfig(**SLOTS)
    x, _ = generate_batch(task, torch.full((64,), 3), torch.Generator().manual_seed(1))
    succ = x[:, 1:17] - NUM_SPECIAL
    assert (succ.sort(dim=1).values == torch.arange(16)).all()  # a permutation of the indices
    for b in range(len(succ)):
        seen, cur = set(), 0
        for _ in range(16):
            seen.add(cur)
            cur = succ[b, cur].item()
        assert cur == 0 and len(seen) == 16  # a single 16-cycle: returns after exactly 16 hops


def test_slots_length_independent_of_hops_and_eval_sets_deterministic():
    task = TaskConfig(**SLOTS)
    assert {generate_batch(task, [k])[0].shape[1] for k in range(1, 13)} == {seq_len(task)}
    a = make_eval_set(task, 4, 32, seed=7)
    b = make_eval_set(task, 4, 32, seed=7)
    assert torch.equal(a[0], b[0]) and torch.equal(a[1], b[1])


def test_unknown_format_rejected():
    import pytest
    with pytest.raises(ValueError):
        TaskConfig(format="graph")
