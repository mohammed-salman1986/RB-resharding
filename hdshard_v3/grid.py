"""Generic resumable runner for the revision experiments.

run_grid(path, jobs) runs every job (tag, cfg kwargs incl. extra, agent) not yet stored in `path` (JSONL) with a
process pool and appends one record per run:
  {key, tag, agent, kw, seed, v3_version, v3_code_sha256, wall_s, status, rows:[per-cycle fields]}
Failed runs are stored with status "error: ..." and are never silently dropped (see failures()).
A deadline (seconds) stops submitting new jobs so that a cloud session can end cleanly; calling again resumes."""
from __future__ import annotations

import json
import os
import time
import traceback
from multiprocessing import Pool

from hdshard.config import Config

from . import sim3
from .version import V3_VERSION, v3_code_sha256

FIELDS = ["cycle", "episode", "phase_on", "spam_on", "triggered", "corrupted", "throughput", "moved", "cst_ratio",
          "max_att_shard", "excess", "honest_in_over", "affected_tx", "size_gap", "susp", "missed", "false_pos",
          "decide_s", "train_s", "train_cpu_s", "infer_s", "log_m", "log_repair_swaps", "log_feasible",
          "log_risk_swaps", "log_cst_swaps", "log_cap_conflict", "log_moved_after_repair", "log_mig_limit"]


def key(tag, kw, agent):
    return f"{V3_VERSION}|{tag}|{agent}|{json.dumps(kw, sort_keys=True)}"


def _one(job):
    tag, kw, agent, diag, fields = job
    t = time.time()
    rec = dict(key=key(tag, kw, agent), tag=tag, agent=agent, kw=kw, seed=kw.get("seed"), v3_version=V3_VERSION)
    try:
        res = sim3.run(Config(**kw), agent, diag=diag)
        keep = fields + ([k for k in res["rows"][0] if k.startswith("shard_") or k in ("prev_H", "dist_n", "dist_att")] if diag else [])
        rec["rows"] = [{k: r[k] for k in keep if k in r} for r in res["rows"]]
        rec["status"] = "ok"
    except Exception:
        rec["rows"] = []
        rec["status"] = "error: " + traceback.format_exc()
    rec["wall_s"] = time.time() - t
    import resource
    rec["maxrss_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024   # per worker process (cumulative)
    return rec


def load(path):
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def failures(path):
    return [r for r in load(path) if r["status"] != "ok"]


def run_grid(path, jobs, procs=None, deadline=0.0, diag=False, fields=FIELDS, fresh=False):
    """fresh=True: one process per run (maxtasksperchild=1), so maxrss_mb is the run's own peak memory."""
    done = {r["key"] for r in load(path) if r["status"] == "ok"}
    todo = [(t, kw, a, diag, fields) for t, kw, a in jobs if key(t, kw, a) not in done]
    sha = v3_code_sha256()
    t_end = time.time() + deadline if deadline else 0
    print(f"{path}: {len(jobs)} jobs, {len(jobs) - len(todo)} done, {len(todo)} to run", flush=True)
    if not todo:
        return
    with Pool(procs or os.cpu_count(), maxtasksperchild=1 if fresh else None) as p, open(path, "a") as fh:
        for rec in p.imap_unordered(_one, todo):
            rec["v3_code_sha256"] = sha
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            if t_end and time.time() > t_end:
                p.terminate()
                print("deadline reached; call again to resume", flush=True)
                return
