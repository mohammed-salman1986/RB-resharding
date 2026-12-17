"""Code version of the simulator and methods.

v1          : code used until the December 2026 code audit (archived results in results_v1/).
v2-audited  : after the audit: _balance loss computed before the swap, separate traffic/voting
              random streams, no ground truth in the decision interface (see REPRODUCE.md).
Config(legacy_v1=True) re-creates v1 behaviour; such runs are tagged "v1-legacy" and are refused
by every analysis script.
"""
from __future__ import annotations

import hashlib
import os

CODE_VERSION = "v2-audited"
LEGACY_VERSION = "v1-legacy"

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def code_files() -> list[str]:
    """Files whose content defines the experiments (package + job definitions)."""
    out = []
    for d, _, fs in os.walk(os.path.join(_ROOT, "hdshard")):
        if "__pycache__" in d:
            continue
        out += [os.path.join(d, f) for f in fs if f.endswith(".py")]
    out.append(os.path.join(_ROOT, "run_experiments.py"))
    return sorted(out)


def code_sha256() -> str:
    h = hashlib.sha256()
    for p in code_files():
        h.update(os.path.relpath(p, _ROOT).replace(os.sep, "/").encode())
        with open(p, "rb") as fh:
            h.update(hashlib.sha256(fh.read()).digest())
    return h.hexdigest()


def version_of(cfg) -> str:
    return LEGACY_VERSION if getattr(cfg, "legacy_v1", False) else CODE_VERSION
