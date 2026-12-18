"""Item 13 (expert's second review on item 11, 18 Dec 2026): rebuild the connected-sample (bfs) trace windows of the
confirmation seeds 200-219 from freshly downloaded raw files, with the UNCHANGED code of revision/12_ethereum
(prepare_trace.build_seed, selector "bfs", segments.json, calibration_bfs.json), and fingerprint every input.

   ETH_RAW=/path/to/raw python3 revision/13_eth2026/build_inputs.py
-> revision/12_ethereum/traces/seed{200..219}_N{50,100,200}_bfs.npz (same names the frozen bfs2 runs used)
-> revision/13_eth2026/input_fingerprints.csv   one row per (seed, N): address list, permutation, matrices, selection info
-> revision/13_eth2026/raw_files_check.csv      md5 of every raw file used vs eth_files.csv
-> revision/13_eth2026/coverage_check.md        rebuilt coverage rows vs the stored coverage_bfs.csv (must be identical)"""
import csv, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
E12 = os.path.join(ROOT, "revision", "12_ethereum")
sys.path.insert(0, ROOT); sys.path.insert(0, E12)
os.environ["ETH_SELECTOR"] = "bfs"
import numpy as np                                   # noqa: E402
import prepare_trace as P                            # noqa: E402
from hdshard_v3 import trace as T                    # noqa: E402

SEEDS = list(range(200, 220))


def sha(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def main():
    assert P.SEL == "bfs" and P.SUF == "_bfs"
    S = json.load(open(os.path.join(E12, "segments.json")))
    tr = T.Trace(P.RAW, P.file_index())
    files = sorted(set(f for s in SEEDS for f in tr.files_for(S["segments"][str(s)]["selection"][0], S["segments"][str(s)]["windows"][-1][1])))
    ref = {r["file"]: r for r in csv.DictReader(open(os.path.join(E12, "eth_files.csv")))}
    chk = [dict(file=f, md5=md5(os.path.join(P.RAW, f)), md5_expected=ref[f]["md5"]) for f in files]
    for c in chk: c["ok"] = c["md5"] == c["md5_expected"]
    assert all(c["ok"] for c in chk), "raw file checksum mismatch"
    old = {(r["seed"], r["N"], r["window"]): r for r in csv.DictReader(open(os.path.join(E12, "coverage_bfs.csv")))}
    fp, cov_all, mism = [], [], 0
    for s in SEEDS:
        seg = S["segments"][str(s)]
        out, cov, _ = P.build_seed(tr, s, seg, selector="bfs")
        sel_rows, _ = tr.read_window(*seg["selection"])
        for N in P.NS:
            _, info = T.select_bfs(sel_rows, N)
            o = out[N]
            np.savez_compressed(os.path.join(E12, "traces", f"seed{s}_N{N}_bfs.npz"), **o)
            fp.append(dict(seed=s, N=N, selection_window=f"{seg['utc'][0]}", addrs_sha=sha(o["addrs"]), perm_sha=sha(o["perm"]),
                           B_sha=sha(o["B"]), B_window_sha=";".join(sha(b) for b in o["B"]), start_address=info["start_address"],
                           start_activity=info["start_activity"], largest_component=info["largest_component"],
                           shortfall=info["shortfall"], volume_total=int(sum(np.triu(b, 1).sum() for b in o["B"]))))
        for r in cov:
            cov_all.append(r)
            o = old.get((str(r["seed"]), str(r["N"]), str(r["window"])))
            same = o is not None and all(str(r[k]) == o[k] or (isinstance(r[k], float) and abs(r[k] - float(o[k])) <= 1e-12 * max(1, abs(r[k])))
                                         for k in r if k in o)
            mism += int(not same)
        print("seed", s, "built", flush=True)
    cal = json.load(open(os.path.join(E12, "calibration_bfs.json")))["scale"]
    with open(os.path.join(HERE, "input_fingerprints.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(fp[0])); w.writeheader(); w.writerows(fp)
    with open(os.path.join(HERE, "raw_files_check.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(chk[0])); w.writeheader(); w.writerows(chk)
    md = ["# Item 13 — rebuilt connected-sample inputs, seeds 200-219", "",
          f"Raw files used: {len(chk)}, md5 identical to eth_files.csv: {sum(c['ok'] for c in chk)}/{len(chk)}.",
          f"Coverage rows rebuilt: {len(cov_all)}; rows that differ from the stored coverage_bfs.csv: {mism}.",
          f"Address shortfall (component smaller than N): {sum(f['shortfall'] > 0 for f in fp)} of {len(fp)} (seed, N) samples.",
          f"Calibration factors (calibration_bfs.json, unchanged): {cal}.", ""]
    open(os.path.join(HERE, "coverage_check.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    main()
