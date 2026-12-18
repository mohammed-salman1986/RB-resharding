# Calibration audit (exploration seeds 10-14, connected sample)

| setting | numerator: synthetic volume | theory pairs*(2+8/D) | denominator: trace volume | factor (unrounded) | equals calibration file |
|---|---|---|---|---|---|
| 50/4 | 4,965.831 | 4,900.0 | 6,883.738 | 0.7213858458 | True |
| 100/4 | 19,780.682 | 19,800.0 | 10,866.354 | 1.8203605549 | True |
| 100/8 | 14,822.649 | 14,850.0 | 10,866.354 | 1.3640867441 | True |
| 200/8 | 59,733.314 | 59,700.0 | 22,781.985 | 2.6219539249 | True |

## 100 nodes: D=4 vs D=8

- Denominator ratio D4/D8 = 1.0000000000 (same trace file per seed and N: addresses, windows, raw matrices identical).
- Numerator ratio D4/D8 = 1.3345; theoretical (2+8/4)/(2+8/8) = 4/3 = 1.3333.
- Factor ratio = 1.3345: the whole difference comes from the numerator.
- Source in code: hdshard/env.py Network.__init__ draws community = rng.integers(0, D, size=N), and gen_tx uses mean 10 for same-community pairs and 2 otherwise (config tx_intra_mean, tx_inter_mean). P(same community) = 1/D, so the expected base volume per pair is 2 + 8/D: 4 at D=4, 3 at D=8. The synthetic reference load depends on D by design of the original generator; random-draw order and volume definition are the same for both.
- Batch-2 runs already recorded (Random, cases 2 and 3): 20 seeds compared, trace input identical in 20 (same file, same per-cycle trace volume, same attackers).
- Decision: keep two factors (per D), documented; do not average them. Calibration unchanged, so the 45-run pilot stands.
