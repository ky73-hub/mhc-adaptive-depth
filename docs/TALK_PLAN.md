# Talk plan: 21-minute recorded presentation

Slide-by-slide content for the final presentation (record by Fri 2026-12-11). Every number below is
from `docs/RESULTS.md` / `results_slots*/`; every figure is in `docs/figures/` (regenerate with the
commands at the end of `docs/RESULTS.md`). Section timings are the course's: intro 3', models and
datasets 4', methodology 6', experiments 7', conclusion 1'. About 18 slides plus backups.

Color convention on every figure: **blue = standard residual (A, B), orange = mHC (C, D)**. Keep it on
the slides you draw yourself (diagrams, tables).

---

## 1. Introduction (3 min, slides 1–3)

**Slide 1: Title.** "Adaptive Depth Routing in Hyper-Connected Transformers". Name, COMP 640, date.

**Slide 2: Motivation.**
- Not every input needs every layer: *adaptive depth* (skip blocks per input) saves inference compute.
- Skipping hurts a standard Transformer because each block writes its update into one residual
  stream, and later blocks expect it there.
- mHC (manifold-constrained Hyper-Connections, Xie et al. 2025) widens the residual into n parallel
  streams mixed by doubly stochastic matrices (Sinkhorn). The intuition for this project: redundant streams
  and norm-preserving mixing might make a missing block's update easier to absorb.

**Slide 3: Research question and hypothesis.**
- *At matched inference compute, does a Transformer with mHC residuals lose less accuracy than one with
  standard residuals when a learned router skips blocks?* (originally also: on chains longer than seen
  in training)
- Hypothesis: yes, the mHC router can keep full accuracy with fewer FLOPs.
- One-line answer up front (good for a recorded talk): **at this scale, no reliable difference.**

## 2. Models and datasets (4 min, slides 4–7)

**Slide 4: Two residual paths (diagram you draw).**
```
standard:  h_next = h + z · F(h)
mHC:       X_next = R(X) + z · W(F(P(X)))       X = 4 streams × d_model
```
- F = attention + MLP (the expensive part); z ∈ {0, 1} = execute or skip this block.
- P reads the streams into one input (weights H_pre), W writes F's output back to each stream
  (H_post), R mixes streams with H_res, a 4×4 doubly stochastic matrix (Sinkhorn, 20 iterations).
  All three are token-dependent. One mHC connection wraps the whole block (paper: per sublayer).
- When a block is skipped, mHC still mixes the streams (R is cheap), standard just passes h through.
- Size (same for all cells): 8 layers, d_model 256, 8 heads, MLP ×4; mHC with 4 streams.
  Parameters: standard 6.32M, mHC 6.52M. FLOPs per example (32 tokens): 407M vs. 423M (+3.9%).

**Slide 5: The learned router.**
- One router per block: a linear layer on the mean hidden state of the prompt → one execute/skip
  decision per block **per sequence**.
- Training loss = cross-entropy + λ · (fraction of blocks executed), λ ∈ {0.02, 0.05, 0.1}.
- Hard 0/1 gates with a straight-through estimator (STE). Gates start open (p ≈ 0.95).
- At test time: execute block if p > threshold; sweeping the threshold (0.3–0.95) gives operating
  points at different compute.

**Slide 6: Task: pointer chasing (procedurally generated).** Draw one example:
```
BOS  3 12 13 14 8 1 11 6 7 0 15 9 2 10 5 4  QUERY 13  STEP STEP STEP NOSTEP×9  ANS  →  4
     slot 0 1  2  3 ...                 15
```
Slot j holds the successor of j on one random 16-cycle. Start at 13, follow 3 hops: 13 → 10 → 15 → 4.
- Hop count written as k STEP tokens, padded to 12 with NOSTEP (fixed length, 32 tokens).
- Train on 1–5 hops; test on 2–5 (in-distribution, "id"), 6–8 (near), 9–12 (far). Chance = 1/16.
- Per-hop auxiliary loss: the i-th STEP position also predicts the slot after i hops (training only).
- Fresh random cycle every example, so there is nothing to memorize.

**Slide 7: How we got to this task.** Figure: `docs/figures/findings/plateau.png`.
- The first version listed links as shuffled `(source, destination)` pairs: a content-based lookup.
  It never left the chance plateau (loss ln 16), with 1-hop examples or with the per-hop loss added.
- Probes: position-based attention is learned in 100–250 steps; one content-based lookup is not learned
  in 3,000–10,000 steps with any allowed setting. The slot array (lookup by position) learns at once.
- One sentence is enough; it shows the task was debugged, not chosen to get a result.

## 3. Methodology (6 min, slides 8–11)

**Slide 8: The 2×2 design (table you draw).**

| | full compute | + learned router |
|---|---|---|
| standard residual | A | B = A + router |
| mHC | C | D = C + router |

- Backbones A and C: 20k steps, batch 256, lr 5e-4, fp16 autocast, AMD RX 6600.
- Routers B and D: 5k steps from the backbone, lr 3e-4, three penalties; identical procedure for both.
- Router training also fine-tunes the backbone (frozen-backbone control: slide 15).
- 10 seeds per cell; seeds pair A with B and C with D. 30 router runs per family.
- Baselines on A and C, no training: skip the last k blocks (k = 1–4), skip random blocks (p = 0.25, 0.5, 0.75).

**Slide 9: The metric: compute needed to keep full accuracy.**
- For each router: the lowest FLOP fraction (of its own backbone) at which 2–5-hop accuracy stays
  within 0.01 of full-compute accuracy. Lower = more skippable. Pooled over the three penalties.
- Reference = the router model with every block executed, so extra fine-tuning is not counted as skipping.
- Runs whose full-compute accuracy fell > 0.10 below the backbone count as collapsed and are excluded (3 of 60).
- Paired by seed: B − D > 0 means mHC needs less compute.
- Be upfront: the planned metric was the accuracy loss at fixed budgets (60/70/80/90%). Each router is a
  cliff (accurate down to one compute level, then chance), so interpolating between points was
  meaningless; this metric was chosen after the first results. Both are reported (backup slide).

**Slide 10: Does mHC actually use its streams?** Figure: `docs/figures/findings/mhc_streams.png`.
- All 4 streams start as copies of the embedding; if they stayed copies, mHC would just be a standard
  residual plus overhead and the comparison would be empty.
- They separate in every seed: stream spread ≈ 0.43, read-weight spread ≈ 0.20, write-weight spread
  ≈ 0.29 at the end (≈ 0 at initialization). So C is genuinely multi-stream.
- Caveat: Sinkhorn at 20 iterations does not fully converge in layer 0 (row sums off by up to 1.0 for a
  few tokens, mean 0.06); other layers within 0.1.

**Slide 11: Two design fixes along the way.**
- Soft (continuous) gates gamed the penalty: every gate went to p ≈ 0.03 while the blocks scaled their
  outputs up (soft accuracy 1.00; with real 0/1 gates 0.02 at 38% compute). STE hard gates fixed it.
- Joint router + backbone training is occasionally unstable: 3 of 60 runs broke their backbone (excluded).

## 4. Experiments and results (7 min, slides 12–17)

**Slide 12: Backbones.** Figure: `docs/figures/main/backbone_curves.png`.
- Both learn 2–5 hops; mHC more slowly: mean id accuracy 0.98 (A) vs. 0.94 (C) at 20k steps;
  the means reach 0.9 at ≈ 11k vs. ≈ 16k steps.

**Slide 13: Learned routing works; heuristics do not.** Figure: `docs/figures/main/acc_vs_flops_id.png`.
- At 70–80% of full compute, learned routers keep ≈ 99% accuracy; dropping the last blocks or random
  blocks at the same compute gives 25–40%.
- Each staircase is one seed: accurate down to a compute level, then a cliff to chance.

**Slide 14: Headline.** Figure: `docs/figures/main/iso_accuracy.png`.
- Standard router needs **0.71** of full compute, mHC router **0.67**.
- Paired difference **+0.04 ± 0.19** (mean ± sd over 10 seeds); 95% CI **[−0.10, +0.17]**;
  mHC lower on 7 of 10 seeds (sign test p = 0.34; paired t-test p = 0.55).
- Seed-to-seed spread (±0.19) is much larger than the architecture difference.
- Honesty point (say it): seeds 0–4 looked promising (+0.13, 4 of 5); seeds 5–9 were added after seeing
  them and went the other way (−0.06), so the early effect did not replicate.

| seeds | B (standard) | D (mHC) | B − D | mHC lower |
|---|---|---|---|---|
| 0–4 | 0.74 | 0.61 | +0.13 ± 0.16 | 4 of 5 |
| 5–9 | 0.67 | 0.73 | −0.06 ± 0.18 | 3 of 5 |
| 0–9 | 0.71 | 0.67 | +0.04 ± 0.19 | 7 of 10 |

**Slide 15: Without backbone adaptation, nothing can be skipped.** Figure: `docs/figures/findings/frozen_gates.png`.
- Frozen backbone, penalty 0.05, 5 seeds: D keeps 0.98 of compute on average; B reaches full accuracy in
  only 2 of 5 seeds (at 0.99–1.00). Dropping just the last block of a frozen backbone: 0.17–0.57 accuracy.
- Failure mode (left panel): the penalty pulls every gate toward 0.5; when the standard model's block-1
  gate crosses it, accuracy collapses and the gate saturates at 0 with no gradient back (3 of 5 standard
  routers). mHC routers avoid this but keep almost every block.
- Takeaway: the skipping in the headline comes from the backbone reorganizing under the router.

**Slide 16: Where the routers skip.** Figure: `docs/figures/main/layer_exec.png`.
- Both keep block 1 and skip the middle blocks (3–4) most.
- Standard keeps the late blocks more (block 7: 0.87 vs. 0.59 of examples); mHC keeps blocks 3–4 more.
- Same total compute, different distribution; seeds vary a lot.

**Slide 17: No length generalization.** Figure: `docs/figures/findings/length_generalization.png`.
- Both backbones: ≈ 1.0 on 2–4 hops, 0.77–0.91 on 5 hops, then **below chance** (0.00–0.03) on 6–12.
- Below chance = systematically wrong, likely answering with the last trained hop count; the unary hop
  encoding puts STEP tokens in positions never seen in training.
- So the "longer chains" part of the question could not be tested; all skipping results use 2–5 hops.

## 5. Conclusion (1 min, slide 18)

**Slide 18: Takeaways.**
- Learned block skipping saves ≈ 30% of compute at full accuracy for both residual types; fixed or random
  skipping cannot.
- mHC does **not** make skipping reliably cheaper here: 0.67 vs. 0.71 of compute, CI [−0.10, +0.17].
  10 seeds could detect a difference of about 0.19; finding one of 0.04 would take ≈ 200 seeds.
- What enables skipping is adaptation of the backbone, not the residual type.
- Limitations / next: small models (6M params) and one synthetic task; length generalization needs a
  different hop encoding; FLOPs are analytic, not wall-clock; Sinkhorn convergence in layer 0.

## Backup slides (for questions)

- **Per-penalty table** (`docs/RESULTS.md`): 0.05 +0.08 (8 of 9), 0.1 +0.05 (6 of 8), 0.02 −0.02 (2 of 9).
- **Pre-planned matched-budget contrast** (`results_slots/analysis/summary.md`): loss difference
  +0.15, +0.03, +0.08, +0.02 at 60/70/80/90% compute, sd up to 0.5. Too noisy because it interpolates across cliffs.
- **Excluded runs:** B seed 6 @ 0.02, B seed 8 @ 0.1, D seed 1 @ 0.1 (backbone broke during router training).
- **Compute budget:** one seed of A–D ≈ 5 GPU-hours on an RX 6600 (8 GB); C ≈ 2.7 h per backbone alone.

## Likely questions, short answers

- *Is the mHC backbone handicapped by being less accurate?* The reference is each router model's own
  full-compute accuracy, so the metric measures loss from skipping, not absolute accuracy. Seed 2,
  where both backbones are saturated (≥ 0.995), gives B 0.59 vs. D 0.52, within the seed-to-seed spread.
- *Why per-sequence, not per-token routing?* One decision per block and input drops the whole block for
  that input, which tests block skippability directly; per-token routing (Mixture-of-Depths style) was out of scope.
- *Why is mHC slower to learn?* Not studied; possibly the near-identity H_res and extra coefficients at
  this small scale. The mHC paper evaluates far larger models.
- *Did you tune for mHC?* No tuning for either family: same lr, steps, batch and router settings for A–D.
- *Why not more seeds?* Each seed of all four cells is ≈ 5 GPU-hours on one consumer GPU; 10 seeds was the budget.
