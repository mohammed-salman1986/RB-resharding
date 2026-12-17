"""Item 09 analysis: second trust model, spam load vs discard, CST cost, migration cost (post hoc), scale.
   python3 revision/09_validity/analyze_validity.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REV = os.path.dirname(HERE); sys.path.insert(0, REV)
import numpy as np                                                    # noqa: E402
from common_analysis import load, table, compare_md, per_run, boot    # noqa: E402

order = ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "SDE+TH", "TBSD-GA+TH", "Trust-based"]
md = []
if os.path.exists(os.path.join(HERE, "validity.jsonl")):
    R, bad = load(os.path.join(HERE, "validity.jsonl"))
    md += compare_md(table(R), "Trust-Safe-CST-RB+TH", "Item 09 — validity checks (cycles 1-11)", os.path.join(HERE, "out_validity"), order=order)
# migration cost, post hoc: net thr = thr * (1 - kappa * moved)
out = ["", "## Migration cost (post hoc): net throughput = throughput × (1 − κ · fraction moved)", "",
       "Applied per decision to the confirmatory on-off runs (item 02, condition B, late window 13-44, raw throughput) and to "
       "item 05b (cycles 1-11, relative to Random's net throughput).", "",
       "| data | method | κ = 0 | κ = 0.1 | κ = 0.25 | κ = 0.5 |", "|---|---|---|---|---|---|"]
src = os.path.join(REV, "02_onoff", "confirm_onoff.jsonl")
if os.path.exists(src):
    R2, _ = load(src)
    for a in ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "SDE+TH", "TBSD-GA+TH", "Trust-based", "RBv-binary+TH"]:
        rr = [r for r in R2 if r["agent"] == a and r["tag"] == "B_p8_startON"]
        vals = [np.mean([np.mean([y["throughput"] * (1 - k * y["moved"]) for y in r["rows"][13:]]) for r in rr]) for k in (0, .1, .25, .5)]
        out.append(f"| item 02 B (raw) | {a} | " + " | ".join(f"{v:.3f}" for v in vals) + " |")
src = os.path.join(REV, "05b_baselines", "baselines.jsonl")
if os.path.exists(src):
    R3, _ = load(src)
    for tag in ["100/8 h=20", "50/4 h=10", "on-off 8", "sigma=0.10"]:
        rnd = {r["seed"]: r for r in R3 if r["agent"] == "Random" and r["tag"] == tag}
        for a in ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "NCSA-NP-a-Shield+TH", "MeanTrust-Bal+TH", "SDE+TH", "TBSD-GA+TH", "Trust-based"]:
            rr = [r for r in R3 if r["agent"] == a and r["tag"] == tag]
            if not rr:
                continue
            vals = []
            for k in (0, .1, .25, .5):
                net = lambda r: np.mean([y["throughput"] * (1 - k * y["moved"]) for y in r["rows"][1:]])
                vals.append(np.mean([net(r) / net(rnd[r["seed"]]) for r in rr]))
            out.append(f"| 05b {tag} (rel.) | {a} | " + " | ".join(f"{v:.3f}" for v in vals) + " |")
scale = []
if os.path.exists(os.path.join(HERE, "scale.jsonl")):
    S, _ = load(os.path.join(HERE, "scale.jsonl"))
    scale += ["", "## Scale: decision time per cycle and peak memory (5 seeds, 6 cycles, one process per run, 1 core)", "",
            "| N/D | method | mean decision s | max decision s | peak memory MB | over-limit % | moved % |", "|---|---|---|---|---|---|---|"]
    for tag in sorted({r["tag"] for r in S}, key=lambda t: int(t.split()[1].split("/")[0])):
        for a in order[:4]:
            rr = [r for r in S if r["tag"] == tag and r["agent"] == a]
            if not rr:
                continue
            ds = [y["decide_s"] for r in rr for y in r["rows"] if y["triggered"]]
            pr = [per_run(r) for r in rr]
            scale.append(f"| {tag.split()[1]} | {a} | {np.mean(ds):.3f} | {np.max(ds):.3f} | {max(r['maxrss_mb'] for r in rr):.0f} | "
                       f"{np.mean([p['over'] for p in pr]):.2f} | {np.mean([p['moved'] for p in pr]):.1f} |")
open(os.path.join(HERE, "out_validity.md"), "a").write("\n".join(out) + "\n")
# scale table in its own file (Supplementary Table S20)
open(os.path.join(HERE, "out_scale.md"), "w").write("\n".join(["# Item 09 — scale (time and memory)"] + scale) + "\n")
print("\n".join(md[:20] + out + scale))
