"""Items 05b and 07: the three adapted DRL baselines (TbDd-PPO+TH, HydraChain-MAPPO+TH, SmartChain-PPO+TH) on the
v2 CONFIRMATION seeds 200-219 (they were run only on seeds 100-119 in v14), with the original risk-triggered
training ("orig") and with training/resharding forced in every cycle ("forced", item 07).
SmartChain at 200/8 is not run (about 35 min per run); SmartChain "forced" only at 50/4 (where HydraChain skips
most). Plan: revision/PLAN_items_05_07_09.md.   python3 revision/07_budget/run_drl_confirm.py [--deadline S]"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from hdshard_v3.grid import run_grid  # noqa: E402

SEEDS = range(200, 220)
SETTINGS = {"50/4 h=10": dict(N=50, D=4, h=10), "100/4 h=20": dict(N=100, D=4, h=20), "200/8 h=40": dict(N=200, D=8, h=40),
            "100/8 h=20": dict(N=100, D=8, h=20), "sigma=0.05": dict(N=100, D=8, h=20, trust_noise=0.05),
            "sigma=0.10": dict(N=100, D=8, h=20, trust_noise=0.10), "on-off 2": dict(N=100, D=8, h=20, onoff_period=2),
            "on-off 8": dict(N=100, D=8, h=20, onoff_period=8), "30%": dict(N=100, D=8, h=30)}


def jobs():
    J = []
    for tag, kw in SETTINGS.items():
        for a in ["HydraChain-MAPPO+TH", "TbDd-PPO+TH", "SmartChain-PPO+TH"]:
            for mode in ("orig", "forced"):
                if a.startswith("SmartChain") and (tag == "200/8 h=40" or (mode == "forced" and tag != "50/4 h=10")):
                    continue
                for s in SEEDS:
                    ex = dict(force_trigger=True) if mode == "forced" else {}
                    J.append((f"{tag} {mode}", dict(cycles=12, seed=s, extra=ex, **kw), a))
    # cheapest first so that a deadline-limited session finishes whole groups
    order = {"HydraChain-MAPPO+TH": 0, "TbDd-PPO+TH": 1, "SmartChain-PPO+TH": 2}
    return sorted(J, key=lambda j: (order[j[2]], j[1]["N"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--deadline", type=float, default=0)
    run_grid(os.path.join(HERE, "drl_confirm.jsonl"), jobs(), deadline=ap.parse_args().deadline)
