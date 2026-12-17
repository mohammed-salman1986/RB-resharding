# Item 03 — isolating residual-risk balancing: frozen plan

Written before any run of `run_ablation.py`. The time and the separate SHA-256 fingerprints of this plan, the code and the analysis are in `plan_freeze.json`.

## Question
Which part of RB's advantage over Hybrid comes from the trust ordering of non-suspects (the weight function), which from the balancing step, which from the risk constraint in the CST step, and how much of it is paid for by migration?

## Seeds and settings
- New seeds 500–539 (40). They were not used before, and in particular not for tuning (RB was tuned on seeds 10–19).
- 100 nodes, 8 shards. Seven settings: base (h = 20), trust noise σ = 0.05 and σ = 0.10, on-off period 2 and period 8 (paper window: decisions 1–11), on-off period 8 over 45 decisions (scored window: decisions 13–44) and h = 30. The defaults are otherwise those of v2.
- For a given seed, every variant shares the initial state and the traffic and voting streams (v2).

## Variants (all with the same shield margin and the same minimum-swap repair, `hdshard_v3/variants.py`)
1. **Weight function** (balance and cap on): exp (RB), linear `max(0, 1 − d/2s)` (same area as exp), rank (`1 − r/n`), binary (suspects 1, others 0), and shuffled exp weights, with 10 independent random paths (`[seed, 10101, path]`).
2. **2×2 ablation** (exp weights): none (= Hybrid), balance only, cap only, both (= RB).
   - Unified constraint ("cap"): during the CST step, no swap may raise R(x) = max_k L_k / f_k above its value at the start of that step. In RB this is exactly the v2 rule. It is defined in the code docstring of `variants.py`. The v2 RC variant (25% slack) is a different rule and is not one of the four cells.
3. **Common migration cap**: RB and Hybrid with a cap of 10, 15, 20 or 30% of nodes moved per decision. Repair is never limited, because it is the guarantee. If repair alone moves more nodes than the cap, the cycle is logged as a conflict and the later steps cannot add moves.
4. Random, used only to normalise throughput.

## Metrics
For each cell: the over-limit shard rate (%), the number of over-limit shard-cycles, the runs with at least one breach (of 40), throughput relative to Random on the same seed and setting, the % of nodes moved per decision, and migration-cap conflicts. Decision 0 is not scored.

## Statistics
The paired difference RB − variant is computed per seed, with a seed-bootstrap 95% CI (20,000 resamples, not adjusted for multiplicity) and the exact Wilcoxon signed-rank test (`hdshard_v3.stats`, the same test as the paper). Holm correction is applied inside each (setting, metric) family over all 23 variants. Shuffled weights are reported both per path and as the range over the 10 paths. Both the over-limit rate and the number of affected runs are reported, as the reviewer asked. Significance is reported separately from practical importance (1 pp or more).

## Attackers by distance from the threshold
In RB runs on seeds 500–539 (data separate from tuning), the non-suspect nodes are binned by z = (G − ρt)/s, with s the robust spread used by the weights and bins [0, 0.5), [0.5, 1), [1, 2), [2, 3), [3, ∞). The table gives the share of true attackers in each bin, per setting and pooled.

## Reporting
All cells are reported, including cells where a variant beats RB. Any change after the freeze goes into `CHANGES_AFTER_FREEZE.md`.
