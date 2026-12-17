"""Per-cycle diagnosis of the 100/8 failures (expert review, step 1).

For every cycle and every shard that ends above the BFT tolerance (true dishonest > f),
classify the cause:
  'detected'   : the shard already holds > f nodes the agent itself flags (G_used < rho_t)
                 -> the agent/reward accepted a known-risky shard (allocation problem)
  'undetected' : flagged count <= f, but unflagged attackers push it over
                 -> a trust-estimation problem (a shield on flagged nodes would NOT stop it)
Also logs: attackers flagged, rank separability of G_used, whether resharding was
triggered, and how many attackers sit in shards with their own spam partners.

Usage: python diagnose.py [agent ...]   (default: HD-Shard+TH Trust-based PN-DQN+TH)
"""
from __future__ import annotations

import json
import sys

import numpy as np

from hdshard.agents.base import Obs
from hdshard.config import Config
from hdshard.env import Network, evaluate, f_intra, random_balanced, risk_trigger, one_hot
from hdshard.sim import AGENTS


def diagnose(cfg: Config, agent_name: str):
    env_rng = np.random.default_rng(cfg.seed)
    agent_rng = np.random.default_rng(cfg.seed + 777)
    net = Network(cfg, env_rng)
    agent = AGENTS[agent_name](cfg, agent_rng)
    alloc = random_balanced(cfg.N, cfg.D, env_rng)
    G = np.ones(cfg.N)
    hist = []
    for _ in range(cfg.warmup_episodes):
        G = net.run_episode(alloc, G)
        hist.append(G)
    phi = net.gen_tx()
    use_th = agent_name.endswith("+TH")
    d = net.dishonest
    out = []
    for cyc in range(cfg.cycles):
        G = net.run_episode(alloc, G)
        hist = (hist + [G])[-max(cfg.trust_window, 1):]
        Gu = np.min(hist, axis=0) if use_th else G
        trig = cyc == 0 or risk_trigger(cfg, alloc, Gu, phi)
        new = agent.reshard(Obs(cfg, alloc, Gu, phi, d if "Fed" in agent_name else None)) if trig else alloc  # as in sim.py (v2)
        alloc = new
        net.drift()
        phi = net.gen_tx()
        m = evaluate(cfg, net, alloc, phi)
        flag = Gu < cfg.rho_t
        A = one_hot(alloc, cfg.D)
        sizes = A.sum(0)
        f = f_intra(sizes)
        true_k = A.T @ d
        flag_k = A.T @ flag
        over = true_k > f
        cause = []
        feasible0 = bool(flag.sum() <= f.sum())      # do the suspects fit at margin 0 at all?
        for k in np.flatnonzero(over):
            cause.append("detected" if flag_k[k] > f[k] else "undetected")
        # expert review v2: why does a shard exceed f AFTER the shield?
        #  detection : suspects within f, real attackers above  (trust missed attackers)
        #  capacity  : suspects above f and suspects exceed total capacity (infeasible w.r.t. the estimate)
        #  repair    : suspects above f although a feasible allocation existed (repair/search failure)
        cls = []
        for k in np.flatnonzero(over):
            if flag_k[k] <= f[k]:
                cls.append("detection")
            else:
                cls.append("repair" if feasible0 else "capacity")
        missed = d & ~flag
        missed_in_over = int(sum(missed[alloc == k].sum() for k in np.flatnonzero(over)))
        # rank separability: are all attackers below all honest nodes?
        sep = bool(Gu[d].max() < Gu[~d].min()) if d.any() else True
        out.append(dict(
            cycle=cyc, trig=bool(trig), throughput=m["throughput"], over=int(over.sum()),
            causes=cause, cls=cls, feasible0=feasible0, n_flag=int(flag.sum()), cap0=int(f.sum()),
            missed_in_over=missed_in_over, missed_G=[float(x) for x in Gu[missed]],
            excess=[int(true_k[k] - f[k]) for k in np.flatnonzero(over)],
            flagged_att=int((flag & d).sum()), false_flag=int((flag & ~d).sum()),
            rank_sep=sep, max_att_G=float(Gu[d].max()), min_hon_G=float(Gu[~d].min()),
            est_over=int((flag_k > f).sum()),          # what the agent's own reward sees
            margin_min=int((f - true_k).min()),
            true_k=true_k.astype(int).tolist(), flag_k=flag_k.astype(int).tolist(), f=f.astype(int).tolist(),
        ))
    return out


def main():
    agents = sys.argv[1:] or ["HD-Shard+TH", "Trust-based", "PN-DQN+TH"]
    res = {}
    for a in agents:
        for s in range(10):
            cfg = Config(N=100, D=8, h=20, cycles=12, seed=s)
            rows = diagnose(cfg, a)[1:]               # cycle 0 excluded, as in the paper tables
            res[(a, s)] = rows
            det = sum(r["causes"].count("detected") for r in rows)
            und = sum(r["causes"].count("undetected") for r in rows)
            print(f"{a:14s} seed {s}: thr {np.mean([r['throughput'] for r in rows]):.3f}  "
                  f"over-shards {sum(r['over'] for r in rows):3d} (detected {det:3d}, undetected {und:3d})  "
                  f"est_over {sum(r['est_over'] for r in rows):3d}  trig {sum(r['trig'] for r in rows):2d}/11  "
                  f"flagged {np.mean([r['flagged_att'] for r in rows]):.1f}/20  false {np.mean([r['false_flag'] for r in rows]):.1f}  "
                  f"rank_sep {np.mean([r['rank_sep'] for r in rows]):.2f}", flush=True)
    with open("results_v2/dev/diagnose_100x8.json", "w") as fh:
        json.dump({f"{a}|{s}": v for (a, s), v in res.items()}, fh)


def _one(args):
    a, s = args
    return a, s, diagnose(Config(N=100, D=8, h=20, cycles=12, seed=s), a)[1:]


def residual(agents, seeds, out="results_v2/dev/diagnose_residual_100x8.json"):
    """Expert review v2, priority 1: classify every over-limit shard that remains after the shield."""
    from multiprocessing import Pool
    with Pool(4) as p:
        res = p.map(_one, [(a, s) for a in agents for s in seeds])
    with open(out, "w") as fh:
        json.dump({f"{a}|{s}": v for a, s, v in res}, fh)
    for a in agents:
        rows = [r for (b, s, v) in res if b == a for r in v]
        cls = [c for r in rows for c in r["cls"]]
        n = len(rows)
        print(f"{a:20s} cycles {n}  over-limit shards {len(cls)}  "
              + "  ".join(f"{c} {cls.count(c)}" for c in ("detection", "repair", "capacity"))
              + f"  | infeasible cycles {sum(not r['feasible0'] for r in rows)}"
              + f"  | mean suspects {np.mean([r['n_flag'] for r in rows]):.1f} vs capacity {np.mean([r['cap0'] for r in rows]):.1f}"
              + f"  | false+ {np.mean([r['false_flag'] for r in rows]):.2f}  missed {20 - np.mean([r['flagged_att'] for r in rows]):.2f}"
              + f"  | excess sizes {sorted(set(e for r in rows for e in r['excess']))}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "residual":
        residual(["HD-Shard-Shield+TH", "HD-Shard-Full+TH", "PN-DQN-Full+TH", "Trust-Safe-CST+TH", "Trust-based"],
                 range(20))
    else:
        main()
