"""Item 11c: diagnostic size-preserving HMMShard (plan_hmm_sizes.md).  python3 revision/11c_hmm_sizes/run_hmm_sizes.py"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
os.environ.setdefault("OMP_NUM_THREADS", "1")
import hdshard_v3.baselines2026_diag  # noqa: E402,F401  (registers HMMShard-swap(+TH); also imports baselines2026)
from hdshard_v3.grid import run_grid, FIELDS  # noqa: E402

SEEDS = range(1400, 1440)
SETTINGS = {"50/4 h=10": dict(N=50, D=4, h=10), "100/4 h=20": dict(N=100, D=4, h=20), "200/8 h=40": dict(N=200, D=8, h=40),
            "100/8 h=20": dict(N=100, D=8, h=20), "sigma=0.05": dict(N=100, D=8, h=20, trust_noise=0.05),
            "sigma=0.10": dict(N=100, D=8, h=20, trust_noise=0.10), "on-off 2": dict(N=100, D=8, h=20, onoff_period=2),
            "on-off 8": dict(N=100, D=8, h=20, onoff_period=8), "30%": dict(N=100, D=8, h=30)}
METHODS = ["Random", "Trust-Safe-CST-RB+TH", "HMMShard+TH", "HMMShard-swap+TH"]
EXTRA = ["log_moves", "log_swaps", "log_skipped", "corrupted_frac", "any_corrupted"]


def jobs():
    return [(tag, dict(cycles=12, seed=s, **kw), a) for a in METHODS for tag, kw in SETTINGS.items() for s in SEEDS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "hmm_sizes.jsonl"), jobs(), deadline=ap.parse_args().deadline, diag=True, fields=FIELDS + EXTRA)
