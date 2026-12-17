"""Shared analysis for the revision experiments (items 05, 05b, 07, 09).

compare(records, ref, out_md, title, window=1..11): per (tag) group, per method: over-limit rate %, runs affected,
throughput relative to Random of the same tag and seed (if Random present; else raw), % moved, honest nodes in
over-limit shards; paired RB-minus-method differences per seed (seed-bootstrap 95% CI, 20,000 resamples, unadjusted),
exact Wilcoxon (hdshard_v3.stats) and Holm within (tag, metric) over the comparisons."""
from __future__ import annotations

import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np                                     # noqa: E402

from report_tables import holm                         # noqa: E402
from hdshard_v3.stats import wilcoxon_exact            # noqa: E402

SHORT = {"Trust-Safe-CST-RB+TH": "RB", "Trust-Safe-CST+TH": "Hybrid", "RBv-binary+TH": "RB-binary"}



def pfmt(p, nd=3):
    """p-value for tables: below 0.001 shown as <0.001 (never as 0.000)."""
    return "<0.001" if p < 0.001 else f"{p:.{nd}f}"

def load(path):
    R = [json.loads(l) for l in open(path).read().splitlines() if l.strip()]
    return [r for r in R if r["status"] == "ok"], [r for r in R if r["status"] != "ok"]


def per_run(r, window=None):
    rows = r["rows"]
    w = window or range(1, len(rows))
    x = [rows[i] for i in w]
    c = np.array([y["corrupted"] for y in x], float)
    D = r["kw"]["D"]
    return dict(over=100 * c.mean() / D, events=int(c.sum()), any=int(c.sum() > 0),
                thr=float(np.mean([y["throughput"] for y in x])), moved=100 * float(np.mean([y["moved"] for y in x])),
                hon=float(np.mean([y.get("honest_in_over", np.nan) for y in x])),
                maxatt=float(np.mean([y.get("max_att_shard", np.nan) for y in x])),
                act=int(sum(y["triggered"] for y in x)),
                train_cpu=float(sum(y.get("train_cpu_s", 0.0) for y in x)),
                decide=float(np.mean([y.get("decide_s", np.nan) for y in x])),
                gap=float(np.mean([y.get("size_gap", np.nan) for y in x])))


def boot(d, B=20000, seed=20261217):
    d = np.asarray(d, float)
    idx = np.random.default_rng(seed).integers(0, len(d), (B, len(d)))
    return float(d.mean()), *map(float, np.quantile(d[idx].mean(1), [.025, .975]))


def table(R, ref="Trust-Safe-CST-RB+TH", window=None, metrics=("thr", "over"), extra_random=None):
    """Returns {tag: {method: {seed: metrics}}} with thr relative to Random of the same tag and seed."""
    M = {}
    for r in R:
        M.setdefault(r["tag"], {}).setdefault(r["agent"], {})[r["seed"]] = per_run(r, window)
    for tag, d in M.items():
        rnd = d.get("Random") or (extra_random or {}).get(tag)
        if rnd:
            for a, ss in d.items():
                for s, v in ss.items():
                    if s in rnd:
                        v["thr_rel"] = v["thr"] / rnd[s]["thr"]
    return M


def compare_md(M, ref, title, out_prefix, order=None, metrics=(("thr_rel", "thr / Random", 3), ("over", "over-limit %", 2),
                                                               ("moved", "moved %", 1))):
    md = [f"# {title}", ""]
    rows = [["group", "method", "metric", "n", "mean", "ref_mean", "diff_ref_minus_method", "ci_low", "ci_high", "p", "p_holm"]]
    for tag in sorted(M):
        d = M[tag]
        meths = [a for a in (order or sorted(d)) if a in d and a != "Random"]
        if ref not in d:
            continue
        seeds = sorted(set(d[ref]).intersection(*[set(d[a]) for a in meths]))
        has = [m for m in metrics if all(m[0] in d[ref][s] for s in seeds)]
        md += [f"## {tag} ({len(seeds)} seeds)", "",
               "| method | " + " | ".join(h for _, h, _ in has) + " | runs affected | " + " | ".join(f"{SHORT.get(ref, ref)} − method, {h} [95% CI] (Holm p)" for _, h, _ in has) + " |",
               "|---|" + "---|" * (2 * len(has) + 1)]
        res = {}
        for k, _, _ in has:
            others = [a for a in meths if a != ref]
            out = []
            for a in others:
                x = np.array([d[ref][s][k] for s in seeds]); y = np.array([d[a][s][k] for s in seeds])
                mu, lo, hi = boot(x - y)
                out.append((a, mu, lo, hi, wilcoxon_exact(x, y)[1]))
            ph = holm(np.array([o[-1] for o in out])) if out else []
            for o, q in zip(out, ph):
                res[(k, o[0])] = (*o[1:], q)
                rows.append([tag, o[0], k, len(seeds), np.mean([d[o[0]][s][k] for s in seeds]), np.mean([d[ref][s][k] for s in seeds]), *o[1:], q])
        for a in meths:
            cells = [f"{np.mean([d[a][s][k] for s in seeds]):.{p}f}" for k, _, p in has]
            cmp = []
            for k, _, p in has:
                if a == ref:
                    cmp.append("–")
                else:
                    mu, lo, hi, pv, q = res[(k, a)]
                    cmp.append(f"{mu:+.{p}f} [{lo:+.{p}f}, {hi:+.{p}f}] ({pfmt(q)})")
            md.append(f"| {SHORT.get(a, a)} | " + " | ".join(cells) + f" | {sum(d[a][s]['any'] for s in seeds)}/{len(seeds)} | " + " | ".join(cmp) + " |")
        md.append("")
    with open(out_prefix + ".csv", "w", newline="") as fh:
        csv.writer(fh).writerows(rows)
    open(out_prefix + ".md", "w").write("\n".join(md) + "\n")
    return md
