"""Item 02, part 1: reproduce the reviewer's exploratory on-off-8 extension (45 decisions, 0-44) on seeds
200-219 and 300-319 with per-cycle phase logging. EXPLORATORY: these seeds were already inspected by the reviewer.
   python3 revision/02_onoff/run_reviewer_window.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

METHODS = ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "SDE+TH", "RBv-binary+TH"]
if __name__ == "__main__":
    jobs = [("reviewer_p8", dict(N=100, D=8, h=20, cycles=45, seed=s, onoff_period=8), a)
            for a in METHODS for s in list(range(200, 220)) + list(range(300, 320))]
    run_grid(os.path.join(HERE, "reviewer_window.jsonl"), jobs)
