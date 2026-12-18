"""LaTeX tables for the paper section on Ethereum traffic, from out/<which>_comparisons.csv and _per_run.csv.

   python3 revision/12_ethereum/make_tex.py bfs1 bfs2 batch2     # -> paper_section/tab_<which>_<metric>.tex
Each table: rows = compared methods, columns = the nine settings, cell = mean RB - method on TRACE traffic
(thr/Random: positive favours RB; over-limit in percentage points: negative favours RB), bold = Holm p < 0.05,
dagger = same comparison significant on synthetic traffic with the opposite sign."""
import csv, os, sys
from common_eth import *                                          # noqa

OUT = os.path.join(HERE, "paper_section")
SHORT = {"Trust-Safe-CST+TH": "Hybrid", "Trust-Safe-CST-RC+TH": "RC", "Trust-based": "Trust-based",
         "HD-Shard-Full+TH": "HD-Shard+TH", "PN-DQN-Full+TH": "PN-DQN+TH", "HydraChain-MAPPO+TH": "HydraChain+TH",
         "SmartChain-PPO+TH": "SmartChain+TH", "TbDd-PPO": "TbDd-PPO", "TbDd-PPO+TH": "TbDd-PPO+TH",
         "TBSD-GA": "TBSD", "TBSD-GA+TH": "TBSD+TH", "TrustBal-DE": "TrustBal-DE", "TrustBal-DE+TH": "TrustBal-DE+TH",
         "SDE": "SDE", "SDE+TH": "SDE+TH", "Random": "Random", "Hybrid": "Hybrid", "RC": "RC"}
TITLE = {"bfs1": "segments 100--119, connected sample", "bfs2": "confirmation segments 200--219, connected sample",
         "batch2": "segments 200--219, top-active sample (sensitivity)",
         "conn2": "segments 200--219, peeled connected sample (sensitivity)"}
METRIC = {"thr_rel": ("throughput relative to Random", 1.0, "{:+.2f}"),
          "over": ("over-limit shards, percentage points", 100.0, "{:+.1f}")}


def main(which):
    os.makedirs(OUT, exist_ok=True)
    R = list(csv.DictReader(open(os.path.join(HERE, "out", f"{which}_comparisons.csv"))))
    for metric, (label, mult, fmt) in METRIC.items():
        tr = {(r["method"], int(r["case"])): r for r in R if r["metric"] == metric and r["source"] == "trace"}
        sy = {(r["method"], int(r["case"])): r for r in R if r["metric"] == metric and r["source"] == "synthetic"}
        methods = []
        for (m, _) in tr:
            if m not in methods: methods.append(m)
        L = [r"\begin{table}[ht]", r"\centering", r"\footnotesize",
             rf"\caption{{Ethereum traffic, {TITLE.get(which, which)}: RB $-$ method, {label} (mean over 20 segments). "
             r"Bold: Holm-adjusted exact Wilcoxon $p<0.05$ (Holm over the methods of the batch, per setting and metric). "
             r"$^\dagger$: significant on synthetic traffic with the opposite sign.}",
             rf"\label{{tab:eth_{which}_{metric}}}",
             r"\begin{tabular}{l" + "r" * len(CASES) + "}", r"\hline",
             "Method & " + " & ".join(f"S{c}" for c in CASES) + r" \\", r"\hline"]
        for m in methods:
            cells = []
            for c in CASES:
                r = tr.get((m, c))
                if r is None: cells.append("--"); continue
                d = float(r["diff"]) * mult
                s = fmt.format(d)
                if float(r["holm_p"]) < 0.05: s = rf"\textbf{{{s}}}"
                q = sy.get((m, c))
                if q and float(q["holm_p"]) < 0.05 and float(q["diff"]) * d < 0: s += r"$^\dagger$"
                cells.append(s)
            L.append(SHORT.get(m, m) + " & " + " & ".join(cells) + r" \\")
        L += [r"\hline", r"\end{tabular}", r"\end{table}"]
        open(os.path.join(OUT, f"tab_{which}_{metric}.tex"), "w").write("\n".join(L) + "\n")
        print("wrote", f"tab_{which}_{metric}.tex", len(methods), "methods")


if __name__ == "__main__":
    for w in sys.argv[1:]:
        main(w)
