"""Spec step 3 (before coding): fix the version, environment and the job list, and compare it with the paper.
   python3 revision/12_ethereum/precheck.py  -> precheck.md"""
import collections, json, os, platform, subprocess, sys
from common_eth import *                                   # noqa
import numpy as np
import run_experiments as RE
from hdshard.version import code_sha256
from hdshard_v3.version import v3_code_sha256

def case_of(kw):
    for c, v in CASES.items():
        if all(kw.get(k, Config_defaults.get(k)) == x for k, x in v.items()) and \
           all(kw.get(k, Config_defaults.get(k)) == Config_defaults.get(k) for k in ("trust_noise", "onoff_period") if k not in v):
            return c
from hdshard.config import Config
Config_defaults = Config().__dict__ if hasattr(Config(), "__dict__") else {}
found = collections.defaultdict(set)
for st in ["stage6_final", "stage7_prior", "stage8_sde", "stage7_drl", "stage7_smart200", "stage9_confirm"]:
    for stage, kw, a, _ in RE.jobs_for(st):
        c = case_of(dict(kw, h=kw.get("h", kw["N"] // 5)))
        found[(tuple(sorted({kw["seed"]})), a)]  # noqa
        b = 1 if kw["seed"] in BATCH1_SEEDS else 2 if kw["seed"] in BATCH2_SEEDS else 0
        found[(b, a)].add(c)
lines = ["# Pre-check (spec step 3)", "",
         f"- Repository: v15.1 (tag v15.1; public main 1f8e3cb only adds README/CITATION). Working copy commit: "
         f"{subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True,cwd=ROOT).stdout.strip()}",
         f"- v2 code SHA-256: {code_sha256()}", f"- v3 code SHA-256 (before the Ethereum switch): recorded in plan_freeze.json",
         f"- Python {platform.python_version()}, NumPy {np.__version__}, {platform.platform()}", "",
         "## Methods x cases found in the original job lists", "", "| batch | method | cases |", "|---|---|---|"]
diff = []
for (b, a), cs in sorted(found.items(), key=lambda x: (str(x[0][0]), x[0][1])):
    if b not in (1, 2): continue
    lines.append(f"| {b} | {a} | {sorted(c for c in cs if c)} |")
    want = BATCH1_METHODS if b == 1 else BATCH2_METHODS
    if a not in want: diff.append(f"method {a} in batch {b} job list but not in common_eth")
    if sorted(c for c in cs if c) != list(range(1, 10)): diff.append(f"batch {b} {a}: cases {sorted(cs)} (not all 9)")
for b, want in ((1, BATCH1_METHODS), (2, BATCH2_METHODS)):
    for a in want:
        if (b, a) not in found: diff.append(f"method {a} listed for batch {b} but absent from original jobs")
n1 = len(BATCH1_METHODS) * 9 * 20; n2 = len(BATCH2_METHODS) * 9 * 20
lines += ["", f"Expected runs: batch 1 = {len(BATCH1_METHODS)} methods x 9 cases x 20 seeds = {n1}; "
          f"batch 2 = {len(BATCH2_METHODS)} x 9 x 20 = {n2}; total {n1 + n2}.", "",
          "## Differences", ""] + ([f"- {d}" for d in diff] or ["- none"])
open(os.path.join(HERE, "precheck.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines[-12:]))
