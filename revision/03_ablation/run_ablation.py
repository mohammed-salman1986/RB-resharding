"""Item 03: residual-risk balancing ablation, plan frozen in plan_ablation.md (+ plan_freeze.json).
New seeds 500-539.   python3 revision/03_ablation/run_ablation.py [--deadline SECONDS]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

SEEDS = range(500, 540)
SETTINGS = {
    "base":        dict(h=20, cycles=12),
    "sigma0.05":   dict(h=20, cycles=12, trust_noise=0.05),
    "sigma0.10":   dict(h=20, cycles=12, trust_noise=0.10),
    "onoff2":      dict(h=20, cycles=12, onoff_period=2),
    "onoff8":      dict(h=20, cycles=12, onoff_period=8),
    "onoff8_long": dict(h=20, cycles=45, onoff_period=8),
    "h30":         dict(h=30, cycles=12),
}
WEIGHTS = ["RBv-exp+TH", "RBv-linear+TH", "RBv-rank+TH", "RBv-binary+TH"] + [f"RBv-shuffled{p}+TH" for p in range(10)]
ABLATION = ["RBv-none+TH", "RBv-balonly+TH", "RBv-caponly+TH"]          # "both" = RBv-exp+TH
MIGCAP = [f"RBv-{v}-mig{c}+TH" for v in ("both", "none") for c in (10, 15, 20, 30)]
AGENTS = ["Random"] + WEIGHTS + ABLATION + MIGCAP


def jobs():
    return [(tag, dict(N=100, D=8, seed=s, **kw), a) for tag, kw in SETTINGS.items() for a in AGENTS for s in SEEDS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    dl = ap.parse_args().deadline
    J = jobs()
    run_grid(os.path.join(HERE, "ablation.jsonl"), [j for j in J if j[2] != "RBv-exp+TH"], deadline=dl)
    # RB itself with per-shard and distance diagnostics (attackers by distance from the threshold)
    run_grid(os.path.join(HERE, "ablation_rb_diag.jsonl"), [j for j in J if j[2] == "RBv-exp+TH"], deadline=dl, diag=True)
