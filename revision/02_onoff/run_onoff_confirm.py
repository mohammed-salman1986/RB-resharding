"""Item 02, part 2: CONFIRMATORY on-off test, plan frozen in plan_onoff_confirm.md (+ plan_freeze.json)
before this file was run. New seeds 400-439, never used before. 100 nodes, 8 shards, 20 attackers.
   python3 revision/02_onoff/run_onoff_confirm.py [--deadline SECONDS]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

SEEDS = range(400, 440)
METHODS = ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "SDE+TH", "RBv-binary+TH", "Trust-based", "TBSD-GA+TH"]
# one factor changed per condition relative to B
CONDITIONS = {
    "B_p8_startON":        dict(onoff_period=8, cycles=45),
    "S_p8_startOFF":       dict(onoff_period=8, cycles=45, extra=dict(phase_offset=8)),
    "Q_p8_spamstops":      dict(onoff_period=8, cycles=45, extra=dict(spam_off=True)),
    "P2_startON":          dict(onoff_period=2, cycles=45),
    "P4_startON":          dict(onoff_period=4, cycles=45),
    "P16_startON":         dict(onoff_period=16, cycles=77),
}


def jobs():
    return [(tag, dict(N=100, D=8, h=20, seed=s, **kw), a) for tag, kw in CONDITIONS.items() for a in METHODS for s in SEEDS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "confirm_onoff.jsonl"), jobs(), deadline=ap.parse_args().deadline)
