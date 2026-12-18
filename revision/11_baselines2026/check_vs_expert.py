"""Automatic comparison of the v2 outputs with the expert's verification values (expert_check.csv, transcribed from
RB_Item11_Revision_AR.pdf, 18 Dec 2026, page 2 and page 1).   python3 revision/11_baselines2026/check_vs_expert.py"""
import csv, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out_v2")
rows = list(csv.DictReader(open(os.path.join(OUT, "comparisons.csv"))))
sens = list(csv.DictReader(open(os.path.join(OUT, "sensitivity_holm.csv"))))
psd = list(csv.DictReader(open(os.path.join(HERE, "kernel_psd_check.csv"))))
summ = open(os.path.join(OUT, "summary.md")).read()


def verdicts(m, k):
    return Counter(r["verdict"] for r in rows if r["method"] == m and r["metric"] == k)


def mean_over(m, t):
    sec = summ.split("## over-limit %")[1].split("##")[0]
    head = [h.strip() for h in sec.strip().splitlines()[0].strip("|").split("|")]
    lab = {"Trust-Safe-CST-RB+TH": "RB", "HMMShard+TH": "HMMShard"}[m]
    line = next(l for l in sec.splitlines() if l.startswith(f"| {lab} |"))
    return line.strip("|").split("|")[head.index(t)].strip()


out = ["# Automatic check against the expert's values", "", "| item | method | metric | expected | ours | match |", "|---|---|---|---|---|---|"]
bad = 0
for e in csv.DictReader(open(os.path.join(HERE, "expert_check.csv"))):
    it, m, k, x = e["item"], e["method"], e["metric"], e["expected"]
    if it == "rb_better_count": y = str(verdicts(m, k)["RB better"])
    elif it == "ns_count": y = str(verdicts(m, k)["n.s."])
    elif it == "ns_setting": y = ",".join(r["setting"] for r in rows if r["method"] == m and r["metric"] == k and r["verdict"] == "n.s.")
    elif it == "mean_over_rb": y = mean_over("Trust-Safe-CST-RB+TH", k)
    elif it == "mean_over_method": y = mean_over(m, k)
    elif it == "families": y = str(len({(r["setting"], r["metric"]) for r in rows}))
    elif it == "comparisons": y = str(len(rows))
    elif it == "decisions_changed_vs_holm8": y = str(sum(int(r["changed"]) for r in sens))
    elif it == "psd_violating":
        r = [p for p in psd if p["agent"] == m]; y = f"{sum(int(p['violating']) for p in r)}/{len(r)}"
    elif it == "psd_min_eig": y = f"{min(float(p['min_eig']) for p in psd if p['agent'] == m):.4f}"
    ok = x == y; bad += not ok
    out.append(f"| {it} | {m} | {k} | {x} | {y} | {'yes' if ok else 'NO'} |")
out += ["", f"Mismatches: {bad}"]
open(os.path.join(OUT, "check_vs_expert.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
