"""Single entry point for reading raw results in every analysis script.

Only records of the current code version (hdshard.version.CODE_VERSION, "v2-audited") from
results_v2/raw/ are accepted. Before any table is produced, preflight() checks that every expected
run of the requested stages (from run_experiments.jobs_for) is present exactly once with status ok,
the right code version, legacy_v1 = False, 12 cycle rows and finite metrics; otherwise it stops with
an error instead of writing a table that looks complete.

Per-run statistics: mean over cycles 1..11 (cycle 0 is decided before any trust history exists).
"""
from __future__ import annotations

import json
import math
import os
from collections import Counter

from hdshard.version import CODE_VERSION

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "results_v2", "raw")
TABLES = os.path.join(ROOT, "results_v2", "tables")
METRICS = ["throughput", "corrupted_frac", "any_corrupted", "moved", "cst_ratio", "infer_s", "train_s",
           "max_att_shard", "excess", "honest_in_over", "affected_tx"]


class PreflightError(RuntimeError):
    pass


def _read(stage: str) -> list[dict]:
    p = os.path.join(RAW, f"{stage}.jsonl")
    if not os.path.exists(p):
        raise PreflightError(f"missing raw file {p}")
    with open(p) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def check(stage: str) -> dict:
    """Completeness/consistency audit of one stage; returns a report dict (never raises)."""
    from run_experiments import jobs_for, key
    expected = {key(s, kw, a): (s, kw, a) for (s, kw, a, _f) in jobs_for(stage)}
    try:
        recs = _read(stage)
    except PreflightError as e:
        return dict(stage=stage, expected=len(expected), error=str(e))
    status = Counter(r.get("status", "?").split(":")[0] for r in recs)
    keys = Counter(r["key"] for r in recs)
    dup = [k for k, n in keys.items() if n > 1]
    conflicting = []
    for k in dup:
        rs = [r for r in recs if r["key"] == k and r.get("status") == "ok"]
        if len({json.dumps(r["rows"], sort_keys=True) for r in rs}) > 1:
            conflicting.append(k)
    ok_keys = {r["key"] for r in recs if r.get("status") == "ok"}
    missing = sorted(set(expected) - ok_keys)
    unexpected = sorted(ok_keys - set(expected))
    wrong_version, legacy, bad_rows, nonfinite = [], [], [], []
    for r in recs:
        if r.get("status") != "ok":
            continue
        cfg = json.loads(r["cfg"])
        if r.get("code_version") != CODE_VERSION:
            wrong_version.append(r["key"])
        if cfg.get("legacy_v1") is not False:
            legacy.append(r["key"])
        if len(r["rows"]) != cfg["cycles"]:
            bad_rows.append(r["key"])
        for row in r["rows"]:
            if any(not math.isfinite(float(row[m])) for m in METRICS if m in row):
                nonfinite.append(r["key"])
                break
    return dict(stage=stage, expected=len(expected), records=len(recs), status=dict(status),
                ok_unique=len(ok_keys & set(expected)), missing=missing, unexpected=unexpected,
                duplicates=dup, conflicting=conflicting, wrong_version=wrong_version,
                legacy=legacy, bad_rows=bad_rows, nonfinite=nonfinite)


def preflight(stages: list[str]) -> None:
    errs = []
    for st in stages:
        c = check(st)
        if "error" in c:
            errs.append(c["error"])
            continue
        for f in ("missing", "unexpected", "conflicting", "wrong_version", "legacy", "bad_rows", "nonfinite"):
            if c[f]:
                errs.append(f"{st}: {len(c[f])} {f} (e.g. {c[f][0]})")
    if errs:
        raise PreflightError("refusing to build tables:\n  " + "\n  ".join(errs))


def records(stages: list[str]):
    """Yield the ok records of the given stages (one per key) after preflight."""
    preflight(stages)
    for st in stages:
        seen = set()
        for r in _read(st):
            if r.get("status") == "ok" and r["key"] not in seen:
                seen.add(r["key"])
                yield r


def table_path(name: str) -> str:
    os.makedirs(TABLES, exist_ok=True)
    return os.path.join(TABLES, name)


def fmt_p(p: float) -> str:
    return "<0.001" if p < 0.001 else f"{p:.3f}"
