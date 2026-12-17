"""Common agent interface."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..config import Config
from ..env import f_intra, one_hot


@dataclass
class Obs:
    """What the committee sees when a resharding is triggered (no ground truth)."""
    cfg: Config
    alloc: np.ndarray        # current allocation (shard id per node)
    G: np.ndarray            # global trust from GTT
    phi: np.ndarray          # transactions observed during the last cycle
    dishonest: np.ndarray | None = None   # ONLY given to attacker code in stage 3


class Agent:
    name = "agent"
    learning = False

    def __init__(self, cfg: Config, rng: np.random.Generator):
        self.cfg = cfg
        self.rng = rng
        self.train_s = 0.0       # wall-clock training time of last call
        self.train_cpu_s = 0.0   # summed CPU time (differs from wall when a committee trains in parallel)
        self.infer_s = 0.0
        self.comm_bytes = 0      # bytes a committee member sends per cycle (FedHDC)

    def reshard(self, obs: Obs) -> np.ndarray:
        raise NotImplementedError

    def model_bytes(self) -> int:
        return 0


def repair(alloc: np.ndarray, cfg: Config, rng: np.random.Generator) -> np.ndarray:
    """Move random nodes from the largest shards until every shard has >= N_min nodes.
    Used when an agent outputs an infeasible allocation (the chain cannot execute it)."""
    alloc = alloc.copy()
    sizes = np.bincount(alloc, minlength=cfg.D)
    while sizes.min() < cfg.N_min:
        small, big = int(sizes.argmin()), int(sizes.argmax())
        i = rng.choice(np.flatnonzero(alloc == big))
        alloc[i] = small
        sizes[big] -= 1
        sizes[small] += 1
    return alloc


class AllocState:
    """Incrementally maintained allocation statistics used by per-node agents."""

    NF = 15  # number of per-(node, candidate shard) features (base set)

    @staticmethod
    def nf(cfg) -> int:
        """15 base features, +2 trust-rank features when cfg.extra['rank_feat'] (expert review)."""
        return AllocState.NF + (2 if cfg.extra.get("rank_feat") else 0)

    def __init__(self, cfg: Config, alloc: np.ndarray, start: np.ndarray, G: np.ndarray, phi: np.ndarray):
        self.c = cfg
        self.alloc = alloc.copy()
        self.start = start
        self.G = G
        self.phi = phi
        self.hr = (G < cfg.rho_t).astype(float)
        A = one_hot(self.alloc, cfg.D)
        self.T = phi @ A                    # tx of node i with shard k
        self.tot = phi.sum(1) + 1e-9
        self.sizes = A.sum(0)
        self.hrc = A.T @ self.hr
        self.sumG = A.T @ G
        self.sumG2 = A.T @ (G * G)
        self.meanG = G.mean()
        self.scale = cfg.N / cfg.D
        self.m = 0                          # safety margin (set by the shield, if any)
        self.rank = bool(cfg.extra.get("rank_feat"))
        if self.rank:                        # u_i = (rank_up(G_i) - 1)/(N - 1): 0 = least trusted node
            self.u = np.empty(cfg.N)
            self.u[np.argsort(G, kind="stable")] = np.arange(cfg.N) / max(cfg.N - 1, 1)
            self.sumU = A.T @ self.u

    def can_move(self, i: int, k: int) -> bool:
        a = self.alloc[i]
        return k != a and self.sizes[a] - 1 >= self.c.N_min

    def needs_swap(self, i: int, k: int) -> bool:
        """A plain move into a shard that is not smaller would widen the size gap."""
        return self.sizes[k] >= self.sizes[self.alloc[i]]

    def move(self, i: int, k: int) -> None:
        a = self.alloc[i]
        col = self.phi[:, i]
        self.T[:, a] -= col
        self.T[:, k] += col
        self.sizes[a] -= 1
        self.sizes[k] += 1
        self.hrc[a] -= self.hr[i]
        self.hrc[k] += self.hr[i]
        self.sumG[a] -= self.G[i]
        self.sumG[k] += self.G[i]
        self.sumG2[a] -= self.G[i] ** 2
        self.sumG2[k] += self.G[i] ** 2
        if self.rank:
            self.sumU[a] -= self.u[i]
            self.sumU[k] += self.u[i]
        self.alloc[i] = k

    def features(self, i: int) -> np.ndarray:
        """(D, NF) matrix: row k describes 'node i ends up in shard k' (k == current -> stay)."""
        c, D = self.c, self.c.D
        cur = self.alloc[i]
        ks = np.arange(D)
        own = (ks == cur).astype(float)
        n_ex = self.sizes - own                        # shard sizes without i
        hr_ex = self.hrc - own * self.hr[i]
        G_ex = self.sumG - own * self.G[i]
        X = np.empty((D, self.nf(c)))
        X[:, 0] = 1.0
        X[:, 1] = self.G[i]
        X[:, 2] = self.hr[i]
        X[:, 3] = self.T[i] / self.tot[i]
        X[:, 4] = self.T[i, cur] / self.tot[i]
        X[:, 5] = hr_ex / np.maximum(n_ex, 1)
        X[:, 6] = hr_ex[cur] / max(n_ex[cur], 1)
        X[:, 7] = (f_intra(n_ex + 1) - (hr_ex + self.hr[i])) / self.scale
        X[:, 8] = (f_intra(n_ex[cur] + 1) - (hr_ex[cur] + self.hr[i])) / self.scale
        X[:, 9] = n_ex / self.scale
        X[:, 10] = n_ex[cur] / self.scale
        X[:, 11] = G_ex / np.maximum(n_ex, 1) - self.meanG
        X[:, 12] = (ks == self.start[i])
        X[:, 13] = float(cur == self.start[i])
        X[:, 14] = own
        if self.rank:
            X[:, 15] = self.u[i]
            U_ex = self.sumU - own * self.u[i]
            X[:, 16] = U_ex / np.maximum(n_ex, 1) - 0.5      # trust-rank composition of shard k
        return X
