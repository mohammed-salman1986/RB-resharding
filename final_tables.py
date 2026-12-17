"""Paper tables: RB (main method) vs every comparison method on the final seeds 100-119.
Reads the v2 raw records (results_v2/raw, via resultsio with preflight) of stage6_final, stage7_prior, stage7_drl,
stage7_smart200 and stage8_sde. Writes results_v2/tables/tables_paper.md, tables_paper.csv, per_run_means.csv
and comparison_counts.md.
 does the same for the independent confirmation (stage9_confirm, seeds 200-219)
and writes *_confirm files; the two sets are never pooled.
Statistics: per-run mean over cycles 1..11; throughput normalised by Random on the same seed and setting;
exact paired Wilcoxon, Holm within (setting, metric); percentile bootstrap CI (B=10000, seed 0) NOT adjusted
for multiplicity."""
from __future__ import annotations
import json
import numpy as np
import resultsio as rio
from analyze import wilcoxon_exact
from report_tables import ci95, holm

STAGES = ["stage6_final", "stage7_prior", "stage7_drl", "stage7_smart200", "stage8_sde"]
FILES = STAGES  # kept for older imports
REF = "Trust-Safe-CST-RB+TH"
ORDER = [REF, "Trust-Safe-CST+TH", "Trust-Safe-CST-RC+TH", "Trust-based", "TBSD-GA", "TBSD-GA+TH", "TrustBal-DE", "SDE", "SDE+TH",
         "TrustBal-DE+TH", "TbDd-PPO", "TbDd-PPO+TH", "SmartChain-PPO+TH", "HydraChain-MAPPO+TH",
         "HD-Shard-Full+TH", "PN-DQN-Full+TH"]
NAME = {REF: "RB", "Trust-Safe-CST+TH": "Hybrid", "Trust-Safe-CST-RC+TH": "RC"}
SEEDS = range(100, 120)
TAG = ""          # "" = paper tables (seeds 100-119); "_confirm" = stage9_confirm (seeds 200-219)
M = ["thr", "corr", "anyc", "moved", "cst", "dec", "train", "max_att", "excess", "hon_over", "aff_tx"]


def load():
    R = {}
    for r in rio.records(STAGES):  # STAGES may be replaced by configure()
        kw, rows = r["kw"], r["rows"][1:]
        extra = tuple(sorted((k, v) for k, v in kw.items() if k not in ("N", "D", "h", "cycles", "seed")))
        g = lambda k: float(np.mean([x[k] for x in rows]))
        R[(r["agent"], kw["N"], kw["D"], kw["h"], extra, kw["seed"])] = dict(
            thr=g("throughput"), corr=g("corrupted_frac"), anyc=g("any_corrupted"), moved=g("moved"),
            cst=g("cst_ratio"), dec=g("infer_s"), train=g("train_s"), max_att=g("max_att_shard"), excess=g("excess"),
            hon_over=g("honest_in_over"), aff_tx=g("affected_tx"))
    return R


def main():
    R = load()
    keys = sorted({k[1:5] for k in R if k[0] == REF})
    global CMP
    CMP = {}
    out, csv = [], ["setting,method,thr,thr_lo,thr_hi,thr_p,over,over_p,anyc,moved,cst,dec_ms,max_att,excess,hon_over,aff_tx,n"]
    for key in keys:
        N, D, h, extra = key
        lab = f"{N}/{D}, h={h}" + (", " + ", ".join(f"{k}={v}" for k, v in extra) if extra else "")
        rnd = {s: R[("Random", N, D, h, extra, s)]["thr"] for s in SEEDS if ("Random", N, D, h, extra, s) in R}
        rows, rel = [], {}
        for a in ORDER:
            v = [R.get((a, N, D, h, extra, s)) for s in SEEDS]
            if len(rnd) < 20:
                raise rio.PreflightError(f"Random reference incomplete for {lab}")
            if any(x is None for x in v):
                continue
            t = np.array([x["thr"] / rnd[s] for x, s in zip(v, SEEDS)])
            c = np.array([x["corr"] for x in v])
            rel[a] = (t, c, {m: np.mean([x[m] for x in v]) for m in M})
        others = [a for a in rel if a != REF]
        pt = holm(np.array([wilcoxon_exact(rel[REF][0], rel[a][0])[1] for a in others])) if others else []
        pc = holm(np.array([wilcoxon_exact(rel[REF][1], rel[a][1])[1] for a in others])) if others else []
        P = {a: (x, y) for a, x, y in zip(others, pt, pc)}
        out += [f"\n### {lab}\n", "| Method | thr/Random | RB - method [95% CI] (Holm p) | over-limit | (Holm p) | moved | CST | decision ms | train s/cycle |",
                "|---|---|---|---|---|---|---|---|---|"]
        for a, (t, c, mm) in rel.items():
            if a == REF:
                cmp, pc_ = "(reference)", ""
            else:
                d = rel[REF][0] - t
                lo, hi = ci95(d)
                cmp = f"{d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}] ({rio.fmt_p(P[a][0])})"
                pc_ = rio.fmt_p(P[a][1])
            out.append(f"| {NAME.get(a, a)} | {t.mean():.3f} | {cmp} | {mm['corr']:.2%} | {pc_} | {mm['moved']:.2f} | "
                       f"{mm['cst']:.3f} | {1000 * mm['dec']:.0f} | {mm['train']:.2f} |")
            lo, hi = ci95(rel[REF][0] - t) if a != REF else (0, 0)
            if a != REF:
                CMP[(lab, NAME.get(a, a))] = dict(thr=(float((rel[REF][0] - t).mean()), P[a][0], True),
                                                  over=(float((rel[REF][1] - c).mean()), P[a][1], False))
            csv.append(f"\"{lab}\",{NAME.get(a, a)},{t.mean():.4f},{lo:.4f},{hi:.4f},{P.get(a, (1, 1))[0]:.6f},"
                       f"{mm['corr']:.4f},{P.get(a, (1, 1))[1]:.6f},{mm['anyc']:.4f},{mm['moved']:.4f},{mm['cst']:.4f},"
                       f"{1000 * mm['dec']:.2f},{mm['max_att']:.2f},{mm['excess']:.2f},{mm['hon_over']:.2f},{mm['aff_tx']:.4f},{len(t)}")
        if h == 30 or extra == ():
            out += ["", "Damage measures:", "", "| Method | max attackers/shard | excess over f | honest nodes in over-limit shards | tx touching over-limit shards |",
                    "|---|---|---|---|---|"]
            for a, (t, c, mm) in rel.items():
                out.append(f"| {NAME.get(a, a)} | {mm['max_att']:.1f} | {mm['excess']:.1f} | {mm['hon_over']:.1f} | {mm['aff_tx']:.1%} |")
    out.insert(0, f"Code version {rio.CODE_VERSION}. Holm family: comparisons of RB with each other method, per metric, per setting. "
                  f"Seeds {SEEDS.start}-{SEEDS.stop - 1}" + (" (independent confirmation; frozen plan results_v2/confirm_plan.md)." if TAG else " (design frozen on dev seeds).") + " CI = percentile bootstrap 95% of the mean paired difference "
                  "(B=10000, seed 0), not adjusted for multiplicity. p<0.001 is shown as <0.001.")
    open(rio.table_path(f"tables_paper{TAG}.md"), "w").write("\n".join(out) + "\n")
    open(rio.table_path(f"tables_paper{TAG}.csv"), "w").write("\n".join(csv) + "\n")
    # per-run means (unit of analysis), every method/setting/seed
    pr = ["agent,N,D,h,extra,seed," + ",".join(M)]
    for (a, N, D, h, extra, sd), v in sorted(R.items(), key=lambda kv: str(kv[0])):
        ex = ";".join(f"{k}={x}" for k, x in extra)
        pr.append(f"{a},{N},{D},{h},{ex},{sd}," + ",".join(f"{v[m]:.6g}" for m in M))
    open(rio.table_path(f"per_run_means{TAG}.csv"), "w").write("\n".join(pr) + "\n")
    # counts and directions of every RB-vs-method comparison (not only wins)
    cnt = {m: dict(sig_rb_better=0, sig_rb_worse=0, ns_rb_higher=0, ns_rb_lower=0, equal=0) for m in ("thr", "over")}
    for (lab, meth), dd in CMP.items():
        for m, (d, p, better_if_pos) in dd.items():
            if d == 0:
                cnt[m]["equal"] += 1
            elif p < 0.05:
                cnt[m]["sig_rb_better" if (d > 0) == better_if_pos else "sig_rb_worse"] += 1
            else:
                cnt[m]["ns_rb_higher" if d > 0 else "ns_rb_lower"] += 1
    rep = ["# RB vs each method: counts and directions (Holm p < 0.05 = significant)", "",
           f"Code version {rio.CODE_VERSION}; {len(CMP)} comparisons per metric, {len(keys)} settings.",
           "thr: RB better = RB higher; over-limit: RB better = RB lower. 'No significant difference observed' "
           "is not evidence of equivalence.", "",
           "| metric | significant, RB better | significant, RB worse | n.s., RB numerically higher | n.s., RB numerically lower | identical |",
           "|---|---|---|---|---|---|"]
    for m, c in cnt.items():
        rep.append(f"| {m} | {c['sig_rb_better']} | {c['sig_rb_worse']} | {c['ns_rb_higher']} | {c['ns_rb_lower']} | {c['equal']} |")
    rep += ["", "## Significant results against RB", ""]
    rep += [f"- {lab}, {meth}: {m} diff (RB - method) {d:+.4f}, Holm p {rio.fmt_p(p)}"
            for (lab, meth), dd in CMP.items() for m, (d, p, b) in dd.items() if p < 0.05 and ((d > 0) != b)] or ["- none"]
    open(rio.table_path(f"comparison_counts{TAG}.md"), "w").write("\n".join(rep) + "\n")
    print("\n".join(out))


def configure(which: str) -> None:
    global STAGES, SEEDS, TAG
    if which == "confirm":
        STAGES, SEEDS, TAG = ["stage9_confirm"], range(200, 220), "_confirm"


if __name__ == "__main__":
    import sys
    configure(sys.argv[1] if len(sys.argv) > 1 else "paper")
    main()
