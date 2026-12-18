# Ethereum traffic vs synthetic traffic - pilot (seeds 10-14)

Run means over decisions 1-11; throughput / Random of the same source, case and seed. RB - method: positive is better for throughput, negative is better for the other metrics. CI: paired bootstrap 95% (block-bootstrap CI with blocks of 4 adjacent segments in the CSV). Holm per (metric, case) over methods.

## Case 3: {'N': 100, 'D': 8, 'h': 20}

| method | source | thr/Random | RB-m thr [CI] (Holm p) | over-limit % | RB-m over [CI] (Holm p) | change thr | change over | runs >=1 breach [Wilson] | CST | moved |
|---|---|---|---|---|---|---|---|---|---|---|
| RB | trace | 1.912 |  | 1.14 |  |  |  | 1/5 [0.04, 0.62] | 0.278 | 0.090 |
| Hybrid | trace | 1.957 | -0.045 [-0.147, +0.069] (0.438) | 3.41 | -2.273 [-4.773, +1.818] (0.562) |  |  | 4/5 [0.38, 0.96] | 0.216 | 0.023 |
| Random | trace | 1.000 | +0.912 [+0.737, +1.087] (0.125) | 15.00 | -13.864 [-16.364, -9.773] (0.125) |  |  | 5/5 [0.57, 1.00] | 0.889 | 0.873 |

## Case 6: {'N': 100, 'D': 8, 'h': 20, 'trust_noise': 0.1}

| method | source | thr/Random | RB-m thr [CI] (Holm p) | over-limit % | RB-m over [CI] (Holm p) | change thr | change over | runs >=1 breach [Wilson] | CST | moved |
|---|---|---|---|---|---|---|---|---|---|---|
| RB | trace | 1.793 |  | 5.00 |  |  |  | 4/5 [0.38, 0.96] | 0.251 | 0.131 |
| Hybrid | trace | 1.854 | -0.061 [-0.303, +0.181] (1.000) | 5.68 | -0.682 [-6.591, +6.364] (0.750) |  |  | 4/5 [0.38, 0.96] | 0.208 | 0.047 |
| Random | trace | 1.000 | +0.793 [+0.612, +0.989] (0.125) | 15.00 | -10.000 [-13.864, -5.227] (0.125) |  |  | 5/5 [0.57, 1.00] | 0.889 | 0.873 |

## Case 9: {'N': 100, 'D': 8, 'h': 30}

| method | source | thr/Random | RB-m thr [CI] (Holm p) | over-limit % | RB-m over [CI] (Holm p) | change thr | change over | runs >=1 breach [Wilson] | CST | moved |
|---|---|---|---|---|---|---|---|---|---|---|
| RB | trace | 3.381 |  | 20.68 |  |  |  | 5/5 [0.57, 1.00] | 0.402 | 0.089 |
| Hybrid | trace | 3.532 | -0.151 [-0.948, +0.562] (1.000) | 25.00 | -4.318 [-11.818, +2.727] (0.375) |  |  | 5/5 [0.57, 1.00] | 0.342 | 0.028 |
| Random | trace | 1.000 | +2.381 [+1.604, +3.158] (0.125) | 42.05 | -21.364 [-25.909, -16.818] (0.125) |  |  | 5/5 [0.57, 1.00] | 0.891 | 0.873 |

## Damage, feasibility, time and load (trace source)

| case | method | max attackers/shard | excess | honest in over-limit | tx in over-limit | infeasible decisions/run | decision s | train s | model throughput | load (upper-triangle volume) |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | RB | 3.87 | 0.09 | 0.73 | 0.002 | 0.40 | 0.007 | 0.00 | 0.156 | 14,829 |
| 3 | Hybrid | 4.22 | 0.29 | 2.16 | 0.034 | 0.40 | 0.002 | 0.00 | 0.160 | 14,829 |
| 3 | Random | 4.67 | 1.65 | 9.15 | 0.275 | 0.00 | 0.000 | 0.00 | 0.082 | 14,829 |
| 6 | RB | 4.15 | 0.44 | 3.16 | 0.065 | 1.60 | 0.010 | 0.00 | 0.147 | 14,829 |
| 6 | Hybrid | 4.29 | 0.62 | 3.47 | 0.104 | 1.00 | 0.002 | 0.00 | 0.150 | 14,829 |
| 6 | Random | 4.67 | 1.65 | 9.15 | 0.275 | 0.00 | 0.000 | 0.00 | 0.082 | 14,829 |
| 9 | RB | 6.44 | 3.78 | 11.11 | 0.125 | 1.20 | 0.007 | 0.00 | 0.119 | 17,765 |
| 9 | Hybrid | 5.62 | 3.56 | 14.44 | 0.136 | 4.20 | 0.003 | 0.00 | 0.121 | 17,765 |
| 9 | Random | 6.18 | 5.47 | 24.80 | 0.654 | 0.00 | 0.000 | 0.00 | 0.036 | 17,765 |

## Run-level breach indicator, RB vs method (exact McNemar, uncorrected, orientation only)

| case | method | source | RB only | method only | p |
|---|---|---|---|---|---|
| 3 | Hybrid | trace | 1 | 4 | 0.375 |
| 3 | Random | trace | 0 | 4 | 0.125 |
| 6 | Hybrid | trace | 1 | 1 | 1.000 |
| 6 | Random | trace | 0 | 1 | 1.000 |
| 9 | Hybrid | trace | 0 | 0 | 1.000 |
| 9 | Random | trace | 0 | 0 | 1.000 |

## Correlation of consecutive time segments (RB - Hybrid, over-limit, trace)

- case 3: lag-1 correlation -0.78
- case 6: lag-1 correlation +0.00
- case 9: lag-1 correlation -0.95
