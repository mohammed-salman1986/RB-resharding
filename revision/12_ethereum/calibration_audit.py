"""Calibration audit (RB_Ethereum_Run_Decision_AR, section 1-2). Exploration seeds 10-14 only.

For each size setting: numerator = mean upper-triangle volume of the v2 synthetic base traffic (spam off),
denominator = mean upper-triangle volume of the Ethereum trace inside the sample (before attacks, spam and noise),
factor = numerator / denominator (unrounded). Recomputed here from scratch (not read from calibration_bfs.json).
At 100 nodes, compares the trace inputs of D=4 and D=8 and locates the source of the factor difference.

   python3 revision/12_ethereum/calibration_audit.py [selector_suffix=_bfs]
Outputs: calibration_audit.csv, calibration_audit_100.csv, calibration_audit.md
"""
import csv, hashlib, json, os, sys
import numpy as np
from common_eth import *                                       # noqa
from hdshard.config import Config
from hdshard_v3.sim3 import Network3

SUF = sys.argv[1] if len(sys.argv) > 1 else "_bfs"
NDS = [(50, 4), (100, 4), (100, 8), (200, 8)]
SYN_STREAMS = range(9000, 9010)
WIN = CYCLES + 1
sha = lambda a: hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def trace_volume(N):
    """Mean over seeds 10-14 and the 13 traffic windows of sum(triu(B,1)); B is symmetric with zero diagonal,
    so the upper triangle counts each internal transfer exactly once."""
    vols, per_seed = [], {}
    for s in DEV_SEEDS:
        z = np.load(os.path.join(HERE, "traces", f"seed{s}_N{N}{SUF}.npz"))
        B = z["B"]
        assert B.shape == (WIN, N, N) and (B == B.transpose(0, 2, 1)).all() and (np.einsum("kii->k", B) == 0).all()
        v = [int(np.triu(b, 1).sum()) for b in B]
        assert all(2 * x == int(b.sum()) for x, b in zip(v, B)), "upper triangle must be half the symmetric sum"
        vols += v
        per_seed[s] = dict(addr_sha=sha(z["addrs"]), perm_sha=sha(z["perm"]), B_sha=sha(B), volumes=v)
    return float(np.mean(vols)), len(vols), per_seed


def synthetic_volume(N, D):
    """Same definition as prepare_trace.synthetic_volume: v2 generator, spam off, 13 windows, drift between them.
    Also returns the expectation implied by the realised communities: sum over pairs of 10 (same community) or 2."""
    vols, expect = [], []
    for s in SYN_STREAMS:
        cfg = Config(N=N, D=D, h=N // 5, seed=s, cycles=CYCLES, tx_spam_mean=0.0)
        net = Network3(cfg, np.random.default_rng(s))
        for k in range(WIN):
            if k: net.drift()
            phi = net.gen_tx()
            assert np.allclose(phi, phi.T) and (np.diag(phi) == 0).all()
            vols.append(float(np.triu(phi, 1).sum()))
            same = net.community[:, None] == net.community[None, :]
            m = np.where(same, cfg.tx_intra_mean, cfg.tx_inter_mean)
            expect.append(float(np.triu(m, 1).sum()))
    pairs = N * (N - 1) / 2
    cfg = Config(N=N, D=D)
    theory = pairs * (cfg.tx_inter_mean + (cfg.tx_intra_mean - cfg.tx_inter_mean) / D)   # P(same community) = 1/D
    return float(np.mean(vols)), len(vols), float(np.mean(expect)), theory


def main():
    stored = json.load(open(os.path.join(HERE, f"calibration{SUF}.json")))
    rows, tv = [], {}
    for N in sorted({n for n, _ in NDS}):
        tv[N] = trace_volume(N)
    for N, D in NDS:
        num, n_num, num_exp, num_theory = synthetic_volume(N, D)
        den, n_den, _ = tv[N]
        f = num / den
        rows.append(dict(setting=f"{N}/{D}", N=N, D=D, numerator_synthetic_volume=repr(num), numerator_windows=n_num,
                         numerator_expectation_realised_communities=repr(num_exp),
                         numerator_theory_pairs_x_2plus8overD=repr(num_theory),
                         denominator_trace_volume=repr(den), denominator_windows=n_den, factor_unrounded=repr(f),
                         factor_in_calibration_file=repr(stored["scale"][f"{N}/{D}"]),
                         identical_to_file=bool(f == stored["scale"][f"{N}/{D}"])))
    with open(os.path.join(HERE, "calibration_audit.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    # 100 nodes: same seed, D=4 vs D=8 -> one trace file per (seed, N), so addresses, windows and raw matrices are
    # the same object; check also what the batch-2 runs actually recorded (cases 2 = 100/4, 3 = 100/8)
    _, _, per_seed = tv[100]
    recs = {}
    p = os.path.join(HERE, "eth_bfs2.jsonl")
    if os.path.exists(p):
        for line in open(p):
            r = json.loads(line)
            if r.get("status") == "ok" and r["kw"]["N"] == 100 and r["agent"] == "Random" and \
                    r["kw"]["h"] == 20 and "trust_noise" not in r["kw"] and "onoff_period" not in r["kw"]:
                recs[(r["seed"], r["kw"]["D"])] = r
    cmp = []
    for s in DEV_SEEDS:
        d = per_seed[s]
        cmp.append(dict(seed=s, source="exploration trace file (used by both D=4 and D=8)",
                        addr_sha=d["addr_sha"], perm_sha=d["perm_sha"], raw_B_sha=d["B_sha"],
                        D4_equals_D8="same file", model_volume_B_D4="", model_volume_B_D8=""))
    for s in BATCH2_SEEDS:
        a, b = recs.get((s, 4)), recs.get((s, 8))
        if not (a and b): continue
        va = [x["model_volume_B"] for x in a["rows"]]; vb = [x["model_volume_B"] for x in b["rows"]]
        da, db = a["rows"][0]["dish_sha"], b["rows"][0]["dish_sha"]
        cmp.append(dict(seed=s, source="batch-2 runs, case 2 (100/4) vs case 3 (100/8), Random",
                        addr_sha=a["kw"]["extra"]["trace_npz"], perm_sha="", raw_B_sha="",
                        D4_equals_D8=bool(va == vb and a["kw"]["extra"]["trace_npz"] == b["kw"]["extra"]["trace_npz"]
                                          and da == db),
                        model_volume_B_D4=sum(va), model_volume_B_D8=sum(vb)))
    with open(os.path.join(HERE, "calibration_audit_100.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cmp[0])); w.writeheader(); w.writerows(cmp)

    r4, r8 = rows[1], rows[2]
    num_ratio = float(r4["numerator_synthetic_volume"]) / float(r8["numerator_synthetic_volume"])
    den_ratio = float(r4["denominator_trace_volume"]) / float(r8["denominator_trace_volume"])
    fac_ratio = float(r4["factor_unrounded"]) / float(r8["factor_unrounded"])
    b2 = [c for c in cmp if "batch-2" in c["source"]]
    L = ["# Calibration audit (exploration seeds 10-14, connected sample)", "",
         "| setting | numerator: synthetic volume | theory pairs*(2+8/D) | denominator: trace volume | factor (unrounded) | equals calibration file |",
         "|---|---|---|---|---|---|"]
    L += [f"| {r['setting']} | {float(r['numerator_synthetic_volume']):,.3f} | {float(r['numerator_theory_pairs_x_2plus8overD']):,.1f} | "
          f"{float(r['denominator_trace_volume']):,.3f} | {float(r['factor_unrounded']):.10f} | {r['identical_to_file']} |" for r in rows]
    L += ["", "## 100 nodes: D=4 vs D=8", "",
          f"- Denominator ratio D4/D8 = {den_ratio:.10f} (same trace file per seed and N: addresses, windows, raw matrices identical).",
          f"- Numerator ratio D4/D8 = {num_ratio:.4f}; theoretical (2+8/4)/(2+8/8) = 4/3 = 1.3333.",
          f"- Factor ratio = {fac_ratio:.4f}: the whole difference comes from the numerator.",
          "- Source in code: hdshard/env.py Network.__init__ draws community = rng.integers(0, D, size=N), and gen_tx uses "
          "mean 10 for same-community pairs and 2 otherwise (config tx_intra_mean, tx_inter_mean). P(same community) = 1/D, "
          "so the expected base volume per pair is 2 + 8/D: 4 at D=4, 3 at D=8. The synthetic reference load depends on D "
          "by design of the original generator; random-draw order and volume definition are the same for both.",
          f"- Batch-2 runs already recorded (Random, cases 2 and 3): {len(b2)} seeds compared, trace input identical in "
          f"{sum(1 for c in b2 if c['D4_equals_D8'] is True)} (same file, same per-cycle trace volume, same attackers).",
          "- Decision: keep two factors (per D), documented; do not average them. Calibration unchanged, so the 45-run "
          "pilot stands."]
    open(os.path.join(HERE, "calibration_audit.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
