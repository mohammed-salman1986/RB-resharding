# Item 09 — validity checks (frozen plan: ../PLAN_items_05_07_09.md)

Runs: `run_validity.py` → `validity.jsonl` (3,600 runs, all ok) and `scale.jsonl` (100 runs, all ok, `fresh=True`, 2 processes, 1 thread each).
Analysis: `analyze_validity.py` → `out_validity.md/.csv` (seed = unit; bootstrap CI; exact Wilcoxon + Holm).

- **Second trust model** (Beta reputation, forgetting 0.7; seeds 800–839; code `hdshard_v3/sim3.py`, `trust_model="beta"`): detection becomes almost exact
  after 3–4 cycles, also under on-off within decisions 1–11. RB is no longer better than Hybrid (σ 0.10: RB worse, 1.48 vs 1.08 %, Holm p = 0.030);
  SDE+TH, TBSD-GA+TH, Trust-based breach less than RB in every setting. With 30 % attackers RB spreads the excess over two shards (24.97 %) vs Hybrid 20.26 %, SDE+TH 12.24 %.
- **Spam** (seeds 850–889): counting spam as valid changes throughput only (allocations identical); removing spam lowers RB's on-off 8 breaches 6.39 → 2.67 %.
- **Cross-shard cost 2 / 3**: allocations and over-limit unchanged; no throughput verdict RB vs Hybrid changes.
- **Migration cost (post hoc)**: net throughput = thr × (1 − κ·moved). See the table in `out_validity.md`.
- **Scale** (seeds 900–904): RB mean decision 0.06–0.37 s, max 1.69 s; peak RSS ≤ 258 MB at 2000/32. RB moves < 1 % at N ≥ 800 (fixed 40 candidate pairs).
