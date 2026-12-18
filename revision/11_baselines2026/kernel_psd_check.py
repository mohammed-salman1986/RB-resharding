"""Item 11 revision: positive semi-definiteness of the FT-DPP kernel L = Q S* Q as built in OUR adaptation
(hdshard_v3/baselines2026.FTDPP). The DPP model requires L >= 0 (PSD). Our traffic distance
D_ij = 1 - phi_ij / max(phi) is not a Euclidean distance, so exp(-D^2 / 2 sigma^2) is not guaranteed to be a PSD kernel.

Sample (as in the expert's independent check): seeds 1200-1204, the 9 settings of item 11, 12 cycles, every FT-DPP
decision. A kernel is VIOLATING when its smallest eigenvalue is < -1e-8. The kernel is captured at the first
greedy_map call of each decision (the same L is used for all K committees). Nothing in the method is changed.
   python3 revision/11_baselines2026/kernel_psd_check.py   ->  kernel_psd_check.csv / .md"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np                                   # noqa: E402
from hdshard.config import Config                    # noqa: E402
from hdshard_v3 import baselines2026 as B, sim3      # noqa: E402
from run_baselines2026 import SETTINGS               # noqa: E402

TOL = -1e-8
cap = []
_orig = B.greedy_map


def _spy(L, pool, k):
    if len(pool) == L.shape[0]:                      # first committee of a decision: full pool
        cap.append(float(np.linalg.eigvalsh(L)[0]))
    return _orig(L, pool, k)


B.greedy_map = _spy
rows = []
for agent in ["FT-DPP+TH", "FT-DPP-half+TH"]:
    for tag, kw in SETTINGS.items():
        for seed in range(1200, 1205):
            cap.clear()
            sim3.run(Config(cycles=12, seed=seed, **kw), agent)
            for i, ev in enumerate(cap):
                rows.append(dict(agent=agent, tag=tag, seed=seed, decision=i, min_eig=ev, violating=int(ev < TOL)))
with open(os.path.join(HERE, "kernel_psd_check.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
md = ["# FT-DPP kernel PSD check (our adaptation; seeds 1200-1204, 9 settings, 12 cycles)", "",
      f"Violating = smallest eigenvalue < {TOL:g}.", "", "| version | kernels | violating | share | smallest eigenvalue |", "|---|---|---|---|---|"]
for agent in ["FT-DPP+TH", "FT-DPP-half+TH"]:
    r = [x for x in rows if x["agent"] == agent]
    v = sum(x["violating"] for x in r)
    md.append(f"| {agent} | {len(r)} | {v} | {100 * v / len(r):.2f}% | {min(x['min_eig'] for x in r):.4f} |")
md += ["", "| version | setting | kernels | violating |", "|---|---|---|---|"]
for agent in ["FT-DPP+TH", "FT-DPP-half+TH"]:
    for tag in SETTINGS:
        r = [x for x in rows if x["agent"] == agent and x["tag"] == tag]
        md.append(f"| {agent} | {tag} | {len(r)} | {sum(x['violating'] for x in r)} |")
open(os.path.join(HERE, "kernel_psd_check.md"), "w").write("\n".join(md) + "\n")
print("\n".join(md[:8]))
