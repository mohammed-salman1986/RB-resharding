# Fraction of runs with at least one Byzantine-threshold breach (cycles 1-11) - confirmation seeds 200-219

A run counts if, in any cycle 1-11, some shard holds more TRUE dishonest nodes than floor((n_k-1)/3). Not a takeover (consensus after a breach is not simulated). Wilson 95% CI. McNemar = exact paired test of RB vs method on the same seeds, uncorrected, descriptive only.

### 50/4, h=10

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 0/20 | 0.00 [0.00, 0.16] | - |
| Hybrid | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| Trust-based | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| TBSD-GA+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| SDE+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| HD-Shard-Full+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| PN-DQN-Full+TH | 3/20 | 0.15 [0.05, 0.36] | 0.250 |

### 100/4, h=20

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 0/20 | 0.00 [0.00, 0.16] | - |
| Hybrid | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| Trust-based | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| TBSD-GA+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| SDE+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| HD-Shard-Full+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| PN-DQN-Full+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |

### 100/8, h=20

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 5/20 | 0.25 [0.11, 0.47] | - |
| Hybrid | 8/20 | 0.40 [0.22, 0.61] | 0.250 |
| Trust-based | 1/20 | 0.05 [0.01, 0.24] | 0.219 |
| TBSD-GA+TH | 3/20 | 0.15 [0.05, 0.36] | 0.688 |
| SDE+TH | 3/20 | 0.15 [0.05, 0.36] | 0.625 |
| HD-Shard-Full+TH | 7/20 | 0.35 [0.18, 0.57] | 0.727 |
| PN-DQN-Full+TH | 8/20 | 0.40 [0.22, 0.61] | 0.508 |

### 100/8, h=20, onoff_period=2

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 16/20 | 0.80 [0.58, 0.92] | - |
| Hybrid | 20/20 | 1.00 [0.84, 1.00] | 0.125 |
| Trust-based | 20/20 | 1.00 [0.84, 1.00] | 0.125 |
| TBSD-GA+TH | 17/20 | 0.85 [0.64, 0.95] | 1.000 |
| SDE+TH | 19/20 | 0.95 [0.76, 0.99] | 0.375 |
| HD-Shard-Full+TH | 20/20 | 1.00 [0.84, 1.00] | 0.125 |
| PN-DQN-Full+TH | 19/20 | 0.95 [0.76, 0.99] | 0.250 |

### 100/8, h=20, onoff_period=8

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 20/20 | 1.00 [0.84, 1.00] | - |
| Hybrid | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| Trust-based | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| TBSD-GA+TH | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| SDE+TH | 19/20 | 0.95 [0.76, 0.99] | 1.000 |
| HD-Shard-Full+TH | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| PN-DQN-Full+TH | 20/20 | 1.00 [0.84, 1.00] | 1.000 |

### 100/8, h=20, trust_noise=0.05

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 5/20 | 0.25 [0.11, 0.47] | - |
| Hybrid | 11/20 | 0.55 [0.34, 0.74] | 0.070 |
| Trust-based | 2/20 | 0.10 [0.03, 0.30] | 0.375 |
| TBSD-GA+TH | 6/20 | 0.30 [0.15, 0.52] | 1.000 |
| SDE+TH | 6/20 | 0.30 [0.15, 0.52] | 1.000 |
| HD-Shard-Full+TH | 6/20 | 0.30 [0.15, 0.52] | 1.000 |
| PN-DQN-Full+TH | 2/20 | 0.10 [0.03, 0.30] | 0.375 |

### 100/8, h=20, trust_noise=0.1

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 14/20 | 0.70 [0.48, 0.85] | - |
| Hybrid | 17/20 | 0.85 [0.64, 0.95] | 0.453 |
| Trust-based | 10/20 | 0.50 [0.30, 0.70] | 0.344 |
| TBSD-GA+TH | 10/20 | 0.50 [0.30, 0.70] | 0.344 |
| SDE+TH | 3/20 | 0.15 [0.05, 0.36] | <0.001 |
| HD-Shard-Full+TH | 11/20 | 0.55 [0.34, 0.74] | 0.453 |
| PN-DQN-Full+TH | 11/20 | 0.55 [0.34, 0.74] | 0.453 |

### 100/8, h=30

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 20/20 | 1.00 [0.84, 1.00] | - |
| Hybrid | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| Trust-based | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| TBSD-GA+TH | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| SDE+TH | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| HD-Shard-Full+TH | 20/20 | 1.00 [0.84, 1.00] | 1.000 |
| PN-DQN-Full+TH | 20/20 | 1.00 [0.84, 1.00] | 1.000 |

### 200/8, h=40

| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |
|---|---|---|---|
| RB | 0/20 | 0.00 [0.00, 0.16] | - |
| Hybrid | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| Trust-based | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| TBSD-GA+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| SDE+TH | 0/20 | 0.00 [0.00, 0.16] | 1.000 |
| HD-Shard-Full+TH | 2/20 | 0.10 [0.03, 0.30] | 0.500 |
| PN-DQN-Full+TH | 3/20 | 0.15 [0.05, 0.36] | 0.250 |

