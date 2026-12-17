# Sacrificial-shard check: v1 development observation vs code v2-audited

100/8, h=20, seeds 0-9, 11 cycles each (cycle 0 excluded). Sacrificial cycle = one shard holds >= 10 of the 20 attackers.

| Agent | seed | v1 max attackers in one shard | v1 sacrificial cycles | v1 over-limit shards | v2 max | v2 sacrificial cycles | v2 over-limit shards |
|---|---|---|---|---|---|---|---|
| HD-Shard+TH | 0 | 13 | 9 | 12 | 11 | 8 | 22 |
| HD-Shard+TH | 1 | 13 | 9 | 11 | 13 | 8 | 18 |
| HD-Shard+TH | 2 | 4 | 0 | 0 | 4 | 0 | 0 |
| HD-Shard+TH | 3 | 6 | 0 | 1 | 5 | 0 | 2 |
| HD-Shard+TH | 4 | 4 | 0 | 0 | 3 | 0 | 0 |
| HD-Shard+TH | 5 | 4 | 0 | 0 | 4 | 0 | 0 |
| HD-Shard+TH | 6 | 4 | 0 | 1 | 4 | 0 | 0 |
| HD-Shard+TH | 7 | 13 | 11 | 19 | 13 | 11 | 19 |
| HD-Shard+TH | 8 | 4 | 0 | 0 | 13 | 11 | 16 |
| HD-Shard+TH | 9 | 5 | 0 | 2 | 12 | 10 | 21 |
| Trust-based | 0 | 3 | 0 | 0 | 3 | 0 | 0 |
| Trust-based | 1 | 4 | 0 | 1 | 3 | 0 | 0 |
| Trust-based | 2 | 3 | 0 | 0 | 3 | 0 | 0 |
| Trust-based | 3 | 4 | 0 | 0 | 4 | 0 | 0 |
| Trust-based | 4 | 3 | 0 | 0 | 3 | 0 | 0 |
| Trust-based | 5 | 3 | 0 | 0 | 3 | 0 | 0 |
| Trust-based | 6 | 3 | 0 | 0 | 3 | 0 | 0 |
| Trust-based | 7 | 3 | 0 | 0 | 3 | 0 | 0 |
| Trust-based | 8 | 3 | 0 | 0 | 3 | 0 | 0 |
| Trust-based | 9 | 4 | 0 | 0 | 4 | 0 | 0 |

| Agent | v1 seeds with a sacrificial shard | v1 sacrificial cycles | v2 seeds | v2 cycles |
|---|---|---|---|---|
| HD-Shard+TH | 3 | 29 | 5 | 48 |
| Trust-based | 0 | 0 | 0 | 0 |

RB (Trust-Safe-CST-RB+TH, v2 code, same seeds): max attackers in one shard per seed 4, 4, 4, 3, 3, 3, 4, 4, 5, 4; sacrificial cycles 0; over-limit shards 6 in 110 cycles.
