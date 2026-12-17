"""HydraChain-style baseline (Ma et al., IEEE IoT Journal 12(15) 2025, DOI 10.1109/JIOT.2025.3567146).

No code was released.  HydraChain assigns ACCOUNT subgraphs to shards for load
balancing and has no attack/trust model; here the same architecture is applied
to NODE subgraphs in our trust-aware environment.  What is kept from the paper:
  * graph encoder: a transaction graph is partitioned into NG subgraphs with
    linear deterministic greedy (LDG) streaming partitioning (paper Alg. 1 / ref. LDG);
    NG = min(30, max(2D, N/2)) (paper: 10-30 subgraphs);
  * an episode assigns the subgraphs one by one to shards (paper Sec. IV, Fig. 3);
  * cooperative MAPPO with CTDE: one agent per shard with a SHARED actor
    (identical architecture/parameters, paper Sec. IV-C), a centralised critic on the
    global state; the subgraph goes to the shard chosen by the agents' joint softmax;
  * global state metrics of eq. (8): pending subgraphs, unassigned nodes, total load,
    inter-shard load variance;
  * hyper-parameters of Table I: 2x64 hidden units, gamma 0.99, GAE 0.95, clip 0.2,
    entropy 0.01, minibatch 8 (lr: see `lr` below).
What is changed:
  * block size / block interval are not actions (our chain model has no block timing);
  * each agent also observes trust statistics of its shard and of the subgraph, and the
    traffic between the subgraph and its shard; without them the agent cannot see
    dishonest nodes at all (HydraChain has no attack model);
  * reward: the TbDd reward of the final allocation (terminal), so that only the learner
    differs from the other agents; the paper's own reward (throughput + load variance)
    ignores security and would be a strawman here;
  * training budget: the same interaction budget as every learner (epochs x N node
    decisions per cycle -> epochs x N / NG episodes), not 200 x 700 steps.
"""
from __future__ import annotations

import math
import time

import numpy as np

from ..env import RewardFn, f_intra
from ..nn import MLP
from .base import Agent, Obs, repair

NG_FEAT = 4      # global metrics (eq. 8)
SUB_FEAT = 4     # current subgraph
SH_FEAT = 7      # per shard


def ldg_partition(phi: np.ndarray, ng: int, rng) -> list[np.ndarray]:
    """Linear deterministic greedy streaming partition of the weighted tx graph."""
    N = phi.shape[0]
    cap = math.ceil(N / ng)
    order = np.argsort(-(phi.sum(1) + 1e-6 * rng.random(N)))
    part = -np.ones(N, dtype=int)
    sizes = np.zeros(ng)
    for i in order:
        w = np.zeros(ng)
        assigned = part >= 0
        np.add.at(w, part[assigned], phi[i, assigned])
        score = w * (1.0 - sizes / cap)
        score[sizes >= cap] = -np.inf
        best = np.flatnonzero(score == score.max())
        p = best[np.argmin(sizes[best])]
        part[i] = p
        sizes[p] += 1
    return [np.flatnonzero(part == p) for p in range(ng) if sizes[p] > 0]


class HydraChainMAPPO(Agent):
    name = "HydraChain-MAPPO"
    learning = True

    def __init__(self, cfg, rng, lr: float | None = None):
        super().__init__(cfg, rng)
        D = cfg.D
        self.lr = lr if lr is not None else cfg.extra.get("hydra_lr", 1e-3)
        nin_a = NG_FEAT + SUB_FEAT + SH_FEAT
        nin_c = NG_FEAT + SUB_FEAT + SH_FEAT * D
        self.actor = MLP([nin_a, 64, 64, 1], rng, self.lr, out_scale=0.01)
        self.critic = MLP([nin_c, 64, 64, 1], rng, self.lr)
        self.gamma, self.lam, self.clip, self.ent = 0.99, 0.95, 0.2, 0.01
        self.mb, self.ppo_epochs, self.eps_per_update = 8, 4, 4

    def model_bytes(self):
        return self.actor.nbytes() + self.critic.nbytes()

    # ---- environment of one resharding decision ---------------------------
    def _obs(self, ctx, st, g):
        """Per-agent observations (D, nin_a) and the critic's global state."""
        c, D = self.cfg, self.cfg.D
        phi, G, hr, start, subs = ctx
        nodes = subs[g]
        assigned = st["alloc"] >= 0
        sizes, load, hrc, sumG = st["sizes"], st["load"], st["hrc"], st["sumG"]
        tot_load = phi.sum() + 1e-9
        glob = np.array([
            (len(subs) - st["t"]) / len(subs),
            1.0 - assigned.mean(),
            load.sum() / tot_load,
            np.var(load / tot_load * D),
        ])
        sub = np.array([
            len(nodes) / (c.N / D),
            phi[nodes].sum() / tot_load * D,
            hr[nodes].mean(),
            G[nodes].mean(),
        ])
        link = np.zeros(D)
        if assigned.any():
            np.add.at(link, st["alloc"][assigned], phi[np.ix_(nodes, np.flatnonzero(assigned))].sum(0))
        link /= phi[nodes].sum() + 1e-9
        stay = np.bincount(start[nodes], minlength=D) / len(nodes)
        n = np.maximum(sizes, 1)
        sh = np.stack([
            sizes / (c.N / D),
            load / tot_load * D,
            (hrc + hr[nodes].sum()) / np.maximum(f_intra(sizes + len(nodes)), 1),
            np.where(sizes > 0, sumG / n, G.mean()),
            link,
            stay,
            (sizes + len(nodes) > math.ceil(c.N / D) + 1).astype(float),
        ], 1)
        X = np.concatenate([np.repeat(glob[None], D, 0), np.repeat(sub[None], D, 0), sh], 1)
        S = np.concatenate([glob, sub, sh.ravel()])
        return X.astype(np.float32), S.astype(np.float32)

    def _place(self, ctx, st, g, k):
        phi, G, hr, start, subs = ctx
        nodes = subs[g]
        st["alloc"][nodes] = k
        st["sizes"][k] += len(nodes)
        st["load"][k] += phi[nodes].sum()
        st["hrc"][k] += hr[nodes].sum()
        st["sumG"][k] += G[nodes].sum()
        st["t"] += 1

    def _new_state(self):
        D = self.cfg.D
        return dict(alloc=-np.ones(self.cfg.N, dtype=int), sizes=np.zeros(D), load=np.zeros(D),
                    hrc=np.zeros(D), sumG=np.zeros(D), t=0)

    def _pi(self, X):
        lg = self.actor.forward(X)[:, 0]
        lg = lg - lg.max()
        p = np.exp(lg)
        return p / p.sum()

    def _episode(self, ctx, Rf, greedy=False):
        subs = ctx[4]
        st = self._new_state()
        traj = []
        for g in range(len(subs)):
            X, S = self._obs(ctx, st, g)
            p = self._pi(X)
            k = int(p.argmax()) if greedy else int(self.rng.choice(len(p), p=p))
            traj.append((X, S, k, float(np.log(p[k] + 1e-12))))
            self._place(ctx, st, g, k)
        alloc = repair(st["alloc"], self.cfg, self.rng)
        return traj, Rf(alloc), alloc

    # ---- PPO update over a batch of episodes -------------------------------
    def _update(self, batch):
        Xs, Ss, Ks, LPs, ADV, RET = [], [], [], [], [], []
        for traj, R in batch:
            S = np.array([t[1] for t in traj])
            V = self.critic.forward(S)[:, 0]
            r = np.zeros(len(traj)); r[-1] = R
            Vn = np.append(V[1:], 0.0)
            delta = r + self.gamma * Vn - V
            adv = np.zeros_like(delta); run = 0.0
            for t in reversed(range(len(traj))):
                run = delta[t] + self.gamma * self.lam * run
                adv[t] = run
            ADV.append(adv); RET.append(adv + V)
            for X, Sg, k, lp in traj:
                Xs.append(X); Ss.append(Sg); Ks.append(k); LPs.append(lp)
        ADV, RET = np.concatenate(ADV), np.concatenate(RET)
        ADV = (ADV - ADV.mean()) / (ADV.std() + 1e-8)
        Ss, Ks, LPs = np.array(Ss), np.array(Ks), np.array(LPs)
        n, D = len(Ks), self.cfg.D
        Xs = np.array(Xs)                                    # (n, D, nin_a)
        for _ in range(self.ppo_epochs):
            perm = self.rng.permutation(n)
            for s0 in range(0, n, self.mb):
                idx = perm[s0:s0 + self.mb]
                m = len(idx)
                X = Xs[idx].reshape(m * D, -1)
                lg, cache = self.actor.forward(X, keep=True)
                lg = lg[:, 0].reshape(m, D)
                lg = lg - lg.max(1, keepdims=True)
                p = np.exp(lg); p /= p.sum(1, keepdims=True)
                A = Ks[idx]
                lp = np.log(p[np.arange(m), A] + 1e-12)
                ratio = np.exp(np.clip(lp - LPs[idx], -20, 20))
                adv = ADV[idx]
                active = ((ratio > 1 - self.clip) & (ratio < 1 + self.clip)) | (np.sign(adv) * (ratio - 1) < 0)
                coef = -(adv * ratio * active) / m
                oh = np.zeros_like(p); oh[np.arange(m), A] = 1
                g = coef[:, None] * (oh - p)
                H_ = -(p * np.log(p + 1e-12)).sum(1, keepdims=True)
                g += self.ent / m * p * (np.log(p + 1e-12) + H_)
                self.actor.step(self.actor.backward(cache, g.reshape(m * D, 1)))
                vo, vc = self.critic.forward(Ss[idx], keep=True)
                self.critic.step(self.critic.backward(vc, (vo - RET[idx][:, None]) / m))

    def reshard(self, obs: Obs) -> np.ndarray:
        c = self.cfg
        t0, p0 = time.perf_counter(), time.process_time()
        Rf = RewardFn(c, obs.G, obs.phi, obs.alloc)
        ng = min(30, max(2 * c.D, c.N // 2))
        subs = ldg_partition(obs.phi, ng, self.rng)
        hr = (obs.G < c.rho_t).astype(float)
        ctx = (obs.phi, obs.G, hr, obs.alloc, subs)
        n_eps = max(self.eps_per_update, round(c.epochs * c.T / len(subs)))
        batch = []
        for e in range(n_eps):
            traj, R, _ = self._episode(ctx, Rf)
            batch.append((traj, R))
            if len(batch) == self.eps_per_update:
                self._update(batch)
                batch = []
        self.train_s, self.train_cpu_s = time.perf_counter() - t0, time.process_time() - p0
        t1 = time.perf_counter()
        _, _, alloc = self._episode(ctx, Rf, greedy=True)
        self.infer_s = time.perf_counter() - t1
        return alloc
