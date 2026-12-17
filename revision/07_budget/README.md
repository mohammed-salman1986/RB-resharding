# Item 07 — training budget and triggering (frozen plan: ../PLAN_items_05_07_09.md)

- `budget_table.py` → `training_budget.md/.csv` (S12): activations, interactions, training CPU (cycle 0 separate), decision time, from the v2 raw records.
- `run_drl_confirm.py` → `drl_confirm.jsonl` (900 runs, all ok; resumed twice after deadlines, see FAILURES_AND_EXCLUSIONS.md):
  TbDd-PPO+TH, HydraChain-MAPPO+TH, SmartChain-PPO+TH on the v2 confirmation seeds 200–219, original vs forced triggering.
- `analyze_drl_confirm.py` → `out_drl_confirm.md/.csv` (S18). RB/Random from results_v2/raw/stage9_confirm.jsonl (identical streams).

Results: RB higher throughput than all three learners in every setting run (Holm p ≤ 0.001); fewer over-limit shards than
TbDd 9/9, HydraChain 8/9, SmartChain 6/8. Forced training: TbDd and SmartChain already trained every cycle (identical);
HydraChain activations rose (e.g. 105 → 220 at 50/4) with no significant change in throughput or over-limit rate.
