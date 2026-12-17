# Item 02 — confirmatory on-off test: frozen plan

Written before any run of `run_onoff_confirm.py`. The freeze time and the separate SHA-256 fingerprints of this
plan text, of the code that runs the experiment and of the analysis scripts are in `plan_freeze.json`.

## 1. Purpose and what is already known
The paper's on-off 8 test scores decisions 1–11 only (voting episodes 4–14). It ends before the first return of collusion (episode 16 = decision 13). The reviewer ran an exploratory 45-decision extension on seeds 200–219 and 300–319. We reproduced it exactly (160/160 runs). These seeds have been inspected, so their results stay **exploratory** and are reported apart from this test. This test uses new seeds.

## 2. Seeds and fixed inputs
- Seeds 400–439 (40 seeds). No earlier stage, development run or audit used them. All 40 are reported; none is dropped.
- The setting is 100 nodes, 8 shards and 20 attackers, with the v2 defaults for everything else (trust window 6, three warm-up episodes, ρt = 0.67).
- For a given seed, all methods and conditions share the initial state and the random sources: the dishonest set, the communities, the initial allocation, the traffic stream and the voting stream (v2 separate streams). The trust values still differ between methods, because voting happens inside each method's shards.
- Code: the frozen v2 package `hdshard/` (SHA af42b119…) plus `hdshard_v3/` (sim3 loop, tested equal to v2 row by row). The fingerprints are in `plan_freeze.json`.

## 3. Conditions (one factor changed per comparison against B)
| Condition | On-off period | Start phase | Attackers in the quiet phase | Decisions |
|---|---|---|---|---|
| B_p8_startON | 8 | colluding (as in v2) | stop collusive voting, keep spam (v2) | 0–44 |
| S_p8_startOFF | 8 | quiet (phase offset 8) | as B | 0–44 |
| Q_p8_spamstops | 8 | as B | stop collusive voting **and** spam | 0–44 |
| P2_startON | 2 | as B | as B | 0–44 |
| P4_startON | 4 | as B | as B | 0–44 |
| P16_startON | 16 | as B | as B | 0–76 (≥ 2 full ON/OFF cycles after decision 12) |

## 4. Methods
RB (Trust-Safe-CST-RB+TH), Hybrid (Trust-Safe-CST+TH), SDE+TH, RB-binary (RB with binary risk weights: suspects 1, others 0), Trust-based and TBSD-GA+TH. The learned variants and the DRL baselines are not included because of their cost, and this scope is stated in the paper.

## 5. Windows and metrics (definitions in `onoff_metrics.py`)
Decision 0 is run and logged but not scored. Decision 12 separates the windows and stays in the time series.
- Early window: decisions 1–11. Late window: decisions 13 to the last decision.
- Returns are read from the logged voting phase: a decision whose episode colludes while the previous decision's episode did not.
- **M1 (primary)**: over-limit shard rate in the late window. **M2 (primary)**: mean over-limit shard rate at the return decisions.
- M3: the longest run of consecutive decisions with at least one over-limit shard.
- M4: recovery time after a return. It counts the decisions from the return r to the first decision d ≥ r at which d and d+1 both have zero over-limit shards, with both inside the same colluding phase. A return with no such d is **censored**: it is counted separately and not imputed.
- M5: raw throughput in the late window. M6: fraction of nodes moved per decision in the late window. M7: runs with at least one breach in the late window. Also reported: late rate split by voting phase, and early rate.

## 6. Comparisons, families and statistics
- The unit of analysis is the seed. Every comparison is paired on identical seeds.
- Between methods: RB minus each of the other 5 methods, for each condition and metric. Family = (condition, metric), 5 comparisons, Holm correction. The test is an exact Wilcoxon signed-rank test (zeros dropped, as in the paper). The effect is the mean paired difference with a seed-bootstrap 95% percentile CI (20,000 resamples, generator seed 20261217), not adjusted for multiplicity.
- Primary contrasts: M1 and M2 for RB vs Hybrid and RB vs SDE+TH in condition B.
- Within a method (`analyze_factors.py`): each condition minus B on the same seeds, for M1, M2, the late quiet-phase rate and M6. Family = (method, metric) over the 5 conditions, with Holm correction. P16 is compared on its own late window (decisions 13–76).
- Practical importance: a difference of 1 percentage point or more in the over-limit rate is called practically relevant. Statistical significance and practical importance are reported separately.
- Every result is reported, including non-significant results and results where another method is better than RB.

## 7. Outputs
`confirm_onoff.jsonl` holds the raw per-decision records, with failures kept and listed. The analysis writes `out/confirm_*_by_decision.csv` (seed × decision log), `_by_run.csv`, `_paired.csv`, `_tables.md`, `_factors.md` and `_onoff.png` (ON/OFF figure from the voting log).

## 8. Changes after freezing
Any change to the code, the conditions or the analysis after the freeze is listed in `CHANGES_AFTER_FREEZE.md` with its time and reason, and the affected results are marked.
