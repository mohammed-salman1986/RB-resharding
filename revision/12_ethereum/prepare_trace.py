"""Build the Ethereum traffic windows (spec pages 3-4). Runs before any method sees trace traffic.

   python3 revision/12_ethereum/prepare_trace.py segments   # fix time bounds -> segments.json
   python3 revision/12_ethereum/prepare_trace.py explore    # exploration period: coverage per window length,
                                                             #   calibration scale[N] -> exploration.md, calibration.json
   python3 revision/12_ethereum/prepare_trace.py build      # windows for every seed and N -> traces/*.npz, coverage.csv

Raw files: $ETH_RAW (default /home/user/work/eth/raw), list with sizes/MD5 in eth_files.csv.
Layout (UTC days, window length W days, fixed in segments.json before any method is run on trace traffic):
  the data end at block 9,399,999 (2020-02-02 01:13 UTC); the last whole day is 2020-02-01.
  Test period = the last 40 segments, in time order: seeds 100..119 (batch 1), then 200..219 (batch 2).
  Exploration period = the 5 segments before it: development seeds 10..14 (pilot, window choice, calibration).
  A segment = 1 selection window + (cycles + 1) traffic windows: window 0 is observed before decision 0,
  window t+1 evaluates decision t.  Windows are half-open [t0, t1).
"""
import csv, datetime as dt, json, os, sys
from common_eth import *                                        # noqa
import numpy as np
from hdshard_v3 import trace as T
from hdshard.config import Config

RAW = os.environ.get("ETH_RAW", "/home/user/work/eth/raw")
SEL = os.environ.get("ETH_SELECTOR", "top")   # "top" (spec) | "connected" (peeling, sensitivity) | "bfs" (sampling spec s.3)
SUF = {"top": "", "connected": "_conn", "bfs": "_bfs"}[SEL]
END = int(dt.datetime(2020, 2, 2, tzinfo=dt.timezone.utc).timestamp())
NS = [50, 100, 200]
WIN = CYCLES + 1
SEG_SEEDS = DEV_SEEDS + BATCH1_SEEDS + BATCH2_SEEDS


def file_index():
    rows = list(csv.DictReader(open(os.path.join(HERE, "eth_files.csv"))))
    return [(r["file"], int(r["first_ts"]), int(r["first_block"])) for r in rows]


def utc(t): return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def segments(W_days):
    L = (WIN + 1) * W_days * T.DAY
    n = len(SEG_SEEDS)
    start = END - n * L
    seg = {}
    for i, s in enumerate(SEG_SEEDS):
        t0 = start + i * L
        bounds = [t0 + k * W_days * T.DAY for k in range(WIN + 2)]
        seg[str(s)] = dict(role="dev" if s in DEV_SEEDS else "batch1" if s in BATCH1_SEEDS else "batch2",
                           selection=[bounds[0], bounds[1]], windows=[[bounds[k], bounds[k + 1]] for k in range(1, WIN + 1)],
                           utc=[utc(bounds[0]), utc(bounds[-1])])
    return seg


def perm_for(seed, N):
    """Independent, fixed random mapping of the ranked addresses to simulator node ids (not tied to node number
    or attacker status: attackers are drawn by the environment stream, this stream is separate)."""
    return np.random.default_rng([seed, 4543269, N]).permutation(N)


def build_seed(tr, seed, seg, Ns=NS, selector="top"):
    sel_rows, sel_stats = tr.read_window(*seg["selection"])
    ranked = T.select_addresses(sel_rows, max(Ns))
    conn = {N: T.select_connected(sel_rows, N) for N in Ns} if selector == "connected" else \
        {N: T.select_bfs(sel_rows, N)[0] for N in Ns} if selector == "bfs" else None
    out, cov, cleaning = {}, [], [dict(seed=seed, window="selection", **sel_stats)]
    wins = []
    for k, (a, b) in enumerate(seg["windows"]):
        r, st = tr.read_window(a, b)
        wins.append(r)
        cleaning.append(dict(seed=seed, window=k, **st))
    for N in Ns:
        addrs = ranked[:N] if conn is None else conn[N]
        if len(addrs) < N:
            raise SystemExit(f"seed {seed} N {N}: connected component has only {len(addrs)} addresses (shortfall)")
        perm = perm_for(seed, N)
        Bs = []
        for k, r in enumerate(wins):
            A = T.directed_counts(r, addrs, perm)
            B = T.symmetric_matrix(A)
            assert B.shape == (N, N) and (B == B.T).all() and (np.diag(B) == 0).all() and (B >= 0).all()
            inside = np.isin(r[:, 0], addrs) & np.isin(r[:, 1], addrs)
            assert np.triu(B, 1).sum() == inside.sum(), "volume not conserved"
            Bs.append(B)
            cov.append(dict(seed=seed, N=N, window=k, selector=selector, **T.coverage(r, addrs, B)))
        out[N] = dict(B=np.array(Bs, dtype=np.int64), addrs=addrs, perm=perm)
    return out, cov, cleaning


def synthetic_volume(N, D, seeds):
    """Mean upper-triangle volume of the v2 synthetic traffic WITHOUT attacker spam (same definition of the sum),
    over the windows a 12-cycle run draws (initial + 12), from separate development streams."""
    from hdshard_v3.sim3 import Network3
    vols = []
    for s in seeds:
        cfg = Config(N=N, D=D, h=N // 5, seed=s, cycles=CYCLES, tx_spam_mean=0.0)
        net = Network3(cfg, np.random.default_rng(s))
        for k in range(WIN):
            if k: net.drift()
            vols.append(np.triu(net.gen_tx(), 1).sum())
    return float(np.mean(vols))


def main(cmd):
    tr = T.Trace(RAW, file_index())
    if cmd == "segments":
        W = int(os.environ.get("ETH_WINDOW_DAYS", "1"))
        seg = segments(W)
        json.dump(dict(window_days=W, end_utc=utc(END), segments=seg), open(os.path.join(HERE, "segments.json"), "w"), indent=1)
        print("first", seg[str(SEG_SEEDS[0])]["utc"], "last", seg[str(SEG_SEEDS[-1])]["utc"])
    elif cmd == "explore":
        S = json.load(open(os.path.join(HERE, "segments.json")))
        rows = []
        for s in DEV_SEEDS:
            out, cov, _ = build_seed(tr, s, S["segments"][str(s)], selector=SEL)
            rows += cov
            for N in NS:
                np.savez_compressed(os.path.join(HERE, "traces", f"seed{s}_N{N}{SUF}.npz"), **out[N])
        trace_vol = {N: float(np.mean([r["volume"] for r in rows if r["N"] == N])) for N in NS}
        # the synthetic base volume depends on N and on D (share of same-community pairs), so the fixed factor is
        # computed per size configuration used in the nine cases: (50,4), (100,4), (100,8), (200,8)
        NDS = [(50, 4), (100, 4), (100, 8), (200, 8)]
        syn_vol = {f"{N}/{D}": synthetic_volume(N, D, range(9000, 9010)) for N, D in NDS}
        if any(v == 0 for v in trace_vol.values()):
            sys.exit("zero trace volume: calibration stopped, review the sample")
        scale = {f"{N}/{D}": syn_vol[f"{N}/{D}"] / trace_vol[N] for N, D in NDS}
        json.dump(dict(scale=scale, synthetic_volume=syn_vol, trace_volume={str(k): v for k, v in trace_vol.items()},
                       source="exploration segments, development seeds " + str(DEV_SEEDS),
                       synthetic_streams="seeds 9000-9009, spam off"), open(os.path.join(HERE, f"calibration{SUF}.json"), "w"), indent=1)
        L = [f"# Exploration period (development seeds 10-14): coverage per window and calibration - selection: {SEL}", "",
             f"Window length: {S['window_days']} day(s). Period {S['segments']['10']['utc'][0]} to {S['segments']['14']['utc'][1]} UTC.", "",
             "| N | transfers/window | both ends in sample (share) | idle nodes (mean, max) | link density | top node share | volume B (upper triangle) |",
             "|---|---|---|---|---|---|---|"]
        for N in NS:
            R = [r for r in rows if r["N"] == N]
            L.append(f"| {N} | {np.mean([r['transfers'] for r in R]):,.0f} | {np.mean([r['both_in_sample_share'] for r in R]):.4f} | "
                     f"{np.mean([r['idle_nodes'] for r in R]):.1f}, {max(r['idle_nodes'] for r in R)} | "
                     f"{np.mean([r['link_density'] for r in R]):.4f} | {np.mean([r['top_node_share'] for r in R]):.3f} | {trace_vol[N]:,.0f} |")
        L += ["", "| N/D | synthetic base volume | trace volume | scale |", "|---|---|---|---|"]
        L += [f"| {N}/{D} | {syn_vol[f'{N}/{D}']:,.0f} | {trace_vol[N]:,.0f} | {scale[f'{N}/{D}']:.4f} |" for N, D in NDS]
        open(os.path.join(HERE, f"exploration{SUF}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
    elif cmd == "build":
        S = json.load(open(os.path.join(HERE, "segments.json")))
        cov_all, clean_all = [], []
        for s in BATCH1_SEEDS + BATCH2_SEEDS:
            out, cov, clean = build_seed(tr, s, S["segments"][str(s)], selector=SEL)
            cov_all += cov; clean_all += clean
            for N in NS:
                np.savez_compressed(os.path.join(HERE, "traces", f"seed{s}_N{N}{SUF}.npz"), **out[N])
            print("seed", s, "done", flush=True)
        for name, data in ((f"coverage{SUF}.csv", cov_all), ("cleaning.csv", clean_all)):
            with open(os.path.join(HERE, name), "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "traces"), exist_ok=True)
    main(sys.argv[1])
