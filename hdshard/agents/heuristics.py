"""Non-learning baselines used in TbDd (random, community, trust) plus a
greedy local search on the TbDd reward (a reference a reviewer will ask for)."""
from __future__ import annotations

import time

import numpy as np

from ..env import RewardFn, one_hot, random_balanced
from .base import Agent, Obs, repair


class RandomAgent(Agent):
    """Elastico-style random balanced assignment."""
    name = "Random"

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        a = random_balanced(self.cfg.N, self.cfg.D, self.rng)
        self.infer_s = time.perf_counter() - t
        return a


class TrustAgent(Agent):
    """TBSD-style: spread low-trust nodes evenly (snake order by trust), ignore transactions."""
    name = "Trust-based"

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        D = self.cfg.D
        order = np.argsort(obs.G + 1e-6 * self.rng.random(obs.G.size))
        alloc = np.empty_like(obs.alloc)
        for r, i in enumerate(order):
            rnd, pos = divmod(r, D)
            alloc[i] = pos if rnd % 2 == 0 else D - 1 - pos
        self.infer_s = time.perf_counter() - t
        return alloc


class CommunityAgent(Agent):
    """Community-based: balanced pairwise-swap local search minimising CST, ignores trust."""
    name = "Community"

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        phi = obs.phi
        alloc = repair(obs.alloc, self.cfg, self.rng)
        T = phi @ one_hot(alloc, self.cfg.D)
        for _ in range(self.cfg.N * 2):
            own = T[np.arange(alloc.size), alloc]
            # gain of swapping i and j (different shards): T[i,s_j]-T[i,s_i]+T[j,s_i]-T[j,s_j]-2phi_ij
            Tij = T[:, alloc]                       # T[i, s_j]
            gain = Tij - own[:, None] + Tij.T - own[None, :] - 2 * phi
            gain[alloc[:, None] == alloc[None, :]] = -np.inf
            i, j = np.unravel_index(np.argmax(gain), gain.shape)
            if gain[i, j] <= 1e-9:
                break
            a, b = alloc[i], alloc[j]
            T[:, a] += phi[:, j] - phi[:, i]
            T[:, b] += phi[:, i] - phi[:, j]
            alloc[i], alloc[j] = b, a
        self.infer_s = time.perf_counter() - t
        return alloc


class GreedyRAgent(Agent):
    """Hill climbing directly on the TbDd reward with the SAME number of reward
    evaluations a learning agent gets (epochs x N).  Not an RL method: it shows
    how much of the gain comes from the reward design rather than from learning."""
    name = "Greedy-R"

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c = self.cfg
        Rf = RewardFn(c, obs.G, obs.phi, obs.alloc)
        cur = repair(obs.alloc, c, self.rng)
        best = Rf(cur)
        for _ in range(c.epochs * c.T):
            cand = cur.copy()
            i = self.rng.integers(c.N)
            if self.rng.random() < 0.5:
                cand[i] = self.rng.integers(c.D)
            else:
                j = self.rng.integers(c.N)
                cand[i], cand[j] = cand[j], cand[i]
            r = Rf(cand)
            if r > best:
                cur, best = cand, r
        self.train_s = self.train_cpu_s = time.perf_counter() - t
        return cur
