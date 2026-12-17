# DRL training budget (seeds 100-104; x1 = 30 epochs x N steps per cycle; code v2-audited)

thr = throughput / Random; RB is non-learning (same seeds). p = exact paired Wilcoxon vs RB (n=5: the smallest attainable two-sided p is 0.0625, so no significance can be claimed at n=5; differences are descriptive).


## 100/4  (RB thr 1.176, over-limit 0.00%)

| Method | budget | n | thr | RB - thr (p) | over-limit | train s/cycle |
|---|---|---|---|---|---|---|
| TbDd-PPO+TH | x1 | 5 | 0.914 | +0.262 (0.0625) | 1.82% | 1.3 |
| TbDd-PPO+TH | x3 | 5 | 0.880 | +0.297 (0.0625) | 0.45% | 4.2 |
| TbDd-PPO+TH | x10 | 5 | 0.770 | +0.407 (0.0625) | 0.45% | 14.1 |
| SmartChain-PPO+TH | x1 | 5 | 0.949 | +0.227 (0.0625) | 0.00% | 14.4 |
| SmartChain-PPO+TH | x3 | 5 | 1.058 | +0.119 (0.0625) | 0.00% | 43.5 |
| SmartChain-PPO+TH | x10 | 5 | 1.058 | +0.118 (0.0625) | 0.00% | 162.1 |
| HydraChain-MAPPO+TH | x1 | 5 | 0.621 | +0.555 (0.0625) | 2.73% | 0.6 |
| HydraChain-MAPPO+TH | x3 | 5 | 0.624 | +0.552 (0.0625) | 4.55% | 2.4 |
| HydraChain-MAPPO+TH | x10 | 5 | 0.617 | +0.559 (0.0625) | 5.91% | 7.5 |
| HD-Shard-Full+TH | x1 | 5 | 1.171 | +0.005 (0.8125) | 0.00% | 3.8 |
| HD-Shard-Full+TH | x3 | 5 | 1.147 | +0.029 (0.6250) | 0.00% | 10.7 |
| HD-Shard-Full+TH | x10 | 5 | 1.197 | -0.021 (0.1875) | 0.00% | 35.2 |
| PN-DQN-Full+TH | x1 | 5 | 1.172 | +0.004 (1.0000) | 0.00% | 2.3 |
| PN-DQN-Full+TH | x3 | 5 | 1.188 | -0.012 (0.4375) | 0.00% | 7.3 |
| PN-DQN-Full+TH | x10 | 5 | 1.176 | -0.000 (1.0000) | 0.00% | 24.0 |

## 100/8  (RB thr 1.401, over-limit 0.00%)

| Method | budget | n | thr | RB - thr (p) | over-limit | train s/cycle |
|---|---|---|---|---|---|---|
| TbDd-PPO+TH | x1 | 5 | 0.902 | +0.499 (0.0625) | 8.64% | 2.3 |
| TbDd-PPO+TH | x3 | 5 | 0.864 | +0.537 (0.0625) | 9.55% | 7.0 |
| TbDd-PPO+TH | x10 | 5 | 0.782 | +0.619 (0.0625) | 9.32% | 23.6 |
| SmartChain-PPO+TH | x1 | 5 | 1.228 | +0.173 (0.0625) | 2.73% | 23.2 |
| SmartChain-PPO+TH | x3 | 5 | 1.293 | +0.108 (0.0625) | 1.82% | 69.0 |
| SmartChain-PPO+TH | x10 | 5 | 1.324 | +0.077 (0.0625) | 0.45% | 255.5 |
| HydraChain-MAPPO+TH | x1 | 5 | 0.420 | +0.981 (0.0625) | 18.64% | 0.7 |
| HydraChain-MAPPO+TH | x3 | 5 | 0.425 | +0.976 (0.0625) | 17.27% | 2.3 |
| HydraChain-MAPPO+TH | x10 | 5 | 0.428 | +0.973 (0.0625) | 16.82% | 9.3 |
| HD-Shard-Full+TH | x1 | 5 | 1.367 | +0.033 (0.1875) | 0.68% | 2.6 |
| HD-Shard-Full+TH | x3 | 5 | 1.350 | +0.050 (0.1250) | 1.36% | 7.9 |
| HD-Shard-Full+TH | x10 | 5 | 1.396 | +0.004 (1.0000) | 0.00% | 25.9 |
| PN-DQN-Full+TH | x1 | 5 | 1.403 | -0.002 (1.0000) | 0.23% | 1.3 |
| PN-DQN-Full+TH | x3 | 5 | 1.380 | +0.021 (0.6250) | 0.68% | 4.1 |
| PN-DQN-Full+TH | x10 | 5 | 1.415 | -0.014 (0.8125) | 0.00% | 14.9 |
