"""Isolation diagnostics on the raw (cleaned) Ethereum records, before attacks, spam and noise
(sampling spec RB_Ethereum_Sampling_AR, section 1). No simulator is run here.

An address is isolated in a window if it neither sent to nor received from any OTHER address of the sample in that
window (it may still trade with addresses outside the sample).

For every segment seed (development 10-14, batch 1 100-119, batch 2 200-219), every N in {50,100,200} and every
selector ("top" = top-N by activity, the current method; "bfs" = connected sample of spec section 3):
  selection window: isolated share, internal transfers, largest connected component, top-address share
  each of the 13 traffic windows the simulator sees (window 0 = observed before decision 0, 1..12 evaluate
  decisions 0..11): the same four numbers, and zero-traffic windows
  isolated throughout: share of addresses isolated in all 13 traffic windows.

   python3 revision/12_ethereum/diagnose_isolation.py            # resumable; rows appended per seed
Outputs: isolation_windows.csv (one row per seed/N/selector/window), isolation_summary.csv (per seed/N/selector),
         isolation_report.md (tables by period).
"""
import csv, json, os, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from common_eth import *                                        # noqa
from hdshard_v3 import trace as T
from prepare_trace import RAW, NS, SEG_SEEDS, file_index

SELECTORS = ["top", "bfs"]
WCSV = os.path.join(HERE, "isolation_windows.csv")
SCSV = os.path.join(HERE, "isolation_summary.csv")


def window_stats(rows, addrs):
    """Internal undirected graph of the sample in one window."""
    N = len(addrs)
    A = T.directed_counts(rows, addrs, np.arange(N))
    B = T.symmetric_matrix(A)
    deg = B.sum(1)
    tot = int(np.triu(B, 1).sum())
    ncomp, lab = connected_components(coo_matrix(B > 0), directed=False)
    lcc = int(np.bincount(lab).max())
    return dict(isolated=int((deg == 0).sum()), isolated_share=float((deg == 0).mean()), internal_transfers=tot,
                largest_component=lcc, top_address_share=float(deg.max() / (2 * tot)) if tot else float("nan"),
                zero_traffic=int(tot == 0)), deg == 0


def role(s):
    return "dev" if s in DEV_SEEDS else "batch1" if s in BATCH1_SEEDS else "batch2"


def main():
    S = json.load(open(os.path.join(HERE, "segments.json")))["segments"]
    done = set()
    if os.path.exists(SCSV):
        done = {int(r["seed"]) for r in csv.DictReader(open(SCSV))}
    tr = T.Trace(RAW, file_index())
    for s in SEG_SEEDS:
        if s in done:
            continue
        seg = S[str(s)]
        sel, _ = tr.read_window(*seg["selection"])
        wins = [tr.read_window(a, b)[0] for a, b in seg["windows"]]
        wrows, srows = [], []
        for N in NS:
            for selector in SELECTORS:
                if selector == "top":
                    addrs, info = T.select_addresses(sel, N), dict(shortfall=0)
                else:
                    addrs, info = T.select_bfs(sel, N)
                n = len(addrs)
                st0, _ = window_stats(sel, addrs)
                wrows.append(dict(seed=s, role=role(s), N=N, selector=selector, window="selection", **st0))
                iso_all = np.ones(n, bool)
                per = []
                for k, r in enumerate(wins):
                    st, iso = window_stats(r, addrs)
                    iso_all &= iso
                    per.append(st)
                    wrows.append(dict(seed=s, role=role(s), N=N, selector=selector, window=k, **st))
                srows.append(dict(
                    seed=s, role=role(s), N=N, selector=selector, sample_size=n, shortfall=info["shortfall"],
                    sel_isolated_share=st0["isolated_share"], sel_internal_transfers=st0["internal_transfers"],
                    sel_largest_component=st0["largest_component"], sel_top_address_share=st0["top_address_share"],
                    win0_isolated_share=per[0]["isolated_share"],
                    eval_isolated_share_mean=float(np.mean([p["isolated_share"] for p in per])),
                    eval_isolated_share_max=float(np.max([p["isolated_share"] for p in per])),
                    isolated_throughout_share=float(iso_all.mean()),
                    eval_internal_transfers_mean=float(np.mean([p["internal_transfers"] for p in per])),
                    eval_internal_transfers_min=int(np.min([p["internal_transfers"] for p in per])),
                    eval_largest_component_mean=float(np.mean([p["largest_component"] for p in per])),
                    eval_top_address_share_mean=float(np.nanmean([p["top_address_share"] for p in per])),
                    zero_traffic_windows=int(sum(p["zero_traffic"] for p in per)),
                    bfs_window_addresses=info.get("window_addresses", ""), bfs_components=info.get("components", ""),
                    bfs_largest_component=info.get("largest_component", ""), bfs_start_address=info.get("start_address", ""),
                    bfs_start_activity=info.get("start_activity", "")))
        for path, data in ((WCSV, wrows), (SCSV, srows)):
            new = not os.path.exists(path)
            with open(path, "a", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(data[0]))
                if new: w.writeheader()
                w.writerows(data)
        print("seed", s, "done", flush=True)
    report()


def report():
    R = list(csv.DictReader(open(SCSV)))
    W = list(csv.DictReader(open(WCSV)))
    f = lambda r, k: float(r[k])
    L = ["# Isolation diagnostics on raw Ethereum records (before attacks, spam and noise)", "",
         "Isolated = no transfer to or from any other sampled address in the window. Traffic windows 0..12 are the 13 "
         "windows a 12-cycle run sees (window 0 observed before decision 0). Values: mean over seeds (min-max).", ""]
    for rl, title in (("dev", "Exploration period (seeds 10-14)"), ("batch1", "Batch 1 period (seeds 100-119)"),
                      ("batch2", "Batch 2 period (seeds 200-219)")):
        L += [f"## {title}", "",
              "| selector | N | isolated, selection window | isolated, traffic window 0 | isolated per traffic window (mean) | "
              "isolated in all 13 windows | internal transfers: selection / per traffic window (mean, min) | "
              "largest component: selection / traffic (mean) | top-address share: selection / traffic | zero-traffic windows | shortfall |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for sel in SELECTORS:
            for N in NS:
                X = [r for r in R if r["role"] == rl and r["selector"] == sel and int(r["N"]) == N]
                if not X: continue
                m = lambda k: np.mean([f(r, k) for r in X])
                rng = lambda k: f"{m(k):.2f} ({min(f(r, k) for r in X):.2f}-{max(f(r, k) for r in X):.2f})"
                L.append(f"| {sel} | {N} | {rng('sel_isolated_share')} | {rng('win0_isolated_share')} | "
                         f"{rng('eval_isolated_share_mean')} | {rng('isolated_throughout_share')} | "
                         f"{m('sel_internal_transfers'):,.0f} / {m('eval_internal_transfers_mean'):,.0f}, "
                         f"{min(f(r, 'eval_internal_transfers_min') for r in X):,.0f} | "
                         f"{m('sel_largest_component'):.0f} / {m('eval_largest_component_mean'):.0f} | "
                         f"{m('sel_top_address_share'):.2f} / {m('eval_top_address_share_mean'):.2f} | "
                         f"{sum(int(r['zero_traffic_windows']) for r in X)} | {sum(int(r['shortfall']) for r in X)} |")
        L.append("")
    # decay of isolation across the traffic windows (all periods pooled by role)
    L += ["## Isolated share by traffic window (mean over all 45 segments)", "",
          "| selector | N | selection | " + " | ".join(f"w{k}" for k in range(CYCLES + 1)) + " |",
          "|---|---|---|" + "---|" * (CYCLES + 1)]
    for sel in SELECTORS:
        for N in NS:
            X = [r for r in W if r["selector"] == sel and int(r["N"]) == N]
            v = [np.mean([float(r["isolated_share"]) for r in X if r["window"] == "selection"])] + \
                [np.mean([float(r["isolated_share"]) for r in X if r["window"] == str(k)]) for k in range(CYCLES + 1)]
            L.append(f"| {sel} | {N} | " + " | ".join(f"{x:.2f}" for x in v) + " |")
    open(os.path.join(HERE, "isolation_report.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    report() if sys.argv[1:] == ["report"] else main()
