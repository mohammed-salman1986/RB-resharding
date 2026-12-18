"""Item 11 analysis, version 2 (revision of 18 Dec 2026). The frozen analysis (analyze_baselines2026.py) and its
outputs are kept unchanged; this version writes to out_v2/.
   python3 revision/11_baselines2026/analyze_baselines2026_v2.py

Steps
1. Filter: only the 8 active methods (methods2026.ACTIVE: Random + RB + 6 competitors) from baselines2026.jsonl.
   FT-DPP+TH / FT-DPP-half+TH (excluded, change 2) and ftdpp_before_fix.jsonl (superseded, change 1) are not used.
2. Completeness: 2,880 unique keys = 8 methods x 9 settings x 40 seeds 1200-1239, status ok, 12 cycles each; cycle 0 is
   excluded from every mean (cycles 1-11). Pairs (RB, competitor, Random of the same setting and seed) are checked
   BEFORE the seed intersection; any missing pair or invalid denominator (Random throughput <= 0) is logged.
3. Statistics (as in the frozen plan): per setting and metric, paired difference RB - competitor per seed, seed-bootstrap
   95% CI of the mean difference (20,000 resamples, seed 20261217), exact Wilcoxon signed-rank, Holm on the 6 raw p
   values of the family. Metrics: throughput / Random, over-limit %, moved %. 9 x 3 = 27 families, 162 comparisons.
   Sensitivity: the frozen correction (Holm over the 8 competitors incl. the two FT-DPP versions, from out_baselines2026.csv)
   and the decisions it gives, side by side.
4. Outputs: out_v2/comparisons.csv (+ .md), summary.md, damage.md, completeness.md, sensitivity_holm.csv/.md."""
import csv, json, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import numpy as np                                                    # noqa: E402
from common_analysis import per_run, boot, pfmt                       # noqa: E402
from report_tables import holm                                        # noqa: E402
from hdshard_v3.stats import wilcoxon_exact                           # noqa: E402
from methods2026 import ACTIVE, COMPETITORS, REF, NORMALISER, LABEL, EXCLUDED  # noqa: E402
from run_baselines2026 import SETTINGS, SEEDS                         # noqa: E402

OUT = os.path.join(HERE, "out_v2"); os.makedirs(OUT, exist_ok=True)
TAGS = list(SETTINGS)
METRICS = [("thr_rel", "throughput / Random", 3), ("over", "over-limit %", 2), ("moved", "moved %", 1)]
ALPHA = 0.05

# 1. filter -------------------------------------------------------------------------------------------------------
recs = [json.loads(l) for l in open(os.path.join(HERE, "baselines2026.jsonl")) if l.strip()]
n_all = len(recs)
excl = [r for r in recs if r["agent"] in EXCLUDED]
act = [r for r in recs if r["agent"] in ACTIVE]
other = [r for r in recs if r["agent"] not in ACTIVE and r["agent"] not in EXCLUDED]
# 2. completeness -------------------------------------------------------------------------------------------------
log = []
keys = Counter(r["key"] for r in act)
dups = [k for k, c in keys.items() if c > 1]
bad_status = [r["key"] for r in act if r["status"] != "ok"]
bad_cycles = [r["key"] for r in act if len(r["rows"]) != 12 or [y["cycle"] for y in r["rows"]] != list(range(12))]
expected = {(t, a, s) for t in TAGS for a in ACTIVE for s in SEEDS}
got = {(r["tag"], r["agent"], r["seed"]) for r in act if r["status"] == "ok"}
missing = sorted(expected - got); extra = sorted(got - expected)
D = {}
for r in act:
    if r["status"] == "ok":
        D.setdefault(r["tag"], {}).setdefault(r["agent"], {})[r["seed"]] = per_run(r)   # cycles 1-11
bad_den = []
for t in TAGS:
    for s, v in D[t][NORMALISER].items():
        if not v["thr"] > 0:
            bad_den.append((t, s, v["thr"]))
    for a in D[t]:
        for s, v in D[t][a].items():
            if s in D[t][NORMALISER] and D[t][NORMALISER][s]["thr"] > 0:
                v["thr_rel"] = v["thr"] / D[t][NORMALISER][s]["thr"]
pairs_missing = []
for t in TAGS:
    for a in COMPETITORS:
        for s in SEEDS:
            ok = all(s in D[t].get(m, {}) and "thr_rel" in D[t][m][s] for m in (REF, a))
            if not ok:
                pairs_missing.append((t, a, s))
comp = ["# Item 11 v2 — completeness", "",
        f"- records in baselines2026.jsonl: {n_all} (active {len(act)}, excluded FT-DPP versions {len(excl)}, other {len(other)})",
        f"- ftdpp_before_fix.jsonl: not read (superseded runs; not counted)",
        f"- unique active keys: {len(keys)} (expected 2,880 = 8 x 9 x 40); duplicates: {len(dups)}",
        f"- status not ok: {len(bad_status)}; runs without exactly cycles 0-11: {len(bad_cycles)}",
        f"- missing (setting, method, seed): {len(missing)}; unexpected: {len(extra)}",
        f"- invalid denominators (Random throughput <= 0): {len(bad_den)}",
        f"- incomplete pairs (RB, competitor, Random) before the seed intersection: {len(pairs_missing)}",
        "- means use cycles 1-11 (cycle 0 excluded)", "", "| setting | " + " | ".join(LABEL[a] for a in ACTIVE) + " |", "|---|" + "---|" * len(ACTIVE)]
for t in TAGS:
    comp.append(f"| {t} | " + " | ".join(str(len(D[t].get(a, {}))) for a in ACTIVE) + " |")
for x in missing[:20] + pairs_missing[:20] + bad_den[:20]:
    comp.append(f"- {x}")
open(os.path.join(OUT, "completeness.md"), "w").write("\n".join(comp) + "\n")
assert len(keys) == 2880 and not dups and not bad_status and not bad_cycles and not missing and not bad_den and not pairs_missing, "\n".join(comp)
# 3. statistics ---------------------------------------------------------------------------------------------------
rows = []
for t in TAGS:
    seeds = sorted(set.intersection(*[set(D[t][m]) for m in [REF, NORMALISER] + COMPETITORS]))
    for k, _, _ in METRICS:
        fam = []
        for a in COMPETITORS:
            x = np.array([D[t][REF][s][k] for s in seeds]); y = np.array([D[t][a][s][k] for s in seeds])
            mu, lo, hi = boot(x - y)
            fam.append(dict(setting=t, method=a, metric=k, n=len(seeds), mean_method=y.mean(), mean_ref=x.mean(),
                            diff=mu, ci_low=lo, ci_high=hi, p_raw=wilcoxon_exact(x, y)[1]))
        for f, q in zip(fam, holm(np.array([f["p_raw"] for f in fam]))):
            f["p_holm6"] = float(q)
            f["sig"] = int(q < ALPHA)
            better = f["diff"] > 0 if k == "thr_rel" else f["diff"] < 0      # RB better: higher thr, lower over/moved
            f["verdict"] = ("RB better" if better else "RB worse") if f["sig"] else "n.s."
        rows += fam
assert len(rows) == 162 and len({(r["setting"], r["metric"]) for r in rows}) == 27
with open(os.path.join(OUT, "comparisons.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# sensitivity: frozen correction (8 competitors) from the frozen output
old = {(r["group"], r["method"], r["metric"]): r for r in csv.DictReader(open(os.path.join(HERE, "out_baselines2026.csv")))}
sens = [["setting", "method", "metric", "p_raw_v2", "p_raw_frozen", "p_holm6", "p_holm8_frozen", "sig6", "sig8", "changed"]]
changed = 0
for r in rows:
    o = old[(r["setting"], r["method"], r["metric"])]
    s8 = int(float(o["p_holm"]) < ALPHA)
    ch = int(s8 != r["sig"]); changed += ch
    sens.append([r["setting"], r["method"], r["metric"], f"{r['p_raw']:.6g}", o["p"], f"{r['p_holm6']:.6g}", o["p_holm"], r["sig"], s8, ch])
    assert abs(float(o["p"]) - r["p_raw"]) < 1e-12 * max(1, r["p_raw"]), "raw p differs from frozen analysis"
with open(os.path.join(OUT, "sensitivity_holm.csv"), "w", newline="") as fh:
    csv.writer(fh).writerows(sens)
open(os.path.join(OUT, "sensitivity_holm.md"), "w").write(
    "# Holm correction: 6 competitors (v2, primary) vs 8 competitors (frozen, incl. FT-DPP versions)\n\n"
    f"Raw p values identical in all 162 comparisons. Significance decisions at {ALPHA} that differ: {changed} of 162.\n")
# tables ------------------------------------------------------------------------------------------------------------
def mean(t, a, k): return np.mean([D[t][a][s][k] for s in D[t][a]])
md = ["# Item 11 v2 — RB vs each competitor (seeds 1200-1239, cycles 1-11; Holm over 6 competitors per setting x metric)", ""]
for t in TAGS:
    md += [f"## {t}", "", "| method | " + " | ".join(h for _, h, _ in METRICS) + " | " + " | ".join(f"RB − method, {h} [95% CI] (Holm p)" for _, h, _ in METRICS) + " |",
           "|---|" + "---|" * 6, f"| RB | " + " | ".join(f"{mean(t, REF, k):.{p}f}" for k, _, p in METRICS) + " | – | – | – |"]
    for a in COMPETITORS:
        cells = [f"{mean(t, a, k):.{p}f}" for k, _, p in METRICS]
        cmp = []
        for k, _, p in METRICS:
            r = next(r for r in rows if r["setting"] == t and r["method"] == a and r["metric"] == k)
            cmp.append(f"{r['diff']:+.{p}f} [{r['ci_low']:+.{p}f}, {r['ci_high']:+.{p}f}] ({pfmt(r['p_holm6'])})")
        md.append(f"| {LABEL[a]} | " + " | ".join(cells) + " | " + " | ".join(cmp) + " |")
    md.append("")
open(os.path.join(OUT, "comparisons.md"), "w").write("\n".join(md) + "\n")
summ = ["# Item 11 v2 — summary (means over seeds 1200-1239, cycles 1-11)", ""]
for k, h, p in METRICS + [("gap", "shard size gap (max-min)", 1), ("decide", "decision time per cycle (s)", 3),
                          ("maxatt", "max attackers in one shard", 1), ("hon", "honest nodes in over-limit shards", 1)]:
    summ += [f"## {h}", "", "| method | " + " | ".join(TAGS) + " |", "|---|" + "---|" * len(TAGS)]
    for a in [REF] + COMPETITORS:
        summ.append(f"| {LABEL[a]} | " + " | ".join(f"{mean(t, a, k):.{p}f}" for t in TAGS) + " |")
    summ.append("")
summ += ["## RB vs each competitor over the 9 settings (Holm-6 p < 0.05): RB better / n.s. / RB worse", "",
         "| method | throughput | over-limit | moved |", "|---|---|---|---|"]
for a in COMPETITORS:
    c = []
    for k, _, _ in METRICS:
        v = Counter(r["verdict"] for r in rows if r["method"] == a and r["metric"] == k)
        c.append(f"{v['RB better']} / {v['n.s.']} / {v['RB worse']}")
    summ.append(f"| {LABEL[a]} | " + " | ".join(c) + " |")
open(os.path.join(OUT, "summary.md"), "w").write("\n".join(summ) + "\n")
print("\n".join(comp[:10])); print(f"Holm decisions changed vs frozen 8-competitor correction: {changed}/162")
print("\n".join(summ[-9:]))
