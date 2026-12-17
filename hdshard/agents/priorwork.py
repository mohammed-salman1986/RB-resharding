"""Baselines re-implemented from the closest prior work on trust-based node allocation
(originality check, Dec 2026). Neither paper published code; both are re-implemented from
their published descriptions and use our trust G (the TbDd global trust) as node trust.

* TBSD-GA  (Yun, Goh, Chung, IEEE Access 2019; US patent 11711218):
  a genetic algorithm that minimises the deviation of the shards' summed trust, so low-trust
  nodes are spread out. Ignores transactions and migration. Chromosome = a permutation that is
  cut into shards of the current sizes; order crossover + swap mutation + elitism.
* TrustBal-DE  ("in the style of" Zhang et al., IEEE TNSM 2023; full text not available to us):
  balances shard trust and reduces inter-shard communication with an iterative differential
  evolution. Inter-shard communication is measured by the cross-shard tx ratio. Random-key DE
  (DE/rand/1/bin); the current allocation is seeded into the population.
"""
from __future__ import annotations

import time

import numpy as np

from ..env import one_hot
from .base import Agent, Obs


def _decode(perm: np.ndarray, sizes: np.ndarray) -> np.ndarray:
    alloc = np.empty(perm.size, dtype=int)
    start = 0
    for k, n in enumerate(sizes.astype(int)):
        alloc[perm[start:start + n]] = k
        start += n
    return alloc


def _trust_dev(alloc, G, D):
    s = np.bincount(alloc, weights=G, minlength=D)
    return float(s.std() / (s.mean() + 1e-12))


class TBSDGA(Agent):
    name = "TBSD-GA"

    def __init__(self, cfg, rng, pop: int = 40, gens: int = 100, pm: float = 0.2, elite: int = 2):
        super().__init__(cfg, rng)
        self.pop, self.gens, self.pm, self.elite = pop, gens, pm, elite

    def _ox(self, p1, p2):
        n = p1.size
        a, b = sorted(self.rng.choice(n, 2, replace=False))
        child = -np.ones(n, int)
        child[a:b] = p1[a:b]
        used = np.zeros(n, bool)
        used[p1[a:b]] = True
        rest = p2[~used[p2]]
        child[np.r_[0:a, b:n]] = rest
        return child

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c, G = self.cfg, obs.G
        sizes = np.bincount(obs.alloc, minlength=c.D)
        P = [self.rng.permutation(c.N) for _ in range(self.pop)]
        fit = np.array([_trust_dev(_decode(p, sizes), G, c.D) for p in P])
        for _ in range(self.gens):
            order = np.argsort(fit)
            newP = [P[i] for i in order[: self.elite]]
            while len(newP) < self.pop:
                # binary tournament selection
                i1, i2 = self.rng.integers(self.pop, size=2), self.rng.integers(self.pop, size=2)
                a = P[i1[np.argmin(fit[i1])]]
                b = P[i2[np.argmin(fit[i2])]]
                ch = self._ox(a, b)
                if self.rng.random() < self.pm:
                    x, y = self.rng.choice(c.N, 2, replace=False)
                    ch[x], ch[y] = ch[y], ch[x]
                newP.append(ch)
            P = newP
            fit = np.array([_trust_dev(_decode(p, sizes), G, c.D) for p in P])
        best = _decode(P[int(np.argmin(fit))], sizes)
        self.infer_s = time.perf_counter() - t
        return best


class TrustBalDE(Agent):
    name = "TrustBal-DE"

    def __init__(self, cfg, rng, pop: int = 30, gens: int = 100, F: float = 0.5, CR: float = 0.9, w_cst: float = 1.0):
        super().__init__(cfg, rng)
        self.pop, self.gens, self.F, self.CR, self.w = pop, gens, F, CR, w_cst

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c, G, phi = self.cfg, obs.G, obs.phi
        sizes = np.bincount(obs.alloc, minlength=c.D)
        total = phi.sum() / 2.0 + 1e-12

        def cost(x):
            al = _decode(np.argsort(x, kind="stable"), sizes)
            A = one_hot(al, c.D)
            intra = np.einsum("ik,ij,jk->", A, phi, A) / 2.0
            return _trust_dev(al, G, c.D) + self.w * (1.0 - intra / total), al

        X = self.rng.random((self.pop, c.N))
        X[0] = obs.alloc + 0.5 * self.rng.random(c.N)       # current allocation (shard k -> keys in [k, k+0.5))
        X[0] /= c.D
        res = [cost(x) for x in X]
        f = np.array([r[0] for r in res])
        for _ in range(self.gens):
            for i in range(self.pop):
                r = self.rng.choice(np.delete(np.arange(self.pop), i), 3, replace=False)
                v = np.clip(X[r[0]] + self.F * (X[r[1]] - X[r[2]]), 0.0, 1.0)
                mask = self.rng.random(c.N) < self.CR
                mask[self.rng.integers(c.N)] = True
                u = np.where(mask, v, X[i])
                fu, _ = cost(u)
                if fu <= f[i]:
                    X[i], f[i] = u, fu
        _, best = cost(X[int(np.argmin(f))])
        self.infer_s = time.perf_counter() - t
        return best


class SDE(Agent):
    """Faithful re-implementation of SDE (Zhang et al., IEEE TNSM 20(3), 2023, Sec. IV), from the full text.

    Paper -> here:
      * objective  min Gamma = max_j Gamma_j - min_j Gamma_j, Gamma_j = mean trust of shard j  (Eqs. 9-12)
      * constraints (Eq. 17): A <= beta (max-min shard size), delta_j < 1/3 per shard, J <= alpha (leader latency).
        Our simulator has no node coordinates/latency, so J <= alpha is DROPPED (stated in the paper text).
        delta_j uses the ESTIMATED malicious set (G < rho_t); the paper uses trust levels 4-5 (also estimated).
        beta scaled by node count as in the paper's best setting: 500/4000 = 0.125 N.
      * integer gene = shard number, x = l + rand(l_max - l) then rounded (Eq. 19); random initial population.
      * DE mutation x_r1 + F (x_r2 - x_r3), binomial crossover, greedy selection; pop 50, 150 generations,
        P0 = 0.4, P1 = 0.6, F0 = 0.3 (the paper's best values, Figs. 5-8).
      * The paper does not print its adaptive rules. ASSUMED here: CR rises linearly P0 -> P1, F decays
        linearly F0 -> F0/2. Constraints handled by Deb's feasibility rules (also not specified in the paper).
      * The paper's removal of w malicious nodes when the global ratio >= 1/3 is not applicable (nodes cannot be
        removed in our simulator); such cycles simply have no feasible allocation and the least-violating one is kept.
      * SDE ignores the current allocation (no migration cost) and transactions, as in the paper.
    """
    name = "SDE"

    def __init__(self, cfg, rng, pop: int = 50, gens: int = 150, P0: float = 0.4, P1: float = 0.6,
                 F0: float = 0.3, beta_frac: float = 0.125):
        super().__init__(cfg, rng)
        self.pop, self.gens, self.P0, self.P1, self.F0, self.bf = pop, gens, P0, P1, F0, beta_frac

    def _eval(self, X, G, susp):
        c = self.cfg
        P = X.shape[0]
        al = np.clip(np.rint(X).astype(int), 1, c.D) - 1                  # rounding principle, shards 1..K
        off = al + c.D * np.arange(P)[:, None]
        n = np.bincount(off.ravel(), minlength=P * c.D).reshape(P, c.D)
        tsum = np.bincount(off.ravel(), weights=np.broadcast_to(G, al.shape).ravel(), minlength=P * c.D).reshape(P, c.D)
        H = np.bincount(off.ravel(), weights=np.broadcast_to(susp, al.shape).ravel(), minlength=P * c.D).reshape(P, c.D)
        mean = tsum / np.maximum(n, 1)
        gamma = mean.max(1) - mean.min(1)
        beta = max(1, int(round(self.bf * c.N)))
        fcap = np.maximum((n - 1) // 3, 0)                                 # delta < 1/3  <=>  H <= floor((n-1)/3)
        viol = (np.maximum(H - fcap, 0).sum(1) + np.maximum(n.max(1) - n.min(1) - beta, 0)
                + c.N * (n == 0).sum(1))                                   # empty shard = invalid
        return gamma, viol, al

    @staticmethod
    def _better(g1, v1, g2, v2):
        """Deb's rules: feasible beats infeasible, lower violation, then lower objective."""
        return np.where((v1 == 0) & (v2 == 0), g1 <= g2, np.where((v1 == 0) | (v2 == 0), v1 == 0, v1 <= v2))

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c, G = self.cfg, obs.G
        susp = (G < c.rho_t).astype(float)
        P, Nn = self.pop, c.N
        X = 1.0 + self.rng.random((P, Nn)) * (c.D - 1)                    # Eq. 19
        g, v, _ = self._eval(X, G, susp)
        for gen in range(self.gens):
            frac = gen / max(self.gens - 1, 1)
            CR = self.P0 + (self.P1 - self.P0) * frac
            F = self.F0 * (1.0 - 0.5 * frac)
            r = np.array([self.rng.choice(np.delete(np.arange(P), i), 3, replace=False) for i in range(P)])
            V = np.clip(X[r[:, 0]] + F * (X[r[:, 1]] - X[r[:, 2]]), 1.0, float(c.D))
            mask = self.rng.random((P, Nn)) < CR
            mask[np.arange(P), self.rng.integers(Nn, size=P)] = True
            U = np.where(mask, V, X)
            gu, vu, _ = self._eval(U, G, susp)
            take = self._better(gu, vu, g, v)
            X[take], g[take], v[take] = U[take], gu[take], vu[take]
        best = 0
        for i in range(1, P):
            if self._better(g[i:i+1], v[i:i+1], g[best:best+1], v[best:best+1])[0]:
                best = i
        _, _, al = self._eval(X[best:best+1], G, susp)
        self.infer_s = time.perf_counter() - t
        return al[0]
