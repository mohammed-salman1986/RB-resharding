"""Item 05 analysis.   python3 revision/05_sizes/analyze_sizes.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np                                                    # noqa: E402
from common_analysis import load, table, compare_md, boot, SHORT, pfmt      # noqa: E402
from hdshard_v3.stats import wilcoxon_exact                           # noqa: E402
from report_tables import holm                                        # noqa: E402

R, bad = load(os.path.join(HERE, "sizes.jsonl"))
M = table(R)
order = ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "RBv-binary+TH", "MeanTrust-Bal+TH", "NCSA-NP-a-Shield+TH"]
md = compare_md(M, "Trust-Safe-CST-RB+TH", "Item 05 — shard-size policy (seeds 600-639, cycles 1-11)", os.path.join(HERE, "out_sizes_methods"),
                order=order, metrics=(("thr_rel", "thr / Random", 3), ("over", "over-limit %", 2), ("hon", "honest in over-limit", 2),
                                      ("moved", "moved %", 1), ("gap", "size gap", 1)))
# feasibility: true identities vs estimated suspects
out = ["", "## Capacity: true identities vs estimated suspects (RB runs, cycles 1-11)", "",
       "| group | total capacity Σf | attackers h | cycles with h > Σf | cycles with suspects > Σ cap (infeasible on estimate) | over-limit shard-cycles |", "|---|---|---|---|---|---|"]
for r in sorted([r for r in R if r["agent"] == "Trust-Safe-CST-RB+TH"], key=lambda r: r["tag"]):
    pass
groups = sorted({r["tag"] for r in R})
for g in groups:
    rr = [r for r in R if r["tag"] == g and r["agent"] == "Trust-Safe-CST-RB+TH"]
    cap = sum(rr[0]["rows"][1]["shard_f"]); h = rr[0]["kw"]["h"]
    inf = sum(1 for r in rr for y in r["rows"][1:] if y.get("log_feasible") == 0.0 and y["triggered"])
    over = sum(y["corrupted"] for r in rr for y in r["rows"][1:])
    out.append(f"| {g} | {cap} | {h} | {'all' if h > cap else 0} of {11 * len(rr)} | {inf} | {over} |")
# policy B minus A within each method
out += ["", "## Policy B (6×13 + 2×11, Σf = 30) minus policy A (4×13 + 4×12, Σf = 28), paired by seed", "",
        "| attackers | method | Δ over-limit pp [95% CI] | Δ honest in over-limit | Δ thr / Random | Δ moved pp | Holm p (over-limit, within attackers level) |", "|---|---|---|---|---|---|---|"]
for h in (30, 20):
    A, B = M.get(f"h{h}_A_13x4_12x4", {}), M.get(f"h{h}_B_13x6_11x2", {})
    res = []
    for a in order:
        if a not in A or a not in B:
            continue
        s = sorted(set(A[a]) & set(B[a]))
        d = {k: np.array([B[a][i][k] - A[a][i][k] for i in s]) for k in ("over", "hon", "thr_rel", "moved")}
        p = wilcoxon_exact([B[a][i]["over"] for i in s], [A[a][i]["over"] for i in s])[1]
        res.append((a, d, p))
    ph = holm(np.array([x[2] for x in res]))
    for (a, d, p), q in zip(res, ph):
        mu, lo, hi = boot(d["over"])
        out.append(f"| {h} | {SHORT.get(a, a)} | {mu:+.2f} [{lo:+.2f}, {hi:+.2f}] | {d['hon'].mean():+.2f} | {d['thr_rel'].mean():+.3f} | {d['moved'].mean():+.1f} | {pfmt(q, 4)} |")
if bad:
    out += ["", "Failed runs:"] + [f"- {r['key']}" for r in bad]
open(os.path.join(HERE, "out_sizes_methods.md"), "a").write("\n".join(out) + "\n")
print("\n".join(md + out))
