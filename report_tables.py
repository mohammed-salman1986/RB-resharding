"""Tables for the expert-review report (v3): per config, mean over seeds of throughput/Random,
over-limit shard ratio, cycles with any over-limit shard, worst run, moved, CST, train s and
decision s per cycle, plus a paired exact Wilcoxon vs a reference agent with Holm correction."""
from __future__ import annotations

import json
import os
import sys

import numpy as np

from analyze import wilcoxon_exact


V1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_v1")


def _v1(paths):
    """Development-history stages exist only as v1 records (results_v1/, labelled v1 in every output)."""
    for p in paths:
        for line in open(os.path.join(V1, os.path.basename(p))):
            r = json.loads(line)
            if r["status"] == "ok":
                yield r


def load(paths=None, stages=None):
    """stages -> v2 records via resultsio (preflight); paths -> v1 development records."""
    import resultsio as rio
    R = {}
    for r in (rio.records(stages) if stages else _v1(paths)):
        kw = r["kw"]
        rows = r["rows"][1:]
        extra = tuple(sorted((k, v) for k, v in kw.items() if k not in ("N", "D", "h", "cycles", "seed")))
        R[(r["agent"], kw["N"], kw["D"], kw["h"], extra, kw["seed"])] = dict(
            thr=np.mean([x["throughput"] for x in rows]), corr=np.mean([x["corrupted_frac"] for x in rows]),
            anyc=np.mean([x["any_corrupted"] for x in rows]), moved=np.mean([x["moved"] for x in rows]),
            cst=np.mean([x["cst_ratio"] for x in rows]), train=np.mean([x["train_s"] for x in rows]),
            dec=np.mean([x["infer_s"] for x in rows]))
    return R


def ci95(d, B=10000, seed=0):
    """Percentile bootstrap 95% CI of the mean paired difference (runs are the unit, not shards/cycles)."""
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    m = d[rng.integers(0, d.size, (B, d.size))].mean(1)
    return np.percentile(m, 2.5), np.percentile(m, 97.5)


def holm(ps):
    order = np.argsort(ps)
    adj = np.empty(len(ps))
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def table(R, key, agents, seeds, ref):
    N, D, h, extra = key
    rnd = np.array([R[("Random", N, D, h, extra, s)]["thr"] for s in seeds])
    out = ["| Agent | thr/Random | worst run | over-limit shards | cycles with any | moved | CST | train s | decision s |",
           "|---|---|---|---|---|---|---|---|---|"]
    rel = {}
    for a in agents:
        v = [R.get((a, N, D, h, extra, s)) for s in seeds]
        if any(x is None for x in v):
            continue
        t = np.array([x["thr"] for x in v]) / rnd
        rel[a] = (t, np.array([x["corr"] for x in v]))
        f = lambda k: np.mean([x[k] for x in v])
        out.append(f"| {a} | {t.mean():.3f} | {t.min():.3f} | {f('corr'):.2%} | {f('anyc'):.1%} | {f('moved'):.3f} | "
                   f"{f('cst'):.3f} | {f('train'):.2f} | {f('dec'):.3f} |")
    others = [a for a in rel if a != ref]
    pt = [wilcoxon_exact(rel[ref][0], rel[a][0])[1] for a in others]
    pc = [wilcoxon_exact(rel[ref][1], rel[a][1])[1] for a in others]
    at, ac = holm(np.array(pt)), holm(np.array(pc))
    out.append("")
    out.append(f"Holm family: the {len(others)} comparisons of {ref} with each other agent, per metric, in this table only.")
    out.append("")
    out.append(f"| {ref} vs | thr diff [95% CI] (Holm p) | over-limit diff [95% CI] (Holm p) |")
    out.append("|---|---|---|")
    for a, x, y in zip(others, at, ac):
        dt, dc = rel[ref][0] - rel[a][0], rel[ref][1] - rel[a][1]
        lt, ht = ci95(dt)
        lc, hc = ci95(dc)
        out.append(f"| {a} | {dt.mean():+.3f} [{lt:+.3f}, {ht:+.3f}] ({'<0.001' if x < 0.001 else f'{x:.3f}'}) | "
                   f"{dc.mean():+.2%} [{lc:+.2%}, {hc:+.2%}] ({'<0.001' if y < 0.001 else f'{y:.3f}'}) |")
    return "\n".join(out)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "newseeds"
    if which in ("newseeds", "same", "risk", "sens"):
        print(f"[v1 development history: {which} uses legacy v1 records from results_v1/, not the v2 paper results]")
    if which == "newseeds":
        R = load(["results/stage4_newseeds.jsonl"])
        ag = ["Trust-based", "Trust-Safe-CST+TH", "HD-Shard+TH", "HD-Shard-Shield+TH", "HD-Shard-Full+TH",
              "PN-DQN+TH", "PN-DQN-Full+TH"]
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            print(f"\n### N={N}, D={D} (seeds 10-19)\n")
            print(table(R, (N, D, N // 5, ()), ag, range(10, 20), "Trust-Safe-CST+TH"))
    elif which == "same":
        R = load(["results/stage5_same.jsonl"])
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            print(f"\n### N={N}, D={D} (seeds 10-19, same objective)\n")
            print(table(R, (N, D, N // 5, ()), ["Trust-Safe-CST+TH", "HD-Shard-Same+TH", "PN-DQN-Same+TH"],
                        range(10, 20), "Trust-Safe-CST+TH"))
    elif which in ("risk", "final"):
        R = load([f"results/stage6_{which}.jsonl"]) if which == "risk" else load(stages=["stage6_final"])
        seeds = range(10, 20) if which == "risk" else range(100, 120)
        for key in sorted({k[1:5] for k in R}):
            print(f"\n### N={key[0]}, D={key[1]}, h={key[2]}, {dict(key[3]) or 'baseline'}\n")
            ag = ["Trust-based", "Trust-Safe-CST+TH", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST-RC+TH"]
            if which == "final":
                ag += ["HD-Shard-Full+TH", "PN-DQN-Full+TH"]
            print(table(R, key, ag, seeds, "Trust-Safe-CST+TH"))
    elif which == "qsearch":
        R = load(stages=["stage6_qsearch"])
        print("Code version v2-audited (results_v2/raw). CI: bootstrap B=10000 seed 0, not adjusted for multiplicity.")
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            print(f"\n### N={N}, D={D} (seeds 10-19; same swap set, budget, shield; exact J vs learned Q)\n")
            print(table(R, (N, D, N // 5, ()), ["Trust-Safe-CST+TH", "HD-QSearch+TH", "MLP-QSearch+TH"],
                        range(10, 20), "Trust-Safe-CST+TH"))
    elif which == "sens":
        R = load(["results/stage5_sens.jsonl"])
        keys = sorted({k[1:5] for k in R})
        for key in keys:
            print(f"\n### N=100, D=8, h={key[2]}, {dict(key[3]) or 'baseline'}\n")
            print(table(R, key, ["Trust-based", "Trust-Safe-CST+TH", "HD-Shard-Full+TH", "PN-DQN-Full+TH"],
                        range(10, 20), "Trust-Safe-CST+TH"))
    elif which == "prior":                       # RB (main method) vs closest prior work, final seeds 100-119
        R = load(stages=["stage6_final", "stage7_prior"])
        for key in sorted({k[1:5] for k in R if k[0] == "TBSD-GA"}):
            print(f"\n### N={key[0]}, D={key[1]}, h={key[2]}, {dict(key[3]) or 'baseline'}\n")
            print(table(R, key, ["Trust-Safe-CST-RB+TH", "Trust-based", "TBSD-GA", "TBSD-GA+TH", "TrustBal-DE",
                                 "TrustBal-DE+TH"], range(100, 120), "Trust-Safe-CST-RB+TH"))
