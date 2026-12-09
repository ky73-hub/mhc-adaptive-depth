# Results: does mHC make Transformers more robust to learned block skipping?

COMP 640 project. Results of Tue 2026-12-08: all runs finished (3 penalties x 5 seeds per router cell). Everything here comes from `results_slots*/` and `runs_slots*/` and can be regenerated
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

Reference: the router model's own accuracy with every block executed (`--mode full`), so the
comparison is not inflated by the extra backbone training during router fine-tuning. Runs whose
full-compute accuracy fell more than 0.10 below the backbone count as collapsed and are excluded.

**Result (all three penalties pooled, 5 seeds):** B needs 0.74 of full compute on average, D 0.61;
paired difference +0.13 ± 0.16, mHC lower on 4 of 5 seeds (sign test p = 0.38). Fixed and random
skipping need 1.00 (they never keep full accuracy) for both architectures. Figures:
`docs/figures/main/iso_accuracy.png`, `acc_vs_flops_id.png`.

| seed | 0 | 1 | 2 | 3 | 4 | mean |
|---|---|---|---|---|---|---|
| B (standard) | 0.73 | 0.68 | 0.59 | 0.90 | 0.79 | 0.74 |
| D (mHC) | 0.60 | 0.72 | 0.52 | 0.52 | 0.67 | 0.61 |

Per penalty (each penalty's runs analyzed alone; mean over seeds):

| penalty | B | D | B − D | mHC lower |
|---|---|---|---|---|
| 0.05 | 0.82 | 0.66 | +0.17 ± 0.14 | 5 of 5 (p = 0.06) |
| 0.1 | 0.75 | 0.72 | +0.05 ± 0.14 | 3 of 4 (one D run collapsed) |
| 0.02 | 0.88 | 0.86 | +0.03 ± 0.12 | 2 of 5 |

The mean favours mHC at every penalty, but only penalty 0.05 is consistent across seeds; at a weak
penalty (0.02) neither router skips much. The direction is stable, the size is not established.

The fine-tuned backbones stay close to the originals at full compute (B 0.93–1.00, D 0.96–1.00 on
2–5 hops).

## Other findings

- **Without backbone adaptation, neither architecture can skip blocks.** With the backbone frozen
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
- **Where the routers skip** (`layer_exec.png`, at each router's full-accuracy operating point): both
  skip the middle blocks 3–4 most; the standard router keeps the late blocks (5–8 executed for about
  77–89% of examples), while the mHC router always runs block 1 and skips the late blocks far more
  (blocks 5–7 at about 39–58%). The multi-stream residual seems to let later blocks be bypassed.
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
  from a similar spike. The collapse guard in the analysis excludes such runs.

## Limitations

- Small models (8 layers, d256) and one synthetic task; the result covers 2–5-hop chains only.
- Compute at full accuracy was chosen as the headline after the first results, because the
  pre-registered matched-budget contrast interpolates across the routers' accuracy cliffs (each
  router is accurate down to one compute level, then falls to chance). The pre-registered contrast
  points the same way (all penalties: +0.32, +0.05, +0.15, +0.02 at 60/70/80/90% compute, n=3–5)
  but with standard deviations of 0.3–0.6, because it interpolates across the accuracy cliffs.
- Sinkhorn with 20 iterations does not fully converge in layer 0: a few tokens get a mixing matrix
  with row sums off by up to 1.0 (mean 0.06); other layers are within 0.1.
- Router fine-tuning also trains the backbone, so B and D are not the frozen A and C plus gates; the
  own-full-compute reference controls for accuracy changes but not for any other change in the
  backbones. The frozen control could not separate the two (routers there barely skip).
- FLOP fractions are analytic (blocks executed), not measured wall-clock time.

## Reproduce

```bash
# headline (unfrozen routers; router-full evaluations give the reference)
python -m mhc_adaptive_depth.analyze results_slots/*.json results_slots_routerfull/*.json --out results_slots/analysis --curve frontier
python scripts/make_figures.py --results results_slots --glob "*pen0.*" --extra results_slots/[AC]_s*.json results_slots_routerfull/*.json --runs runs_slots --out docs/figures/main
# frozen-backbone control
python -m mhc_adaptive_depth.analyze results_slots_frozen/*.json --out results_slots_frozen/analysis --curve frontier
```
