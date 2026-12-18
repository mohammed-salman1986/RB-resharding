"""Analysis of the Ethereum-traffic experiment (spec page 6). Frozen with the plan before the batches are run.

   python3 revision/12_ethereum/analyze_eth.py batch2     # or batch1, pilot, raw2
Writes out/<batch>_tables.md, out/<batch>_per_run.csv, out/<batch>_per_cycle.csv, out/<batch>_comparisons.csv.

Unit of analysis: the run mean over decisions 1..11 (decision 0 is excluded from performance and kept in the
feasibility count). Throughput is divided by Random of the SAME source, case and seed (paper Sec. 5.4); a zero Random
throughput makes the ratio undefined (counted, not replaced). Within each source: RB - method, paired by seed, exact
two-sided Wilcoxon, Holm over the methods per (metric, case, batch), paired bootstrap 95% CI of the mean difference
(20,000 resamples, seed 20261217) and a moving-block bootstrap (blocks of 4 consecutive segments) because adjacent
seeds use adjacent time segments. Change between sources: (RB - m)_trace - (RB - m)_synthetic per seed, its own Holm
family per (metric, case, batch). Run-level breach indicator: Wilson 95% CI, exact McNemar RB vs method (orientation).
A difference in significance between the sources is not by itself read as a change of ranking."""
import csv, json, os, sys
from collections import defaultdict
from common_eth import *                                          # noqa
import numpy as np
sys.path.insert(0, os.path.join(ROOT, "revision"))
from hdshard_v3.grid import load
from hdshard_v3.stats import wilcoxon_exact
from report_tables import holm
from run_level import wilson, mcnemar_exact
from common_analysis import pfmt

REF = "Trust-Safe-CST-RB+TH"
NAME = {REF: "RB", "Trust-Safe-CST+TH": "Hybrid", "Trust-Safe-CST-RC+TH": "RC"}
STAGES1 = ["stage6_final", "stage7_prior", "stage7_drl", "stage7_smart200", "stage8_sde"]
STAGES2 = ["stage9_confirm"]
# metric: (row field, lower is better)
MET = {"thr_rel": ("throughput", False), "over": ("corrupted_frac", True), "cst": ("cst_ratio", True),
       "moved": ("moved", True), "dec_s": ("infer_s", True), "train_s": ("train_s", True),
       "max_att": ("max_att_shard", True), "excess": ("excess", True), "hon_over": ("honest_in_over", True),
       "aff_tx": ("affected_tx", True)}
MAIN = ["thr_rel", "over", "cst", "moved"]


def case_of(N, D, h, noise, period):
    for c, v in CASES.items():
        if (v["N"], v["D"], v["h"], v.get("trust_noise", 0.0), v.get("onoff_period", 0)) == (N, D, h, noise, period):
            return c


def run_means(rows):
    r = rows[1:]
    m = {k: float(np.mean([x[f] for x in r])) for k, (f, _) in MET.items()}
    m["thr"] = m.pop("thr_rel")
    m["anyrun"] = int(any(x["any_corrupted"] for x in r))
    m["infeasible"] = int(sum(1 for x in rows if x.get("log_feasible") is not None and not x["log_feasible"]))
    m["volume"] = float(np.mean([x["traffic_volume"] for x in r])) if "traffic_volume" in r[0] else float("nan")
    return m


def load_trace(which):
    R = {}
    for r in load(os.path.join(HERE, f"eth_{which}.jsonl")):
        if r["status"] != "ok":
            continue
        k = r["kw"]; c = case_of(k["N"], k["D"], k["h"], k.get("trust_noise", 0.0), k.get("onoff_period", 0))
        R[(r["agent"], c, k["seed"])] = dict(run_means(r["rows"]), rows=r["rows"])
    return R


def load_synth(stages, seeds):
    sys.path.insert(0, ROOT)
    R = {}
    for st in stages:
        for l in open(os.path.join(ROOT, "results_v2", "raw", st + ".jsonl")):
            r = json.loads(l)
            if r.get("status", "ok") != "ok":
                continue
            c = json.loads(r["cfg"])
            if c["cycles"] != 12 or c["extra"] or c.get("epochs", 30) != 30 or c["seed"] not in seeds:
                continue
            case = case_of(c["N"], c["D"], c["h"], c["trust_noise"], c["onoff_period"])
            if case:
                R.setdefault((r["agent"], case, c["seed"]), run_means(r["rows"]))
    return R


def boot(d, B=20000, seed=20261217, block=1):
    r = np.random.default_rng(seed); n = len(d)
    if block == 1:
        m = d[r.integers(0, n, (B, n))].mean(1)
    else:
        starts = r.integers(0, n - block + 1, (B, int(np.ceil(n / block))))
        idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(B, -1)[:, :n]
        m = d[idx].mean(1)
    return np.percentile(m, [2.5, 97.5])


def values(R, methods, case, seeds, metric):
    """{method: array over seeds} with thr divided by Random of the same source/case/seed; None if incomplete."""
    out, undefined = {}, 0
    for a in methods:
        v = []
        for s in seeds:
            x = R.get((a, case, s))
            if x is None:
                v = None; break
            if metric == "thr_rel":
                rd = R.get(("Random", case, s))
                if rd is None or rd["thr"] == 0:
                    undefined += 1; v.append(np.nan); continue
                v.append(x["thr"] / rd["thr"])
            else:
                v.append(x[metric])
        if v is not None:
            out[a] = np.array(v, float)
    return out, undefined


def main(which):
    methods = {"batch1": BATCH1_METHODS, "batch2": BATCH2_METHODS, "pilot": PILOT_METHODS, "conn2": BATCH2_METHODS,
               "conn1": BATCH1_METHODS, "connpilot": PILOT_METHODS,
               "bfs2": BATCH2_METHODS, "bfs1": BATCH1_METHODS, "bfspilot": PILOT_METHODS,
               "raw2": [m for m in BATCH2_METHODS if m not in ("HD-Shard-Full+TH", "PN-DQN-Full+TH")]}[which]
    seeds = {"batch1": BATCH1_SEEDS, "batch2": BATCH2_SEEDS, "pilot": DEV_SEEDS, "raw2": BATCH2_SEEDS,
             "conn2": BATCH2_SEEDS, "conn1": BATCH1_SEEDS, "connpilot": DEV_SEEDS,
             "bfs2": BATCH2_SEEDS, "bfs1": BATCH1_SEEDS, "bfspilot": DEV_SEEDS}[which]
    cases = PILOT_CASES if "pilot" in which else list(CASES)
    TR = load_trace(which)
    SY = load_synth(STAGES1 if which in ("batch1", "conn1", "bfs1") else STAGES2, set(seeds)) if "pilot" not in which else {}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    md = [f"# Ethereum traffic vs synthetic traffic - {which} (seeds {seeds[0]}-{seeds[-1]})", "",
          "Run means over decisions 1-11; throughput / Random of the same source, case and seed. RB - method: "
          "positive is better for throughput, negative is better for the other metrics. CI: paired bootstrap 95% "
          "(block-bootstrap CI with blocks of 4 adjacent segments in the CSV). Holm per (metric, case) over methods.", ""]
    comp = []
    for c in cases:
        md += [f"## Case {c}: {CASES[c]}", ""]
        srcs = [("trace", TR)] + ([("synthetic", SY)] if SY else [])
        for metric in MAIN:
            per = {}
            for src, R in srcs:
                V, undef = values(R, methods, c, seeds, metric)
                if REF not in V:
                    continue
                others = [a for a in V if a != REF]
                diffs = {a: V[REF] - V[a] for a in others}
                ps = [wilcoxon_exact(V[REF][~np.isnan(d)], V[a][~np.isnan(d)])[1] for a, d in diffs.items()]
                ph = holm(np.array(ps)) if ps else []
                for (a, d), p in zip(diffs.items(), ph):
                    dd = d[~np.isnan(d)]
                    lo, hi = boot(dd); blo, bhi = boot(dd, block=4)
                    per[(src, a)] = d
                    comp.append(dict(batch=which, case=c, metric=metric, source=src, method=NAME.get(a, a),
                                     mean_ref=float(np.nanmean(V[REF])), mean_method=float(np.nanmean(V[a])),
                                     diff=float(dd.mean()), lo=lo, hi=hi, block_lo=blo, block_hi=bhi, holm_p=p,
                                     n=len(dd), undefined_ratio=undef))
            if SY:                                                    # change of the difference between sources
                ms = [a for a in methods if a != REF and ("trace", a) in per and ("synthetic", a) in per]
                ch = {a: per[("trace", a)] - per[("synthetic", a)] for a in ms}
                ps = [wilcoxon_exact(np.nan_to_num(ch[a]), np.zeros(len(ch[a])))[1] for a in ms]
                ph = holm(np.array(ps)) if ps else []
                for a, p in zip(ms, ph):
                    dd = ch[a][~np.isnan(ch[a])]
                    lo, hi = boot(dd); blo, bhi = boot(dd, block=4)
                    comp.append(dict(batch=which, case=c, metric=metric, source="change", method=NAME.get(a, a),
                                     mean_ref=np.nan, mean_method=np.nan, diff=float(dd.mean()), lo=lo, hi=hi,
                                     block_lo=blo, block_hi=bhi, holm_p=p, n=len(dd), undefined_ratio=0))
        # table per case
        md += ["| method | source | thr/Random | RB-m thr [CI] (Holm p) | over-limit % | RB-m over [CI] (Holm p) | "
               "change thr | change over | runs >=1 breach [Wilson] | CST | moved |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for a in methods:
            for src, R in [("trace", TR)] + ([("synthetic", SY)] if SY else []):
                V = {m: values(R, [a, REF], c, seeds, m)[0] for m in ("thr_rel", "over", "cst", "moved")}
                if a not in V["over"]:
                    continue
                g = lambda m, s=src: next((x for x in comp if x["case"] == c and x["metric"] == m and x["source"] == s and x["method"] == NAME.get(a, a)), None)
                ch = lambda m: next((x for x in comp if x["case"] == c and x["metric"] == m and x["source"] == "change" and x["method"] == NAME.get(a, a)), None)
                f = lambda x, sc=1: "" if x is None else f"{sc * x['diff']:+.3f} [{sc * x['lo']:+.3f}, {sc * x['hi']:+.3f}] ({pfmt(x['holm_p'])})"
                fc = lambda x, sc=1: "" if x is None or src != "trace" else f"{sc * x['diff']:+.3f} ({pfmt(x['holm_p'])})"
                k = sum(R[(a, c, s)]["anyrun"] for s in seeds if (a, c, s) in R); n = sum(1 for s in seeds if (a, c, s) in R)
                wl, wh = wilson(k, n)
                md.append(f"| {NAME.get(a, a)} | {src} | {np.nanmean(V['thr_rel'][a]):.3f} | {f(g('thr_rel'))} | {100 * np.mean(V['over'][a]):.2f} | "
                          f"{f(g('over'), 100)} | {fc(ch('thr_rel'))} | {fc(ch('over'), 100)} | {k}/{n} [{wl:.2f}, {wh:.2f}] | "
                          f"{np.mean(V['cst'][a]):.3f} | {np.mean(V['moved'][a]):.3f} |")
        md.append("")
    # damage, feasibility, times, load (trace)
    md += ["## Damage, feasibility, time and load (trace source)", "",
           "| case | method | max attackers/shard | excess | honest in over-limit | tx in over-limit | infeasible decisions/run | decision s | train s | model throughput | load (upper-triangle volume) |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in cases:
        for a in methods:
            X = [TR[(a, c, s)] for s in seeds if (a, c, s) in TR]
            if X:
                mm = lambda k: np.mean([x[k] for x in X])
                md.append(f"| {c} | {NAME.get(a, a)} | {mm('max_att'):.2f} | {mm('excess'):.2f} | {mm('hon_over'):.2f} | {mm('aff_tx'):.3f} | "
                          f"{mm('infeasible'):.2f} | {mm('dec_s'):.3f} | {mm('train_s'):.2f} | {mm('thr'):.3f} | {mm('volume'):,.0f} |")
    # McNemar RB vs method on the run-level indicator
    md += ["", "## Run-level breach indicator, RB vs method (exact McNemar, uncorrected, orientation only)", "",
           "| case | method | source | RB only | method only | p |", "|---|---|---|---|---|---|"]
    for c in cases:
        for a in methods:
            if a == REF: continue
            for src, R in [("trace", TR)] + ([("synthetic", SY)] if SY else []):
                pairs = [(R[(REF, c, s)]["anyrun"], R[(a, c, s)]["anyrun"]) for s in seeds if (REF, c, s) in R and (a, c, s) in R]
                if pairs:
                    b = sum(1 for x, y in pairs if x and not y); d = sum(1 for x, y in pairs if y and not x)
                    md.append(f"| {c} | {NAME.get(a, a)} | {src} | {b} | {d} | {pfmt(mcnemar_exact(b, d))} |")
    # adjacency check: lag-1 correlation of RB - Hybrid over-limit difference across consecutive segments
    md += ["", "## Correlation of consecutive time segments (RB - Hybrid, over-limit, trace)", ""]
    for c in cases:
        V, _ = values(TR, [REF, "Trust-Safe-CST+TH"], c, seeds, "over")
        if len(V) == 2:
            d = V[REF] - V["Trust-Safe-CST+TH"]
            r1 = np.corrcoef(d[:-1], d[1:])[0, 1] if d.std() > 0 else float("nan")
            md.append(f"- case {c}: lag-1 correlation {r1:+.2f}")
    open(os.path.join(HERE, "out", f"{which}_tables.md"), "w").write("\n".join(md) + "\n")
    with open(os.path.join(HERE, "out", f"{which}_comparisons.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(comp[0])); w.writeheader(); w.writerows(comp)
    with open(os.path.join(HERE, "out", f"{which}_per_run.csv"), "w", newline="") as fh:
        w = csv.writer(fh); keys = ["thr", "over", "anyrun", "cst", "moved", "dec_s", "train_s", "max_att", "excess", "hon_over", "aff_tx", "infeasible", "volume"]
        w.writerow(["source", "case", "seed", "method"] + keys)
        for src, R in [("trace", TR)] + ([("synthetic", SY)] if SY else []):
            for (a, c, s), x in sorted(R.items(), key=lambda kv: str(kv[0])):
                w.writerow([src, c, s, a] + [x[k] for k in keys])
    with open(os.path.join(HERE, "out", f"{which}_per_cycle.csv"), "w", newline="") as fh:
        w = csv.writer(fh); f = ["cycle", "throughput", "corrupted_frac", "any_corrupted", "cst_ratio", "moved", "traffic_volume", "phi_sha"]
        w.writerow(["case", "seed", "method"] + f)
        for (a, c, s), x in sorted(TR.items(), key=lambda kv: str(kv[0])):
            for r in x["rows"]:
                w.writerow([c, s, a] + [r.get(k) for k in f])
    print("\n".join(md[:60]))


if __name__ == "__main__":
    main(sys.argv[1])
