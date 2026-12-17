# Completeness report, raw results v2-audited

Code SHA-256 now (hdshard/*.py + run_experiments.py): `af42b119102461ab69cdfff32b1f9f49e54bf655c771ac2f0367c85a9a4a33f1`. The paper stages were run with 52662a25a51e469cd608da8af7179c5f52c7629905062bab405510344305b0b4; the current hash differs only by the added stage9_confirm definition (results_v2/confirm_plan.md).

Per-run statistics use cycles 1-11 (cycle 0 is decided before any trust history); the RB feasibility count uses all 12 cycles.

| stage | expected | records | ok (unique, expected) | missing | duplicates | conflicting | wrong version | legacy_v1 | rows != 12 | non-finite |
|---|---|---|---|---|---|---|---|---|---|---|
| stage6_final | 1260 | 1260 | 1260 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stage7_prior | 720 | 720 | 720 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stage8_sde | 360 | 360 | 360 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stage7_drl | 700 | 700 | 700 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stage7_smart200 | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stage8_budget | 150 | 150 | 150 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stage6_qsearch | 160 | 160 | 160 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Total: 3370 of 3370 expected runs present and ok.

Random reference (stage6_final): 180 of 180 setting/seed pairs present; minimum default throughput 0.0636 (must be > 0); missing: 0.


Verdict: COMPLETE

## Independent confirmation (stage9_confirm, seeds 200-219; reported separately)

Expected 1440, records 1440, ok unique 1440, missing 0, duplicates 0, conflicting 0, wrong version 0, legacy 0, rows != 12 0, non-finite 0.
Random reference: 180 of 180 present; minimum default throughput 0.0648.

Confirmation verdict: COMPLETE
