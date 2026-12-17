# Single source for every number in the RB paper draft (seeds 100-119 unless noted)

Regenerate all with: `PYTHONPATH=. python3 final_tables.py && PYTHONPATH=. python3 thr_sensitivity.py && PYTHONPATH=. python3 budget_tables.py`

| Draft section | Numbers | Source file | Produced by |
|---|---|---|---|
| Abstract, 6.1-6.5, Table 2, 7, Suppl. S1/S2 (reports/RB_supplementary_tables.pdf) | throughput/Random, over-limit, Holm p, CI, moves, CST, times, damage | results/tables_paper.md / .csv | final_tables.py (stages stage6_final, stage7_prior, stage7_drl, stage7_smart200, stage8_sde) |
| 6.6 | exclude / count / halt | results/tables_thr_sensitivity.md | thr_sensitivity.py (same logs; no rerun) |
| 6.7 | DRL budget x1/x3/x10, seeds 100-104 | results/tables_budget.md | budget_tables.py (stage8_budget) |
| 6.5 (16.3% infeasible cycles at 30%, 0.8% at 20%) | RB feasibility log, 100/8, seeds 100-119 (240 cycles each) | results/infeasible_rb.json | infeasible_check.py |
| 7 (QSearch) | dev seeds 10-19; the significant gap is at N=100, D=8 (HD-QSearch+TH +0.113 for exact J, p=0.012; MLP n.s.); N=200, D=8 shows no significant difference | results/tables_qsearch.md (section '### N=100, D=8', lines 32-45) | report_tables.py |
| A2 (history) | dev seeds 0-19 | results/tables_newseeds.md, diagnose_*.json, quality_hybrid.json | earlier scripts |

Holm family = RB vs every other method listed in final_tables.ORDER, per metric and setting. Adding a method changes the family, so re-run final_tables.py and recopy all p-values.

## Added for draft v5 (Dec 7)
- Supplementary Table S5 (QSearch, seeds 10-19, Hybrid = Trust-Safe-CST+TH as reference): results/tables_qsearch.md, copied into reports/RB_supplementary_tables.md.
- Abstract "14-33 honest nodes" = range of non-RB methods in Figure 3 (13.7-32.7), results/tables_paper.csv, 100/8 h=30.
- Section A.6 selection reason (Hybrid vs RB over-limit: noise 0.10 3.30% -> 1.65%; on-off 2 10.06% -> 4.03%): results/tables_final.md.
