# Branch rb-adaptive-memory — adaptive trust memory experiments (V15 action plan)

Git: branch `rb-adaptive-memory` from tag `v15` (= RB_v3_delivery.zip). The switch `cfg.extra["trust_memory"]` is off by default.
Config: `common_mem.py` (conditions, variants, logged fields). Seeds: reference 400–439 (v15), exploration 1000–1009,
confirmation 1100–1139 (`plan_memory_confirm.md`).

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python3 -m unittest discover -s tests_v3 -v                 # 20 tests (10 new in test_memory.py) -> test_log.txt
    python3 revision/11_memory/run_reference.py                 # memory OFF == v15 (Section 6.9 B)  -> reference_check.md
    python3 revision/11_memory/run_explore.py                   # 90 runs  -> explore.jsonl
    python3 revision/11_memory/analyze_memory.py revision/11_memory/explore.jsonl revision/11_memory/out/explore --label "(EXPLORATION, seeds 1000-1009)"
    python3 revision/11_memory/run_confirm.py                   # 1,360 runs (about 7 min on 4 cores) -> confirm.jsonl
    python3 revision/11_memory/analyze_memory.py revision/11_memory/confirm.jsonl revision/11_memory/out/confirm --label "(CONFIRMATORY, seeds 1100-1139)"
    python3 revision/11_memory/make_fig_memory.py               # over-limit shards over time

The result and the recommendation are in `SUMMARY_memory.md`.
