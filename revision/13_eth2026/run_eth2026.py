"""Item 13: HMMShard+TH and GNN-OSS+TH (item 11 code, unchanged) on the approved connected (bfs) Ethereum sample,
9 cases, confirmation seeds 200-219 = 360 new runs. Plan: plan_eth2026.md (frozen before any run).

   python3 revision/13_eth2026/run_eth2026.py refcheck [--deadline S]  # re-run RB + Random (360) to test reuse
   python3 revision/13_eth2026/run_eth2026.py main     [--deadline S]  # the 360 new runs

The job definitions (case kwargs, trace file, calibration factor, cycles, seed) are taken from the frozen
revision/12_ethereum/run_eth.py (function kw), so each new run sees exactly the inputs of the stored bfs2 runs.
Observation only: after each decision of the two 2026 methods the density of the observed transaction graph and the
number of suspect pairs without an edge are added to the method's own log (no effect on any decision)."""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "revision", "12_ethereum"))
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np                                        # noqa: E402
from hdshard_v3 import baselines2026 as B                # noqa: E402  (registers the 2026 agents)
from hdshard_v3.grid import run_grid                      # noqa: E402
from common_eth import CASES, BATCH2_SEEDS                # noqa: E402
from run_eth import kw, FIELDS as F12                     # noqa: E402

NEW = ["HMMShard+TH", "GNN-OSS+TH"]
REFS = ["Trust-Safe-CST-RB+TH", "Random"]
SEEDS = BATCH2_SEEDS                                      # 200-219
TAG = "eth_bfs2"                                          # same tag and kwargs as the stored bfs2 records
FIELDS = F12 + ["log_density", "log_sus_total", "log_sus_pairs_total", "log_sus_nonedge", "log_sus", "log_sus_pairs",
                "log_pair_draws", "log_loss", "log_moves", "log_w_trust", "log_w_cross"]


def _observe(cls):
    orig = cls.reshard

    def reshard(self, obs):
        out = orig(self, obs)
        phi, N = obs.phi, obs.cfg.N
        iu = np.triu_indices(N, 1)
        s = np.flatnonzero(obs.G < obs.cfg.rho_t)
        su = np.triu_indices(s.size, 1)
        extra = dict(density=float((phi[iu] > 0).mean()), sus_total=int(s.size), sus_pairs_total=int(s.size * (s.size - 1) // 2),
                     sus_nonedge=int((phi[s[su[0]], s[su[1]]] == 0).sum()) if s.size >= 2 else 0)
        if self.log and isinstance(self.log[-1], dict):
            self.log[-1].update(extra)
        return out
    cls.reshard = reshard


for _c in (B.HMMShard, B.GNNOSS):
    _observe(_c)


def jobs(which):
    M = NEW if which == "main" else REFS
    J = [(TAG, kw(c, s, "calibrated", "_bfs"), m) for m in M for c in CASES for s in SEEDS]
    return sorted(J, key=lambda j: (j[2] != "GNN-OSS+TH", -j[1]["N"]))      # slow runs first


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("which", choices=["main", "refcheck"])
    ap.add_argument("--deadline", type=float, default=0); ap.add_argument("--procs", type=int, default=None)
    a = ap.parse_args()
    os.chdir(ROOT)
    out = {"main": "eth2026.jsonl", "refcheck": "eth2026_refcheck.jsonl"}[a.which]
    run_grid(os.path.join(HERE, out), jobs(a.which), procs=a.procs, deadline=a.deadline, fields=FIELDS)
