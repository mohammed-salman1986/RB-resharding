"""Item 05b: TbDd's binary security penalty (eq. 16) vs a graded penalty, with the learner, budget and inputs
fixed; then the same with the attackers' spam traffic removed. Seeds 750-769, 100/8 and 100/4 with 20 attackers.
Per-shard diagnostics are logged to count over-limit shards in which detected attackers alone exceed f.
Plan: revision/PLAN_items_05_07_09.md.   python3 revision/05b_baselines/run_tbdd_penalty.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

SEEDS = range(750, 770)


def jobs():
    J = []
    for st, kw in {"100/8 h=20": dict(N=100, D=8, h=20), "100/4 h=20": dict(N=100, D=4, h=20)}.items():
        for spam, sk in (("spam", {}), ("nospam", dict(tx_spam_mean=0.0))):
            for a in ["TbDd-PPO+TH", "TbDd-PPO-graded+TH", "Trust-Safe-CST-RB+TH", "Random"]:
                for s in SEEDS:
                    J.append((f"{st} {spam}", dict(cycles=12, seed=s, **kw, **sk), a))
    return J


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "tbdd_penalty.jsonl"), jobs(), deadline=ap.parse_args().deadline, diag=True)
