# Item 13 — 2026 baselines on Ethereum trace traffic (plan, written and frozen before any new run)

Source of the request: the expert's second review of item 11 (RB_Item11_Second_Review_AR, 18 Dec 2026), new
experiment, priority 1. Results are reported separately from the 162 approved item-11 comparisons (synthetic
simulator, seeds 1200-1239) and from the frozen Ethereum bfs2/bfs1 studies; nothing here changes them.

## 1. Design

| item | value |
|---|---|
| new methods | HMMShard+TH, GNN-OSS+TH (hdshard_v3/baselines2026.py, the item-11 code; sha256 recorded in plan_freeze.json) |
| references | Trust-Safe-CST-RB+TH (RB) and Random, from the frozen bfs2 study (revision/12_ethereum/eth_bfs2.jsonl) |
| sample | approved connected sample (ETH_SELECTOR=bfs), traces/seed{s}_N{N}_bfs.npz, calibration_bfs.json |
| cases | the 9 paper cases of revision/12_ethereum/common_eth.py (50/4, 100/4, 100/8, 200/8, sigma 0.05, sigma 0.10, on-off 2, on-off 8, 30%) |
| seeds | 200-219 (confirmation segments; the same seeds as bfs2) |
| new runs | 2 methods x 9 cases x 20 seeds = 360 |
| job definition | run_eth.kw(case, seed, "calibrated", "_bfs"), tag eth_bfs2: identical kwargs to the stored bfs2 records |
| decisions | each decision uses the previous window (as in all Ethereum runs); evaluation on the next window |
| performance window | decisions 1-11 (decision 0 excluded), run mean per seed = unit of analysis |
| normalisation | throughput / Random of the same case and seed |

## 2. Address selection (verified before writing this plan)

The file and mode names say "bfs", but the code (hdshard_v3/trace.py, select_bfs) is not a classic
first-in-first-out breadth-first search. It builds the undirected graph of all addresses in the selection window,
takes the largest connected component, starts from its most active address (activity = in + out transfers in the
selection window, ties by smaller address id), and then repeatedly adds the MOST ACTIVE not-yet-selected neighbour of
any already selected address (priority queue = best-first / greedy frontier expansion). This is the rule of the
sampling specification, section 3 ("add the most active neighbour"). The reports call it "connected sample
(activity-ordered neighbour expansion)", not BFS.

## 3. Input fingerprints and reuse rule for RB and Random

1. Raw files: md5 of each file used = eth_files.csv (build_inputs.py -> raw_files_check.csv).
2. Windows and addresses: the traces are rebuilt with the unchanged prepare_trace.build_seed; every coverage row
   (transfers, volume, idle nodes, link density, top share per seed, N and window) must equal the stored
   coverage_bfs.csv. Address list, permutation and matrix hashes per (seed, N) are written to input_fingerprints.csv.
3. Calibration: trace_scale in each record's kwargs = calibration_bfs.json (frozen 18 Dec 08:47 UTC).
4. Reference reproduction: RB and Random are re-run on all 180 (case, seed) pairs (refcheck, 360 verification
   runs, not part of any comparison). A pair's stored RB/Random records are reused only if every per-cycle field
   except timings (decide_s, train_s, train_cpu_s, infer_s) is identical to the re-run.
5. Shared inputs per (case, seed): the per-cycle traffic fingerprints (phi_sha, traffic_volume, model_volume_B), the
   attacker set (dish_sha), the initial traffic (phi0_sha) and the shared initial allocation (alloc0_sha) of both
   new methods must equal those of the stored RB and Random records.
6. If a (case, seed) pair fails 4 or 5, the stored references of that pair are NOT used: RB and Random are re-run
   for it (the refcheck re-runs are those runs) and the number of such re-runs is reported on top of the 360.

## 4. Metrics

Primary (tested): throughput / Random, over-limit % (share of shards whose true number of attackers exceeds f(n), field
corrupted_frac), moved % (share of nodes reassigned per decision). Descriptive (not tested): cross-shard transaction
ratio (cst_ratio), density of the observed transaction graph at each decision (positive off-diagonal entries of phi,
each unordered pair once), number of suspects and suspect pairs without an edge, GNN-OSS accepted non-edge suspect
pairs per decision (mean over its training steps, reported with 4 decimals, number of decisions with a positive value,
maximum, missing values kept apart from zero), damage (max attackers per shard, honest nodes in over-limit shards).
Moved % measures the redistribution burden only, not migration time or cost.

## 5. Statistics (pre-specified)

- RB - method per seed; exact two-sided Wilcoxon signed-rank (hdshard_v3.stats.wilcoxon_exact); paired bootstrap
  95% CI of the mean difference (20,000 resamples, seed 20261217) and the moving-block bootstrap (blocks of 4
  adjacent segments) as in the Ethereum study.
- Main family (this study shown on its own): Holm over the 2 new comparisons (RB vs HMMShard+TH, RB vs GNN-OSS+TH)
  within each case x metric; 9 cases x 3 metrics = 27 families, 54 comparisons.
- Secondary (merged view): if these results are shown in one table with the 6 bfs2 competitors (Hybrid,
  Trust-based, TBSD-GA+TH, SDE+TH, HD-Shard-Full+TH, PN-DQN-Full+TH), Holm is recomputed over the expanded family
  of 8 per case x metric and reported as such; decisions that change between the two families are listed.
- A non-significant difference is reported as "no significant difference observed", never as equivalence.
- Undefined ratios (Random throughput 0) are counted and left out, not replaced.

## 6. Failures and changes

Every failed run is kept in the JSONL with its error and listed in the completeness summary; it is not silently
re-run. Any change after the freeze is logged with date and reason in CHANGES_AFTER_FREEZE.md.

## 7. Outputs

eth2026.jsonl (360 records), eth2026_refcheck.jsonl (360 verification records), refcheck.md, fingerprints_match.csv/.md,
completeness.md, comparisons.csv/.md (main and merged Holm), descriptive.md (cross-shard ratio, density, pairs,
damage), per_run.csv, per_cycle.csv.

Commands (from the repository root):

    ETH_RAW=/path/to/raw python3 revision/13_eth2026/build_inputs.py
    python3 revision/13_eth2026/run_eth2026.py refcheck
    python3 revision/13_eth2026/run_eth2026.py main
    python3 revision/13_eth2026/analyze_eth2026.py
