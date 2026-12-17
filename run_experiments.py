"""Run all experiment stages; one JSON line per (stage, config, agent, seed).

    python run_experiments.py --stage all --procs 4
    python run_experiments.py --stage timing --procs 1      # e.g. on a Raspberry Pi

Each run executes in its own process (maxtasksperchild=1) so the peak RSS we
record belongs to that run only.  Results go to results/<stage>.jsonl and are
appended, so an interrupted sweep can be resumed (finished jobs are skipped).
"""
from __future__ import annotations

import argparse
import json
import os

# one BLAS thread per run: fair timing between agents and comparable to a single-core edge device
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import platform
import time
import traceback
from multiprocessing import Pool

from hdshard.config import Config
from hdshard.sim import Paused, run
from hdshard.version import CODE_VERSION, version_of

# raw records of the current code version; v1 records live in results_v1/ and are never mixed in
OUT = os.environ.get("HDSHARD_RAW", os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_v2", "raw"))

BASELINES = ["Random", "Trust-based", "Community", "Greedy-R"]
LEARNERS = ["TbDd-PPO", "PN-DQN", "HD-Shard", "HD-Shard-Fed"]
# newer DRL sharding baselines (re-implemented, adapted): SmartChain (IEEE TSC 2024), HydraChain (IEEE IoT-J 2025)
NEWBASE = ["SmartChain-PPO", "SmartChain-PPO-R", "HydraChain-MAPPO"]
# SmartChain-PPO-R (paper reward) ties SmartChain-PPO at N=16 and costs ~33 min/run at N=200: not run when scaling
NEWBASE_SCALE = ["SmartChain-PPO", "HydraChain-MAPPO"]
SEEDS = 10                      # independent runs per configuration (paired across agents by seed)
TBDD_TABLE3 = [(10, 2), (12, 2), (14, 2), (15, 3), (16, 3), (18, 3), (20, 4)]   # (N, h)


def jobs_for(stage: str):
    J = []
    if stage == "stage1":                       # TbDd main setting, Figs. 5/10
        for s in range(SEEDS):
            for a in BASELINES + LEARNERS + NEWBASE + ["TbDd-DQN"]:
                J.append((stage, dict(N=16, D=2, h=4, cycles=20, seed=s), a, False))
    if stage == "stage1_h":                     # dishonest-node sweep (TbDd Fig. 10a)
        for h in range(6):
            for s in range(SEEDS):
                for a in BASELINES + ["TbDd-PPO", "PN-DQN", "HD-Shard", "SmartChain-PPO", "HydraChain-MAPPO"]:
                    J.append((stage, dict(N=16, D=2, h=h, cycles=20, seed=s), a, False))
    if stage == "timing":                       # TbDd Table 3: training time per cycle
        for N, h in TBDD_TABLE3:
            for a in ["TbDd-DQN", "TbDd-PPO", "PN-DQN", "HD-Shard", "HD-Shard-Fed"] + NEWBASE:
                J.append((stage, dict(N=N, D=2, h=h, cycles=2, seed=0), a, True))
    if stage == "stage2":                       # scaling beyond TbDd
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            for s in range(SEEDS):
                for a in BASELINES + LEARNERS + NEWBASE_SCALE + ["TbDd-DQN"]:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage == "stage3":                       # poisoning inside the committee
        for agg in ["mean", "robust"]:
            for att in ["signflip", "noise", "collude"]:
                for b in range(4):
                    for s in range(SEEDS):
                        J.append((stage, dict(N=100, D=4, h=20, cycles=8, seed=s, committee=10,
                                              aggregator=agg, attack=att, malicious_members=b),
                                  "HD-Shard-Fed", False))
    if stage == "stage3_onoff":                 # on-off attack on the trust tables
        for p in [0, 1, 2, 3]:
            for s in range(SEEDS):
                for a in ["Random", "Trust-based", "TbDd-PPO", "PN-DQN", "HD-Shard",
                          "TbDd-PPO+TH", "PN-DQN+TH", "HD-Shard+TH",
                          "SmartChain-PPO", "SmartChain-PPO+TH", "HydraChain-MAPPO", "HydraChain-MAPPO+TH"]:
                    J.append((stage, dict(N=100, D=4, h=20, cycles=12, seed=s, onoff_period=p), a, False))
    if stage == "stage2_th":                    # D=8 configs again, with the trust-history defence
        for N, D, h in [(100, 8, 20), (200, 8, 40)]:
            for s in range(SEEDS):
                for a in ["Random", "Trust-based", "PN-DQN+TH", "HD-Shard", "HD-Shard+TH"]:
                    J.append((stage, dict(N=N, D=D, h=h, cycles=12, seed=s), a, False))
    if stage == "stage3_fedmlp":                # same committee attacks, MLP instead of hypervectors
        for agg in ["mean", "robust"]:
            for att, bs in [("signflip", [0, 3]), ("collude", [3])]:
                for b in bs:
                    for s in range(SEEDS):
                        J.append((stage, dict(N=100, D=4, h=20, cycles=8, seed=s, committee=10,
                                              aggregator=agg, attack=att, malicious_members=b),
                                  "PN-DQN-Fed", False))
    if stage == "stage4_hybrid":                # expert review: simple non-learning hybrid baselines
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            for s in range(SEEDS):
                for a in ["Random", "Trust-based", "Trust-Match", "Trust-Safe-CST", "Trust-Safe-CST+TH"]:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage in ("stage4_ablation", "stage4_newseeds"):   # expert review: what each change contributes
        seeds = range(SEEDS) if stage == "stage4_ablation" else range(10, 10 + SEEDS)
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            for s in seeds:
                for a in ["Random", "Trust-based", "Trust-Safe-CST+TH", "HD-Shard+TH", "PN-DQN+TH",
                          "HD-Shard-Rank+TH", "HD-Shard-Soft+TH", "HD-Shard-Shield+TH",
                          "HD-Shard-Full+TH", "PN-DQN-Full+TH"]:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage == "stage5_same":                  # expert review v2 (3): same objective, shield and inputs
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            for s in range(10, 10 + SEEDS):
                for a in ["Random", "Trust-Safe-CST+TH", "HD-Shard-Same+TH", "PN-DQN-Same+TH"]:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage == "stage5_sens":                  # expert review v2 (5): attacker ratio, trust error, attack length
        settings = [dict(h=10), dict(h=20), dict(h=30), dict(h=20, trust_noise=0.05), dict(h=20, trust_noise=0.10),
                    dict(h=20, onoff_period=2), dict(h=20, onoff_period=8)]
        for st_kw in settings:
            for s in range(10, 10 + SEEDS):
                for a in ["Random", "Trust-based", "Trust-Safe-CST+TH", "HD-Shard-Full+TH", "PN-DQN-Full+TH"]:
                    J.append((stage, dict(N=100, D=8, cycles=12, seed=s, **st_kw), a, False))
    if stage in ("stage6_risk", "stage6_final"):  # expert review v3: residual-risk balancing (dev / final seeds)
        seeds = range(10, 10 + SEEDS) if stage == "stage6_risk" else range(100, 120)
        settings = [dict(h=20), dict(h=20, trust_noise=0.05), dict(h=20, trust_noise=0.10),
                    dict(h=20, onoff_period=2), dict(h=20, onoff_period=8), dict(h=30)]
        agents = ["Random", "Trust-based", "Trust-Safe-CST+TH", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST-RC+TH"]
        if stage == "stage6_final":             # frozen design; learned variants included for the paper's comparison
            agents = agents + ["HD-Shard-Full+TH", "PN-DQN-Full+TH"]
        for st_kw in settings:
            for s in seeds:
                for a in agents:
                    J.append((stage, dict(N=100, D=8, cycles=12, seed=s, **st_kw), a, False))
        for N, D in [(50, 4), (100, 4), (200, 8)]:
            for s in seeds:
                for a in agents:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage == "stage7_prior":                 # originality check: closest prior work, final seeds 100-119
        seeds = range(100, 120)
        settings = [dict(h=20), dict(h=20, trust_noise=0.05), dict(h=20, trust_noise=0.10),
                    dict(h=20, onoff_period=2), dict(h=20, onoff_period=8), dict(h=30)]
        agents = ["TBSD-GA", "TrustBal-DE", "TBSD-GA+TH", "TrustBal-DE+TH"]
        for st_kw in settings:
            for s in seeds:
                for a in agents:
                    J.append((stage, dict(N=100, D=8, cycles=12, seed=s, **st_kw), a, False))
        for N, D in [(50, 4), (100, 4), (200, 8)]:
            for s in seeds:
                for a in agents:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage == "stage8_sde":                   # expert review of unified doc (1): faithful SDE (TNSM 2023), final seeds
        seeds = range(100, 120)
        settings = [dict(h=20), dict(h=20, trust_noise=0.05), dict(h=20, trust_noise=0.10),
                    dict(h=20, onoff_period=2), dict(h=20, onoff_period=8), dict(h=30)]
        for st_kw in settings:
            for s in seeds:
                for a in ["SDE", "SDE+TH"]:
                    J.append((stage, dict(N=100, D=8, cycles=12, seed=s, **st_kw), a, False))
        for N, D in [(50, 4), (100, 4), (200, 8)]:
            for s in seeds:
                for a in ["SDE", "SDE+TH"]:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage == "stage8_budget":                # expert review of unified doc (2): DRL training budget x1/x3/x10, seeds 100-104
        agents = ["TbDd-PPO+TH", "HydraChain-MAPPO+TH", "HD-Shard-Full+TH", "PN-DQN-Full+TH", "SmartChain-PPO+TH"]
        for a in agents:                        # cheap agents first, SmartChain x10 (~30-50 min/run) last
            for ep in (30, 90, 300):
                for N, D in [(100, 4), (100, 8)]:
                    for s in range(100, 105):
                        J.append((stage, dict(N=N, D=D, h=20, cycles=12, seed=s, epochs=ep), a, False))
    if stage == "stage7_drl":                   # published DRL baselines on the final seeds 100-119
        seeds = range(100, 120)
        settings = [dict(h=20), dict(h=20, trust_noise=0.05), dict(h=20, trust_noise=0.10),
                    dict(h=20, onoff_period=2), dict(h=20, onoff_period=8), dict(h=30)]
        cheap = ["TbDd-PPO", "TbDd-PPO+TH", "HydraChain-MAPPO+TH"]
        for N, D in [(50, 4), (100, 4), (200, 8)]:
            for s in seeds:
                for a in cheap + (["SmartChain-PPO+TH"] if N < 200 else []):   # SmartChain at 200/8: ~35 min/run
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
        for st_kw in settings:
            for s in seeds:
                for a in cheap + ["SmartChain-PPO+TH"]:
                    J.append((stage, dict(N=100, D=8, cycles=12, seed=s, **st_kw), a, False))
    if stage == "stage7_smart200":              # SmartChain-PPO+TH at 200/8 on the final seeds (~35 min/run; Mohammed asked)
        for s in range(100, 120):
            J.append((stage, dict(N=200, D=8, h=40, cycles=12, seed=s), "SmartChain-PPO+TH", False))
    if stage == "stage6_qsearch":               # expert review v3 (3): same swap set and budget, exact J vs learned Q
        for N, D in [(50, 4), (100, 4), (100, 8), (200, 8)]:
            for s in range(10, 10 + SEEDS):
                for a in ["Random", "Trust-Safe-CST+TH", "HD-QSearch+TH", "MLP-QSearch+TH"]:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
    if stage == "stage6_damage":                # expert review v3 (4): damage measures at 20% and 30% attackers
        for h in (20, 30):
            for s in range(10, 10 + SEEDS):
                for a in ["Random", "Trust-based", "Trust-Safe-CST+TH", "Trust-Safe-CST-RB+TH",
                          "Trust-Safe-CST-RC+TH", "HD-Shard-Full+TH"]:
                    J.append((stage, dict(N=100, D=8, h=h, cycles=12, seed=s), a, False))
    if stage == "stage9_confirm":               # modification spec step 7: independent confirmation, fresh seeds 200-219,
        seeds = range(200, 220)                 # frozen code/parameters (plan: results_v2/confirm_plan.md); reported separately
        agents = ["Random", "Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "Trust-based", "TBSD-GA+TH", "SDE+TH",
                  "HD-Shard-Full+TH", "PN-DQN-Full+TH"]
        settings = [dict(h=20), dict(h=20, trust_noise=0.05), dict(h=20, trust_noise=0.10),
                    dict(h=20, onoff_period=2), dict(h=20, onoff_period=8), dict(h=30)]
        for N, D in [(50, 4), (100, 4), (200, 8)]:
            for s in seeds:
                for a in agents:
                    J.append((stage, dict(N=N, D=D, h=N // 5, cycles=12, seed=s), a, False))
        for st_kw in settings:
            for s in seeds:
                for a in agents:
                    J.append((stage, dict(N=100, D=8, cycles=12, seed=s, **st_kw), a, False))
    if stage == "sens_dim":                     # hypervector dimension
        for d in [512, 1024, 2048, 4096, 10000]:
            for s in range(SEEDS):
                J.append((stage, dict(N=100, D=4, h=20, cycles=10, seed=s, hd_dim=d), "HD-Shard", False))
    return J


def key(stage, kw, agent, version=CODE_VERSION):
    """Run identity. The code version is part of the key, so records of different versions can never
    be taken for the same run (resume, de-duplication, reproduction)."""
    return f"{version}|{stage}|{agent}|{json.dumps(kw, sort_keys=True)}"


def work(job):
    stage, kw, agent, force, deadline = job
    t = time.time()
    ck = None
    if deadline:
        import hashlib
        os.makedirs(CKPT, exist_ok=True)
        ck = os.path.join(CKPT, hashlib.md5(key(stage, kw, agent).encode()).hexdigest() + ".pkl")
    try:
        res = run(Config(**kw), agent, force_every_cycle=force, ckpt=ck, deadline=deadline)
        res["status"] = "ok"
    except Paused:
        res = dict(agent=agent, cfg=Config(**kw).to_json(), rows=[], status="paused")
    except MemoryError as e:                    # TbDd-DQN beyond its action-space limit
        res = dict(agent=agent, cfg=Config(**kw).to_json(), rows=[], status=f"infeasible: {e}")
    except Exception:
        res = dict(agent=agent, cfg=Config(**kw).to_json(), rows=[], status="error: " + traceback.format_exc())
    res.update(stage=stage, kw=kw, key=key(stage, kw, agent), code_version=version_of(Config(**kw)), wall_s=time.time() - t,
               host=platform.node(), machine=platform.machine())
    return res


DEADLINE = 0.0                  # absolute time.time(); 0 = none (see --deadline)
CKPT = os.environ.get("HDSHARD_CKPT", "/tmp/hdshard_ckpt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all")
    ap.add_argument("--procs", type=int, default=os.cpu_count())
    ap.add_argument("--deadline", type=float, default=0,
                    help="seconds; a run checkpoints itself (cycle granularity) and pauses before it would overrun; "
                         "calling again resumes it")
    args = ap.parse_args()
    global DEADLINE
    DEADLINE = time.time() + args.deadline if args.deadline else 0.0
    stages = (["timing", "stage1", "stage1_h", "stage2", "stage3", "stage3_onoff", "sens_dim", "stage2_th", "stage3_fedmlp"]
              if args.stage == "all" else args.stage.split(","))
    os.makedirs(OUT, exist_ok=True)
    for st in stages:
        path = os.path.join(OUT, f"{st}.jsonl")
        done = set()
        if os.path.exists(path):
            with open(path) as f:
                done = {json.loads(l)["key"] for l in f if l.strip()}
        J = [j for j in jobs_for(st) if key(j[0], j[1], j[2]) not in done]
        # longest first: big N and TbDd-DQN
        J.sort(key=lambda j: (-(j[1]["N"] * (40 if j[2] == "TbDd-DQN" else 1)), j[2]))
        print(f"[{st}] {len(J)} jobs ({len(done)} already done)", flush=True)
        with Pool(args.procs, maxtasksperchild=1) as pool:
            for i, res in enumerate(pool.imap_unordered(work, [j + (DEADLINE,) for j in J]), 1):
                if res["status"] == "paused":           # checkpointed; resumes on the next call
                    print(f"  [{st}] {i}/{len(J)} {res['agent']} {res['kw']} paused", flush=True)
                    continue
                with open(path, "a") as f:              # close after every record: the results folder is a
                    f.write(json.dumps(res) + "\n")     # network mount and a killed process loses unclosed writes
                    f.flush()
                    os.fsync(f.fileno())
                print(f"  [{st}] {i}/{len(J)} {res['agent']} {res['kw']} {res['status'][:60]} {res['wall_s']:.0f}s",
                      flush=True)


if __name__ == "__main__":
    main()
