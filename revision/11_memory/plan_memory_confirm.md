# Plan — confirmatory test of the adaptive trust memory (branch rb-adaptive-memory)

Written and frozen before any confirmation run. Source: "RB V15 action plan" (17 Dec 2026), sections 3–6.

## Code
- Branch `rb-adaptive-memory` of the v15 package (git tag `v15` = RB_v3_delivery.zip, sha256 7d729e8a…).
- Switch `cfg.extra["trust_memory"]`, off by default. Off: decisions identical to v15 (tests_v3/test_memory.py,
  and revision/11_memory/reference_check.md: 80/80 runs of Section 6.9 B identical, late 8.68 %, moved 28.16 %).
- Memory (hdshard_v3/sim3.TrustMemory), applied to S = the trust RB already uses (6-episode minimum, then noise):
  first reading L = S, R = 0, B = (S < 0.67); later E = 1 on a 0→1 change of B (from the original S),
  L = 0.95 L + 0.05 S, R = 0.95 R + E, α = 0.5·min(1, R/2), G_eff = S − α·max(0, S − L).
  Fixed variant: α = 0.5. G_eff replaces S everywhere RB uses trust (suspects, margin by the original feasibility
  rule, risk weights, trigger). No ground truth, no attack timing. Penalties, residual-risk formula, repair and CST
  stages unchanged. Parameters are the plan's preliminary values; the exploration (seeds 1000–1009) changed none.

## Design
- Seeds 1100–1139 (40, new; none of 0–19, 100–119, 200–219, 300–319, 400–439, 500–539, 600–639, 700–769,
  800–904, 1000–1009). Same network, voting and traffic streams for every method on a seed.
- 100 nodes, 8 shards, 20 attackers (30 in h30). Conditions (one factor changed from its reference):
  B_p8 (on-off period 8, 45 decisions; main), P2, P4, P16 (77 decisions), Q (spam stops in the quiet phase),
  base (no on-off), σ 0.05, σ 0.10, 30 % attackers (all 45 decisions), beta_B_p8 (B_p8 with the Beta trust model;
  memory applied to its output after the same 6-episode minimum).
- Methods: RB original / fixed / adaptive in all conditions; Hybrid original / adaptive in B_p8 and beta_B_p8.
  1,360 runs. Failed runs are kept and listed, never imputed.

## Metrics (per seed; decision 0 excluded)
- Primary: over-limit rate = % of (shard, decision) pairs whose TRUE attackers exceed f, decisions 13–end.
  Decisions 1–11 shown separately.
- Costs: throughput change % vs the same method's original run on the seed (raw throughput, late window);
  moved %; false-suspect rate = Σ honest nodes classified suspect / Σ honest node observations (late window).
- Also: missed attackers, recovery after a return of collusion (item 02 definition; censored returns counted),
  honest false-suspicion spell length, infeasible decisions (RB log), extra suspects created by the memory.

## Statistics
- Paired by seed; exact two-sided Wilcoxon; seed-bootstrap 95 % CI (20,000 resamples of seed pairs, seed 20261217).
- Primary contrast: B_p8, RB adaptive − original, late over-limit, uncorrected. Every other contrast of a metric
  (conditions × {adaptive − orig, fixed − orig, adaptive − fixed} × methods) is one Holm family. Cycles are never
  treated as independent samples.

## Decision rule (V15 action plan, section 6)
- Benefit: primary mean ≤ −1 pp AND its CI entirely below 0 AND p < 0.05.
- Costs, in B_p8 and base: throughput change ≥ −2 %, moved increase ≤ +2 pp, false-suspect increase ≤ +1 pp.
  A point estimate beyond a limit = fail. A CI that allows harm beyond a limit = undecided.
- If the fixed weight performs similarly (adaptive − fixed not significantly better), the gain is not attributed to
  the adaptation. The same rule is reported for fixed − orig (secondary, Holm p) but cannot by itself justify a merge.
- Verdict: MERGE / UNDECIDED / KEEP v15. Without a clear benefit, v15 stays and the negative result is recorded.
- Commands: `python3 revision/11_memory/run_confirm.py`;
  `python3 revision/11_memory/analyze_memory.py revision/11_memory/confirm.jsonl revision/11_memory/out/confirm --label "(CONFIRMATORY, seeds 1100-1139)"`.
