"""Item 05b: closest incremental baselines (NCSA-NP adapted, with and without RB's shield; mean-trust balancer
under RB's swap/migration constraints) against RB and the paper's methods, 9 paper settings, new seeds 700-739.
Plan: revision/PLAN_items_05_07_09.md.   python3 revision/05b_baselines/run_baselines.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

SEEDS = range(700, 740)
SETTINGS = {"50/4 h=10": dict(N=50, D=4, h=10), "100/4 h=20": dict(N=100, D=4, h=20), "200/8 h=40": dict(N=200, D=8, h=40),
            "100/8 h=20": dict(N=100, D=8, h=20), "sigma=0.05": dict(N=100, D=8, h=20, trust_noise=0.05),
            "sigma=0.10": dict(N=100, D=8, h=20, trust_noise=0.10), "on-off 2": dict(N=100, D=8, h=20, onoff_period=2),
            "on-off 8": dict(N=100, D=8, h=20, onoff_period=8), "30%": dict(N=100, D=8, h=30)}
METHODS = ["Random", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "NCSA-NP-a+TH", "NCSA-NP-a-Shield+TH", "MeanTrust-Bal+TH",
           "SDE+TH", "TBSD-GA+TH", "Trust-based"]


def jobs():
    return [(tag, dict(cycles=12, seed=s, **kw), a) for tag, kw in SETTINGS.items() for a in METHODS for s in SEEDS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "baselines.jsonl"), jobs(), deadline=ap.parse_args().deadline)
