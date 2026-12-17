# Honest nodes in over-limit shards, 100/8, h=30, seeds 100-119 (code v2-audited)

RB vs each method, exact paired Wilcoxon, Holm over the methods below.

| Method | mean | RB - method | Holm p |
|---|---|---|---|
| RB | 11.46 | reference | |
| Hybrid | 12.50 | -1.03 | 0.249 |
| PN-DQN-Full+TH | 13.13 | -1.67 | 0.176 |
| RC | 14.82 | -3.36 | 0.045 |
| HD-Shard-Full+TH | 15.07 | -3.61 | 0.007 |
| SDE+TH | 15.32 | -3.85 | 0.007 |
| TBSD-GA+TH | 21.35 | -9.88 | <0.001 |
| HydraChain-MAPPO+TH | 22.42 | -10.96 | 0.043 |
| SDE | 22.73 | -11.26 | <0.001 |
| TrustBal-DE+TH | 23.54 | -12.07 | <0.001 |
| TrustBal-DE | 23.81 | -12.35 | <0.001 |
| TBSD-GA | 23.83 | -12.37 | <0.001 |
| TbDd-PPO | 24.40 | -12.93 | <0.001 |
| SmartChain-PPO+TH | 24.70 | -13.24 | <0.001 |
| TbDd-PPO+TH | 25.52 | -14.05 | <0.001 |
| Trust-based | 31.89 | -20.43 | <0.001 |
