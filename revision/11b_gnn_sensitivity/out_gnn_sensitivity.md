# Item 11b — GNN-OSS one-factor-at-a-time sensitivity (development seeds 1300-1319, cycles 1-11)

Runs ok: 520, failed: 0 (expected 520).

## 100/8 h=20 (20 seeds)

| variant | throughput / Random [95% CI] | over-limit % [95% CI] | moved % | accepted non-edge suspect pairs per step: mean of 4N draws; cycles > 0; max cycle mean | variant − ref: thr (Holm p) | variant − ref: over (Holm p) |
|---|---|---|---|---|---|---|
| ref | 0.821 [0.787, 0.853] | 19.43 [17.61, 21.31] | 23.3 | 0.1305 of 400; >0 in 29/220; max 2.4700 | – | – |
| steps30 | 0.785 [0.757, 0.814] | 20.17 [18.47, 21.82] | 31.5 | 0.1482 of 400; >0 in 27/220; max 2.0333 | -0.036 (0.628) | +0.74 (1.000) |
| steps300 | 0.813 [0.773, 0.852] | 20.97 [18.98, 23.01] | 22.5 | 0.1405 of 400; >0 in 24/220; max 2.2733 | -0.008 (1.000) | +1.53 (0.773) |
| lam0.1 | 0.786 [0.754, 0.819] | 20.28 [18.69, 21.88] | 25.7 | 0.1340 of 400; >0 in 26/220; max 2.2000 | -0.035 (0.684) | +0.85 (1.000) |
| lam10 | 0.822 [0.788, 0.856] | 18.81 [17.22, 20.45] | 25.5 | 0.1568 of 400; >0 in 29/220; max 2.0200 | +0.001 (1.000) | -0.62 (1.000) |
| lam100 | 0.797 [0.758, 0.836] | 20.06 [18.41, 21.76] | 27.0 | 0.1038 of 400; >0 in 21/220; max 2.2600 | -0.024 (0.825) | +0.63 (1.000) |
| mu0 | 0.806 [0.767, 0.844] | 20.17 [18.35, 22.10] | 23.6 | 0.1120 of 400; >0 in 27/220; max 1.6500 | -0.015 (1.000) | +0.74 (1.000) |
| mu0.1 | 0.830 [0.791, 0.871] | 19.66 [17.78, 21.48] | 23.5 | 0.1303 of 400; >0 in 26/220; max 2.8500 | +0.009 (1.000) | +0.23 (1.000) |
| mu10 | 0.781 [0.748, 0.813] | 20.57 [18.81, 22.33] | 30.4 | 0.1225 of 400; >0 in 29/220; max 2.2300 | -0.040 (0.607) | +1.14 (1.000) |
| knn5 | 0.834 [0.811, 0.855] | 16.53 [15.68, 17.39] | 31.3 | 291.3218 of 400; >0 in 220/220; max 326.8800 | +0.013 (0.522) | -2.90 (0.016) |
| knn10 | 0.847 [0.815, 0.879] | 16.25 [15.23, 17.27] | 26.7 | 220.2840 of 400; >0 in 220/220; max 289.6700 | +0.026 (0.461) | -3.18 (0.024) |
| RB (reference) | 1.414 [1.371, 1.459] | 0.80 [0.28, 1.42] | 25.5 | – | – | – |

## 50/4 h=10 (20 seeds)

| variant | throughput / Random [95% CI] | over-limit % [95% CI] | moved % | accepted non-edge suspect pairs per step: mean of 4N draws; cycles > 0; max cycle mean | variant − ref: thr (Holm p) | variant − ref: over (Holm p) |
|---|---|---|---|---|---|---|
| ref | 0.862 [0.808, 0.921] | 23.52 [22.27, 24.77] | 18.0 | 0.0699 of 200; >0 in 6/220; max 5.1900 | – | – |
| steps30 | 0.809 [0.766, 0.855] | 24.89 [23.75, 25.91] | 19.7 | 0.0606 of 200; >0 in 6/220; max 3.3333 | -0.053 (0.339) | +1.36 (0.344) |
| steps300 | 0.889 [0.820, 0.967] | 23.41 [21.93, 24.66] | 18.5 | 0.0866 of 200; >0 in 8/220; max 4.0800 | +0.027 (1.000) | -0.11 (1.000) |
| lam0.1 | 0.947 [0.881, 1.018] | 21.82 [19.32, 24.43] | 22.1 | 0.0503 of 200; >0 in 4/220; max 3.7200 | +0.085 (0.075) | -1.70 (1.000) |
| lam10 | 0.913 [0.829, 1.003] | 22.95 [20.80, 25.00] | 19.3 | 0.0620 of 200; >0 in 5/220; max 3.7200 | +0.051 (1.000) | -0.57 (1.000) |
| lam100 | 0.850 [0.801, 0.900] | 23.52 [21.93, 25.23] | 19.0 | 0.0383 of 200; >0 in 4/220; max 3.6600 | -0.013 (1.000) | -0.00 (1.000) |
| mu0 | 0.907 [0.840, 0.976] | 23.30 [21.36, 25.00] | 17.7 | 0.0683 of 200; >0 in 7/220; max 3.6500 | +0.045 (1.000) | -0.23 (1.000) |
| mu0.1 | 0.887 [0.825, 0.955] | 23.30 [21.36, 25.11] | 19.4 | 0.0455 of 200; >0 in 3/220; max 3.7200 | +0.025 (1.000) | -0.23 (1.000) |
| mu10 | 0.903 [0.828, 0.980] | 23.64 [21.14, 26.36] | 18.2 | 0.0846 of 200; >0 in 7/220; max 3.6600 | +0.040 (1.000) | +0.11 (1.000) |
| knn5 | 0.890 [0.834, 0.952] | 23.30 [21.93, 24.55] | 24.0 | 103.8058 of 200; >0 in 220/220; max 149.6700 | +0.027 (1.000) | -0.23 (0.828) |
| knn10 | 0.857 [0.799, 0.929] | 24.20 [22.73, 25.34] | 22.2 | 77.1911 of 200; >0 in 220/220; max 128.6000 | -0.006 (1.000) | +0.68 (0.430) |
| RB (reference) | 1.323 [1.270, 1.379] | 0.00 [0.00, 0.00] | 23.6 | – | – | – |

Holm families: the 8 pre-planned variants vs ref; the 2 addendum variants (knn5, knn10; exploratory) separately.
Accepted suspect pairs = non-edge suspect pairs among the 4N draws per training step (eq. 9-10 of GNN-OSS), mean over
the steps of a decision, then over cycles 1-11; counts of positive cycles are taken before any rounding (pairs_by_cycle.csv).
The synthetic transaction graph is near-complete (mean density 0.9996 per decision, graph_density_check.md), so non-edge
suspect pairs are rare and the sampled repulsion term rarely contributed; it is not empty in every cycle.
knn5 / knn10 are exploratory: removing edges also changes message passing, so they do not isolate the repulsion term.

Pre-stated rule: robust if no variant reaches RB's mean throughput or RB's over-limit rate in either setting -> **robust**.
