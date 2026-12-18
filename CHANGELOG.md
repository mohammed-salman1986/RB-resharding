# Changelog

## v15.3 (Dec 18, 2026)
- Section 6.14: recorded Ethereum traffic (`revision/12_ethereum/`, `hdshard_v3/trace.py`; `traffic_source` switch in
  `hdshard_v3/sim3.py`, default synthetic reproduces all earlier records). Connected sample = activity-ordered neighbour
  expansion; segments 100-119 (17 methods, 3,060 runs) and 200-219 (8 methods, 1,440 runs), 0 failures.
- Section 6.15 / Appendix D: baselines published in 2026 (`revision/11_baselines2026/`, `hdshard_v3/baselines2026.py`):
  HMMShard, HMMShard-high, GNN-OSS; FT-DPP implemented and excluded after the runs (kernel not positive semidefinite in
  our adaptation; `CHANGES_AFTER_FREEZE.md`). GNN-OSS sensitivity (`11b`), HMMShard size diagnostic (`11c`,
  `hdshard_v3/baselines2026_diag.py`), 2026 baselines on Ethereum traffic (`13_eth2026`).
- Seeds 1000-1002 (development), 1200-1239, 1300-1319, 1400-1439 (`SEEDS_v3.md`).

## v3-revision (16–17 Dec 2026; reply to the expert report on paper v14)
The v2 package (`hdshard/`, `run_experiments.py`, tests, results) is unchanged: code SHA-256 af42b119… (with the
confirmation stage). All new code is in `hdshard_v3/`, `tests_v3/` and `revision/`; see README_v3.md and MANIFEST_v3.csv.
- `hdshard_v3/sim3.py`: cycle loop equal to v2 when no switch is set (tests: every field of every row of v2 records),
  with switches for phase offset, spam stop, Beta trust model, forced triggering, spam counted as valid, size policy,
  and diagnostic per-shard logs (H, A, FP, FN, f, n).
- `hdshard_v3/variants.py`: RB variants for item 03 (weights exp/linear/rank/binary/shuffled, balance/cap 2×2,
  migration cap with logged conflicts). `RBv-both/exp` is identical to RB, `RBv-none` to the Hybrid (tests).
- `hdshard_v3/baselines.py`: NCSA-NP-a (+Shield), MeanTrust-Bal, TbDd-PPO with a graded penalty (item 05b).
- `hdshard_v3/bounds.py`: exact over-limit condition and repair floor (item 04).
- `hdshard_v3/stats.py`: exact Wilcoxon signed-rank test by dynamic programming (identical to enumeration, n ≤ 20 tested).
- `hdshard_v3/grid.py`: resumable runner; every record stores status, v3 fingerprint, wall time and peak memory.
- Fingerprints of the v3 code over time (all reproduce the same v2 rows): 29cb7160… (exploratory reviewer-window
  reproduction, item 02 part 1), 64215204… (item 02 frozen plan), 891de422… (item 03 frozen plan), 37496f51…
  (items 05/07/09 frozen plan and the item 03 diagnostic runs). Differences between them only add switches or
  variants; `revision/10_delivery/check_clean.py` re-runs a sample of each file with the final code.

## v2-audited, analysis additions (Dec 10, 2026; expert review of report v5)
No simulator, method or metric code changed; the code fingerprints are unchanged.
- `run_level.py`: fraction of runs with at least one Byzantine-threshold breach (cycles 1-11), both seed sets (S9).
- `sde_diag.py`: exact diagnostic replay of the SDE+TH exception at σ = 0.10 (420 runs, 0 mismatches with the
  stored records) logging sizes, total capacity, suspects, missed attackers, false positives (S10).
- `supplementary_tables.py` adds S9, S9b and S10; `make_tables.sh` runs run_level.py before it.

## v2-audited (Dec 2026, after the independent code audit and the modification specification)
Code fixes (audit):
- `safety._balance`: the traffic-loss tie-break is computed on the state before the candidate swap (v1
  computed the same formula after the swap, which adds 4Φij). Affects RB only.
- `env.Network`: traffic generation and community drift use their own random stream
  (`default_rng([seed, 2026, 1])`), voting another (`[seed, 2026, 2]`); every method now serves identical
  transaction matrices for a seed (v1: only 2 of 13 matched across methods).
- `sim.run`: `Obs.dishonest` is passed only to the Fed attacker agents; every allocation method receives None.
- `Config.legacy_v1` restores the v1 behaviour exactly (verified against stored v1 records).

Versioning and data (spec steps 2-4):
- `hdshard/version.py`: CODE_VERSION = "v2-audited", code SHA-256, version recorded in every record and key.
- `results_v1/` (archive) and `results_v2/raw/` (paper data) separated; old `results/` removed after its
  files were verified identical to `results_v1/`.
- All 3,370 paper runs re-run with v2; `completeness_report.py` confirms 3,370 / 3,370.
- `resultsio.py` with preflight; all table scripts read v2 only; `make_tables.sh` regenerates everything;
  p < 0.001 printed as "<0.001"; CIs labelled as not adjusted for multiplicity; per-run means and
  comparison counts/directions written.
- `tests/run_tests.py`: 10 deterministic regression tests.
- `sacrificial_check.py`: the development "sacrificial shard" reproduces with v2 (5 of 10 seeds).
- `stage9_confirm`: independent confirmation on seeds 200-219, plan frozen beforehand
  (`results_v2/confirm_plan.md`).

Result changes v1 -> v2 (final seeds 100-119): 23 of 270 verdicts changed, none to "RB worse"
(16 toward RB, 7 from "RB better" to "no significant difference"). Notable: QSearch gap at 100/8
(v1 +0.113, p = 0.012) is no longer significant (+0.029, p = 0.863); infeasible cycles 0.8% -> 0.42% (h=20)
and 16.3% -> 12.9% (h=30); RB vs Hybrid over-limit under on-off 2 is no longer significant, while the
trust-noise effect is (σ = 0.10: 0.57% vs 2.78%, p = 0.005); SmartChain at on-off 8 is no longer
significantly below RB (p = 0.067); SmartChain still improves at x10 on 100/8.

## v2 paper update 3 (Dec 12, 2026; no result change)
- Draft v12 replaces v11 (expert final review): sufficient-condition wording for a breach with m = 0;
  SmartChain on-off 8 Holm p is 0.066 (exact 0.06647), not 0.067; McNemar p for SDE+TH vs RB at sigma 0.10
  (confirmation) is < 0.001 (exact 0.00098), not 0.001.
- Cause of the 0.067: final_tables.py wrote p-values to tables_paper.csv with 4 decimals (0.0665) and
  supplementary_tables.py rounded that again. The CSV now keeps p-values with 6 decimals; this also changes
  two over-limit p-values in S1 (Hybrid 30% 0.141 -> 0.140, HydraChain-MAPPO+TH 50/4 0.002 -> 0.001; verdicts
  unchanged). run_level.py prints McNemar p with fmt_p ("<0.001" instead of "0.000").
- Supplementary tables v4 replace v3.

## v2 paper update 2 (Dec 12, 2026; no code or result change)
- Draft v11 replaces v10 (expert review of v10): 0.12 shards/cycle reinterpreted (suspects above f(n_k) itself,
  only in 8/220 infeasible cycles; 24 of RB's 31 over-limit shards occur in feasible cycles from missed attackers);
  Section 5.2 discloses that RB was selected after seeds 100-119 and before the confirmation; wording on trust
  inputs, "correct trust" and the 30% capacity argument; Figure 1 inner text; Table 3 row labels; Algorithm 1
  with s and loop bounds; 12 numbered equations (rendered as images, since the PDF export shows no LaTeX).
- sde_diag.py: `--tables-only` rebuilds S10 from results_v2/dev/sde_diag.json without a replay and adds the
  attribution table (infeasible cycles, m = 0 cycles, over-limit shards in feasible vs infeasible cycles);
  make_tables.sh calls it. Supplementary tables v3 (S1-S10) replace v2 in reports/v2.

## v2 paper update (Dec 12, 2026; no code or result change)
- Draft v9 replaces v8 (v8 kept in reports/v2/old/, not shipped): Related Work rewritten after reading the full
  texts of all cited works, new Table 1 (closest works), contribution 2 narrowed (Saberikia & Farbeh 2027,
  NCSA-NP), tables renumbered (results = Table 3, budget = Table 4), 53-entry reference list.
- Draft v10 replaces v9: in-text citations added for PBFT (Castro and Liskov 1999), Wilcoxon (1945) and Holm (1979);
  their entries checked against the full texts (no other change).
- Added reports/v2/comparison_closest_works.md and novelty_fulltext_check.md; PAPER_SOURCES updated.

## v2 documentation update (Dec 10, 2026; no code or result change)
- Supplementary tables: S6 states the confirmation Holm family correctly (6 comparisons: RB vs 6 methods;
  Random is the normaliser, not tested); verdict counts 49/54 and 47/54 marked descriptive only.
- Added S7 (prespecified, dated confirmation plan, verbatim) and S8 (completeness report, verbatim).
- Paper run count is 3,370 (1260+720+360+700+20+150+160); an earlier summary's 3,390 was a counting error.
- Draft v7 replaces v6 (v6 kept in reports/v2/old/, not shipped).

## v1 (Dec 6, 2026)
Design frozen on development seeds 0-19 and evaluated on seeds 100-119 (archived in `results_v1/`).
