"""Sensitivity of the throughput conclusions to the throughput model (expert review of the unified doc, item 4).
Computed per cycle from the logged rows of the final-seed stages (no reruns):
  exclude : (paper default) valid tx that touch an over-limit shard are not committed
  count   : over-limit shards still commit their valid tx (no security penalty)  thr / (1 - affected_tx)  [exact]
  halt    : any over-limit shard halts the whole chain for that cycle (cf. TNSM 2023 failure prob.)  thr * (1 - any_corrupted)
Reads v2 raw records via resultsio (preflight). Writes results_v2/tables/tables_thr_sensitivity.md."""
from __future__ import annotations
import json
import numpy as np
import resultsio as rio
from analyze import wilcoxon_exact
from report_tables import holm
from final_tables import STAGES, REF, ORDER, NAME, SEEDS

MODELS = ["exclude", "count", "halt"]


def load():
    R = {}
    for r in rio.records(STAGES):
        kw, rows = r["kw"], r["rows"][1:]
        extra = tuple(sorted((k, v) for k, v in kw.items() if k not in ("N", "D", "h", "cycles", "seed")))
        t = np.array([x["throughput"] for x in rows])
        a = np.array([x["affected_tx"] for x in rows])
        c = np.array([x["any_corrupted"] for x in rows], float)
        R[(r["agent"], kw["N"], kw["D"], kw["h"], extra, kw["seed"])] = dict(
            exclude=t.mean(), count=np.mean(t / np.maximum(1 - a, 1e-9)), halt=np.mean(t * (1 - c)))
    return R


def main():
    R = load()
    keys = sorted({k[1:5] for k in R if k[0] == REF})
    out = [f"# Throughput-model sensitivity (seeds 100-119, code {rio.CODE_VERSION})", "",
           "Cells: thr / Random (paper-default throughput of Random, same denominator for every model) (RB - method, Holm p within setting+model). exclude = paper default.", ""]
    summ = {m: dict(win=0, tie=0, loss=0) for m in MODELS}
    flips = []
    for key in keys:
        N, D, h, extra = key
        lab = f"{N}/{D}, h={h}" + (", " + ", ".join(f"{k}={v}" for k, v in extra) if extra else "")
        rnd = {s: R[("Random", N, D, h, extra, s)] for s in SEEDS if ("Random", N, D, h, extra, s) in R}
        if len(rnd) < 20:
            raise rio.PreflightError(f"Random reference incomplete for {lab}")
        rel = {}
        for a in ORDER:
            v = [R.get((a, N, D, h, extra, s)) for s in SEEDS]
            if any(x is None for x in v):
                continue
            rel[a] = {m: np.array([x[m] / rnd[s]["exclude"] for x, s in zip(v, SEEDS)]) for m in MODELS}
        others = [a for a in rel if a != REF]
        P = {m: dict(zip(others, holm(np.array([wilcoxon_exact(rel[REF][m], rel[a][m])[1] for a in others]))))
             for m in MODELS}
        out += [f"\n### {lab}\n", "| Method | " + " | ".join(MODELS) + " |", "|---" * (len(MODELS) + 1) + "|"]
        for a in rel:
            cells, verdict = [], {}
            for m in MODELS:
                t = rel[a][m]
                if a == REF:
                    cells.append(f"{t.mean():.3f}")
                    continue
                d = (rel[REF][m] - t).mean()
                p = P[m][a]
                v = "win" if (p < 0.05 and d > 0) else "loss" if (p < 0.05 and d < 0) else "tie"
                summ[m][v] += 1
                verdict[m] = v
                cells.append(f"{t.mean():.3f} ({d:+.3f}, " + rio.fmt_p(p) + ")")
            if a != REF and len(set(verdict.values())) > 1:
                flips.append(f"- {lab}, {NAME.get(a, a)}: " + ", ".join(f"{m}={verdict[m]}" for m in MODELS))
            out.append(f"| {NAME.get(a, a)} | " + " | ".join(cells) + " |")
    head = ["", "## Summary: RB vs each method (win = RB significantly higher, Holm p<0.05)", "",
            "| model | win | tie | loss |", "|---|---|---|---|"]
    head += [f"| {m} | {summ[m]['win']} | {summ[m]['tie']} | {summ[m]['loss']} |" for m in MODELS]
    head += ["", "## Comparisons whose verdict depends on the model", ""] + (flips or ["- none"])
    open(rio.table_path("tables_thr_sensitivity.md"), "w").write("\n".join(out[:4] + head + out[4:]) + "\n")
    print("\n".join(head))


if __name__ == "__main__":
    main()
