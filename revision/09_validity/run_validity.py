"""Item 09: validity of the performance and trust model. Plan: revision/PLAN_items_05_07_09.md.
  trust   second trust model (Beta reputation, hdshard_v3/sim3.Network3._beta_episode), seeds 800-839
  load    spam: v2 (load + discarded) / spam counted valid (load, not discarded) / no spam (neither), seeds 850-889
  cst     cross-shard cost 1.5 (v2) / 2 / 3, seeds 850-889
  scale   time and memory beyond 200 nodes / 8 shards (400/16, 800/16, 1000/32, 2000/32), seeds 900-904
   python3 revision/09_validity/run_validity.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

M = ["Random", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "SDE+TH", "TBSD-GA+TH", "Trust-based"]
BASE = {"100/8 h=20": dict(h=20), "sigma=0.10": dict(h=20, trust_noise=0.10), "on-off 2": dict(h=20, onoff_period=2),
        "on-off 8": dict(h=20, onoff_period=8), "30%": dict(h=30)}


def jobs():
    J = []
    for tag, kw in BASE.items():
        for a in M:
            for s in range(800, 840):
                J.append(("trust=beta " + tag, dict(N=100, D=8, cycles=12, seed=s, extra=dict(trust_model="beta"), **kw), a))
    for tag, kw in {"100/8 h=20": dict(h=20), "on-off 8": dict(h=20, onoff_period=8)}.items():
        for var, ex in (("v2", dict()), ("spam_valid", dict(extra=dict(spam_valid=True))), ("no_spam", dict(tx_spam_mean=0.0)),
                        ("cst2", dict(cst_cost=2.0)), ("cst3", dict(cst_cost=3.0))):
            for a in M:
                for s in range(850, 890):
                    J.append((f"{var} {tag}", dict(N=100, D=8, cycles=12, seed=s, **kw, **ex), a))
    return J


def scale_jobs():
    J = []
    for N, D in ((200, 8), (400, 16), (800, 16), (1000, 32), (2000, 32)):
        for a in ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "SDE+TH", "TBSD-GA+TH"]:
            for s in range(900, 905):
                J.append((f"scale {N}/{D}", dict(N=N, D=D, h=N // 5, cycles=6, seed=s), a))
    return J


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    dl = ap.parse_args().deadline
    run_grid(os.path.join(HERE, "validity.jsonl"), jobs(), deadline=dl)
    run_grid(os.path.join(HERE, "scale.jsonl"), scale_jobs(), deadline=dl, procs=2, fresh=True)
