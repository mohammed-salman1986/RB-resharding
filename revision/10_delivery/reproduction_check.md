# Clean-folder reproduction check

Folder: `/tmp/clean2/RB_v3`  
Started: 2026-12-17T04:16:08Z  
v2 code SHA-256 (hdshard + run_experiments.py): af42b119102461ab69cdfff32b1f9f49e54bf655c771ac2f0367c85a9a4a33f1  
v3 code SHA-256 (this folder): 37496f51bef3ba55460d8b60d1ed3251d6c0598dcc64ccf0010e7a95897e1f22

| file | records | sampled | identical | max abs diff (non-timing) | stored v3 fingerprints |
|---|---|---|---|---|---|
| revision/02_onoff/confirm_onoff.jsonl | 1440 | 3 | 3 | 0 | 64215204 |
| revision/02_onoff/reviewer_window.jsonl | 160 | 3 | 3 | 0 | 29cb7160 |
| revision/03_ablation/ablation.jsonl | 7000 | 3 | 3 | 0 | 891de422 |
| revision/03_ablation/ablation_rb_diag.jsonl | 280 | 3 | 3 | 0 | 37496f51 |
| revision/05_sizes/sizes.jsonl | 960 | 3 | 3 | 0 | 37496f51 |
| revision/05b_baselines/baselines.jsonl | 3240 | 3 | 3 | 0 | 37496f51 |
| revision/05b_baselines/tbdd_penalty.jsonl | 320 | 3 | 3 | 0 | 37496f51 |
| revision/07_budget/drl_confirm.jsonl | 900 | 3 | 3 | 0 | 37496f51 |
| revision/09_validity/scale.jsonl | 100 | 3 | 3 | 0 | 37496f51 |
| revision/09_validity/validity.jsonl | 3600 | 3 | 3 | 0 | 37496f51 |

Finished: 2026-12-17T04:17:58Z. Non-identical sampled records: 0.

## Clean-folder sequence (fresh unzip of RB_v3_delivery.zip into /tmp/clean2)
- `python3 tests/run_tests.py` → OK (v2 tests)
- `python3 -m unittest discover -s tests_v3` → OK (10 tests)
- v2 code fingerprint af42b119…, RB_v2_delivery.zip sha256 check: OK
- Analyses re-run in the clean folder; outputs byte-identical to the delivered ones:
  out_sizes_methods.md, out_baselines.md, out_tbdd_penalty.md, out_ablation.md, out_drl_confirm.md, condition_check.md
