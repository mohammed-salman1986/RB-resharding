"""FedHDC inside the committee, with optional malicious members and robust aggregation.

Each member starts from the global hypervectors M, trains locally (its own random
virtual episodes), and sends dM = M_local - M.  Aggregators:
  mean   : plain FedHDC average
  robust : norm clipping to the median norm -> cosine filter against the
           coordinate-wise median -> coordinate-wise trimmed mean
Attacks by malicious members:
  signflip : send -boost * (honest update)
  noise    : send Gaussian noise with boost x the honest norm
  collude  : train on a poisoned reward that groups dishonest nodes in one shard,
             then scale the update by boost (model replacement)
"""
from __future__ import annotations

import copy
import time

import numpy as np

from .agents.base import Obs
from .env import one_hot


def _collude_hook(cfg, dishonest):
    def hook(alloc):
        bad = one_hot(alloc, cfg.D).T @ dishonest
        return 3.0 * bad.max() / max(1, dishonest.sum())
    return hook


def aggregate(deltas: np.ndarray, kind: str, f: int, cos_min: float = 0.0):
    """deltas: (m, ...) array.  Returns (aggregate, kept_mask)."""
    m = len(deltas)
    flat = deltas.reshape(m, -1)
    if kind == "mean":
        return flat.mean(0).reshape(deltas.shape[1:]), np.ones(m, bool)
    norms = np.linalg.norm(flat, axis=1) + 1e-12
    clip = np.median(norms)
    flat = flat * np.minimum(1.0, clip / norms)[:, None]
    med = np.median(flat, axis=0)
    cos = flat @ med / (np.linalg.norm(flat, axis=1) * (np.linalg.norm(med) + 1e-12) + 1e-12)
    keep = cos > cos_min
    if keep.sum() == 0:
        keep[:] = True
    kept = np.sort(flat[keep], axis=0)
    t = min(f, (len(kept) - 1) // 2)
    agg = kept[t:len(kept) - t].mean(0) if t > 0 else kept.mean(0)
    return agg.reshape(deltas.shape[1:]), keep


def fed_round(model, cfg, obs: Obs, epochs: int, m: int, rng, eps0: float, eps1: float):
    from .agents.pernode import train_local
    M0 = model.get()
    deltas, times = [], []
    n_bad = cfg.malicious_members if cfg.attack != "none" else 0
    for j in range(m):
        local = copy.deepcopy(model)
        r = np.random.default_rng(rng.integers(1 << 31))
        t = time.perf_counter()
        bad = j >= m - n_bad          # honest members first (noise attack scales to their norm)
        hook = _collude_hook(cfg, obs.dishonest) if bad and cfg.attack == "collude" else None
        if not (bad and cfg.attack == "noise"):
            train_local(local, cfg, obs, epochs, r, eps0, eps1, reward_hook=hook)
        d = local.get() - M0
        if bad:
            if cfg.attack == "signflip":
                d = -cfg.attack_boost * d
            elif cfg.attack == "noise":
                ref = np.mean([np.linalg.norm(x) for x in deltas]) if deltas else 1.0
                d = r.standard_normal(d.shape).astype(np.float32)
                d *= cfg.attack_boost * ref / (np.linalg.norm(d) + 1e-12)
            elif cfg.attack == "collude":
                d = cfg.attack_boost * d
        deltas.append(d)
        times.append(time.perf_counter() - t)
    t = time.perf_counter()
    f = (m - 1) // 3
    agg, keep = aggregate(np.array(deltas), cfg.aggregator, f)
    model.set(M0 + agg)
    model.sync_target()
    wall = max(times) + (time.perf_counter() - t)       # members train in parallel
    return wall, dict(kept=keep.tolist(), n_bad=n_bad)
