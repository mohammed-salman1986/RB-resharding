"""Confirmation (V15 action plan, section 5), plan frozen in plan_memory_confirm.md (+ plan_freeze.json) before this
file was run. 40 new seeds 1100-1139 (never used before). RB original / fixed 0.5 / adaptive in 10 conditions;
Hybrid original / adaptive in B_p8 and beta_B_p8.   python3 revision/11_memory/run_confirm.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE))); sys.path.insert(0, HERE)
from hdshard_v3.grid import run_grid                     # noqa: E402
from common_mem import CONDITIONS, FIELDS, HY, RB, job   # noqa: E402

SEEDS = range(1100, 1140)


def jobs():
    J = [job(c, s, RB, m) for c in CONDITIONS for m in ("orig", "fixed", "adaptive") for s in SEEDS]
    J += [job(c, s, HY, m) for c in ("B_p8", "beta_B_p8") for m in ("orig", "adaptive") for s in SEEDS]
    return J


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "confirm.jsonl"), jobs(), deadline=ap.parse_args().deadline, fields=FIELDS)
