# Item 02 — factor effects within each method (condition minus B_p8_startON, paired by seed)

Holm within each (method, metric) family over the conditions. CI: seed bootstrap, unadjusted.

## RB

| metric | condition | B mean | condition mean | diff [95% CI] | p (Holm) |
|---|---|---|---|---|---|
| over-limit % (13-end) | P16_startON | 8.68 | 9.36 | +0.68 [-0.01, +1.36] | 0.1370 |
| over-limit % (13-end) | P2_startON | 8.68 | 4.14 | -4.54 [-5.57, -3.51] | <0.001 |
| over-limit % (13-end) | P4_startON | 8.68 | 4.31 | -4.38 [-5.36, -3.40] | <0.001 |
| over-limit % (13-end) | Q_p8_spamstops | 8.68 | 5.51 | -3.17 [-4.07, -2.28] | <0.001 |
| over-limit % (13-end) | S_p8_startOFF | 8.68 | 8.27 | -0.41 [-1.28, +0.48] | 0.4024 |
| over-limit % at returns | P16_startON | 18.75 | 17.66 | -1.09 [-3.75, +1.41] | 0.8224 |
| over-limit % at returns | P2_startON | 18.75 | 5.37 | -13.38 [-15.41, -11.38] | <0.001 |
| over-limit % at returns | P4_startON | 18.75 | 5.56 | -13.19 [-15.50, -10.84] | <0.001 |
| over-limit % at returns | Q_p8_spamstops | 18.75 | 14.06 | -4.69 [-7.34, -2.03] | 0.0055 |
| over-limit % at returns | S_p8_startOFF | 18.75 | 17.92 | -0.83 [-3.18, +1.46] | 0.8224 |
| over-limit % late, quiet | P16_startON | 11.05 | 15.10 | +4.04 [+2.79, +5.23] | <0.001 |
| over-limit % late, quiet | P2_startON | 11.05 | 4.57 | -6.48 [-7.91, -5.10] | <0.001 |
| over-limit % late, quiet | P4_startON | 11.05 | 3.75 | -7.30 [-8.63, -6.07] | <0.001 |
| over-limit % late, quiet | Q_p8_spamstops | 11.05 | 6.25 | -4.80 [-6.13, -3.55] | <0.001 |
| over-limit % late, quiet | S_p8_startOFF | 11.05 | 9.98 | -1.07 [-2.46, +0.33] | 0.1320 |
| moved % | P16_startON | 28.16 | 27.64 | -0.51 [-0.97, -0.04] | 0.1591 |
| moved % | P2_startON | 28.16 | 27.88 | -0.27 [-0.88, +0.34] | 1.0000 |
| moved % | P4_startON | 28.16 | 27.05 | -1.11 [-1.78, -0.45] | 0.0144 |
| moved % | Q_p8_spamstops | 28.16 | 28.32 | +0.16 [-0.52, +0.83] | 1.0000 |
| moved % | S_p8_startOFF | 28.16 | 28.00 | -0.16 [-0.75, +0.45] | 1.0000 |

## Hybrid

| metric | condition | B mean | condition mean | diff [95% CI] | p (Holm) |
|---|---|---|---|---|---|
| over-limit % (13-end) | P16_startON | 12.16 | 10.62 | -1.54 [-2.65, -0.48] | 0.0206 |
| over-limit % (13-end) | P2_startON | 12.16 | 8.57 | -3.58 [-5.05, -2.10] | <0.001 |
| over-limit % (13-end) | P4_startON | 12.16 | 9.55 | -2.61 [-4.12, -1.12] | 0.0094 |
| over-limit % (13-end) | Q_p8_spamstops | 12.16 | 8.45 | -3.71 [-5.10, -2.30] | <0.001 |
| over-limit % (13-end) | S_p8_startOFF | 12.16 | 11.17 | -0.99 [-2.27, +0.28] | 0.1060 |
| over-limit % at returns | P16_startON | 20.00 | 17.66 | -2.34 [-5.00, +0.16] | 0.1358 |
| over-limit % at returns | P2_startON | 20.00 | 10.06 | -9.94 [-12.46, -7.56] | <0.001 |
| over-limit % at returns | P4_startON | 20.00 | 12.06 | -7.94 [-10.78, -5.25] | <0.001 |
| over-limit % at returns | Q_p8_spamstops | 20.00 | 12.66 | -7.34 [-9.84, -5.00] | <0.001 |
| over-limit % at returns | S_p8_startOFF | 20.00 | 18.75 | -1.25 [-3.91, +1.30] | 0.5670 |
| over-limit % late, quiet | P16_startON | 14.20 | 15.69 | +1.49 [+0.20, +2.75] | 0.0511 |
| over-limit % late, quiet | P2_startON | 14.20 | 9.06 | -5.14 [-6.82, -3.46] | <0.001 |
| over-limit % late, quiet | P4_startON | 14.20 | 8.11 | -6.09 [-7.54, -4.59] | <0.001 |
| over-limit % late, quiet | Q_p8_spamstops | 14.20 | 8.18 | -6.02 [-7.58, -4.43] | <0.001 |
| over-limit % late, quiet | S_p8_startOFF | 14.20 | 12.89 | -1.31 [-2.83, +0.25] | 0.0511 |
| moved % | P16_startON | 13.76 | 12.99 | -0.77 [-1.02, -0.54] | <0.001 |
| moved % | P2_startON | 13.76 | 12.63 | -1.13 [-1.44, -0.80] | <0.001 |
| moved % | P4_startON | 13.76 | 13.03 | -0.73 [-1.14, -0.32] | 0.0039 |
| moved % | Q_p8_spamstops | 13.76 | 13.46 | -0.30 [-0.70, +0.12] | 0.0847 |
| moved % | S_p8_startOFF | 13.76 | 13.27 | -0.49 [-0.86, -0.13] | 0.0483 |

## SDE+TH

| metric | condition | B mean | condition mean | diff [95% CI] | p (Holm) |
|---|---|---|---|---|---|
| over-limit % (13-end) | P16_startON | 4.06 | 5.61 | +1.54 [+1.13, +1.95] | <0.001 |
| over-limit % (13-end) | P2_startON | 4.06 | 2.68 | -1.39 [-1.88, -0.91] | <0.001 |
| over-limit % (13-end) | P4_startON | 4.06 | 2.22 | -1.85 [-2.24, -1.44] | <0.001 |
| over-limit % (13-end) | Q_p8_spamstops | 4.06 | 4.06 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % (13-end) | S_p8_startOFF | 4.06 | 4.23 | +0.17 [-0.30, +0.64] | 1.0000 |
| over-limit % at returns | P16_startON | 12.81 | 12.34 | -0.47 [-2.66, +1.72] | 1.0000 |
| over-limit % at returns | P2_startON | 12.81 | 2.70 | -10.11 [-11.72, -8.47] | <0.001 |
| over-limit % at returns | P4_startON | 12.81 | 2.69 | -10.12 [-11.56, -8.66] | <0.001 |
| over-limit % at returns | Q_p8_spamstops | 12.81 | 12.81 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % at returns | S_p8_startOFF | 12.81 | 12.19 | -0.63 [-3.23, +1.93] | 1.0000 |
| over-limit % late, quiet | P16_startON | 4.49 | 9.32 | +4.82 [+4.16, +5.49] | <0.001 |
| over-limit % late, quiet | P2_startON | 4.49 | 3.05 | -1.45 [-2.19, -0.68] | 0.0017 |
| over-limit % late, quiet | P4_startON | 4.49 | 1.76 | -2.73 [-3.30, -2.21] | <0.001 |
| over-limit % late, quiet | Q_p8_spamstops | 4.49 | 4.49 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % late, quiet | S_p8_startOFF | 4.49 | 4.84 | +0.35 [-0.35, +1.05] | 0.6680 |
| moved % | P16_startON | 87.56 | 87.50 | -0.05 [-0.28, +0.16] | 1.0000 |
| moved % | P2_startON | 87.56 | 87.39 | -0.16 [-0.44, +0.12] | 0.7633 |
| moved % | P4_startON | 87.56 | 87.60 | +0.05 [-0.20, +0.30] | 1.0000 |
| moved % | Q_p8_spamstops | 87.56 | 87.56 | +0.00 [+0.00, +0.00] | 1.0000 |
| moved % | S_p8_startOFF | 87.56 | 87.43 | -0.13 [-0.37, +0.11] | 1.0000 |

## RB-binary

| metric | condition | B mean | condition mean | diff [95% CI] | p (Holm) |
|---|---|---|---|---|---|
| over-limit % (13-end) | P16_startON | 11.60 | 10.91 | -0.69 [-1.57, +0.16] | 0.4448 |
| over-limit % (13-end) | P2_startON | 11.60 | 8.02 | -3.58 [-4.87, -2.24] | <0.001 |
| over-limit % (13-end) | P4_startON | 11.60 | 8.92 | -2.69 [-3.86, -1.52] | <0.001 |
| over-limit % (13-end) | Q_p8_spamstops | 11.60 | 8.13 | -3.47 [-4.49, -2.40] | <0.001 |
| over-limit % (13-end) | S_p8_startOFF | 11.60 | 11.66 | +0.06 [-0.94, +1.10] | 0.8915 |
| over-limit % at returns | P16_startON | 20.00 | 17.97 | -2.03 [-4.69, +0.62] | 0.2625 |
| over-limit % at returns | P2_startON | 20.00 | 9.86 | -10.14 [-12.33, -7.90] | <0.001 |
| over-limit % at returns | P4_startON | 20.00 | 11.31 | -8.69 [-10.81, -6.47] | <0.001 |
| over-limit % at returns | Q_p8_spamstops | 20.00 | 12.50 | -7.50 [-9.53, -5.47] | <0.001 |
| over-limit % at returns | S_p8_startOFF | 20.00 | 18.54 | -1.46 [-3.85, +0.94] | 0.2625 |
| over-limit % late, quiet | P16_startON | 14.18 | 16.57 | +2.39 [+1.15, +3.60] | <0.001 |
| over-limit % late, quiet | P2_startON | 14.18 | 8.54 | -5.64 [-7.15, -4.14] | <0.001 |
| over-limit % late, quiet | P4_startON | 14.18 | 7.44 | -6.74 [-8.14, -5.31] | <0.001 |
| over-limit % late, quiet | Q_p8_spamstops | 14.18 | 8.52 | -5.66 [-7.15, -4.04] | <0.001 |
| over-limit % late, quiet | S_p8_startOFF | 14.18 | 14.00 | -0.18 [-1.86, +1.60] | 0.5871 |
| moved % | P16_startON | 13.59 | 13.08 | -0.50 [-0.76, -0.25] | 0.0023 |
| moved % | P2_startON | 13.59 | 12.77 | -0.82 [-1.11, -0.54] | <0.001 |
| moved % | P4_startON | 13.59 | 12.98 | -0.61 [-0.88, -0.35] | <0.001 |
| moved % | Q_p8_spamstops | 13.59 | 13.56 | -0.02 [-0.31, +0.26] | 1.0000 |
| moved % | S_p8_startOFF | 13.59 | 13.53 | -0.06 [-0.33, +0.21] | 1.0000 |

## Trust-based

| metric | condition | B mean | condition mean | diff [95% CI] | p (Holm) |
|---|---|---|---|---|---|
| over-limit % (13-end) | P16_startON | 5.72 | 6.38 | +0.66 [+0.30, +1.02] | 0.0045 |
| over-limit % (13-end) | P2_startON | 5.72 | 3.56 | -2.16 [-2.70, -1.61] | <0.001 |
| over-limit % (13-end) | P4_startON | 5.72 | 4.64 | -1.08 [-1.49, -0.66] | <0.001 |
| over-limit % (13-end) | Q_p8_spamstops | 5.72 | 5.72 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % (13-end) | S_p8_startOFF | 5.72 | 5.70 | -0.02 [-0.61, +0.59] | 1.0000 |
| over-limit % at returns | P16_startON | 10.94 | 9.06 | -1.88 [-4.22, +0.47] | 0.2698 |
| over-limit % at returns | P2_startON | 10.94 | 3.61 | -7.33 [-9.39, -5.28] | <0.001 |
| over-limit % at returns | P4_startON | 10.94 | 7.00 | -3.94 [-6.09, -1.81] | 0.0028 |
| over-limit % at returns | Q_p8_spamstops | 10.94 | 10.94 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % at returns | S_p8_startOFF | 10.94 | 8.54 | -2.40 [-5.26, +0.57] | 0.2698 |
| over-limit % late, quiet | P16_startON | 9.57 | 12.02 | +2.45 [+1.75, +3.19] | <0.001 |
| over-limit % late, quiet | P2_startON | 9.57 | 5.20 | -4.38 [-5.20, -3.54] | <0.001 |
| over-limit % late, quiet | P4_startON | 9.57 | 6.97 | -2.60 [-3.32, -1.86] | <0.001 |
| over-limit % late, quiet | Q_p8_spamstops | 9.57 | 9.57 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % late, quiet | S_p8_startOFF | 9.57 | 9.82 | +0.25 [-0.76, +1.25] | 1.0000 |
| moved % | P16_startON | 87.00 | 87.15 | +0.15 [-0.06, +0.37] | 1.0000 |
| moved % | P2_startON | 87.00 | 86.80 | -0.20 [-0.40, +0.01] | 0.4357 |
| moved % | P4_startON | 87.00 | 86.95 | -0.06 [-0.30, +0.18] | 1.0000 |
| moved % | Q_p8_spamstops | 87.00 | 87.00 | +0.00 [+0.00, +0.00] | 1.0000 |
| moved % | S_p8_startOFF | 87.00 | 87.05 | +0.05 [-0.19, +0.29] | 1.0000 |

## TBSD-GA+TH

| metric | condition | B mean | condition mean | diff [95% CI] | p (Holm) |
|---|---|---|---|---|---|
| over-limit % (13-end) | P16_startON | 4.23 | 5.43 | +1.20 [+0.77, +1.63] | <0.001 |
| over-limit % (13-end) | P2_startON | 4.23 | 2.48 | -1.75 [-2.24, -1.25] | <0.001 |
| over-limit % (13-end) | P4_startON | 4.23 | 2.30 | -1.92 [-2.38, -1.47] | <0.001 |
| over-limit % (13-end) | Q_p8_spamstops | 4.23 | 4.23 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % (13-end) | S_p8_startOFF | 4.23 | 4.08 | -0.15 [-0.61, +0.32] | 0.9130 |
| over-limit % at returns | P16_startON | 11.41 | 12.97 | +1.56 [-0.62, +3.75] | 0.7166 |
| over-limit % at returns | P2_startON | 11.41 | 2.76 | -8.65 [-10.45, -6.85] | <0.001 |
| over-limit % at returns | P4_startON | 11.41 | 3.19 | -8.22 [-10.22, -6.16] | <0.001 |
| over-limit % at returns | Q_p8_spamstops | 11.41 | 11.41 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % at returns | S_p8_startOFF | 11.41 | 10.73 | -0.68 [-3.28, +1.87] | 1.0000 |
| over-limit % late, quiet | P16_startON | 5.10 | 9.02 | +3.93 [+3.26, +4.57] | <0.001 |
| over-limit % late, quiet | P2_startON | 5.10 | 2.81 | -2.29 [-2.91, -1.62] | <0.001 |
| over-limit % late, quiet | P4_startON | 5.10 | 1.82 | -3.28 [-3.81, -2.77] | <0.001 |
| over-limit % late, quiet | Q_p8_spamstops | 5.10 | 5.10 | +0.00 [+0.00, +0.00] | 1.0000 |
| over-limit % late, quiet | S_p8_startOFF | 5.10 | 4.82 | -0.27 [-0.98, +0.43] | 0.8739 |
| moved % | P16_startON | 86.90 | 86.56 | -0.34 [-0.57, -0.12] | 0.0917 |
| moved % | P2_startON | 86.90 | 87.01 | +0.12 [-0.12, +0.36] | 1.0000 |
| moved % | P4_startON | 86.90 | 86.96 | +0.06 [-0.17, +0.31] | 1.0000 |
| moved % | Q_p8_spamstops | 86.90 | 86.90 | +0.00 [+0.00, +0.00] | 1.0000 |
| moved % | S_p8_startOFF | 86.90 | 86.69 | -0.20 [-0.46, +0.05] | 0.6850 |

