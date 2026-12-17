# Changes after the plan freeze (2026-12-16 23:50:01 UTC)

1. **Fingerprint stamp of the diagnostic RB runs.** `run_ablation.py` calls `run_grid` twice, first for the 7,000
   variant runs and then for the 280 RB diagnostic runs. Each call stamps the v3 code SHA-256 that it computes from the
   files on disk when it starts. While the first call was running, new modules for later items were added to
   `hdshard_v3/` (baselines.py, plus switches in sim3.py and grid.py that are off by default). The 280 diagnostic records
   therefore carry the stamp 37496f51…. The process itself executed the modules it had imported at its start, which
   is the frozen code 891de422…. A re-run of 20 of these runs with the later code gave identical per-decision counts,
   throughput, moves, shard counts and distance bins (0 mismatches). The 7,000 variant records carry the frozen stamp.
