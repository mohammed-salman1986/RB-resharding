"""Item 11: baselines published in 2026 (HMMShard JNCA 2026, GNN-OSS IEEE TNSM 2026, FT-DPP Cluster Computing 2026),
re-implemented in hdshard_v3/baselines2026.py, against RB and the paper's references, 9 paper settings, new seeds
1200-1239. Plan: plan_baselines2026.md.   python3 revision/11_baselines2026/run_baselines2026.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault("OMP_NUM_THREADS", "1")
import hdshard_v3.baselines2026  # noqa: E402,F401  (registers the 2026 agents)
from hdshard_v3.grid import run_grid  # noqa: E402

SEEDS = range(1200, 1240)
SETTINGS = {"50/4 h=10": dict(N=50, D=4, h=10), "100/4 h=20": dict(N=100, D=4, h=20), "200/8 h=40": dict(N=200, D=8, h=40),
            "100/8 h=20": dict(N=100, D=8, h=20), "sigma=0.05": dict(N=100, D=8, h=20, trust_noise=0.05),
            "sigma=0.10": dict(N=100, D=8, h=20, trust_noise=0.10), "on-off 2": dict(N=100, D=8, h=20, onoff_period=2),
            "on-off 8": dict(N=100, D=8, h=20, onoff_period=8), "30%": dict(N=100, D=8, h=30)}
sys.path.insert(0, HERE)
from methods2026 import ACTIVE, EXCLUDED  # noqa: E402
# Revision 18 Dec 2026: FT-DPP+TH and FT-DPP-half+TH are excluded (CHANGES_AFTER_FREEZE.md, change 2); no new runs of them.
# Their 720 records stay in baselines2026.jsonl for audit. METHODS = the 8 active methods + Random.
METHODS = list(ACTIVE)
METHODS_AS_FROZEN = ["Random", "Trust-Safe-CST-RB+TH", "Trust-based", "SDE+TH", "NCSA-NP-a+TH",
                     "HMMShard+TH", "HMMShard-high+TH", "GNN-OSS+TH", "FT-DPP+TH", "FT-DPP-half+TH"]


def jobs():
    # slow learner first so the pool stays busy at the end
    order = ["GNN-OSS+TH"] + [m for m in METHODS if m != "GNN-OSS+TH"]
    return [(tag, dict(cycles=12, seed=s, **kw), a) for a in order for tag, kw in SETTINGS.items() for s in SEEDS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "baselines2026.jsonl"), jobs(), deadline=ap.parse_args().deadline)
