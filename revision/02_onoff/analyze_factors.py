"""Item 02 (plan section 6): within-method factor effects, paired by seed, each condition vs B_p8_startON.
   python3 revision/02_onoff/analyze_factors.py <records.jsonl> <out_prefix>"""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import numpy as np                                    # noqa: E402
from hdshard_v3.stats import wilcoxon_exact      # noqa: E402
from report_tables import holm                        # noqa: E402
from onoff_metrics import boot_ci, run_metrics        # noqa: E402
from analyze_onoff import LABEL, ORDER                # noqa: E402


def pfmt(p, nd=3):
    """p-value for tables: below 0.001 shown as <0.001 (never as 0.000)."""
    return "<0.001" if p < 0.001 else f"{p:.{nd}f}"


BASE = "B_p8_startON"
KEYS = [("late_rate", "over-limit % (13-end)"), ("return_rate", "over-limit % at returns"),
        ("late_off_rate", "over-limit % late, quiet"), ("moved", "moved %")]

if __name__ == "__main__":
    R = [json.loads(l) for l in open(sys.argv[1]).read().splitlines() if l.strip()]
    R = [r for r in R if r["status"] == "ok"]
    M = {}
    for r in R:
        M.setdefault((r["tag"], LABEL.get(r["agent"], r["agent"])), {})[r["seed"]] = run_metrics(r["rows"], r["kw"]["D"])
    tags = sorted({t for t, _ in M if t != BASE})
    md = ["# Item 02 — factor effects within each method (condition minus B_p8_startON, paired by seed)", "",
          "Holm within each (method, metric) family over the conditions. CI: seed bootstrap, unadjusted.", ""]
    out = [["method", "metric", "condition", "n", "base_mean", "cond_mean", "diff", "ci_low", "ci_high", "p", "p_holm"]]
    for m in ORDER:
        if (BASE, m) not in M:
            continue
        md += [f"## {m}", "", "| metric | condition | B mean | condition mean | diff [95% CI] | p (Holm) |", "|---|---|---|---|---|---|"]
        for k, name in KEYS:
            res = []
            for t in tags:
                if (t, m) not in M:
                    continue
                s = sorted(set(M[BASE, m]) & set(M[t, m]))
                x = np.array([M[BASE, m][i][k] for i in s]); y = np.array([M[t, m][i][k] for i in s])
                ok = np.isfinite(x) & np.isfinite(y)
                mu, lo, hi = boot_ci(y[ok] - x[ok])
                res.append([t, int(ok.sum()), float(np.mean(x[ok])), float(np.mean(y[ok])), mu, lo, hi, wilcoxon_exact(y[ok], x[ok])[1]])
            ph = holm(np.array([r[-1] for r in res]))
            for r, q in zip(res, ph):
                md.append(f"| {name} | {r[0]} | {r[2]:.2f} | {r[3]:.2f} | {r[4]:+.2f} [{r[5]:+.2f}, {r[6]:+.2f}] | {pfmt(q, 4)} |")
                out.append([m, k] + r + [q])
        md.append("")
    with open(sys.argv[2] + "_factors.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(out)
    open(sys.argv[2] + "_factors.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md[:40]))
