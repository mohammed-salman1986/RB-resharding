# RB resharding: reproducibility package (code version v2-audited)

Code, raw results, tests and table scripts for the paper
"Risk-Balanced Incremental Resharding for Trust-Aware IoT Blockchains".
Pure Python + numpy; no GPU, no PyTorch.

## 0. Versions
- **v2-audited** (current, `hdshard/version.py`): all paper numbers. Fixes from the independent code audit
  (Dec 2026): the traffic-loss tie-break of RB's risk balancing is computed before the candidate swap
  (v1 computed it after, adding 4Φij); traffic/community drift and voting use separate random streams, so all
  methods see identical transaction matrices; only the Fed attacker agents receive the true dishonest set.
- **v1-legacy**: the earlier code paths, kept behind `Config(legacy_v1=True)` only to reproduce the archived
  v1 records in `results_v1/`. The table scripts refuse v1 records.
- Code fingerprint: `python -c "from hdshard.version import code_sha256; print(code_sha256())"`
  (SHA-256 over hdshard/**/*.py + run_experiments.py). Paper runs: 52662a25a51e469cd608da8af7179c5f52c7629905062bab405510344305b0b4.
  Confirmation runs (stage9_confirm, only the stage definition added): af42b119102461ab69cdfff32b1f9f49e54bf655c771ac2f0367c85a9a4a33f1.
- History of changes: `CHANGELOG.md`.

## 1. Install
    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt

## 2. Regression tests (about 3 s)
    python tests/run_tests.py
Swap-loss formula, identical traffic across methods, repair (V = 0 and swaps = initial V when feasible,
sizes fixed, infeasible cycles logged and kept), risk balancing (V never rises, the proxy falls on each
accepted swap, CST search stays under the bound), ground truth hidden from allocation methods, legacy_v1
reproduces a stored v1 record, and the table preflight refuses v1 / missing / incomplete data.

## 3. Reproduce one run (about 1 s)
    python reproduce_one.py
Runs RB (`Trust-Safe-CST-RB+TH`) at N=100, D=8, h=20, seed 100, 12 cycles, and compares every cycle with
the stored record in `results_v2/raw/stage6_final.jsonl`. Expected: `... -> IDENTICAL`.

    python reproduce_one.py --onoff_period 2
    python reproduce_one.py --agent "HD-Shard-Full+TH" --N 50 --D 4 --h 10
    python reproduce_one.py --stage stage8_sde --agent "SDE+TH"
    python reproduce_one.py --N 50 --D 4 --h 10 --legacy_v1      # v1 code path vs results_v1/

## 4. Re-run a stage
    OMP_NUM_THREADS=1 python run_experiments.py --stage stage6_final --procs 4
Records go to `results_v2/raw/<stage>.jsonl` (override with `HDSHARD_RAW`); finished keys are skipped. The
key includes the code version. Long DRL stages: add `--deadline 6000` and run the same command again to resume.

| Stage | Paper use | Seeds | Runs |
|---|---|---|---|
| stage6_final | RB, Hybrid, RC, Trust-based, Random, HD-Shard-Full, PN-DQN-Full | 100-119 | 1260 |
| stage7_prior | TBSD-GA, TrustBal-DE (+TH) | 100-119 | 720 |
| stage8_sde | SDE, SDE+TH | 100-119 | 360 |
| stage7_drl, stage7_smart200 | TbDd-PPO(+TH), SmartChain-PPO+TH, HydraChain-MAPPO+TH | 100-119 | 700 + 20 |
| stage8_budget | DRL budget x1/x3/x10 (Table 3, S4) | 100-104 | 150 |
| stage6_qsearch | learned Q vs exact evaluation (Table S5) | 10-19 | 160 |
| stage9_confirm | independent confirmation (Section 6.8), plan `results_v2/confirm_plan.md` | 200-219 | 1440 |

Development stages (stage1-5, stage6_risk, stage6_damage) exist only as v1 records in `results_v1/`.

## 5. Tables and statistics
    sh make_tables.sh
Runs `completeness_report.py` (expected vs present runs per stage, duplicates, versions, rows, NaN/Inf,
Random reference), then regenerates every table in `results_v2/tables/`: tables_paper.md/.csv (Table 2,
S1, S2), per_run_means.csv, comparison_counts.md, tables_thr_sensitivity.md (S3), tables_budget.md (S4,
Table 3), tables_qsearch.md (S5), tables_prior.md, run_level_breach*.md (S9), supplementary_tables.md, fig2/fig3 data,
hon_over_30.md, size_gaps.md. Every script reads through `resultsio.py`, which stops on any missing run,
missing Random reference, v1 record or malformed record. Confirmation tables: `python final_tables.py confirm`.
`run_level.py` (run by make_tables.sh) writes run_level_breach{,_confirm}.md/.csv (S9: fraction of runs with at least one
Byzantine-threshold breach, cycles 1-11, Wilson CI, exact McNemar vs RB). `python sde_diag.py` (about 10 min with 4 processes)
replays RB, Hybrid, SDE+TH and SDE at 100/8, σ = 0/0.05/0.10, checks every replayed run against the stored record
(must report 0 mismatches) and writes results_v2/dev/sde_diag.json and results_v2/tables/sde_exception_diag.md (S10). `python sde_diag.py --tables-only` rebuilds S10 from that JSON without replaying (make_tables.sh does this).
`python infeasible_check.py` reruns RB for the infeasible-cycle fractions (results_v2/tables/infeasible_rb.json).
`results_v2/PAPER_SOURCES.md` maps every number in the paper to its stage, table and row.

## 6. Where things are
| Path | Content |
|---|---|
| hdshard/agents/safety.py | RB: shield, minimum-swap repair, risk balancing, safe CST search |
| hdshard/env.py, hdshard/sim.py | simulator and cycle loop, agent registry |
| hdshard/agents/priorwork.py | TBSD-GA, TrustBal-DE, SDE |
| hdshard/agents/tbdd.py, smartchain.py, hydrachain.py | DRL reimplementations |
| hdshard/agents/pernode.py | HD-Shard, PN-DQN, QSearch |
| results_v2/raw/ | v2 raw records; results_v2/tables/ generated tables; results_v2/dev/ v2 re-check of the sacrificial shard |
| results_v1/ | archived v1 records and tables (development history; not used for paper numbers) |
| tests/run_tests.py | deterministic regression tests |
