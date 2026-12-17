"""IoT blockchain sharding environment re-built from the TbDd paper.

Contains: transaction generation, PBFT-style block voting with the TbDd
collusion model (eqs. 2-6), the trust tables BVT -> LTT -> GTT (eqs. 7-12),
the shard risk evaluator (Algorithm 1), the TbDd reward (eqs. 15-21) and
ground-truth evaluation metrics (throughput, CST ratio, corrupted shards).

Where the paper is ambiguous we document the choice inline ("NOTE").
"""
from __future__ import annotations

import numpy as np

from .config import Config


def f_intra(n: np.ndarray | int):
    """Byzantine tolerance of a shard with n nodes: floor((n-1)/3)."""
    return np.floor((np.asarray(n) - 1) / 3.0).astype(int)


def one_hot(alloc: np.ndarray, D: int) -> np.ndarray:
    A = np.zeros((alloc.size, D), dtype=np.float64)
    A[np.arange(alloc.size), alloc] = 1.0
    return A


def random_balanced(N: int, D: int, rng: np.random.Generator) -> np.ndarray:
    alloc = np.arange(N) % D
    rng.shuffle(alloc)
    return alloc


def robust_trust(raw: np.ndarray, shift: float = 3.0) -> np.ndarray:
    med = np.median(raw)
    mad = 1.4826 * np.median(np.abs(raw - med)) + 1e-6
    z = (raw - med) / mad
    return 1.0 / (1.0 + np.exp(-(z + shift)))


class Network:
    """Ground-truth network: which nodes are dishonest, latent tx communities."""

    def __init__(self, cfg: Config, rng: np.random.Generator):
        self.cfg = cfg
        self.rng = rng
        self.dishonest = np.zeros(cfg.N, dtype=bool)
        self.dishonest[rng.choice(cfg.N, size=cfg.h, replace=False)] = True
        self.community = rng.integers(0, cfg.D, size=cfg.N)
        self.episode = 0
        # Independent streams (audit fix, Dec 7): traffic + community drift do not depend on how many
        # random numbers the trust episodes consumed, so for one seed every agent faces the same
        # transaction matrices whatever its allocation. legacy_v1 restores the old shared stream.
        if cfg.legacy_v1:
            self.tx_rng = self.vote_rng = rng
        else:
            self.tx_rng = np.random.default_rng([cfg.seed, 2026, 1])
            self.vote_rng = np.random.default_rng([cfg.seed, 2026, 2])

    # ------------------------------------------------------------------ tx
    def drift(self) -> None:
        k = int(round(self.cfg.drift * self.cfg.N))
        if k:
            idx = self.tx_rng.choice(self.cfg.N, size=k, replace=False)
            self.community[idx] = self.tx_rng.integers(0, self.cfg.D, size=k)

    def gen_tx(self) -> np.ndarray:
        """Symmetric N x N transaction-count matrix for one cycle."""
        c = self.cfg
        same = self.community[:, None] == self.community[None, :]
        mean = np.where(same, c.tx_intra_mean, c.tx_inter_mean)
        both_bad = self.dishonest[:, None] & self.dishonest[None, :]
        mean = mean + both_bad * c.tx_spam_mean
        phi = self.tx_rng.normal(mean, c.tx_cv * mean)
        phi = np.clip(phi, 0.0, None)
        phi = np.triu(phi, 1)
        phi = phi + phi.T
        return phi

    # ------------------------------------------------------- trust episode
    def colluding(self) -> bool:
        p = self.cfg.onoff_period
        return not (p > 0 and (self.episode // p) % 2 == 1)

    def run_episode(self, alloc: np.ndarray, G_prev: np.ndarray) -> np.ndarray:
        """Simulate one trust-update episode and return the new global trust G."""
        c, rng = self.cfg, self.vote_rng
        N = c.N
        L = np.empty((N, N))
        # NOTE eq.7: between shards LTT uses the previous global trust (of the rated node j).
        L[:] = G_prev[None, :]
        attack_on = self.colluding()
        for x in range(c.D):
            S = np.flatnonzero(alloc == x)
            n = S.size
            if n < 2:
                continue
            bad = self.dishonest[S]
            A_frac = bad.mean()
            collude = attack_on and A_frac >= c.tau
            G_norm = G_prev[S]
            v = np.zeros((n, n))      # valid votes  v[i, j] by voter i for leader j
            ne = np.zeros((n, n))     # non-empty votes
            lead = np.full(n, c.rounds, dtype=float)
            for _ in range(c.rounds):
                for j in range(n):
                    U = 1.0
                    if collude and bad[j] and rng.random() < c.p_bad_block:
                        U = 0.0
                    arrive = rng.random(n) >= c.F
                    p_hon = np.clip(c.w_G * G_norm[j] + c.w_U * U, 0, 1)
                    if collude:
                        p_bad = 1.0 if bad[j] else 1.0 - c.kappa
                        p = np.where(bad, p_bad, p_hon)
                    else:
                        p = np.full(n, p_hon)
                    valid = (rng.random(n) < p) & arrive
                    valid[j] = True       # leader votes for its own block
                    arrive[j] = True
                    v[:, j] += valid
                    ne[:, j] += arrive
            V = v.sum(0) / (lead * n)                 # eq.8
            delta = ne / lead[None, :]                # ratio of non-empty votes
            own = v / lead[None, :]                   # i's own opinion of leader j
            # eq.9 (simplified): community view of j, discounted, plus peers' participation
            if n > 2:
                peer = (delta * own).sum(0)[None, :] - delta * own
                peer = peer / (n - 2)
            else:
                peer = np.zeros((n, n))
            indirect = c.gamma_tr * V[None, :] + c.gamma_tr ** 2 * peer
            # NOTE eq.7/10: row i holds node i's scoring of every j (direct = own votes);
            # this is what the cosine-similarity step (eq.11) compares between rows.
            Lx = c.alpha * indirect + c.beta * own + c.mu * G_prev[S][None, :]
            L[np.ix_(S, S)] = Lx
        # eq.11-12: global trust = mean cosine similarity of LTT rows
        Ln = L / (np.linalg.norm(L, axis=1, keepdims=True) + 1e-12)
        sim = Ln @ Ln.T
        raw = sim.mean(1)
        # eq.1 normalises with min-max.  NOTE: raw cosine scores differ only in the
        # 3rd decimal, so min-max always pushes someone to 0: with h=0 it flagged
        # ~50% of honest nodes as high-risk.  We use a robust z-score (median/MAD)
        # squashed by a logistic, so a typical node gets ~0.95 and only outliers
        # fall below rho_t.  Scores are smoothed across episodes (trust_ema).
        Gn = robust_trust(raw)
        self.episode += 1
        return c.trust_ema * G_prev + (1 - c.trust_ema) * Gn


# ---------------------------------------------------------------- reward
class RewardFn:
    """TbDd objective R = xi + varrho + eta - psi + Omega_in - Omega_cr (eq.21).

    Evaluated by the committee on *observed* data only: trust G and last
    cycle's transactions phi.  Ground truth is never used here.
    """

    def __init__(self, cfg: Config, G: np.ndarray, phi: np.ndarray, start: np.ndarray):
        self.c = cfg
        self.G = G
        self.phi = phi
        self.start = start
        self.total = phi.sum() / 2.0
        self.highrisk = (G < cfg.rho_t).astype(float)
        self.tol = max(2.0, cfg.balance_tol * cfg.N / cfg.D)

    def components(self, alloc: np.ndarray) -> dict:
        c = self.c
        A = one_hot(alloc, c.D)
        sizes = A.sum(0)
        intra = np.einsum("ix,ij,jx->x", A, self.phi, A) / 2.0
        cst = self.total - intra.sum()
        phi_cr = cst / self.total if self.total > 0 else 0.0
        hr = A.T @ self.highrisk
        corrupted_est = int((hr > f_intra(sizes)).sum())
        xi = c.E_a if sizes.max() - sizes.min() <= self.tol else -c.E_a
        rho = c.E_b if corrupted_est == 0 else -c.E_b
        eta = c.lam_a * (c.rho_cr - phi_cr) * c.lam_b ** (c.lam_c * abs(phi_cr - c.rho_cr))
        psi = float(np.mean(alloc != self.start))
        with np.errstate(invalid="ignore", divide="ignore"):
            mean_x = (A.T @ self.G) / np.maximum(sizes, 1)
            var_x = (A.T @ self.G ** 2) / np.maximum(sizes, 1) - mean_x ** 2
        nonempty = sizes > 0
        om_in = float(var_x[nonempty].mean())
        om_cr = float(np.var(mean_x[nonempty]))
        feasible = bool(sizes.min() >= c.N_min)
        R = xi + rho + eta - psi + om_in - om_cr if feasible else c.infeasible_penalty
        return dict(R=R, xi=xi, rho=rho, eta=eta, psi=psi, om_in=om_in, om_cr=om_cr,
                    phi_cr=phi_cr, corrupted_est=corrupted_est, feasible=feasible)

    def __call__(self, alloc: np.ndarray) -> float:
        return self.components(alloc)["R"]

    def fast(self, st) -> float:
        """Same value as __call__ but from incrementally maintained AllocState
        statistics (O(N*D) instead of O(N^2*D)); used inside training loops."""
        c = self.c
        sizes = st.sizes
        if sizes.min() < c.N_min:
            return c.infeasible_penalty
        intra = st.T[np.arange(c.N), st.alloc]
        phi_cr = 1.0 - intra.sum() / 2.0 / self.total if self.total > 0 else 0.0
        corrupted_est = int((st.hrc > f_intra(sizes)).sum())
        xi = c.E_a if sizes.max() - sizes.min() <= self.tol else -c.E_a
        mode = c.extra.get("reward", "tbdd")
        if mode == "tbdd":
            rho = c.E_b if corrupted_est == 0 else -c.E_b
        elif mode == "soft":     # [expert review] continuous: -E_b per suspect above f(n)-1, per shard
            exc = np.maximum(st.hrc - (f_intra(sizes) - 1), 0).sum()
            rho = c.E_b - c.E_b * float(exc)
        elif mode == "etapsi":   # [expert review v2] same objective as the hybrid: xi + eta - psi only
            eta = c.lam_a * (c.rho_cr - phi_cr) * c.lam_b ** (c.lam_c * abs(phi_cr - c.rho_cr))
            psi = float(np.mean(st.alloc != self.start))
            return xi + eta - psi
        else:                    # "safe": security left entirely to the shield
            rho = 0.0
        eta = c.lam_a * (c.rho_cr - phi_cr) * c.lam_b ** (c.lam_c * abs(phi_cr - c.rho_cr))
        psi = float(np.mean(st.alloc != self.start))
        mean_x = st.sumG / sizes
        om_in = float((st.sumG2 / sizes - mean_x ** 2).mean())
        om_cr = float(np.var(mean_x))
        return xi + rho + eta - psi + om_in - om_cr


def risk_trigger(cfg: Config, alloc: np.ndarray, G: np.ndarray, phi: np.ndarray) -> bool:
    """Algorithm 1 (shard risk evaluator). NOTE: we compare the high-risk COUNT
    with f_intra; the paper writes |h_x|/N_x > f_intra which is dimensionally odd."""
    A = one_hot(alloc, cfg.D)
    sizes = A.sum(0)
    hr = A.T @ (G < cfg.rho_t)
    if np.any(hr > f_intra(sizes)):
        return True
    total = phi.sum() / 2
    intra = np.einsum("ix,ij,jx->x", A, phi, A).sum() / 2
    return total > 0 and (total - intra) / total > cfg.rho_cr


# ------------------------------------------------------- ground truth
def evaluate(cfg: Config, net: Network, alloc: np.ndarray, phi: np.ndarray) -> dict:
    """Ground-truth metrics of an allocation on the *next* cycle's traffic."""
    A = one_hot(alloc, cfg.D)
    sizes = A.sum(0)
    bad = A.T @ net.dishonest
    corrupted = bad > f_intra(sizes)
    spam = net.dishonest[:, None] & net.dishonest[None, :]
    valid_phi = np.where(spam, 0.0, phi)
    # per-shard-pair tx volumes (all tx consume capacity; only valid tx count as throughput)
    M_all = A.T @ phi @ A
    M_val = A.T @ valid_phi @ A
    intra_all = np.diag(M_all) / 2.0
    cross_all = M_all.sum(1) - np.diag(M_all)            # CST touching shard x
    work = intra_all + cfg.cst_cost * cross_all
    ok = ~corrupted
    committed = (np.diag(M_val)[ok] / 2.0).sum()
    off = M_val.copy()
    np.fill_diagonal(off, 0)
    committed += (off[np.ix_(ok, ok)].sum()) / 2.0
    total = phi.sum() / 2.0
    makespan = work.max() / (total / cfg.D)              # 1.0 = perfectly parallel, no CST
    throughput = committed / max(makespan, 1e-9) / total
    cst_ratio = 1.0 - intra_all.sum() / total
    # [expert review v3] damage measures, beyond the count of over-limit shards
    hon = sizes - bad
    val_total = valid_phi.sum() / 2.0
    touch = (np.diag(M_val)[corrupted] / 2.0).sum() + (M_val[np.ix_(corrupted, ~corrupted)].sum()
                                                       + np.triu(M_val[np.ix_(corrupted, corrupted)], 1).sum())
    damage = dict(max_att_shard=int(bad.max()), excess=int(np.maximum(bad - f_intra(sizes), 0).sum()),
                  honest_in_over=int(hon[corrupted].sum()),
                  affected_tx=float(touch / val_total) if val_total > 0 else 0.0)
    return dict(**damage, throughput=float(throughput), cst_ratio=float(cst_ratio),
                corrupted=int(corrupted.sum()), corrupted_frac=float(corrupted.mean()),
                any_corrupted=bool(corrupted.any()), size_gap=int(sizes.max() - sizes.min()))
