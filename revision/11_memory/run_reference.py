"""V15 action plan, section 2: re-run the Section 6.9 condition B (seeds 400-439, RB and Hybrid) with the branch code and
the memory switch OFF; must reproduce the v15 records (late rate 8.68 %, moved 28.16 %) decision by decision.
   python3 revision/11_memory/run_reference.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "revision", "02_onoff"))
import numpy as np                                       # noqa: E402
from hdshard_v3.grid import run_grid, load               # noqa: E402
from onoff_metrics import run_metrics                    # noqa: E402

M = ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH"]
jobs = [("B_p8_startON", dict(N=100, D=8, h=20, seed=s, onoff_period=8, cycles=45), a) for a in M for s in range(400, 440)]
out = os.path.join(HERE, "reference_B.jsonl")
run_grid(out, jobs)
new = {(r["agent"], r["seed"]): r for r in load(out) if r["status"] == "ok"}
old = {(r["agent"], r["seed"]): r for r in load(os.path.join(ROOT, "revision", "02_onoff", "confirm_onoff.jsonl"))
       if r["tag"] == "B_p8_startON" and r["agent"] in M}
SKIP = {"decide_s", "train_s", "train_cpu_s", "infer_s"}
mism = sum(any(x[k] != y[k] for x, y in zip(old[k_]["rows"], new[k_]["rows"]) for k in x if k not in SKIP) for k_ in old)
lines = ["# Reference check (memory OFF) — Section 6.9 condition B, seeds 400-439", "",
         f"Records compared with v15 (revision/02_onoff/confirm_onoff.jsonl): {len(old)}; runs with any differing field: {mism}", "",
         "| method | late over-limit % (13-44) | moved % (13-44) | early over-limit % (1-11) |", "|---|---|---|---|"]
for a in M:
    ms = [run_metrics(new[(a, s)]["rows"], 8) for s in range(400, 440)]
    lines.append(f"| {a} | {np.mean([m['late_rate'] for m in ms]):.2f} | {np.mean([m['moved'] for m in ms]):.2f} | "
                 f"{np.mean([m['early_rate'] for m in ms]):.2f} |")
open(os.path.join(HERE, "reference_check.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
