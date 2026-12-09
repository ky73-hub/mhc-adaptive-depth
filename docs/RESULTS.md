# Results: does mHC make Transformers more robust to learned block skipping?

COMP 640 project. Final results of Wed 2026-12-09: 10 seeds per cell, 3 penalties per router cell. Everything here comes from `results_slots*/` and `runs_slots*/` and can be regenerated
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
trained with a compute penalty (0.05, 0.1, 0.02). Router training also fine-tunes the backbone
(same steps, learning rate and penalty for B and D), so each router model is compared against its own
accuracy with every block executed. A control with the backbone frozen is reported as a finding. Baselines on A and C: skipping the last k blocks,
and skipping blocks at random. 10 seeds per cell (5, then 5 more; see the headline).

## Task

Pointer chasing over positions: the prompt is a 16-slot successor array (slot j holds the index that
follows j on one random cycle), then a start slot and k STEP tokens; the answer is the slot reached
after k hops. Trained on 1–5 hops with a per-hop auxiliary loss (each STEP position predicts the slot
after i hops). Evaluated on 2–5 hops (id), 6–8 (near) and 9–12 (far). Chance is 1/16.

How we got here (a finding in itself; `docs/figures/findings/plateau.png`): the original task (pointer chasing over a list of
`(source, destination)` links, i.e. content-based lookups) never left the "uniform over the prompt
entities" plateau, even with 1-hop examples and the auxiliary loss. Probes showed the model, optimizer
and loop are fine: position-based attention is learned in 100–250 steps, but a single content-based
lookup was not learned in 3000–10000 steps with any allowed knob (learning rate, RoPE, 16x denser
supervision, disjoint key/value vocabularies). The position-based version learns at once.

## Headline: compute at full accuracy

For each learned router, the lowest measured FLOP fraction at which its 2–5-hop accuracy stays within
0.01 of the full-compute accuracy (all router runs on one backbone, all penalties). Lower is better.

Reference: the router model's own accuracy with every block executed (`--mode full`), so the
comparison is not inflated by the extra backbone training during router fine-tuning. Runs whose
full-compute accuracy fell more than 0.10 below the backbone count as collapsed and are excluded.

**Result (all three penalties pooled, 10 seeds): no reliable difference.** B needs 0.71 of full
compute on average, D 0.67; paired difference +0.04 ± 0.19 (95% CI −0.10 to +0.17), mHC lower on
7 of 10 seeds (sign test p = 0.34; paired t-test p = 0.55). With this spread, 10 seeds detect a
difference of about 0.19 at 80% power; a true difference of 0.04 would need about 200 seeds. Fixed and random skipping need 1.00 (they never keep full accuracy) for both
architectures. Figures: `docs/figures/main/iso_accuracy.png`, `acc_vs_flops_id.png`.

| seed | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B (standard) | 0.73 | 0.68 | 0.59 | 0.90 | 0.79 | 0.71 | 0.75 | 0.78 | 0.56 | 0.57 | 0.71 |
| D (mHC) | 0.60 | 0.72 | 0.52 | 0.52 | 0.67 | 0.70 | 0.65 | 0.70 | 0.90 | 0.71 | 0.67 |

**Seeds 5–9 were added after seeing seeds 0–4**, which looked promising (B 0.74, D 0.61, +0.13,
4 of 5). On their own, seeds 5–9 go slightly the other way (B 0.67, D 0.73, −0.06; mHC lower on 3 of 5, one of them a tie, but by less than it is higher on the other two), so
the early effect did not replicate:

| seeds | B | D | B − D | mHC lower |
|---|---|---|---|---|
| 0–4 | 0.74 | 0.61 | +0.13 ± 0.16 | 4 of 5 |
| 5–9 | 0.67 | 0.73 | −0.06 ± 0.18 | 3 of 5 (one essentially tied) |
| 0–9 | 0.71 | 0.67 | +0.04 ± 0.19 | 7 of 10 (p = 0.34) |

Per penalty (each penalty's runs analyzed alone, 10 seeds; a seed is left out where a run broke its backbone or never kept full accuracy at any threshold):

| penalty | B | D | B − D | mHC lower |
|---|---|---|---|---|
| 0.05 | 0.79 | 0.71 | +0.08 ± 0.19 | 8 of 9 (one essentially tied) |
| 0.1 | 0.78 | 0.77 | +0.05 ± 0.13 | 6 of 8 |
| 0.02 | 0.83 | 0.86 | −0.02 ± 0.11 | 2 of 9 |

Three router runs broke their backbones during fine-tuning and are excluded (full-compute accuracy
more than 0.10 below the backbone: B seed 6 at 0.02, B seed 8 at 0.1, D seed 1 at 0.1). The other
fine-tuned backbones stay close to the originals at full compute (B and D both 0.93–1.00 on 2–5 hops).

**Answer to the question:** at this scale, mHC residuals do not make learned block skipping reliably
cheaper. Seed-to-seed variation (±0.19 of compute) is larger than any architecture difference, and
the matched-budget view agrees (loss difference +0.15, +0.03, +0.08, +0.02 at 60/70/80/90% compute,
with standard deviations of 0.02–0.5).

## Other findings

- **Without backbone adaptation, neither architecture can skip blocks** (`docs/figures/findings/frozen_gates.png`). With the backbone frozen
  (penalty 0.05, 5 seeds), the routers keep almost all compute: D's lowest full-accuracy point is
  0.98 of compute on average, and B reaches full accuracy in only 2 of 5 seeds (at 0.99–1.00).
  Dropping just the last block of a frozen backbone already cuts 2–5-hop accuracy to 0.17–0.57.
  The gate logs show a failure specific to frozen training: the penalty pulls every gate toward 0.5,
  and once the standard model's block-0 gate crosses it, accuracy collapses and that gate saturates
  near 0 with no gradient to recover (3 of 5 standard routers; the mHC routers avoid this but keep
  nearly every block).
  So the skipping robustness in the headline comes from the backbone reorganizing under the gates,
  and mHC backbones reorganize to tolerate more skipping.
- **Learned routing works, heuristics do not.** At ~70–80% of full compute the learned routers keep
  ~99% accuracy; skipping the last blocks or random blocks at the same compute gives 25–40%.
- **Where the routers skip** (`layer_exec.png`, at each router's full-accuracy operating point, 10
  seeds): both keep block 1 and skip the middle blocks 3–4 most. The standard router keeps the late
  blocks more (blocks 5–7 executed for about 65–87% of examples vs. 54–66% for mHC; largest gap at
  block 7, 0.87 vs. 0.59), and the mHC router keeps blocks 3–4 more. So the two architectures spread
  computation differently, even though the total compute they need is about the same. Seeds vary a lot.
- **mHC learns this task more slowly** (`backbone_curves.png`): mean id accuracy at 20k steps is
  0.98 for A and 0.94 for C (10 seeds); the means reach 0.9 at about 11k and 16k steps. Seeds vary a
  lot (A_s3 ends at 0.86, C_s3 at 0.89). The mHC backbones are therefore slightly less accurate
  references for the skipping comparison.
- **The mHC streams do separate** (`docs/figures/findings/mhc_streams.png`). All 4 streams start as
  copies of the embedding, so if they stayed copies, C would be A plus overhead. In every seed they
  separate within the first 5k steps: at 20k steps the mean stream spread (relative distance from
  the mean stream) is ≈ 0.43, and streams are read and written differently (read-weight spread ≈ 0.20,
  write-weight spread ≈ 0.29; all ≈ 0 at initialization). The null result is not because mHC
  collapsed to a single stream.
- **No length generalization** (`docs/figures/findings/length_generalization.png`). Every model is at or below chance on 6–12 hops: once a model solves
  2–5 hops its accuracy on longer chains drops to 0.00–0.02, below chance, i.e. it answers something
  systematically wrong (most likely the entity after the last hop count it was trained on). This is
  a property of the unary hop encoding, not of mHC or skipping, so all skipping results use 2–5 hops.
- **Soft gates game the compute penalty.** With soft (continuous) gates the router drove every gate to
  ~0.03 and the blocks learned to scale their outputs up: soft accuracy 1.00, but hard 0/1 gates gave
  0.02 at 38% compute. Straight-through hard gates fixed this.
- **Joint router + backbone training is unstable.** One unfrozen run (mHC, penalty 0.1, seed 1) broke
  its backbone near the end (loss jumped from 0.01 to 2.7; accuracy fell to chance) and one recovered
  from a similar spike. The collapse guard in the analysis excludes such runs.

## Limitations

- Small models (8 layers, d256) and one synthetic task; the result covers 2–5-hop chains only.
- Compute at full accuracy was chosen as the headline after the first results, because the
  pre-registered matched-budget contrast interpolates across the routers' accuracy cliffs (each
  router is accurate down to one compute level, then falls to chance). The pre-registered contrast
  is too noisy to decide anything (standard deviations up to 0.5), because it interpolates across
  the accuracy cliffs. Seeds 5–9 were also added after seeing seeds 0–4; both 5- and 10-seed numbers
  are reported above.
- Sinkhorn with 20 iterations does not fully converge in layer 0: a few tokens get a mixing matrix
  with row sums off by up to 1.0 (mean 0.06); other layers are within 0.1.
- Router fine-tuning also trains the backbone, so B and D are not the frozen A and C plus gates; the
  own-full-compute reference controls for accuracy changes but not for any other change in the
  backbones. The frozen control could not separate the two (routers there barely skip).
- FLOP fractions are analytic (blocks executed), not measured wall-clock time.

## Reproduce

```bash
# headline (unfrozen routers; router-full evaluations give the reference)
python -m mhc_adaptive_depth.analyze results_slots/*.json results_slots_routerfull/*.json --out results_slots/analysis --curve frontier --budgets 0.6 0.7 0.8 0.9
python scripts/make_figures.py --results results_slots --glob "*pen0.*" --extra results_slots/[AC]_s*.json results_slots_routerfull/*.json --runs runs_slots --out docs/figures/main
# secondary findings (plateau, length generalization, mHC streams, frozen gates), from log.jsonl only
python scripts/make_findings_figures.py --out docs/figures/findings
# frozen-backbone control
python -m mhc_adaptive_depth.analyze results_slots_frozen/*.json --out results_slots_frozen/analysis --curve frontier
```
