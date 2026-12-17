"""Item 04: replays every RB run of the final (100-119) and confirmation (200-219) seeds with per-shard
diagnostics and checks, for each shard-cycle of cycles 1-11:
  (a) the exact identity  over-limit <=> H - FP + FN > f;
  (b) the old p. 22 statement (m = 0, H = f, FN >= 1 => over-limit): instances and counter-examples;
  (c) the corrected statement at the limit (H = f: over-limit <=> FN > FP): instances and counter-examples;
  (d) the repair floor: final V = V_min = max(0, H - C) and repair swaps = V(x0) - V_min in every cycle.
Output: condition_check.csv (one row per setting and seed group) + condition_check.md.
   python3 revision/04_proof/run_condition_check.py"""
from __future__ import annotations

import csv
import os
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import numpy as np                                            # noqa: E402

from hdshard.agents.safety import caps_of                     # noqa: E402
from hdshard.config import Config                             # noqa: E402
from hdshard_v3 import bounds as B, sim3                      # noqa: E402

SETTINGS = [("50/4 h=10", dict(N=50, D=4, h=10)), ("100/4 h=20", dict(N=100, D=4, h=20)),
            ("200/8 h=40", dict(N=200, D=8, h=40)), ("100/8 h=20", dict(N=100, D=8, h=20)),
            ("sigma=0.05", dict(N=100, D=8, h=20, trust_noise=0.05)), ("sigma=0.10", dict(N=100, D=8, h=20, trust_noise=0.10)),
            ("on-off 2", dict(N=100, D=8, h=20, onoff_period=2)), ("on-off 8", dict(N=100, D=8, h=20, onoff_period=8)),
            ("30%", dict(N=100, D=8, h=30))]


def one(arg):
    label, kw, seed = arg
    cfg = Config(cycles=12, seed=seed, **kw)
    rows = sim3.run(cfg, "Trust-Safe-CST-RB+TH", diag=True)["rows"]
    out = dict(identity_fail=0, shard_cycles=0, over=0, cycles=0, infeasible=0, floor_fail=0,
               old_inst=0, old_cex=0, new_inst=0, new_cex=0, at_limit_fn_eq_fp=0, at_limit_fn_gt_fp=0)
    for r in rows[1:]:
        H, A, FP, FN, f = (np.array(r[f"shard_{k}"]) for k in ("H", "A", "FP", "FN", "f"))
        n = np.array(r["shard_n"])
        over = A > f
        out["shard_cycles"] += len(f); out["over"] += int(over.sum()); out["cycles"] += 1
        out["identity_fail"] += int((B.exact_over(H, FP, FN, f) != over).sum())
        if r["triggered"]:
            m = int(r["log_m"])
            caps = caps_of(n, m)
            vmin = B.v_min(int(H.sum()), caps)
            V0 = int(np.maximum(np.array(r["prev_H"]) - caps, 0).sum())
            # final V after the whole decision (repair + balance + CST never raise V)
            Vend = int(np.maximum(H - caps, 0).sum())
            ok = Vend == vmin and int(r["log_repair_swaps"]) == V0 - vmin
            out["floor_fail"] += int(not ok)
            out["infeasible"] += int(vmin > 0)
            if m == 0 and vmin == 0:            # the reviewer's population: feasible cycles with margin 0
                old = B.old_condition(H, FN, f)
                out["old_inst"] += int(old.sum()); out["old_cex"] += int((old & ~over).sum())
        lim = H == f
        new = B.at_limit_condition(H, FP, FN, f)
        out["new_inst"] += int(new.sum()); out["new_cex"] += int((new & ~over).sum() + (lim & ~new & over).sum())
        out["at_limit_fn_eq_fp"] += int((lim & (FN == FP) & (FN >= 1)).sum())
        out["at_limit_fn_gt_fp"] += int((lim & (FN > FP)).sum())
    return label, seed, out


if __name__ == "__main__":
    jobs = [(l, kw, s) for l, kw in SETTINGS for s in list(range(100, 120)) + list(range(200, 220))]
    with Pool(int(os.environ.get("PROCS", os.cpu_count()))) as p:
        res = p.map(one, jobs)
    agg = {}
    for label, seed, o in res:
        g = "100-119" if seed < 200 else "200-219"
        a = agg.setdefault((label, g), dict.fromkeys(o, 0))
        for k, v in o.items():
            a[k] += v
    cols = list(next(iter(agg.values())).keys())
    with open(os.path.join(HERE, "condition_check.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["setting", "seeds"] + cols)
        for (l, g), a in agg.items():
            w.writerow([l, g] + [a[c] for c in cols])
    tot = {c: sum(a[c] for a in agg.values()) for c in cols}
    md = ["# Item 04 — exact over-limit condition and repair floor (RB, all 360 runs, cycles 1-11)", "",
          "| setting | seeds | shard-cycles | over-limit | identity failures | old statement: instances / counter-ex. (feasible, m=0) "
          "| corrected (H=f, FN>FP): instances / counter-ex. | H=f, FN=FP>=1 (not over) | cycles | infeasible | floor failures |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (l, g), a in agg.items():
        md.append(f"| {l} | {g} | {a['shard_cycles']} | {a['over']} | {a['identity_fail']} | {a['old_inst']} / {a['old_cex']} | "
                  f"{a['new_inst']} / {a['new_cex']} | {a['at_limit_fn_eq_fp']} | {a['cycles']} | {a['infeasible']} | {a['floor_fail']} |")
    md.append(f"| **all** | | {tot['shard_cycles']} | {tot['over']} | {tot['identity_fail']} | {tot['old_inst']} / {tot['old_cex']} | "
              f"{tot['new_inst']} / {tot['new_cex']} | {tot['at_limit_fn_eq_fp']} | {tot['cycles']} | {tot['infeasible']} | {tot['floor_fail']} |")
    open(os.path.join(HERE, "condition_check.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
