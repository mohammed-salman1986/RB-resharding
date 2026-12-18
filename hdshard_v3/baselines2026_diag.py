"""Item 11c (expert's second review, 18 Dec 2026): diagnostic size-preserving HMMShard.

HMMShard-swap keeps EVERYTHING of HMMShard (hdshard_v3/baselines2026.py: entropy-weight TOPSIS ranking, bottom 30%
of nodes in ascending closeness, same target-shard score) but replaces each single-node move by a pairwise swap, so
shard sizes never change and stay at the shared initial sizes (random_balanced, the same sizes RB starts from).

Swap-partner rule (fixed in plan_hmm_sizes.md before implementation):
  candidate i in shard k, target shard j chosen exactly as in HMMShard; partner p = the node of shard j, not yet
  moved in this decision (as candidate or as partner), with the largest traffic gain of moving to k,
  g_p = T[p, k] - T[p, j]  (T = traffic of node with each shard, updated after every swap);
  ties: higher TOPSIS closeness C_p, then smaller node id. No eligible partner -> i stays (counted as skipped).
After every swap the shard sizes are checked against the sizes before the decision (assertion).
Importing this module registers HMMShard-swap and HMMShard-swap+TH; baselines2026.py is not modified."""
from __future__ import annotations

import time

import numpy as np

from . import baselines as _B
from .baselines2026 import HMMShard, entropy_topsis


class HMMShardSwap(HMMShard):
    name = "HMMShard-swap"

    def reshard(self, obs):
        t = time.perf_counter()
        c, G, phi = self.cfg, obs.G, obs.phi
        N, D = c.N, c.D
        alloc = obs.alloc.copy()
        tot = phi.sum(1) + 1e-9
        A = np.zeros((N, D)); A[np.arange(N), alloc] = 1
        T = phi @ A
        cross = 1.0 - T[np.arange(N), alloc] / tot
        C, w = entropy_topsis(np.c_[G, cross], np.array([True, False]))
        order = np.argsort(C, kind="stable")[: int(np.ceil(self.frac * N))]
        sizes0 = np.bincount(alloc, minlength=D)
        sizes = sizes0.astype(float)
        sumG = np.bincount(alloc, weights=G, minlength=D)
        moved = np.zeros(N, bool)
        swaps = skipped = 0
        for i in order:
            if moved[i]:
                continue
            k = int(alloc[i])
            if sizes[k] <= self.min_size:
                continue
            others = np.array([j for j in range(D) if j != k])
            dist = 1.0 - T[i, others] / tot[i]
            mean = sumG[others] / np.maximum(sizes[others], 1)
            tdiff = np.abs(G[i] - mean) if self.target == "similar" else 1.0 - mean
            nd = (dist - dist.min()) / max(dist.max() - dist.min(), 1e-12)
            nt = (tdiff - tdiff.min()) / max(tdiff.max() - tdiff.min(), 1e-12)
            score = 1.0 - 0.5 * nd - 0.5 * nt
            j = int(others[int(np.argmax(score))])
            P = np.flatnonzero((alloc == j) & ~moved)
            if P.size == 0:
                skipped += 1
                continue
            g = T[P, k] - T[P, j]
            p = int(P[np.lexsort((P, -C[P], -g))[0]])
            alloc[i], alloc[p] = j, k
            moved[i] = moved[p] = True
            sumG[k] += G[p] - G[i]; sumG[j] += G[i] - G[p]
            T[:, k] += phi[:, p] - phi[:, i]; T[:, j] += phi[:, i] - phi[:, p]
            swaps += 1
            assert (np.bincount(alloc, minlength=D) == sizes0).all(), "swap changed shard sizes"
        self.log.append(dict(moves=2 * swaps, swaps=swaps, skipped=skipped, w_trust=float(w[0]), w_cross=float(w[1])))
        self.infer_s = time.perf_counter() - t
        return alloc


AGENTS_DIAG = {"HMMShard-swap": HMMShardSwap, "HMMShard-swap+TH": HMMShardSwap}
_B.AGENTS_B.update(AGENTS_DIAG)
