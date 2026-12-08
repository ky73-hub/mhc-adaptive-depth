# Results: does mHC make Transformers more robust to learned block skipping?

COMP 640 project. Draft of Tue 2026-12-08; the frozen-backbone numbers (the main result) fill in as
the runs finish. Everything here comes from `results_slots*/` and `runs_slots*/` and can be regenerated
with `analyze.py` and `scripts/make_figures.py` (commands at the end).

## Question and design

Question: at matched inference compute, does a Transformer with mHC residuals (4 residual streams mixed
by Sinkhorn-constrained matrices) lose less accuracy than one with standard residuals when a learned
router skips blocks?

2x2 design, same size and training for every cell (8 layers, d_model 256, 8 heads; mHC with 4 streams):

| | full compute | + learned router |
|---|---|---|
| standard residual | A | B (router trained on A) |
| mHC | C | D (router trained on C) |

The router makes one execute/skip decision per block and sequence (straight-through hard gates),
trained with a compute penalty (0.05, 0.1, 0.02). **The backbone is frozen during router training**,
so B and D differ from A and C only by the gates. Baselines on A and C: skipping the last k blocks,
and skipping blocks at random. 5 seeds per cell.

## Task

Pointer chasing over positions: the prompt is a 16-slot successor array (slot j holds the index that
follows j on one random cycle), then a start slot and k STEP tokens; the answer is the slot reached
after k hops. Trained on 1–5 hops with a per-hop auxiliary loss (each STEP position predicts the slot
after i hops). Evaluated on 2–5 hops (id), 6–8 (near) and 9–12 (far). Chance is 1/16.

How we got here (a finding in itself): the original task (pointer chasing over a list of
`(source, destination)` links, i.e. content-based lookups) never left the "uniform over the prompt
entities" plateau, even with 1-hop examples and the auxiliary loss. Probes showed the model, optimizer
and loop are fine: position-based attention is learned in 100–250 steps, but a single content-based
lookup was not learned in 3000–10000 steps with any allowed knob (learning rate, RoPE, 16x denser
supervision, disjoint key/value vocabularies). The position-based version learns at once.

## Headline: compute at full accuracy

For each learned router, the lowest measured FLOP fraction at which its 2–5-hop accuracy stays within
0.01 of the full-compute accuracy (all router runs on one backbone, all penalties). Lower is better.

**Frozen backbone (main result): pending** (`results_slots_frozen/`, `docs/figures/frozen/`).

Unfrozen routers (router training also fine-tuned the backbone; supplementary): B needs 0.82 of
full compute on average, D 0.66; paired difference +0.17 ± 0.14, mHC lower on 5 of 5 seeds (sign test
p = 0.06, the smallest possible with 5 seeds). Fixed and random skipping need 1.00 (they never keep
full accuracy) for both architectures. Figure: `docs/figures/unfrozen/iso_accuracy.png`.

## Other findings

- **Learned routing works, heuristics do not.** At ~70–80% of full compute the learned routers keep
  ~99% accuracy; skipping the last blocks or random blocks at the same compute gives 25–40%.
- **Where the routers skip** (`layer_exec.png`): the standard router keeps the late blocks (5–8 at
  86–100%) and skips in the middle; the mHC router keeps block 1 and skips the late blocks far more
  (blocks 5–7 at 39–61%). The multi-stream residual seems to let later blocks be bypassed.
- **mHC learns this task more slowly** (`backbone_curves.png`): mean id accuracy at 20k steps is
  about 0.97 for A and 0.95 for C; C reaches 0.9 several thousand steps later. Seeds vary a lot (A_s3
  and C_s3 end at 0.86 and 0.89).
- **No length generalization.** Every model is at or below chance on 6–12 hops: once a model solves
  2–5 hops its accuracy on longer chains drops to 0.00–0.02, below chance, i.e. it answers something
  systematically wrong (most likely the entity after the last hop count it was trained on). This is
  a property of the unary hop encoding, not of mHC or skipping, so all skipping results use 2–5 hops.
- **Soft gates game the compute penalty.** With soft (continuous) gates the router drove every gate to
  ~0.03 and the blocks learned to scale their outputs up: soft accuracy 1.00, but hard 0/1 gates gave
  0.02 at 38% compute. Straight-through hard gates fixed this.
- **Joint router + backbone training is unstable.** One unfrozen run (mHC, penalty 0.1, seed 1) broke
  its backbone near the end (loss jumped from 0.01 to 2.7; accuracy fell to chance) and one recovered
  from a similar spike. Freezing the backbone removes this failure mode.

## Limitations

- Small models (8 layers, d256) and one synthetic task; the result covers 2–5-hop chains only.
- Compute at full accuracy was chosen as the headline after the first results, because the
  pre-registered matched-budget contrast interpolates across the routers' accuracy cliffs (each
  router is accurate down to one compute level, then falls to chance). The pre-registered contrast
  points the same way (+0.10 at 75% compute, unfrozen, n=5) but is noisy.
- Sinkhorn with 20 iterations does not fully converge in layer 0: a few tokens get a mixing matrix
  with row sums off by up to 1.0 (mean 0.06); other layers are within 0.1.
- FLOP fractions are analytic (blocks executed), not measured wall-clock time.

## Reproduce

```bash
python -m mhc_adaptive_depth.analyze results_slots_frozen/*.json --out results_slots_frozen/analysis --curve frontier
python scripts/make_figures.py --results results_slots_frozen --runs runs_slots --out docs/figures/frozen
```
