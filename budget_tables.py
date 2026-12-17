"""DRL training-budget test (stage8_budget): throughput/Random and over-limit vs budget (epochs 30/90/300),
seeds 100-104, compared with RB on the same seeds (stage6_final). Reads v2 raw records via resultsio (preflight). Writes results_v2/tables/tables_budget.md."""
from __future__ import annotations
import json
import numpy as np
import resultsio as rio
from analyze import wilcoxon_exact

SEEDS = range(100, 105)
AG = ["TbDd-PPO+TH", "SmartChain-PPO+TH", "HydraChain-MAPPO+TH", "HD-Shard-Full+TH", "PN-DQN-Full+TH"]


def load(stage, R):
    for r in rio.records([stage]):
        kw, rows = r["kw"], r["rows"][1:]
        if set(kw) - {"N", "D", "h", "cycles", "seed", "epochs"} or kw["h"] != kw["N"] // 5:
            continue
        g = lambda k: float(np.mean([x[k] for x in rows]))
        R[(r["agent"], kw["N"], kw["D"], kw.get("epochs", 30), kw["seed"])] = dict(
            thr=g("throughput"), over=g("corrupted_frac"), train=g("train_s"))


def main():
    R = {}
    load("stage6_final", R)
    load("stage7_drl", R)
    load("stage8_budget", R)
    out = [f"# DRL training budget (seeds 100-104; x1 = 30 epochs x N steps per cycle; code {rio.CODE_VERSION})", "",
           "thr = throughput / Random; RB is non-learning (same seeds). p = exact paired Wilcoxon vs RB (n=5: the smallest attainable two-sided p is 0.0625, so no significance can be claimed at n=5; differences are descriptive).", ""]
    for N, D in [(100, 4), (100, 8)]:
        rnd = {s: R[("Random", N, D, 30, s)]["thr"] for s in SEEDS if ("Random", N, D, 30, s) in R}
        if len(rnd) < len(SEEDS) or any(("Trust-Safe-CST-RB+TH", N, D, 30, s) not in R for s in SEEDS):
            raise rio.PreflightError(f"Random/RB reference incomplete for {N}/{D}")
        rb = [R.get(("Trust-Safe-CST-RB+TH", N, D, 30, s)) for s in SEEDS]
        rbt = np.array([x["thr"] / rnd[s] for x, s in zip(rb, SEEDS)])
        out += [f"\n## {N}/{D}  (RB thr {rbt.mean():.3f}, over-limit {np.mean([x['over'] for x in rb]):.2%})\n",
                "| Method | budget | n | thr | RB - thr (p) | over-limit | train s/cycle |", "|---|---|---|---|---|---|---|"]
        for a in AG:
            for ep in (30, 90, 300):
                v = [R.get((a, N, D, ep, s)) for s in SEEDS]
                ok = [(x, s) for x, s in zip(v, SEEDS) if x is not None]
                if not ok:
                    continue
                if len(ok) < len(SEEDS):
                    raise rio.PreflightError(f"{a} x{ep // 30} {N}/{D}: {len(ok)} of {len(SEEDS)} runs")
                t = np.array([x["thr"] / rnd[s] for x, s in ok])
                d = np.array([rbt[list(SEEDS).index(s)] for _, s in ok]) - t
                p = wilcoxon_exact(rbt[[list(SEEDS).index(s) for _, s in ok]], t)[1] if len(ok) == 5 else float("nan")
                out.append(f"| {a} | x{ep // 30} | {len(ok)} | {t.mean():.3f} | {d.mean():+.3f} ({p:.4f}) | "
                           f"{np.mean([x['over'] for x, _ in ok]):.2%} | {np.mean([x['train'] for x, _ in ok]):.1f} |")
    open(rio.table_path("tables_budget.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
