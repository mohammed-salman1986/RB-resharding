# RB vs each method: counts and directions (Holm p < 0.05 = significant)

Code version v2-audited; 135 comparisons per metric, 9 settings.
thr: RB better = RB higher; over-limit: RB better = RB lower. 'No significant difference observed' is not evidence of equivalence.

| metric | significant, RB better | significant, RB worse | n.s., RB numerically higher | n.s., RB numerically lower | identical |
|---|---|---|---|---|---|
| thr | 95 | 8 | 24 | 8 | 0 |
| over | 55 | 2 | 13 | 41 | 24 |

## Significant results against RB

- 50/4, h=10, Hybrid: thr diff (RB - method) -0.0917, Holm p <0.001
- 50/4, h=10, RC: thr diff (RB - method) -0.0905, Holm p <0.001
- 50/4, h=10, TrustBal-DE: thr diff (RB - method) -0.0385, Holm p 0.013
- 50/4, h=10, TrustBal-DE+TH: thr diff (RB - method) -0.0384, Holm p 0.013
- 50/4, h=10, HD-Shard-Full+TH: thr diff (RB - method) -0.0603, Holm p 0.003
- 50/4, h=10, PN-DQN-Full+TH: thr diff (RB - method) -0.0521, Holm p 0.002
- 100/4, h=20, Hybrid: thr diff (RB - method) -0.0239, Holm p 0.002
- 100/4, h=20, RC: thr diff (RB - method) -0.0244, Holm p <0.001
- 100/8, h=20, onoff_period=8, TBSD-GA+TH: over diff (RB - method) +0.0318, Holm p 0.012
- 100/8, h=20, onoff_period=8, SDE+TH: over diff (RB - method) +0.0301, Holm p 0.004
