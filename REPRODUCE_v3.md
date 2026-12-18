# Reproducing the revision results (v3)

All commands run from this folder, Linux, Python 3.13 + numpy 2.5 (see ENVIRONMENT_v3.txt).

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    pip install -r requirements.txt

## 1. Reference version unchanged (item 01)
    python3 tests/run_tests.py                       # v2 regression tests (10/10)
    sh make_tables.sh                                # v2 tables from results_v2/raw
    python3 -c "from hdshard.version import code_sha256; print(code_sha256())"   # af42b119...

## 2. v3 tests (about 1 min)
    python3 -m unittest discover -s tests_v3 -v      # 10 tests

## 3. Analyses from the stored raw records (minutes; no simulation)
    python3 revision/04_proof/run_condition_check.py          # item 04 -> condition_check.md (S11)
    python3 revision/07_budget/budget_table.py                # item 07 -> training_budget.md (S12)
    python3 revision/02_onoff/analyze_onoff.py                # item 02 -> out/confirm_*.md (S15)
    python3 revision/02_onoff/analyze_factors.py              #          out/confirm_factors.md (S15b)
    python3 revision/03_ablation/analyze_ablation.py          # item 03 -> out_ablation.md (S13)
    python3 revision/05_sizes/analyze_sizes.py                # item 05 -> out_sizes_methods.md (S16)
    python3 revision/05b_baselines/analyze_baselines.py       # item 05b -> out_baselines.md (S14), out_tbdd_penalty.md (S17)
    python3 revision/07_budget/analyze_drl_confirm.py         # item 07 -> out_drl_confirm.md (S18)
    python3 revision/09_validity/analyze_validity.py          # item 09 -> out_validity.md (S19, S20)
    python3 revision/figures/make_fig_onoff.py                # Figure 4 + data
    python3 revision/10_delivery/build_supplementary.py <RB_supplementary_tables_v4.md> Supplementary_v5.md

## 4. Re-running the simulations (resumable; --deadline S stops cleanly, run again to continue)
| item | command | runs | approx. CPU time |
|---|---|---|---|
| 02 | `python3 revision/02_onoff/run_reviewer_window.py` and `run_onoff_confirm.py` | 160 + 1,440 | 1 h |
| 03 | `python3 revision/03_ablation/run_ablation.py` | 7,280 (+280 diagnostic) | 1 h |
| 05 | `python3 revision/05_sizes/run_sizes.py` | 960 | 10 min |
| 05b | `python3 revision/05b_baselines/run_baselines.py`, `run_tbdd_penalty.py` | 3,240 + 320 | 30 min + 1.5 h |
| 07 | `python3 revision/07_budget/run_drl_confirm.py` | 900 | many hours (SmartChain-style PPO dominates) |
| 09 | `python3 revision/09_validity/run_validity.py` | 3,600 + 100 | 30 min |

Each runner skips the records already present in its `.jsonl` (key = version | tag | agent | parameters), so deleting a
`.jsonl` re-runs that item from scratch. Every record stores the v3 code fingerprint, its status, wall time and peak memory.
To check one item exactly against the delivered records, run it into a new file and compare the `rows` of matching keys
(`revision/10_delivery/check_clean.py` does this for a sample of every item).


## v15.3 additions (Sections 6.14, 6.15, Appendix D)

    python3 revision/11_baselines2026/run_baselines2026.py          # 2026 baselines, seeds 1200-1239
    python3 revision/11_baselines2026/analyze_baselines2026_v2.py   # Table 6, Table S21 (Holm over 6)
    python3 revision/11b_gnn_sensitivity/run_gnn_sensitivity.py && python3 revision/11b_gnn_sensitivity/analyze_gnn_sensitivity.py
    python3 revision/11b_gnn_sensitivity/graph_density_check.py     # Table S21b
    python3 revision/11c_hmm_sizes/run_hmm_sizes.py && python3 revision/11c_hmm_sizes/analyze_hmm_sizes.py   # Table D1, S22
    ETH_RAW=/path/to/raw ETH_SELECTOR=bfs python3 revision/12_ethereum/prepare_trace.py build   # trace windows
    python3 revision/12_ethereum/run_eth.py bfs1 && python3 revision/12_ethereum/run_eth.py bfs2
    python3 revision/12_ethereum/analyze_eth.py bfs1 && python3 revision/12_ethereum/analyze_eth.py bfs2   # Table 5, S24-S29
    python3 revision/13_eth2026/run_eth2026.py refcheck && python3 revision/13_eth2026/run_eth2026.py main
    python3 revision/13_eth2026/analyze_eth2026.py                  # Table S23

Runners skip runs already stored in their JSONL. Each folder holds its frozen plan (`plan_*.md`, `plan_freeze*.json`) and,
where applicable, `CHANGES_AFTER_FREEZE.md`.
