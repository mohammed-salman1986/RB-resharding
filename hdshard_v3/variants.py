"""Item 03: RB ablations, alternative residual-risk weight functions and a common migration cap.

RBVariant re-implements TrustSafeCST.reshard (hdshard/agents/safety.py) with switches; with the default
switches (weight="exp", balance=True, cap=True, mig_cap=None) it returns exactly RB's allocation
(tested in tests_v3/test_v3.py against Trust-Safe-CST-RB+TH on many seeds and settings).

Steps (paper Fig. 1): 1 shield margin, 2 minimum-swap repair (always on: the guarantee), 3 risk balancing
(`balance`), 4 CST search; `cap` = the risk constraint of step 4.

Unified constraint (`cap`): during step 4 no accepted swap may raise R(x) = max_k L_k / f_k above its value at
the START of step 4 (i.e. after repair, and after balancing when step 3 is on). In RB this is exactly the
v2 rule (bound = R after balancing). The v2 "RC" variant (bound with 25 % slack, no balancing) is kept
separately as Trust-Safe-CST-RC+TH; it is NOT the cap-only cell of the 2x2 design.

Weight functions w_i for non-suspects (suspects always 1), d_i = max(G_i - rho_t, 0), s = robust spread
(1.4826 MAD of non-suspect trust + 1e-3), as in v2:
  exp      exp(-d/s)                                   (RB, v2)
  linear   max(0, 1 - d/(2s))                          (same area as exp: integral = s)
  rank     1 - r/n_ok, r = 0 for the non-suspect nearest the threshold (scale free)
  binary   0                                           (only suspects carry risk)
  shuffled exp weights permuted at random among the non-suspects at every call; `path` selects an
           independent random stream ([seed, 10101, path]); path=None reproduces the reviewer's stream
           ([seed, 10101]).

Migration cap (`mig_cap`, fraction of N): steps 3 and 4 may not move more than ceil(mig_cap*N) nodes away
from their shard at the start of the decision. Step 2 (repair) is never limited, because it is the
safety guarantee; when repair alone moves more nodes than the cap, the cycle is logged as a cap conflict
(log key cap_conflict = 1) and steps 3-4 can then only accept swaps that do not increase the moved count.
"""
from __future__ import annotations

import math
import time

import numpy as np

from hdshard.agents.base import AllocState, Obs
from hdshard.agents.safety import (TrustSafeCST, _eta, allowed, caps_of, choose_margin, repair, risk_weights,
                                   violation)
from hdshard.env import f_intra


def weights(kind: str, G, flagged, rho_t, rng=None):
    if kind == "exp":
        return risk_weights(G, flagged, rho_t)
    w = np.ones_like(G, dtype=float)
    ok = ~flagged
    if not ok.any():
        return w
    g = G[ok]
    s = 1.4826 * np.median(np.abs(g - np.median(g))) + 1e-3
    d = np.maximum(g - rho_t, 0.0)
    if kind == "linear":
        w[ok] = np.maximum(0.0, 1.0 - d / (2 * s))
    elif kind == "rank":
        r = np.argsort(np.argsort(g, kind="stable"), kind="stable")
        w[ok] = 1.0 - r / ok.sum()
    elif kind == "binary":
        w[ok] = 0.0
    elif kind == "shuffled":
        w[ok] = rng.permutation(np.exp(-d / s))
    else:
        raise ValueError(kind)
    return w


class RBVariant(TrustSafeCST):
    name = "RB-variant"

    def __init__(self, cfg, rng, weight="exp", balance=True, cap=True, mig_cap=None, path=None,
                 topk=40, max_swaps_per_node=2):
        super().__init__(cfg, rng, topk=topk, max_swaps_per_node=max_swaps_per_node,
                         risk="balance" if (balance or cap) else None)
        self.weight, self.balance, self.cap, self.mig_cap = weight, balance, cap, mig_cap
        seed = [cfg.seed, 10101] if path is None else [cfg.seed, 10101, int(path)]
        self.wrng = np.random.default_rng(seed)

    def reshard(self, obs: Obs) -> np.ndarray:
        t = time.perf_counter()
        c = self.cfg
        N = c.N
        st = AllocState(c, obs.alloc, obs.alloc, obs.G, obs.phi)
        m = choose_margin(c, st.hr, st.sizes)
        info = repair(st, m)
        total = obs.phi.sum() / 2.0
        phi = obs.phi
        M = N if self.mig_cap is None else int(math.ceil(self.mig_cap * N))
        moved = lambda: int((st.alloc != st.start).sum())
        after_repair = moved()
        conflict = int(after_repair > M)

        def mig_ok(before):
            n = moved()
            return n <= M or n <= before          # over the cap only if the swap does not add moves

        def J(st):
            intra = st.T[np.arange(N), st.alloc].sum() / 2.0
            return _eta(c, 1.0 - intra / total) - float(np.mean(st.alloc != st.start))

        bal = 0
        bound = np.inf
        ratio = None
        if self.balance or self.cap:
            w = weights(self.weight, obs.G, st.hr > 0, c.rho_t, self.wrng)
            fk = np.maximum(f_intra(st.sizes), 1)
            ratio = lambda al: float((np.bincount(al, weights=w, minlength=c.D) / fk).max())
            if self.balance:
                bal = self._balance(st, w, fk, m, mig_ok)
            if self.cap:
                bound = ratio(st.alloc)
        cur = J(st)
        acc = 0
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
            n0 = moved()
            for f in flat:
                i, j = np.unravel_index(f, gain.shape)
                if not np.isfinite(gain[i, j]):
                    break
                a, b = int(al[i]), int(al[j])
                st.move(i, b); st.move(j, a)
                ok = (allowed(V0, violation(st, m)) and (bound == np.inf or ratio(st.alloc) <= bound + 1e-9)
                      and mig_ok(n0))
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
        self.log.append(dict(m=m, repair_swaps=info["swaps"], feasible=info["feasible"], cst_swaps=acc, J=cur,
                             risk_swaps=bal, moved_after_repair=after_repair, cap_conflict=conflict,
                             mig_limit=M, final_ratio=ratio(st.alloc) if ratio else float("nan")))
        self.last_J = cur
        self.infer_s = time.perf_counter() - t
        return st.alloc.copy()

    @staticmethod
    def _balance(st, w, fk, m, mig_ok, max_iter=None):
        """hdshard.agents.safety._balance (v2-audited) plus the migration-cap test."""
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
            n0 = int((st.alloc != st.start).sum())
            for i in I:
                for j in Jn:
                    if w[i] <= w[j]:
                        continue
                    loss = st.T[i, a] - st.T[i, b] + st.T[j, b] - st.T[j, a] + 2 * st.phi[i, j]
                    st.move(i, b); st.move(j, a)
                    ok = allowed(V0, violation(st, m)) and mig_ok(n0)
                    r = float((np.bincount(st.alloc, weights=w, minlength=c.D) / fk).max()) if ok else np.inf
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


def _rb(**kw):
    return lambda c, r: RBVariant(c, r, **kw)


AGENTS3 = {}
for _w in ["exp", "linear", "rank", "binary"]:
    AGENTS3[f"RBv-{_w}+TH"] = _rb(weight=_w)
for _p in range(10):
    AGENTS3[f"RBv-shuffled{_p}+TH"] = _rb(weight="shuffled", path=_p)
AGENTS3["RBv-shuffledR+TH"] = _rb(weight="shuffled", path=None)          # reviewer's stream
# 2x2 ablation with repair fixed (exp weights)
AGENTS3["RBv-none+TH"] = _rb(balance=False, cap=False)                    # = Hybrid (tested)
AGENTS3["RBv-balonly+TH"] = _rb(balance=True, cap=False)
AGENTS3["RBv-caponly+TH"] = _rb(balance=False, cap=True)
AGENTS3["RBv-both+TH"] = _rb(balance=True, cap=True)                      # = RB (tested)
# common migration cap (fraction of N per decision)
for _mc in [0.10, 0.15, 0.20, 0.30]:
    tag = f"{int(round(_mc * 100))}"
    AGENTS3[f"RBv-both-mig{tag}+TH"] = _rb(balance=True, cap=True, mig_cap=_mc)
    AGENTS3[f"RBv-none-mig{tag}+TH"] = _rb(balance=False, cap=False, mig_cap=_mc)
