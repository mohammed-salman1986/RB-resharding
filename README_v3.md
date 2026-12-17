# RB resharding — revision package v3 (reply to the expert report of 17 Dec 2026)

This folder is the v2-audited reproducibility package (`RB_v2_delivery.zip`, unchanged files, marked "original" in
`MANIFEST_v3.csv`) plus the revision work, which lives in new folders only:

| folder | content |
|---|---|
| `hdshard/`, `run_experiments.py`, `tests/`, `results_v1/`, `results_v2/`, table scripts | **original** v2 package, byte-identical to RB_v2_delivery.zip (code SHA-256 af42b119…) |
| `hdshard_v3/` | **new**: wrapper package. `sim3.py` (cycle loop that reproduces every v2 record when no switch is set, plus the new switches), `variants.py` (RB ablations: weights, balance/cap 2×2, migration cap), `baselines.py` (NCSA-NP-a, MeanTrust-Bal, TbDd graded penalty), `bounds.py` (exact over-limit condition, repair floor), `stats.py` (exact Wilcoxon by dynamic programming), `grid.py` (resumable runner), `version.py` |
| `tests_v3/` | **new**: regression tests (v3 loop == v2 rows; RB/Hybrid identities; reviewer records reproduced; exact condition; repair floor; DP Wilcoxon == enumeration) |
| `revision/NN_*/` | **new**: one folder per reviewer item: plan, freeze record, runner, raw records (`*.jsonl`), analysis script, outputs, README |
| `revision/figures/` | **new**: paper Figure 4, its data and script |
| `revision/10_delivery/` | **new**: supplementary builder, manifest, failure log, clean-folder check |

Start with `REPRODUCE_v3.md`. Version history: `CHANGELOG.md` (v3 section on top). Environment: `ENVIRONMENT_v3.txt`.
Seeds: `SEEDS_v3.md`. Failures, resumes and exclusions: `revision/10_delivery/FAILURES_AND_EXCLUSIONS.md`.
