# Item 02 — collusion return (CONFIRMATORY, seeds 400-439)

Records: 1440 ok, 0 failed (failed runs listed at the end). Decision 0 logged, not scored.

## B_p8_startON | seeds 400-439 (40 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary | Trust-based | TBSD-GA+TH |
|---|---|---|---|---|---|---|
| over-limit % (1-11) | 4.80 | 7.50 | 2.78 | 7.90 | 5.88 | 2.27 |
| over-limit % (13-end) | 8.68 | 12.16 | 4.06 | 11.60 | 5.72 | 4.23 |
| over-limit % late, colluding | 6.31 | 10.12 | 3.63 | 9.02 | 1.88 | 3.36 |
| over-limit % late, quiet | 11.05 | 14.20 | 4.49 | 14.18 | 9.57 | 5.10 |
| over-limit % at returns | 18.75 | 20.00 | 12.81 | 20.00 | 10.94 | 11.41 |
| longest breach streak | 8.68 | 14.88 | 4.45 | 12.40 | 5.83 | 4.22 |
| recovery time (decisions) | 2.90 (censored 3/80) | 3.67 (censored 22/80) | 2.15 (censored 0/80) | 3.68 (censored 15/80) | 1.12 (censored 0/80) | 2.01 (censored 0/80) |
| throughput (raw, late) | 0.238 | 0.224 | 0.212 | 0.230 | 0.249 | 0.249 |
| moved % per decision (late) | 28.16 | 13.76 | 87.56 | 13.59 | 87.00 | 86.90 |
| runs with breach (late) | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -2.699 [-3.864, -1.506] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − SDE+TH | +2.017 [+1.193, +2.841] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − RB-binary | -3.097 [-4.290, -1.875] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − Trust-based | -1.080 [-1.932, -0.170] (n=40) | 0.0107 | 0.0107 |
| over-limit % (1-11) | RB − TBSD-GA+TH | +2.528 [+1.761, +3.324] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Hybrid | -3.477 [-4.736, -2.197] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − SDE+TH | +4.619 [+3.906, +5.361] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − RB-binary | -2.920 [-3.799, -2.041] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Trust-based | +2.959 [+2.227, +3.750] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − TBSD-GA+TH | +4.453 [+3.779, +5.166] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Hybrid | -3.809 [-5.137, -2.520] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − SDE+TH | +2.676 [+1.816, +3.516] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − RB-binary | -2.715 [-3.887, -1.641] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Trust-based | +4.434 [+3.672, +5.215] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − TBSD-GA+TH | +2.949 [+2.207, +3.691] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Hybrid | -3.145 [-4.785, -1.406] (n=40) | <0.001 | 0.0011 |
| over-limit % late, quiet | RB − SDE+TH | +6.562 [+5.508, +7.715] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − RB-binary | -3.125 [-4.473, -1.797] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Trust-based | +1.484 [+0.293, +2.773] (n=40) | 0.0166 | 0.0166 |
| over-limit % late, quiet | RB − TBSD-GA+TH | +5.957 [+4.922, +7.070] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − Hybrid | -1.250 [-4.219, +1.562] (n=40) | 0.2784 | 0.5569 |
| over-limit % at returns | RB − SDE+TH | +5.938 [+3.281, +8.594] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − RB-binary | -1.250 [-3.906, +1.406] (n=40) | 0.3521 | 0.5569 |
| over-limit % at returns | RB − Trust-based | +7.812 [+5.156, +10.312] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − TBSD-GA+TH | +7.344 [+4.844, +9.688] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Hybrid | -6.200 [-9.025, -3.600] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − SDE+TH | +4.225 [+3.300, +5.275] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − RB-binary | -3.725 [-5.700, -1.900] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Trust-based | +2.850 [+1.900, +3.950] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − TBSD-GA+TH | +4.450 [+3.625, +5.400] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − Hybrid | -0.800 [-1.171, -0.429] (n=35) | <0.001 | <0.001 |
| recovery time (decisions) | RB − SDE+TH | +0.750 [+0.388, +1.100] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − RB-binary | -0.808 [-1.192, -0.449] (n=39) | <0.001 | <0.001 |
| recovery time (decisions) | RB − Trust-based | +1.775 [+1.438, +2.125] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − TBSD-GA+TH | +0.887 [+0.512, +1.275] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − Hybrid | +0.013 [+0.006, +0.021] (n=40) | 0.0029 | 0.0058 |
| throughput (raw, late) | RB − SDE+TH | +0.026 [+0.021, +0.030] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.008 [+0.002, +0.013] (n=40) | 0.0086 | 0.0086 |
| throughput (raw, late) | RB − Trust-based | -0.011 [-0.016, -0.007] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − TBSD-GA+TH | -0.012 [-0.016, -0.008] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Hybrid | +14.398 [+13.858, +14.945] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -59.401 [-59.882, -58.922] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +14.570 [+14.052, +15.093] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Trust-based | -58.847 [-59.281, -58.413] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − TBSD-GA+TH | -58.739 [-59.209, -58.280] (n=40) | <0.001 | <0.001 |

## P16_startON | seeds 400-439 (40 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary | Trust-based | TBSD-GA+TH |
|---|---|---|---|---|---|---|
| over-limit % (1-11) | 0.37 | 0.99 | 0.26 | 0.99 | 0.00 | 0.03 |
| over-limit % (13-end) | 9.36 | 10.62 | 5.61 | 10.91 | 6.38 | 5.43 |
| over-limit % late, colluding | 3.62 | 5.54 | 1.89 | 5.25 | 0.74 | 1.84 |
| over-limit % late, quiet | 15.10 | 15.69 | 9.32 | 16.57 | 12.02 | 9.02 |
| over-limit % at returns | 17.66 | 17.66 | 12.34 | 17.97 | 9.06 | 12.97 |
| longest breach streak | 16.45 | 20.25 | 8.10 | 19.95 | 9.15 | 7.28 |
| recovery time (decisions) | 3.34 (censored 0/80) | 4.70 (censored 3/80) | 2.14 (censored 0/80) | 4.62 (censored 1/80) | 0.90 (censored 0/80) | 2.24 (censored 0/80) |
| throughput (raw, late) | 0.231 | 0.231 | 0.206 | 0.230 | 0.245 | 0.245 |
| moved % per decision (late) | 27.64 | 12.99 | 87.50 | 13.08 | 87.15 | 86.56 |
| runs with breach (late) | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -0.625 [-1.193, -0.114] (n=40) | 0.0411 | 0.1233 |
| over-limit % (1-11) | RB − SDE+TH | +0.114 [-0.142, +0.369] (n=40) | 0.3954 | 0.3954 |
| over-limit % (1-11) | RB − RB-binary | -0.625 [-1.193, -0.114] (n=40) | 0.0411 | 0.1233 |
| over-limit % (1-11) | RB − Trust-based | +0.369 [+0.170, +0.597] (n=40) | 0.0020 | 0.0098 |
| over-limit % (1-11) | RB − TBSD-GA+TH | +0.341 [+0.142, +0.568] (n=40) | 0.0088 | 0.0352 |
| over-limit % (13-end) | RB − Hybrid | -1.255 [-1.987, -0.562] (n=40) | 0.0046 | 0.0046 |
| over-limit % (13-end) | RB − SDE+TH | +3.755 [+3.252, +4.272] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − RB-binary | -1.553 [-2.144, -0.962] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Trust-based | +2.979 [+2.515, +3.447] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − TBSD-GA+TH | +3.931 [+3.535, +4.341] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Hybrid | -1.914 [-2.783, -1.094] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − SDE+TH | +1.729 [+1.260, +2.207] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − RB-binary | -1.631 [-2.402, -0.918] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Trust-based | +2.881 [+2.412, +3.369] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − TBSD-GA+TH | +1.787 [+1.338, +2.246] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Hybrid | -0.596 [-1.572, +0.391] (n=40) | 0.2021 | 0.2021 |
| over-limit % late, quiet | RB − SDE+TH | +5.781 [+4.932, +6.660] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − RB-binary | -1.475 [-2.412, -0.527] (n=40) | 0.0049 | 0.0099 |
| over-limit % late, quiet | RB − Trust-based | +3.076 [+2.227, +3.945] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − TBSD-GA+TH | +6.074 [+5.371, +6.758] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − Hybrid | +0.000 [-2.188, +2.188] (n=40) | 1.0000 | 1.0000 |
| over-limit % at returns | RB − SDE+TH | +5.312 [+2.812, +7.812] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − RB-binary | -0.312 [-2.500, +1.875] (n=40) | 0.8941 | 1.0000 |
| over-limit % at returns | RB − Trust-based | +8.594 [+6.562, +10.625] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − TBSD-GA+TH | +4.688 [+2.500, +6.875] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Hybrid | -3.800 [-5.350, -2.375] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − SDE+TH | +8.350 [+7.350, +9.350] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − RB-binary | -3.500 [-5.025, -2.000] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Trust-based | +7.300 [+6.050, +8.575] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − TBSD-GA+TH | +9.175 [+8.225, +10.075] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − Hybrid | -1.363 [-2.100, -0.650] (n=40) | <0.001 | 0.0015 |
| recovery time (decisions) | RB − SDE+TH | +1.200 [+0.650, +1.738] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − RB-binary | -1.288 [-2.212, -0.425] (n=40) | 0.0194 | 0.0194 |
| recovery time (decisions) | RB − Trust-based | +2.438 [+2.025, +2.850] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − TBSD-GA+TH | +1.100 [+0.675, +1.550] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − Hybrid | -0.000 [-0.004, +0.004] (n=40) | 0.5448 | 0.9359 |
| throughput (raw, late) | RB − SDE+TH | +0.025 [+0.022, +0.027] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.001 [-0.002, +0.005] (n=40) | 0.4680 | 0.9359 |
| throughput (raw, late) | RB − Trust-based | -0.014 [-0.016, -0.012] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − TBSD-GA+TH | -0.014 [-0.016, -0.012] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Hybrid | +14.658 [+14.414, +14.902] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -59.859 [-60.150, -59.579] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +14.562 [+14.252, +14.868] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Trust-based | -59.509 [-59.773, -59.258] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − TBSD-GA+TH | -58.914 [-59.212, -58.627] (n=40) | <0.001 | <0.001 |

## P2_startON | seeds 400-439 (40 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary | Trust-based | TBSD-GA+TH |
|---|---|---|---|---|---|---|
| over-limit % (1-11) | 3.92 | 8.21 | 2.61 | 7.73 | 3.84 | 2.56 |
| over-limit % (13-end) | 4.14 | 8.57 | 2.68 | 8.02 | 3.56 | 2.48 |
| over-limit % late, colluding | 3.71 | 8.09 | 2.30 | 7.50 | 1.93 | 2.15 |
| over-limit % late, quiet | 4.57 | 9.06 | 3.05 | 8.54 | 5.20 | 2.81 |
| over-limit % at returns | 5.37 | 10.06 | 2.70 | 9.86 | 3.61 | 2.76 |
| longest breach streak | 5.45 | 11.03 | 2.48 | 9.25 | 2.65 | 2.25 |
| recovery time (decisions) | 0.00 (censored 180/440) | 0.00 (censored 301/440) | 0.00 (censored 139/440) | 0.00 (censored 281/440) | 0.00 (censored 132/440) | 0.00 (censored 138/440) |
| throughput (raw, late) | 0.265 | 0.251 | 0.219 | 0.256 | 0.260 | 0.257 |
| moved % per decision (late) | 27.88 | 12.63 | 87.39 | 12.77 | 86.80 | 87.01 |
| runs with breach (late) | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -4.290 [-6.108, -2.528] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − SDE+TH | +1.307 [+0.142, +2.557] (n=40) | 0.0778 | 0.1556 |
| over-limit % (1-11) | RB − RB-binary | -3.807 [-5.710, -1.960] (n=40) | <0.001 | 0.0014 |
| over-limit % (1-11) | RB − Trust-based | +0.085 [-1.080, +1.250] (n=40) | 0.9398 | 0.9398 |
| over-limit % (1-11) | RB − TBSD-GA+TH | +1.364 [+0.199, +2.614] (n=40) | 0.0412 | 0.1235 |
| over-limit % (13-end) | RB − Hybrid | -4.434 [-5.869, -3.066] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − SDE+TH | +1.465 [+0.635, +2.334] (n=40) | 0.0049 | 0.0099 |
| over-limit % (13-end) | RB − RB-binary | -3.877 [-5.117, -2.627] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Trust-based | +0.576 [-0.215, +1.377] (n=40) | 0.2477 | 0.2477 |
| over-limit % (13-end) | RB − TBSD-GA+TH | +1.660 [+0.869, +2.471] (n=40) | <0.001 | 0.0012 |
| over-limit % late, colluding | RB − Hybrid | -4.375 [-5.820, -2.988] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − SDE+TH | +1.406 [+0.586, +2.246] (n=40) | 0.0027 | 0.0027 |
| over-limit % late, colluding | RB − RB-binary | -3.789 [-5.195, -2.422] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Trust-based | +1.777 [+0.918, +2.676] (n=40) | <0.001 | 0.0016 |
| over-limit % late, colluding | RB − TBSD-GA+TH | +1.562 [+0.742, +2.402] (n=40) | <0.001 | 0.0018 |
| over-limit % late, quiet | RB − Hybrid | -4.492 [-6.016, -3.027] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − SDE+TH | +1.523 [+0.488, +2.598] (n=40) | 0.0177 | 0.0354 |
| over-limit % late, quiet | RB − RB-binary | -3.965 [-5.234, -2.695] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Trust-based | -0.625 [-1.602, +0.312] (n=40) | 0.2552 | 0.2552 |
| over-limit % late, quiet | RB − TBSD-GA+TH | +1.758 [+0.800, +2.734] (n=40) | 0.0022 | 0.0066 |
| over-limit % at returns | RB − Hybrid | -4.688 [-6.080, -3.295] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − SDE+TH | +2.670 [+1.733, +3.608] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − RB-binary | -4.489 [-5.881, -3.096] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − Trust-based | +1.761 [+0.739, +2.812] (n=40) | 0.0026 | 0.0026 |
| over-limit % at returns | RB − TBSD-GA+TH | +2.614 [+1.648, +3.608] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Hybrid | -5.575 [-7.925, -3.475] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − SDE+TH | +2.975 [+2.150, +3.850] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − RB-binary | -3.800 [-5.875, -1.950] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Trust-based | +2.800 [+2.050, +3.575] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − TBSD-GA+TH | +3.200 [+2.300, +4.100] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − Hybrid | +0.000 [+0.000, +0.000] (n=40) | 1.0000 | 1.0000 |
| recovery time (decisions) | RB − SDE+TH | +0.000 [+0.000, +0.000] (n=40) | 1.0000 | 1.0000 |
| recovery time (decisions) | RB − RB-binary | +0.000 [+0.000, +0.000] (n=38) | 1.0000 | 1.0000 |
| recovery time (decisions) | RB − Trust-based | +0.000 [+0.000, +0.000] (n=40) | 1.0000 | 1.0000 |
| recovery time (decisions) | RB − TBSD-GA+TH | +0.000 [+0.000, +0.000] (n=40) | 1.0000 | 1.0000 |
| throughput (raw, late) | RB − Hybrid | +0.014 [+0.007, +0.022] (n=40) | 0.0020 | 0.0059 |
| throughput (raw, late) | RB − SDE+TH | +0.047 [+0.042, +0.051] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.009 [+0.002, +0.016] (n=40) | 0.0250 | 0.0499 |
| throughput (raw, late) | RB − Trust-based | +0.005 [+0.000, +0.009] (n=40) | 0.0725 | 0.0725 |
| throughput (raw, late) | RB − TBSD-GA+TH | +0.008 [+0.004, +0.012] (n=40) | 0.0012 | 0.0047 |
| moved % per decision (late) | RB − Hybrid | +15.255 [+14.709, +15.789] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -59.510 [-60.051, -58.973] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +15.117 [+14.544, +15.697] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Trust-based | -58.922 [-59.417, -58.420] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − TBSD-GA+TH | -59.129 [-59.641, -58.603] (n=40) | <0.001 | <0.001 |

## P4_startON | seeds 400-439 (40 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary | Trust-based | TBSD-GA+TH |
|---|---|---|---|---|---|---|
| over-limit % (1-11) | 3.15 | 7.70 | 2.33 | 7.84 | 4.97 | 2.41 |
| over-limit % (13-end) | 4.31 | 9.55 | 2.22 | 8.92 | 4.64 | 2.30 |
| over-limit % late, colluding | 4.86 | 11.00 | 2.68 | 10.39 | 2.30 | 2.79 |
| over-limit % late, quiet | 3.75 | 8.11 | 1.76 | 7.44 | 6.97 | 1.82 |
| over-limit % at returns | 5.56 | 12.06 | 2.69 | 11.31 | 7.00 | 3.19 |
| longest breach streak | 4.92 | 11.20 | 2.00 | 10.30 | 3.45 | 2.08 |
| recovery time (decisions) | 0.71 (censored 42/200) | 1.02 (censored 110/200) | 0.45 (censored 27/200) | 1.10 (censored 114/200) | 0.73 (censored 4/200) | 0.72 (censored 24/200) |
| throughput (raw, late) | 0.265 | 0.248 | 0.220 | 0.252 | 0.254 | 0.258 |
| moved % per decision (late) | 27.05 | 13.03 | 87.60 | 12.98 | 86.95 | 86.96 |
| runs with breach (late) | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 39/40 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -4.545 [-5.966, -3.210] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − SDE+TH | +0.824 [+0.057, +1.562] (n=40) | 0.0463 | 0.0926 |
| over-limit % (1-11) | RB − RB-binary | -4.688 [-6.250, -3.239] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − Trust-based | -1.818 [-2.784, -0.795] (n=40) | 0.0019 | 0.0057 |
| over-limit % (1-11) | RB − TBSD-GA+TH | +0.739 [-0.142, +1.676] (n=40) | 0.1940 | 0.1940 |
| over-limit % (13-end) | RB − Hybrid | -5.244 [-6.660, -3.877] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − SDE+TH | +2.090 [+1.328, +2.881] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − RB-binary | -4.609 [-5.879, -3.320] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Trust-based | -0.332 [-1.143, +0.537] (n=40) | 0.3779 | 0.3779 |
| over-limit % (13-end) | RB − TBSD-GA+TH | +2.002 [+1.270, +2.783] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Hybrid | -6.133 [-7.754, -4.609] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − SDE+TH | +2.188 [+1.191, +3.223] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − RB-binary | -5.527 [-6.953, -4.102] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Trust-based | +2.559 [+1.602, +3.594] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − TBSD-GA+TH | +2.070 [+1.055, +3.125] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Hybrid | -4.355 [-5.762, -2.930] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − SDE+TH | +1.992 [+1.191, +2.812] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − RB-binary | -3.691 [-5.039, -2.304] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Trust-based | -3.223 [-4.160, -2.266] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − TBSD-GA+TH | +1.934 [+1.191, +2.695] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − Hybrid | -6.500 [-8.688, -4.375] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − SDE+TH | +2.875 [+1.500, +4.375] (n=40) | <0.001 | 0.0013 |
| over-limit % at returns | RB − RB-binary | -5.750 [-7.562, -3.875] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − Trust-based | -1.438 [-3.062, +0.250] (n=40) | 0.1077 | 0.1077 |
| over-limit % at returns | RB − TBSD-GA+TH | +2.375 [+0.875, +3.875] (n=40) | 0.0058 | 0.0116 |
| longest breach streak | RB − Hybrid | -6.275 [-8.125, -4.600] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − SDE+TH | +2.925 [+2.175, +3.700] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − RB-binary | -5.375 [-6.625, -4.150] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Trust-based | +1.475 [+0.825, +2.175] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − TBSD-GA+TH | +2.850 [+2.150, +3.575] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − Hybrid | -0.312 [-0.526, -0.097] (n=38) | 0.0070 | 0.0281 |
| recovery time (decisions) | RB − SDE+TH | +0.264 [+0.073, +0.456] (n=40) | 0.0150 | 0.0449 |
| recovery time (decisions) | RB − RB-binary | -0.405 [-0.630, -0.170] (n=35) | 0.0027 | 0.0134 |
| recovery time (decisions) | RB − Trust-based | -0.022 [-0.191, +0.167] (n=40) | 0.4037 | 0.8074 |
| recovery time (decisions) | RB − TBSD-GA+TH | -0.012 [-0.179, +0.164] (n=40) | 0.6945 | 0.8074 |
| throughput (raw, late) | RB − Hybrid | +0.017 [+0.010, +0.025] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − SDE+TH | +0.045 [+0.041, +0.049] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.013 [+0.006, +0.020] (n=40) | <0.001 | 0.0015 |
| throughput (raw, late) | RB − Trust-based | +0.010 [+0.006, +0.014] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − TBSD-GA+TH | +0.006 [+0.002, +0.010] (n=40) | 0.0044 | 0.0044 |
| moved % per decision (late) | RB − Hybrid | +14.020 [+13.420, +14.605] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -60.557 [-61.144, -59.984] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +14.070 [+13.482, +14.663] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Trust-based | -59.901 [-60.484, -59.341] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − TBSD-GA+TH | -59.914 [-60.487, -59.362] (n=40) | <0.001 | <0.001 |

## Q_p8_spamstops | seeds 400-439 (40 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary | Trust-based | TBSD-GA+TH |
|---|---|---|---|---|---|---|
| over-limit % (1-11) | 2.87 | 4.60 | 2.78 | 4.69 | 5.88 | 2.27 |
| over-limit % (13-end) | 5.51 | 8.45 | 4.06 | 8.13 | 5.72 | 4.23 |
| over-limit % late, colluding | 4.77 | 8.71 | 3.63 | 7.75 | 1.88 | 3.36 |
| over-limit % late, quiet | 6.25 | 8.18 | 4.49 | 8.52 | 9.57 | 5.10 |
| over-limit % at returns | 14.06 | 12.66 | 12.81 | 12.50 | 10.94 | 11.41 |
| longest breach streak | 5.47 | 10.20 | 4.45 | 9.50 | 5.83 | 4.22 |
| recovery time (decisions) | 2.46 (censored 0/80) | 3.51 (censored 15/80) | 2.15 (censored 0/80) | 3.48 (censored 8/80) | 1.12 (censored 0/80) | 2.01 (censored 0/80) |
| throughput (raw, late) | 0.284 | 0.279 | 0.229 | 0.280 | 0.271 | 0.276 |
| moved % per decision (late) | 28.32 | 13.46 | 87.56 | 13.56 | 87.00 | 86.90 |
| runs with breach (late) | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -1.733 [-2.869, -0.653] (n=40) | 0.0039 | 0.0154 |
| over-limit % (1-11) | RB − SDE+TH | +0.085 [-0.682, +0.824] (n=40) | 0.8333 | 0.8333 |
| over-limit % (1-11) | RB − RB-binary | -1.818 [-3.040, -0.653] (n=40) | 0.0071 | 0.0213 |
| over-limit % (1-11) | RB − Trust-based | -3.011 [-3.778, -2.188] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − TBSD-GA+TH | +0.597 [-0.001, +1.193] (n=40) | 0.0553 | 0.1106 |
| over-limit % (13-end) | RB − Hybrid | -2.939 [-3.994, -1.943] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − SDE+TH | +1.445 [+0.889, +1.973] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − RB-binary | -2.627 [-3.564, -1.729] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Trust-based | -0.215 [-0.850, +0.459] (n=40) | 0.5101 | 0.5101 |
| over-limit % (13-end) | RB − TBSD-GA+TH | +1.279 [+0.703, +1.855] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Hybrid | -3.945 [-5.098, -2.891] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − SDE+TH | +1.133 [+0.469, +1.797] (n=40) | 0.0017 | 0.0017 |
| over-limit % late, colluding | RB − RB-binary | -2.988 [-3.848, -2.109] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Trust-based | +2.891 [+2.168, +3.652] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − TBSD-GA+TH | +1.406 [+0.703, +2.129] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Hybrid | -1.934 [-3.203, -0.703] (n=40) | 0.0095 | 0.0190 |
| over-limit % late, quiet | RB − SDE+TH | +1.758 [+0.957, +2.559] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − RB-binary | -2.266 [-3.770, -0.840] (n=40) | 0.0052 | 0.0155 |
| over-limit % late, quiet | RB − Trust-based | -3.320 [-4.258, -2.324] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − TBSD-GA+TH | +1.152 [+0.352, +1.992] (n=40) | 0.0235 | 0.0235 |
| over-limit % at returns | RB − Hybrid | +1.406 [-0.469, +3.281] (n=40) | 0.1287 | 0.2970 |
| over-limit % at returns | RB − SDE+TH | +1.250 [-1.250, +3.906] (n=40) | 0.4453 | 0.4453 |
| over-limit % at returns | RB − RB-binary | +1.562 [-0.312, +3.438] (n=40) | 0.0990 | 0.2970 |
| over-limit % at returns | RB − Trust-based | +3.125 [+0.312, +6.094] (n=40) | 0.0622 | 0.2487 |
| over-limit % at returns | RB − TBSD-GA+TH | +2.656 [+0.625, +4.844] (n=40) | 0.0171 | 0.0857 |
| longest breach streak | RB − Hybrid | -4.725 [-6.075, -3.450] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − SDE+TH | +1.025 [+0.250, +1.775] (n=40) | 0.0147 | 0.0295 |
| longest breach streak | RB − RB-binary | -4.025 [-5.450, -2.750] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Trust-based | -0.350 [-1.025, +0.350] (n=40) | 0.2900 | 0.2900 |
| longest breach streak | RB − TBSD-GA+TH | +1.250 [+0.600, +1.900] (n=40) | <0.001 | 0.0023 |
| recovery time (decisions) | RB − Hybrid | -1.068 [-1.527, -0.608] (n=37) | <0.001 | <0.001 |
| recovery time (decisions) | RB − SDE+TH | +0.312 [-0.013, +0.637] (n=40) | 0.0623 | 0.1246 |
| recovery time (decisions) | RB − RB-binary | -1.012 [-1.462, -0.537] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − Trust-based | +1.337 [+0.988, +1.700] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − TBSD-GA+TH | +0.450 [+0.025, +0.888] (n=40) | 0.0803 | 0.1246 |
| throughput (raw, late) | RB − Hybrid | +0.005 [-0.000, +0.011] (n=40) | 0.0972 | 0.1945 |
| throughput (raw, late) | RB − SDE+TH | +0.055 [+0.052, +0.059] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.004 [-0.001, +0.010] (n=40) | 0.2424 | 0.2424 |
| throughput (raw, late) | RB − Trust-based | +0.013 [+0.010, +0.017] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − TBSD-GA+TH | +0.009 [+0.006, +0.012] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Hybrid | +14.863 [+14.324, +15.416] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -59.237 [-59.720, -58.721] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +14.759 [+14.265, +15.251] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Trust-based | -58.683 [-59.182, -58.180] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − TBSD-GA+TH | -58.575 [-59.065, -58.057] (n=40) | <0.001 | <0.001 |

## S_p8_startOFF | seeds 400-439 (40 seeds)

| metric | RB | Hybrid | SDE+TH | RB-binary | Trust-based | TBSD-GA+TH |
|---|---|---|---|---|---|---|
| over-limit % (1-11) | 12.44 | 14.40 | 7.59 | 13.61 | 5.71 | 7.84 |
| over-limit % (13-end) | 8.27 | 11.17 | 4.23 | 11.66 | 5.70 | 4.08 |
| over-limit % late, colluding | 6.56 | 9.45 | 3.61 | 9.32 | 1.58 | 3.34 |
| over-limit % late, quiet | 9.98 | 12.89 | 4.84 | 14.00 | 9.82 | 4.82 |
| over-limit % at returns | 17.92 | 18.75 | 12.19 | 18.54 | 8.54 | 10.73 |
| longest breach streak | 9.43 | 14.28 | 5.20 | 16.55 | 5.30 | 5.15 |
| recovery time (decisions) | 3.11 (censored 9/120) | 3.95 (censored 31/120) | 2.14 (censored 0/120) | 3.87 (censored 36/120) | 0.93 (censored 0/120) | 2.08 (censored 0/120) |
| throughput (raw, late) | 0.240 | 0.233 | 0.212 | 0.227 | 0.249 | 0.250 |
| moved % per decision (late) | 28.00 | 13.27 | 87.43 | 13.53 | 87.05 | 86.69 |
| runs with breach (late) | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 |

Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):

| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |
|---|---|---|---|---|
| over-limit % (1-11) | RB − Hybrid | -1.960 [-3.295, -0.625] (n=40) | 0.0081 | 0.0161 |
| over-limit % (1-11) | RB − SDE+TH | +4.858 [+3.693, +6.080] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − RB-binary | -1.165 [-2.415, +0.114] (n=40) | 0.0655 | 0.0655 |
| over-limit % (1-11) | RB − Trust-based | +6.733 [+5.426, +8.068] (n=40) | <0.001 | <0.001 |
| over-limit % (1-11) | RB − TBSD-GA+TH | +4.602 [+3.438, +5.767] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Hybrid | -2.900 [-3.916, -1.924] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − SDE+TH | +4.043 [+3.281, +4.746] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − RB-binary | -3.389 [-4.492, -2.314] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − Trust-based | +2.568 [+1.982, +3.154] (n=40) | <0.001 | <0.001 |
| over-limit % (13-end) | RB − TBSD-GA+TH | +4.189 [+3.613, +4.756] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Hybrid | -2.891 [-4.102, -1.758] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − SDE+TH | +2.949 [+2.168, +3.711] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − RB-binary | -2.754 [-3.926, -1.602] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − Trust-based | +4.980 [+4.277, +5.684] (n=40) | <0.001 | <0.001 |
| over-limit % late, colluding | RB − TBSD-GA+TH | +3.223 [+2.520, +3.945] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Hybrid | -2.910 [-4.316, -1.484] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − SDE+TH | +5.137 [+3.984, +6.270] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − RB-binary | -4.023 [-5.586, -2.480] (n=40) | <0.001 | <0.001 |
| over-limit % late, quiet | RB − Trust-based | +0.156 [-0.840, +1.172] (n=40) | 0.7793 | 0.7793 |
| over-limit % late, quiet | RB − TBSD-GA+TH | +5.156 [+4.180, +6.113] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − Hybrid | -0.833 [-2.917, +1.250] (n=40) | 0.4662 | 0.9324 |
| over-limit % at returns | RB − SDE+TH | +5.729 [+3.438, +8.021] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − RB-binary | -0.625 [-2.188, +0.938] (n=40) | 0.5016 | 0.9324 |
| over-limit % at returns | RB − Trust-based | +9.375 [+7.188, +11.458] (n=40) | <0.001 | <0.001 |
| over-limit % at returns | RB − TBSD-GA+TH | +7.188 [+4.896, +9.271] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Hybrid | -4.850 [-6.850, -2.900] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − SDE+TH | +4.225 [+3.275, +5.300] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − RB-binary | -7.125 [-10.725, -3.925] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − Trust-based | +4.125 [+3.225, +5.150] (n=40) | <0.001 | <0.001 |
| longest breach streak | RB − TBSD-GA+TH | +4.275 [+3.375, +5.300] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − Hybrid | -0.833 [-1.262, -0.383] (n=40) | <0.001 | 0.0011 |
| recovery time (decisions) | RB − SDE+TH | +0.971 [+0.600, +1.337] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − RB-binary | -0.759 [-1.145, -0.377] (n=38) | <0.001 | 0.0011 |
| recovery time (decisions) | RB − Trust-based | +2.179 [+1.854, +2.500] (n=40) | <0.001 | <0.001 |
| recovery time (decisions) | RB − TBSD-GA+TH | +1.029 [+0.604, +1.442] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − Hybrid | +0.006 [+0.001, +0.012] (n=40) | 0.0584 | 0.0584 |
| throughput (raw, late) | RB − SDE+TH | +0.027 [+0.024, +0.031] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − RB-binary | +0.013 [+0.005, +0.021] (n=40) | 0.0049 | 0.0097 |
| throughput (raw, late) | RB − Trust-based | -0.009 [-0.012, -0.006] (n=40) | <0.001 | <0.001 |
| throughput (raw, late) | RB − TBSD-GA+TH | -0.010 [-0.013, -0.007] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Hybrid | +14.728 [+14.266, +15.197] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − SDE+TH | -59.432 [-59.913, -58.964] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − RB-binary | +14.467 [+13.965, +14.962] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − Trust-based | -59.057 [-59.505, -58.605] (n=40) | <0.001 | <0.001 |
| moved % per decision (late) | RB − TBSD-GA+TH | -58.695 [-59.197, -58.191] (n=40) | <0.001 | <0.001 |

