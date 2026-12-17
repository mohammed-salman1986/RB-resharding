"""Item 02 analysis: per-seed/decision log, window table, paired differences, ON/OFF figure.
   python3 revision/02_onoff/analyze_onoff.py <records.jsonl> <out_prefix> [--label TEXT]
Groups records by (tag, seed group of 100); RB = Trust-Safe-CST-RB+TH is the reference of every contrast.
Paired differences: per-seed RB minus method; exact Wilcoxon signed-rank (zeros dropped, as in the paper's
final_tables.py), Holm inside each (condition, metric) family; seed-bootstrap 95% percentile CI, 20,000
resamples, not adjusted for multiplicity."""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import numpy as np                                              # noqa: E402

from hdshard_v3.stats import wilcoxon_exact                  # noqa: E402  (exact, any n; = paper test for n<=20)
from report_tables import holm                                  # noqa: E402
from onoff_metrics import boot_ci, run_metrics                  # noqa: E402


def pfmt(p, nd=3):
    """p-value for tables: below 0.001 shown as <0.001 (never as 0.000)."""
    return "<0.001" if p < 0.001 else f"{p:.{nd}f}"


LABEL = {"Trust-Safe-CST-RB+TH": "RB", "Trust-Safe-CST+TH": "Hybrid", "RBv-binary+TH": "RB-binary",
         "SDE+TH": "SDE+TH", "Trust-based": "Trust-based", "TBSD-GA+TH": "TBSD-GA+TH"}
ORDER = ["RB", "Hybrid", "SDE+TH", "RB-binary", "Trust-based", "TBSD-GA+TH"]
METRICS = [("early_rate", "over-limit % (1-11)"), ("late_rate", "over-limit % (13-end)"),
           ("late_on_rate", "over-limit % late, colluding"), ("late_off_rate", "over-limit % late, quiet"),
           ("return_rate", "over-limit % at returns"), ("longest", "longest breach streak"),
           ("recovery", "recovery time (decisions)"), ("throughput", "throughput (raw, late)"),
           ("moved", "moved % per decision (late)"), ("any_late", "runs with breach (late)")]


SEEDS_OF = {}


def group_of(rec):
    g = (rec["tag"], rec["seed"] // 100)
    lo, hi = SEEDS_OF.get(g, (rec["seed"], rec["seed"]))
    SEEDS_OF[g] = (min(lo, rec["seed"]), max(hi, rec["seed"]))
    return g


def gname(g):
    lo, hi = SEEDS_OF[g]
    return f"{g[0]} | seeds {lo}-{hi}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("records"); ap.add_argument("out")
    ap.add_argument("--label", default="")
    a = ap.parse_args()
    R = [json.loads(l) for l in open(a.records).read().splitlines() if l.strip()]
    bad = [r for r in R if r["status"] != "ok"]
    R = [r for r in R if r["status"] == "ok"]
    for r in R:
        group_of(r)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    # 1. per seed and decision log
    with open(a.out + "_by_decision.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["condition", "seed", "method", "decision", "episode", "voting_phase", "spam", "triggered",
                    "overlimit_shards", "throughput", "moved", "suspects", "missed", "false_pos"])
        for r in sorted(R, key=lambda r: (r["tag"], r["seed"], r["agent"])):
            for x in r["rows"]:
                w.writerow([r["tag"], r["seed"], LABEL.get(r["agent"], r["agent"]), x["cycle"], x["episode"],
                            "ON" if x["phase_on"] else "OFF", int(x["spam_on"]), int(x["triggered"]), x["corrupted"],
                            x["throughput"], x["moved"], x["susp"], x["missed"], x["false_pos"]])
    # 2. per run metrics
    M = {}
    for r in R:
        D = r["kw"]["D"]
        M.setdefault(group_of(r), {}).setdefault(LABEL.get(r["agent"], r["agent"]), {})[r["seed"]] = run_metrics(r["rows"], D)
    with open(a.out + "_by_run.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        keys = [k for k, _ in METRICS] + ["return_rate_late", "n_returns", "n_censored", "events_late"]
        w.writerow(["condition", "method", "seed"] + keys + ["return_decisions"])
        for g in sorted(M):
            for m in ORDER:
                for s, v in sorted(M[g].get(m, {}).items()):
                    w.writerow([gname(g), m, s] + [v[k] for k in keys] + [" ".join(map(str, v["returns"]))])
    md = [f"# Item 02 — collusion return {a.label}".rstrip(), "",
          f"Records: {len(R)} ok, {len(bad)} failed (failed runs listed at the end). Decision 0 logged, not scored.", ""]
    pair_rows = [["condition", "metric", "contrast", "n_seeds", "mean_diff", "ci_low", "ci_high", "p_exact", "p_holm"]]
    for g in sorted(M):
        meths = [m for m in ORDER if m in M[g]]
        seeds = sorted(set.intersection(*[set(M[g][m]) for m in meths]))
        md += [f"## {gname(g)} ({len(seeds)} seeds)", "",
               "| metric | " + " | ".join(meths) + " |", "|---|" + "---|" * len(meths)]
        for k, name in METRICS:
            cells = []
            for m in meths:
                v = np.array([M[g][m][s][k] for s in seeds], float)
                if k == "any_late":
                    cells.append(f"{int(np.nansum(v))}/{len(v)}")
                elif k == "recovery":
                    cens = sum(M[g][m][s]["n_censored"] for s in seeds)
                    tot = sum(M[g][m][s]["n_returns"] for s in seeds)
                    cells.append(f"{np.nanmean(v):.2f} (censored {cens}/{tot})" if np.isfinite(v).any() else f"– (censored {cens}/{tot})")
                else:
                    cells.append(f"{np.nanmean(v):.3f}" if k == "throughput" else f"{np.nanmean(v):.2f}")
            md.append(f"| {name} | " + " | ".join(cells) + " |")
        md += ["", "Paired differences RB minus method (per seed; CI = seed bootstrap, unadjusted; Holm within row family):", "",
               "| metric | contrast | mean diff [95% CI] | p (exact) | p (Holm) |", "|---|---|---|---|---|"]
        for k, name in METRICS:
            if k in ("any_late",):
                continue
            others = [m for m in meths if m != "RB"]
            res = []
            for m in others:
                x = np.array([M[g]["RB"][s][k] for s in seeds], float)
                y = np.array([M[g][m][s][k] for s in seeds], float)
                ok = np.isfinite(x) & np.isfinite(y)
                d = x[ok] - y[ok]
                if len(d) < 2:
                    res.append((m, len(d), np.nan, np.nan, np.nan, np.nan)); continue
                mu, lo, hi = boot_ci(d)
                p = wilcoxon_exact(x[ok], y[ok])[1]
                res.append((m, len(d), mu, lo, hi, p))
            ps = np.array([r[5] for r in res], float)
            fin = np.isfinite(ps)
            ph = np.full(len(ps), np.nan)
            if fin.any():
                ph[fin] = holm(ps[fin])
            for (m, n, mu, lo, hi, p), q in zip(res, ph):
                md.append(f"| {name} | RB − {m} | {mu:+.3f} [{lo:+.3f}, {hi:+.3f}] (n={n}) | {pfmt(p, 4)} | {pfmt(q, 4)} |")
                pair_rows.append([gname(g), k, f"RB-{m}", n, mu, lo, hi, p, q])
        md.append("")
    with open(a.out + "_paired.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(pair_rows)
    if bad:
        md += ["## Failed runs", ""] + [f"- {r['key']}: {r['status'][:200]}" for r in bad]
    open(a.out + "_tables.md", "w").write("\n".join(md) + "\n")
    figure(R, a.out + "_onoff.png", a.label)
    print("\n".join(md[:60]))


def figure(R, path, label):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    groups = sorted({group_of(r) for r in R})
    fig, axes = plt.subplots(len(groups), 1, figsize=(10, 2.8 * len(groups)), squeeze=False)
    colors = {"RB": "#1f4e9c", "Hybrid": "#d1495b", "SDE+TH": "#2e8b57", "RB-binary": "#888888",
              "Trust-based": "#e69f00", "TBSD-GA+TH": "#8e44ad"}
    for ax, g in zip(axes[:, 0], groups):
        Rg = [r for r in R if group_of(r) == g]
        T = len(Rg[0]["rows"])
        on = np.array([x["phase_on"] for x in Rg[0]["rows"]])
        for d in range(T):
            if on[d]:
                ax.axvspan(d - 0.5, d + 0.5, color="#f3e1c7", lw=0)
        for m in ORDER:
            Rm = [r for r in Rg if LABEL.get(r["agent"], r["agent"]) == m]
            if not Rm:
                continue
            D = Rm[0]["kw"]["D"]
            y = 100 * np.mean([[x["corrupted"] for x in r["rows"]] for r in Rm], 0) / D
            ax.plot(np.arange(1, T), y[1:], marker="o", ms=2.5, lw=1.2, label=m, color=colors.get(m))
        ax.axvline(12, color="k", lw=0.6, ls=":")
        ax.set_title(f"{gname(g)} — shaded: colluding episodes (from the voting log)", fontsize=9)
        ax.set_ylabel("over-limit shards (%)")
        ax.set_xlim(0.5, T - 0.5)
    axes[-1, 0].set_xlabel("decision")
    axes[0, 0].legend(ncol=6, fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)


if __name__ == "__main__":
    main()
