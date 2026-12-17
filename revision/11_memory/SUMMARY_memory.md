# Adaptive trust memory for RB — result and recommendation (branch `rb-adaptive-memory`)

**Recommendation: keep RB v15. Do not merge the adaptive memory.** It did not meet the pre-specified benefit criterion. The fixed-weight memory (α = 0.5) did reduce breaches strongly, but by the same frozen rule its result is **undecided** (the false-suspect CI allows harm above +1 pp), it hurt the 30 % setting, and it is a different design from the one proposed. It therefore needs its own frozen confirmatory test before any merge.

## What was done
1. **Reference fixed.** The Section 6.9 condition B was re-run with the branch code and the switch OFF: 80/80 runs were identical to v15, late over-limit 8.68 %, moved 28.16 % (`reference_check.md`).
2. **Implementation.** `hdshard_v3/sim3.TrustMemory`, switch `cfg.extra["trust_memory"]`, off by default. The formula is the plan's (L, R, α, G_eff); it uses only S and no ground truth. 10 new tests: constant trust, sudden drop, recovery after a transient error, repeated attacks, a value exactly at the threshold, 0 ≤ G_eff ≤ S, onsets counted once, the fixed weight, identity with v15 when off, and unchanged shard sizes with the repair floor reached in every decision, including infeasible ones. All 20 v3 tests pass (`test_log.txt`).
3. **Exploration** on seeds 1000–1009 (`out/explore_tables.md`). No parameter was changed after it.
4. **Confirmation**, plan frozen at 2026-12-17T10:39:59Z (`plan_memory_confirm.md`, `plan_freeze.json`: plan f8fa24a3…, code 244ecb88…, analysis cf8b223e…, git f34c6fd). 1,360 runs on new seeds 1100–1139, none failed.

## Main result (condition B: 100 nodes, 8 shards, on-off period 8, decisions 13–44)
| variant | over-limit % | change vs v15 [95% CI], p | throughput change | moved % | false-suspect % | recovery after return (censored/returns) | infeasible decisions / run |
|---|---|---|---|---|---|---|---|
| RB v15 | 8.36 | – | – | 27.62 | 5.23 | 2.84 (3/80) | 1.15 |
| RB + adaptive memory | 7.91 | −0.45 [−1.27, +0.38], p = 0.318 | +1.4 % | 27.79 | 4.97 | 2.89 (5/80) | 0.62 |
| RB + fixed α = 0.5 | 4.60 | −3.76 [−4.93, −2.55], Holm p < 0.001 | +10.5 % | 25.34 | 5.29 | 1.71 (0/80) | 2.83 |
| Hybrid v15 / + adaptive | 11.78 / 11.09 | −0.68 [−1.38, +0.04], Holm p = 0.58 | +1.5 % | 13.7 | 11.4 / 11.3 | 3.68 / 3.47 | 8.2 / 8.0 |

Decision rule (frozen): adaptive − v15 = −0.45 pp, so the benefit criterion (≤ −1 pp, CI below 0, p < 0.05) is **not met**. The costs were within the limits. Verdict: **KEEP v15**.

## Other conditions (adaptive − v15, late over-limit; Holm p)
P2 −0.55 (1.0) · **P4 −1.76 (0.009)** · P16 +0.07 (1.0) · spam stops in the quiet phase −0.15 (1.0) · no on-off −0.08 (1.0) · σ 0.05 −0.22 (1.0) · σ 0.10 −0.37 (1.0) · 30 % attackers +0.21 (1.0) · Beta trust 0.00. The adaptive memory helps only at period 4.

## Why the adaptive weight does little, and what the fixed weight does
- α grows only with the onset counter R: R ≥ 2 is needed for the full weight, and R decays by 0.95 per decision. With one onset per 16 decisions (period 8), R stays near or below 2, and an attacker that was already suspect at the first reading adds nothing to R until it recovers and drops again. Missed attackers per decision were unchanged (5.73 vs 5.75).
- The fixed weight lowers every score that is above its long memory. Honest nodes have stable trust (S ≈ L), so their false-suspect rate did not rise significantly (+0.06 pp, CI up to +1.24). Attackers in the quiet phase are caught earlier: missed attackers fell from 5.75 to 2.47.
- Costs of the fixed weight: more decisions where the cap cannot be met (2.83 vs 1.15 per run in B). With 30 % attackers it was worse than v15: +2.69 pp over-limit (Holm p = 0.048), −7.3 % throughput, and 17.2 vs 4.1 infeasible decisions per run.
- The fixed weight also lowered breaches in P2 (−3.08), P4 (−2.49), P16 (−1.87), Q (−1.94), no on-off (−0.64), σ 0.05 (−0.73) and σ 0.10 (−1.04), all with Holm p < 0.01.
- Under the Beta trust model the late window has no breaches for any variant, so the memory has nothing to fix.

## Status of the fixed weight
It was in the plan as a control, not as a candidate. Its large effect is a pre-specified secondary result. Under the same rule it is **UNDECIDED**: the benefit is met, but the false-suspect CI in B reaches +1.24 pp, above the +1 pp limit. It also causes harm with 30 % attackers. Before it could be merged, it needs:
- a new frozen plan with the fixed weight as the primary candidate;
- new seeds;
- the 30 % setting and the infeasible-decision count as primary safety checks.

## Files
`out/confirm_tables.md` (all tables and contrasts) · `out/confirm_by_run.csv` (per seed) · `out/confirm_by_decision.csv` (per seed and decision) · `out/confirm_paired.csv` · `out/fig_memory_B.png/.pdf` + `fig_memory_B_data.csv` · `out/explore_*` · `reference_check.md` · `test_log.txt` · `README.md` (commands).
