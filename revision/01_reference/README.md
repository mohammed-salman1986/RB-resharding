# 01 — Reference reproduction (RB_v2_delivery.zip, unchanged)

Date: 2026-12-16 (UTC). Environment: Python 3.13.18, NumPy 2.5.3, Linux, 4 cores, OPENBLAS/OMP threads = 1.
(Reviewer: Python 3.12.16, NumPy 2.3.5.)

Delivery zip SHA256: 757305ecd37b7bea89fb121d3c0c98fd2199167314b1ddfebeacdb9a2b73d0f0 (matches RB_v2_delivery.zip.sha256)

| Check | Result |
|---|---|
| tests/run_tests.py | 10/10 OK |
| make_tables.sh (tables deleted, regenerated) + compare_tables.py | 24/24 table files byte-identical |
| audit_release.py structural scan | 4,810 runs, 57,720 cycle rows, confirm hash af42b119…33f1 |
| RB numerical replay | 360/360 runs, 0 mismatches, 16 metrics (rb_replay.jsonl identical to reviewer's) |
| audit_sac.py | identical to reviewer's sac.csv / sac.out (row order aside) |
| match_records.py / audit_summary.py | identical outputs; 378/378 Holm p-values verified |
| trigger.csv, matched_families.csv, table_hashes.csv | identical to reviewer's |

Reviewer scripts copied unchanged to audit_scripts/. Reviewer exploratory CSVs (original_window, long_window, by_cycle, paired_intervals) kept here as the reference for item 02/03.
