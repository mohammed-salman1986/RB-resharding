"""v3 cycle loop. With no v3 switch set it reproduces hdshard.sim.run exactly (same rows; tested in
tests_v3/test_v3.py), and it adds per-cycle logging that the revision needs:

  episode, phase_on        voting episode run in this cycle and whether the dishonest nodes colluded in it
  spam_on                  whether the evaluated traffic contained the attackers' spam
  susp, missed, false_pos  committee suspects, missed attackers, honest suspects (whole network)
  shard_H/A/FP/FN/f        per-shard counts after resharding (with diag=True)
  repair_* / m             RB log of the cycle (when the agent keeps one)

v3 environment switches (cfg.extra, all default off = v2 behaviour):
  phase_offset : int   on-off phase shift; episode e colludes iff ((e + offset) // p) % 2 == 0.
                       offset = p starts the run in the quiet phase.
  spam_off     : bool  in a quiet episode the attackers also stop their spam traffic (v2: spam continues)
  trust_model  : "tbdd" (v2) | "beta"  second trust model (item 09), see Network3.run_episode
  init_sizes   : list[int]  initial shard sizes (item 05); default = random_balanced. The shuffle consumes the
                 same random draws as random_balanced, so the rest of the environment stream is unchanged.
  spam_valid   : bool  item 09: count attacker-attacker transactions as valid throughput (v2 discards them);
                       separates "ignored transactions" from "extra load"
  force_trigger: bool  reshard (and train) in every cycle (item 07); v2: only when the risk evaluator triggers
"""
from __future__ import annotations

import time

import numpy as np

from hdshard import sim as S
from hdshard.agents.base import Obs
from hdshard.config import Config
from hdshard.env import Network, RewardFn, evaluate, random_balanced, risk_trigger

from . import bounds


DIST_EDGES = [0.0, 0.5, 1.0, 2.0, 3.0]


class Network3(Network):
    def __init__(self, cfg: Config, rng: np.random.Generator):
        super().__init__(cfg, rng)
        self.offset = int(cfg.extra.get("phase_offset", 0))
        self.spam_off = bool(cfg.extra.get("spam_off", False))
        self.trust_model = cfg.extra.get("trust_model", "tbdd")
        self.last_on = self.colluding()
        if self.trust_model == "beta":
            self.alpha_b = np.ones(cfg.N)
            self.beta_b = np.ones(cfg.N)

    def colluding(self) -> bool:
        p = self.cfg.onoff_period
        return not (p > 0 and ((self.episode + self.offset) // p) % 2 == 1)

    def run_episode(self, alloc, G_prev):
        self.last_on = self.colluding()
        if self.trust_model == "tbdd":
            return super().run_episode(alloc, G_prev)
        return self._beta_episode(alloc, G_prev)

    def _beta_episode(self, alloc, G_prev):
        """Second trust model (item 09): Beta reputation (Josang & Ismail 2002) over block outcomes.
        Each leader proposes `rounds` blocks; a block is accepted when more than 2/3 of the shard's
        arriving votes are valid. Same voting/collusion process as TbDd (eq. 2-6), but the score of a
        node is the forgetting-weighted Beta mean of (accepted, rejected) blocks it led plus the
        agreement of its votes with the final outcome. Output is mapped by the same robust z-score
        as v2 so that rho_t keeps its meaning."""
        c, rng = self.cfg, self.vote_rng
        attack_on = self.last_on
        good = np.zeros(c.N)
        bad_cnt = np.zeros(c.N)
        for x in range(c.D):
            S_ = np.flatnonzero(alloc == x)
            n = S_.size
            if n < 2:
                continue
            bad = self.dishonest[S_]
            collude = attack_on and bad.mean() >= c.tau
            for _ in range(c.rounds):
                for j in range(n):
                    U = 1.0
                    if collude and bad[j] and rng.random() < c.p_bad_block:
                        U = 0.0
                    arrive = rng.random(n) >= c.F
                    p_hon = np.clip(c.w_G * G_prev[S_[j]] + c.w_U * U, 0, 1)
                    if collude:
                        p = np.where(bad, 1.0 if bad[j] else 1.0 - c.kappa, p_hon)
                    else:
                        p = np.full(n, p_hon)
                    valid = (rng.random(n) < p) & arrive
                    valid[j] = arrive[j] = True
                    # leader: outcome of its block judged by block validity U (what honest replicas verify)
                    if U > 0:
                        good[S_[j]] += 1
                    else:
                        bad_cnt[S_[j]] += 1
                    # voters: a vote agreeing with the verified validity counts as good behaviour
                    agree = (valid == (U > 0)) & arrive
                    agree[j] = False
                    good[S_[agree]] += 0.5
                    bad_cnt[S_[arrive & ~agree & (np.arange(n) != j)]] += 0.5
        lam = 0.7                                   # forgetting factor of the Beta reputation
        self.alpha_b = lam * self.alpha_b + good
        self.beta_b = lam * self.beta_b + bad_cnt
        raw = self.alpha_b / (self.alpha_b + self.beta_b)
        from hdshard.env import robust_trust
        Gn = robust_trust(raw)
        self.episode += 1
        return c.trust_ema * G_prev + (1 - c.trust_ema) * Gn

    def gen_tx(self):
        if not (self.spam_off and not self.last_on):
            return super().gen_tx()
        saved = self.cfg.tx_spam_mean
        self.cfg.tx_spam_mean = 0.0
        try:
            return super().gen_tx()                  # same number of random draws as with spam
        finally:
            self.cfg.tx_spam_mean = saved


def _evaluate_spam_valid(cfg, net, alloc, phi):
    """hdshard.env.evaluate with attacker-attacker transactions counted as valid (only the throughput fields
    change; corruption is still judged on the true attackers)."""
    m = evaluate(cfg, net, alloc, phi)
    # committed throughput with the true over-limit shards but no spam filtering
    from hdshard.env import f_intra, one_hot
    A = one_hot(alloc, cfg.D)
    sizes = A.sum(0)
    corrupted = (A.T @ net.dishonest) > f_intra(sizes)
    M_all = A.T @ phi @ A
    intra_all = np.diag(M_all) / 2.0
    cross_all = M_all.sum(1) - np.diag(M_all)
    work = intra_all + cfg.cst_cost * cross_all
    ok = ~corrupted
    off = M_all.copy(); np.fill_diagonal(off, 0)
    committed = (np.diag(M_all)[ok] / 2.0).sum() + off[np.ix_(ok, ok)].sum() / 2.0
    total = phi.sum() / 2.0
    makespan = work.max() / (total / cfg.D)
    m["throughput"] = float(committed / max(makespan, 1e-9) / total)
    return m


def agent_factory(name):
    from . import baselines, variants
    if name in variants.AGENTS3:
        return variants.AGENTS3[name]
    if name in baselines.AGENTS_B:
        return baselines.AGENTS_B[name]
    return S.AGENTS[name]


class TrustMemory:
    """Branch rb-adaptive-memory (V15 action plan, section 3). Long trust memory with a decaying count of
    suspicion onsets. Works on S, the trust score RB already uses (after the 6-episode minimum and noise), and
    uses no ground truth and no attack timing. Off unless cfg.extra["trust_memory"] is set.
      first reading:  L = S, R = 0, B = (S < thr)            (no onset counted)
      later:          E = 1 if B goes 0 -> 1 (B computed from the ORIGINAL S), else 0
                      L = lam*L + (1-lam)*S ; R = lam*R + E
                      alpha = a_max*min(1, R/r_sat)   (mode "adaptive")   or   alpha = a_fixed   (mode "fixed")
                      G_eff = S - alpha*max(0, S - L)     (never above S, never below 0)"""

    def __init__(self, spec, thr):
        self.mode = spec.get("mode", "adaptive")
        assert self.mode in ("adaptive", "fixed")
        self.lam = float(spec.get("lam", 0.95)); self.thr = float(spec.get("thr", thr))
        self.a_max = float(spec.get("a_max", 0.5)); self.r_sat = float(spec.get("r_sat", 2.0))
        self.a_fixed = float(spec.get("a_fixed", 0.5))
        self.L = self.R = self.B = None

    def step(self, S):
        S = np.asarray(S, float)
        B = S < self.thr
        if self.L is None:
            self.L, self.R, self.B = S.copy(), np.zeros_like(S), B
        else:
            E = (B & ~self.B).astype(float)
            self.L = self.lam * self.L + (1 - self.lam) * S
            self.R = self.lam * self.R + E
            self.B = B
        alpha = self.a_max * np.minimum(1.0, self.R / self.r_sat) if self.mode == "adaptive" else np.full_like(S, self.a_fixed)
        G = S - alpha * np.maximum(0.0, S - self.L)
        return np.clip(G, 0.0, S), alpha


def run(cfg: Config, agent_name: str, diag: bool = False, force_every_cycle: bool = False) -> dict:
    """Same order of operations and random streams as hdshard.sim.run/_loop (v2)."""
    env_rng = np.random.default_rng(cfg.seed)
    agent_rng = np.random.default_rng(cfg.seed + 777)
    net = Network3(cfg, env_rng)
    agent = agent_factory(agent_name)(cfg, agent_rng)
    sizes0 = cfg.extra.get("init_sizes")
    if sizes0:
        assert len(sizes0) == cfg.D and sum(sizes0) == cfg.N
        alloc = np.repeat(np.arange(cfg.D), sizes0)
        env_rng.shuffle(alloc)
    else:
        alloc = random_balanced(cfg.N, cfg.D, env_rng)
    force_every_cycle = force_every_cycle or bool(cfg.extra.get("force_trigger", False))
    G = np.ones(cfg.N)
    hist = []
    for _ in range(cfg.warmup_episodes):
        G = net.run_episode(alloc, G)
        hist.append(G)
    phi = net.gen_tx()
    spam_now = not (net.spam_off and not net.last_on)
    use_th = agent_name.endswith("+TH")
    mem_spec = cfg.extra.get("trust_memory")
    mem = TrustMemory(mem_spec, cfg.rho_t) if mem_spec else None
    spell = np.zeros(cfg.N, dtype=int)          # current false-suspicion spell length per node (logging only)
    rows = []
    for cyc in range(cfg.cycles):
        ep = net.episode
        G = net.run_episode(alloc, G)
        phase_on = net.last_on
        hist = (hist + [G])[-max(cfg.trust_window, 1):]
        G_used = np.min(hist, axis=0) if use_th else G
        if cfg.trust_noise > 0:
            nrng = np.random.default_rng([cfg.seed, 999, cyc])
            G_used = np.clip(G_used + cfg.trust_noise * nrng.standard_normal(G_used.size), 0.0, 1.0)
        if mem is not None:
            S_orig = G_used
            G_used, mem_alpha = mem.step(S_orig)
        trig = cyc == 0 or force_every_cycle or risk_trigger(cfg, alloc, G_used, phi)
        agent.train_s = agent.train_cpu_s = agent.infer_s = 0.0
        nlog = len(getattr(agent, "log", []))
        t0 = time.perf_counter()
        if trig:
            new = agent.reshard(Obs(cfg, alloc, G_used, phi, net.dishonest if "Fed" in agent_name else None))
        else:
            new = alloc
        decide_s = time.perf_counter() - t0
        Rc = RewardFn(cfg, G_used, phi, alloc).components(new)
        moved = float(np.mean(new != alloc))
        prev = alloc
        alloc = new
        net.drift()
        phi = net.gen_tx()
        spam_now = not (net.spam_off and not net.last_on)
        m = evaluate(cfg, net, alloc, phi) if not cfg.extra.get("spam_valid") else _evaluate_spam_valid(cfg, net, alloc, phi)
        d = net.dishonest
        s = G_used < cfg.rho_t
        row = dict(cycle=cyc, triggered=bool(trig), reward=float(Rc["R"]), moved=moved,
                   train_s=agent.train_s, train_cpu_s=agent.train_cpu_s, infer_s=agent.infer_s,
                   trust_honest=float(G[~d].mean()), trust_dishonest=float(G[d].mean()) if d.any() else float("nan"),
                   **m)
        row.update(episode=int(ep), phase_on=bool(phase_on), spam_on=bool(spam_now),
                   susp=int(s.sum()), missed=int((d & ~s).sum()), false_pos=int((s & ~d).sum()),
                   decide_s=decide_s)
        if mem is not None:
            s0 = S_orig < cfg.rho_t
            row.update(mem_alpha_mean=float(mem_alpha.mean()), mem_extra_susp=int((s & ~s0).sum()),
                       susp_S=int(s0.sum()), false_pos_S=int((s0 & ~d).sum()), missed_S=int((d & ~s0).sum()))
        # honest false-suspicion spells (logging only; ground truth never reaches the agent)
        ended = (~s) & (spell > 0) & (~d)
        row.update(hon_spell_end_n=int(ended.sum()), hon_spell_end_sum=int(spell[ended].sum()))
        spell = np.where(s & ~d, spell + 1, 0)
        if cyc == cfg.cycles - 1:
            row.update(hon_spell_open_n=int((spell > 0).sum()), hon_spell_open_sum=int(spell.sum()))
        log = getattr(agent, "log", [])
        if trig and len(log) > nlog and isinstance(log[-1], dict):
            row.update({f"log_{k}": (float(v) if isinstance(v, (bool, np.bool_, int, float, np.integer, np.floating)) else v)
                        for k, v in log[-1].items()})
        if diag:
            sc = bounds.shard_counts(alloc, s, d, cfg.D)
            sp = bounds.shard_counts(prev, s, d, cfg.D)
            row.update({f"shard_{k}": v.tolist() for k, v in sc.items()},
                       prev_H=sp["H"].tolist())
            # item 03: attackers among non-suspects by distance above the threshold, in units of the robust
            # spread s used by the RB weights (bins [0,.5),[.5,1),[1,2),[2,3),[3,inf))
            ok = ~s
            if ok.any():
                g = G_used[ok]
                sp_ = 1.4826 * np.median(np.abs(g - np.median(g))) + 1e-3
                z = (g - cfg.rho_t) / sp_
                b = np.digitize(z, DIST_EDGES)
                row["dist_n"] = np.bincount(b, minlength=len(DIST_EDGES) + 1)[1:].tolist()
                row["dist_att"] = np.bincount(b[d[ok]], minlength=len(DIST_EDGES) + 1)[1:].tolist()
        rows.append(row)
    return dict(agent=agent_name, cfg=cfg.to_json(), rows=rows)
