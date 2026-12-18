"""Item 11 figure + extra table.   python3 revision/11_baselines2026/fig_baselines2026.py
Revision 18 Dec 2026: methods from methods2026.ACTIVE (FT-DPP versions excluded), records filtered before any
statistic, outputs written to out_v2/ (the earlier outputs in this folder are kept as the frozen-analysis archive).
out_v2/fig_baselines2026.png/.pdf: per setting, mean throughput/Random (y) vs over-limit % (x), seed-bootstrap 95% CIs.
out_extra2026.md: max attackers per shard, honest nodes in over-limit shards, runs with any breach."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import numpy as np                                                    # noqa: E402
import matplotlib; matplotlib.use("Agg")                              # noqa: E402
import matplotlib.pyplot as plt                                       # noqa: E402
from common_analysis import load, table, boot                         # noqa: E402
from methods2026 import ACTIVE, NORMALISER                           # noqa: E402
OUT = os.path.join(HERE, "out_v2"); os.makedirs(OUT, exist_ok=True)

TAGS = ["50/4 h=10", "100/4 h=20", "100/8 h=20", "200/8 h=40", "sigma=0.05", "sigma=0.10", "on-off 2", "on-off 8", "30%"]
METH = [("Trust-Safe-CST-RB+TH", "RB", "#1f4e79", "o"), ("HMMShard+TH", "HMMShard", "#c0504d", "s"),
        ("HMMShard-high+TH", "HMMShard-high", "#e6a19e", "s"), ("GNN-OSS+TH", "GNN-OSS", "#9b59b6", "^"),
        ("NCSA-NP-a+TH", "NCSA-NP-a", "#7f7f7f", "v"), ("SDE+TH", "SDE", "#b0b0b0", "v"), ("Trust-based", "Trust-based", "#404040", "x")]
R, _ = load(os.path.join(HERE, "baselines2026.jsonl"))
R = [r for r in R if r["agent"] in ACTIVE]                           # filter before any table
assert {a for a, *_ in METH} | {NORMALISER} == set(ACTIVE)
M = table(R)
fig, axs = plt.subplots(3, 3, figsize=(12, 10.5), sharey=False)
for ax, t in zip(axs.flat, TAGS):
    for a, lab, col, mk in METH:
        d = M[t][a]
        thr = [v["thr_rel"] for v in d.values()]; ov = [v["over"] for v in d.values()]
        _, tl, th = boot(thr); _, ol, oh = boot(ov)
        ax.errorbar(np.mean(ov), np.mean(thr), xerr=[[np.mean(ov) - ol], [oh - np.mean(ov)]], yerr=[[np.mean(thr) - tl], [th - np.mean(thr)]],
                    fmt=mk, color=col, ms=6, capsize=2, label=lab)
    ax.axhline(1.0, color="k", lw=0.6, ls=":")
    ax.set_title(t, fontsize=10); ax.grid(alpha=0.3)
    ax.set_xlabel("over-limit shard-cycles (%)", fontsize=8); ax.set_ylabel("throughput / Random", fontsize=8)
h, l = axs.flat[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=7, fontsize=8, frameon=False)
fig.suptitle("Item 11: RB vs 2026 baselines (seeds 1200-1239, means with 95% bootstrap CI; dotted line = Random)", fontsize=10)
fig.tight_layout(rect=(0, 0.04, 1, 0.97))
fig.savefig(os.path.join(OUT, "fig_baselines2026.png"), dpi=150); fig.savefig(os.path.join(OUT, "fig_baselines2026.pdf"))
out = ["# Item 11 — damage metrics (means over seeds 1200-1239, cycles 1-11)", ""]
for k, h, p in [("maxatt", "max attackers in one shard", 1), ("hon", "honest nodes in over-limit shards", 1), ("any", "runs with at least one over-limit shard (of 40)", 0)]:
    out += [f"## {h}", "", "| method | " + " | ".join(TAGS) + " |", "|---|" + "---|" * len(TAGS)]
    for a, lab, *_ in METH:
        f = (lambda d: f"{sum(v[k] for v in d.values())}") if k == "any" else (lambda d: f"{np.mean([v[k] for v in d.values()]):.{p}f}")
        out.append(f"| {lab} | " + " | ".join(f(M[t][a]) for t in TAGS) + " |")
    out.append("")
open(os.path.join(OUT, "damage.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
