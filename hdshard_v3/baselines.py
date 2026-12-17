"""Item 05b: closest incremental baselines, adapted to the RB environment (same inputs as RB: observed trust with
history (+TH), current allocation, last cycle's traffic; size-preserving swaps only).

NCSA-NP-a  Li et al., COMPSAC 2026 (NCSA-NP), Sec. IV-C, adapted:
  * node security value S(x_i) = observed trust G_i (their CSV is a reputation; ours is the TbDd GTT);
  * Step 1 (new nodes) does not apply (fixed membership);
  * Step 2 security balancing: simulated annealing, I_thre = 150 iterations, cooling zeta = 0.9 (paper values);
    each iteration picks x_i at random from the bottom two-thirds (by S) of the lowest-mean shard and x_j from the
    top two-thirds of the highest-mean shard, trial-swaps them, and accepts by the Metropolis rule on
    dU = S~' - S~ (S~ = max_k mean S - min_k mean S);
  * Step 3 performance phase: same SA schedule over random cross-shard swaps on RB's objective J = eta - psi
    (the paper balances node performance; here the performance target is the one every method optimises),
    accepting only swaps with S~' <= S_thre;
  * temperature: the paper uses T = 700 with S_thre = 3 (ratio 233); we keep the ratio, T0 = 233 * S_thre;
  * S_thre: the paper's S_thre = 3 is in its own reputation units; we set S_thre = max(S~ after Step 2, 0.01),
    i.e. the performance phase may not undo the security balance reached (the paper's stated purpose);
  * no BFT shield: the paper states M < 1/3 but enforces no step for it. "NCSA-NP-a-Shield" adds RB's shield and
    repair (Steps 1-2 of RB) before NCSA's Step 2, and forbids swaps that raise V.
MeanTrust-Bal  the reviewer's alternative: RB's pipeline with Step 3 replaced by greedy balancing of the shard MEAN
  trust (minimise S~ with safe swaps among the 6 lowest/highest-trust candidates, as RB's _balance), and Step 4's
  risk constraint replaced by "S~ may not rise above its value after Step 3". Same shield, repair, CST search,
  swap set and budgets as RB; only the risk notion differs (mean trust vs residual risk of near-threshold nodes).
"""
from __future__ import annotations

import time

import numpy as np

from hdshard.agents.base import Agent, AllocState, Obs
from hdshard.agents.safety import TrustSafeCST, _eta, allowed, choose_margin, repair, violation


def disparity(alloc, G, D):
    n = np.bincount(alloc, minlength=D)
    m = np.bincount(alloc, weights=G, minlength=D) / np.maximum(n, 1)
    return float(m.max() - m.min()), m


class NCSANPa(Agent):
    name = "NCSA-NP-a"

    def __init__(self, cfg, rng, shield=False, iters=150, zeta=0.9, ratio=700 / 3):
        super().__init__(cfg, rng)
        self.shield, self.iters, self.zeta, self.ratio = shield, iters, zeta, ratio
        self.log = []

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c, rng, G = self.cfg, self.rng, obs.G
        N, D = c.N, c.D
        st = AllocState(c, obs.alloc, obs.alloc, G, obs.phi)
        m = 0
        rep = 0
        if self.shield:
            m = choose_margin(c, st.hr, st.sizes)
            rep = repair(st, m)["swaps"]
        total = obs.phi.sum() / 2.0

        def J():
            intra = st.T[np.arange(N), st.alloc].sum() / 2.0
            return _eta(c, 1.0 - intra / total) - float(np.mean(st.alloc != st.start))

        def safe(V0):
            return (not self.shield) or allowed(V0, violation(st, m))

        S0, _ = disparity(st.alloc, G, D)
        T = self.ratio * max(S0, 0.01)
        acc2 = 0
        for _ in range(self.iters):                       # Step 2: security balancing
            Sd, mean = disparity(st.alloc, G, D)
            lo, hi = int(np.argmin(mean)), int(np.argmax(mean))
            if lo == hi:
                break
            A = np.flatnonzero(st.alloc == lo); A = A[np.argsort(G[A], kind="stable")][: max(1, (2 * len(A)) // 3)]
            B = np.flatnonzero(st.alloc == hi); B = B[np.argsort(-G[B], kind="stable")][: max(1, (2 * len(B)) // 3)]
            i, j = int(rng.choice(A)), int(rng.choice(B))
            V0 = violation(st, m) if self.shield else 0
            st.move(i, hi); st.move(j, lo)
            dU = disparity(st.alloc, G, D)[0] - Sd
            if safe(V0) and (dU < 0 or rng.random() < np.exp(-dU / max(T, 1e-12))):
                acc2 += 1
            else:
                st.move(i, lo); st.move(j, hi)
            T *= self.zeta
        Sthre = max(disparity(st.alloc, G, D)[0], 0.01)
        T = self.ratio * Sthre
        cur = J()
        acc3 = 0
        for _ in range(self.iters):                       # Step 3: performance phase under S~ <= S_thre
            i, j = rng.integers(N, size=2)
            a, b = int(st.alloc[i]), int(st.alloc[j])
            if a == b:
                T *= self.zeta
                continue
            V0 = violation(st, m) if self.shield else 0
            st.move(i, b); st.move(j, a)
            val = J()
            ok = safe(V0) and disparity(st.alloc, G, D)[0] <= Sthre + 1e-12
            dU = cur - val                                 # minimising -J
            if ok and (dU < 0 or rng.random() < np.exp(-dU / max(T, 1e-12))):
                cur = val
                acc3 += 1
            else:
                st.move(i, a); st.move(j, b)
            T *= self.zeta
        self.log.append(dict(m=m, repair_swaps=rep, sec_swaps=acc2, cst_swaps=acc3, J=cur, Sthre=Sthre))
        self.infer_s = time.perf_counter() - t
        return st.alloc.copy()


class MeanTrustBal(TrustSafeCST):
    name = "MeanTrust-Bal"

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c = self.cfg
        N, D, G = c.N, c.D, obs.G
        st = AllocState(c, obs.alloc, obs.alloc, G, obs.phi)
        m = choose_margin(c, st.hr, st.sizes)
        info = repair(st, m)
        total = obs.phi.sum() / 2.0
        phi = obs.phi

        def J():
            intra = st.T[np.arange(N), st.alloc].sum() / 2.0
            return _eta(c, 1.0 - intra / total) - float(np.mean(st.alloc != st.start))

        bal = 0
        for _ in range(N):                                # Step 3': balance shard mean trust
            Sd, mean = disparity(st.alloc, G, D)
            lo, hi = int(np.argmin(mean)), int(np.argmax(mean))
            if lo == hi:
                break
            I = np.flatnonzero(st.alloc == lo); I = I[np.argsort(G[I])][:6]
            Jn = np.flatnonzero(st.alloc == hi); Jn = Jn[np.argsort(-G[Jn])][:6]
            best, pair = (Sd - 1e-9, np.inf), None
            V0 = violation(st, m)
            for i in I:
                for j in Jn:
                    if G[i] >= G[j]:
                        continue
                    loss = st.T[i, lo] - st.T[i, hi] + st.T[j, hi] - st.T[j, lo] + 2 * phi[i, j]
                    st.move(i, hi); st.move(j, lo)
                    ok = allowed(V0, violation(st, m))
                    r = disparity(st.alloc, G, D)[0] if ok else np.inf
                    st.move(i, lo); st.move(j, hi)
                    if (r, loss) < best:
                        best, pair = (r, loss), (int(i), int(j))
            if pair is None:
                break
            i, j = pair
            st.move(i, hi); st.move(j, lo)
            bal += 1
        bound = disparity(st.alloc, G, D)[0]
        cur = J()
        acc = 0
        for _ in range(self.max_swaps * N):               # Step 4: same CST search as RB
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
                ok = allowed(V0, violation(st, m)) and disparity(st.alloc, G, D)[0] <= bound + 1e-9
                val = J() if ok else -np.inf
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
        self.infer_s = time.perf_counter() - t
        return st.alloc.copy()


AGENTS_B = {
    "NCSA-NP-a+TH": lambda c, r: NCSANPa(c, r),
    "NCSA-NP-a-Shield+TH": lambda c, r: NCSANPa(c, r, shield=True),
    "MeanTrust-Bal+TH": MeanTrustBal,
}


# ---------------------------------------------------------------- TbDd penalty test (item 05b)
from hdshard.env import RewardFn, f_intra  # noqa: E402
from hdshard.agents import tbdd as _tbdd   # noqa: E402


class GradedRewardFn(RewardFn):
    """TbDd reward (eq. 21) with the security term graded instead of binary (TbDd eq. 16 gives +E_b if no shard
    has more estimated suspects than f, else -E_b). Graded: rho = E_b - E_b * sum_k max(0, H_k - f(n_k)).
    Every other term is unchanged, and so are the learner, its budget and its inputs."""

    def components(self, alloc):
        out = super().components(alloc)
        if not out["feasible"]:
            return out
        A = np.zeros((alloc.size, self.c.D)); A[np.arange(alloc.size), alloc] = 1
        sizes = A.sum(0)
        exc = float(np.maximum(A.T @ self.highrisk - f_intra(sizes), 0).sum())
        rho = self.c.E_b - self.c.E_b * exc
        out["R"] = out["R"] - out["rho"] + rho
        out["rho"] = rho
        return out


class TbDdPPOGraded(_tbdd.TbDdPPO):
    name = "TbDd-PPO-graded"

    def reshard(self, obs):
        saved = _tbdd.RewardFn
        _tbdd.RewardFn = GradedRewardFn
        try:
            return super().reshard(obs)
        finally:
            _tbdd.RewardFn = saved


AGENTS_B["TbDd-PPO-graded+TH"] = TbDdPPOGraded
