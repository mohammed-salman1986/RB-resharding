"""Item 11b: GNN-OSS one-factor-at-a-time sensitivity on development seeds 1300-1319 (plan_gnn_sensitivity.md).
   python3 revision/11b_gnn_sensitivity/run_gnn_sensitivity.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault("OMP_NUM_THREADS", "1")
from hdshard_v3 import baselines2026 as B  # noqa: E402
from hdshard_v3.grid import run_grid, FIELDS  # noqa: E402

VARIANTS = {"ref": {}, "steps30": dict(steps=30), "steps300": dict(steps=300), "lam0.1": dict(lam=0.1), "lam10": dict(lam=10.0),
            "lam100": dict(lam=100.0), "mu0": dict(mu=0.0), "mu0.1": dict(mu=0.1), "mu10": dict(mu=10.0)}
# Added after the first analysis (see plan, addendum): the transaction graph of the simulator is complete, so the sampled
# non-edge suspect-pair term never fires (0 accepted pairs). Graph sparsification to k strongest edges per node activates it.
VARIANTS_ADDENDUM = {"knn5": dict(knn=5), "knn10": dict(knn=10)}
VARIANTS.update(VARIANTS_ADDENDUM)
for _v, _kw in VARIANTS.items():
    B._B.AGENTS_B[f"GNN-OSS[{_v}]+TH"] = (lambda kw: (lambda c, r: B.GNNOSS(c, r, **kw)))(_kw)
SEEDS = range(1300, 1320)
SETTINGS = {"100/8 h=20": dict(N=100, D=8, h=20), "50/4 h=10": dict(N=50, D=4, h=10)}
METHODS = ["Random", "Trust-Safe-CST-RB+TH"] + [f"GNN-OSS[{v}]+TH" for v in VARIANTS]


def jobs():
    return [(t, dict(cycles=12, seed=s, **kw), a) for a in reversed(METHODS) for t, kw in SETTINGS.items() for s in SEEDS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "gnn_sensitivity.jsonl"), jobs(), deadline=ap.parse_args().deadline,
             fields=FIELDS + ["log_loss", "log_sus", "log_sus_pairs", "log_pair_draws"])
