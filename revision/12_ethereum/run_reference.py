"""Spec step 3/tests: before and after the change, the synthetic path must reproduce stored v2 runs
(initial allocation, attackers, traffic per cycle and all metrics; timings excluded).
Sample: every batch-1 method on case 3 seed 100 and case 8 seed 101; every batch-2 method on case 6 seed 200.
   python3 revision/12_ethereum/run_reference.py   -> reference_synthetic.jsonl, reference_check.md"""
import glob, json, os
from common_eth import *                                    # noqa
from hdshard_v3.grid import run_grid, load

def kw_of(case, seed):
    return dict(CASES[case], cycles=CYCLES, seed=seed)

jobs = [("ref", kw_of(3, 100), a) for a in BATCH1_METHODS] + [("ref", kw_of(8, 101), a) for a in BATCH1_METHODS] + \
       [("ref", kw_of(6, 200), a) for a in BATCH2_METHODS]
out = os.path.join(HERE, "reference_synthetic.jsonl")
FIELDS = ["cycle", "triggered", "reward", "moved", "trust_honest", "trust_dishonest", "max_att_shard", "excess",
          "honest_in_over", "affected_tx", "throughput", "cst_ratio", "corrupted", "corrupted_frac", "any_corrupted",
          "size_gap"]
if __name__ == "__main__":
    run_grid(out, jobs, fields=FIELDS)
    old = {}
    for f in glob.glob(os.path.join(ROOT, "results_v2", "raw", "*.jsonl")):
        for l in open(f):
            r = json.loads(l)
            if r.get("status", "ok") != "ok": continue
            c = json.loads(r["cfg"]); k = (r["agent"], c["N"], c["D"], c["h"], c["seed"], c["trust_noise"], c["onoff_period"], c["cycles"], json.dumps(c["extra"]))
            old.setdefault(k, r)
    lines = ["# Synthetic path reproduces stored v2 runs", "", "| case | seed | method | rows | differing fields |", "|---|---|---|---|---|"]
    bad = 0
    for r in load(out):
        c = dict(Config_kw := r["kw"]); from hdshard.config import Config; cf = Config(**c)
        k = (r["agent"], cf.N, cf.D, cf.h, cf.seed, cf.trust_noise, cf.onoff_period, cf.cycles, "{}")
        o = old.get(k)
        case = [i for i, v in CASES.items() if all(c.get(x) == y for x, y in v.items()) and all(c.get(x, 0) == 0 for x in ("trust_noise", "onoff_period") if x not in v)][0]
        if o is None:
            lines.append(f"| {case} | {cf.seed} | {r['agent']} | - | NO STORED RUN |"); bad += 1; continue
        diff = sorted({f for a, b in zip(o["rows"], r["rows"]) for f in FIELDS if f in a and a[f] != b.get(f)})
        bad += bool(diff) or len(o["rows"]) != len(r["rows"])
        lines.append(f"| {case} | {cf.seed} | {r['agent']} | {len(r['rows'])} | {', '.join(diff) or 'none'} |")
    lines += ["", f"Runs compared: {len(load(out))}; runs with any difference or missing reference: {bad}"]
    open(os.path.join(HERE, "reference_check.md"), "w").write("\n".join(lines) + "\n"); print(lines[-1])
