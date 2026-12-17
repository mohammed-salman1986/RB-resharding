# Item 05b — closest incremental baselines (frozen plan: ../PLAN_items_05_07_09.md)

Runs: `run_baselines.py` → `baselines.jsonl` (3,240 runs = 9 settings × 9 methods × 40 seeds 700–739, all status ok).
Analysis: `analyze_baselines.py` → `out_baselines.md/.csv` (seed = unit; bootstrap 95% CI, 20,000 resamples, seed 20261217;
exact Wilcoxon, Holm within each setting × metric).

New methods (code in `hdshard_v3/baselines.py`): NCSA-NP-a+TH (our adaptation of NCSA-NP simulated annealing under the same
swap/size constraints), NCSA-NP-a-Shield+TH (same plus RB's trust shield), MeanTrust-Bal+TH (mean-trust balancer, same constraints).

Main reading:
- 30% malicious: RB has the lowest over-limit share among all methods (19.8%; NCSA-NP-a 33.6, MeanTrust-Bal 31.2, SDE+TH 21.9, Hybrid 22.8).
- h=20 settings and 200/8: all methods are near zero over-limit; differences are not significant after Holm; RB has higher throughput than every
  incremental baseline except Hybrid (Hybrid slightly higher at 100/4, 100/8, 50/4, σ=0.05).
- On-off 8: NCSA-NP-a (2.84%), SDE+TH (2.41) and TBSD-GA+TH (2.44) have FEWER over-limit shards than RB (5.2%); they move 50–87% of nodes per cycle vs RB 25%.
  This agrees with item 02 and must be reported as a limitation.

## TbDd security penalty (`run_tbdd_penalty.py` → `tbdd_penalty.jsonl`, 320 runs ok; output `out_tbdd_penalty.md`)
Same TbDd-PPO+TH learner, budget and inputs; only the eq. 16 binary penalty replaced by a graded one; with and without spam.
- Graded vs binary: no significant change in over-limit rate in any group (100/8 spam 10.00 vs 9.55 %; no spam 9.89 vs 11.19 %; Holm p ≥ 0.19).
- Removing spam did not lower the learner's breaches.
- At 100/8, detected attackers alone exceed f in 84–92 % of the learner's over-limit shard-cycles with either penalty.
- Conclusion: the binary penalty is not shown to be the cause of the concentration.
