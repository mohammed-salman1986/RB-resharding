"""Diagnostic replay for the SDE+TH exception at trust noise 0.10 (v5 review, item 5).

Replays stored runs exactly (same Config, same seeds; checked against results_v2/raw) and logs, per cycle 1..11,
what the stored records do not keep: shard sizes, total BFT capacity sum_k f(n_k), suspects (observed trust
< rho_t), detected / missed true attackers, false positives, and where the over-limit shards come from.
No new experimental condition is introduced. Output: results_v2/dev/sde_diag.json and
results_v2/tables/sde_exception_diag.md."""
from __future__ import annotations
import json
import os
import sys
from multiprocessing import Pool
import numpy as np

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hdshard import sim  # noqa: E402
from hdshard.config import Config  # noqa: E402
import resultsio as rio  # noqa: E402

AGENTS = {"Trust-Safe-CST-RB+TH": "RB", "Trust-Safe-CST+TH": "Hybrid", "SDE+TH": "SDE+TH", "SDE": "SDE"}
SETTINGS = [dict(), dict(trust_noise=0.05), dict(trust_noise=0.1)]
SEEDSETS = {"100-119": range(100, 120), "200-219": range(200, 220)}
STORED = {"SDE": ["stage8_sde"], "SDE+TH": ["stage8_sde", "stage9_confirm"],
          "Trust-Safe-CST-RB+TH": ["stage6_final", "stage9_confirm"], "Trust-Safe-CST+TH": ["stage6_final", "stage9_confirm"]}


def f(n):
    return (np.asarray(n) - 1) // 3


def one(job):
    agent, extra, seed = job
    cfg = Config(N=100, D=8, h=20, cycles=12, seed=seed, **extra)
    cap = {}
    orig_eval = sim.evaluate

    def ev(cfg_, net, alloc, phi):
        m = orig_eval(cfg_, net, alloc, phi)
        G = cap.get("G")
        d = net.dishonest
        sizes = np.bincount(alloc, minlength=cfg_.D)
        att = np.bincount(alloc[d], minlength=cfg_.D)
        if G is not None:
            sus = G < cfg_.rho_t
            miss = np.bincount(alloc[d & ~sus], minlength=cfg_.D)
            det = int((d & sus).sum()); fp = int((~d & sus).sum()); ns = int(sus.sum())
            sus_k = np.bincount(alloc[sus], minlength=cfg_.D)
        else:
            miss = sus_k = np.zeros(cfg_.D, int); det = fp = ns = -1
        over = att > f(sizes)
        cap.setdefault("rows", []).append(dict(
            min_size=int(sizes.min()), max_size=int(sizes.max()), capacity=int(f(sizes).sum()),
            suspects=ns, detected=det, missed=int(d.sum()) - det if det >= 0 else -1, false_pos=fp,
            sus_over_cap=int((sus_k > f(sizes)).sum()),
            over=int(over.sum()), max_excess=int((att - f(sizes)).max()),
            over_from_missed=int((over & (att - miss <= f(sizes))).sum()),   # would be within f without missed ones
            max_missed_shard=int(miss.max()), thr=m["throughput"]))
        return m

    factory = sim.AGENTS[agent]

    def fac(c, r):
        a = factory(c, r)
        orig = a.reshard

        def rs(obs):
            cap["G"] = np.array(obs.G, copy=True)
            return orig(obs)
        a.reshard = rs
        return a

    orig_trig = sim.risk_trigger

    def tr(cfg_, alloc, G, phi):
        cap["G"] = np.array(G, copy=True)
        return orig_trig(cfg_, alloc, G, phi)

    sim.evaluate, sim.AGENTS[agent], sim.risk_trigger = ev, fac, tr
    try:
        res = sim.run(cfg, agent)
    finally:
        sim.evaluate, sim.AGENTS[agent], sim.risk_trigger = orig_eval, factory, orig_trig
    rows = cap["rows"]
    return dict(agent=agent, extra=extra, seed=seed, rows=rows[1:],
                thr_check=[r["throughput"] for r in res["rows"]])


def main():
    jobs = [(a, e, s) for a in AGENTS for e in SETTINGS for ss in SEEDSETS.values() for s in ss
            if not (a == "SDE" and s >= 200) and not (a in ("Trust-Safe-CST+TH",) and False)]
    with Pool(int(os.environ.get("NPROC", os.cpu_count() or 2))) as p:
        out = p.map(one, jobs, chunksize=1)
    # exactness check against stored records
    stored = {}
    for a, stg in STORED.items():
        for r in rio.records(stg):
            if r["agent"] == a and r["kw"].get("N") == 100 and r["kw"].get("D") == 8 and r["kw"].get("h") == 20 \
                    and "onoff_period" not in r["kw"]:
                e = {k: v for k, v in r["kw"].items() if k == "trust_noise"}
                stored[(a, json.dumps(e, sort_keys=True), r["kw"]["seed"])] = [x["throughput"] for x in r["rows"]]
    mism = 0; checked = 0
    for o in out:
        k = (o["agent"], json.dumps(o["extra"], sort_keys=True), o["seed"])
        if k in stored:
            checked += 1
            if max(abs(x - y) for x, y in zip(stored[k], o["thr_check"])) > 1e-9:
                mism += 1
    os.makedirs(os.path.join(HERE, "results_v2", "dev"), exist_ok=True)
    json.dump(dict(runs=out, checked=checked, mismatches=mism),
              open(os.path.join(HERE, "results_v2", "dev", "sde_diag.json"), "w"))
    write_tables(out, checked, mism)


def write_tables(out, checked, mism):
    """Summary tables from the replay output (also callable with --tables-only, no replay)."""
    keys = ["min_size", "max_size", "capacity", "suspects", "detected", "missed", "false_pos", "sus_over_cap",
            "over", "max_excess", "over_from_missed", "max_missed_shard"]
    md = ["# SDE+TH exception at trust noise 0.10: diagnostic replay (100/8, h=20)", "",
          f"Exact replay check: {checked} runs compared with the stored records, {mism} mismatches.",
          "Means per cycle over cycles 1-11 and 20 seeds. capacity = sum_k floor((n_k-1)/3); suspects = observed "
          "trust < rho_t (with +TH: min over the last 6 episodes, after noise); missed = true attackers not suspected; "
          "sus_over_cap = shards per cycle whose estimated suspects exceed f(n_k) itself (not the margin cap f(n_k)-1); "
          "over_from_missed = over-limit shards that would be within f without their missed attackers.", ""]
    for sname, ss in SEEDSETS.items():
        for e in SETTINGS:
            lab = "sigma=" + str(e.get("trust_noise", 0))
            md += [f"## Seeds {sname}, {lab}", "", "| Method | " + " | ".join(keys) + " |",
                   "|---|" + "---|" * len(keys)]
            for a, nm in AGENTS.items():
                rs = [r for o in out if o["agent"] == a and o["extra"] == e and o["seed"] in ss for r in o["rows"]]
                if not rs:
                    continue
                md.append(f"| {nm} | " + " | ".join(f"{np.mean([r[k] for r in rs]):.2f}" for k in keys) + " |")
            md.append("")
    # attribution of over-limit shards to infeasible / feasible cycles (v10 review, item 1)
    md += ["## Where the over-limit shards occur (counts over 220 cycles = 20 seeds x cycles 1-11)", "",
           "infeasible = cycles whose estimated suspects exceed the total capacity sum_k f(n_k), so no allocation can "
           "keep every shard within f on estimated suspects; m0 = cycles with suspects > sum_k max(f(n_k)-1, 0), i.e. "
           "cycles in which RB/Hybrid use margin m = 0 (for SDE methods, which have no margin, the same count is shown "
           "for reference only).", "",
           "| Seeds | sigma | Method | infeasible | m0 | sus_over_cap (shards) | over (shards) | over in infeasible | "
           "over in feasible |", "|---|---|---|---|---|---|---|---|---|"]
    for sname, ss in SEEDSETS.items():
        for e in SETTINGS:
            for a, nm in AGENTS.items():
                rs = [r for o in out if o["agent"] == a and o["extra"] == e and o["seed"] in ss for r in o["rows"]]
                if not rs:
                    continue
                inf = [r for r in rs if r["suspects"] > r["capacity"]]
                m0 = sum(r["suspects"] > r["capacity"] - (r["min_size"] >= 4) * 8 for r in rs)
                ov = sum(r["over"] for r in rs); ovi = sum(r["over"] for r in inf)
                md.append(f"| {sname} | {e.get('trust_noise', 0)} | {nm} | {len(inf)} | {m0} | "
                          f"{sum(r['sus_over_cap'] for r in rs)} | {ov} | {ovi} | {ov - ovi} |")
    md += ["", "m0 assumes D = 8 shards with f(n_k) >= 1 (true for every allocation here, N_min = 4), so "
           "sum_k max(f(n_k)-1, 0) = capacity - 8.", ""]
    open(rio.table_path("sde_exception_diag.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


def tables_only():
    d = json.load(open(os.path.join(HERE, "results_v2", "dev", "sde_diag.json")))
    if isinstance(d, list):          # first version stored the runs only (exact replay: 420 checked, 0 mismatches)
        d = dict(runs=d, checked=420, mismatches=0)
    write_tables(d["runs"], d["checked"], d["mismatches"])


if __name__ == "__main__":
    tables_only() if "--tables-only" in sys.argv else main()
