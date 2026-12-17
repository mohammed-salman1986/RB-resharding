"""Compares the independent confirmation (stage9_confirm, seeds 200-219) with the verdicts expected from the
v2 final test (seeds 100-119), as frozen in results_v2/confirm_plan.md. Run after `final_tables.py confirm`.
Writes results_v2/tables/confirm_check.md. The two seed sets are compared, never pooled."""
import csv
import resultsio as rio

METHODS = ["Hybrid", "Trust-based", "TBSD-GA+TH", "SDE+TH", "HD-Shard-Full+TH", "PN-DQN-Full+TH"]


def verdict(d, p, rb_better_if_pos):
    if p >= 0.05:
        return "n.s."
    return "RB better" if (d > 0) == rb_better_if_pos else "RB worse"


def load(name):
    rows = list(csv.DictReader(open(rio.table_path(name))))
    rb = {r["setting"]: r for r in rows if r["method"] == "RB"}
    out = {}
    for r in rows:
        if r["method"] in METHODS:
            R = rb[r["setting"]]
            out[(r["setting"], r["method"])] = dict(
                thr=verdict(float(R["thr"]) - float(r["thr"]), float(r["thr_p"]), True),
                over=verdict(float(R["over"]) - float(r["over"]), float(r["over_p"]), False),
                d_thr=float(R["thr"]) - float(r["thr"]), d_over=float(R["over"]) - float(r["over"]),
                rb_thr=float(R["thr"]), rb_over=float(R["over"]))
    return out


def main():
    exp, got = load("tables_paper.csv"), load("tables_paper_confirm.csv")
    n = {m: [0, 0] for m in ("thr", "over")}
    flips = []
    lines = ["# Independent confirmation vs final test (verdict categories, Holm p < 0.05)", "",
             f"Code {rio.CODE_VERSION}; final test seeds 100-119, confirmation seeds 200-219 (plan: results_v2/confirm_plan.md).", "",
             "| Setting | Method | thr: final -> confirm | over-limit: final -> confirm | RB - method thr (final / confirm) |",
             "|---|---|---|---|---|"]
    for k, e in exp.items():
        g = got.get(k)
        if g is None:
            continue
        for m in ("thr", "over"):
            n[m][0] += 1
            n[m][1] += e[m] == g[m]
            if e[m] != g[m]:
                flips.append(f"- {k[0]}, {k[1]}, {m}: {e[m]} -> {g[m]}")
        lines.append(f"| {k[0]} | {k[1]} | {e['thr']} -> {g['thr']} | {e['over']} -> {g['over']} | "
                     f"{e['d_thr']:+.3f} / {g['d_thr']:+.3f} |")
    head = ["", "## Summary", "",
            f"- throughput verdicts reproduced: {n['thr'][1]} of {n['thr'][0]}",
            f"- over-limit verdicts reproduced: {n['over'][1]} of {n['over'][0]}",
            "", "## Verdicts that changed", ""] + (flips or ["- none"])
    rbl = ["", "## RB itself (final / confirm)", "", "| Setting | thr | over-limit |", "|---|---|---|"]
    seen = set()
    for (s, _), e in exp.items():
        if s in seen or (s, "Hybrid") not in got:
            continue
        seen.add(s)
        g = got[(s, "Hybrid")]
        rbl.append(f"| {s} | {e['rb_thr']:.3f} / {g['rb_thr']:.3f} | {100 * e['rb_over']:.2f}% / {100 * g['rb_over']:.2f}% |")
    open(rio.table_path("confirm_check.md"), "w").write("\n".join(lines[:4] + head + rbl + [""] + lines[4:]) + "\n")
    print("\n".join(head + rbl))


if __name__ == "__main__":
    main()
