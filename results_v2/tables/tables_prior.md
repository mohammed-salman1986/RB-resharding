
### N=50, D=4, h=10, baseline

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.357 | 1.152 | 0.00% | 0.0% | 0.243 | 0.667 | 0.00 | 0.007 |
| Trust-based | 1.288 | 1.123 | 0.00% | 0.0% | 0.737 | 0.771 | 0.00 | 0.000 |
| TBSD-GA | 1.276 | 1.115 | 0.11% | 0.5% | 0.740 | 0.769 | 0.00 | 0.141 |
| TBSD-GA+TH | 1.286 | 1.122 | 0.00% | 0.0% | 0.736 | 0.770 | 0.00 | 0.142 |
| TrustBal-DE | 1.396 | 1.189 | 0.45% | 1.8% | 0.277 | 0.624 | 0.00 | 0.255 |
| TrustBal-DE+TH | 1.395 | 1.172 | 0.57% | 2.3% | 0.242 | 0.628 | 0.00 | 0.254 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.069 [+0.049, +0.092] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TBSD-GA | +0.081 [+0.058, +0.107] (<0.001) | -0.11% [-0.34%, +0.00%] (1.000) |
| TBSD-GA+TH | +0.071 [+0.051, +0.095] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TrustBal-DE | -0.039 [-0.061, -0.015] (0.013) | -0.45% [-1.25%, +0.00%] (1.000) |
| TrustBal-DE+TH | -0.038 [-0.063, -0.014] (0.013) | -0.57% [-1.14%, -0.11%] (0.625) |

### N=100, D=4, h=20, baseline

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.189 | 1.097 | 0.00% | 0.0% | 0.106 | 0.579 | 0.00 | 0.010 |
| Trust-based | 1.061 | 1.010 | 0.00% | 0.0% | 0.747 | 0.761 | 0.00 | 0.000 |
| TBSD-GA | 1.061 | 1.012 | 0.00% | 0.0% | 0.750 | 0.761 | 0.00 | 0.140 |
| TBSD-GA+TH | 1.061 | 1.014 | 0.00% | 0.0% | 0.756 | 0.761 | 0.00 | 0.142 |
| TrustBal-DE | 1.076 | 1.031 | 0.00% | 0.0% | 0.472 | 0.721 | 0.00 | 0.559 |
| TrustBal-DE+TH | 1.073 | 1.021 | 0.00% | 0.0% | 0.451 | 0.726 | 0.00 | 0.563 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.128 [+0.117, +0.139] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TBSD-GA | +0.128 [+0.117, +0.138] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TBSD-GA+TH | +0.128 [+0.117, +0.138] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TrustBal-DE | +0.113 [+0.102, +0.125] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TrustBal-DE+TH | +0.116 [+0.104, +0.127] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |

### N=100, D=8, h=20, baseline

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.418 | 1.207 | 0.28% | 2.3% | 0.252 | 0.789 | 0.00 | 0.019 |
| Trust-based | 1.382 | 1.189 | 0.00% | 0.0% | 0.866 | 0.888 | 0.00 | 0.000 |
| TBSD-GA | 1.303 | 1.105 | 1.59% | 12.7% | 0.870 | 0.886 | 0.00 | 0.147 |
| TBSD-GA+TH | 1.355 | 1.175 | 0.11% | 0.9% | 0.869 | 0.887 | 0.00 | 0.148 |
| TrustBal-DE | 1.249 | 1.007 | 3.64% | 26.4% | 0.856 | 0.879 | 0.00 | 0.653 |
| TrustBal-DE+TH | 1.339 | 1.174 | 0.74% | 5.9% | 0.719 | 0.882 | 0.00 | 0.628 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.036 [+0.022, +0.050] (<0.001) | +0.28% [+0.06%, +0.57%] (0.258) |
| TBSD-GA | +0.115 [+0.095, +0.137] (<0.001) | -1.31% [-1.88%, -0.80%] (<0.001) |
| TBSD-GA+TH | +0.063 [+0.051, +0.076] (<0.001) | +0.17% [+0.00%, +0.34%] (0.258) |
| TrustBal-DE | +0.169 [+0.146, +0.191] (<0.001) | -3.35% [-4.15%, -2.56%] (<0.001) |
| TrustBal-DE+TH | +0.079 [+0.060, +0.100] (<0.001) | -0.45% [-0.91%, -0.06%] (0.258) |

### N=100, D=8, h=20, {'onoff_period': 2}

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.323 | 1.174 | 4.09% | 27.7% | 0.267 | 0.795 | 0.00 | 0.019 |
| Trust-based | 1.293 | 1.156 | 3.47% | 26.4% | 0.871 | 0.887 | 0.00 | 0.000 |
| TBSD-GA | 1.091 | 0.988 | 9.43% | 57.3% | 0.860 | 0.882 | 0.00 | 0.150 |
| TBSD-GA+TH | 1.281 | 1.099 | 2.39% | 18.6% | 0.871 | 0.885 | 0.00 | 0.150 |
| TrustBal-DE | 0.898 | 0.759 | 17.44% | 80.0% | 0.813 | 0.866 | 0.00 | 0.636 |
| TrustBal-DE+TH | 1.202 | 0.967 | 5.28% | 34.5% | 0.744 | 0.877 | 0.00 | 0.631 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.030 [-0.009, +0.069] (0.189) | +0.63% [-0.85%, +2.16%] (0.516) |
| TBSD-GA | +0.232 [+0.187, +0.273] (<0.001) | -5.34% [-6.93%, -3.47%] (<0.001) |
| TBSD-GA+TH | +0.042 [+0.001, +0.080] (0.080) | +1.70% [+0.28%, +3.35%] (0.169) |
| TrustBal-DE | +0.425 [+0.376, +0.470] (<0.001) | -13.35% [-15.28%, -11.31%] (<0.001) |
| TrustBal-DE+TH | +0.122 [+0.061, +0.177] (0.002) | -1.19% [-3.41%, +1.19%] (0.351) |

### N=100, D=8, h=20, {'onoff_period': 8}

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.266 | 0.945 | 5.74% | 29.1% | 0.269 | 0.799 | 0.00 | 0.019 |
| Trust-based | 1.240 | 1.100 | 5.51% | 34.5% | 0.866 | 0.886 | 0.00 | 0.000 |
| TBSD-GA | 1.053 | 0.917 | 10.85% | 61.8% | 0.847 | 0.882 | 0.00 | 0.151 |
| TBSD-GA+TH | 1.286 | 1.090 | 2.56% | 17.3% | 0.872 | 0.886 | 0.00 | 0.153 |
| TrustBal-DE | 0.894 | 0.750 | 16.76% | 75.0% | 0.718 | 0.852 | 0.00 | 0.635 |
| TrustBal-DE+TH | 1.199 | 1.058 | 5.57% | 32.3% | 0.751 | 0.876 | 0.00 | 0.636 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.025 [-0.023, +0.065] (0.139) | +0.23% [-1.25%, +2.05%] (1.000) |
| TBSD-GA | +0.213 [+0.157, +0.262] (<0.001) | -5.11% [-6.88%, -2.95%] (0.002) |
| TBSD-GA+TH | -0.021 [-0.078, +0.023] (0.729) | +3.18% [+1.48%, +5.40%] (0.004) |
| TrustBal-DE | +0.372 [+0.327, +0.410] (<0.001) | -11.02% [-12.39%, -9.26%] (<0.001) |
| TrustBal-DE+TH | +0.066 [+0.015, +0.110] (0.036) | +0.17% [-1.31%, +2.10%] (1.000) |

### N=100, D=8, h=20, {'trust_noise': 0.05}

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.420 | 1.213 | 0.06% | 0.5% | 0.303 | 0.812 | 0.00 | 0.021 |
| Trust-based | 1.378 | 1.180 | 0.11% | 0.9% | 0.869 | 0.887 | 0.00 | 0.000 |
| TBSD-GA | 1.321 | 1.153 | 0.85% | 6.8% | 0.869 | 0.886 | 0.00 | 0.151 |
| TBSD-GA+TH | 1.359 | 1.164 | 0.00% | 0.0% | 0.874 | 0.886 | 0.00 | 0.154 |
| TrustBal-DE | 1.247 | 1.076 | 3.86% | 28.6% | 0.845 | 0.879 | 0.00 | 0.644 |
| TrustBal-DE+TH | 1.325 | 1.151 | 1.19% | 9.1% | 0.758 | 0.882 | 0.00 | 0.639 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.042 [+0.028, +0.057] (<0.001) | -0.06% [-0.17%, +0.00%] (1.000) |
| TBSD-GA | +0.098 [+0.083, +0.113] (<0.001) | -0.80% [-1.19%, -0.40%] (0.006) |
| TBSD-GA+TH | +0.061 [+0.048, +0.074] (<0.001) | +0.06% [+0.00%, +0.17%] (1.000) |
| TrustBal-DE | +0.173 [+0.147, +0.202] (<0.001) | -3.81% [-4.72%, -3.01%] (<0.001) |
| TrustBal-DE+TH | +0.094 [+0.075, +0.115] (<0.001) | -1.14% [-1.76%, -0.62%] (<0.001) |

### N=100, D=8, h=20, {'trust_noise': 0.1}

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.396 | 1.186 | 0.57% | 4.5% | 0.269 | 0.807 | 0.00 | 0.019 |
| Trust-based | 1.365 | 1.172 | 0.62% | 5.0% | 0.878 | 0.887 | 0.00 | 0.000 |
| TBSD-GA | 1.267 | 1.074 | 3.01% | 22.7% | 0.871 | 0.886 | 0.00 | 0.149 |
| TBSD-GA+TH | 1.340 | 1.183 | 0.68% | 5.5% | 0.872 | 0.886 | 0.00 | 0.151 |
| TrustBal-DE | 1.192 | 1.032 | 5.68% | 41.4% | 0.853 | 0.879 | 0.00 | 0.634 |
| TrustBal-DE+TH | 1.301 | 1.103 | 1.76% | 14.1% | 0.823 | 0.882 | 0.00 | 0.634 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.031 [+0.011, +0.050] (0.008) | -0.06% [-0.57%, +0.51%] (1.000) |
| TBSD-GA | +0.129 [+0.106, +0.152] (<0.001) | -2.44% [-2.95%, -1.93%] (<0.001) |
| TBSD-GA+TH | +0.056 [+0.033, +0.082] (<0.001) | -0.11% [-0.80%, +0.45%] (1.000) |
| TrustBal-DE | +0.205 [+0.170, +0.238] (<0.001) | -5.11% [-6.14%, -4.03%] (<0.001) |
| TrustBal-DE+TH | +0.095 [+0.069, +0.123] (<0.001) | -1.19% [-1.99%, -0.45%] (0.025) |

### N=100, D=8, h=30, baseline

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.902 | 1.442 | 20.62% | 100.0% | 0.241 | 0.807 | 0.00 | 0.017 |
| Trust-based | 0.842 | 0.711 | 49.83% | 100.0% | 0.867 | 0.889 | 0.00 | 0.000 |
| TBSD-GA | 1.070 | 0.864 | 38.52% | 100.0% | 0.870 | 0.885 | 0.00 | 0.149 |
| TBSD-GA+TH | 1.266 | 0.892 | 33.81% | 100.0% | 0.872 | 0.886 | 0.00 | 0.152 |
| TrustBal-DE | 1.029 | 0.796 | 39.66% | 100.0% | 0.820 | 0.878 | 0.00 | 0.637 |
| TrustBal-DE+TH | 1.121 | 0.823 | 37.78% | 100.0% | 0.715 | 0.881 | 0.00 | 0.634 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +1.059 [+0.986, +1.133] (<0.001) | -29.20% [-30.68%, -27.44%] (<0.001) |
| TBSD-GA | +0.832 [+0.764, +0.902] (<0.001) | -17.90% [-19.66%, -16.08%] (<0.001) |
| TBSD-GA+TH | +0.636 [+0.559, +0.710] (<0.001) | -13.18% [-15.45%, -10.74%] (<0.001) |
| TrustBal-DE | +0.872 [+0.795, +0.945] (<0.001) | -19.03% [-20.85%, -17.05%] (<0.001) |
| TrustBal-DE+TH | +0.781 [+0.706, +0.847] (<0.001) | -17.16% [-18.98%, -14.83%] (<0.001) |

### N=200, D=8, h=40, baseline

| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |
|---|---|---|---|---|---|---|---|---|
| Trust-Safe-CST-RB+TH | 1.196 | 1.068 | 0.00% | 0.0% | 0.131 | 0.742 | 0.00 | 0.046 |
| Trust-based | 1.119 | 1.044 | 0.00% | 0.0% | 0.872 | 0.882 | 0.00 | 0.000 |
| TBSD-GA | 1.115 | 1.041 | 0.00% | 0.0% | 0.876 | 0.882 | 0.00 | 0.158 |
| TBSD-GA+TH | 1.116 | 1.038 | 0.00% | 0.0% | 0.874 | 0.882 | 0.00 | 0.157 |
| TrustBal-DE | 1.109 | 1.037 | 0.00% | 0.0% | 0.816 | 0.880 | 0.00 | 2.094 |
| TrustBal-DE+TH | 1.110 | 1.037 | 0.00% | 0.0% | 0.600 | 0.881 | 0.00 | 2.097 |

Holm family: the 5 comparisons of Trust-Safe-CST-RB+TH with each other agent, per metric, in this table only.

| Trust-Safe-CST-RB+TH vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |
|---|---|---|
| Trust-based | +0.077 [+0.067, +0.086] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TBSD-GA | +0.081 [+0.071, +0.090] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TBSD-GA+TH | +0.079 [+0.070, +0.088] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TrustBal-DE | +0.087 [+0.077, +0.096] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
| TrustBal-DE+TH | +0.085 [+0.075, +0.094] (<0.001) | +0.00% [+0.00%, +0.00%] (1.000) |
