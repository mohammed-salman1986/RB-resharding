# Items 05, 05b, 07 and 09: frozen plan

Written before any run of the runners named below. The time and the separate fingerprints of this plan and of the code are in `PLAN_items_05_07_09.freeze.json`. Every run uses `hdshard_v3.sim3` (which equals v2 row by row when no switch is set). Decision 0 is logged but never scored. The window is decisions 1–11 unless a section says otherwise. Statistics: paired by seed; the exact Wilcoxon signed-rank test (`hdshard_v3.stats`); Holm correction within each (setting, metric) family over the comparisons with RB; seed-bootstrap 95% CIs (20,000 resamples), not adjusted. Every result is reported, including cells where RB is worse. Changes after the freeze go into `CHANGES_AFTER_FREEZE_items_05_07_09.md`.

## Item 05: shard-size policy (`05_sizes/run_sizes.py`, seeds 600–639)
- 100 nodes, 8 shards, h = 30 (the 30% test) and h = 20, 12 cycles.
- Policy A (v2): 4×13 + 4×12, Σf = 28. Policy B: 6×13 + 2×11, Σf = 30. The initial allocation has these sizes, and the swap-based methods keep them.
- Methods: RB, Hybrid, RB-binary, MeanTrust-Bal, NCSA-NP-a-Shield, and Random for normalisation.
- Metrics: over-limit shard rate, runs affected, honest nodes in over-limit shards, throughput relative to Random under the same policy, nodes moved (%), size gap. Infeasible cycles are reported separately on true identities (h > Σf) and on estimated suspects (H > C).
- Comparisons: policy B minus policy A within each method (paired by seed), and RB minus each method within each policy. Policy A stays the reference for the harm-mitigation test at capacity 28.

## Item 05b-1: closest incremental baselines (`05b_baselines/run_baselines.py`, seeds 700–739)
- The paper's 9 settings, 12 cycles.
- Methods: RB, Hybrid, NCSA-NP-a (adapted from Li et al., COMPSAC 2026: SA security balancing followed by a performance phase under S̃ ≤ S_thre; definitions in `hdshard_v3/baselines.py`), NCSA-NP-a-Shield (the same with RB's shield and repair), MeanTrust-Bal (RB's pipeline with mean-trust balancing in place of residual-risk balancing), SDE+TH, TBSD-GA+TH, Trust-based, and Random for normalisation.
- Metrics: over-limit rate, runs affected, throughput relative to Random, nodes moved (%). The primary contrasts are RB vs NCSA-NP-a-Shield and RB vs MeanTrust-Bal.

## Item 05b-2: TbDd security penalty (`05b_baselines/run_tbdd_penalty.py`, seeds 750–769)
- 100/8 and 100/4 with h = 20, 12 cycles. TbDd-PPO+TH with the binary eq. 16 penalty vs the graded penalty (the learner, budget and inputs are fixed). Each variant is run with spam (v2) and with spam removed (tx_spam_mean = 0). RB and Random are references.
- Metrics: over-limit rate, throughput relative to Random, max attackers per shard, and the number of over-limit shard-cycles in which the detected attackers alone exceed f (TP_k = H_k − FP_k > f_k).

## Item 07: training budget and triggering (`07_budget/budget_table.py`, no runs; `07_budget/run_drl_confirm.py`)
- The table gives, for each learner and setting, the activations, nominal interactions per activation, interactions spent, training CPU and decision time, from the v2 raw records. Cycle 0 is reported separately.
- New runs on the v2 confirmation seeds 200–219: TbDd-PPO+TH, HydraChain-MAPPO+TH and SmartChain-PPO+TH with the original risk-triggered training, in the 9 settings (SmartChain without 200/8). The same models are also run with training and resharding forced in every cycle: HydraChain and TbDd in all 9 settings, SmartChain at 50/4 only.
- Comparisons: forced minus original within each learner (over-limit rate, throughput relative to Random from the confirmation runs of v2 on the same seeds, interactions). RB minus each learner uses RB's stored confirmation runs (the same seeds and settings, and identical environment streams).

## Item 09: validity (`09_validity/run_validity.py`)
- Second trust model (seeds 800–839): a Beta reputation over verified block outcomes and vote agreement, with forgetting 0.7 and the same robust z-score normalisation. Settings: 100/8 h = 20, σ = 0.10, on-off 2, on-off 8, h = 30. Methods: RB, Hybrid, SDE+TH, TBSD-GA+TH, Trust-based, and Random.
- Load vs ignored transactions (seeds 850–889, 100/8 h = 20 and on-off 8). Three variants: v2 (spam costs capacity and is discarded); spam counted as valid (it costs capacity and is counted); no spam (neither). Cross-shard cost 2 and 3 instead of 1.5.
- Migration cost (post hoc, no runs): net throughput = throughput × (1 − κ · moved), with κ ∈ {0.1, 0.25, 0.5} (state synchronisation time / cycle time). It is applied to the confirmation runs of item 02 and to item 05b-1.
- Scale (seeds 900–904, 6 cycles, one process per run): 200/8, 400/16, 800/16, 1000/32 and 2000/32 with 20% attackers. Metrics: decision time per cycle and peak memory. Methods: RB, Hybrid, SDE+TH, TBSD-GA+TH.
