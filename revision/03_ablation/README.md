# Item 03 — isolating residual-risk balancing (new seeds 500–539, plan frozen before the runs)

There were 7,280 runs, all successful. Tables: `out_ablation.md` / `.csv`. Attackers by distance: `out_attackers_by_distance.csv`. Plan: `plan_ablation.md`, `plan_freeze.json`, `CHANGES_AFTER_FREEZE.md`.

## Results (over-limit %, decisions 1–11; on-off 8 long: decisions 13–44)
| setting | RB | Hybrid | balance only | cap only | binary w. | linear w. | rank w. | shuffled w. (10 paths) |
|---|---|---|---|---|---|---|---|---|
| base | 0.17 | 0.97 | 1.48 | 0.91 | 0.94 | 0.40 | 1.02 | 0.62–1.25 |
| σ 0.05 | 0.45 | 1.51 | 1.48 | 1.31 | 1.42 | 0.60 | 0.60 | 0.82–1.65 |
| σ 0.10 | 1.22 | 2.73 | 2.10 | 2.73 | 2.30 | 1.79 | 2.76 | 2.41–2.84 |
| on-off 2 | 3.92 | 7.87 | 9.43 | 7.02 | 8.27 | 5.94 | 4.83 | 6.93–8.18 |
| on-off 8 (1–11) | 5.68 | 6.73 | 8.72 | 7.22 | 6.85 | 5.71 | 6.62 | 5.99–7.13 |
| on-off 8 (13–44) | 8.58 | 11.24 | 11.97 | 10.73 | 10.83 | 9.19 | 9.94 | 9.79–10.54 |
| 30% | 20.03 | 24.09 | 24.29 | 26.59 | 24.86 | 24.09 | 30.26 | – |

1. **The trust ordering carries information.** When the weights are shuffled among non-suspects (same distribution, 10 independent paths), the over-limit rate is higher than RB's in every setting. RB is significantly lower in 7, 4, 8, 10, 0 and 9 of the 10 paths (base, σ 0.05, σ 0.10, on-off 2, on-off 8 short and long, respectively). Binary weights are also worse. Linear weights are not significantly different from exp in any setting except 30%, so the exponential form is not shown to be better than a linear decay. Rank weights are worse under σ 0.10 and at 30%.
2. **The 2×2 ablation**: balancing alone and the constraint alone are each no better than Hybrid, and only both together give the reduction. With balancing alone, the CST step undoes the balance.
3. **Migration cap**: with the same cap on moved nodes, RB stays lower than Hybrid. At 15%: base 0.82 vs 1.93; σ 0.10 2.05 vs 3.18; on-off 2 5.62 vs 7.56; on-off 8 long 8.43 vs 11.59; 30% 21.82 vs 25.00. So RB's advantage does not come only from moving more nodes. When the cap is 10%, the conflicts between the cap and repair are logged (up to 27 decisions for RB in on-off 8 long, and 83 for Hybrid).
4. **Throughput**: RB is lower than Hybrid in the base setting (1.399 vs 1.419), and higher under on-off and at 30%.
5. **Attackers by distance above the threshold** (pooled, data separate from tuning): 31.8% in [0, 0.5)s, 22.7% in [0.5, 1)s, 13.7% in [1, 2)s, 7.0% in [2, 3)s and 1.6% at ≥ 3s. The share of attackers falls with distance, which supports a decaying weight. It falls more slowly than exp(−z), and the weights are not probabilities.
