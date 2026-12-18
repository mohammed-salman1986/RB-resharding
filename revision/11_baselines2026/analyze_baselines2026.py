"""Item 11 analysis.   python3 revision/11_baselines2026/analyze_baselines2026.py
Writes out_baselines2026.md/.csv (RB vs each method, Holm within setting x metric) and out_summary2026.md
(one table: mean thr/Random, over-limit %, moved %, size gap, decision time per method and setting)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np                                                    # noqa: E402
from common_analysis import load, table, compare_md                  # noqa: E402

ORDER = ["Trust-Safe-CST-RB+TH", "HMMShard+TH", "HMMShard-high+TH", "GNN-OSS+TH", "FT-DPP+TH", "FT-DPP-half+TH",
         "NCSA-NP-a+TH", "SDE+TH", "Trust-based"]
TAGS = ["50/4 h=10", "100/4 h=20", "100/8 h=20", "200/8 h=40", "sigma=0.05", "sigma=0.10", "on-off 2", "on-off 8", "30%"]
R, bad = load(os.path.join(HERE, "baselines2026.jsonl"))
print(f"ok runs {len(R)}, failed {len(bad)}")
M = table(R)
md = compare_md(M, "Trust-Safe-CST-RB+TH", "Item 11 — baselines published in 2026 (seeds 1200-1239, cycles 1-11)",
                os.path.join(HERE, "out_baselines2026"), order=ORDER)
out = ["# Item 11 — summary (means over seeds 1200-1239, cycles 1-11)", "", f"ok runs: {len(R)}; failed: {len(bad)}", ""]
for k, h, p in [("thr_rel", "throughput / Random", 3), ("over", "over-limit shard-cycles %", 2), ("moved", "nodes moved per cycle %", 1),
                ("gap", "shard size gap (max-min)", 1), ("decide", "decision time per cycle (s)", 3)]:
    out += [f"## {h}", "", "| method | " + " | ".join(TAGS) + " |", "|---|" + "---|" * len(TAGS)]
    for a in ORDER:
        cells = []
        for t in TAGS:
            d = M.get(t, {}).get(a, {})
            cells.append(f"{np.mean([v[k] for v in d.values()]):.{p}f}" if d else "–")
        out.append(f"| {a.replace('Trust-Safe-CST-RB+TH', 'RB')} | " + " | ".join(cells) + " |")
    out.append("")
# win/tie/loss of RB per method (Holm p < 0.05)
import csv
rows = list(csv.reader(open(os.path.join(HERE, "out_baselines2026.csv"))))[1:]
out += ["## RB vs each method across the 9 settings (Holm p < 0.05)", "", "| method | throughput: RB higher / n.s. / RB lower | over-limit: RB lower / n.s. / RB higher |", "|---|---|---|"]
for a in ORDER[1:]:
    def cnt(metric, better_pos):
        w = n = l = 0
        for r in rows:
            if r[1] != a or r[2] != metric:
                continue
            diff, q = float(r[6]), float(r[10])
            if q >= 0.05: n += 1
            elif (diff > 0) == better_pos: w += 1
            else: l += 1
        return f"{w} / {n} / {l}"
    out.append(f"| {a} | {cnt('thr_rel', True)} | {cnt('over', False)} |")
open(os.path.join(HERE, "out_summary2026.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
