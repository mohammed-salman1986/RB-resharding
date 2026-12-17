# SDE+TH exception at trust noise 0.10: diagnostic replay (100/8, h=20)

Exact replay check: 420 runs compared with the stored records, 0 mismatches.
Means per cycle over cycles 1-11 and 20 seeds. capacity = sum_k floor((n_k-1)/3); suspects = observed trust < rho_t (with +TH: min over the last 6 episodes, after noise); missed = true attackers not suspected; sus_over_cap = shards per cycle whose estimated suspects exceed f(n_k) itself (not the margin cap f(n_k)-1); over_from_missed = over-limit shards that would be within f without their missed attackers.

## Seeds 100-119, sigma=0

| Method | min_size | max_size | capacity | suspects | detected | missed | false_pos | sus_over_cap | over | max_excess | over_from_missed | max_missed_shard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | 12.00 | 13.00 | 28.00 | 20.55 | 19.35 | 0.65 | 1.21 | 0.00 | 0.02 | -0.26 | 0.02 | 0.55 |
| Hybrid | 12.00 | 13.00 | 28.00 | 20.40 | 19.34 | 0.66 | 1.07 | 0.02 | 0.10 | -0.25 | 0.09 | 0.50 |
| SDE+TH | 8.30 | 16.90 | 27.96 | 19.90 | 19.61 | 0.39 | 0.30 | 0.00 | 0.02 | -0.07 | 0.02 | 0.31 |
| SDE | 8.02 | 16.99 | 27.95 | 16.91 | 16.91 | 3.09 | 0.00 | 0.00 | 0.12 | 0.11 | 0.12 | 1.38 |

## Seeds 100-119, sigma=0.05

| Method | min_size | max_size | capacity | suspects | detected | missed | false_pos | sus_over_cap | over | max_excess | over_from_missed | max_missed_shard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | 12.00 | 13.00 | 28.00 | 20.28 | 19.14 | 0.86 | 1.14 | 0.00 | 0.00 | -0.37 | 0.00 | 0.61 |
| Hybrid | 12.00 | 13.00 | 28.00 | 20.69 | 19.28 | 0.72 | 1.41 | 0.00 | 0.12 | -0.10 | 0.11 | 0.54 |
| SDE+TH | 8.24 | 16.85 | 28.03 | 20.25 | 19.65 | 0.35 | 0.60 | 0.00 | 0.02 | -0.04 | 0.02 | 0.25 |
| SDE | 8.17 | 17.08 | 28.01 | 16.78 | 16.75 | 3.25 | 0.03 | 0.00 | 0.15 | 0.13 | 0.15 | 1.42 |

## Seeds 100-119, sigma=0.1

| Method | min_size | max_size | capacity | suspects | detected | missed | false_pos | sus_over_cap | over | max_excess | over_from_missed | max_missed_shard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | 12.00 | 13.00 | 28.00 | 21.29 | 19.00 | 1.00 | 2.29 | 0.00 | 0.05 | -0.03 | 0.05 | 0.66 |
| Hybrid | 12.00 | 13.00 | 28.00 | 22.28 | 19.15 | 0.85 | 3.13 | 0.05 | 0.22 | 0.22 | 0.20 | 0.62 |
| SDE+TH | 8.15 | 17.06 | 28.13 | 20.94 | 19.36 | 0.64 | 1.57 | 0.00 | 0.06 | 0.04 | 0.06 | 0.43 |
| SDE | 8.25 | 17.21 | 27.92 | 16.46 | 16.05 | 3.95 | 0.41 | 0.00 | 0.30 | 0.28 | 0.30 | 1.60 |

## Seeds 200-219, sigma=0

| Method | min_size | max_size | capacity | suspects | detected | missed | false_pos | sus_over_cap | over | max_excess | over_from_missed | max_missed_shard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | 12.00 | 13.00 | 28.00 | 20.19 | 19.04 | 0.96 | 1.15 | 0.01 | 0.05 | -0.29 | 0.04 | 0.73 |
| Hybrid | 12.00 | 13.00 | 28.00 | 20.65 | 19.30 | 0.70 | 1.35 | 0.01 | 0.15 | -0.15 | 0.14 | 0.51 |
| SDE+TH | 8.25 | 17.12 | 28.01 | 20.15 | 19.69 | 0.31 | 0.46 | 0.00 | 0.01 | -0.10 | 0.01 | 0.23 |

## Seeds 200-219, sigma=0.05

| Method | min_size | max_size | capacity | suspects | detected | missed | false_pos | sus_over_cap | over | max_excess | over_from_missed | max_missed_shard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | 12.00 | 13.00 | 28.00 | 20.45 | 19.18 | 0.82 | 1.27 | 0.01 | 0.05 | -0.27 | 0.05 | 0.62 |
| Hybrid | 12.00 | 13.00 | 28.00 | 20.78 | 19.22 | 0.78 | 1.55 | 0.03 | 0.07 | -0.12 | 0.07 | 0.57 |
| SDE+TH | 8.17 | 17.13 | 28.09 | 20.15 | 19.56 | 0.44 | 0.59 | 0.00 | 0.04 | -0.02 | 0.04 | 0.33 |

## Seeds 200-219, sigma=0.1

| Method | min_size | max_size | capacity | suspects | detected | missed | false_pos | sus_over_cap | over | max_excess | over_from_missed | max_missed_shard |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RB | 12.00 | 13.00 | 28.00 | 22.28 | 19.05 | 0.95 | 3.23 | 0.12 | 0.14 | 0.06 | 0.12 | 0.65 |
| Hybrid | 12.00 | 13.00 | 28.00 | 22.16 | 19.19 | 0.81 | 2.97 | 0.02 | 0.21 | 0.09 | 0.20 | 0.61 |
| SDE+TH | 8.11 | 17.21 | 28.09 | 21.27 | 19.48 | 0.52 | 1.80 | 0.00 | 0.02 | -0.02 | 0.02 | 0.40 |

## Where the over-limit shards occur (counts over 220 cycles = 20 seeds x cycles 1-11)

infeasible = cycles whose estimated suspects exceed the total capacity sum_k f(n_k), so no allocation can keep every shard within f on estimated suspects; m0 = cycles with suspects > sum_k max(f(n_k)-1, 0), i.e. cycles in which RB/Hybrid use margin m = 0 (for SDE methods, which have no margin, the same count is shown for reference only).

| Seeds | sigma | Method | infeasible | m0 | sus_over_cap (shards) | over (shards) | over in infeasible | over in feasible |
|---|---|---|---|---|---|---|---|---|
| 100-119 | 0 | RB | 1 | 99 | 1 | 5 | 1 | 4 |
| 100-119 | 0 | Hybrid | 2 | 66 | 4 | 22 | 3 | 19 |
| 100-119 | 0 | SDE+TH | 0 | 64 | 0 | 4 | 0 | 4 |
| 100-119 | 0 | SDE | 0 | 7 | 0 | 27 | 0 | 27 |
| 100-119 | 0.05 | RB | 0 | 85 | 0 | 1 | 0 | 1 |
| 100-119 | 0.05 | Hybrid | 1 | 101 | 1 | 26 | 1 | 25 |
| 100-119 | 0.05 | SDE+TH | 0 | 90 | 0 | 4 | 0 | 4 |
| 100-119 | 0.05 | SDE | 0 | 4 | 0 | 33 | 0 | 33 |
| 100-119 | 0.1 | RB | 0 | 145 | 0 | 10 | 0 | 10 |
| 100-119 | 0.1 | Hybrid | 9 | 162 | 10 | 49 | 4 | 45 |
| 100-119 | 0.1 | SDE+TH | 0 | 135 | 0 | 14 | 0 | 14 |
| 100-119 | 0.1 | SDE | 0 | 6 | 0 | 65 | 0 | 65 |
| 200-219 | 0 | RB | 1 | 80 | 2 | 10 | 1 | 9 |
| 200-219 | 0 | Hybrid | 2 | 92 | 3 | 33 | 3 | 30 |
| 200-219 | 0 | SDE+TH | 0 | 80 | 0 | 3 | 0 | 3 |
| 200-219 | 0.05 | RB | 1 | 87 | 2 | 12 | 2 | 10 |
| 200-219 | 0.05 | Hybrid | 6 | 101 | 6 | 15 | 0 | 15 |
| 200-219 | 0.05 | SDE+TH | 0 | 77 | 0 | 8 | 0 | 8 |
| 200-219 | 0.1 | RB | 8 | 156 | 26 | 31 | 7 | 24 |
| 200-219 | 0.1 | Hybrid | 3 | 156 | 4 | 46 | 3 | 43 |
| 200-219 | 0.1 | SDE+TH | 0 | 141 | 0 | 4 | 0 | 4 |

m0 assumes D = 8 shards with f(n_k) >= 1 (true for every allocation here, N_min = 4), so sum_k max(f(n_k)-1, 0) = capacity - 8.

