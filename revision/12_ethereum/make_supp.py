"""Supplementary tables S24-S29 for the Ethereum section (markdown, same style as RB_supplementary_v5_x.md).

   python3 revision/12_ethereum/make_supp.py   -> paper_section/eth_supplementary.md
S24/S25: segments 100-119 (17 methods) throughput / over-limit; S26/S27: segments 200-219 (8 methods);
S28: top-active sample sensitivity, segments 200-219; S29: sample diagnostics, calibration and completeness."""
import csv, json, os
from common_eth import *                                          # noqa
from make_tex import SHORT, OUT

CASE_NAME = {1: "50/4", 2: "100/4", 3: "100/8", 4: "200/8", 5: "σ=0.05", 6: "σ=0.10", 7: "on-off 2", 8: "on-off 8",
             9: "30% attackers"}


def p(x):
    x = float(x)
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def table(which, metric, num, title):
    R = [r for r in csv.DictReader(open(os.path.join(HERE, "out", f"{which}_comparisons.csv")))
         if r["metric"] == metric and r["source"] in ("trace", "synthetic")]
    mult, unit = (1.0, "") if metric == "thr_rel" else (100.0, " pp")
    L = [f"### Table {num}. {title}", "",
         "RB − method (mean over 20 segments) with paired bootstrap 95% CI and Holm-adjusted exact Wilcoxon p, on "
         "Ethereum (trace) traffic; the synthetic column repeats the same comparison on the stored synthetic runs of the "
         "same seeds. " + ("Throughput relative to Random; positive favours RB." if metric == "thr_rel"
                            else "Over-limit shards in percentage points; negative favours RB.") +
         f" RB level on trace traffic is given in the first row of each setting.", "",
         "| Setting | Method | Trace: RB − method [95% CI] | Holm p | Synthetic: RB − method | Holm p |",
         "|---|---|---|---|---|---|"]
    for c in CASES:
        tr = [r for r in R if int(r["case"]) == c and r["source"] == "trace"]
        if not tr: continue
        ref = float(tr[0]["mean_ref"]) * mult
        L.append(f"| {CASE_NAME[c]} | RB level | {ref:.3f}{unit} | | | |" if metric == "thr_rel"
                 else f"| {CASE_NAME[c]} | RB level | {ref:.2f}%  | | | |")
        for r in tr:
            sy = next((q for q in R if q["source"] == "synthetic" and q["method"] == r["method"] and int(q["case"]) == c), None)
            f = (lambda v: f"{float(v) * mult:+.3f}") if metric == "thr_rel" else (lambda v: f"{float(v) * mult:+.2f}")
            L.append(f"| {CASE_NAME[c]} | {SHORT.get(r['method'], r['method'])} | {f(r['diff'])} [{f(r['lo'])}, {f(r['hi'])}] | "
                     f"{p(r['holm_p'])} | {f(sy['diff']) if sy else '–'} | {p(sy['holm_p']) if sy else '–'} |")
    return L + [""]


def diagnostics():
    iso = list(csv.DictReader(open(os.path.join(HERE, "isolation_summary.csv"))))
    cal = json.load(open(os.path.join(HERE, "calibration_bfs.json")))
    fr = json.load(open(os.path.join(HERE, "plan_freeze_bfs.json")))
    L = ["### Table S29. Ethereum traffic: sample diagnostics, calibration and completeness", "",
         "Isolated address = no transfer with any other sampled address in the window (raw records, before attacks). "
         "Means over the segments of each set (min–max).", "",
         "| Set | Sample | N | Isolated at selection | Isolated per traffic window | Isolated in all 13 windows | Top-address share (traffic windows) |",
         "|---|---|---|---|---|---|---|"]
    for role, name in (("batch1", "100–119"), ("batch2", "200–219")):
        for sel, sname in (("bfs", "connected (main)"), ("top", "top-active (sensitivity)")):
            for N in (50, 100, 200):
                X = [r for r in iso if r["role"] == role and r["selector"] == sel and int(r["N"]) == N]
                g = lambda k: [float(r[k]) for r in X]
                m = lambda k: f"{100 * sum(g(k)) / len(X):.0f}% ({100 * min(g(k)):.0f}–{100 * max(g(k)):.0f})"
                L.append(f"| {name} | {sname} | {N} | {m('sel_isolated_share')} | {m('eval_isolated_share_mean')} | "
                         f"{m('isolated_throughout_share')} | {sum(g('eval_top_address_share_mean')) / len(X):.2f} |")
    L += ["", "Calibration factor (mean synthetic base volume / mean trace volume, exploration segments 10–14 only): " +
          ", ".join(f"{k} {v:.3f}" for k, v in cal["scale"].items()) +
          ". The 100/4 and 100/8 factors differ only through the synthetic numerator (base volume per pair 2 + 8/D); "
          "the trace denominator is identical.", "",
          "Completeness: segments 100–119, 3,060 of 3,060 runs; segments 200–219, 1,440 of 1,440 runs; no failed run; "
          "every record carries the frozen code fingerprint " + fr["v3_code_sha256"][:16] + "…; for every setting and "
          "segment all methods received identical traffic, attackers and initial allocation (fingerprint check); no "
          "traffic window had zero volume. All Holm-significant differences of Tables S24–S27 kept a 95% CI excluding "
          "zero under a moving-block bootstrap with blocks of four adjacent segments.", ""]
    return L


def main():
    L = ["## Ethereum transaction traffic (Section 6.14)", ""]
    L += table("bfs1", "thr_rel", "S24", "Ethereum traffic, segments 100–119, connected sample: throughput")
    L += table("bfs1", "over", "S25", "Ethereum traffic, segments 100–119, connected sample: over-limit shards")
    L += table("bfs2", "thr_rel", "S26", "Ethereum traffic, segments 200–219, connected sample: throughput")
    L += table("bfs2", "over", "S27", "Ethereum traffic, segments 200–219, connected sample: over-limit shards")
    L += table("batch2", "thr_rel", "S28a", "Sensitivity, top-active sample, segments 200–219: throughput")
    L += table("batch2", "over", "S28b", "Sensitivity, top-active sample, segments 200–219: over-limit shards")
    L += diagnostics()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "eth_supplementary.md"), "w").write("\n".join(L) + "\n")
    print(len(L), "lines")


if __name__ == "__main__":
    main()
