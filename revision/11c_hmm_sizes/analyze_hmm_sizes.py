"""Item 11c analysis (frozen with plan_hmm_sizes.md).  python3 revision/11c_hmm_sizes/analyze_hmm_sizes.py
-> out_hmm_sizes.md, comparisons.csv, per_run.csv, completeness.md"""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import numpy as np                                                    # noqa: E402
from common_analysis import per_run, boot, pfmt                       # noqa: E402
from report_tables import holm                                        # noqa: E402
from hdshard_v3.stats import wilcoxon_exact                           # noqa: E402
from run_hmm_sizes import SETTINGS, SEEDS, METHODS                    # noqa: E402

RB, H, HS, RND = "Trust-Safe-CST-RB+TH", "HMMShard+TH", "HMMShard-swap+TH", "Random"
CONTRASTS = [(HS, H, "swap - original"), (RB, HS, "RB - swap"), (RB, H, "RB - original")]
METRICS = [("thr_rel", "throughput / Random", 3), ("over", "over-limit %", 2), ("moved", "moved %", 1)]
recs = [json.loads(l) for l in open(os.path.join(HERE, "hmm_sizes.jsonl")) if l.strip()]
ok = [r for r in recs if r["status"] == "ok"]; fail = [r for r in recs if r["status"] != "ok"]
D = {}
for r in ok:
    v = per_run(r)
    x = r["rows"][1:]
    v["cap"] = float(np.mean([sum(y["shard_f"]) for y in x]))
    v["nmin"] = float(np.mean([min(y["shard_n"]) for y in x])); v["nmax"] = float(np.mean([max(y["shard_n"]) for y in x]))
    sw = [y["log_swaps"] for y in x if y.get("log_swaps") is not None]
    v["swaps"] = float(np.mean(sw)) if sw else float("nan")
    sk = [y["log_skipped"] for y in x if y.get("log_skipped") is not None]
    v["skipped"] = float(np.mean(sk)) if sk else float("nan")
    # size check: the swap version must keep the initial sizes in every cycle
    v["sizes_kept"] = all(y["shard_n"] == r["rows"][0]["shard_n"] for y in r["rows"])
    D.setdefault(r["tag"], {}).setdefault(r["agent"], {})[r["seed"]] = v
for t in D:
    for a in D[t]:
        for s, v in D[t][a].items():
            v["thr_rel"] = v["thr"] / D[t][RND][s]["thr"]
exp = len(METHODS) * len(SETTINGS) * len(SEEDS)
sk_bad = sum(1 for t in D for s, v in D[t].get(HS, {}).items() if not v["sizes_kept"])
open(os.path.join(HERE, "completeness.md"), "w").write(
    f"# Item 11c — completeness\n\nExpected {exp} runs, ok {len(ok)}, failed {len(fail)}.\n"
    f"Swap version: runs whose shard sizes changed in any cycle: {sk_bad} of {sum(len(D[t].get(HS, {})) for t in D)} "
    f"(plus the per-swap assertion inside the code).\n" + "".join(f"- FAILED {r['key']}: {r['status'].splitlines()[-1]}\n" for r in fail))
comp = []
for t in SETTINGS:
    for m, lab, nd in METRICS:
        ps, rows = [], []
        for a, b, name in CONTRASTS:
            va = np.array([D[t][a][s][m] for s in SEEDS]); vb = np.array([D[t][b][s][m] for s in SEEDS])
            mean, lo, hi = boot(va - vb)
            ps.append(wilcoxon_exact(va, vb)[1]); rows.append(dict(setting=t, metric=m, contrast=name, mean_a=va.mean(), mean_b=vb.mean(), diff=mean, lo=lo, hi=hi))
        for r, p, pr in zip(rows, holm(np.array(ps)), ps):
            r.update(p_raw=pr, holm_p=p); comp.append(r)
with open(os.path.join(HERE, "comparisons.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(comp[0])); w.writeheader(); w.writerows(comp)
with open(os.path.join(HERE, "per_run.csv"), "w", newline="") as fh:
    keys = ["thr", "thr_rel", "over", "moved", "gap", "cap", "nmin", "nmax", "maxatt", "hon", "swaps", "skipped", "sizes_kept"]
    w = csv.writer(fh); w.writerow(["setting", "method", "seed"] + keys)
    for t in SETTINGS:
        for a in METHODS:
            for s in SEEDS: w.writerow([t, a, s] + [D[t][a][s][k] for k in keys])
g = lambda t, m, c: next(x for x in comp if x["setting"] == t and x["metric"] == m and x["contrast"] == c)
L = ["# Item 11c — diagnostic: size-preserving HMMShard (seeds 1400-1439, 9 settings, cycles 1-11)", "",
     "Means over 40 seeds. Capacity = sum of f(n_k) over shards. Contrasts: difference of means [95% paired bootstrap CI] "
     "(Holm over the 3 contrasts per setting x metric). Over-limit and moved in percentage points.", "",
     "## Sizes, capacity and damage", "", "| setting | method | size gap | min size | max size | capacity sum f(n_k) | max att/shard | honest in over-limit | swaps/decision | skipped |",
     "|---|---|---|---|---|---|---|---|---|---|"]
for t in SETTINGS:
    for a in [RB, H, HS]:
        mm = lambda k: np.nanmean([D[t][a][s][k] for s in SEEDS])
        L.append(f"| {t} | {a} | {mm('gap'):.1f} | {mm('nmin'):.1f} | {mm('nmax'):.1f} | {mm('cap'):.2f} | {mm('maxatt'):.2f} | {mm('hon'):.2f} | "
                 + (f"{mm('swaps'):.1f} | {mm('skipped'):.2f} |" if a == HS else "- | - |"))
for m, lab, nd in METRICS:
    sc = 1
    L += ["", f"## {lab}", "", "| setting | RB | HMMShard | HMMShard-swap | swap - original [CI] (Holm p) | RB - swap [CI] (Holm p) | RB - original [CI] (Holm p) |", "|---|---|---|---|---|---|---|"]
    for t in SETTINGS:
        f = lambda c: (lambda x: f"{x['diff']:+.{nd}f} [{x['lo']:+.{nd}f}, {x['hi']:+.{nd}f}] ({pfmt(x['holm_p'])})")(g(t, m, c))
        mean = lambda a: f"{np.mean([D[t][a][s][m] for s in SEEDS]):.{nd}f}"
        L.append(f"| {t} | {mean(RB)} | {mean(H)} | {mean(HS)} | {f('swap - original')} | {f('RB - swap')} | {f('RB - original')} |")
# gap closed
L += ["", "## Share of the RB - HMMShard gap closed by the swap version (means; descriptive; negative = gap widened)", "", "| setting | throughput | over-limit |", "|---|---|---|"]
for t in SETTINGS:
    def share(m):
        o, s_ = g(t, m, "RB - original")["diff"], g(t, m, "RB - swap")["diff"]
        if g(t, m, "RB - original")["holm_p"] >= 0.05:
            return "- (RB - original n.s.)"
        return f"{100 * (1 - s_ / o):.0f}%"
    L.append(f"| {t} | {share('thr_rel')} | {share('over')} |")
tal = {}
for x in comp:
    better = (x["diff"] > 0) if x["metric"] == "thr_rel" else (x["diff"] < 0)
    tal.setdefault((x["contrast"], x["metric"]), []).append("n.s." if x["holm_p"] >= 0.05 else ("a better" if better else "a worse"))
L += ["", "## Tally (Holm < 0.05): first-named better / n.s. / worse", "", "| contrast | throughput | over-limit | moved |", "|---|---|---|---|"]
for _, _, c in CONTRASTS:
    L.append(f"| {c} | " + " | ".join("/".join(str(tal[(c, m)].count(v)) for v in ("a better", "n.s.", "a worse")) for m, _, _ in METRICS) + " |")
open(os.path.join(HERE, "out_hmm_sizes.md"), "w").write("\n".join(L) + "\n"); print(open(os.path.join(HERE, "completeness.md")).read()); print("\n".join(L))
