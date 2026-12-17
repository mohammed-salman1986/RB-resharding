# PAPER_SOURCES (v2): where every number in the paper comes from

Code version **v2-audited**. Raw data: `results_v2/raw/<stage>.jsonl` (every record carries `code_version`
and a key `v2-audited|<stage>|<agent>|<kw>`; `cfg.legacy_v1 = false`). Completeness:
`results_v2/completeness_report.md` (3,370 of 3,370 runs). All tables are regenerated from the raw data
with one command: `sh make_tables.sh` (stops on any missing run, missing Random reference, v1 record,
NaN/Inf or wrong row count). Version 1 numbers live only in `results_v1/` and appear in the paper only in
Appendix A2, labelled "v1".

Conventions: per-run mean over cycles 1–11; throughput / Random on the same seed and setting; exact paired
Wilcoxon RB vs method, Holm within (setting, metric) over all methods of `final_tables.ORDER`; bootstrap 95%
CI (B = 10000, seed 0) not adjusted for multiplicity; p < 0.001 printed as `<0.001`.

Abbreviations below: TP = `results_v2/tables/tables_paper.csv` (one row per setting × method; columns
thr, thr_lo, thr_hi, thr_p, over, over_p, moved, dec_ms, max_att, excess, hon_over, aff_tx);
setting keys as in TP (`"100/8, h=20, onoff_period=8"` etc.).

| Paper place | Claim / number | Source (file → row / section) | Stage(s), seeds |
|---|---|---|---|
| Abstract | 7–46 ms per decision | TP, RB rows, `dec_ms` (50/4 = 7, 200/8 = 46) | stage6_final, 100–119 |
| Abstract, 6.1, 8 | RB > DRL reimplementations except SmartChain on-off 8 (n.s., p = 0.066) | TP rows TbDd-PPO, TbDd-PPO+TH, SmartChain-PPO+TH, HydraChain-MAPPO+TH, `thr_p`; `comparison_counts.md` | stage7_drl, stage7_smart200 |
| Abstract, 6.5, Fig. 3 | honest nodes in over-limit shards at 30%: RB 11.5, Hybrid 12.5, PN-DQN 13.1, others 14.8–31.9 | TP setting `100/8, h=30`, `hon_over`; `fig3_honest_exposure.csv`; Holm p for hon_over: `hon_over_30.md` | stage6_final, stage7_prior, stage7_drl, stage8_sde |
| 1 (intro), A2.2 | TbDd-PPO over-limit 12.2% at 100/8 | TP `100/8, h=20`, TbDd-PPO, `over` = 0.1216 | stage7_drl |
| 1, A2.2 | sacrificial shard re-checked with v2: 5/10 seeds, 11–13 attackers, 95/96 detected; none for Trust-based/RB | `results_v2/dev/sacrificial_check.md` / `.json` (v1 column from `results_v1/diagnose_100x8.json`) | rerun, dev seeds 0–9 (sacrificial_check.py) |
| 5.3 | shard-size gaps: SDE 9 at 100/8; DRL 4–132 | per-cycle `size_gap` in raw rows, mean over cycles 1–11 (see `size_gaps.md`) | stage7_drl, stage8_sde, stage7_smart200 |
| 5.4 | Random min throughput 0.064 | `completeness_report.md`, Random check | all |
| 5.6 | CI excludes 0 but Holm n.s.: HD-Shard-Full at 100/4 | TP `100/4, h=20`, HD-Shard-Full+TH: thr_lo 0.0017, thr_hi 0.0359, thr_p 0.165 | stage6_final |
| 5.7, B | code SHA-256 52662a25…b4 (paper runs), af42b119…f1 (confirmation) | `completeness_report.md` header (paper code); `confirm_plan.md` / `confirm_plan.sha256` | — |
| Table 1, Sec. 2 (Related Work) | comparison of closest works (SDE, GNN-OSS, HMMShard, MTC-SBC, Saberikia & Farbeh, NCSA-NP, RB) | full texts of the cited papers; `reports/v2/comparison_closest_works.md`, `reports/v2/novelty_fulltext_check.md` | — (literature, no runs) |
| Table 3 | every cell | TP: `thr` (2 decimals) / `100*over` (1 decimal); `*` = `thr_p < 0.05` | 5 final stages |
| Fig. 2 | throughput of RB, Trust-based, SDE+TH, SmartChain+TH, HD-Full | `fig2_throughput.csv` (= TP `thr`) | 5 final stages |
| 6.1 | Holm p ≤ 0.004 (DRL), exception p = 0.066 | TP `thr_p` | stage7_drl, stage7_smart200 |
| 6.2 | RB − SDE(+TH) +0.16…+0.85; moves TBSD/SDE 74–88%, DE 24–86%, RB 11–30%; DE(+TH) at 50/4 +0.039/+0.038; n.s. TBSD+TH on-off 2/8, DE+TH on-off 8 | TP `thr`, `thr_p`, `moved` | stage7_prior, stage8_sde |
| 6.3 | on-off 8: TBSD+TH 2.6%, SDE+TH 2.7% vs RB 5.7% (Holm p 0.012, 0.004); Trust-based 5.5% | TP `100/8, h=20, onoff_period=8`, `over`, `over_p`; also `comparison_counts.md` "Significant results against RB" | stage7_prior, stage8_sde, stage6_final |
| 6.4 | Hybrid: thr 50/4 −0.09, 100/4 −0.02; over σ0.05 0.06 vs 1.48% (p 0.004), σ0.10 0.57 vs 2.78% (p 0.005), on-off 2 4.1 vs 7.3% (p 0.43) | TP rows Hybrid (`thr`, `over`, `over_p`) | stage6_final |
| 6.4 | HD-Full / PN-DQN-Full better at 50/4 (+0.06/+0.05), worse at 200/8 and (HD only) 30% | TP rows HD-Shard-Full+TH, PN-DQN-Full+TH | stage6_final |
| 6.5 | infeasible cycles 12.9% (h=30), 0.42% (h=20) | `results_v2/tables/infeasible_rb.json` | rerun, infeasible_check.py, 100–119 |
| 6.5 | worst shard 6.2 (Trust-based 4.0); tx touching over-limit 34% (others 36–72%) | TP `100/8, h=30`, `max_att`, `aff_tx` | final stages |
| 6.5 | count model: Trust-based 3.057 vs RB 2.891 (p < 0.001) | `tables_thr_sensitivity.md`, section `### 100/8, h=30` | same logs |
| 6.6 | wins 95/99/78, losses 8/18/6; SDE+TH halt 0.030 | `tables_thr_sensitivity.md` summary and 30% section | same logs |
| Table 4, 6.7 | all budget cells; RB 1.176 / 1.401 | `tables_budget.md` (n = 5, min p 0.0625) | stage8_budget, stage7_drl, stage6_final, 100–104 |
| 7 | QSearch: no significant difference at any size; 100/8 +0.029 / −0.001 (Holm 0.863) | `tables_qsearch.md`, section `### N=100, D=8` | stage6_qsearch, dev seeds 10–19 (rerun with v2) |
| 7 (limitations) | RB over-limit 0.6–5.7% under noise / on-off | TP RB rows | stage6_final |
| Abstract, 6.8, 6.4, 7 | confirmation: 49/54 thr and 47/54 over-limit verdicts reproduced; Step 3 vs Hybrid on-off 2 3.8 vs 8.0% (p 0.002), on-off 8 4.6 vs 7.5% (p 0.027), noise n.s.; SDE+TH σ0.10 0.2 vs 1.8% (p 0.010); honest nodes at 30% RB 11.1, Hybrid 11.2, SDE+TH 14.9, Trust-based 31.9; RB over-limit 0.7–4.6% under trust errors | `confirm_check.md` (summary, changed verdicts, RB rows); `tables_paper_confirm.csv` (`over`, `over_p`, `hon_over`); `comparison_counts_confirm.md` | stage9_confirm, 200–219 (plan `results_v2/confirm_plan.md`) |
| 5.4, 6.3, 7, 8, Abstract | run-level breaches: RB 0/0/4/19/20/1/8/20/0 of 20 (paper seeds); DRL 3–20 of 20 at 20%; other methods 15–20 of 20 under on-off; confirmation RB 0/0/5/16/20/5/14/20/0, SDE+TH σ0.10 3 vs RB 14 (McNemar p < 0.001) | `run_level_breach.md/.csv`, `run_level_breach_confirm.md/.csv` (S9) | all paper stages; stage9_confirm |
| 6.3, 6.8 | SDE+TH capacity 27.9–28.1 vs RB 28; missed 0.52 vs 0.95, false positives 1.80 vs 3.23 (200–219), 0.64 vs 1.00, 1.57 vs 2.29 (100–119); RB suspects over f(n_k) 0.12 shards/cycle (26 shard-cycles, all in 8/220 infeasible cycles, suspects 29–36 > 28; SDE+TH 0); RB over-limit 31 = 7 in infeasible + 24 in feasible cycles; m = 0 in 156/220 cycles; SDE without TH misses ~4 | `sde_exception_diag.md` (S10, incl. section "Where the over-limit shards occur"), `results_v2/dev/sde_diag.json` | replay (sde_diag.py) of stage6_final, stage8_sde, stage9_confirm at 100/8 |
| Suppl. S6 | confirmation tables | `supplementary_tables.md` section S6 | stage9_confirm |
| Suppl. S1–S5, S9, S10 | all | `supplementary_tables.md` (built by supplementary_tables.py from the files above); PDF in `reports/v2/` | — |
| A2.6 | v1 selection numbers (3.30→1.65%, 10.06→4.03%) | `results_v1/tables_final.md` (labelled v1 in the text); v2 values from TP | v1: stage6_final (v1) |
