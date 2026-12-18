# Item 11 — baselines published in 2026 (plan, frozen before the confirmatory runs)

Request: Mohammed, 18 Dec 2026 ("implement HMM, GNN and FT-DPP if suitable").

## Methods (code: `hdshard_v3/baselines2026.py`; adaptations and assumptions in its docstring)
- HMMShard+TH — Liu et al., JNCA 252 (2026) 104514, Alg. 2 (entropy-weight TOPSIS, bottom 30 %, greedy single-node
  moves, min shard size 4). Target-shard trust term as written in Alg. 2 text ("trust similarity").
- HMMShard-high+TH — same, target-shard trust term read from Sec. 3.3 ("migrate to nearby shards with high trust").
  Both readings are reported because the paper is ambiguous.
- GNN-OSS+TH — Xu et al., IEEE TNSM 23 (2026) 5815, Stages I–II (trust-repulsion GNN + greedy PH-CCP). Stage III omitted.
  Hyper-parameters not stated in the paper are assumed (docstring); default features (trust, volume, per-shard shares).
- FT-DPP+TH — Baig et al., Cluster Computing 29 (2026) 905, Alg. 1 with Table 5 values; committee size N_k = floor(N/K).
- FT-DPP-half+TH — same with N_k = floor(N/2K) and nearest-committee assignment of the rest.
- References: Random, Trust-Safe-CST-RB+TH (RB), Trust-based, SDE+TH, NCSA-NP-a+TH.

All new methods receive exactly RB's inputs (observed trust with history, current allocation, last cycle's traffic).
None of the papers published code. Trust models of the papers are not re-implemented (same TbDd trust for all).

## Development (not part of the test)
Exploration seeds 1000–1002 (100/8, 50/4, on-off 2) only: smoke tests, a finite-difference gradient check of GNN-OSS
(max rel. error 1e-8), a short sweep of GNN-OSS lambda in {1, 10, 100} and eta in {1, 10} and activity-only features
(none changed the picture; defaults kept), the HMMShard ambiguity (both readings kept), FT-DPP N_k (both kept).

## Test
Seeds 1200–1239 (new, never used), 9 paper settings (as item 05b), 12 cycles, cycles 1–11 analysed.
Runner: `run_baselines2026.py` -> `baselines2026.jsonl` (3,600 runs). Failed runs are kept and reported.
Analysis: `analyze_baselines2026.py` with `common_analysis.compare_md` (as item 05b): seed = unit, bootstrap 95 % CI
(20,000 resamples, seed 20261217), exact Wilcoxon signed-rank RB vs each method, Holm within setting x metric.
Metrics: throughput / Random, over-limit shard-cycles %, moved %, plus run time.
Primary questions: (1) does RB have higher throughput than each 2026 method; (2) fewer over-limit shards.
No re-tuning after the test seeds are run; any change after freezing goes to CHANGES_AFTER_FREEZE.md.
