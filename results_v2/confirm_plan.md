# Independent confirmation plan (stage9_confirm)

Written and frozen on 2026-12-10 10:38 UTC, BEFORE any stage9_confirm run was started.

## Frozen code
- Code version: v2-audited
- SHA-256 of the code (hdshard/**/*.py + run_experiments.py, computed by hdshard/version.py): `af42b119102461ab69cdfff32b1f9f49e54bf655c771ac2f0367c85a9a4a33f1`
- Difference from the code that produced the v2 paper results (SHA `52662a25a51e469cd608da8af7179c5f52c7629905062bab405510344305b0b4`): only the definition of this stage was added to `run_experiments.jobs_for`; no method, simulator or metric code changed.
- Parameters: the Config defaults below plus the per-setting values; nothing is tuned on these seeds.

## Design
- Seeds 200-219 (never used before). All 20 seeds are run and reported; no seed is dropped or picked.
- Settings (all 9 of the paper): 50/4 h=10, 100/4 h=20, 200/8 h=40; 100/8 with h=20, trust noise 0.05, trust noise 0.10, on-off period 2, on-off period 8, h=30.
- Methods: Random (reference for normalisation, same seeds), RB (Trust-Safe-CST-RB+TH), Hybrid (Trust-Safe-CST+TH), Trust-based, TBSD-GA+TH, SDE+TH, HD-Shard-Full+TH, PN-DQN-Full+TH. 1,440 runs. DRL reimplementations (TbDd-PPO, SmartChain, HydraChain) are not repeated; the paper scopes their comparison to seeds 100-119 and the tested budgets.
- Metrics and analysis exactly as in the paper tables (final_tables.py): per-run mean over cycles 1-11; throughput / Random on the same seed and setting; over-limit shard rate; moves; damage measures; exact paired Wilcoxon RB vs each method with Holm inside each (setting, metric) family; bootstrap 95% CI (B=10000, seed 0) not adjusted for multiplicity.
- Reported separately from the seeds 100-119 results (own table file results_v2/tables/tables_confirm.md); the two sets are not pooled.

## Expected verdicts (from the v2 final test, seeds 100-119), to be checked
A verdict "reproduces" when the confirmation gives the same category (RB better / RB worse / no significant difference observed).

| Setting | Method | throughput | over-limit |
|---|---|---|---|
| 50/4, h=10 | Hybrid | RB worse | no significant difference observed |
| 50/4, h=10 | Trust-based | RB better | no significant difference observed |
| 50/4, h=10 | TBSD-GA+TH | RB better | no significant difference observed |
| 50/4, h=10 | SDE+TH | RB better | no significant difference observed |
| 50/4, h=10 | HD-Shard-Full+TH | RB worse | no significant difference observed |
| 50/4, h=10 | PN-DQN-Full+TH | RB worse | no significant difference observed |
| 100/4, h=20 | Hybrid | RB worse | no significant difference observed |
| 100/4, h=20 | Trust-based | RB better | no significant difference observed |
| 100/4, h=20 | TBSD-GA+TH | RB better | no significant difference observed |
| 100/4, h=20 | SDE+TH | RB better | no significant difference observed |
| 100/4, h=20 | HD-Shard-Full+TH | no significant difference observed | no significant difference observed |
| 100/4, h=20 | PN-DQN-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20 | Hybrid | no significant difference observed | no significant difference observed |
| 100/8, h=20 | Trust-based | RB better | no significant difference observed |
| 100/8, h=20 | TBSD-GA+TH | RB better | no significant difference observed |
| 100/8, h=20 | SDE+TH | RB better | no significant difference observed |
| 100/8, h=20 | HD-Shard-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20 | PN-DQN-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=2 | Hybrid | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=2 | Trust-based | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=2 | TBSD-GA+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=2 | SDE+TH | RB better | no significant difference observed |
| 100/8, h=20, onoff_period=2 | HD-Shard-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=2 | PN-DQN-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=8 | Hybrid | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=8 | Trust-based | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=8 | TBSD-GA+TH | no significant difference observed | RB worse |
| 100/8, h=20, onoff_period=8 | SDE+TH | RB better | RB worse |
| 100/8, h=20, onoff_period=8 | HD-Shard-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, onoff_period=8 | PN-DQN-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, trust_noise=0.05 | Hybrid | no significant difference observed | RB better |
| 100/8, h=20, trust_noise=0.05 | Trust-based | RB better | no significant difference observed |
| 100/8, h=20, trust_noise=0.05 | TBSD-GA+TH | RB better | no significant difference observed |
| 100/8, h=20, trust_noise=0.05 | SDE+TH | RB better | no significant difference observed |
| 100/8, h=20, trust_noise=0.05 | HD-Shard-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, trust_noise=0.05 | PN-DQN-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, trust_noise=0.1 | Hybrid | no significant difference observed | RB better |
| 100/8, h=20, trust_noise=0.1 | Trust-based | RB better | no significant difference observed |
| 100/8, h=20, trust_noise=0.1 | TBSD-GA+TH | RB better | no significant difference observed |
| 100/8, h=20, trust_noise=0.1 | SDE+TH | RB better | no significant difference observed |
| 100/8, h=20, trust_noise=0.1 | HD-Shard-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=20, trust_noise=0.1 | PN-DQN-Full+TH | no significant difference observed | no significant difference observed |
| 100/8, h=30 | Hybrid | no significant difference observed | no significant difference observed |
| 100/8, h=30 | Trust-based | RB better | RB better |
| 100/8, h=30 | TBSD-GA+TH | RB better | RB better |
| 100/8, h=30 | SDE+TH | RB better | RB better |
| 100/8, h=30 | HD-Shard-Full+TH | RB better | RB better |
| 100/8, h=30 | PN-DQN-Full+TH | no significant difference observed | no significant difference observed |
| 200/8, h=40 | Hybrid | no significant difference observed | no significant difference observed |
| 200/8, h=40 | Trust-based | RB better | no significant difference observed |
| 200/8, h=40 | TBSD-GA+TH | RB better | no significant difference observed |
| 200/8, h=40 | SDE+TH | RB better | no significant difference observed |
| 200/8, h=40 | HD-Shard-Full+TH | RB better | no significant difference observed |
| 200/8, h=40 | PN-DQN-Full+TH | RB better | no significant difference observed |

## Config defaults (frozen)
```
{
 "D": 2,
 "E_a": 1.0,
 "E_b": 2.0,
 "F": 0.2,
 "N": 16,
 "N_min": 4,
 "aggregator": "robust",
 "alpha": 0.3,
 "attack": "none",
 "attack_boost": 5.0,
 "balance_tol": 0.1,
 "batch": 32,
 "beta": 0.5,
 "committee": 5,
 "cst_cost": 1.5,
 "cycles": 20,
 "drift": 0.1,
 "epochs": 30,
 "eps_end": 0.05,
 "eps_start": 0.5,
 "extra": {},
 "fed_rounds": 3,
 "gamma_tr": 0.9,
 "h": 4,
 "hd_bw": 3.0,
 "hd_dim": 2048,
 "hd_lr": 0.3,
 "infeasible_penalty": -6.0,
 "kappa": 0.5,
 "lam_a": 2.0,
 "lam_b": 2.0,
 "lam_c": 3.0,
 "legacy_v1": false,
 "malicious_members": 0,
 "mu": 0.2,
 "nn_hidden": 256,
 "nn_lr": 0.001,
 "onoff_period": 0,
 "p_bad_block": 0.3,
 "rho_cr": 0.4,
 "rho_t": 0.67,
 "rl_gamma": 0.3,
 "rounds": 3,
 "seed": 0,
 "steps_per_epoch": 0,
 "tau": 0.1,
 "train_freq": 4,
 "trust_ema": 0.5,
 "trust_noise": 0.0,
 "trust_window": 6,
 "tx_cv": 0.3,
 "tx_inter_mean": 2.0,
 "tx_intra_mean": 10.0,
 "tx_spam_mean": 12.0,
 "w_G": 0.3,
 "w_U": 0.7,
 "warmup_episodes": 3
}
```
