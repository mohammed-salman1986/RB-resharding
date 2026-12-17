# Independent confirmation vs final test (verdict categories, Holm p < 0.05)

Code v2-audited; final test seeds 100-119, confirmation seeds 200-219 (plan: results_v2/confirm_plan.md).


## Summary

- throughput verdicts reproduced: 49 of 54
- over-limit verdicts reproduced: 47 of 54

## Verdicts that changed

- 100/8, h=20, onoff_period=2, Hybrid, thr: n.s. -> RB better
- 100/8, h=20, onoff_period=2, Hybrid, over: n.s. -> RB better
- 100/8, h=20, onoff_period=8, Hybrid, over: n.s. -> RB better
- 100/8, h=20, onoff_period=8, Trust-based, thr: n.s. -> RB better
- 100/8, h=20, trust_noise=0.05, Hybrid, over: RB better -> n.s.
- 100/8, h=20, trust_noise=0.1, Hybrid, over: RB better -> n.s.
- 100/8, h=20, trust_noise=0.1, Trust-based, thr: RB better -> n.s.
- 100/8, h=20, trust_noise=0.1, TBSD-GA+TH, thr: RB better -> n.s.
- 100/8, h=20, trust_noise=0.1, SDE+TH, over: n.s. -> RB worse
- 100/8, h=30, SDE+TH, over: RB better -> n.s.
- 100/8, h=30, PN-DQN-Full+TH, thr: n.s. -> RB better
- 100/8, h=30, PN-DQN-Full+TH, over: n.s. -> RB better

## RB itself (final / confirm)

| Setting | thr | over-limit |
|---|---|---|
| 50/4, h=10 | 1.357 / 1.333 | 0.00% / 0.00% |
| 100/4, h=20 | 1.189 / 1.182 | 0.00% / 0.00% |
| 100/8, h=20 | 1.418 / 1.393 | 0.28% / 0.57% |
| 100/8, h=20, onoff_period=2 | 1.323 / 1.302 | 4.09% / 3.75% |
| 100/8, h=20, onoff_period=8 | 1.266 / 1.278 | 5.74% / 4.55% |
| 100/8, h=20, trust_noise=0.05 | 1.420 / 1.384 | 0.06% / 0.68% |
| 100/8, h=20, trust_noise=0.1 | 1.396 / 1.339 | 0.57% / 1.76% |
| 100/8, h=30 | 1.902 / 1.896 | 20.62% / 20.40% |
| 200/8, h=40 | 1.196 / 1.187 | 0.00% / 0.00% |

| Setting | Method | thr: final -> confirm | over-limit: final -> confirm | RB - method thr (final / confirm) |
|---|---|---|---|---|
| 50/4, h=10 | Hybrid | RB worse -> RB worse | n.s. -> n.s. | -0.092 / -0.096 |
| 50/4, h=10 | Trust-based | RB better -> RB better | n.s. -> n.s. | +0.069 / +0.061 |
| 50/4, h=10 | TBSD-GA+TH | RB better -> RB better | n.s. -> n.s. | +0.071 / +0.064 |
| 50/4, h=10 | SDE+TH | RB better -> RB better | n.s. -> n.s. | +0.177 / +0.166 |
| 50/4, h=10 | HD-Shard-Full+TH | RB worse -> RB worse | n.s. -> n.s. | -0.060 / -0.046 |
| 50/4, h=10 | PN-DQN-Full+TH | RB worse -> RB worse | n.s. -> n.s. | -0.052 / -0.053 |
| 100/4, h=20 | Hybrid | RB worse -> RB worse | n.s. -> n.s. | -0.024 / -0.026 |
| 100/4, h=20 | Trust-based | RB better -> RB better | n.s. -> n.s. | +0.128 / +0.127 |
| 100/4, h=20 | TBSD-GA+TH | RB better -> RB better | n.s. -> n.s. | +0.128 / +0.126 |
| 100/4, h=20 | SDE+TH | RB better -> RB better | n.s. -> n.s. | +0.233 / +0.230 |
| 100/4, h=20 | HD-Shard-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.019 / +0.018 |
| 100/4, h=20 | PN-DQN-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.020 / +0.005 |
| 100/8, h=20 | Hybrid | n.s. -> n.s. | n.s. -> n.s. | -0.007 / -0.001 |
| 100/8, h=20 | Trust-based | RB better -> RB better | n.s. -> n.s. | +0.036 / +0.038 |
| 100/8, h=20 | TBSD-GA+TH | RB better -> RB better | n.s. -> n.s. | +0.063 / +0.061 |
| 100/8, h=20 | SDE+TH | RB better -> RB better | n.s. -> n.s. | +0.280 / +0.286 |
| 100/8, h=20 | HD-Shard-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.029 / +0.026 |
| 100/8, h=20 | PN-DQN-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.001 / +0.029 |
| 100/8, h=20, onoff_period=2 | Hybrid | n.s. -> RB better | n.s. -> RB better | +0.049 / +0.089 |
| 100/8, h=20, onoff_period=2 | Trust-based | n.s. -> n.s. | n.s. -> n.s. | +0.030 / +0.048 |
| 100/8, h=20, onoff_period=2 | TBSD-GA+TH | n.s. -> n.s. | n.s. -> n.s. | +0.042 / +0.058 |
| 100/8, h=20, onoff_period=2 | SDE+TH | RB better -> RB better | n.s. -> n.s. | +0.248 / +0.263 |
| 100/8, h=20, onoff_period=2 | HD-Shard-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.095 / +0.050 |
| 100/8, h=20, onoff_period=2 | PN-DQN-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.085 / +0.061 |
| 100/8, h=20, onoff_period=8 | Hybrid | n.s. -> n.s. | n.s. -> RB better | +0.006 / +0.034 |
| 100/8, h=20, onoff_period=8 | Trust-based | n.s. -> RB better | n.s. -> n.s. | +0.025 / +0.085 |
| 100/8, h=20, onoff_period=8 | TBSD-GA+TH | n.s. -> n.s. | RB worse -> RB worse | -0.021 / +0.011 |
| 100/8, h=20, onoff_period=8 | SDE+TH | RB better -> RB better | RB worse -> RB worse | +0.177 / +0.219 |
| 100/8, h=20, onoff_period=8 | HD-Shard-Full+TH | n.s. -> n.s. | n.s. -> n.s. | -0.012 / +0.047 |
| 100/8, h=20, onoff_period=8 | PN-DQN-Full+TH | n.s. -> n.s. | n.s. -> n.s. | -0.029 / +0.031 |
| 100/8, h=20, trust_noise=0.05 | Hybrid | n.s. -> n.s. | RB better -> n.s. | -0.004 / -0.034 |
| 100/8, h=20, trust_noise=0.05 | Trust-based | RB better -> RB better | n.s. -> n.s. | +0.042 / +0.030 |
| 100/8, h=20, trust_noise=0.05 | TBSD-GA+TH | RB better -> RB better | n.s. -> n.s. | +0.061 / +0.062 |
| 100/8, h=20, trust_noise=0.05 | SDE+TH | RB better -> RB better | n.s. -> n.s. | +0.279 / +0.286 |
| 100/8, h=20, trust_noise=0.05 | HD-Shard-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.020 / +0.018 |
| 100/8, h=20, trust_noise=0.05 | PN-DQN-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.026 / +0.006 |
| 100/8, h=20, trust_noise=0.1 | Hybrid | n.s. -> n.s. | RB better -> n.s. | +0.021 / -0.030 |
| 100/8, h=20, trust_noise=0.1 | Trust-based | RB better -> n.s. | n.s. -> n.s. | +0.031 / -0.000 |
| 100/8, h=20, trust_noise=0.1 | TBSD-GA+TH | RB better -> n.s. | n.s. -> n.s. | +0.056 / +0.027 |
| 100/8, h=20, trust_noise=0.1 | SDE+TH | RB better -> RB better | n.s. -> RB worse | +0.278 / +0.239 |
| 100/8, h=20, trust_noise=0.1 | HD-Shard-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.025 / -0.010 |
| 100/8, h=20, trust_noise=0.1 | PN-DQN-Full+TH | n.s. -> n.s. | n.s. -> n.s. | +0.021 / -0.017 |
| 100/8, h=30 | Hybrid | n.s. -> n.s. | n.s. -> n.s. | +0.061 / +0.088 |
| 100/8, h=30 | Trust-based | RB better -> RB better | RB better -> RB better | +1.059 / +1.054 |
| 100/8, h=30 | TBSD-GA+TH | RB better -> RB better | RB better -> RB better | +0.636 / +0.599 |
| 100/8, h=30 | SDE+TH | RB better -> RB better | RB better -> n.s. | +0.474 / +0.409 |
| 100/8, h=30 | HD-Shard-Full+TH | RB better -> RB better | RB better -> RB better | +0.183 / +0.203 |
| 100/8, h=30 | PN-DQN-Full+TH | n.s. -> RB better | n.s. -> RB better | +0.080 / +0.140 |
| 200/8, h=40 | Hybrid | n.s. -> n.s. | n.s. -> n.s. | +0.008 / +0.005 |
| 200/8, h=40 | Trust-based | RB better -> RB better | n.s. -> n.s. | +0.077 / +0.074 |
| 200/8, h=40 | TBSD-GA+TH | RB better -> RB better | n.s. -> n.s. | +0.079 / +0.077 |
| 200/8, h=40 | SDE+TH | RB better -> RB better | n.s. -> n.s. | +0.309 / +0.296 |
| 200/8, h=40 | HD-Shard-Full+TH | RB better -> RB better | n.s. -> n.s. | +0.064 / +0.049 |
| 200/8, h=40 | PN-DQN-Full+TH | RB better -> RB better | n.s. -> n.s. | +0.051 / +0.052 |
