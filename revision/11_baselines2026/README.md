# Item 11 — baselines published in 2026

Runs: `run_baselines2026.py` -> `baselines2026.jsonl` (3,600 runs = 9 settings x 10 methods x 40 seeds 1200-1239, all ok).
Analysis: `analyze_baselines2026.py` -> `out_baselines2026.md/.csv` (RB vs each method, bootstrap CI, exact Wilcoxon, Holm
within setting x metric) and `out_summary2026.md` (one table per metric + win/tie/loss counts).
Plan frozen before the test seeds: `plan_baselines2026.md`, `plan_freeze.json`; one fix after freezing: `CHANGES_AFTER_FREEZE.md`
(FT-DPP+TH re-run; old records in `ftdpp_before_fix.jsonl`). Code: `hdshard_v3/baselines2026.py` (adaptations in its docstring).

Main reading: RB has higher throughput and fewer over-limit shards than every 2026 method in all 9 settings (Holm p < 0.05;
one tie: over-limit vs HMMShard at 30 %). None of the three papers enforces a per-shard bound on suspects, and in this
simulator each concentrates the attackers: HMMShard (trust-similarity target and single-node moves, size gap 22-95),
GNN-OSS (spam clique stays together after PH-CCP projection to warm-started prototypes), FT-DPP (attackers have the highest
load, so the lowest DPP quality; they are left for the last committees: exactly 1 of 4 or 2 of 8 shards over the limit
every cycle). These are results of faithful-as-possible re-implementations with stated assumptions, not of the authors' code.
