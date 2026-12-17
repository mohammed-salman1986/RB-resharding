# Item 05b — TbDd binary vs graded security penalty, with and without spam (seeds 750-769)

## 100/4 h=20 nospam (20 seeds)

| method | thr / Random | over-limit % | max attackers / shard | runs affected | TbDd-PPO+TH − method, thr / Random [95% CI] (Holm p) | TbDd-PPO+TH − method, over-limit % [95% CI] (Holm p) | TbDd-PPO+TH − method, max attackers / shard [95% CI] (Holm p) |
|---|---|---|---|---|---|---|---|
| TbDd-PPO+TH | 0.905 | 0.57 | 6.98 | 4/20 | – | – | – |
| TbDd-PPO-graded+TH | 0.891 | 1.36 | 6.89 | 10/20 | +0.014 [-0.009, +0.038] (0.277) | -0.80 [-1.82, +0.23] (0.250) | +0.09 [-0.20, +0.40] (0.726) |
| RB | 1.172 | 0.00 | 5.04 | 0/20 | -0.266 [-0.290, -0.245] (<0.001) | +0.57 [+0.11, +1.14] (0.250) | +1.94 [+1.77, +2.13] (<0.001) |

## 100/4 h=20 spam (20 seeds)

| method | thr / Random | over-limit % | max attackers / shard | runs affected | TbDd-PPO+TH − method, thr / Random [95% CI] (Holm p) | TbDd-PPO+TH − method, over-limit % [95% CI] (Holm p) | TbDd-PPO+TH − method, max attackers / shard [95% CI] (Holm p) |
|---|---|---|---|---|---|---|---|
| TbDd-PPO+TH | 0.906 | 0.57 | 7.09 | 5/20 | – | – | – |
| TbDd-PPO-graded+TH | 0.890 | 0.34 | 7.06 | 3/20 | +0.016 [-0.001, +0.032] (0.097) | +0.23 [-0.23, +0.68] (0.625) | +0.03 [-0.17, +0.22] (0.762) |
| RB | 1.177 | 0.00 | 5.02 | 0/20 | -0.271 [-0.290, -0.254] (<0.001) | +0.57 [+0.11, +1.02] (0.125) | +2.07 [+1.86, +2.26] (<0.001) |

## 100/8 h=20 nospam (20 seeds)

| method | thr / Random | over-limit % | max attackers / shard | runs affected | TbDd-PPO+TH − method, thr / Random [95% CI] (Holm p) | TbDd-PPO+TH − method, over-limit % [95% CI] (Holm p) | TbDd-PPO+TH − method, max attackers / shard [95% CI] (Holm p) |
|---|---|---|---|---|---|---|---|
| TbDd-PPO+TH | 0.807 | 11.19 | 5.06 | 20/20 | – | – | – |
| TbDd-PPO-graded+TH | 0.844 | 9.89 | 4.75 | 20/20 | -0.037 [-0.069, -0.004] (0.036) | +1.31 [-0.51, +3.12] (0.185) | +0.32 [-0.03, +0.81] (0.321) |
| RB | 1.337 | 0.28 | 3.22 | 4/20 | -0.530 [-0.571, -0.490] (<0.001) | +10.91 [+9.55, +12.27] (<0.001) | +1.84 [+1.43, +2.37] (<0.001) |

## 100/8 h=20 spam (20 seeds)

| method | thr / Random | over-limit % | max attackers / shard | runs affected | TbDd-PPO+TH − method, thr / Random [95% CI] (Holm p) | TbDd-PPO+TH − method, over-limit % [95% CI] (Holm p) | TbDd-PPO+TH − method, max attackers / shard [95% CI] (Holm p) |
|---|---|---|---|---|---|---|---|
| TbDd-PPO+TH | 0.820 | 9.55 | 5.63 | 20/20 | – | – | – |
| TbDd-PPO-graded+TH | 0.869 | 10.00 | 4.78 | 20/20 | -0.050 [-0.107, -0.004] (0.083) | -0.45 [-1.70, +0.80] (0.362) | +0.85 [+0.09, +1.90] (0.082) |
| RB | 1.350 | 0.91 | 3.43 | 7/20 | -0.531 [-0.588, -0.485] (<0.001) | +8.64 [+7.56, +9.49] (<0.001) | +2.20 [+1.45, +3.27] (<0.001) |


## Over-limit shard-cycles in which the detected attackers alone exceed f (TP_k = H_k − FP_k > f_k)

| group | method | over-limit shard-cycles | detected alone exceed f | all attackers detected (FN_k = 0) |
|---|---|---|---|---|
| 100/4 h=20 nospam | TbDd-PPO+TH | 5 | 5 | 5 |
| 100/4 h=20 nospam | TbDd-PPO-graded+TH | 12 | 12 | 12 |
| 100/4 h=20 nospam | Trust-Safe-CST-RB+TH | 0 | 0 | 0 |
| 100/4 h=20 spam | TbDd-PPO+TH | 5 | 5 | 5 |
| 100/4 h=20 spam | TbDd-PPO-graded+TH | 3 | 3 | 3 |
| 100/4 h=20 spam | Trust-Safe-CST-RB+TH | 0 | 0 | 0 |
| 100/8 h=20 nospam | TbDd-PPO+TH | 197 | 181 | 173 |
| 100/8 h=20 nospam | TbDd-PPO-graded+TH | 174 | 152 | 144 |
| 100/8 h=20 nospam | Trust-Safe-CST-RB+TH | 5 | 0 | 0 |
| 100/8 h=20 spam | TbDd-PPO+TH | 168 | 145 | 133 |
| 100/8 h=20 spam | TbDd-PPO-graded+TH | 176 | 148 | 140 |
| 100/8 h=20 spam | Trust-Safe-CST-RB+TH | 16 | 2 | 2 |
