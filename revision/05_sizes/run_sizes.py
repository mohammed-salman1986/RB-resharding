"""Item 05: shard-size policy at 30% (and 20%) attackers, 100 nodes / 8 shards. Seeds 600-639.
Policy A (v2): 4 x 13 + 4 x 12 nodes, BFT capacity sum f = 28.  Policy B: 6 x 13 + 2 x 11, capacity 30.
Swap-based methods keep the sizes. Plan: revision/PLAN_items_05_07_09.md.
   python3 revision/05_sizes/run_sizes.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

SEEDS = range(600, 640)
POLICIES = {"A_13x4_12x4": [13] * 4 + [12] * 4, "B_13x6_11x2": [13] * 6 + [11] * 2}
METHODS = ["Random", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "RBv-binary+TH", "MeanTrust-Bal+TH", "NCSA-NP-a-Shield+TH"]


def jobs():
    J = []
    for h in (30, 20):
        for pol, sz in POLICIES.items():
            for a in METHODS:
                for s in SEEDS:
                    J.append((f"h{h}_{pol}", dict(N=100, D=8, h=h, cycles=12, seed=s, extra=dict(init_sizes=sz)), a))
    return J


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "sizes.jsonl"), jobs(), deadline=ap.parse_args().deadline, diag=True)
