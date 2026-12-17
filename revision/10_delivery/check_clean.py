"""Clean-folder reproduction check (item 10).
Re-runs a fixed random sample of stored records from every revision experiment with the code in THIS folder and
compares every per-cycle field except wall-clock timings. Also checks the stored code fingerprints.
   python3 revision/10_delivery/check_clean.py [--per-file 3] [--out reproduction_check.md]"""
import argparse, glob, json, os, random, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from hdshard_v3.grid import _one, FIELDS        # noqa: E402
from hdshard_v3.version import v3_code_sha256   # noqa: E402
from hdshard.version import code_sha256         # noqa: E402

TIMING = {"decide_s", "train_s", "train_cpu_s", "infer_s"}
SLOW = ("SmartChain",)          # about 10-35 min per run; checked only with --slow

ap = argparse.ArgumentParser()
ap.add_argument("--per-file", type=int, default=3)
ap.add_argument("--slow", action="store_true")
ap.add_argument("--out", default=os.path.join(ROOT, "revision", "10_delivery", "reproduction_check.md"))
a = ap.parse_args()
rng = random.Random(20261217)
lines = ["# Clean-folder reproduction check", "",
         f"Folder: `{ROOT}`  ", f"Started: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}  ",
         f"v2 code SHA-256 (hdshard + run_experiments.py): {code_sha256()}  ",
         f"v3 code SHA-256 (this folder): {v3_code_sha256()}", "",
         "| file | records | sampled | identical | max abs diff (non-timing) | stored v3 fingerprints |", "|---|---|---|---|---|---|"]
bad = 0
for path in sorted(glob.glob(os.path.join(ROOT, "revision", "*", "*.jsonl"))):
    recs = [r for r in (json.loads(l) for l in open(path) if l.strip()) if isinstance(r, dict)]
    ok = [r for r in recs if r.get("status") == "ok" and "kw" in r and (a.slow or not r["agent"].startswith(SLOW))]
    if not ok:
        continue
    sample = rng.sample(ok, min(a.per_file, len(ok)))
    same = 0; worst = 0.0
    for r in sample:
        diag = any(k.startswith("shard_") for k in r["rows"][0])
        new = _one((r["tag"], r["kw"], r["agent"], diag, FIELDS))
        eq = new["status"] == "ok" and len(new["rows"]) == len(r["rows"])
        for x, y in zip(r["rows"], new["rows"]):
            for k, v in x.items():
                if k in TIMING:
                    continue
                w = y.get(k)
                if isinstance(v, (int, float)) and isinstance(w, (int, float)):
                    worst = max(worst, abs(v - w)); eq &= v == w
                else:
                    eq &= v == w
        same += eq
    bad += len(sample) - same
    fps = sorted({r.get("v3_code_sha256", "?")[:8] for r in recs})
    lines.append(f"| {os.path.relpath(path, ROOT)} | {len(recs)} | {len(sample)} | {same} | {worst:.3g} | {', '.join(fps)} |")
    print(lines[-1], flush=True)
lines += ["", f"Finished: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}. Non-identical sampled records: {bad}."]
open(a.out, "w").write("\n".join(lines) + "\n")
print(lines[-1])
sys.exit(1 if bad else 0)
