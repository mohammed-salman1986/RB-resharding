# Ethereum traffic vs synthetic traffic - bfspilot (seeds 10-14)

Run means over decisions 1-11; throughput / Random of the same source, case and seed. RB - method: positive is better for throughput, negative is better for the other metrics. CI: paired bootstrap 95% (block-bootstrap CI with blocks of 4 adjacent segments in the CSV). Holm per (metric, case) over methods.

## Case 3: {'N': 100, 'D': 8, 'h': 20}

| method | source | thr/Random | RB-m thr [CI] (Holm p) | over-limit % | RB-m over [CI] (Holm p) | change thr | change over | runs >=1 breach [Wilson] | CST | moved |
|---|---|---|---|---|---|---|---|---|---|---|
| RB | trace | 1.362 |  | 1.82 |  |  |  | 2/5 [0.12, 0.77] | 0.513 | 0.161 |
| Hybrid | trace | 1.358 | +0.004 [-0.109, +0.147] (0.812) | 2.50 | -0.682 [-6.136, +4.091] (1.000) |  |  | 3/5 [0.23, 0.88] | 0.443 | 0.057 |
| Random | trace | 1.000 | +0.362 [+0.163, +0.573] (0.125) | 15.00 | -13.182 [-15.909, -10.227] (0.125) |  |  | 5/5 [0.57, 1.00] | 0.889 | 0.873 |

## Case 6: {'N': 100, 'D': 8, 'h': 20, 'trust_noise': 0.1}

| method | source | thr/Random | RB-m thr [CI] (Holm p) | over-limit % | RB-m over [CI] (Holm p) | change thr | change over | runs >=1 breach [Wilson] | CST | moved |
|---|---|---|---|---|---|---|---|---|---|---|
| RB | trace | 1.314 |  | 2.05 |  |  |  | 4/5 [0.38, 0.96] | 0.529 | 0.211 |
| Hybrid | trace | 1.158 | +0.156 [+0.039, +0.270] (0.125) | 6.14 | -4.091 [-9.324, +0.227] (0.375) |  |  | 4/5 [0.38, 0.96] | 0.448 | 0.076 |
| Random | trace | 1.000 | +0.314 [+0.155, +0.479] (0.125) | 15.00 | -12.955 [-14.545, -10.909] (0.125) |  |  | 5/5 [0.57, 1.00] | 0.889 | 0.873 |

## Case 9: {'N': 100, 'D': 8, 'h': 30}

| method | source | thr/Random | RB-m thr [CI] (Holm p) | over-limit % | RB-m over [CI] (Holm p) | change thr | change over | runs >=1 breach [Wilson] | CST | moved |
|---|---|---|---|---|---|---|---|---|---|---|
| RB | trace | 2.167 |  | 22.50 |  |  |  | 5/5 [0.57, 1.00] | 0.600 | 0.166 |
| Hybrid | trace | 2.181 | -0.014 [-0.219, +0.228] (0.812) | 28.86 | -6.364 [-12.955, -0.682] (0.188) |  |  | 5/5 [0.57, 1.00] | 0.535 | 0.061 |
| Random | trace | 1.000 | +1.167 [+0.888, +1.456] (0.125) | 42.05 | -19.545 [-22.500, -16.591] (0.125) |  |  | 5/5 [0.57, 1.00] | 0.888 | 0.873 |

## Damage, feasibility, time and load (trace source)

| case | method | max attackers/shard | excess | honest in over-limit | tx in over-limit | infeasible decisions/run | decision s | train s | model throughput | load (upper-triangle volume) |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | RB | 3.49 | 0.15 | 1.16 | 0.018 | 0.60 | 0.032 | 0.00 | 0.164 | 13,844 |
| 3 | Hybrid | 4.51 | 0.73 | 1.07 | 0.037 | 1.60 | 0.011 | 0.00 | 0.165 | 13,844 |
| 3 | Random | 4.67 | 1.65 | 9.15 | 0.247 | 0.00 | 0.000 | 0.00 | 0.119 | 13,844 |
| 6 | RB | 3.89 | 0.18 | 1.29 | 0.035 | 0.20 | 0.048 | 0.00 | 0.159 | 13,844 |
| 6 | Hybrid | 4.71 | 1.05 | 3.36 | 0.114 | 2.00 | 0.011 | 0.00 | 0.141 | 13,844 |
| 6 | Random | 4.67 | 1.65 | 9.15 | 0.247 | 0.00 | 0.000 | 0.00 | 0.119 | 13,844 |
| 9 | RB | 5.38 | 2.96 | 13.24 | 0.272 | 1.80 | 0.036 | 0.00 | 0.099 | 16,780 |
| 9 | Hybrid | 5.20 | 3.18 | 17.60 | 0.279 | 2.80 | 0.012 | 0.00 | 0.101 | 16,780 |
| 9 | Random | 6.18 | 5.47 | 24.80 | 0.649 | 0.00 | 0.000 | 0.00 | 0.047 | 16,780 |

## Run-level breach indicator, RB vs method (exact McNemar, uncorrected, orientation only)

| case | method | source | RB only | method only | p |
|---|---|---|---|---|---|
| 3 | Hybrid | trace | 1 | 2 | 1.000 |
| 3 | Random | trace | 0 | 3 | 0.250 |
| 6 | Hybrid | trace | 0 | 0 | 1.000 |
| 6 | Random | trace | 0 | 1 | 1.000 |
| 9 | Hybrid | trace | 0 | 0 | 1.000 |
| 9 | Random | trace | 0 | 0 | 1.000 |

## Correlation of consecutive time segments (RB - Hybrid, over-limit, trace)

- case 3: lag-1 correlation +0.12
- case 6: lag-1 correlation -0.21
- case 9: lag-1 correlation -0.08
