"""Per-node agents: HD-Shard (QHD hyperdimensional Q-learning) and PN-DQN (same
decomposition with a small MLP, to separate the effect of HDC from the effect of
the per-node action decomposition).

Decision for one node i: a in {stay, move to shard k}.  Q(s,a) is computed from
the action-conditioned feature row x(i,k) (AllocState.features), with one model
for 'stay' and one for 'move', so the agent is independent of the shard index
and works for any D.  Reward = difference reward: R(after move) - R(before),
where R is the unchanged TbDd objective.
"""
from __future__ import annotations

import time

import numpy as np

from ..env import RewardFn
from ..nn import MLP
from .base import Agent, AllocState, Obs
from .safety import allowed, choose_margin, repair, violation


# ----------------------------------------------------------------- models
class QHDModel:
    """Q(x, a) = <phi(x), M_a> / d with phi(x) = cos(P x + b) (random Fourier HD encoding)."""

    def __init__(self, nf: int, d: int, lr: float, rng: np.random.Generator, bw: float = 1.0):
        self.d, self.lr = d, lr
        self.P = (bw * rng.standard_normal((nf, d))).astype(np.float32)
        self.b = rng.uniform(0, 2 * np.pi, d).astype(np.float32)
        self.M = np.zeros((2, d), dtype=np.float32)          # row 0 = move, row 1 = stay
        self.M_t = self.M.copy()

    def encode(self, X):
        return np.cos(X.astype(np.float32) @ self.P + self.b)

    def q(self, X, target=False):
        M = self.M_t if target else self.M
        H = self.encode(X)
        stay = X[..., 14].astype(int)
        return (H * M[stay]).sum(-1) / np.sqrt(self.d)

    def update(self, X, y):
        H = self.encode(X)
        stay = X[:, 14].astype(int)
        err = y - (H * self.M[stay]).sum(-1) / np.sqrt(self.d)
        for a in (0, 1):
            m = stay == a
            if m.any():
                # QHD rule: M_a += lr * (y - Q) * phi(s)   (no back-propagation)
                self.M[a] += self.lr * 2.0 * (err[m, None] * H[m]).sum(0) / (len(y) * np.sqrt(self.d))

    def sync_target(self):
        self.M_t[...] = self.M

    def get(self):
        return self.M.copy()

    def set(self, M):
        self.M[...] = M

    def nbytes(self):
        # seed-generated P,b need not be stored on constrained devices, but we count them
        return int(self.M.nbytes * 2 + self.P.nbytes + self.b.nbytes)


class MLPModel:
    def __init__(self, nf: int, hidden: int, lr: float, rng):
        self.net = MLP([nf, hidden, hidden, 1], rng, lr)
        self.tgt = MLP([nf, hidden, hidden, 1], rng, lr)
        self.tgt.copy_from(self.net)

    def q(self, X, target=False):
        n = self.tgt if target else self.net
        sh = X.shape[:-1]
        return n.forward(X.reshape(-1, X.shape[-1]))[:, 0].reshape(sh)

    def update(self, X, y):
        out, cache = self.net.forward(X, keep=True)
        self.net.step(self.net.backward(cache, (out - y[:, None]) / len(y)))

    def sync_target(self):
        self.tgt.copy_from(self.net)

    def nbytes(self):
        return self.net.nbytes() + self.tgt.nbytes() // 3

    # flat parameter vector, so the same FedAvg / robust aggregation code applies
    def get(self):
        return np.concatenate([p.ravel() for p in self.net.params()])

    def set(self, v):
        o = 0
        for p in self.net.params():
            p[...] = v[o:o + p.size].reshape(p.shape)
            o += p.size


# ------------------------------------------------------------ learner core
def best_partner(model, st: AllocState, i: int, k: int):
    """Node j in shard k whose own Q most prefers moving to i's shard (swap partner)."""
    a = st.alloc[i]
    cand = np.flatnonzero(st.alloc == k)
    if cand.size == 0:
        return None, -np.inf
    F = np.array([st.features(j)[[a, k]] for j in cand])      # (n, 2, NF): move-to-a, stay
    q = model.q(F)
    adv = q[:, 0] - q[:, 1]
    b = int(np.argmax(adv))
    return int(cand[b]), float(adv[b])


def apply_action(model, st: AllocState, i: int, k: int) -> bool:
    """Node i -> shard k.  If that would widen the size gap, swap with the partner
    the model itself picks in shard k (keeps the TbDd balance term satisfiable
    with per-node decisions).  Returns False if infeasible."""
    a = st.alloc[i]
    if k == a:
        return True
    shield = st.c.extra.get("shield")
    V0 = violation(st, st.m) if shield else 0.0
    if st.needs_swap(i, k):
        j, _ = best_partner(model, st, i, k)
        if j is None:
            return False
        st.move(i, k)
        st.move(j, a)
        if shield and not allowed(V0, violation(st, st.m)):
            st.move(j, k)
            st.move(i, a)
            return False
        return True
    if not st.can_move(i, k):
        return False
    st.move(i, k)
    if shield and not allowed(V0, violation(st, st.m)):
        st.move(i, a)
        return False
    return True


def start_state(cfg, obs: Obs) -> AllocState:
    """Initial state of a (virtual or real) resharding. With the shield, the current allocation is
    first repaired toward V = 0 (expert review: repair before optimising); migration is still
    counted from obs.alloc."""
    st = AllocState(cfg, obs.alloc, obs.alloc, obs.G, obs.phi)
    if cfg.extra.get("shield"):
        st.m = choose_margin(cfg, st.hr, st.sizes)
        repair(st, st.m)
    return st


def train_local(model, cfg, obs: Obs, epochs: int, rng, eps0: float, eps1: float,
                reward_hook=None, rscale: float | None = None):
    """Virtual resharding episodes with per-node decisions; returns #decisions."""
    Rf = RewardFn(cfg, obs.G, obs.phi, obs.alloc)
    score = (lambda st: reward_hook(st.alloc)) if reward_hook else Rf.fast
    rscale = rscale or max(1.0, cfg.N / 4)
    buf_X, buf_r, buf_X2 = [], [], []
    total, k = epochs * cfg.T, 0
    shield = bool(cfg.extra.get("shield"))
    st0 = start_state(cfg, obs)
    for _ in range(epochs):
        st = AllocState(cfg, st0.alloc, obs.alloc, obs.G, obs.phi)
        st.m = st0.m
        R_cur = score(st)
        for _ in range(cfg.T):
            eps = eps0 + (eps1 - eps0) * k / max(total, 1)
            i = int(rng.integers(cfg.N))
            X = st.features(i)
            cur = st.alloc[i]
            explore = rng.random() < eps
            a = int(rng.integers(cfg.D)) if explore else int(np.argmax(model.q(X)))
            if a == cur:
                r = 0.0
            elif apply_action(model, st, i, a):
                R_new = score(st)
                r, R_cur = R_new - R_cur, R_new
            elif shield:
                # shield = action mask: fall back to the next-best permitted action (stay is always permitted)
                order = rng.permutation(cfg.D) if explore else np.argsort(-model.q(X))
                a, r = cur, 0.0
                for b in order:
                    b = int(b)
                    if b == cur:
                        break
                    if b != a and apply_action(model, st, i, b):
                        a = b
                        R_new = score(st)
                        r, R_cur = R_new - R_cur, R_new
                        break
            else:
                r = -0.05                                # infeasible request, nothing changes
            buf_X.append(X[a])
            buf_r.append(float(np.clip(r * rscale, -10, 10)))
            buf_X2.append(st.features(i))
            k += 1
            if k % cfg.train_freq == 0 and len(buf_X) >= cfg.batch:
                idx = rng.integers(len(buf_X), size=cfg.batch)
                Xb = np.array([buf_X[j] for j in idx])
                X2 = np.array([buf_X2[j] for j in idx])
                y = np.array([buf_r[j] for j in idx]) + cfg.rl_gamma * model.q(X2, target=True).max(1)
                model.update(Xb, y)
                if (k // cfg.train_freq) % 25 == 0:
                    model.sync_target()
            if len(buf_X) > 4000:
                del buf_X[:1000], buf_r[:1000], buf_X2[:1000]
    model.sync_target()
    return k


def greedy_allocate(model, cfg, obs: Obs, sweeps: int = 2) -> np.ndarray:
    """Deployment: apply the moves the learned Q prefers over staying, best advantage
    first (swaps are accepted only if the two advantages sum to > 0).  Uses only the
    model, no reward evaluations, so any node can re-run and verify it cheaply."""
    st = start_state(cfg, obs)
    shield = bool(cfg.extra.get("shield"))
    moved_once = np.zeros(cfg.N, bool)
    for _ in range(sweeps):
        adv = np.full(cfg.N, -np.inf)
        for i in range(cfg.N):
            q = model.q(st.features(i))
            cur = st.alloc[i]
            adv[i] = np.max(np.delete(q, cur)) - q[cur]
        moved = False
        for i in np.argsort(-adv):
            if adv[i] <= 0:
                break
            if moved_once[i]:
                continue
            q = model.q(st.features(i))
            cur = st.alloc[i]
            k = int(np.argmax(q))
            gain = q[k] - q[cur]
            if k == cur or gain <= 0:
                continue
            if st.needs_swap(i, k):
                j, adv_j = best_partner(model, st, i, k)
                if j is None or moved_once[j] or gain + adv_j <= 0:
                    continue
                V0 = violation(st, st.m) if shield else 0.0
                st.move(i, k); st.move(j, cur)
                if shield and not allowed(V0, violation(st, st.m)):
                    st.move(j, k); st.move(i, cur)
                    continue
                moved_once[[i, j]] = True
            elif st.can_move(i, k):
                V0 = violation(st, st.m) if shield else 0.0
                st.move(i, k)
                if shield and not allowed(V0, violation(st, st.m)):
                    st.move(i, cur)
                    continue
                moved_once[i] = True
            moved = True
        if not moved:
            break
    return st.alloc.copy()


# ------------------------------------------------------------------ agents
class PNDQN(Agent):
    name = "PN-DQN"
    learning = True

    def __init__(self, cfg, rng, hidden: int = 64):
        super().__init__(cfg, rng)
        self.model = MLPModel(AllocState.nf(cfg), hidden, cfg.nn_lr, rng)

    def model_bytes(self):
        return self.model.nbytes()

    def reshard(self, obs):
        c = self.cfg
        t0, p0 = time.perf_counter(), time.process_time()
        train_local(self.model, c, obs, c.epochs, self.rng, c.eps_start, c.eps_end)
        self.train_s, self.train_cpu_s = time.perf_counter() - t0, time.process_time() - p0
        t1 = time.perf_counter()
        a = greedy_allocate(self.model, c, obs)
        self.infer_s = time.perf_counter() - t1
        return a


class HDShard(Agent):
    """QHD agent. committee == 1: single learner.  committee > 1: FedHDC — each member
    trains locally for epochs/(committee*fed_rounds) epochs from the global model and
    the hypervector updates are aggregated (mean or robust)."""
    learning = True

    def __init__(self, cfg, rng, committee: int | None = None):
        super().__init__(cfg, rng)
        self.m = cfg.committee if committee is None else committee
        self.name = "HD-Shard" if self.m == 1 else f"HD-Shard-Fed{self.m}-{cfg.aggregator}"
        # same seed for P,b across members: derived from a shared seed (prev block hash in practice)
        self.model = QHDModel(AllocState.nf(cfg), cfg.hd_dim, cfg.hd_lr, np.random.default_rng(cfg.seed + 12345), cfg.hd_bw)
        self.agg_log = []

    def model_bytes(self):
        return self.model.nbytes()

    def reshard(self, obs):
        c = self.cfg
        t0, p0 = time.perf_counter(), time.process_time()
        if self.m == 1:
            train_local(self.model, c, obs, c.epochs, self.rng, c.eps_start, c.eps_end)
            self.train_s = time.perf_counter() - t0
            self.comm_bytes = 0
        else:
            from ..fed import fed_round
            ep = max(1, round(c.epochs / (self.m * c.fed_rounds)))
            wall = 0.0
            for r in range(c.fed_rounds):
                frac0 = r / c.fed_rounds
                eps0 = c.eps_start + (c.eps_end - c.eps_start) * frac0
                eps1 = c.eps_start + (c.eps_end - c.eps_start) * (r + 1) / c.fed_rounds
                w, info = fed_round(self.model, c, obs, ep, self.m, self.rng, eps0, eps1)
                wall += w
                self.agg_log.append(info)
            self.train_s = wall
            self.comm_bytes = c.fed_rounds * self.model.get().size * 4   # float32 parameters per member
        self.train_cpu_s = time.process_time() - p0
        t1 = time.perf_counter()
        a = greedy_allocate(self.model, c, obs)
        self.infer_s = time.perf_counter() - t1
        return a


class PNDQNFed(HDShard):
    """Ablation: the same committee protocol (FedAvg / robust aggregation, same attacks)
    with the PN-DQN MLP instead of hypervectors."""

    def __init__(self, cfg, rng, committee: int | None = None, hidden: int = 64):
        super().__init__(cfg, rng, committee)
        self.name = f"PN-DQN-Fed{self.m}-{cfg.aggregator}"
        self.model = MLPModel(AllocState.nf(cfg), hidden, cfg.nn_lr, np.random.default_rng(cfg.seed + 12345))


class QSearch(Agent):
    """Expert review v3 (isolating search vs learning): trains exactly like HD-Shard-Same / PN-DQN-Same
    (same objective xi+eta-psi, shield, inputs), but DEPLOYS with the hybrid's own search: start from
    the repaired allocation, the same top-K candidate swaps by CST gain, the same budget (2N swaps) and
    the same shield. The only difference to Trust-Safe-CST is how a swap is scored:
    learned Q advantage [Q(i->b)-Q(i stay)] + [Q(j->a)-Q(j stay)] instead of the computed objective."""
    learning = True

    def __init__(self, cfg, rng, kind: str = "hd", topk: int = 40):
        super().__init__(cfg, rng)
        self.topk = topk
        self.name = "HD-QSearch" if kind == "hd" else "MLP-QSearch"
        nf = AllocState.nf(cfg)
        self.model = (QHDModel(nf, cfg.hd_dim, cfg.hd_lr, np.random.default_rng(cfg.seed + 12345), cfg.hd_bw)
                      if kind == "hd" else MLPModel(nf, 64, cfg.nn_lr, rng))

    def model_bytes(self):
        return self.model.nbytes()

    def reshard(self, obs):
        c = self.cfg
        t0, p0 = time.perf_counter(), time.process_time()
        train_local(self.model, c, obs, c.epochs, self.rng, c.eps_start, c.eps_end)
        self.train_s, self.train_cpu_s = time.perf_counter() - t0, time.process_time() - p0
        t1 = time.perf_counter()
        st = start_state(c, obs)
        N, phi = c.N, obs.phi
        for _ in range(2 * N):
            al = st.alloc
            own = st.T[np.arange(N), al]
            Tij = st.T[:, al]
            gain = Tij - own[:, None] + Tij.T - own[None, :] - 2 * phi
            gain[al[:, None] == al[None, :]] = -np.inf
            gain = np.triu(gain, 1) + np.tril(np.full_like(gain, -np.inf))
            flat = np.argsort(gain, axis=None)[::-1][: self.topk]
            V0 = violation(st, st.m)
            best, pair = 0.0, None
            for f in flat:
                i, j = np.unravel_index(f, gain.shape)
                if not np.isfinite(gain[i, j]):
                    break
                a, b = int(al[i]), int(al[j])
                qi, qj = self.model.q(st.features(i)), self.model.q(st.features(j))
                score = (qi[b] - qi[a]) + (qj[a] - qj[b])
                if score <= best:
                    continue
                st.move(i, b); st.move(j, a)
                ok = allowed(V0, violation(st, st.m))
                st.move(i, a); st.move(j, b)
                if ok:
                    best, pair = score, (int(i), int(j), a, b)
            if pair is None:
                break
            i, j, a, b = pair
            st.move(i, b); st.move(j, a)
        self.infer_s = time.perf_counter() - t1
        return st.alloc.copy()
