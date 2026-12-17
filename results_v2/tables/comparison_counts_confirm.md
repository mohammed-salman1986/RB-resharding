# RB vs each method: counts and directions (Holm p < 0.05 = significant)

Code version v2-audited; 54 comparisons per metric, 9 settings.
thr: RB better = RB higher; over-limit: RB better = RB lower. 'No significant difference observed' is not evidence of equivalence.

| metric | significant, RB better | significant, RB worse | n.s., RB numerically higher | n.s., RB numerically lower | identical |
|---|---|---|---|---|---|
| thr | 27 | 4 | 17 | 6 | 0 |
| over | 6 | 3 | 14 | 16 | 15 |

## Significant results against RB

- 50/4, h=10, Hybrid: thr diff (RB - method) -0.0956, Holm p <0.001
- 50/4, h=10, HD-Shard-Full+TH: thr diff (RB - method) -0.0456, Holm p <0.001
- 50/4, h=10, PN-DQN-Full+TH: thr diff (RB - method) -0.0532, Holm p 0.001
- 100/4, h=20, Hybrid: thr diff (RB - method) -0.0261, Holm p 0.015
- 100/8, h=20, onoff_period=8, TBSD-GA+TH: over diff (RB - method) +0.0222, Holm p 0.010
- 100/8, h=20, onoff_period=8, SDE+TH: over diff (RB - method) +0.0182, Holm p 0.041
- 100/8, h=20, trust_noise=0.1, SDE+TH: over diff (RB - method) +0.0153, Holm p 0.010
