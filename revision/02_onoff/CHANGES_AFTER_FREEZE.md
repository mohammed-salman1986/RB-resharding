# Changes after the plan freeze (2026-12-16 23:32:57 UTC)

1. **2026-12-16, between 23:45 and 23:48 UTC (last record 23:47:46) — run interrupted and resumed.** The cloud session restarted while 1,412 of the 1,440
   runs were stored. `run_onoff_confirm.py` was called again; it skipped the 1,412 stored keys and ran the other 28.
   Every one of the 1,440 records carries the frozen v3 code SHA-256 (642152041f…). Results are unaffected
   (each run is deterministic given its seed and configuration).
2. **2026-12-16 23:48 UTC — computation of the exact Wilcoxon test.** The plan names the paper's exact signed-rank
   test. The paper's implementation (`analyze.wilcoxon_exact`) enumerates all 2^n sign patterns and cannot run for
   40 seeds (n up to 40). The analysis now calls `hdshard_v3.stats.wilcoxon_exact`, which counts the same null
   distribution by dynamic programming. The test, its two-sided rule, the zero and tie handling are unchanged;
   both functions give identical p-values for n <= 20 (`tests_v3/test_stats.py`, 302 cases). No result had been
   computed with the plan's analysis before this change (the first call failed with a memory error).
