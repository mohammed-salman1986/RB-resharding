# Item 09 — scale (time and memory)

## Scale: decision time per cycle and peak memory (5 seeds, 6 cycles, one process per run, 1 core)

| N/D | method | mean decision s | max decision s | peak memory MB | over-limit % | moved % |
|---|---|---|---|---|---|---|
| 200/8 | Trust-Safe-CST-RB+TH | 0.065 | 0.249 | 40 | 0.00 | 14.5 |
| 200/8 | Trust-Safe-CST+TH | 0.078 | 0.302 | 40 | 0.00 | 13.3 |
| 200/8 | SDE+TH | 0.093 | 0.102 | 39 | 0.00 | 87.8 |
| 200/8 | TBSD-GA+TH | 0.148 | 0.162 | 39 | 0.00 | 87.8 |
| 400/16 | Trust-Safe-CST-RB+TH | 0.314 | 0.797 | 48 | 0.00 | 15.5 |
| 400/16 | Trust-Safe-CST+TH | 0.267 | 1.600 | 48 | 0.00 | 10.7 |
| 400/16 | SDE+TH | 0.122 | 0.217 | 44 | 0.00 | 93.5 |
| 400/16 | TBSD-GA+TH | 0.175 | 0.288 | 45 | 0.00 | 93.7 |
| 800/16 | Trust-Safe-CST-RB+TH | 0.177 | 1.693 | 80 | 0.00 | 0.4 |
| 800/16 | Trust-Safe-CST+TH | 0.489 | 2.593 | 80 | 0.00 | 3.5 |
| 800/16 | SDE+TH | 0.181 | 0.253 | 65 | 0.00 | 94.0 |
| 800/16 | TBSD-GA+TH | 0.216 | 0.307 | 65 | 0.00 | 93.6 |
| 1000/32 | Trust-Safe-CST-RB+TH | 0.090 | 0.161 | 94 | 0.00 | 0.6 |
| 1000/32 | Trust-Safe-CST+TH | 0.137 | 0.955 | 102 | 1.00 | 1.5 |
| 1000/32 | SDE+TH | 0.204 | 0.230 | 79 | 0.00 | 96.7 |
| 1000/32 | TBSD-GA+TH | 0.216 | 0.231 | 79 | 0.00 | 96.7 |
| 2000/32 | Trust-Safe-CST-RB+TH | 0.374 | 0.531 | 258 | 0.00 | 0.2 |
| 2000/32 | Trust-Safe-CST+TH | 0.378 | 0.485 | 258 | 0.12 | 0.7 |
| 2000/32 | SDE+TH | 0.302 | 0.411 | 197 | 0.00 | 96.7 |
| 2000/32 | TBSD-GA+TH | 0.240 | 0.297 | 227 | 0.00 | 96.9 |
