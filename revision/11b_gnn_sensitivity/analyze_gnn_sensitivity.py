"""Item 11b analysis.   python3 revision/11b_gnn_sensitivity/analyze_gnn_sensitivity.py  ->  out_gnn_sensitivity.md/.csv"""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np                                                    # noqa: E402
from common_analysis import load, table, boot, pfmt                   # noqa: E402
from report_tables import holm                                        # noqa: E402
from hdshard_v3.stats import wilcoxon_exact                           # noqa: E402
from run_gnn_sensitivity import VARIANTS, VARIANTS_ADDENDUM, SETTINGS, SEEDS             # noqa: E402

R, bad = load(os.path.join(HERE, "gnn_sensitivity.jsonl"))
M = table(R)
RB, REFV = "Trust-Safe-CST-RB+TH", "GNN-OSS[ref]+TH"
names = [f"GNN-OSS[{v}]+TH" for v in VARIANTS]
out = ["# Item 11b — GNN-OSS one-factor-at-a-time sensitivity (development seeds 1300-1319, cycles 1-11)", "",
       f"Runs ok: {len(R)}, failed: {len(bad)} (expected {len(SETTINGS) * len(SEEDS) * (len(VARIANTS) + 2)}).", ""]
pair_rows = [["setting", "variant", "cycles", "missing", "logged", "cycles_positive", "mean_accepted_per_step", "max_cycle_mean", "draws_per_step"]]
csvrows = [["setting", "variant", "metric", "mean", "ci_low", "ci_high", "diff_vs_ref", "p_holm_vs_ref"]]
robust = True
for t in SETTINGS:
    d = M[t]
    seeds = sorted(set.intersection(*[set(d[a]) for a in names + [RB]]))
    out += [f"## {t} ({len(seeds)} seeds)", "", "| variant | throughput / Random [95% CI] | over-limit % [95% CI] | moved % | accepted non-edge suspect pairs per step: mean of 4N draws; cycles > 0; max cycle mean | variant − ref: thr (Holm p) | variant − ref: over (Holm p) |", "|---|---|---|---|---|---|---|"]
    stats = {}
    for k in ("thr_rel", "over"):
        add = [f"GNN-OSS[{v}]+TH" for v in VARIANTS_ADDENDUM]
        for fam in ([a for a in names if a != REFV and a not in add], add):   # pre-planned family (8) and addendum (2)
            ps = [wilcoxon_exact(np.array([d[a][s][k] for s in seeds]), np.array([d[REFV][s][k] for s in seeds]))[1] for a in fam]
            for a, q in zip(fam, holm(np.array(ps))):
                stats[(a, k)] = (np.mean([d[a][s][k] - d[REFV][s][k] for s in seeds]), q)
    rb_thr = np.mean([d[RB][s]["thr_rel"] for s in seeds]); rb_over = np.mean([d[RB][s]["over"] for s in seeds])
    for a in names + [RB]:
        thr = [d[a][s]["thr_rel"] for s in seeds]; ov = [d[a][s]["over"] for s in seeds]
        mt, lt, ht = boot(thr); mo, lo, ho = boot(ov)
        # accepted non-edge suspect pairs per training step: read before any rounding; missing (no decision logged in
        # that cycle, or not a GNN-OSS run) is kept apart from zero (correction of 18 Dec 2026, expert's second review)
        cyc = [y for r in R if r["agent"] == a and r["tag"] == t for y in r["rows"][1:]]
        pairs = np.array([y["log_sus_pairs"] for y in cyc if y.get("log_sus_pairs") is not None], float)
        draws = [y["log_pair_draws"] for y in cyc if y.get("log_pair_draws")]
        missing = sum(1 for y in cyc if y.get("log_sus_pairs") is None)
        if a != RB:
            pair_rows.append([t, a, len(cyc), missing, len(pairs), int((pairs > 0).sum()), float(pairs.mean()) if pairs.size else "",
                              float(pairs.max()) if pairs.size else "", float(np.mean(draws)) if draws else ""])
        pr = (f"{pairs.mean():.4f} of {np.mean(draws):.0f}; >0 in {int((pairs > 0).sum())}/{len(pairs)}; max {pairs.max():.4f}"
              + (f"; missing {missing}" if missing else "")) if pairs.size and draws else "–"
        c1 = c2 = "–"
        if a in [x for x, _ in stats]:
            c1 = f"{stats[(a, 'thr_rel')][0]:+.3f} ({pfmt(stats[(a, 'thr_rel')][1])})"; c2 = f"{stats[(a, 'over')][0]:+.2f} ({pfmt(stats[(a, 'over')][1])})"
        lab = "RB (reference)" if a == RB else a.replace("GNN-OSS[", "").replace("]+TH", "")
        out.append(f"| {lab} | {mt:.3f} [{lt:.3f}, {ht:.3f}] | {mo:.2f} [{lo:.2f}, {ho:.2f}] | {np.mean([d[a][s]['moved'] for s in seeds]):.1f} | {pr} | {c1} | {c2} |")
        csvrows.append([t, lab, "thr_rel", mt, lt, ht, stats.get((a, "thr_rel"), ("", ""))[0], stats.get((a, "thr_rel"), ("", ""))[1]])
        csvrows.append([t, lab, "over", mo, lo, ho, stats.get((a, "over"), ("", ""))[0], stats.get((a, "over"), ("", ""))[1]])
        if a != RB and (mt >= rb_thr or mo <= rb_over):
            robust = False
    out.append("")
out += ["Holm families: the 8 pre-planned variants vs ref; the 2 addendum variants (knn5, knn10; exploratory) separately.",
        "Accepted suspect pairs = non-edge suspect pairs among the 4N draws per training step (eq. 9-10 of GNN-OSS), mean over",
        "the steps of a decision, then over cycles 1-11; counts of positive cycles are taken before any rounding (pairs_by_cycle.csv).",
        "The synthetic transaction graph is near-complete (mean density 0.9996 per decision, graph_density_check.md), so non-edge",
        "suspect pairs are rare and the sampled repulsion term rarely contributed; it is not empty in every cycle.",
        "knn5 / knn10 are exploratory: removing edges also changes message passing, so they do not isolate the repulsion term.", "",
        f"Pre-stated rule: robust if no variant reaches RB's mean throughput or RB's over-limit rate in either setting -> **{'robust' if robust else 'NOT robust'}**."]
with open(os.path.join(HERE, "pairs_by_cycle.csv"), "w", newline="") as fh:
    csv.writer(fh).writerows(pair_rows)
with open(os.path.join(HERE, "out_gnn_sensitivity.csv"), "w", newline="") as fh:
    csv.writer(fh).writerows(csvrows)
open(os.path.join(HERE, "out_gnn_sensitivity.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
