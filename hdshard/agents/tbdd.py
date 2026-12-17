"""TbDd baselines re-implemented from the paper (no code was released).

State  s = shard id of every node (eq.23), one-hot encoded (N*D inputs).
Action a = a complete new allocation, s_{t+1} = a (Sec. 4.3.2).
Reward = TbDd objective R (eq.21) of the virtual allocation.
Training = 'virtual resharding' inside the committee for `epochs` epochs of
T steps each; the greedy action from the current allocation is executed.

TbDd-DQN : one Q output per allocation -> D**N outputs (exactly the paper's action space).
TbDd-PPO : a categorical policy per node (multi-discrete), i.e. a distribution over the
           same D**N allocations that is factorised; this is the usual way PPO handles
           such action spaces and lets the baseline run at sizes where DQN cannot.
"""
from __future__ import annotations

import time
from collections import deque

import numpy as np

from ..env import RewardFn, one_hot
from ..nn import MLP
from .base import Agent, Obs, repair


def _state(alloc, D):
    return one_hot(alloc, D).ravel()


class TbDdDQN(Agent):
    name = "TbDd-DQN"
    learning = True
    MAX_ACTIONS = 2 ** 20

    def __init__(self, cfg, rng):
        super().__init__(cfg, rng)
        self.nA = cfg.D ** cfg.N
        if self.nA > self.MAX_ACTIONS:
            raise MemoryError(f"D^N = {self.nA:,} Q outputs; infeasible (TbDd stops at N=20, D=2)")
        H = cfg.nn_hidden
        self.q = MLP([cfg.N * cfg.D, H, H, self.nA], rng, cfg.nn_lr, out_scale=0.1)
        self.qt = MLP([cfg.N * cfg.D, H, H, self.nA], rng, cfg.nn_lr)
        self.qt.copy_from(self.q)
        self.buf = deque(maxlen=5000)
        self.pows = cfg.D ** np.arange(cfg.N)
        self.steps = 0

    def model_bytes(self):
        return self.q.nbytes() + self.qt.nbytes() // 3

    def decode(self, a: int) -> np.ndarray:
        return (a // self.pows) % self.cfg.D

    def encode(self, alloc) -> int:
        return int((alloc * self.pows).sum())

    def _update(self):
        c = self.cfg
        idx = self.rng.integers(len(self.buf), size=c.batch)
        S, A, R, S2 = (np.array(x) for x in zip(*(self.buf[k] for k in idx)))
        q2 = self.qt.forward(S2).max(1)
        y = R + c.rl_gamma * q2
        out, cache = self.q.forward(S, keep=True)
        g = np.zeros_like(out)
        g[np.arange(c.batch), A] = (out[np.arange(c.batch), A] - y) / c.batch
        self.q.step(self.q.backward(cache, g))
        self.steps += 1
        if self.steps % 50 == 0:
            self.qt.copy_from(self.q)

    def reshard(self, obs: Obs) -> np.ndarray:
        c = self.cfg
        t0, p0 = time.perf_counter(), time.process_time()
        Rf = RewardFn(c, obs.G, obs.phi, obs.alloc)
        total = c.epochs * c.T
        k = 0
        for _ in range(c.epochs):
            s = obs.alloc.copy()
            for _ in range(c.T):
                eps = c.eps_start + (c.eps_end - c.eps_start) * k / total
                if self.rng.random() < eps:
                    a = int(self.rng.integers(self.nA))
                else:
                    a = int(np.argmax(self.q.forward(_state(s, c.D)[None])[0]))
                nxt = self.decode(a)
                self.buf.append((_state(s, c.D), a, Rf(nxt), _state(nxt, c.D)))
                s = nxt
                k += 1
                if k % c.train_freq == 0 and len(self.buf) >= c.batch:
                    self._update()
        self.train_s, self.train_cpu_s = time.perf_counter() - t0, time.process_time() - p0
        t1 = time.perf_counter()
        a = int(np.argmax(self.q.forward(_state(obs.alloc, c.D)[None])[0]))
        alloc = repair(self.decode(a), c, self.rng)
        self.infer_s = time.perf_counter() - t1
        return alloc


class TbDdPPO(Agent):
    name = "TbDd-PPO"
    learning = True

    def __init__(self, cfg, rng):
        super().__init__(cfg, rng)
        H, ND = cfg.nn_hidden, cfg.N * cfg.D
        self.pi = MLP([ND, H, H, ND], rng, cfg.nn_lr * 0.3, out_scale=0.01)
        self.v = MLP([ND, H, 1], rng, cfg.nn_lr)

    def model_bytes(self):
        return self.pi.nbytes() + self.v.nbytes()

    def _probs(self, S):
        c = self.cfg
        lg = self.pi.forward(S).reshape(len(S), c.N, c.D)
        lg -= lg.max(2, keepdims=True)
        p = np.exp(lg)
        return p / p.sum(2, keepdims=True)

    def reshard(self, obs: Obs) -> np.ndarray:
        c = self.cfg
        t0, p0 = time.perf_counter(), time.process_time()
        Rf = RewardFn(c, obs.G, obs.phi, obs.alloc)
        gam, lam, clip, ent = c.rl_gamma, 0.95, 0.2, 0.01
        ar = np.arange(c.N)
        for _ in range(c.epochs):
            S, A, R, LP = [], [], [], []
            s = obs.alloc.copy()
            for _ in range(c.T):
                x = _state(s, c.D)
                p = self._probs(x[None])[0]
                u = self.rng.random((c.N, 1))
                a = (p.cumsum(1) < u).sum(1).clip(0, c.D - 1)
                S.append(x); A.append(a); LP.append(np.log(p[ar, a] + 1e-12).sum())
                R.append(Rf(a))
                s = a
            S, A, R, LP = np.array(S), np.array(A), np.array(R), np.array(LP)
            V = self.v.forward(S)[:, 0]
            Vn = np.append(V[1:], self.v.forward(_state(s, c.D)[None])[0, 0])
            delta = R + gam * Vn - V
            adv = np.zeros_like(delta)
            run = 0.0
            for t in reversed(range(len(R))):
                run = delta[t] + gam * lam * run
                adv[t] = run
            ret = adv + V
            adv = (adv - adv.mean()) / (adv.std() + 1e-8)
            for _ in range(4):
                lg, cache = self.pi.forward(S, keep=True)
                lg = lg.reshape(len(S), c.N, c.D)
                lg = lg - lg.max(2, keepdims=True)
                p = np.exp(lg); p /= p.sum(2, keepdims=True)
                rows = np.arange(len(S))[:, None]
                lp = np.log(p[rows, ar[None, :], A] + 1e-12).sum(1)
                ratio = np.exp(lp - LP)
                unclipped = (ratio > 1 - clip) & (ratio < 1 + clip) | (np.sign(adv) * (ratio - 1) < 0)
                coef = -(adv * ratio * unclipped) / len(S)          # d(-L_clip)/d(lp)
                onehot = np.zeros_like(p); onehot[rows, ar[None, :], A] = 1
                g = coef[:, None, None] * (onehot - p)
                H_ = -(p * np.log(p + 1e-12)).sum(2, keepdims=True)
                g += ent / len(S) * p * (np.log(p + 1e-12) + H_)    # -entropy gradient
                self.pi.step(self.pi.backward(cache, g.reshape(len(S), -1)))
                vo, vc = self.v.forward(S, keep=True)
                self.v.step(self.v.backward(vc, (vo - ret[:, None]) / len(S)))
        self.train_s, self.train_cpu_s = time.perf_counter() - t0, time.process_time() - p0
        t1 = time.perf_counter()
        a = self._probs(_state(obs.alloc, c.D)[None])[0].argmax(1)
        alloc = repair(a, c, self.rng)
        self.infer_s = time.perf_counter() - t1
        return alloc
