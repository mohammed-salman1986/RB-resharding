"""Builds Tables S1-S5 (supplementary material) from the v2 table files in results_v2/tables/, which are
themselves regenerated from results_v2/raw by final_tables.py, thr_sensitivity.py, budget_tables.py and
report_tables.py qsearch. Writes results_v2/tables/supplementary_tables.md. Run make_tables.sh for everything."""
from __future__ import annotations
import csv
import resultsio as rio


def read(name):
    return open(rio.table_path(name)).read()


def body(md):
    """Drop the first heading line of a generated table file."""
    lines = md.splitlines()
    return "\n".join(lines[1:] if lines and lines[0].startswith("# ") else lines).strip()


def demote(md):
    """Push headings of a verbatim file below the section level."""
    return "\n".join("##" + l if l.startswith("#") else l for l in md.splitlines())


def pct(x):
    return f"{100 * float(x):.2f}%"


def main():
    rows = list(csv.DictReader(open(rio.table_path("tables_paper.csv"))))
    out = ["# Supplementary material: RB resharding", "",
           f"All tables: code version {rio.CODE_VERSION}, raw data results_v2/raw (completeness report: "
           "results_v2/completeness_report.md). Per-run mean over cycles 1-11; throughput divided by Random on the "
           "same seed and setting. Exact paired Wilcoxon with Holm correction inside each (setting, metric) family; "
           "bootstrap 95% CIs (B = 10000, seed 0) are not adjusted for multiplicity. 'n.s.' means no significant "
           "difference was observed, not equivalence.", "",
           "## Table S1. Full results with 95% confidence intervals (seeds 100–119)", "",
           "RB minus method in throughput/Random with bootstrap 95% CI and Holm p (positive = RB higher); "
           "over-limit rate with its Holm p. Moves = fraction of nodes moved per cycle.", "",
           "| Setting | Method | thr | RB − method [95% CI] (p) | over-limit (p) | moves |", "|---|---|---|---|---|---|"]
    last = None
    for r in rows:
        s = r["setting"] if r["setting"] != last else ""
        last = r["setting"]
        if r["method"] == "RB":
            cmp, ov, rb = "reference", pct(r["over"]), float(r["thr"])
        else:
            d = rb - float(r["thr"])
            cmp = f"{d:+.3f} [{float(r['thr_lo']):+.3f}, {float(r['thr_hi']):+.3f}] ({rio.fmt_p(float(r['thr_p']))})"
            ov = f"{pct(r['over'])} ({rio.fmt_p(float(r['over_p']))})"
        out.append(f"| {s} | {r['method']} | {float(r['thr']):.3f} | {cmp} | {ov} | {float(r['moved']):.2f} |")
    out += ["", "## Table S2. Damage measures (seeds 100–119)", "",
            "Means per cycle: largest number of attackers in one shard, attackers above f summed over over-limit "
            "shards, honest nodes in over-limit shards, share of transactions touching an over-limit shard.", ""]
    for st in dict.fromkeys(r["setting"] for r in rows):
        if "=" in st.split("h=")[1].split(",", 1)[-1] and "," in st.split("h=")[1]:
            continue                                    # damage tables only for baseline settings and h=30
        out += [f"**{st}**", "", "| Method | max attackers/shard | excess over f | honest nodes in over-limit shards | "
                "tx touching over-limit shards |", "|---|---|---|---|---|"]
        out += [f"| {r['method']} | {float(r['max_att']):.1f} | {float(r['excess']):.1f} | {float(r['hon_over']):.1f} | "
                f"{100 * float(r['aff_tx']):.1f}% |" for r in rows if r["setting"] == st] + [""]
    out += ["## Table S3. Throughput-model sensitivity (seeds 100–119)", "", body(read("tables_thr_sensitivity.md")), "",
            "## Table S4. DRL training budget (seeds 100–104; ×1 = 30 epochs × N steps per cycle)", "",
            body(read("tables_budget.md")), "",
            "## Table S5. Learned scoring vs exact evaluation (QSearch; development seeds 10–19)", "",
            "Run before the design was frozen (re-run with code v2). The reference is the Hybrid (Trust-Safe-CST+TH: "
            "shield, repair and safe CST search, without risk balancing), not RB. HD-QSearch and MLP-QSearch use the "
            "same swap set, budget and shield but rank swaps by a learned Q instead of the exact objective J. "
            "Differences are Hybrid − agent; Holm over the 2 comparisons per metric and setting.", "",
            body(read("tables_qsearch.md"))]
    import os
    if os.path.exists(rio.table_path("tables_paper_confirm.md")) and os.path.exists(rio.table_path("confirm_check.md")):
        out += ["", "## Table S6. Independent confirmation (seeds 200–219, plan frozen beforehand)", "",
                "Same analysis as S1 on 20 new seeds; reported separately, never pooled with seeds 100–119. The Holm "
                "family has 6 comparisons per metric and setting (RB vs each of the 6 other methods; Random is the "
                "throughput normaliser and is not tested). The verdict counts below are descriptive only. First the "
                "verdict comparison with the final test, then the full results.", "", body(read("confirm_check.md")),
                "", body(read("tables_paper_confirm.md"))]
    base = os.path.dirname(rio.table_path("x"))
    plan = os.path.join(base, "..", "confirm_plan.md")
    comp = os.path.join(base, "..", "completeness_report.md")
    if os.path.exists(plan):
        sha = open(plan.replace(".md", ".sha256")).read().strip() if os.path.exists(plan.replace(".md", ".sha256")) else ""
        out += ["", "## S7. Prespecified, dated analysis plan for the confirmation (verbatim)", "",
                "Written and hashed before seeds 200-219 were run; reproduced unchanged. " + (f"SHA-256 record: `{sha}`" if sha else ""),
                "", demote(body(open(plan).read()))]
    if os.path.exists(comp):
        out += ["", "## S8. Completeness report of the raw results (verbatim)", "", demote(body(open(comp).read()))]
    for name, title in (("run_level_breach.md", "## Table S9. Fraction of runs with at least one Byzantine-threshold breach (seeds 100–119)"),
                        ("run_level_breach_confirm.md", "## Table S9b. Fraction of runs with at least one Byzantine-threshold breach (confirmation seeds 200–219)"),
                        ("sde_exception_diag.md", "## Table S10. Diagnostic replay of the SDE+TH exception at trust noise 0.10 (100/8)")):
        if os.path.exists(rio.table_path(name)):
            out += ["", title, "", demote(body(read(name)))]
    open(rio.table_path("supplementary_tables.md"), "w").write("\n".join(out) + "\n")
    print(f"wrote {rio.table_path('supplementary_tables.md')} ({len(out)} lines)")


if __name__ == "__main__":
    main()
