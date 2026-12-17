"""Run-level breach metric requested in the v5 review (Dec 10, 2026).

R = (number of runs with any B[k,t] > floor((n[k]-1)/3) for t in cycles 1..11) / total runs,
where B[k,t] is the number of TRUE dishonest nodes in shard k at cycle t (env.evaluate: any_corrupted).
Cycles 1..11 match the main evaluation window (cycle 0 is decided before any trust history).
Name in the paper: "fraction of runs with at least one Byzantine-threshold breach". It is not a
shard takeover: consensus behaviour after a breach is not simulated.
Descriptive only: Wilson 95% CI per method; RB vs method paired exact McNemar (two-sided) without
multiplicity correction, reported for orientation, not as confirmatory tests.
Writes results_v2/tables/run_level_breach{TAG}.md/.csv for the paper seeds (100-119) and the
confirmation seeds (200-219); the two sets are never pooled."""
from __future__ import annotations
import math
from math import comb
import resultsio as rio
import final_tables as ft


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def run(which: str) -> None:
    ft.configure(which)
    breach = {}
    for r in rio.records(ft.STAGES):
        kw = r["kw"]
        extra = tuple(sorted((k, v) for k, v in kw.items() if k not in ("N", "D", "h", "cycles", "seed")))
        breach[(r["agent"], kw["N"], kw["D"], kw["h"], extra, kw["seed"])] = any(x["any_corrupted"] for x in r["rows"][1:])
    keys = sorted({k[1:5] for k in breach if k[0] == ft.REF})
    seeds = list(ft.SEEDS)
    md = [f"# Fraction of runs with at least one Byzantine-threshold breach (cycles 1-11){' - confirmation seeds 200-219' if which == 'confirm' else ' - seeds 100-119'}", "",
          "A run counts if, in any cycle 1-11, some shard holds more TRUE dishonest nodes than floor((n_k-1)/3). "
          "Not a takeover (consensus after a breach is not simulated). Wilson 95% CI. McNemar = exact paired test of RB vs "
          "method on the same seeds, uncorrected, descriptive only.", ""]
    csv = ["setting,method,runs,breach_runs,R,wilson_lo,wilson_hi,mcnemar_p_vs_RB"]
    for key in keys:
        N, D, h, extra = key
        lab = f"{N}/{D}, h={h}" + (", " + ", ".join(f"{k}={v}" for k, v in extra) if extra else "")
        md += [f"### {lab}", "", "| Method | runs with breach / runs | R [95% CI] | McNemar p vs RB |", "|---|---|---|---|"]
        ref = [breach.get((ft.REF, N, D, h, extra, s)) for s in seeds]
        for a in ft.ORDER:
            v = [breach.get((a, N, D, h, extra, s)) for s in seeds]
            if any(x is None for x in v):
                continue
            k, n = sum(v), len(v)
            lo, hi = wilson(k, n)
            if a == ft.REF:
                p = ""
            else:
                b = sum(1 for x, y in zip(ref, v) if x and not y)
                c = sum(1 for x, y in zip(ref, v) if y and not x)
                p = rio.fmt_p(mcnemar_exact(b, c))
            name = ft.NAME.get(a, a)
            md.append(f"| {name} | {k}/{n} | {k/n:.2f} [{lo:.2f}, {hi:.2f}] | {p or '-'} |")
            csv.append(f"\"{lab}\",{name},{n},{k},{k/n:.4f},{lo:.4f},{hi:.4f},{p}")
        md.append("")
    tag = "_confirm" if which == "confirm" else ""
    open(rio.table_path(f"run_level_breach{tag}.md"), "w").write("\n".join(md) + "\n")
    open(rio.table_path(f"run_level_breach{tag}.csv"), "w").write("\n".join(csv) + "\n")
    print("wrote", rio.table_path(f"run_level_breach{tag}.md"))


if __name__ == "__main__":
    run("paper")
    run("confirm")
