# Adaptive trust memory (EXPLORATION, seeds 1000-1009)

Records: 90 ok, 0 failed. Unit = seed. Late window = decisions 13..end; early = 1-11; decision 0 excluded.

## B_p8

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 10 | 7.54 | 3.86 | 0.2464 | 27.65 | 3.78 | 5.46 | 2.50 (0/20) | 6.20 | 0.60 |
| RB | fixed | 10 | 6.37 | 3.52 | 0.2560 | 24.66 | 6.32 | 2.37 | 1.75 (0/20) | 6.60 | 3.60 |
| RB | adaptive | 10 | 6.60 | 3.86 | 0.2508 | 27.74 | 3.67 | 5.06 | 2.45 (0/20) | 6.39 | 0.30 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.94 [-2.97, +1.25] (n=10) | 0.477 | 0.477 |
| RB | adaptive − orig | over-limit % (1-11) | +0.00 [-0.34, +0.34] (n=10) | 1.000 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +2.13 [-2.17, +6.66] (n=10) | 0.432 | 1.000 |
| RB | adaptive − orig | moved % | +0.10 [-1.34, +1.62] (n=10) | 0.846 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.11 [-1.51, +1.27] (n=10) | 0.791 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.40 [-1.02, +0.23] (n=10) | 0.311 | 0.621 |
| RB | adaptive − orig | recovery after return (decisions) | -0.05 [-0.95, +0.70] (n=10) | 0.758 | 0.867 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | +0.19 [+0.00, +0.40] (n=10) | 0.131 | 0.984 |
| RB | adaptive − orig | infeasible decisions / run | -0.30 [-1.40, +0.70] (n=10) | 0.750 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -1.17 [-3.87, +1.80] (n=10) | 0.389 | 1.000 |
| RB | fixed − orig | over-limit % (1-11) | -0.34 [-1.93, +1.36] (n=10) | 0.828 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +4.20 [-2.15, +9.91] (n=10) | 0.232 | 1.000 |
| RB | fixed − orig | moved % | -2.99 [-4.11, -2.01] (n=10) | 0.002 | 0.018 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +2.54 [+0.54, +4.64] (n=10) | 0.027 | 0.219 |
| RB | fixed − orig | missed attackers / decision | -3.09 [-3.48, -2.65] (n=10) | 0.002 | 0.018 |
| RB | fixed − orig | recovery after return (decisions) | -0.75 [-1.90, +0.55] (n=10) | 0.344 | 0.867 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.41 [+0.17, +0.64] (n=10) | 0.020 | 0.176 |
| RB | fixed − orig | infeasible decisions / run | +3.00 [+1.00, +5.40] (n=10) | 0.023 | 0.188 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.23 [-2.50, +2.50] (n=10) | 0.574 | 1.000 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.34 [-1.36, +1.93] (n=10) | 0.742 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | -1.44 [-6.13, +4.23] (n=10) | 0.492 | 1.000 |
| RB | adaptive − fixed | moved % | +3.08 [+1.62, +4.53] (n=10) | 0.006 | 0.041 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -2.64 [-4.32, -1.25] (n=10) | 0.002 | 0.018 |
| RB | adaptive − fixed | missed attackers / decision | +2.69 [+2.32, +3.06] (n=10) | 0.002 | 0.018 |
| RB | adaptive − fixed | recovery after return (decisions) | +0.70 [-0.40, +1.75] (n=10) | 0.289 | 0.867 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.21 [-0.43, +0.01] (n=10) | 0.123 | 0.984 |
| RB | adaptive − fixed | infeasible decisions / run | -3.30 [-5.60, -1.50] (n=10) | 0.008 | 0.070 |

## base

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 10 | 0.74 | 0.00 | 0.2849 | 25.81 | 1.97 | 1.01 | – | 5.96 | 0.60 |
| RB | fixed | 10 | 0.12 | 0.00 | 0.2864 | 22.87 | 1.89 | 0.13 | – | 5.69 | 0.90 |
| RB | adaptive | 10 | 0.51 | 0.00 | 0.2866 | 25.31 | 1.79 | 1.00 | – | 6.02 | 0.00 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.23 [-0.51, +0.00] (n=10) | 0.250 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | +0.00 [+0.00, +0.00] (n=10) | 1.000 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +0.62 [-0.59, +1.70] (n=10) | 0.084 | 0.756 |
| RB | adaptive − orig | moved % | -0.50 [-1.55, +0.47] (n=10) | 0.625 | 1.000 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.18 [-0.66, +0.29] (n=10) | 0.570 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.00 [-0.35, +0.39] (n=10) | 0.867 | 0.867 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | +0.06 [-0.01, +0.15] (n=10) | 0.312 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | -0.60 [-1.80, +0.00] (n=10) | 1.000 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -0.62 [-1.37, -0.04] (n=10) | 0.109 | 0.875 |
| RB | fixed − orig | over-limit % (1-11) | +0.00 [+0.00, +0.00] (n=10) | 1.000 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +0.58 [-0.93, +2.10] (n=10) | 0.432 | 1.000 |
| RB | fixed − orig | moved % | -2.94 [-4.40, -1.04] (n=10) | 0.037 | 0.186 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | -0.08 [-0.87, +0.71] (n=10) | 0.846 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -0.88 [-1.08, -0.68] (n=10) | 0.002 | 0.018 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | -0.26 [-0.83, +0.06] (n=10) | 0.445 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +0.30 [-1.50, +2.10] (n=10) | 1.000 | 1.000 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.39 [-0.16, +1.05] (n=10) | 0.375 | 1.000 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.00 [+0.00, +0.00] (n=10) | 1.000 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | +0.09 [-1.56, +1.69] (n=10) | 0.922 | 1.000 |
| RB | adaptive − fixed | moved % | +2.44 [+0.36, +4.36] (n=10) | 0.049 | 0.186 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.10 [-1.19, +0.97] (n=10) | 0.865 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +0.87 [+0.59, +1.22] (n=10) | 0.002 | 0.018 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | +0.32 [-0.02, +0.88] (n=10) | 0.250 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -0.90 [-2.10, +0.00] (n=10) | 0.500 | 1.000 |

## sigma0.10

| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | orig | 10 | 1.68 | 1.59 | 0.2781 | 25.10 | 4.18 | 1.04 | – | 1.42 | 1.40 |
| RB | fixed | 10 | 0.86 | 1.14 | 0.2795 | 28.17 | 5.02 | 0.18 | – | 1.55 | 2.80 |
| RB | adaptive | 10 | 1.45 | 1.48 | 0.2787 | 26.62 | 4.08 | 0.73 | – | 1.46 | 1.40 |

| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |
|---|---|---|---|---|---|
| RB | adaptive − orig | over-limit % (13-end) | -0.23 [-1.48, +1.13] (n=10) | 0.645 | 1.000 |
| RB | adaptive − orig | over-limit % (1-11) | -0.11 [-0.68, +0.57] (n=10) | 1.000 | 1.000 |
| RB | adaptive − orig | throughput change % vs original | +0.24 [-2.07, +2.44] (n=10) | 0.770 | 1.000 |
| RB | adaptive − orig | moved % | +1.52 [+0.75, +2.25] (n=10) | 0.014 | 0.082 |
| RB | adaptive − orig | false-suspect rate % (honest obs.) | -0.10 [-1.26, +1.23] (n=10) | 0.586 | 1.000 |
| RB | adaptive − orig | missed attackers / decision | -0.31 [-0.54, -0.01] (n=10) | 0.080 | 0.240 |
| RB | adaptive − orig | honest false-suspicion spell (decisions) | +0.04 [-0.11, +0.23] (n=10) | 0.846 | 1.000 |
| RB | adaptive − orig | infeasible decisions / run | +0.00 [-1.30, +1.80] (n=10) | 0.469 | 1.000 |
| RB | fixed − orig | over-limit % (13-end) | -0.82 [-2.11, +0.51] (n=10) | 0.289 | 1.000 |
| RB | fixed − orig | over-limit % (1-11) | -0.45 [-1.25, +0.23] (n=10) | 0.500 | 1.000 |
| RB | fixed − orig | throughput change % vs original | +0.57 [-1.77, +2.84] (n=10) | 0.625 | 1.000 |
| RB | fixed − orig | moved % | +3.07 [+2.32, +3.84] (n=10) | 0.002 | 0.018 |
| RB | fixed − orig | false-suspect rate % (honest obs.) | +0.84 [-0.61, +2.44] (n=10) | 0.492 | 1.000 |
| RB | fixed − orig | missed attackers / decision | -0.86 [-1.05, -0.64] (n=10) | 0.002 | 0.018 |
| RB | fixed − orig | honest false-suspicion spell (decisions) | +0.13 [-0.03, +0.34] (n=10) | 0.275 | 1.000 |
| RB | fixed − orig | infeasible decisions / run | +1.40 [-0.90, +4.00] (n=10) | 0.547 | 1.000 |
| RB | adaptive − fixed | over-limit % (13-end) | +0.59 [-0.51, +1.80] (n=10) | 0.443 | 1.000 |
| RB | adaptive − fixed | over-limit % (1-11) | +0.34 [-0.34, +1.14] (n=10) | 0.438 | 1.000 |
| RB | adaptive − fixed | throughput change % vs original | -0.25 [-2.67, +2.14] (n=10) | 0.846 | 1.000 |
| RB | adaptive − fixed | moved % | -1.55 [-2.55, -0.47] (n=10) | 0.037 | 0.186 |
| RB | adaptive − fixed | false-suspect rate % (honest obs.) | -0.94 [-2.10, +0.03] (n=10) | 0.322 | 1.000 |
| RB | adaptive − fixed | missed attackers / decision | +0.55 [+0.33, +0.75] (n=10) | 0.004 | 0.018 |
| RB | adaptive − fixed | honest false-suspicion spell (decisions) | -0.09 [-0.31, +0.11] (n=10) | 0.625 | 1.000 |
| RB | adaptive − fixed | infeasible decisions / run | -1.40 [-4.10, +1.30] (n=10) | 0.375 | 1.000 |

## Decision rule (frozen before the confirmation)

- Primary (B_p8, adaptive − original, late over-limit): -0.94 pp [-2.97, +1.25], p = 0.477 → benefit criterion (≤ −1 pp, CI below 0, p < 0.05) NOT met.
- B_p8 throughput change %: +2.13 [-2.17, +6.66] (limit -2.0) → CI allows more harm than the limit
- B_p8 moved pp: +0.10 [-1.34, +1.62] (limit +2.0) → within limit
- B_p8 false-suspect pp: -0.11 [-1.51, +1.27] (limit +1.0) → CI allows more harm than the limit
- base throughput change %: +0.62 [-0.59, +1.70] (limit -2.0) → within limit
- base moved pp: -0.50 [-1.55, +0.47] (limit +2.0) → within limit
- base false-suspect pp: -0.18 [-0.66, +0.29] (limit +1.0) → within limit
- Fixed weight 0.5 vs original (late): -1.17 [-3.87, +1.80]; adaptive − fixed: +0.23 [-2.50, +2.50] (Holm p = 1.000) → no evidence that the adaptation itself adds to a fixed weight.

**Verdict: KEEP v15 (no clear benefit); record the negative result.**

### Same rule applied to the fixed weight (secondary, pre-specified; never merged on this basis)

- Primary (B_p8, fixed − original, late over-limit): -1.17 pp [-3.87, +1.80], p = 1.000 (Holm) → benefit criterion (≤ −1 pp, CI below 0, p < 0.05) NOT met.
- B_p8 throughput change %: +4.20 [-2.15, +9.91] (limit -2.0) → CI allows more harm than the limit
- B_p8 moved pp: -2.99 [-4.11, -2.01] (limit +2.0) → within limit
- B_p8 false-suspect pp: +2.54 [+0.54, +4.64] (limit +1.0) → EXCEEDS
- base throughput change %: +0.58 [-0.93, +2.10] (limit -2.0) → within limit
- base moved pp: -2.94 [-4.40, -1.04] (limit +2.0) → within limit
- base false-suspect pp: -0.08 [-0.87, +0.71] (limit +1.0) → within limit

**Verdict: KEEP v15 (no clear benefit); record the negative result.**
