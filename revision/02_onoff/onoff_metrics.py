"""Item 02 metrics (definitions fixed in plan_onoff_confirm.md before the confirmation runs).

Per run (one seed, one method, one condition); decision 0 is logged but never scored.
  early      decisions 1-11 (the paper's window)
  late       decisions 13 .. last (decision 12 separates the windows and stays in the time series)
  returns    decisions whose logged voting episode colludes while the previous decision's did not
  M1 late_rate     over-limit shard rate in the late window (% of shard-decisions)
  M2 return_rate   mean over-limit shard rate at the return decisions (%)
  M3 longest       longest run of consecutive decisions (1..last) with >= 1 over-limit shard
  M4 recovery      for a return r: the first d >= r with zero over-limit shards at d and d+1, both inside the
                   same colluding phase; recovery time = d - r. A return without such d is CENSORED (counted,
                   not imputed). Per run: mean over uncensored returns (NaN if all censored).
  M5 throughput    mean raw throughput in the late window (same traffic for every method on a seed)
  M6 moved         mean fraction of nodes moved per decision in the late window (%)
  M7 any_late      1 if the run has >= 1 over-limit shard in the late window
"""
from __future__ import annotations

import numpy as np


def run_metrics(rows, D):
    c = np.array([r["corrupted"] for r in rows], dtype=float)
    on = np.array([bool(r["phase_on"]) for r in rows])
    thr = np.array([r["throughput"] for r in rows])
    mv = np.array([r["moved"] for r in rows])
    T = len(rows)
    early = np.arange(1, 12)
    late = np.arange(13, T)
    ret = [d for d in range(1, T) if on[d] and not on[d - 1]]
    ret_late = [d for d in ret if d >= 13]
    # longest streak (decisions 1..T-1)
    longest = cur = 0
    for d in range(1, T):
        cur = cur + 1 if c[d] > 0 else 0
        longest = max(longest, cur)
    rec, cens = [], 0
    for r in ret:
        end = r
        while end + 1 < T and on[end + 1]:
            end += 1
        t = None
        for d in range(r, end):                  # d and d+1 both within [r, end]
            if c[d] == 0 and c[d + 1] == 0:
                t = d - r
                break
        if t is None:
            cens += 1
        else:
            rec.append(t)
    return dict(
        early_rate=100 * c[early].mean() / D,
        late_rate=100 * c[late].mean() / D,
        late_on_rate=100 * c[late][on[late]].mean() / D if on[late].any() else np.nan,
        late_off_rate=100 * c[late][~on[late]].mean() / D if (~on[late]).any() else np.nan,
        return_rate=100 * c[ret].mean() / D if ret else np.nan,
        return_rate_late=100 * c[ret_late].mean() / D if ret_late else np.nan,
        longest=float(longest),
        recovery=float(np.mean(rec)) if rec else np.nan,
        n_returns=len(ret), n_censored=cens,
        throughput=float(thr[late].mean()),
        moved=100 * float(mv[late].mean()),
        any_late=float(c[late].sum() > 0),
        events_late=float(c[late].sum()),
        returns=ret,
    )


def boot_ci(v, B=20000, seed=20261217):
    v = np.asarray(v, float)
    idx = np.random.default_rng(seed).integers(0, len(v), size=(B, len(v)))
    m = v[idx].mean(1)
    return float(v.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))
