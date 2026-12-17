"""Share of RB cycles where the estimated suspects exceed the capacity available to RB (feasible=False),
100/8, h=20 and h=30, seeds 100-119. Writes results_v2/tables/infeasible_rb.json (reruns RB with the current code)."""
import json
import numpy as np
import resultsio as rio
import hdshard.sim as S
from hdshard.config import Config

cap = {}
orig = S._loop


def loop(*a, **k):
    cap["agent"] = k["agent"]
    return orig(*a, **k)


S._loop = loop
out = {}
for h in (20, 30):
    inf = []
    for s in range(100, 120):
        S.run(Config(N=100, D=8, h=h, cycles=12, seed=s), "Trust-Safe-CST-RB+TH")
        ag = cap["agent"]
        ag = getattr(ag, "inner", ag)
        inf += [not x["feasible"] for x in ag.log]
    out[f"h={h}"] = dict(infeasible_frac=float(np.mean(inf)), cycles=len(inf))
    print(h, out[f"h={h}"])
out["code_version"] = rio.CODE_VERSION
json.dump(out, open(rio.table_path("infeasible_rb.json"), "w"), indent=1)
