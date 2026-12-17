"""Reproduce one experiment run and compare it with the stored result.

    python reproduce_one.py                                   # RB, N=100, D=8, h=20, seed 100 (stage6_final)
    python reproduce_one.py --agent "Trust-based" --N 200 --D 8 --h 40 --seed 105
    python reproduce_one.py --stage stage8_sde --agent "SDE+TH" --N 100 --D 8 --h 20 --seed 100
    python reproduce_one.py --onoff_period 2                  # extra Config keys: --trust_noise, --onoff_period

It rebuilds the same job key as run_experiments.py, runs it once, and reports the
largest per-cycle difference against the stored record in results_v2/raw/<stage>.jsonl
(throughput, over-limit shards, moved nodes, CST). Timing fields are not compared.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hdshard.config import Config  # noqa: E402
from hdshard.sim import run  # noqa: E402
from run_experiments import key  # noqa: E402

COMPARE = ["throughput", "corrupted", "moved", "cst_ratio", "honest_in_over", "affected_tx"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="stage6_final")
    ap.add_argument("--agent", default="Trust-Safe-CST-RB+TH", help="RB = Trust-Safe-CST-RB+TH")
    ap.add_argument("--N", type=int, default=100)
    ap.add_argument("--D", type=int, default=8)
    ap.add_argument("--h", type=int, default=20)
    ap.add_argument("--seed", type=int, default=100)
    ap.add_argument("--cycles", type=int, default=12)
    ap.add_argument("--trust_noise", type=float)
    ap.add_argument("--onoff_period", type=int)
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--legacy_v1", action="store_true", help="old code paths; compare with results_v1/")
    ap.add_argument("--results", default=None, help="raw results folder to compare with (results_v1 with --legacy_v1)")
    a = ap.parse_args()
    kw = dict(N=a.N, D=a.D, h=a.h, cycles=a.cycles, seed=a.seed)
    for k in ("trust_noise", "onoff_period", "epochs"):
        if getattr(a, k) is not None:
            kw[k] = getattr(a, k)
    run_kw = dict(kw, legacy_v1=True) if a.legacy_v1 else kw
    k = key(a.stage, kw, a.agent)
    print("job key:", k)
    t = time.time()
    res = run(Config(**run_kw), a.agent)
    print(f"ran {len(res['rows'])} cycles in {time.time() - t:.1f} s")
    rows = res["rows"][1:]                       # cycle 0 is excluded from every table
    m = lambda rs, f: sum(r[f] for r in rs) / len(rs)
    print("this run (mean over cycles 1..):",
          {f: round(m(rows, f), 4) for f in COMPARE if f in rows[0]})

    folder = a.results or ("results_v1" if a.legacy_v1 else os.path.join("results_v2", "raw"))
    path = os.path.join(HERE, folder, f"{a.stage}.jsonl")
    old = None
    if os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                if line.strip():
                    r = json.loads(line)
                    if r.get("agent") == a.agent and r.get("kw") == kw and r.get("status") == "ok":  # v1 keys have no version prefix
                        old = r
    if old is None:
        print(f"no stored record with this key in {path}; nothing to compare")
        return
    diff = 0.0
    for r_new, r_old in zip(res["rows"], old["rows"]):
        for f in COMPARE:
            if f in r_new and f in r_old:
                diff = max(diff, abs(float(r_new[f]) - float(r_old[f])))
    print("stored run (mean over cycles 1..):",
          {f: round(m(old["rows"][1:], f), 4) for f in COMPARE if f in old["rows"][1]})
    print(f"largest per-cycle difference vs stored record: {diff:.3g}",
          "-> IDENTICAL" if diff < 1e-9 else "-> DIFFERENT (check numpy version / BLAS)")


if __name__ == "__main__":
    main()
