"""Run the Ethereum-traffic experiment (resumable; --deadline S stops cleanly, run again to continue).

   python3 revision/12_ethereum/run_eth.py pilot  [--deadline S]   # dev seeds 10-14, cases 3/6/9, RB/Hybrid/Random
   python3 revision/12_ethereum/run_eth.py batch2 [--deadline S]   # seeds 200-219, 8 methods, 9 cases  (1,440)
   python3 revision/12_ethereum/run_eth.py batch1 [--deadline S]   # seeds 100-119, 17 methods, 9 cases (3,060)
   python3 revision/12_ethereum/run_eth.py raw2   [--deadline S]   # sensitivity: raw counts, batch-2 seeds, heuristics
   python3 revision/12_ethereum/run_eth.py conn2  [--deadline S]   # sensitivity: connected address sample, batch 2

Run from the repository root (trace paths are relative). The synthetic side is NOT re-run: it is the stored v2 record
of the same case, seed and method (results_v2/raw), which run_reference.py shows the current code reproduces."""
import argparse, json, os
from common_eth import *                                       # noqa
from hdshard_v3.grid import run_grid

FIELDS = ["cycle", "episode", "phase_on", "spam_on", "triggered", "reward", "moved", "throughput", "cst_ratio",
          "corrupted", "corrupted_frac", "any_corrupted", "max_att_shard", "excess", "honest_in_over", "affected_tx",
          "size_gap", "susp", "missed", "false_pos", "decide_s", "train_s", "train_cpu_s", "infer_s", "log_m",
          "log_feasible", "log_repair_swaps", "phi_sha", "phi0_sha", "dish_sha", "alloc0_sha", "traffic_volume",
          "model_volume_B"]
SLOW = {"SmartChain-PPO+TH": 3, "HD-Shard-Full+TH": 2, "TbDd-PPO": 2, "TbDd-PPO+TH": 2, "PN-DQN-Full+TH": 1,
        "HydraChain-MAPPO+TH": 1}


def kw(case, seed, mode="calibrated", suf=""):
    c = CASES[case]
    cal = json.load(open(os.path.join(HERE, f"calibration{suf}.json")))["scale"]
    ex = dict(traffic_source="ethereum", trace_npz=f"revision/12_ethereum/traces/seed{seed}_N{c['N']}{suf}.npz",
              trace_scale=cal[f"{c['N']}/{c['D']}"], trace_mode=mode)
    return dict(c, cycles=CYCLES, seed=seed, extra=ex)


def jobs(which):
    if which == "pilot":
        S, M, C, mode = DEV_SEEDS, PILOT_METHODS, PILOT_CASES, "calibrated"
    elif which == "batch1":
        S, M, C, mode = BATCH1_SEEDS, BATCH1_METHODS, list(CASES), "calibrated"
    elif which == "batch2":
        S, M, C, mode = BATCH2_SEEDS, BATCH2_METHODS, list(CASES), "calibrated"
    elif which == "raw2":
        S, M, C, mode = BATCH2_SEEDS, [m for m in BATCH2_METHODS if m not in SLOW], list(CASES), "raw"
    elif which in ("conn2", "conn1", "connpilot", "bfs2", "bfs1", "bfspilot"):
        # connected samples: "conn" = peeling (earlier sensitivity), "bfs" = sampling spec section 3
        pre, b = which[:-5] if which.endswith("pilot") else which[:-1], which[-5:] if which.endswith("pilot") else which[-1]
        S, M = {"2": (BATCH2_SEEDS, BATCH2_METHODS), "1": (BATCH1_SEEDS, BATCH1_METHODS),
                "pilot": (DEV_SEEDS, PILOT_METHODS)}[b]
        C = PILOT_CASES if b == "pilot" else list(CASES)
        return sorted([(f"eth_{which}", kw(c, s, "calibrated", "_" + pre), m) for m in M for c in C for s in S],
                      key=lambda j: (SLOW.get(j[2], 0), j[1]["N"]))
    J = [(f"eth_{which}", kw(c, s, mode), m) for m in M for c in C for s in S]
    # cheap methods first, SmartChain at 200 nodes last (about 35 min per run)
    return sorted(J, key=lambda j: (SLOW.get(j[2], 0) + (2 if j[2] == "SmartChain-PPO+TH" and j[1]["N"] == 200 else 0),
                                    j[1]["N"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("which"); ap.add_argument("--deadline", type=float, default=0)
    ap.add_argument("--procs", type=int, default=None)
    a = ap.parse_args()
    os.chdir(ROOT)
    run_grid(os.path.join(HERE, f"eth_{a.which}.jsonl"), jobs(a.which), procs=a.procs, deadline=a.deadline, fields=FIELDS)
