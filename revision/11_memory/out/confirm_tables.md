# Adaptive trust memory (CONFIRMATORY, seeds 1100-1139)

Records: 1360 ok, 0 failed. Unit = seed. Late window = decisions 13..end; early = 1-11; decision 0 excluded.

## B_p8

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 8.36 | 5.34 | 0.2398 | 27.62 | 5.23 | 5.75 | 2.84 (3/80) | 6.49 | 1.15 |
| RB | fixed | 40 | 4.60 | 3.01 | 0.2637 | 25.34 | 5.29 | 2.47 | 1.71 (0/80) | 6.62 | 2.83 |
| RB | adaptive | 40 | 7.91 | 5.54 | 0.2422 | 27.79 | 4.97 | 5.73 | 2.89 (5/80) | 6.51 | 0.62 |
| Hybrid | orig | 40 | 11.78 | 7.53 | 0.2247 | 13.73 | 11.42 | 5.79 | 3.68 (18/80) | 7.10 | 8.15 |
| Hybrid | adaptive | 40 | 11.09 | 7.53 | 0.2279 | 13.74 | 11.28 | 5.69 | 3.47 (20/80) | 7.04 | 8.00 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.45 [-1.27, +0.38] (n=40) | 0.318 | 0.318 |
| RB | adaptive − orig | over-limit % (1-11) | +0.20 [-0.11, +0.51] (n=40) | 0.236 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +1.37 [-1.00, +3.83] (n=40) | 0.476 | 1.000 |
| RB | adaptive − orig | moved % | +0.17 [-0.41, +0.73] (n=40) | 0.339 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.26 [-1.35, +0.74] (n=40) | 0.960 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.02 [-0.46, +0.43] (n=40) | 0.839 | 1.000 |
| RB | adaptive − orig | recovery after return (decisions) | +0.05 [-0.31, +0.44] (n=40) | 0.968 | 1.000 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | +0.03 [-0.07, +0.13] (n=40) | 0.725 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | -0.53 [-1.32, +0.20] (n=40) | 0.203 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -3.76 [-4.93, -2.55] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | over-limit % (1-11) | -2.33 [-3.47, -1.08] (n=40) | <0.001 | 0.015 |
| RB | fixed − orig | throughput change % vs original | +10.47 [+7.26, +13.63] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | moved % | -2.28 [-2.81, -1.76] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +0.06 [-1.11, +1.24] (n=40) | 0.971 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -3.27 [-3.66, -2.91] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | recovery after return (decisions) | -1.12 [-1.66, -0.57] (n=40) | <0.001 | 0.005 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.13 [-0.01, +0.29] (n=40) | 0.166 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +1.68 [+0.40, +3.08] (n=40) | 0.031 | 0.672 |
| RB | adaptive − fixed | over-limit % (13-end) | +3.31 [+2.17, +4.43] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | over-limit % (1-11) | +2.53 [+1.31, +3.66] (n=40) | <0.001 | 0.010 |
| RB | adaptive − fixed | throughput change % vs original | -7.80 [-10.10, -5.45] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | moved % | +2.45 [+1.85, +3.07] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.32 [-1.38, +0.71] (n=40) | 0.780 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +3.26 [+2.92, +3.60] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | recovery after return (decisions) | +1.18 [+0.61, +1.71] (n=40) | <0.001 | 0.005 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.11 [-0.25, +0.02] (n=40) | 0.283 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -2.20 [-3.58, -0.93] (n=40) | 0.003 | 0.087 |
| Hybrid | adaptive − orig | over-limit % (13-end) | -0.68 [-1.38, +0.04] (n=40) | 0.045 | 0.582 |
| Hybrid | adaptive − orig | over-limit % (1-11) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | throughput change % vs original | +1.53 [-0.78, +3.84] (n=40) | 0.142 | 1.000 |
| Hybrid | adaptive − orig | moved % | +0.01 [-0.22, +0.25] (n=40) | 0.666 | 1.000 |
| Hybrid | adaptive − orig | false-suspect rate % (honest obs.) | -0.14 [-1.34, +1.09] (n=40) | 0.850 | 1.000 |
| Hybrid | adaptive − orig | missed attackers / decision | -0.10 [-0.62, +0.46] (n=40) | 0.174 | 1.000 |
| Hybrid | adaptive − orig | recovery after return (decisions) | -0.27 [-0.61, +0.07] (n=35) | 0.065 | 0.713 |
| Hybrid | adaptive − orig | honest false-suspicion spell (decisions) | -0.06 [-0.18, +0.05] (n=40) | 0.411 | 1.000 |
| Hybrid | adaptive − orig | infeasible decisions / run | -0.15 [-1.90, +1.57] (n=40) | 0.858 | 1.000 |

## P2

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 4.80 | 3.69 | 0.2617 | 27.54 | 3.50 | 3.65 | 0.00 (182/440) | 6.16 | 0.72 |
| RB | fixed | 40 | 1.73 | 3.07 | 0.2790 | 24.47 | 3.39 | 1.54 | 0.00 (77/440) | 6.25 | 1.65 |
| RB | adaptive | 40 | 4.26 | 3.78 | 0.2648 | 26.70 | 3.40 | 3.72 | 0.00 (165/440) | 6.20 | 0.55 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.55 [-1.61, +0.43] (n=40) | 0.689 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | +0.09 [-0.34, +0.54] (n=40) | 0.747 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +1.46 [-0.58, +3.72] (n=40) | 0.563 | 1.000 |
| RB | adaptive − orig | moved % | -0.84 [-1.50, -0.18] (n=40) | 0.016 | 0.163 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.10 [-0.86, +0.71] (n=40) | 0.424 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | +0.07 [-0.32, +0.45] (n=40) | 0.692 | 1.000 |
| RB | adaptive − orig | recovery after return (decisions) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | +0.04 [-0.02, +0.11] (n=40) | 0.576 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | -0.17 [-0.93, +0.68] (n=40) | 0.398 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -3.08 [-4.10, -2.07] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | over-limit % (1-11) | -0.63 [-1.70, +0.45] (n=40) | 0.189 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +6.97 [+4.84, +9.22] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | moved % | -3.06 [-3.88, -2.25] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | -0.10 [-0.81, +0.66] (n=40) | 0.683 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -2.11 [-2.49, -1.75] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | recovery after return (decisions) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.09 [+0.02, +0.17] (n=40) | 0.042 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +0.93 [-0.03, +1.85] (n=40) | 0.057 | 1.000 |
| RB | adaptive − fixed | over-limit % (13-end) | +2.53 [+1.56, +3.45] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.71 [-0.34, +1.76] (n=40) | 0.089 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | -4.99 [-6.72, -3.13] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | moved % | +2.22 [+1.40, +3.06] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | +0.00 [-0.84, +0.85] (n=40) | 0.976 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +2.18 [+1.82, +2.55] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | recovery after return (decisions) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.05 [-0.14, +0.04] (n=40) | 0.287 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -1.10 [-2.00, -0.10] (n=40) | 0.005 | 0.117 |

## P4

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 4.66 | 3.75 | 0.2624 | 27.10 | 3.95 | 3.32 | 0.65 (58/200) | 6.32 | 0.28 |
| RB | fixed | 40 | 2.17 | 2.64 | 0.2763 | 24.49 | 4.57 | 0.96 | 0.23 (19/200) | 6.37 | 2.92 |
| RB | adaptive | 40 | 2.90 | 3.78 | 0.2719 | 27.30 | 3.72 | 2.70 | 0.51 (34/200) | 6.28 | 0.40 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -1.76 [-2.65, -0.87] (n=40) | <0.001 | 0.009 |
| RB | adaptive − orig | over-limit % (1-11) | +0.03 [-0.11, +0.17] (n=40) | 1.000 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +3.84 [+2.05, +5.62] (n=40) | <0.001 | 0.003 |
| RB | adaptive − orig | moved % | +0.21 [-0.54, +0.96] (n=40) | 0.625 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.23 [-0.86, +0.37] (n=40) | 0.649 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.62 [-0.92, -0.32] (n=40) | <0.001 | 0.005 |
| RB | adaptive − orig | recovery after return (decisions) | -0.14 [-0.33, +0.06] (n=40) | 0.134 | 1.000 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | -0.04 [-0.11, +0.03] (n=40) | 0.612 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | +0.12 [-0.15, +0.47] (n=40) | 0.656 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -2.49 [-3.50, -1.41] (n=40) | <0.001 | 0.002 |
| RB | fixed − orig | over-limit % (1-11) | -1.11 [-1.96, -0.28] (n=40) | 0.013 | 0.342 |
| RB | fixed − orig | throughput change % vs original | +5.51 [+3.08, +7.78] (n=40) | <0.001 | 0.001 |
| RB | fixed − orig | moved % | -2.60 [-3.49, -1.74] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +0.62 [-0.24, +1.56] (n=40) | 0.625 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -2.36 [-2.63, -2.09] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | recovery after return (decisions) | -0.41 [-0.58, -0.25] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.05 [-0.06, +0.17] (n=40) | 0.547 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +2.65 [+1.40, +4.03] (n=40) | <0.001 | 0.004 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.73 [-0.40, +1.79] (n=40) | 0.089 | 1.000 |
| RB | adaptive − fixed | over-limit % (1-11) | +1.14 [+0.34, +1.96] (n=40) | 0.010 | 0.272 |
| RB | adaptive − fixed | throughput change % vs original | -1.19 [-3.47, +1.29] (n=40) | 0.106 | 1.000 |
| RB | adaptive − fixed | moved % | +2.81 [+2.03, +3.60] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.86 [-1.81, +0.05] (n=40) | 0.186 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +1.74 [+1.49, +1.99] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | recovery after return (decisions) | +0.28 [+0.13, +0.42] (n=40) | 0.001 | 0.016 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.09 [-0.19, -0.01] (n=40) | 0.139 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -2.52 [-3.95, -1.25] (n=40) | <0.001 | 0.012 |

## P16

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 9.65 | 0.54 | 0.2310 | 27.47 | 4.25 | 8.05 | 3.36 (0/80) | 6.57 | 0.45 |
| RB | fixed | 40 | 7.78 | 0.40 | 0.2468 | 24.36 | 5.30 | 5.34 | 2.46 (0/80) | 6.82 | 2.45 |
| RB | adaptive | 40 | 9.72 | 0.48 | 0.2301 | 27.19 | 4.15 | 8.23 | 4.09 (0/80) | 6.47 | 0.40 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | +0.07 [-0.52, +0.64] (n=40) | 0.817 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | -0.06 [-0.17, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | -0.35 [-1.46, +0.76] (n=40) | 0.695 | 1.000 |
| RB | adaptive − orig | moved % | -0.28 [-0.77, +0.22] (n=40) | 0.203 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.10 [-0.52, +0.31] (n=40) | 0.817 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | +0.18 [-0.04, +0.40] (n=40) | 0.107 | 0.750 |
| RB | adaptive − orig | recovery after return (decisions) | +0.72 [+0.14, +1.34] (n=40) | 0.034 | 0.407 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | -0.10 [-0.18, -0.02] (n=40) | 0.012 | 0.346 |
| RB | adaptive − orig | infeasible decisions / run | -0.05 [-0.80, +0.47] (n=40) | 0.430 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -1.87 [-2.56, -1.17] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | over-limit % (1-11) | -0.14 [-0.37, +0.06] (n=40) | 0.375 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +6.89 [+5.39, +8.34] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | moved % | -3.11 [-3.64, -2.56] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +1.06 [+0.31, +1.85] (n=40) | 0.031 | 0.890 |
| RB | fixed − orig | missed attackers / decision | -2.70 [-2.97, -2.40] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | recovery after return (decisions) | -0.90 [-1.41, -0.38] (n=40) | 0.001 | 0.016 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.25 [+0.13, +0.38] (n=40) | <0.001 | 0.016 |
| RB | fixed − orig | infeasible decisions / run | +2.00 [+0.45, +3.80] (n=40) | 0.003 | 0.087 |
| RB | adaptive − fixed | over-limit % (13-end) | +1.94 [+1.22, +2.66] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.09 [-0.11, +0.28] (n=40) | 0.625 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | -6.62 [-8.05, -5.16] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | moved % | +2.83 [+2.32, +3.33] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -1.15 [-1.96, -0.36] (n=40) | 0.013 | 0.416 |
| RB | adaptive − fixed | missed attackers / decision | +2.88 [+2.62, +3.13] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | recovery after return (decisions) | +1.62 [+1.07, +2.19] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.35 [-0.49, -0.21] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | infeasible decisions / run | -2.05 [-3.75, -0.65] (n=40) | 0.011 | 0.267 |

## Q_p8_nospam_quiet

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 5.01 | 3.66 | 0.2882 | 27.82 | 4.66 | 5.74 | 2.27 (0/80) | 6.44 | 0.75 |
| RB | fixed | 40 | 3.07 | 1.56 | 0.2979 | 25.21 | 5.19 | 2.75 | 1.18 (1/80) | 6.56 | 2.12 |
| RB | adaptive | 40 | 4.86 | 3.55 | 0.2885 | 27.18 | 4.67 | 5.24 | 2.14 (0/80) | 6.38 | 0.62 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.15 [-0.88, +0.55] (n=40) | 0.843 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | -0.11 [-0.45, +0.23] (n=40) | 0.494 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +0.19 [-1.21, +1.64] (n=40) | 0.921 | 1.000 |
| RB | adaptive − orig | moved % | -0.64 [-1.17, -0.11] (n=40) | 0.042 | 0.376 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | +0.01 [-0.66, +0.70] (n=40) | 0.808 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.50 [-0.72, -0.28] (n=40) | <0.001 | 0.001 |
| RB | adaptive − orig | recovery after return (decisions) | -0.14 [-0.47, +0.19] (n=40) | 0.532 | 1.000 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | -0.06 [-0.17, +0.03] (n=40) | 0.501 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | -0.12 [-0.75, +0.42] (n=40) | 0.794 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -1.94 [-2.73, -1.15] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | over-limit % (1-11) | -2.10 [-2.98, -1.19] (n=40) | <0.001 | 0.003 |
| RB | fixed − orig | throughput change % vs original | +3.47 [+1.87, +5.10] (n=40) | <0.001 | 0.004 |
| RB | fixed − orig | moved % | -2.61 [-3.26, -1.94] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +0.53 [-0.12, +1.22] (n=40) | 0.263 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -3.00 [-3.19, -2.80] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | recovery after return (decisions) | -1.10 [-1.51, -0.68] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.12 [-0.00, +0.26] (n=40) | 0.139 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +1.38 [+0.35, +2.52] (n=40) | 0.040 | 0.808 |
| RB | adaptive − fixed | over-limit % (13-end) | +1.80 [+1.03, +2.58] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | over-limit % (1-11) | +1.99 [+1.11, +2.84] (n=40) | <0.001 | 0.004 |
| RB | adaptive − fixed | throughput change % vs original | -3.05 [-4.45, -1.61] (n=40) | <0.001 | 0.002 |
| RB | adaptive − fixed | moved % | +1.97 [+1.19, +2.73] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.52 [-1.30, +0.25] (n=40) | 0.252 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +2.50 [+2.25, +2.74] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | recovery after return (decisions) | +0.96 [+0.57, +1.35] (n=40) | <0.001 | 0.001 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.19 [-0.32, -0.06] (n=40) | 0.028 | 0.752 |
| RB | adaptive − fixed | infeasible decisions / run | -1.50 [-2.65, -0.47] (n=40) | 0.020 | 0.465 |

## base

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 0.69 | 0.54 | 0.2859 | 25.30 | 1.83 | 0.90 | – | 5.95 | 0.70 |
| RB | fixed | 40 | 0.05 | 0.40 | 0.2900 | 22.27 | 1.78 | 0.13 | – | 5.96 | 0.28 |
| RB | adaptive | 40 | 0.62 | 0.48 | 0.2868 | 24.29 | 1.68 | 0.90 | – | 5.92 | 0.47 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.08 [-0.47, +0.31] (n=40) | 0.724 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | -0.06 [-0.17, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +0.37 [-0.43, +1.23] (n=40) | 0.705 | 1.000 |
| RB | adaptive − orig | moved % | -1.01 [-1.72, -0.31] (n=40) | 0.003 | 0.031 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.16 [-0.76, +0.42] (n=40) | 0.833 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | +0.01 [-0.11, +0.13] (n=40) | 0.951 | 1.000 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | -0.03 [-0.11, +0.04] (n=39) | 0.753 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | -0.23 [-0.93, +0.45] (n=40) | 0.547 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -0.64 [-1.06, -0.31] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | over-limit % (1-11) | -0.14 [-0.37, +0.06] (n=40) | 0.375 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +1.49 [+0.60, +2.55] (n=40) | 0.005 | 0.091 |
| RB | fixed − orig | moved % | -3.02 [-3.82, -2.22] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | -0.05 [-0.74, +0.58] (n=40) | 0.529 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -0.77 [-0.89, -0.65] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.01 [-0.19, +0.18] (n=39) | 0.127 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | -0.42 [-1.12, +0.15] (n=40) | 0.344 | 1.000 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.57 [+0.29, +0.89] (n=40) | <0.001 | 0.003 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.09 [-0.11, +0.28] (n=40) | 0.625 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | -1.07 [-1.76, -0.42] (n=40) | 0.009 | 0.144 |
| RB | adaptive − fixed | moved % | +2.02 [+1.30, +2.69] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.10 [-0.64, +0.47] (n=40) | 0.434 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +0.78 [+0.67, +0.88] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.04 [-0.17, +0.09] (n=40) | 0.223 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | +0.20 [-0.28, +0.82] (n=40) | 0.910 | 1.000 |

## sigma0.05

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 0.86 | 0.34 | 0.2823 | 29.44 | 2.45 | 1.01 | – | 2.23 | 0.85 |
| RB | fixed | 40 | 0.13 | 0.37 | 0.2891 | 28.18 | 2.12 | 0.13 | – | 2.23 | 0.68 |
| RB | adaptive | 40 | 0.63 | 0.23 | 0.2847 | 29.36 | 1.99 | 0.78 | – | 2.18 | 0.62 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.22 [-0.80, +0.43] (n=40) | 0.171 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | -0.11 [-0.40, +0.09] (n=40) | 0.750 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +0.90 [-0.45, +2.14] (n=40) | 0.023 | 0.348 |
| RB | adaptive − orig | moved % | -0.08 [-0.60, +0.46] (n=40) | 0.687 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.46 [-1.08, +0.18] (n=40) | 0.045 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.23 [-0.40, -0.07] (n=40) | 0.012 | 0.117 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | -0.04 [-0.24, +0.15] (n=40) | 0.695 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | -0.23 [-1.10, +0.72] (n=40) | 0.488 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -0.73 [-1.14, -0.36] (n=40) | <0.001 | 0.008 |
| RB | fixed − orig | over-limit % (1-11) | +0.03 [-0.28, +0.43] (n=40) | 1.000 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +2.46 [+1.45, +3.54] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | moved % | -1.25 [-1.80, -0.69] (n=40) | <0.001 | 0.002 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | -0.32 [-0.88, +0.23] (n=40) | 0.278 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -0.89 [-1.01, -0.77] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.00 [-0.22, +0.23] (n=40) | 0.824 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | -0.17 [-1.00, +0.65] (n=40) | 0.755 | 1.000 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.51 [+0.11, +1.05] (n=40) | 0.020 | 0.282 |
| RB | adaptive − fixed | over-limit % (1-11) | -0.14 [-0.51, +0.14] (n=40) | 0.828 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | -1.49 [-2.64, -0.51] (n=40) | 0.004 | 0.063 |
| RB | adaptive − fixed | moved % | +1.17 [+0.60, +1.76] (n=40) | <0.001 | 0.010 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.13 [-0.63, +0.39] (n=40) | 0.512 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +0.65 [+0.56, +0.75] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.05 [-0.22, +0.14] (n=40) | 0.320 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -0.05 [-0.80, +0.82] (n=40) | 0.664 | 1.000 |

## sigma0.10

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 1.71 | 1.36 | 0.2780 | 25.66 | 4.06 | 1.10 | – | 1.43 | 0.72 |
| RB | fixed | 40 | 0.67 | 0.71 | 0.2823 | 29.38 | 4.67 | 0.16 | – | 1.50 | 2.30 |
| RB | adaptive | 40 | 1.34 | 0.97 | 0.2804 | 25.99 | 4.30 | 0.75 | – | 1.42 | 1.65 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.37 [-0.82, +0.06] (n=40) | 0.148 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | -0.40 [-0.85, +0.09] (n=40) | 0.064 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +0.89 [+0.05, +1.71] (n=40) | 0.039 | 0.552 |
| RB | adaptive − orig | moved % | +0.32 [-0.04, +0.71] (n=40) | 0.269 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | +0.24 [-0.29, +0.76] (n=40) | 0.327 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.35 [-0.46, -0.24] (n=40) | <0.001 | <0.001 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | -0.01 [-0.09, +0.06] (n=40) | 0.973 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | +0.93 [+0.07, +1.82] (n=40) | 0.036 | 0.751 |
| RB | fixed − orig | over-limit % (13-end) | -1.04 [-1.53, -0.57] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | over-limit % (1-11) | -0.65 [-1.31, +0.00] (n=40) | 0.037 | 0.968 |
| RB | fixed − orig | throughput change % vs original | +1.58 [+0.71, +2.46] (n=40) | <0.001 | 0.009 |
| RB | fixed − orig | moved % | +3.72 [+3.14, +4.30] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +0.61 [-0.08, +1.28] (n=40) | 0.073 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -0.93 [-1.01, -0.86] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.07 [-0.02, +0.15] (n=40) | 0.121 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +1.57 [+0.55, +2.67] (n=40) | 0.004 | 0.105 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.66 [+0.17, +1.16] (n=40) | 0.002 | 0.035 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.26 [-0.28, +0.77] (n=40) | 0.389 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | -0.63 [-1.56, +0.27] (n=40) | 0.242 | 1.000 |
| RB | adaptive − fixed | moved % | -3.39 [-4.09, -2.70] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.38 [-1.06, +0.30] (n=40) | 0.303 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +0.58 [+0.50, +0.67] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.08 [-0.17, +0.00] (n=40) | 0.106 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -0.65 [-1.75, +0.40] (n=40) | 0.184 | 1.000 |

## h30

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 21.15 | 20.26 | 0.1467 | 23.10 | 0.12 | 5.44 | – | 6.02 | 4.08 |
| RB | fixed | 40 | 23.84 | 20.17 | 0.1354 | 21.12 | 0.33 | 2.66 | – | 6.02 | 17.20 |
| RB | adaptive | 40 | 21.36 | 20.34 | 0.1459 | 22.94 | 0.10 | 4.77 | – | 6.00 | 5.20 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | +0.21 [-0.88, +1.24] (n=40) | 0.465 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | +0.09 [-0.14, +0.31] (n=40) | 0.656 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | -0.24 [-2.31, +1.96] (n=40) | 0.510 | 1.000 |
| RB | adaptive − orig | moved % | -0.16 [-0.76, +0.45] (n=40) | 0.578 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.02 [-0.12, +0.06] (n=40) | 0.779 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.67 [-1.13, -0.24] (n=40) | 0.013 | 0.117 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | +0.00 [+0.00, +0.00] (n=6) | 1.000 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | +1.12 [-0.25, +2.58] (n=40) | 0.160 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | +2.69 [+1.07, +4.25] (n=40) | 0.003 | 0.048 |
| RB | fixed − orig | over-limit % (1-11) | -0.09 [-1.19, +0.99] (n=40) | 0.952 | 1.000 |
| RB | fixed − orig | throughput change % vs original | -7.30 [-10.63, -3.69] (n=40) | <0.001 | 0.002 |
| RB | fixed − orig | moved % | -1.98 [-2.59, -1.39] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +0.21 [+0.04, +0.39] (n=40) | 0.016 | 0.471 |
| RB | fixed − orig | missed attackers / decision | -2.79 [-3.31, -2.21] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.05 [+0.00, +0.15] (n=5) | 1.000 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +13.12 [+10.32, +15.80] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | over-limit % (13-end) | -2.48 [-4.08, -0.92] (n=40) | 0.002 | 0.035 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.17 [-0.97, +1.31] (n=40) | 0.740 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | +8.86 [+5.04, +13.02] (n=40) | <0.001 | 0.002 |
| RB | adaptive − fixed | moved % | +1.82 [+1.20, +2.44] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.23 [-0.41, -0.06] (n=40) | 0.010 | 0.304 |
| RB | adaptive − fixed | missed attackers / decision | +2.11 [+1.47, +2.72] (n=40) | <0.001 | <0.001 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.05 [-0.15, +0.00] (n=5) | 1.000 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -12.00 [-15.15, -8.85] (n=40) | <0.001 | <0.001 |

## beta_B_p8

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 40 | 0.00 | 0.40 | 0.2864 | 19.29 | 0.32 | 0.01 | 0.00 (0/80) | 4.78 | 0.25 |
| RB | fixed | 40 | 0.00 | 0.48 | 0.2864 | 17.59 | 0.21 | 0.00 | 0.00 (0/80) | 5.14 | 0.33 |
| RB | adaptive | 40 | 0.00 | 0.40 | 0.2865 | 18.93 | 0.28 | 0.01 | 0.00 (0/80) | 4.79 | 0.25 |
| Hybrid | orig | 40 | 0.02 | 0.54 | 0.2985 | 11.06 | 0.39 | 0.04 | 0.00 (0/80) | 4.98 | 0.25 |
| Hybrid | adaptive | 40 | 0.02 | 0.54 | 0.2985 | 11.06 | 0.39 | 0.04 | 0.00 (0/80) | 4.98 | 0.25 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +0.04 [-0.19, +0.29] (n=40) | 0.550 | 1.000 |
| RB | adaptive − orig | moved % | -0.37 [-0.64, -0.08] (n=40) | <0.001 | 0.011 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.04 [-0.09, +0.00] (n=40) | 0.209 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | +0.00 [-0.00, +0.01] (n=40) | 0.750 | 1.000 |
| RB | adaptive − orig | recovery after return (decisions) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | +0.00 [-0.08, +0.10] (n=36) | 1.000 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | fixed − orig | over-limit % (1-11) | +0.09 [+0.00, +0.23] (n=40) | 0.500 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +0.03 [-0.42, +0.47] (n=40) | 0.847 | 1.000 |
| RB | fixed − orig | moved % | -1.70 [-2.34, -1.07] (n=40) | <0.001 | <0.001 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | -0.11 [-0.22, -0.00] (n=40) | 0.084 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -0.01 [-0.01, -0.00] (n=40) | 0.012 | 0.117 |
| RB | fixed − orig | recovery after return (decisions) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.33 [+0.05, +0.58] (n=34) | 0.019 | 0.524 |
| RB | fixed − orig | infeasible decisions / run | +0.07 [+0.00, +0.17] (n=40) | 0.250 | 1.000 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − fixed | over-limit % (1-11) | -0.09 [-0.23, +0.00] (n=40) | 0.500 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | +0.03 [-0.42, +0.48] (n=40) | 0.847 | 1.000 |
| RB | adaptive − fixed | moved % | +1.34 [+0.70, +1.97] (n=40) | <0.001 | 0.004 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | +0.07 [-0.02, +0.16] (n=40) | 0.151 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +0.01 [+0.00, +0.02] (n=40) | 0.010 | 0.107 |
| RB | adaptive − fixed | recovery after return (decisions) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.32 [-0.57, -0.05] (n=34) | 0.015 | 0.440 |
| RB | adaptive − fixed | infeasible decisions / run | -0.07 [-0.17, +0.00] (n=40) | 0.250 | 1.000 |
| Hybrid | adaptive − orig | over-limit % (13-end) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | over-limit % (1-11) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | throughput change % vs original | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | moved % | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | false-suspect rate % (honest obs.) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | missed attackers / decision | -0.00 [-0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | recovery after return (decisions) | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | honest false-suspicion spell (decisions) | +0.00 [+0.00, +0.00] (n=39) | 1.000 | 1.000 |
| Hybrid | adaptive − orig | infeasible decisions / run | +0.00 [+0.00, +0.00] (n=40) | 1.000 | 1.000 |

## Decision rule (frozen before the confirmation)

- Primary (B_p8, adaptive − original, late over-limit): -0.45 pp [-1.27, +0.38], p = 0.318 → benefit criterion (≤ −1 pp, CI below 0, p < 0.05) NOT met.
- B_p8 throughput change %: +1.37 [-1.00, +3.83] (limit -2.0) → within limit
- B_p8 moved pp: +0.17 [-0.41, +0.73] (limit +2.0) → within limit
- B_p8 false-suspect pp: -0.26 [-1.35, +0.74] (limit +1.0) → within limit
- base throughput change %: +0.37 [-0.43, +1.23] (limit -2.0) → within limit
- base moved pp: -1.01 [-1.72, -0.31] (limit +2.0) → within limit
- base false-suspect pp: -0.16 [-0.76, +0.42] (limit +1.0) → within limit
- Fixed weight 0.5 vs original (late): -3.76 [-4.93, -2.55]; adaptive − fixed: +3.31 [+2.17, +4.43] (Holm p = <0.001) → no evidence that the adaptation itself adds to a fixed weight.

**Verdict: KEEP v15 (no clear benefit); record the negative result.**

### Same rule applied to the fixed weight (secondary, pre-specified; never merged on this basis)

- Primary (B_p8, fixed − original, late over-limit): -3.76 pp [-4.93, -2.55], p = <0.001 (Holm) → benefit criterion (≤ −1 pp, CI below 0, p < 0.05) MET.
- B_p8 throughput change %: +10.47 [+7.26, +13.63] (limit -2.0) → within limit
- B_p8 moved pp: -2.28 [-2.81, -1.76] (limit +2.0) → within limit
- B_p8 false-suspect pp: +0.06 [-1.11, +1.24] (limit +1.0) → CI allows more harm than the limit
- base throughput change %: +1.49 [+0.60, +2.55] (limit -2.0) → within limit
- base moved pp: -3.02 [-3.82, -2.22] (limit +2.0) → within limit
- base false-suspect pp: -0.05 [-0.74, +0.58] (limit +1.0) → within limit

**Verdict: UNDECIDED: benefit met, but the cost CIs allow harm above the limits.**
