"""Version and fingerprints of the v3 revision code (kept separate from hdshard.version)."""
from __future__ import annotations

import hashlib
import os

V3_VERSION = "v3-revision"
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _files(dirs):
    out = []
    for top in dirs:
        for d, _, fs in os.walk(os.path.join(_ROOT, top)):
            if "__pycache__" in d:
                continue
            out += [os.path.join(d, f) for f in fs if f.endswith(".py")]
    return sorted(out)


def sha_of(paths) -> str:
    h = hashlib.sha256()
    for p in paths:
        h.update(os.path.relpath(p, _ROOT).replace(os.sep, "/").encode())
        with open(p, "rb") as fh:
            h.update(hashlib.sha256(fh.read()).digest())
    return h.hexdigest()


def v3_code_sha256() -> str:
    """Fingerprint of everything that defines a v3 experiment: the frozen v2 package, the v3 package
    and the revision experiment runners (revision/*/run_*.py)."""
    files = _files(["hdshard", "hdshard_v3"]) + [os.path.join(_ROOT, "run_experiments.py")]
    rev = os.path.join(_ROOT, "revision")
    for d, _, fs in os.walk(rev):
        files += [os.path.join(d, f) for f in fs if f.startswith("run_") and f.endswith(".py")]
    return sha_of(sorted(files))
