"""Numbers quoted in the paper that are not columns of tables_paper.csv:
hon_over_30.md  - honest nodes in over-limit shards at 100/8, h=30: RB vs each method, exact Wilcoxon + Holm
size_gaps.md    - mean (max - min) shard size per method and size (cycles 1-11), for the shard-size policy text."""
import collections
import numpy as np
import resultsio as rio
from analyze import wilcoxon_exact
from report_tables import holm
from final_tables import STAGES, REF, ORDER, NAME

hon, gap = {}, collections.defaultdict(list)
for r in rio.records(STAGES):
    kw, rows = r["kw"], r["rows"][1:]
    extra = {k: v for k, v in kw.items() if k not in ("N", "D", "h", "cycles", "seed")}
    if not extra and kw["h"] == kw["N"] // 5:
        gap[(r["agent"], kw["N"], kw["D"])].append(np.mean([x["size_gap"] for x in rows]))
    if kw["N"] == 100 and kw["D"] == 8 and kw["h"] == 30 and not extra:
        hon[(r["agent"], kw["seed"])] = np.mean([x["honest_in_over"] for x in rows])
S = range(100, 120)
rb = np.array([hon[(REF, s)] for s in S])
oth = [a for a in ORDER if a != REF and (a, 100) in hon]
ps = holm(np.array([wilcoxon_exact(rb, np.array([hon[(a, s)] for s in S]))[1] for a in oth]))
out = [f"# Honest nodes in over-limit shards, 100/8, h=30, seeds 100-119 (code {rio.CODE_VERSION})", "",
       "RB vs each method, exact paired Wilcoxon, Holm over the methods below.", "",
       "| Method | mean | RB - method | Holm p |", "|---|---|---|---|", f"| RB | {rb.mean():.2f} | reference | |"]
for a, p in sorted(zip(oth, ps), key=lambda t: np.mean([hon[(t[0], s)] for s in S])):
    v = np.array([hon[(a, s)] for s in S])
    out.append(f"| {NAME.get(a, a)} | {v.mean():.2f} | {(rb - v).mean():+.2f} | {rio.fmt_p(p)} |")
open(rio.table_path("hon_over_30.md"), "w").write("\n".join(out) + "\n")
g = [f"# Mean shard-size gap (max - min nodes), baseline settings, seeds 100-119 (code {rio.CODE_VERSION})", "",
     "| Method | 50/4 | 100/4 | 100/8 | 200/8 |", "|---|---|---|---|---|"]
for a in ORDER:
    cells = [f"{np.mean(gap[(a, N, D)]):.1f}" if (a, N, D) in gap else "-" for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]]
    g.append(f"| {NAME.get(a, a)} | " + " | ".join(cells) + " |")
open(rio.table_path("size_gaps.md"), "w").write("\n".join(g) + "\n")
print("\n".join(out + [""] + g))
