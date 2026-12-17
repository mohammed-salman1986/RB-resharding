"""Spec step 6: does the 'sacrificial shard' seen in development (v1 code, 100/8, h=20, seeds 0-9,
HD-Shard+TH with the TbDd reward) reproduce with the v2-audited code?
Sacrificial shard = a cycle where one shard holds at least half of all attackers (>= 10 of 20).
Writes results_v2/dev/sacrificial_check.json and .md (v1 numbers read from results_v1/diagnose_100x8.json)."""
from __future__ import annotations
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from diagnose import diagnose               # noqa: E402
from hdshard.config import Config           # noqa: E402
from hdshard.version import CODE_VERSION    # noqa: E402

AGENTS = ["HD-Shard+TH", "Trust-based"]
SEEDS = range(10)
THRESH = 10


def one(args):
    a, s = args
    return a, s, diagnose(Config(N=100, D=8, h=20, cycles=12, seed=s), a)[1:]


def summ(rows):
    mx = [max(r["true_k"]) for r in rows]
    return dict(thr=float(np.mean([r["throughput"] for r in rows])), over_shards=int(sum(r["over"] for r in rows)),
                max_att_in_one_shard=int(max(mx)), sacrificial_cycles=int(sum(m >= THRESH for m in mx)),
                detected=int(sum(r["causes"].count("detected") for r in rows)),
                undetected=int(sum(r["causes"].count("undetected") for r in rows)))


def main():
    with Pool(4) as p:
        res = p.map(one, [(a, s) for a in AGENTS for s in SEEDS])
    v1 = json.load(open(os.path.join(HERE, "results_v1", "diagnose_100x8.json")))
    out, md = {}, [f"# Sacrificial-shard check: v1 development observation vs code {CODE_VERSION}", "",
                   f"100/8, h=20, seeds 0-9, 11 cycles each (cycle 0 excluded). Sacrificial cycle = one shard holds >= {THRESH} of the 20 attackers.", "",
                   "| Agent | seed | v1 max attackers in one shard | v1 sacrificial cycles | v1 over-limit shards | v2 max | v2 sacrificial cycles | v2 over-limit shards |",
                   "|---|---|---|---|---|---|---|---|"]
    for a, s, rows in res:
        n2 = summ(rows)
        k = f"{a}|{s}"
        n1 = summ(v1[k]) if k in v1 else None
        out[k] = dict(v2=n2, v1=n1)
        f1 = (f"{n1['max_att_in_one_shard']} | {n1['sacrificial_cycles']} | {n1['over_shards']}" if n1 else "- | - | -")
        md.append(f"| {a} | {s} | {f1} | {n2['max_att_in_one_shard']} | {n2['sacrificial_cycles']} | {n2['over_shards']} |")
    tot = lambda a, v: sum(out[f"{a}|{s}"][v]["sacrificial_cycles"] for s in SEEDS if out[f"{a}|{s}"][v])
    seeds_with = lambda a, v: sum(1 for s in SEEDS if out[f"{a}|{s}"][v] and out[f"{a}|{s}"][v]["sacrificial_cycles"] > 0)
    md += ["", "| Agent | v1 seeds with a sacrificial shard | v1 sacrificial cycles | v2 seeds | v2 cycles |", "|---|---|---|---|---|"]
    md += [f"| {a} | {seeds_with(a, 'v1')} | {tot(a, 'v1')} | {seeds_with(a, 'v2')} | {tot(a, 'v2')} |" for a in AGENTS]
    json.dump(out, open(os.path.join(HERE, "results_v2", "dev", "sacrificial_check.json"), "w"), indent=1)
    open(os.path.join(HERE, "results_v2", "dev", "sacrificial_check.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
