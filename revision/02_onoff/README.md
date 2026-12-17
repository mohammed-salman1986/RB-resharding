# Item 02 — on-off attack and the return of collusion

## Part 1, exploratory: reproduction of the reviewer's extension (seeds 200–219 and 300–319)
`run_reviewer_window.py` reproduced the reviewer's 160 records exactly, in counts, throughput and moves per decision (`extend.jsonl` and `fresh.jsonl` of the audit). Tables: `out/reviewer_window_tables.md`. Figure: `out/reviewer_window_onoff.png`.
RB on seeds 200–219: 4.55% (decisions 1–11), 8.07% (decisions 13–44), 20.00% at the returns. All three match the reviewer's numbers.

## Part 2, confirmatory: new seeds 400–439, plan frozen before the runs
Plan: `plan_onoff_confirm.md`. Fingerprints and time: `plan_freeze.json`. Changes after the freeze: `CHANGES_AFTER_FREEZE.md` (a resume after a restart, and the DP computation of the same exact test).
There were 1,440 runs, all successful. Outputs are in `out/confirm_*`: the per-decision log, per-run metrics, paired differences, factor effects and the figure.

### Main results (100/8, 20 attackers, 40 seeds)
- **The breaches build up in the quiet phase.** The voting log shows that over-limit shards do not jump when collusion returns. They rise during the quiet phase, once the 6-episode trust history no longer records the attackers' last collusion. Collusion then makes the attackers suspects again, and the rate falls during the colluding phase. The highest rates occur just before the return and at the return.
- **RB vs Hybrid** (same incremental moves without risk balancing): in the B condition (period 8, start in the colluding phase), RB has fewer over-limit shards in the late window, 8.68% vs 12.16% (−3.48 pp, CI [−4.74, −2.20], Holm p < 0.001). This also holds in the S, Q, P2, P4 and P16 conditions (−1.3 to −5.2 pp). At the return decisions the difference is not significant in B, S, Q or P16. RB moves 28.2% of nodes per decision vs 13.8% for Hybrid.
- **RB vs binary weights**: RB is lower by 2.97 pp (late window), so the gain comes from the trust ordering of non-suspects. Item 03 tests this further.
- **Methods that beat RB on this measure**: SDE+TH (4.06%), TBSD-GA+TH (4.23%) and Trust-based (5.72%) have lower late-window rates than RB in B (Holm p < 0.001). All three move about 87% of nodes per decision. RB has higher raw throughput than SDE+TH (+0.026) and lower than Trust-based and TBSD-GA+TH (−0.011 and −0.012).
- **Factor effects on RB**: starting in the quiet phase (S) does not change the late-window rate (−0.41 pp, Holm p = 0.40). When the spam also stops in the quiet phase (Q), the rate falls from 8.68% to 5.51%: spam between attackers pulls them into the same shards through the CST objective. Short periods (2, 4) give about 4.1–4.3%. Period 16 gives 9.36% (no significant difference from period 8), with a higher quiet-phase rate (15.10%).
- Recovery after a return (two consecutive decisions without breaches in the same colluding phase): RB took 2.90 decisions (3 of 80 returns censored), Hybrid 3.67 (22 of 80 censored), SDE+TH 2.15 (none censored) and Trust-based 1.12 (none censored).

### Consequence for the paper
The paper's on-off 8 window (decisions 1–11) ends before the first return, and its rate understates the long-run rate (RB 4.80% → 8.68%). The security claim has to be limited: RB lowers breaches compared with an incremental method that moves a similar number of nodes, but methods that rebuild the allocation almost completely in every decision have fewer breaches under long on-off attacks.
