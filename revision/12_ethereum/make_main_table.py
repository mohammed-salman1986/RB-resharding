"""Main table of the Ethereum section: one row per compared method, for each study set (segments 100-119 with 17
methods, segments 200-219 with 8) and each metric (throughput / Random, over-limit shards): the range over the nine
settings of the mean RB - method on trace traffic, and the counts of settings where RB is significantly better /
worse (Holm-adjusted exact Wilcoxon p < 0.05).

   python3 revision/12_ethereum/make_main_table.py bfs1 bfs2   -> paper_section/tab_eth_main.tex, out/eth_main_summary.csv
"""
import csv, os, sys
from common_eth import *                                          # noqa
from make_tex import SHORT, OUT

LOWER_BETTER = {"thr_rel": False, "over": True}
MULT = {"thr_rel": 1.0, "over": 100.0}


def summarise(which):
    R = [r for r in csv.DictReader(open(os.path.join(HERE, "out", f"{which}_comparisons.csv"))) if r["source"] == "trace"]
    out = {}
    for r in R:
        if r["metric"] not in MULT: continue
        k = (r["method"], r["metric"])
        d = float(r["diff"]) * MULT[r["metric"]]
        sig = float(r["holm_p"]) < 0.05
        good = (d < 0) if LOWER_BETTER[r["metric"]] else (d > 0)
        o = out.setdefault(k, dict(lo=d, hi=d, better=0, worse=0, n=0))
        o["lo"] = min(o["lo"], d); o["hi"] = max(o["hi"], d); o["n"] += 1
        if sig: o["better" if good else "worse"] += 1
    return out


def main(w1, w2):
    S = {w: summarise(w) for w in (w1, w2)}
    methods = []
    for w in (w1, w2):
        for (m, _) in S[w]:
            if m not in methods: methods.append(m)
    rows, L = [], [r"\begin{table}[ht]", r"\centering", r"\footnotesize",
                   r"\caption{Ethereum traffic, connected sample: RB $-$ method over the nine settings. Range of the mean "
                   r"difference (20 segments per setting) and number of settings in which RB is significantly better / worse "
                   r"(Holm-adjusted exact Wilcoxon $p<0.05$). Throughput relative to Random: positive favours RB. Over-limit "
                   r"shards in percentage points: negative favours RB. Segments 100--119 and 200--219 are analysed separately. "
                   r"Per-setting values with confidence intervals: Supplementary Tables S24--S27.}",
                   r"\label{tab:eth_main}",
                   r"\begin{tabular}{l rr rr rr rr}", r"\hline",
                   r" & \multicolumn{4}{c}{Segments 100--119} & \multicolumn{4}{c}{Segments 200--219} \\",
                   r" & \multicolumn{2}{c}{Throughput} & \multicolumn{2}{c}{Over-limit (pp)} & \multicolumn{2}{c}{Throughput} & \multicolumn{2}{c}{Over-limit (pp)} \\",
                   r"Method & range & B/W & range & B/W & range & B/W & range & B/W \\", r"\hline"]
    for m in methods:
        cells, row = [], dict(method=m)
        for w in (w1, w2):
            for met, fmt in (("thr_rel", "{:+.2f}"), ("over", "{:+.1f}")):
                o = S[w].get((m, met))
                if o is None:
                    cells += ["--", "--"]; continue
                cells += [f"{fmt.format(o['lo'])} to {fmt.format(o['hi'])}", f"{o['better']}/{o['worse']}"]
                row.update({f"{w}_{met}_lo": o["lo"], f"{w}_{met}_hi": o["hi"], f"{w}_{met}_better": o["better"],
                            f"{w}_{met}_worse": o["worse"], f"{w}_{met}_n": o["n"]})
        rows.append(row)
        L.append(SHORT.get(m, m) + " & " + " & ".join(cells) + r" \\")
    L += [r"\hline", r"\end{tabular}", r"\end{table}"]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "tab_eth_main.tex"), "w").write("\n".join(L) + "\n")
    keys = sorted({k for r in rows for k in r if k != "method"})
    with open(os.path.join(HERE, "out", "eth_main_summary.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["method"] + keys); wr.writeheader(); wr.writerows(rows)
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:3])
