"""2026 baselines (Dec 18 2026): two journal methods published in 2026, re-implemented from their papers
(neither published code) and adapted to the RB environment. Every method gets the same inputs as RB:
observed trust G (with history when the name ends in +TH), the current allocation and last cycle's
transactions phi. The trust model of each paper is NOT re-implemented: all methods use the simulator's
TbDd global trust, so that only the allocation rule differs.

Importing this module registers the agents in hdshard_v3.baselines.AGENTS_B, which sim3.agent_factory reads;
sim3 itself is unchanged, so earlier v3 records keep their meaning.

HMMShard  Liu, Xu, Wang, Cui, Yang, Ma, Zhang, "HMMShard: An HMM-based adaptive sharding framework for IIoT
  blockchain", J. Netw. Comput. Appl. 252 (2026) 104514. Section 5, Algorithm 2:
  * entropy-weight TOPSIS score C_i over the node attributes, eq. (26)-(29). Attributes that exist in our
    simulator: trust (benefit, eq. 27) and cross-shard transaction frequency (cost, eq. 26) = share of the
    node's own transactions that leave its shard. Geographic distance, storage and CPU are not modelled
    (all nodes equal), so they would carry zero entropy weight and are left out;
  * entropy weights computed over the nodes (the standard entropy-weight method; eq. 28 averages over
    consensus periods, of which the committee sees one per decision);
  * the ceil(0.3 N) lowest-C nodes are migration candidates, in ascending order of C (Alg. 2 lines 3-10);
  * a candidate moves only if its shard keeps more than 4 nodes (line 11; we use max(4, N_min));
  * target shard = argmax composite score over the other shards (lines 12-17). The paper's two terms:
    "migration cost" = average distance between node and target shard -> here traffic distance
    1 - T_ik / tot_i (share of the node's transactions NOT with shard k), and "trust similarity" =
    |G_i - mean trust of shard k| (smaller = more similar = better). Both min-max normalised over the
    candidate shards and combined with equal weights (the paper gives no weights);
  * one move per candidate (single-node moves, shard sizes are NOT preserved, as in the paper);
  * no per-shard BFT check (the paper bounds the takeover probability analytically only).

GNN-OSS  Xu, Ye, Wang, Huang, Liu, Mumtaz, Guizani, "GNN-OSS: A capacity-feasible graph learning framework
  for secure blockchain sharding in IIoT", IEEE Trans. Netw. Serv. Manag. 23 (2026) 5815.
  Stage I (Sec. IV-C): weighted message-passing GNN on the transaction graph W = phi, eq. (6), two layers,
    z = tanh(W_hat tanh(W_hat X W1) W2) with W_hat = row-normalised phi + I; features x_i = trust r_i,
    log of the node's transaction volume and the share of its transactions with each current shard;
    loss L = L_topo + lambda L_rep, eq. (7)-(11): L_topo = sum_edges w_ij ||z_i - z_j||^2 (w normalised to
    sum 1), L_rep = sum_edges (1-r_i)(1-r_j) max(0, cos(z_i, z_j)) + eta * sum over sampled non-edge pairs of
    suspects (r < tau) max(0, cos). The paper does not state lambda, eta, tau, dimensions, optimiser or
    steps, nor how the trivial collapse of L_topo (all z equal) is avoided. ASSUMED: dim 16, lambda = 1,
    eta = 1, tau = rho_t (the simulator's suspect threshold), 4N sampled suspect pairs, Adam lr 0.01,
    100 steps per decision with weights warm-started across decisions (the paper's "incremental update"),
    and a decorrelation term mu ||Z^T Z / N - I||^2 (mu = 1) against collapse.
  Stage II (Sec. IV-D): prototypes c_k = normalised mean of the normalised embeddings of shard k in the
    current allocation, eq. (15); p_ik = cos(z_i, c_k), eq. (14); greedy PH-CCP (Algorithm 1) with
    C_min = floor(N/K), C_max = ceil(N/K): full reassignment, no migration term.
  Stage III (overlapping boundary nodes) does not change committee membership and has no counterpart in
    the simulator (no listening/replication role), so it is omitted; this can only understate GNN-OSS's
    cross-shard performance, not its security.

FT-DPP  Baig, Ahmed, Sangrasi, Rahman, "Secure and scalable blockchain-enabled 5G vehicular networks using
  federated trust-aware sharding and cross-shard authentication", Cluster Computing 29 (2026) 905,
  doi 10.1007/s10586-026-06593-w. Algorithm 1 (greedy MAP shard formation) with the paper's Table 5 values:
  * qualities q_i = exp(theta1 T~_i + theta2 C~_i + theta3 L~_i), eq. (6)/(24), theta = (0.07, 0.12, 0.20);
    T~ = trust / mean trust; channel quality C is not modelled (all equal -> C~ = 1); L~ = inverse load
    1/(L_i+eps) over its mean, with L_i = the node's transaction volume last cycle;
  * secure similarity S*_ij = exp(-D_ij^2 / 2 sigma^2) exp(-lambda_s |T_i - T_j|) exp(-lambda_p P_ij), eq. (7),
    lambda_s = 0.05, lambda_p = 0.04. There is no geography in our simulator; the spatial distance D_ij is
    replaced by the traffic distance D_ij = 1 - phi_ij / max(phi) and sigma = 0.2 (the paper's 6 km over a
    30 km side). Pairwise exposure P_ij is not modelled (0). L = Q S* Q, eq. (8), plus 1e-6 I;
  * for k = 1..K: committee Y_k grown greedily by the log-det gain from the nodes not yet used (eq. 25; fast
    incremental Cholesky greedy MAP), |Y_k| = N_k; the remaining nodes join the committee with the smallest
    mean distance D (Alg. 1 line 15). The paper does not give N_k. Main reading N_k = floor(N/K) (committees
    = whole shards when K divides N, as in all our settings); "FT-DPP-half": N_k = floor(N/2K) and the rest
    assigned by nearest committee (sizes then follow the traffic, no capacity bound);
  * full re-formation every decision (no migration term), no per-shard BFT check (the paper relies on
    trust-weighted PoT voting, which our PBFT-style simulator does not have).
"""
from __future__ import annotations

import time

import numpy as np

from hdshard.agents.base import Agent, Obs

from . import baselines as _B


# ------------------------------------------------------------------ HMMShard
def entropy_topsis(X: np.ndarray, benefit: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Entropy-weight TOPSIS relative closeness C_i (eq. 26-29). X: n x m raw attributes."""
    lo, hi = X.min(0), X.max(0)
    rng = np.where(hi - lo > 0, hi - lo, 1.0)
    Z = (X - lo) / rng
    Z = np.where(benefit[None, :], Z, 1.0 - Z)                       # eq. 27 / eq. 26
    n = X.shape[0]
    P = (Z + 1e-12) / (Z + 1e-12).sum(0)
    e = -(P * np.log(P)).sum(0) / np.log(max(n, 2))                  # eq. 28
    d = 1.0 - e
    w = d / d.sum() if d.sum() > 0 else np.full(d.size, 1.0 / d.size)
    V = Z * w
    Dp = np.sqrt(((V - V.max(0)) ** 2).sum(1))
    Dm = np.sqrt(((V - V.min(0)) ** 2).sum(1))
    return Dm / np.maximum(Dp + Dm, 1e-12), w                        # eq. 29


class HMMShard(Agent):
    name = "HMMShard"

    def __init__(self, cfg, rng, frac: float = 0.3, min_size: int = 4, target: str = "similar"):
        super().__init__(cfg, rng)
        self.frac, self.min_size, self.target = frac, max(min_size, cfg.N_min), target
        self.log = []

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c, G, phi = self.cfg, obs.G, obs.phi
        N, D = c.N, c.D
        alloc = obs.alloc.copy()
        tot = phi.sum(1) + 1e-9
        A = np.zeros((N, D)); A[np.arange(N), alloc] = 1
        T = phi @ A                                                  # tx of node i with shard k
        cross = 1.0 - T[np.arange(N), alloc] / tot
        C, w = entropy_topsis(np.c_[G, cross], np.array([True, False]))
        order = np.argsort(C, kind="stable")[: int(np.ceil(self.frac * N))]
        sizes = np.bincount(alloc, minlength=D).astype(float)
        sumG = np.bincount(alloc, weights=G, minlength=D)
        moves = 0
        for i in order:                                              # Alg. 2 lines 6-21
            k = int(alloc[i])
            if sizes[k] <= self.min_size:
                continue
            others = np.array([j for j in range(D) if j != k])
            dist = 1.0 - T[i, others] / tot[i]
            mean = sumG[others] / np.maximum(sizes[others], 1)
            # "similar": Alg. 2 text (trust similarity |G_i - mean_k|, smaller is better);
            # "high": Sec. 3.3 text ("migrate ES_i to nearby shards with high trust"): 1 - mean_k
            tdiff = np.abs(G[i] - mean) if self.target == "similar" else 1.0 - mean
            nd = (dist - dist.min()) / max(dist.max() - dist.min(), 1e-12)
            nt = (tdiff - tdiff.min()) / max(tdiff.max() - tdiff.min(), 1e-12)
            score = 1.0 - 0.5 * nd - 0.5 * nt
            j = int(others[int(np.argmax(score))])
            alloc[i] = j
            sizes[k] -= 1; sizes[j] += 1
            sumG[k] -= G[i]; sumG[j] += G[i]
            T[:, k] -= phi[:, i]; T[:, j] += phi[:, i]
            moves += 1
        self.log.append(dict(moves=moves, w_trust=float(w[0]), w_cross=float(w[1])))
        self.infer_s = time.perf_counter() - t
        return alloc


# ------------------------------------------------------------------ GNN-OSS
def ph_ccp(P: np.ndarray) -> np.ndarray:
    """Greedy post-hoc hard capacity-constrained projection (Algorithm 1)."""
    N, K = P.shape
    cmin, cmax = N // K, -(-N // K)
    order = np.argsort(-P, axis=None, kind="stable")
    alloc = -np.ones(N, int)
    sizes = np.zeros(K, int)
    for cap in (cmin, cmax):                                         # Phase I, then Phase II
        for f in order:
            if sizes.min() >= cap and cap == cmin:
                break
            i, k = divmod(int(f), K)
            if alloc[i] >= 0 or sizes[k] >= cap:
                continue
            alloc[i] = k
            sizes[k] += 1
    assert (alloc >= 0).all() and sizes.min() >= cmin and sizes.max() <= cmax
    return alloc


class _Adam:
    def __init__(self, shapes, lr):
        self.lr, self.t = lr, 0
        self.m = [np.zeros(s) for s in shapes]
        self.v = [np.zeros(s) for s in shapes]

    def step(self, params, grads, b1=0.9, b2=0.999):
        self.t += 1
        for p, g, m, v in zip(params, grads, self.m, self.v):
            m *= b1; m += (1 - b1) * g
            v *= b2; v += (1 - b2) * g * g
            p -= self.lr * (m / (1 - b1 ** self.t)) / (np.sqrt(v / (1 - b2 ** self.t)) + 1e-8)


def _cos_grad(Z, I, J, coef):
    """sum coef * max(0, cos(z_I, z_J)) and its gradient w.r.t. Z."""
    a, b = Z[I], Z[J]
    na = np.linalg.norm(a, axis=1) + 1e-9
    nb = np.linalg.norm(b, axis=1) + 1e-9
    cos = (a * b).sum(1) / (na * nb)
    act = (cos > 0) * coef
    val = float((act * cos).sum())
    ga = (b / (na * nb)[:, None] - cos[:, None] * a / (na ** 2)[:, None]) * act[:, None]
    gb = (a / (na * nb)[:, None] - cos[:, None] * b / (nb ** 2)[:, None]) * act[:, None]
    g = np.zeros_like(Z)
    np.add.at(g, I, ga)
    np.add.at(g, J, gb)
    return val, g


class GNNOSS(Agent):
    name = "GNN-OSS"
    learning = True

    def __init__(self, cfg, rng, dim=16, lam=1.0, eta=1.0, mu=1.0, steps=100, lr=0.01, feats="full", knn=None):
        super().__init__(cfg, rng)
        self.dim, self.lam, self.eta, self.mu, self.steps, self.lr, self.feats = dim, lam, eta, mu, steps, lr, feats
        self.knn = knn      # sensitivity only (item 11b): keep each node's knn strongest edges (symmetrised); None = full graph
        nf = 2 + cfg.D if feats == "full" else 2
        s1, s2 = np.sqrt(1.0 / nf), np.sqrt(1.0 / dim)
        self.W1 = rng.normal(0, s1, (nf, dim))
        self.W2 = rng.normal(0, s2, (dim, dim))
        self.opt = _Adam([self.W1.shape, self.W2.shape], lr)
        self.log = []

    def _features(self, obs):
        c = self.cfg
        phi = obs.phi
        A = np.zeros((c.N, c.D)); A[np.arange(c.N), obs.alloc] = 1
        tot = phi.sum(1)
        vol = np.log1p(tot); vol = (vol - vol.mean()) / (vol.std() + 1e-9)
        deg = (phi > 0).sum(1).astype(float); deg = (deg - deg.mean()) / (deg.std() + 1e-9)
        if self.feats == "activity":            # activity statistics only (volume, degree)
            return np.c_[vol, deg]
        share = (phi @ A) / (tot[:, None] + 1e-9)
        return np.c_[obs.G, vol, share]

    def reshard(self, obs: Obs) -> np.ndarray:
        t0 = time.perf_counter(); c0 = time.process_time()
        c, rng, r = self.cfg, self.rng, obs.G
        N = c.N
        phi = obs.phi
        if self.knn:
            keep = np.zeros_like(phi, dtype=bool)
            top = np.argsort(-phi, axis=1)[:, : self.knn]
            keep[np.repeat(np.arange(N), self.knn), top.ravel()] = True
            phi = np.where(keep | keep.T, phi, 0.0)
        X = self._features(obs)
        Wh = phi / (phi.sum(1, keepdims=True) + 1e-9) + np.eye(N)
        Wh = Wh / Wh.sum(1, keepdims=True)
        iu, ju = np.nonzero(np.triu(phi, 1))
        w = phi[iu, ju]; w = w / max(w.sum(), 1e-12)
        coef_e = (1 - r[iu]) * (1 - r[ju])
        sus = np.flatnonzero(r < c.rho_t)
        WX = Wh @ X
        loss = np.nan
        acc_pairs = []                     # accepted non-edge suspect pairs per step (of 4N draws); logging only
        for _ in range(self.steps):
            H1 = np.tanh(WX @ self.W1)
            U = Wh @ H1 @ self.W2
            Z = np.tanh(U)
            dZ = np.zeros_like(Z)
            diff = Z[iu] - Z[ju]
            l_topo = float((w * (diff ** 2).sum(1)).sum())
            gd = 2 * w[:, None] * diff
            np.add.at(dZ, iu, gd); np.add.at(dZ, ju, -gd)
            l_rep, g = _cos_grad(Z, iu, ju, coef_e)
            dZ += self.lam * g
            if sus.size >= 2:
                k = 4 * N
                I = rng.choice(sus, k); J = rng.choice(sus, k)
                keep = (I != J) & (phi[I, J] == 0)
                acc_pairs.append(int(keep.sum()))
                vn, gn = _cos_grad(Z, I[keep], J[keep], np.full(int(keep.sum()), 1.0 / k))
                l_rep += self.eta * vn
                dZ += self.lam * self.eta * gn
            M = Z.T @ Z / N - np.eye(self.dim)
            l_dec = float((M ** 2).sum())
            dZ += self.mu * 4.0 / N * Z @ M
            loss = l_topo + self.lam * l_rep + self.mu * l_dec
            dU = dZ * (1 - Z ** 2)
            gW2 = (Wh @ H1).T @ dU
            dH1 = Wh.T @ dU @ self.W2.T
            gW1 = WX.T @ (dH1 * (1 - H1 ** 2))
            self.opt.step([self.W1, self.W2], [gW1, gW2])
        train_wall = time.perf_counter() - t0
        t1 = time.perf_counter()
        Z = np.tanh(Wh @ np.tanh(WX @ self.W1) @ self.W2)
        Zn = Z / (np.linalg.norm(Z, axis=1, keepdims=True) + 1e-9)
        Cp = np.zeros((c.D, self.dim))
        np.add.at(Cp, obs.alloc, Zn)
        Cp /= np.linalg.norm(Cp, axis=1, keepdims=True) + 1e-9          # eq. 15
        P = Zn @ Cp.T                                                     # eq. 14
        alloc = ph_ccp(P)
        self.train_s = train_wall
        self.train_cpu_s = time.process_time() - c0
        self.infer_s = time.perf_counter() - t1
        self.log.append(dict(loss=float(loss), sus=int(sus.size), sus_pairs=float(np.mean(acc_pairs)) if acc_pairs else 0.0,
                             pair_draws=4 * N if sus.size >= 2 else 0))
        return alloc


# ------------------------------------------------------------------ FT-DPP
GREEDY_STATS = {"exhausted": 0}


def greedy_map(L: np.ndarray, pool: np.ndarray, k: int) -> list[int]:
    """Fast greedy MAP for a DPP (incremental Cholesky): maximise log det(L_Y) over Y within pool, |Y| = k."""
    pool = np.asarray(pool)
    d2 = np.diag(L)[pool].astype(float).copy()
    cis = np.zeros((k, pool.size))
    Y = []
    alive = np.ones(pool.size, bool)
    diag = np.diag(L)[pool]
    for t in range(min(k, pool.size)):
        j = int(np.argmax(np.where(alive, d2, -np.inf)))
        if not d2[j] > 1e-9:
            # numerically exhausted (L_Y nearly singular; any further node adds ~0 log-det): fill the committee
            # with the highest-quality unused nodes (fix after freeze, CHANGES_AFTER_FREEZE.md)
            rest = np.flatnonzero(alive)
            rest = rest[np.argsort(-diag[rest], kind="stable")][: k - len(Y)]
            GREEDY_STATS["exhausted"] += 1
            return Y + [int(pool[i]) for i in rest]
        Y.append(int(pool[j]))
        alive[j] = False
        if t + 1 == k:
            break
        dj = np.sqrt(max(d2[j], 1e-12))
        e = (L[pool[j], pool] - cis[:t, j] @ cis[:t, :]) / dj
        cis[t] = e
        d2 = d2 - e * e
    return Y


class FTDPP(Agent):
    name = "FT-DPP"

    def __init__(self, cfg, rng, frac: float = 1.0, theta=(0.07, 0.12, 0.20), lam_s=0.05, sigma=0.2):
        super().__init__(cfg, rng)
        self.frac, self.theta, self.lam_s, self.sigma = frac, theta, lam_s, sigma
        self.log = []

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c, G, phi = self.cfg, obs.G, obs.phi
        N, K = c.N, c.D
        load = phi.sum(1)
        Tn = G / max(G.mean(), 1e-12)
        inv = 1.0 / (load + 1e-3); Ln = inv / inv.mean()
        q = np.exp(self.theta[0] * Tn + self.theta[1] * 1.0 + self.theta[2] * Ln)
        Dm = 1.0 - phi / max(phi.max(), 1e-12)
        np.fill_diagonal(Dm, 0.0)
        S = np.exp(-Dm ** 2 / (2 * self.sigma ** 2)) * np.exp(-self.lam_s * np.abs(G[:, None] - G[None, :]))
        Lk = q[:, None] * S * q[None, :] + 1e-6 * np.eye(N)
        nk = max(1, int(np.floor(self.frac * N / K)))
        alloc = -np.ones(N, int)
        for k in range(K):
            pool = np.flatnonzero(alloc < 0)
            Y = greedy_map(Lk, pool, nk)
            alloc[Y] = k
        rest = np.flatnonzero(alloc < 0)
        if rest.size:
            A = np.zeros((N, K)); A[np.arange(N), np.maximum(alloc, 0)] = 1; A[alloc < 0] = 0
            meanD = (Dm[rest] @ A) / np.maximum(A.sum(0), 1)
            alloc[rest] = np.argmin(meanD, axis=1)
        # keep shard labels close to the current allocation (pure relabelling, no effect on membership)
        alloc = _relabel(alloc, obs.alloc, K)
        self.log.append(dict(nk=nk))
        self.infer_s = time.perf_counter() - t
        return alloc


def _relabel(new: np.ndarray, old: np.ndarray, K: int) -> np.ndarray:
    """Rename the new shards to maximise overlap with the old labels (greedy matching), so that the
    migration count measures real membership changes, not arbitrary shard numbering."""
    O = np.zeros((K, K))
    np.add.at(O, (new, old), 1)
    perm = -np.ones(K, int); used = set()
    for f in np.argsort(-O, axis=None, kind="stable"):
        a, b = divmod(int(f), K)
        if perm[a] < 0 and b not in used:
            perm[a] = b; used.add(b)
    return perm[new]


AGENTS_2026 = {
    "HMMShard": HMMShard,
    "HMMShard+TH": HMMShard,
    "HMMShard-high": lambda c, r: HMMShard(c, r, target="high"),
    "HMMShard-high+TH": lambda c, r: HMMShard(c, r, target="high"),
    "GNN-OSS": GNNOSS,
    "GNN-OSS+TH": GNNOSS,
    "FT-DPP": FTDPP,
    "FT-DPP+TH": FTDPP,
    "FT-DPP-half": lambda c, r: FTDPP(c, r, frac=0.5),
    "FT-DPP-half+TH": lambda c, r: FTDPP(c, r, frac=0.5),
}
_B.AGENTS_B.update(AGENTS_2026)
