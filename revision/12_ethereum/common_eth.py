"""Shared definitions for the Ethereum-traffic experiment (expert spec RB / V15.1 - Ethereum, Dec 2026).
The nine cases, the methods and the seeds are taken from the original job lists in run_experiments.py
(precheck.py verifies this); nothing here changes a method, a constant or a size policy."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)

# case id -> (N, D, extra Config kwargs). Cases 5-9 change one factor of case 3 (100/8, h=20).
CASES = {
    1: dict(N=50, D=4, h=10),
    2: dict(N=100, D=4, h=20),
    3: dict(N=100, D=8, h=20),
    4: dict(N=200, D=8, h=40),
    5: dict(N=100, D=8, h=20, trust_noise=0.05),
    6: dict(N=100, D=8, h=20, trust_noise=0.10),
    7: dict(N=100, D=8, h=20, onoff_period=2),
    8: dict(N=100, D=8, h=20, onoff_period=8),
    9: dict(N=100, D=8, h=30),
}
# batch 1 = final seeds 100-119 with every method the paper ran on them (stages 6_final, 7_prior, 8_sde, 7_drl, 7_smart200)
BATCH1_METHODS = ["Random", "Trust-based", "Trust-Safe-CST+TH", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST-RC+TH",
                  "HD-Shard-Full+TH", "PN-DQN-Full+TH", "TBSD-GA", "TrustBal-DE", "TBSD-GA+TH", "TrustBal-DE+TH",
                  "SDE", "SDE+TH", "TbDd-PPO", "TbDd-PPO+TH", "HydraChain-MAPPO+TH", "SmartChain-PPO+TH"]
BATCH1_SEEDS = list(range(100, 120))
# batch 2 = confirmation seeds 200-219 (stage9_confirm)
BATCH2_METHODS = ["Random", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "Trust-based", "TBSD-GA+TH", "SDE+TH",
                  "HD-Shard-Full+TH", "PN-DQN-Full+TH"]
BATCH2_SEEDS = list(range(200, 220))
# development seeds for the pilot (cases 3, 6, 9 with RB, Hybrid, Random); trace segments from the exploration period
DEV_SEEDS = list(range(10, 15))
PILOT_CASES = [3, 6, 9]
PILOT_METHODS = ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "Random"]
CYCLES = 12
