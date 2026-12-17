"""Cycle loop: trust episode -> risk evaluator -> (agent reshards) -> evaluate on next cycle."""
from __future__ import annotations

import os
import pickle
import resource
import time

import numpy as np

from .agents.base import Obs
from .agents.heuristics import CommunityAgent, GreedyRAgent, RandomAgent, TrustAgent
from .agents.pernode import HDShard, PNDQN, PNDQNFed, QSearch
from .agents.tbdd import TbDdDQN, TbDdPPO
from .agents.smartchain import SmartChainPPO, SmartChainPPOR
from .agents.hydrachain import HydraChainMAPPO
from .agents.safety import ExactSafe, TrustMatch, TrustSafeCST
from .agents.priorwork import TBSDGA, TrustBalDE, SDE
from .config import Config
from .env import Network, RewardFn, evaluate, random_balanced, risk_trigger

def _x(cfg: Config, **kw) -> Config:
    """Copy of cfg with extra switches (the logged cfg stays the experiment's)."""
    return cfg.replace(extra={**cfg.extra, **kw})


BASE_AGENTS = {
    "Random": RandomAgent,
    "Trust-based": TrustAgent,
    "Community": CommunityAgent,
    "Greedy-R": GreedyRAgent,
    "TbDd-DQN": TbDdDQN,
    "TbDd-PPO": TbDdPPO,
    "PN-DQN": PNDQN,
    "HD-Shard": lambda c, r: HDShard(c, r, committee=1),
    "HD-Shard-Fed": lambda c, r: HDShard(c, r),
    "PN-DQN-Fed": lambda c, r: PNDQNFed(c, r),
    "SmartChain-PPO": SmartChainPPO,
    "SmartChain-PPO-R": SmartChainPPOR,
    "HydraChain-MAPPO": HydraChainMAPPO,
    "HydraChain-MAPPO-lr4": lambda c, r: HydraChainMAPPO(c, r, lr=1e-4),
    # expert review (Dec 2026): simple hybrid baselines
    "Trust-Match": TrustMatch,
    "TBSD-GA": TBSDGA,
    "TrustBal-DE": TrustBalDE,
    "SDE": SDE,
    "Trust-Safe-CST": TrustSafeCST,
    # expert-review ablations of the learning agent (cfg.extra switches)
    "HD-Shard-Rank": lambda c, r: HDShard(_x(c, rank_feat=True), r, committee=1),
    "HD-Shard-Soft": lambda c, r: HDShard(_x(c, reward="soft"), r, committee=1),
    "HD-Shard-Shield": lambda c, r: HDShard(_x(c, shield=True), r, committee=1),
    "HD-Shard-Full": lambda c, r: HDShard(_x(c, rank_feat=True, shield=True, reward="soft"), r, committee=1),
    "PN-DQN-Full": lambda c, r: PNDQN(_x(c, rank_feat=True, shield=True, reward="soft"), r),
    # expert review v2: same objective (xi + eta - psi), same shield, same inputs as Trust-Safe-CST
    "HD-Shard-Same": lambda c, r: HDShard(_x(c, rank_feat=True, shield=True, reward="etapsi"), r, committee=1),
    "PN-DQN-Same": lambda c, r: PNDQN(_x(c, rank_feat=True, shield=True, reward="etapsi"), r),
    "Trust-Safe-CST-Wide": lambda c, r: TrustSafeCST(c, r, topk=10**9, max_swaps_per_node=10),
    "Exact-Safe": ExactSafe,
    "Trust-Safe-CST-RF": lambda c, r: TrustSafeCST(c, r, rank_fill=True),
    # expert review v3: residual-risk balancing
    "HD-QSearch": lambda c, r: QSearch(_x(c, rank_feat=True, shield=True, reward="etapsi"), r, kind="hd"),
    "MLP-QSearch": lambda c, r: QSearch(_x(c, rank_feat=True, shield=True, reward="etapsi"), r, kind="mlp"),
    "Trust-Safe-CST-RB": lambda c, r: TrustSafeCST(c, r, risk="balance"),
    "Trust-Safe-CST-RC": lambda c, r: TrustSafeCST(c, r, risk="cap"),
}
# "<agent>+TH": same agent, but the committee feeds it a pessimistic trust built from
# the on-chain GTT history (min over the last cfg.trust_window episodes).  This is
# the on-off defence: a node that colluded in any recent episode stays high-risk.
AGENTS = dict(BASE_AGENTS)
AGENTS.update({k + "+TH": v for k, v in BASE_AGENTS.items()})


class Paused(Exception):
    """Raised by run() after it checkpointed itself because the next cycle would pass the deadline."""


def run(cfg: Config, agent_name: str, force_every_cycle: bool = False,
        ckpt: str | None = None, deadline: float = 0.0) -> dict:
    """Simulate cfg.cycles resharding cycles. The environment random stream depends
    only on cfg.seed: every agent faces the same nodes, dishonest set, initial allocation and
    (with separate traffic/voting streams, see Network) the same transaction matrices; trust
    differs between agents because voting depends on the allocation.

    ckpt/deadline: if given, the whole state (env, agent, RNGs) is pickled to `ckpt` before a
    cycle that would not finish before `deadline` (time.time()), and Paused is raised; the next
    call with the same ckpt resumes exactly where it stopped (results are identical)."""
    if ckpt and os.path.exists(ckpt):
        with open(ckpt, "rb") as fh:
            st = pickle.load(fh)
        return _loop(cfg, agent_name, force_every_cycle, ckpt, deadline, **st)
    if deadline and time.time() + 15 > deadline:
        raise Paused()
    env_rng = np.random.default_rng(cfg.seed)
    agent_rng = np.random.default_rng(cfg.seed + 777)
    net = Network(cfg, env_rng)
    agent = AGENTS[agent_name](cfg, agent_rng)
    alloc = random_balanced(cfg.N, cfg.D, env_rng)
    G = np.ones(cfg.N)
    hist = []
    use_th = agent_name.endswith("+TH")
    for _ in range(cfg.warmup_episodes):        # trust tables are built before the first resharding
        G = net.run_episode(alloc, G)
        hist.append(G)
    phi = net.gen_tx()
    return _loop(cfg, agent_name, force_every_cycle, ckpt, deadline, net=net, agent=agent, alloc=alloc,
                 G=G, hist=hist, phi=phi, rows=[], start=0, cyc_s=0.0)


def _loop(cfg, agent_name, force_every_cycle, ckpt, deadline, net, agent, alloc, G, hist, phi, rows, start, cyc_s):
    use_th = agent_name.endswith("+TH")
    t_call = time.time()
    for cyc in range(start, cfg.cycles):
        # stop before a cycle that would overrun; but if this call's whole window is shorter than one
        # cycle, run one anyway so that repeated calls always make progress
        need = 1.3 * cyc_s + 15
        if deadline and time.time() + need > deadline and (cyc > start or deadline - t_call >= need):
            if ckpt:
                tmp = ckpt + ".tmp"
                with open(tmp, "wb") as fh:
                    pickle.dump(dict(net=net, agent=agent, alloc=alloc, G=G, hist=hist, phi=phi, rows=rows,
                                     start=cyc, cyc_s=cyc_s), fh, protocol=pickle.HIGHEST_PROTOCOL)
                os.replace(tmp, ckpt)
            raise Paused()
        tc = time.time()
        G = net.run_episode(alloc, G)
        hist = (hist + [G])[-max(cfg.trust_window, 1):]
        G_used = np.min(hist, axis=0) if use_th else G
        if cfg.trust_noise > 0:                  # trust-estimation error (own stream: env/agents unchanged)
            nrng = np.random.default_rng([cfg.seed, 999, cyc])
            G_used = np.clip(G_used + cfg.trust_noise * nrng.standard_normal(G_used.size), 0.0, 1.0)
        trig = cyc == 0 or force_every_cycle or risk_trigger(cfg, alloc, G_used, phi)
        agent.train_s = agent.train_cpu_s = agent.infer_s = 0.0
        if trig:
            # ground truth reaches only the simulated committee attackers of the Fed agents (stage 3);
            # every allocation method sees alloc, observed trust and last-cycle traffic only
            new = agent.reshard(Obs(cfg, alloc, G_used, phi, net.dishonest if "Fed" in agent_name else None))
        else:
            new = alloc
        Rc = RewardFn(cfg, G_used, phi, alloc).components(new)
        moved = float(np.mean(new != alloc))
        alloc = new
        net.drift()
        phi = net.gen_tx()                       # next cycle's traffic: what the allocation must serve
        m = evaluate(cfg, net, alloc, phi)
        d = net.dishonest
        rows.append(dict(cycle=cyc, triggered=bool(trig), reward=float(Rc["R"]), moved=moved,
                         train_s=agent.train_s, train_cpu_s=agent.train_cpu_s, infer_s=agent.infer_s,
                         trust_honest=float(G[~d].mean()), trust_dishonest=float(G[d].mean()) if d.any() else float("nan"),
                         **m))
        cyc_s = max(cyc_s, time.time() - tc)
    if ckpt and os.path.exists(ckpt):
        os.remove(ckpt)
    return dict(agent=agent_name, cfg=cfg.to_json(), rows=rows, model_bytes=agent.model_bytes(),
                comm_bytes=agent.comm_bytes,
                maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
