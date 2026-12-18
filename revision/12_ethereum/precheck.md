# Pre-check (spec step 3)

- Repository: v15.1 (tag v15.1; public main 1f8e3cb only adds README/CITATION). Working copy commit: 0285c9ddbf9d09326b5d25bd7cc9579c619fbe6d
- v2 code SHA-256: af42b119102461ab69cdfff32b1f9f49e54bf655c771ac2f0367c85a9a4a33f1
- v3 code SHA-256 (before the Ethereum switch): recorded in plan_freeze.json
- Python 3.13.18, NumPy 2.5.3, Linux-6.18.44-fc-v2771-x86_64-with-glibc2.39

## Methods x cases found in the original job lists

| batch | method | cases |
|---|---|---|
| 1 | HD-Shard-Full+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | HydraChain-MAPPO+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | PN-DQN-Full+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | Random | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | SDE | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | SDE+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | SmartChain-PPO+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | TBSD-GA | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | TBSD-GA+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | TbDd-PPO | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | TbDd-PPO+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | Trust-Safe-CST+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | Trust-Safe-CST-RB+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | Trust-Safe-CST-RC+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | Trust-based | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | TrustBal-DE | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 1 | TrustBal-DE+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | HD-Shard-Full+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | PN-DQN-Full+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | Random | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | SDE+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | TBSD-GA+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | Trust-Safe-CST+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | Trust-Safe-CST-RB+TH | [1, 2, 3, 4, 5, 6, 7, 8, 9] |
| 2 | Trust-based | [1, 2, 3, 4, 5, 6, 7, 8, 9] |

Expected runs: batch 1 = 17 methods x 9 cases x 20 seeds = 3060; batch 2 = 8 x 9 x 20 = 1440; total 4500.

## Differences

- none
