"""SmartChain-style baseline (Cai et al., IEEE TSC 17(2) 2024, DOI 10.1109/TSC.2024.3376242).

No code was released, so this is a re-implementation of TPPOD adapted to our
environment.  What is kept from the paper:
  * one central PPO policy that outputs a COMPLETE node->shard allocation each step
    (multi-discrete over the same D^N space as TbDd-PPO);
  * "with Demonstrations": |Ds| = 100 demonstration transitions that are never
    overwritten in the replay memory (paper: successful pre-training trajectories;
    here: allocations of the Trust-based heuristic and the current allocation);
  * "Transferable": the policy is warm-started across resharding cycles;
  * prioritized-experience replay (PERM): sigma = 0.4, IS exponent lambda 0.6 -> 1
    (+0.001 per sample), replay size 20,000, batch 64;
  * actor_new / actor_old / critic networks; actor_old is synced once per epoch
    (paper: DNN updated once per 2048 steps; our epochs are N steps long);
  * PPO clip 0.2, Adam lr 0.003, discount 0.98, actor 2 / critic 3 hidden layers.
What is changed (our environment has no geography, base stations or CPU model):
  * state = one-hot allocation + per-node trust G + per-node normalised traffic
    (paper: location, data rate, computing power of every device);
  * the number of shards and the primary-selection mode are not actions (D is fixed);
  * hidden width (N+D)*3 mirrors the paper's (N+M)*3.
Reward:
  * "SmartChain-PPO"   : TbDd reward (eq.21), so only the learner differs (fair comparison);
  * "SmartChain-PPO-R" : the paper's reward R = sum_k T_k - omega * sum_k P_k (eq.32),
    with P_k = exp(|Nf_k - mean Nf| + |Ns_k - mean Ns|) where Nf/Ns are the high-risk /
    other node counts (trust-estimated, since the committee has no ground truth) and
    T_k the observed intra-shard traffic of shard k divided by the makespan.
"""
from __future__ import annotations

import time

import numpy as np

from ..env import RewardFn, f_intra, one_hot
from ..nn import MLP
from .base import Agent, Obs, repair
from .heuristics import TrustAgent


class SmartChainReward:
    """Paper eq. (32) evaluated on observed data (trust + last cycle's transactions)."""

    def __init__(self, cfg, G, phi, start, omega: float = 0.01):
        self.c, self.phi, self.omega = cfg, phi, omega
        self.hr = (G < cfg.rho_t).astype(float)
        self.total = phi.sum() / 2.0 + 1e-9

    def __call__(self, alloc):
        c = self.c
        A = one_hot(alloc, c.D)
        sizes = A.sum(0)
        if sizes.min() < c.N_min:
            return c.infeasible_penalty
        M = A.T @ self.phi @ A
        intra = np.diag(M) / 2.0
        work = intra + c.cst_cost * (M.sum(1) - np.diag(M))
        makespan = work.max() / (self.total / c.D)
        T = intra / self.total / makespan                       # per-shard normalised throughput
        nf = A.T @ self.hr
        ns = sizes - nf
        P = np.exp(np.abs(nf - nf.mean()) + np.abs(ns - ns.mean()))
        return float(T.sum() - self.omega * P.sum())


class SmartChainPPO(Agent):
    name = "SmartChain-PPO"
    learning = True
    own_reward = False

    def __init__(self, cfg, rng):
        super().__init__(cfg, rng)
        N, D = cfg.N, cfg.D
        self.nin = N * D + 2 * N
        H = (N + D) * 3
        self.lr = 0.003
        self.pi = MLP([self.nin, H, H, N * D], rng, self.lr, out_scale=0.01)
        self.v = MLP([self.nin, H, H, H, 1], rng, self.lr)
        self.pi_old = MLP([self.nin, H, H, N * D], rng, self.lr)   # actor_old of TPPOD (Fig. 4)
        self.pi_old.copy_from(self.pi)
        self.cap, self.n_demo, self.bs = 20000, 100, 64
        self.sigma, self.lam = 0.4, 0.6
        self.gamma, self.clip, self.ent = 0.98, 0.2, 0.01
        self.mem = None

    def model_bytes(self):
        return self.pi.nbytes() + self.v.nbytes()

    # ---- helpers ---------------------------------------------------------
    def _x(self, alloc, ctx):
        return np.concatenate([one_hot(alloc, self.cfg.D).ravel(), ctx])

    def _probs(self, X):
        c = self.cfg
        lg = self.pi.forward(X).reshape(len(X), c.N, c.D)
        lg -= lg.max(2, keepdims=True)
        p = np.exp(lg)
        return p / p.sum(2, keepdims=True)

    def _logp(self, X, A, net=None):
        c = self.cfg
        lg = (net or self.pi).forward(X).reshape(len(X), c.N, c.D)
        lg -= lg.max(2, keepdims=True)
        p = np.exp(lg)
        p /= p.sum(2, keepdims=True)
        return np.log(p[np.arange(len(X))[:, None], np.arange(self.cfg.N)[None, :], A] + 1e-12).sum(1)

    def _reset_mem(self):
        c = self.cfg
        self.mS = np.zeros((self.cap, self.nin), np.float32)
        self.mA = np.zeros((self.cap, c.N), np.int64)
        self.mR = np.zeros(self.cap)
        self.mS2 = np.zeros((self.cap, self.nin), np.float32)
        self.mLP = np.zeros(self.cap)
        self.mP = np.ones(self.cap)
        self.n = 0
        self.ptr = self.n_demo           # demonstrations occupy [0, n_demo) and are never overwritten
        self.mem = True

    def _store(self, s, a, r, s2, lp, slot=None):
        if slot is None:
            slot = self.ptr
            self.ptr = self.n_demo + (self.ptr + 1 - self.n_demo) % (self.cap - self.n_demo)
        self.mS[slot], self.mA[slot], self.mR[slot], self.mS2[slot], self.mLP[slot] = s, a, r, s2, lp
        self.mP[slot] = self.mP[: max(self.n, 1)].max()
        self.n = min(max(self.n, slot + 1), self.cap)

    def _update(self):
        n = self.n
        pr = self.mP[:n] ** self.sigma
        P = pr / pr.sum()
        idx = self.rng.choice(n, size=self.bs, p=P)
        w = (n * P[idx]) ** (-self.lam)
        w /= w.max()
        self.lam = min(1.0, self.lam + 0.001)
        S, A, R, S2 = self.mS[idx], self.mA[idx], self.mR[idx], self.mS2[idx]
        LP = self._logp(S, A, self.pi_old)          # ratio pi_new / pi_old (actor_old network)
        V = self.v.forward(S)[:, 0]
        V2 = self.v.forward(S2)[:, 0]
        target = R + self.gamma * V2
        adv = target - V
        self.mP[idx] = np.abs(adv) + 1e-3
        advn = (adv - adv.mean()) / (adv.std() + 1e-8)
        # critic (importance-sampling weighted TD)
        vo, vc = self.v.forward(S, keep=True)
        self.v.step(self.v.backward(vc, (w * (vo[:, 0] - target))[:, None] / self.bs))
        # actor (clipped surrogate, ratio vs the policy that generated / first scored the sample)
        c = self.cfg
        lg, cache = self.pi.forward(S, keep=True)
        lg = lg.reshape(self.bs, c.N, c.D)
        lg = lg - lg.max(2, keepdims=True)
        p = np.exp(lg); p /= p.sum(2, keepdims=True)
        rows, ar = np.arange(self.bs)[:, None], np.arange(c.N)[None, :]
        lp = np.log(p[rows, ar, A] + 1e-12).sum(1)
        ratio = np.exp(np.clip(lp - LP, -20, 20))
        active = ((ratio > 1 - self.clip) & (ratio < 1 + self.clip)) | (np.sign(advn) * (ratio - 1) < 0)
        coef = -(w * advn * ratio * active) / self.bs
        oh = np.zeros_like(p); oh[rows, ar, A] = 1
        g = coef[:, None, None] * (oh - p)
        H_ = -(p * np.log(p + 1e-12)).sum(2, keepdims=True)
        g += self.ent / self.bs * p * (np.log(p + 1e-12) + H_)
        self.pi.step(self.pi.backward(cache, g.reshape(self.bs, -1)))

    # ---- main ------------------------------------------------------------
    def reshard(self, obs: Obs) -> np.ndarray:
        c = self.cfg
        t0, p0 = time.perf_counter(), time.process_time()
        Rf = (SmartChainReward(c, obs.G, obs.phi, obs.alloc) if self.own_reward
              else RewardFn(c, obs.G, obs.phi, obs.alloc))
        tot = obs.phi.sum(1)
        ctx = np.concatenate([obs.G, tot / (tot.max() + 1e-9)]).astype(np.float32)
        if self.mem is None:
            self._reset_mem()
        # demonstrations for this cycle (transfer: they replace the previous cycle's ones)
        demo = [repair(TrustAgent(c, self.rng).reshard(obs), c, self.rng), obs.alloc.copy()]
        for j in range(self.n_demo):
            s = demo[j % 2]
            a = demo[(j + 1) % 2] if j % 4 == 3 else demo[0]
            x, x2 = self._x(s, ctx), self._x(a, ctx)
            self._store(x, a, Rf(a), x2, float(self._logp(x[None], a[None])[0]), slot=j)
        k = 0
        for _ in range(c.epochs):
            self.pi_old.copy_from(self.pi)              # actor_old <- actor_new once per epoch
            s = obs.alloc.copy()
            for _ in range(c.T):
                x = self._x(s, ctx)
                p = self._probs(x[None])[0]
                u = self.rng.random((c.N, 1))
                a = (p.cumsum(1) < u).sum(1).clip(0, c.D - 1)
                lp = float(np.log(p[np.arange(c.N), a] + 1e-12).sum())
                x2 = self._x(a, ctx)
                self._store(x, a, Rf(a), x2, lp)
                s = a
                k += 1
                if k % c.train_freq == 0 and self.n >= self.bs:
                    self._update()
        self.train_s, self.train_cpu_s = time.perf_counter() - t0, time.process_time() - p0
        t1 = time.perf_counter()
        a = self._probs(self._x(obs.alloc, ctx)[None])[0].argmax(1)
        alloc = repair(a, c, self.rng)
        self.infer_s = time.perf_counter() - t1
        return alloc


class SmartChainPPOR(SmartChainPPO):
    name = "SmartChain-PPO-R"
    own_reward = True
