"""Exploration (V15 action plan, section 5): 10 new seeds 1000-1009, RB original / fixed weight 0.5 / adaptive weight,
all other equations and settings unchanged. Conditions B_p8, base, sigma0.10. Not used for any confirmatory claim.
   python3 revision/11_memory/run_explore.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE))); sys.path.insert(0, HERE)
from hdshard_v3.grid import run_grid                     # noqa: E402
from common_mem import FIELDS, RB, job                   # noqa: E402

jobs = [job(c, s, RB, m) for c in ("B_p8", "base", "sigma0.10") for m in ("orig", "fixed", "adaptive") for s in range(1000, 1010)]
if __name__ == "__main__":
    run_grid(os.path.join(HERE, "explore.jsonl"), jobs, fields=FIELDS)
