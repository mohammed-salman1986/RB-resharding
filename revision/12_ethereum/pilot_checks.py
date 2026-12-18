"""Pilot / batch checks on stored records (spec page 5): identical external inputs across methods, matrix
properties of the evaluated traffic, case-9 pressure, failures and empty windows.
   python3 revision/12_ethereum/pilot_checks.py <which>   -> out/<which>_checks.md"""
import collections, json, os, sys
from common_eth import *                                      # noqa
import numpy as np
from hdshard_v3.grid import load
which = sys.argv[1]
recs = load(os.path.join(HERE, f"eth_{which}.jsonl"))
fails = [r for r in recs if r["status"] != "ok"]
ok = [r for r in recs if r["status"] == "ok"]
g = collections.defaultdict(list)
for r in ok:
    k = r["kw"]; g[(k["N"], k["D"], k["h"], k.get("trust_noise", 0), k.get("onoff_period", 0), k["seed"])].append(r)
mism = 0
for key, rs in g.items():
    ref = rs[0]["rows"]
    for r in rs[1:]:
        if [x["phi_sha"] for x in r["rows"]] != [x["phi_sha"] for x in ref] or any(
                r["rows"][0][f] != ref[0][f] for f in ("phi0_sha", "dish_sha", "alloc0_sha")):
            mism += 1
zero = sum(1 for r in ok for x in r["rows"] if x["model_volume_B"] == 0)
neg = sum(1 for r in ok for x in r["rows"] if not np.isfinite(x["traffic_volume"]) or x["traffic_volume"] < 0)
undef = sum(1 for r in ok if r["agent"] == "Random" and np.mean([x["throughput"] for x in r["rows"][1:]]) == 0)
c9 = [r for r in ok if r["kw"]["h"] == 30 and r["kw"]["N"] == 100]
L = [f"# Checks - {which}", "",
     f"- Records: {len(recs)}; failed: {len(fails)}" + (f" ({', '.join(r['agent'] + ' seed ' + str(r['seed']) for r in fails)})" if fails else ""),
     f"- Groups (case, seed): {len(g)}; runs whose traffic fingerprints, attackers or initial allocation differ from the "
     f"first method of the same case and seed: {mism}",
     f"- Windows with zero recorded volume: {zero}; non-finite or negative evaluated volume: {neg}",
     f"- Random runs with zero mean throughput (ratio undefined): {undef}",
     f"- Case 9 (h=30, capacity 28 < 30 attackers): runs {len(c9)}, all with >=1 over-limit shard: "
     f"{all(any(x['corrupted'] > 0 for x in r['rows']) for r in c9) if c9 else 'n/a'} (expected, not a code error)"]
open(os.path.join(HERE, "out", f"{which}_checks.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
