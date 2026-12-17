# Item 02 — collusion return (exploratory, reviewer's seeds 200-219 / 300-319)

Records: 160 ok, 0 failed (failed runs listed at the end). Decision 0 logged, not scored.

## reviewer_p8 | seeds 200-219 (20 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary |
|---|---|---|---|---|
| over-limit % (1-11) | 4.55 | 7.50 | 2.73 | 7.50 |
| over-limit % (13-end) | 8.07 | 11.17 | 4.08 | 11.04 |
| over-limit % late, colluding | 6.60 | 9.02 | 3.67 | 8.71 |
| over-limit % late, quiet | 9.53 | 13.32 | 4.49 | 13.36 |
| over-limit % at returns | 20.00 | 19.69 | 12.19 | 20.31 |
| longest breach streak | 9.40 | 12.75 | 4.50 | 11.90 |
| recovery time (decisions) | 2.95 (censored 3/40) | 3.79 (censored 7/40) | 2.02 (censored 0/40) | 3.60 (censored 4/40) |
| throughput (raw, late) | 0.241 | 0.229 | 0.212 | 0.232 |
| moved % per decision (late) | 28.21 | 13.60 | 87.27 | 13.73 |
| runs with breach (late) | 20/20 | 20/20 | 20/20 | 20/20 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -2.955 [-4.773, -1.136] (n=20) | 0.0054 | 0.0159 |
| over-limit % (1-11) | RB − SDE+TH | +1.818 [+0.625, +3.068] (n=20) | 0.0103 | 0.0159 |
| over-limit % (1-11) | RB − RB-binary | -2.955 [-4.886, -0.909] (n=20) | 0.0053 | 0.0159 |
| over-limit % (13-end) | RB − Hybrid | -3.105 [-4.473, -1.699] (n=20) | <0.001 | 0.0014 |
| over-limit % (13-end) | RB − SDE+TH | +3.984 [+2.812, +5.195] (n=20) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − RB-binary | -2.969 [-4.453, -1.582] (n=20) | <0.001 | 0.0014 |
| over-limit % late, colluding | RB − Hybrid | -2.422 [-4.062, -0.664] (n=20) | 0.0054 | 0.0109 |
| over-limit % late, colluding | RB − SDE+TH | +2.930 [+1.602, +4.298] (n=20) | <0.001 | 0.0021 |
| over-limit % late, colluding | RB − RB-binary | -2.109 [-3.867, -0.234] (n=20) | 0.0376 | 0.0376 |
| over-limit % late, quiet | RB − Hybrid | -3.789 [-5.469, -2.188] (n=20) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − SDE+TH | +5.039 [+3.359, +6.758] (n=20) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − RB-binary | -3.828 [-5.703, -1.992] (n=20) | 0.0011 | 0.0011 |
| over-limit % at returns | RB − Hybrid | +0.312 [-3.125, +3.750] (n=20) | 0.9849 | 1.0000 |
| over-limit % at returns | RB − SDE+TH | +7.812 [+3.125, +12.188] (n=20) | 0.0047 | 0.0140 |
| over-limit % at returns | RB − RB-binary | -0.312 [-3.750, +3.125] (n=20) | 0.9945 | 1.0000 |
| longest breach streak | RB − Hybrid | -3.350 [-6.600, +0.000] (n=20) | 0.0203 | 0.0324 |
| longest breach streak | RB − SDE+TH | +4.900 [+3.050, +7.100] (n=20) | <0.001 | <0.001 |
| longest breach streak | RB − RB-binary | -2.500 [-5.450, +0.500] (n=20) | 0.0162 | 0.0324 |
| recovery time (decisions) | RB − Hybrid | -0.895 [-1.447, -0.342] (n=19) | 0.0070 | 0.0139 |
| recovery time (decisions) | RB − SDE+TH | +0.925 [+0.400, +1.475] (n=20) | 0.0039 | 0.0117 |
| recovery time (decisions) | RB − RB-binary | -0.650 [-1.225, -0.100] (n=20) | 0.0473 | 0.0473 |
| throughput (raw, late) | RB − Hybrid | +0.012 [+0.001, +0.022] (n=20) | 0.0441 | 0.0881 |
| throughput (raw, late) | RB − SDE+TH | +0.029 [+0.021, +0.035] (n=20) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.009 [-0.001, +0.020] (n=20) | 0.1429 | 0.1429 |
| moved % per decision (late) | RB − Hybrid | +14.611 [+13.730, +15.453] (n=20) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -59.056 [-59.883, -58.242] (n=20) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +14.480 [+13.642, +15.295] (n=20) | <0.001 | <0.001 |

## reviewer_p8 | seeds 300-319 (20 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary |
|---|---|---|---|---|
| over-limit % (1-11) | 5.28 | 7.78 | 2.39 | 7.84 |
| over-limit % (13-end) | 8.87 | 11.09 | 4.67 | 11.91 |
| over-limit % late, colluding | 6.72 | 9.14 | 3.83 | 8.98 |
| over-limit % late, quiet | 11.02 | 13.05 | 5.51 | 14.84 |
| over-limit % at returns | 19.06 | 18.75 | 13.44 | 20.31 |
| longest breach streak | 9.60 | 12.05 | 4.20 | 11.70 |
| recovery time (decisions) | 2.83 (censored 4/40) | 3.56 (censored 9/40) | 2.17 (censored 0/40) | 3.95 (censored 7/40) |
| throughput (raw, late) | 0.235 | 0.231 | 0.211 | 0.229 |
| moved % per decision (late) | 28.13 | 13.38 | 87.35 | 13.88 |
| runs with breach (late) | 20/20 | 20/20 | 20/20 | 20/20 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -2.500 [-3.920, -1.250] (n=20) | 0.0013 | 0.0027 |
| over-limit % (1-11) | RB − SDE+TH | +2.898 [+1.818, +3.977] (n=20) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − RB-binary | -2.557 [-3.977, -1.193] (n=20) | 0.0016 | 0.0027 |
| over-limit % (13-end) | RB − Hybrid | -2.227 [-3.691, -0.957] (n=20) | 0.0033 | 0.0033 |
| over-limit % (13-end) | RB − SDE+TH | +4.199 [+3.145, +5.332] (n=20) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − RB-binary | -3.047 [-4.219, -1.934] (n=20) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Hybrid | -2.422 [-4.102, -0.859] (n=20) | 0.0114 | 0.0114 |
| over-limit % late, colluding | RB − SDE+TH | +2.891 [+1.523, +4.375] (n=20) | <0.001 | 0.0027 |
| over-limit % late, colluding | RB − RB-binary | -2.266 [-3.555, -1.094] (n=20) | 0.0017 | 0.0035 |
| over-limit % late, quiet | RB − Hybrid | -2.031 [-4.102, -0.117] (n=20) | 0.1228 | 0.1228 |
| over-limit % late, quiet | RB − SDE+TH | +5.508 [+4.102, +6.875] (n=20) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − RB-binary | -3.828 [-5.781, -1.758] (n=20) | 0.0024 | 0.0049 |
| over-limit % at returns | RB − Hybrid | +0.312 [-3.125, +3.438] (n=20) | 0.9141 | 1.0000 |
| over-limit % at returns | RB − SDE+TH | +5.625 [+1.875, +9.688] (n=20) | 0.0178 | 0.0535 |
| over-limit % at returns | RB − RB-binary | -1.250 [-4.375, +1.875] (n=20) | 0.5557 | 1.0000 |
| longest breach streak | RB − Hybrid | -2.450 [-4.100, -0.950] (n=20) | 0.0041 | 0.0083 |
| longest breach streak | RB − SDE+TH | +5.400 [+3.550, +7.701] (n=20) | <0.001 | <0.001 |
| longest breach streak | RB − RB-binary | -2.100 [-4.500, +0.150] (n=20) | 0.0512 | 0.0512 |
| recovery time (decisions) | RB − Hybrid | -0.722 [-1.361, -0.139] (n=18) | 0.0486 | 0.0486 |
| recovery time (decisions) | RB − SDE+TH | +0.650 [+0.200, +1.075] (n=20) | 0.0167 | 0.0334 |
| recovery time (decisions) | RB − RB-binary | -1.125 [-1.800, -0.525] (n=20) | 0.0017 | 0.0052 |
| throughput (raw, late) | RB − Hybrid | +0.004 [-0.003, +0.012] (n=20) | 0.4749 | 0.4749 |
| throughput (raw, late) | RB − SDE+TH | +0.025 [+0.019, +0.031] (n=20) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.006 [+0.001, +0.011] (n=20) | 0.0400 | 0.0800 |
| moved % per decision (late) | RB − Hybrid | +14.756 [+14.037, +15.416] (n=20) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -59.217 [-59.861, -58.619] (n=20) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +14.256 [+13.502, +14.883] (n=20) | <0.001 | <0.001 |

