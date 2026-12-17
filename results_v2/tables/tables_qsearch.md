Code version v2-audited (results_v2/raw). CI: bootstrap B=10000 seed 0, not adjusted for multiplicity.

### N=50, D=4 (seeds 10-19; same swap set, budget, shield; exact J vs learned Q)

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST+TH | 1.395 | 1.179 | 0.00% | 0.0% | 0.089 | 0.595 | 0.00 | 0.004 |
| HD-QSearch+TH | 1.406 | 1.246 | 0.00% | 0.0% | 0.166 | 0.596 | 0.82 | 0.347 |
| MLP-QSearch+TH | 1.376 | 1.177 | 0.45% | 1.8% | 0.158 | 0.595 | 0.52 | 0.303 |

Holm family: the 2 comparisons of Trust-Safe-CST+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| HD-QSearch+TH | -0.011 [-0.030, +0.003] (0.465) | +0.00% [+0.00%, +0.00%] (1.000) |
| MLP-QSearch+TH | +0.019 [-0.004, +0.050] (0.465) | -0.45% [-1.36%, +0.00%] (1.000) |

### N=100, D=4 (seeds 10-19; same swap set, budget, shield; exact J vs learned Q)

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST+TH | 1.189 | 1.097 | 0.00% | 0.0% | 0.085 | 0.545 | 0.00 | 0.008 |
| HD-QSearch+TH | 1.193 | 1.110 | 0.00% | 0.0% | 0.148 | 0.542 | 3.09 | 0.824 |
| MLP-QSearch+TH | 1.197 | 1.108 | 0.00% | 0.0% | 0.134 | 0.542 | 2.40 | 0.656 |

Holm family: the 2 comparisons of Trust-Safe-CST+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| HD-QSearch+TH | -0.004 [-0.010, +0.003] (0.322) | +0.00% [+0.00%, +0.00%] (1.000) |
| MLP-QSearch+TH | -0.008 [-0.016, -0.000] (0.211) | +0.00% [+0.00%, +0.00%] (1.000) |

### N=100, D=8 (seeds 10-19; same swap set, budget, shield; exact J vs learned Q)

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST+TH | 1.382 | 1.305 | 1.70% | 13.6% | 0.128 | 0.746 | 0.00 | 0.012 |
| HD-QSearch+TH | 1.353 | 1.091 | 3.07% | 21.8% | 0.215 | 0.754 | 2.37 | 0.434 |
| MLP-QSearch+TH | 1.383 | 1.199 | 2.16% | 16.4% | 0.216 | 0.744 | 1.25 | 0.449 |

Holm family: the 2 comparisons of Trust-Safe-CST+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| HD-QSearch+TH | +0.029 [-0.028, +0.092] (0.863) | -1.36% [-3.41%, +0.57%] (0.445) |
| MLP-QSearch+TH | -0.001 [-0.031, +0.033] (0.863) | -0.45% [-2.50%, +1.14%] (1.000) |

### N=200, D=8 (seeds 10-19; same swap set, budget, shield; exact J vs learned Q)

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST+TH | 1.186 | 1.097 | 0.11% | 0.9% | 0.106 | 0.715 | 0.00 | 0.038 |
| HD-QSearch+TH | 1.185 | 1.080 | 0.00% | 0.0% | 0.204 | 0.717 | 7.35 | 1.478 |
| MLP-QSearch+TH | 1.188 | 1.091 | 0.11% | 0.9% | 0.178 | 0.713 | 4.98 | 1.417 |

Holm family: the 2 comparisons of Trust-Safe-CST+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| HD-QSearch+TH | +0.001 [-0.005, +0.007] (1.000) | +0.11% [+0.00%, +0.34%] (1.000) |
| MLP-QSearch+TH | -0.002 [-0.012, +0.009] (1.000) | +0.00% [-0.34%, +0.34%] (1.000) |
