"""Item 11b correction (expert's second review, 18 Dec 2026): density of the transaction graph that GNN-OSS sees at
each decision, computed from the positive off-diagonal entries of the observed matrix phi with each unordered pair
counted once, plus the exact number of suspect pairs WITHOUT an edge (the population from which eq. 9-10 sample).
Replays GNN-OSS[ref]+TH on seeds 1300-1319, both settings; the replay must reproduce the stored log_sus_pairs exactly.
   python3 revision/11b_gnn_sensitivity/graph_density_check.py  ->  graph_density_check.csv/.md"""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE))); sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np                                       # noqa: E402
from hdshard.config import Config                        # noqa: E402
from hdshard_v3 import baselines2026 as B, sim3          # noqa: E402
from run_gnn_sensitivity import SETTINGS, SEEDS          # noqa: E402

cap = []
_orig = B.GNNOSS.reshard


def _spy(self, obs):
    phi, N = obs.phi, obs.cfg.N
    iu = np.triu_indices(N, 1)
    s = np.flatnonzero(obs.G < obs.cfg.rho_t)
    su = np.triu_indices(s.size, 1)
    nonedge = int((obs.phi[s[su[0]], s[su[1]]] == 0).sum()) if s.size >= 2 else 0
    cap.append(dict(density=float((phi[iu] > 0).mean()), sus=int(s.size), sus_pairs_total=int(s.size * (s.size - 1) // 2),
                    sus_nonedge_pairs=nonedge))
    return _orig(self, obs)


B.GNNOSS.reshard = _spy
stored = {}
for l in open(os.path.join(HERE, "gnn_sensitivity.jsonl")):
    r = json.loads(l)
    if r["agent"] == "GNN-OSS[ref]+TH":
        stored[(r["tag"], r["seed"])] = r["rows"]
rows, mism = [], 0
for t, kw in SETTINGS.items():
    for s in SEEDS:
        cap.clear()
        res = sim3.run(Config(cycles=12, seed=s, **kw), "GNN-OSS[ref]+TH")
        k = 0
        for y, z in zip(res["rows"], stored[(t, s)]):
            if not y["triggered"]:
                continue
            c = cap[k]; k += 1
            mism += int(y.get("log_sus_pairs") != z.get("log_sus_pairs"))
            if y["cycle"] >= 1:
                rows.append(dict(setting=t, seed=s, cycle=y["cycle"], log_sus_pairs=y.get("log_sus_pairs"), **c))
with open(os.path.join(HERE, "graph_density_check.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
md = ["# Item 11b — transaction-graph density and suspect pairs per decision (GNN-OSS ref, seeds 1300-1319, cycles 1-11)", "",
      f"Replay vs stored log_sus_pairs: {mism} mismatches.", "",
      "| setting | cycles | density mean | density min | density max | suspect pairs without an edge (mean) | cycles with >= 1 such pair |", "|---|---|---|---|---|---|---|"]
for t in SETTINGS:
    r = [x for x in rows if x["setting"] == t]; d = np.array([x["density"] for x in r]); ne = np.array([x["sus_nonedge_pairs"] for x in r])
    md.append(f"| {t} | {len(r)} | {d.mean():.4f} | {d.min():.4f} | {d.max():.4f} | {ne.mean():.4f} | {(ne > 0).sum()} |")
open(os.path.join(HERE, "graph_density_check.md"), "w").write("\n".join(md) + "\n")
print("\n".join(md))
