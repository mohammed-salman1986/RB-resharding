"""Safety layer (shield) for resharding, after the expert review of the 100/8 case.

Only OBSERVED quantities are used: a node is "suspect" (h_i = 1) if its (history-) trust
G_i < rho_t, the TbDd threshold.  The true attacker set and the attacker ratio are never used.

  H_k   = number of suspects in shard k
  cap_k = f(n_k) - m          (m = safety margin, chosen per cycle by a feasibility check)
  V(S)  = sum_k max(0, H_k - cap_k)      (violation; 0 = acceptable allocation)

* choose_margin: m = 1 if the suspects fit with one node of margin in every shard, else 0.
* repair: swaps a suspect out of the most-violating shard with a non-suspect of a shard that
  has room, choosing the pair that loses the least intra-shard traffic and migration, until
  V = 0 or no room is left (then the cycle is logged as infeasible; the constraint is never
  silently relaxed).  Swaps keep shard sizes, so balance is unchanged.
* allowed: an action is accepted only if it does not increase V, and never turns V = 0 into V > 0.
"""
from __future__ import annotations

import time

import numpy as np

from ..env import f_intra, one_hot
from .base import Agent, AllocState, Obs


def caps_of(sizes: np.ndarray, m: int) -> np.ndarray:
    return np.maximum(f_intra(sizes) - m, 0)


def violation(st: AllocState, m: int) -> float:
    return float(np.maximum(st.hrc - caps_of(st.sizes, m), 0).sum())


def choose_margin(cfg, hr: np.ndarray, sizes: np.ndarray, max_m: int = 1) -> int:
    for m in range(max_m, -1, -1):
        if hr.sum() <= caps_of(sizes, m).sum():
            return m
    return 0


def repair(st: AllocState, m: int, max_iter: int | None = None) -> dict:
    """In-place repair of st toward V = 0. Returns info (swaps, final V, feasible)."""
    c = st.c
    max_iter = max_iter or c.N
    swaps = 0
    for _ in range(max_iter):
        caps = caps_of(st.sizes, m)
        exc = st.hrc - caps
        if exc.max() <= 0:
            break
        a = int(np.argmax(exc))
        room = np.flatnonzero(st.hrc < caps)
        if room.size == 0:
            break
        I = np.flatnonzero((st.alloc == a) & (st.hr > 0))
        J = np.flatnonzero(np.isin(st.alloc, room) & (st.hr == 0))
        if I.size == 0 or J.size == 0:
            break
        b = st.alloc[J]
        # intra-shard traffic lost by swapping i (a -> b_j) and j (b_j -> a)
        loss = (st.T[I, a][:, None] - st.T[I[:, None], b[None, :]]
                + st.T[J, b][None, :] - st.T[J, a][None, :]
                + 2 * st.phi[np.ix_(I, J)])
        # migration: +1 for each node leaving its start shard, -1 for each returning
        mig = ((b[None, :] != st.start[I][:, None]).astype(float) - (a != st.start[I])[:, None]
               + (a != st.start[J])[None, :] - (b != st.start[J])[None, :])
        score = loss / (st.tot.mean() + 1e-9) + mig
        x, y = np.unravel_index(np.argmin(score), score.shape)
        i, j = int(I[x]), int(J[y])
        st.move(i, int(b[y]))
        st.move(j, a)
        swaps += 1
    V = violation(st, m)
    return dict(swaps=swaps, V=V, feasible=V == 0)


def allowed(V_before: float, V_after: float) -> bool:
    return V_after <= V_before + 1e-9 and not (V_before == 0 and V_after > 0)


# --------------------------------------------------------------- hybrid baseline
def _eta(cfg, phi_cr):
    return cfg.lam_a * (cfg.rho_cr - phi_cr) * cfg.lam_b ** (cfg.lam_c * abs(phi_cr - cfg.rho_cr))


class TrustSafeCST(Agent):
    """Expert's 'simple hybrid' baseline (no learning):
    1. start from the current allocation (so nothing moves without a reason),
    2. repair it with the same safety layer as the learning agents,
    3. best-improvement safe swaps that raise the TbDd objective without its security term
       (eta(CST) - psi(migration); xi is unchanged because swaps keep sizes).
    Same budget idea as Community: at most 2N accepted swaps; top-K candidates by CST gain
    are evaluated exactly each step."""
    name = "Trust-Safe-CST"

    def __init__(self, cfg, rng, topk: int = 40, max_swaps_per_node: int = 2, rank_fill: bool = False,
                 risk: str | None = None, cap_slack: float = 0.25):
        super().__init__(cfg, rng)
        # risk [expert review v3]: residual-risk balancing on L_k = sum_{i in S_k} w_i (see risk_weights)
        #   "balance": a balancing phase that lowers max_k L_k / f(n_k) before the CST phase, and the CST
        #              phase may not raise it again (risk is a criterion that comes before CST)
        #   "cap"    : no balancing phase; the CST phase may not push max_k L_k / f(n_k) above
        #              max(value after repair, (1 + cap_slack) * sum_k L_k / sum_k f(n_k))
        self.risk = risk
        self.cap_slack = cap_slack
        # rank_fill [expert review v2, residual analysis]: also treat the next-lowest-trust nodes as
        # suspects until the BFT capacity sum_k f(n_k) is filled. Uses only the protocol capacity,
        # never the attacker ratio. Spreads near-threshold nodes the way Trust-based's ranking does.
        self.rank_fill = rank_fill
        self.topk = topk
        self.max_swaps = max_swaps_per_node
        self.log = []

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c = self.cfg
        st = AllocState(c, obs.alloc, obs.alloc, obs.G, obs.phi)
        if self.rank_fill:
            K = int(caps_of(st.sizes, 0).sum())
            hr = st.hr.copy()
            hr[np.argsort(obs.G, kind="stable")[:K]] = 1.0
            st.hr = hr
            st.hrc = one_hot(st.alloc, c.D).T @ hr
        m = choose_margin(c, st.hr, st.sizes)
        info = repair(st, m)
        total = obs.phi.sum() / 2.0
        phi = obs.phi
        N = c.N

        def J(st):
            intra = st.T[np.arange(N), st.alloc].sum() / 2.0
            return _eta(c, 1.0 - intra / total) - float(np.mean(st.alloc != st.start))

        cur = J(st)
        acc = 0
        bal = 0
        bound = np.inf
        if self.risk:
            w = risk_weights(obs.G, st.hr > 0, c.rho_t)
            fk = np.maximum(f_intra(st.sizes), 1)          # swaps keep sizes, so f is fixed below
            ratio = lambda al: float((np.bincount(al, weights=w, minlength=c.D) / fk).max())
            if self.risk == "balance":
                bal = _balance(st, w, fk, m, ratio)
                bound = ratio(st.alloc)
            else:
                Lsum = w.sum() / fk.sum()
                bound = max(ratio(st.alloc), (1 + self.cap_slack) * Lsum)
            cur = J(st)
        for _ in range(self.max_swaps * N):
            al = st.alloc
            own = st.T[np.arange(N), al]
            Tij = st.T[:, al]
            gain = Tij - own[:, None] + Tij.T - own[None, :] - 2 * phi
            gain[al[:, None] == al[None, :]] = -np.inf
            gain = np.triu(gain, 1) + np.tril(np.full_like(gain, -np.inf))
            flat = np.argsort(gain, axis=None)[::-1][: self.topk]
            best, best_pair = cur, None
            V0 = violation(st, m)
            for f in flat:
                i, j = np.unravel_index(f, gain.shape)
                if not np.isfinite(gain[i, j]):
                    break
                a, b = int(al[i]), int(al[j])
                st.move(i, b); st.move(j, a)
                ok = allowed(V0, violation(st, m)) and (bound == np.inf or ratio(st.alloc) <= bound + 1e-9)
                val = J(st) if ok else -np.inf
                st.move(i, a); st.move(j, b)
                if val > best + 1e-12:
                    best, best_pair = val, (int(i), int(j), a, b)
            if best_pair is None:
                break
            i, j, a, b = best_pair
            st.move(i, b); st.move(j, a)
            cur = best
            acc += 1
        self.log.append(dict(m=m, repair_swaps=info["swaps"], feasible=info["feasible"], cst_swaps=acc, J=cur, risk_swaps=bal))
        self.last_J = cur
        self.infer_s = time.perf_counter() - t
        return st.alloc.copy()


def risk_weights(G: np.ndarray, flagged: np.ndarray, rho_t: float) -> np.ndarray:
    """Residual-risk weight per node from the observed (history) trust only.
    Suspects: w = 1.  Others: w = exp(-(G - rho_t) / s), s = robust spread (1.4826 MAD) of the
    non-suspects' trust, so a node just above the threshold weighs ~1 and the weight decays with
    distance measured in the network's own trust units. Not a probability of being malicious."""
    w = np.ones_like(G, dtype=float)
    ok = ~flagged
    if ok.any():
        g = G[ok]
        s = 1.4826 * np.median(np.abs(g - np.median(g))) + 1e-3
        w[ok] = np.exp(-np.maximum(g - rho_t, 0.0) / s)
    return w


def _balance(st: AllocState, w: np.ndarray, fk: np.ndarray, m: int, ratio, max_iter: int | None = None) -> int:
    """Safe swaps that lower max_k L_k/f_k: a heavy node of the worst shard with a light node of the
    best shard; among the improving pairs the one that loses the least intra-shard traffic."""
    c = st.c
    n = 0
    for _ in range(max_iter or c.N):
        L = np.bincount(st.alloc, weights=w, minlength=c.D) / fk
        a, b = int(np.argmax(L)), int(np.argmin(L))
        if a == b:
            break
        cur = L.max()
        I = np.flatnonzero(st.alloc == a)
        I = I[np.argsort(-w[I])][:6]
        Jn = np.flatnonzero(st.alloc == b)
        Jn = Jn[np.argsort(w[Jn])][:6]
        best, pair = (cur - 1e-9, np.inf), None
        V0 = violation(st, m)
        for i in I:
            for j in Jn:
                if w[i] <= w[j]:
                    continue
                # intra-shard traffic lost by the swap, computed on the state BEFORE it (audit fix, Dec 7;
                # the v1 code evaluated this formula after the swap, which adds 4*phi[i, j])
                loss = st.T[i, a] - st.T[i, b] + st.T[j, b] - st.T[j, a] + 2 * st.phi[i, j]
                st.move(i, b); st.move(j, a)
                ok = allowed(V0, violation(st, m))
                r = ratio(st.alloc) if ok else np.inf
                if st.c.legacy_v1:
                    loss = st.T[i, a] - st.T[i, b] + st.T[j, b] - st.T[j, a] + 2 * st.phi[i, j]
                if not ok:
                    loss = np.inf
                st.move(i, a); st.move(j, b)
                if (r, loss) < best:
                    best, pair = (r, loss), (int(i), int(j))
        if pair is None:
            break
        i, j = pair
        st.move(i, b); st.move(j, a)
        n += 1
    return n


class TrustMatch(Agent):
    """Trust-based snake allocation, with shard labels matched to the current allocation
    (greedy max-overlap assignment) so nodes are not moved only because of relabelling."""
    name = "Trust-Match"

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        D = self.cfg.D
        order = np.argsort(obs.G + 1e-6 * self.rng.random(obs.G.size))
        new = np.empty_like(obs.alloc)
        for r, i in enumerate(order):
            rnd, pos = divmod(r, D)
            new[i] = pos if rnd % 2 == 0 else D - 1 - pos
        # overlap[p, q] = nodes in new group p that are currently in shard q
        ov = one_hot(new, D).T @ one_hot(obs.alloc, D)
        lab = -np.ones(D, int)
        used = np.zeros(D, bool)
        for f in np.argsort(ov, axis=None)[::-1]:
            p, q = divmod(int(f), D)
            if lab[p] < 0 and not used[q]:
                lab[p], used[q] = q, True
        self.infer_s = time.perf_counter() - t
        return lab[new]


class ExactSafe(Agent):
    """Reference optimum for small instances (D = 2 only): enumerates every allocation with the
    current shard sizes, keeps those that satisfy the same estimated constraint (H_k <= f(n_k) - m,
    with the same margin rule) and returns the one with the best eta - psi. Exponential: N <= ~20."""
    name = "Exact-Safe"

    def reshard(self, obs: Obs) -> np.ndarray:
        import itertools
        t = time.perf_counter()
        c = self.cfg
        assert c.D == 2, "ExactSafe enumerates D = 2 only"
        st = AllocState(c, obs.alloc, obs.alloc, obs.G, obs.phi)
        m = choose_margin(c, st.hr, st.sizes)
        n0 = int(st.sizes[0])
        N = c.N
        combos = np.array(list(itertools.combinations(range(N), n0)))
        A0 = np.zeros((len(combos), N))
        A0[np.arange(len(combos))[:, None], combos] = 1.0            # 1 = node in shard 0
        A1 = 1.0 - A0
        hr = st.hr
        caps = caps_of(st.sizes, m)
        ok = (A0 @ hr <= caps[0]) & (A1 @ hr <= caps[1])
        if not ok.any():                                              # infeasible: least violation
            V = np.maximum(A0 @ hr - caps[0], 0) + np.maximum(A1 @ hr - caps[1], 0)
            ok = V == V.min()
        phi = obs.phi
        total = phi.sum() / 2.0
        intra = (np.einsum("ci,ij,cj->c", A0, phi, A0) + np.einsum("ci,ij,cj->c", A1, phi, A1)) / 2.0
        phi_cr = 1.0 - intra / total
        eta = c.lam_a * (c.rho_cr - phi_cr) * c.lam_b ** (c.lam_c * np.abs(phi_cr - c.rho_cr))
        new = (A1 > 0).astype(int)                                    # shard id per node
        psi = (new != obs.alloc[None, :]).mean(1)
        J = np.where(ok, eta - psi, -np.inf)
        b = int(np.argmax(J))
        self.last_J = float(J[b])
        self.infer_s = time.perf_counter() - t
        return new[b].copy()
