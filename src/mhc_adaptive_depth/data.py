"""Procedurally generated pointer-chasing task.

Each example shows a random cycle over ``num_links`` distinct entities, written as
shuffled ``src dst ;`` links, then asks for the entity reached after following
``k`` links from a start entity.

Design choices that remove easy shortcuts:
* Every entity in the prompt has exactly one outgoing link (a single cycle), so the
  answer cannot be found by looking for a dead end.
* The prompt has the same length for every ``k``: the hop count is written as
  ``k`` STEP tokens followed by ``max_hops - k`` NOSTEP tokens.
* Entity identities and link order are resampled for every example.

Token layout (T = 1 + 3*L + 2 + max_hops + 1)::

    BOS  (src dst SEP) x L  QUERY start  STEP*k NOSTEP*(max_hops-k)  ANS

The model predicts the answer entity from the final (ANS) position, so no answer
token is ever part of the input (prompt-conditioned, answer-only).

``format="slots"`` (pointer chasing over positions, decided 2026-12-07 after the link format
stalled): the prompt is a successor array instead of shuffled links. Slot j holds the index that
follows j on one random cycle over ``num_links`` indices, so a hop is a lookup by position
rather than by content. Same hop encoding, answer position and evaluation splits::

    BOS  succ[0] succ[1] ... succ[L-1]  QUERY start  STEP*k NOSTEP*(max_hops-k)  ANS

Index i is entity token ``NUM_SPECIAL + i`` (needs ``num_entities >= num_links``).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import torch

PAD, BOS, SEP, QUERY, STEP, NOSTEP, ANS = range(7)
NUM_SPECIAL = 7


@dataclass
class TaskConfig:
    format: str = "links"  # "links" (shuffled src dst pairs) | "slots" (successor array, lookup by position)
    num_entities: int = 64  # size of the entity vocabulary
    num_links: int = 16  # entities (= links) shown per example
    max_hops: int = 12  # number of hop slots in the query; must be < num_links
    # Hop ranges for each evaluation split (inclusive). Adjust after the pilot.
    splits: dict = field(
        default_factory=lambda: {"id": [2, 5], "near": [6, 8], "far": [9, 12]}
    )

    def __post_init__(self) -> None:
        if not 1 <= self.max_hops < self.num_links <= self.num_entities:
            raise ValueError("need 1 <= max_hops < num_links <= num_entities")
        if self.format not in ("links", "slots"):
            raise ValueError(f"unknown task format {self.format!r}")


def vocab_size(task: TaskConfig) -> int:
    return NUM_SPECIAL + task.num_entities


def prompt_len(task: TaskConfig) -> int:
    """Tokens before QUERY: BOS plus the links (3 per link) or the slots (1 per slot)."""
    return 1 + (3 if task.format == "links" else 1) * task.num_links


def seq_len(task: TaskConfig) -> int:
    return prompt_len(task) + 2 + task.max_hops + 1


def split_hops(task: TaskConfig, split: str) -> list[int]:
    lo, hi = task.splits[split]
    return list(range(lo, hi + 1))


def step_positions(task: TaskConfig) -> torch.Tensor:
    """Token positions of the hop slots: the i-th STEP (i = 1..max_hops) sits at index ``[i - 1]``."""
    first = prompt_len(task) + 2  # after BOS, the links/slots, QUERY and the start entity
    return torch.arange(first, first + task.max_hops)


def generate_batch(
    task: TaskConfig,
    hops: torch.Tensor | list[int],
    generator: torch.Generator | None = None,
    return_path: bool = False,
):
    """Return ``(tokens [B, T], answers [B])`` on the CPU for the given hop counts.

    With ``return_path`` also return ``path [B, max_hops]``: the entity reached after
    1, 2, ..., max_hops hops (``path[:, k - 1]`` is the answer for k hops). Used only as an
    auxiliary training target; it draws no extra random numbers, so tokens are unchanged.
    """
    hops = torch.as_tensor(hops, dtype=torch.long).flatten()
    if (hops < 1).any() or (hops > task.max_hops).any():
        raise ValueError(f"hops must lie in [1, {task.max_hops}]")
    B, L, E = hops.numel(), task.num_links, task.num_entities
    if task.format == "slots":
        return _generate_slots(task, hops, generator, return_path)

    # Random cycle of L distinct entities: cycle[:, i] -> cycle[:, (i + 1) % L].
    cycle = torch.rand(B, E, generator=generator).argsort(dim=1)[:, :L]
    successor = cycle.roll(-1, dims=1)

    order = torch.rand(B, L, generator=generator).argsort(dim=1)
    src = cycle.gather(1, order) + NUM_SPECIAL
    dst = successor.gather(1, order) + NUM_SPECIAL
    links = torch.stack([src, dst, torch.full_like(src, SEP)], dim=2).reshape(B, 3 * L)

    start_pos = torch.randint(0, L, (B,), generator=generator)
    start = cycle.gather(1, start_pos[:, None]) + NUM_SPECIAL
    answer = cycle.gather(1, ((start_pos + hops) % L)[:, None]).squeeze(1) + NUM_SPECIAL

    slots = torch.arange(task.max_hops)[None, :] < hops[:, None]
    steps = torch.where(slots, torch.tensor(STEP), torch.tensor(NOSTEP))

    def col(tok: int) -> torch.Tensor:
        return torch.full((B, 1), tok, dtype=torch.long)

    tokens = torch.cat([col(BOS), links, col(QUERY), start, steps, col(ANS)], dim=1)
    if return_path:
        offsets = start_pos[:, None] + torch.arange(1, task.max_hops + 1)[None, :]
        path = cycle.gather(1, offsets % L) + NUM_SPECIAL
        return tokens, answer, path
    return tokens, answer


def _generate_slots(task: TaskConfig, hops: torch.Tensor, generator, return_path: bool):
    B, L = hops.numel(), task.num_links
    cycle = torch.rand(B, L, generator=generator).argsort(dim=1)  # visiting order of the indices
    succ = torch.empty_like(cycle)
    succ.scatter_(1, cycle, cycle.roll(-1, dims=1))  # succ[cycle[i]] = cycle[i + 1]
    start_pos = torch.randint(0, L, (B,), generator=generator)
    start = cycle.gather(1, start_pos[:, None])
    offsets = start_pos[:, None] + torch.arange(1, task.max_hops + 1)[None, :]
    path = cycle.gather(1, offsets % L)  # index reached after 1..max_hops hops
    answer = path.gather(1, (hops - 1)[:, None]).squeeze(1)

    slots = torch.arange(task.max_hops)[None, :] < hops[:, None]
    steps = torch.where(slots, torch.tensor(STEP), torch.tensor(NOSTEP))
    col = lambda tok: torch.full((B, 1), tok, dtype=torch.long)
    tokens = torch.cat([col(BOS), succ + NUM_SPECIAL, col(QUERY), start + NUM_SPECIAL, steps, col(ANS)], dim=1)
    if return_path:
        return tokens, answer + NUM_SPECIAL, path + NUM_SPECIAL
    return tokens, answer + NUM_SPECIAL


def sample_hops(hop_choices: list[int], batch_size: int, generator: torch.Generator | None = None) -> torch.Tensor:
    choices = torch.tensor(hop_choices, dtype=torch.long)
    return choices[torch.randint(0, len(choices), (batch_size,), generator=generator)]


def make_eval_set(task: TaskConfig, hops: int, n: int, seed: int) -> tuple[torch.Tensor, torch.Tensor]:
    """Deterministic evaluation set for one hop count (independent of the training stream)."""
    g = torch.Generator().manual_seed(1_000_003 * seed + hops)
    return generate_batch(task, torch.full((n,), hops), g)


def solve(tokens: torch.Tensor, format: str = "links") -> int:
    """Reference solver that reads one tokenized example; used by tests."""
    t = tokens.tolist()
    q = t.index(QUERY)
    if format == "slots":  # slot j (token position 1 + j) holds the successor of index j
        links = {NUM_SPECIAL + j: t[1 + j] for j in range(q - 1)}
    else:
        links = {t[i]: t[i + 1] for i in range(1, q, 3)}
    cur = t[q + 1]
    for tok in t[q + 2 : -1]:
        if tok == STEP:
            cur = links[cur]
    return cur
