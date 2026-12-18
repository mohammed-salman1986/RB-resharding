"""Ethereum transaction traces as simulator traffic (expert spec "RB / V15.1 - Ethereum", Dec 2026).

Source: Kondor, Bulatovic, Steger, "Ethereum Transaction Network", Zenodo record 4543269 (CC BY 4.0),
files edges_ts_*.dat.gz with whitespace-separated fields  addr_id1 addr_id2 timestamp block_num block_ix.
Each file holds 100,000 blocks; file numbers are not in block order (see file_blocks.csv).

Pipeline (revision/12_ethereum/prepare_trace.py drives it):
  1. read_window(t0, t1): rows with t0 <= timestamp < t1, sorted by (block_num, block_ix), with counts of
     dropped rows by reason (corrupt, missing address, self transfer, exact duplicate event).
  2. select_addresses(rows, N): rank addresses in the selection window by in+out count, ties by address id.
  3. directed_counts / symmetric_matrix: A[i,j] = transfers i->j in a half-open window; B = A + A^T, diag 0.
     Counts of records, not ether value.  B[i,j] is NOT halved: 3 transfers a->b and 2 b->a give B = 5 in both
     cells and an upper-triangle total of 5.
The simulator side (Network3 with cfg.extra["traffic_source"] = "ethereum") reads the prepared windows.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import os

import numpy as np

FIELDS = ("addr_id1", "addr_id2", "timestamp", "block_num", "block_ix")
DAY = 86400


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_file(path: str):
    """Parse one edges_ts file. Returns (int64 array n x 5 of valid-format rows, n_corrupt).
    A parsed copy is cached next to the file as <name>.npz (with the source SHA-256) to avoid re-parsing."""
    cache = path + ".parsed.npz"
    if os.path.exists(cache):
        z = np.load(cache)
        return z["rows"], int(z["n_corrupt"])
    arr, nc = _parse(path)
    np.savez(cache, rows=arr, n_corrupt=nc)
    return arr, nc


def _parse(path: str):
    import pandas as pd
    raw = gzip.open(path, "rb").read()
    n_lines = raw.count(b"\n") + (0 if raw.endswith(b"\n") or not raw else 1)
    try:                                              # fast path: every line has five integer fields
        df = pd.read_csv(io.BytesIO(raw), sep="\t", header=None, names=list(FIELDS), dtype=np.int64, engine="c")
        if len(df) == n_lines:
            return df.to_numpy(), 0
    except (ValueError, pd.errors.ParserError):
        pass
    df = pd.read_csv(io.BytesIO(raw), sep=r"\s+", header=None, names=list(FIELDS), dtype=str,
                     engine="c", on_bad_lines="skip", keep_default_na=False)
    num = df.apply(pd.to_numeric, errors="coerce")
    ok = num.notna().all(axis=1).to_numpy()
    arr = num[ok].to_numpy(dtype=np.int64)
    n_corrupt = int(n_lines - ok.sum())
    return arr, n_corrupt


class Trace:
    """Lazy access to the edges files listed in file_blocks (name, first_ts, first_block), sorted by block."""

    def __init__(self, raw_dir: str, file_blocks: list[tuple[str, int, int]]):
        self.raw_dir = raw_dir
        self.files = sorted(file_blocks, key=lambda r: r[2])
        self._cache: dict[str, tuple[np.ndarray, int]] = {}

    def _get(self, name):
        if name not in self._cache:
            if len(self._cache) > 3:
                self._cache.pop(next(iter(self._cache)))
            self._cache[name] = load_file(os.path.join(self.raw_dir, name))
        return self._cache[name]

    def files_for(self, t0: int, t1: int):
        out = []
        for i, (name, ts, _) in enumerate(self.files):
            nxt = self.files[i + 1][1] if i + 1 < len(self.files) else None
            if ts < t1 and (nxt is None or nxt > t0):
                out.append(name)
        return out

    def read_window(self, t0: int, t1: int):
        """Clean rows with t0 <= timestamp < t1, sorted by (block_num, block_ix), plus drop counts."""
        parts, stats = [], dict(rows_in_window=0, corrupt_in_files=0, missing_address=0, self_transfer=0,
                                duplicate_event=0, conflicting_event_keys=0, time_order_violations=0)
        for name in self.files_for(t0, t1):
            arr, nc = self._get(name)
            stats["corrupt_in_files"] += nc
            sel = arr[(arr[:, 2] >= t0) & (arr[:, 2] < t1)]
            parts.append(sel)
        rows = np.concatenate(parts) if parts else np.empty((0, 5), np.int64)
        stats["rows_in_window"] = int(len(rows))
        miss = (rows[:, 0] < 0) | (rows[:, 1] < 0)
        stats["missing_address"] = int(miss.sum())
        rows = rows[~miss]
        selfx = rows[:, 0] == rows[:, 1]
        stats["self_transfer"] = int(selfx.sum())
        rows = rows[~selfx]
        rows = rows[np.lexsort((rows[:, 4], rows[:, 3]))]
        # an event is (block_num, block_ix); drop a row only if an identical row (all five fields) exists
        if len(rows):
            full_dup = np.zeros(len(rows), bool)
            same_key = (rows[1:, 3] == rows[:-1, 3]) & (rows[1:, 4] == rows[:-1, 4])
            same_all = same_key & (rows[1:, 0] == rows[:-1, 0]) & (rows[1:, 1] == rows[:-1, 1]) & \
                (rows[1:, 2] == rows[:-1, 2])
            full_dup[1:] = same_all
            stats["duplicate_event"] = int(full_dup.sum())
            stats["conflicting_event_keys"] = int((same_key & ~same_all).sum())
            rows = rows[~full_dup]
            # timestamps must not decrease along the block order
            stats["time_order_violations"] = int((np.diff(rows[:, 2]) < 0).sum())
        return rows, stats


def select_addresses(rows: np.ndarray, N: int) -> np.ndarray:
    """Top-N addresses by number of incoming + outgoing transfers; ties broken by smaller address id."""
    ids = np.concatenate([rows[:, 0], rows[:, 1]])
    u, c = np.unique(ids, return_counts=True)
    order = np.lexsort((u, -c))
    if len(order) < N:
        raise ValueError(f"only {len(order)} active addresses, need {N}")
    return u[order[:N]]


def select_connected(rows: np.ndarray, N: int, pool_factor: int = 10) -> np.ndarray:
    """Sensitivity selection (pre-specified after the exploration showed ~half of the top-N addresses idle):
    take the pool of the top pool_factor*N addresses by activity, then repeatedly remove the address with the fewest
    transfers to the remaining pool (ties: lower overall activity, then larger id) until N remain. Returns the N
    addresses ordered as in the activity ranking. Uses the selection window only."""
    pool = select_addresses(rows, min(pool_factor * N, len(np.unique(rows[:, :2]))))
    P = len(pool)
    o = np.argsort(pool); sp = pool[o]

    def idx(x):
        i = np.clip(np.searchsorted(sp, x), 0, P - 1)
        return np.where(sp[i] == x, o[i], -1)
    a, b = idx(rows[:, 0]), idx(rows[:, 1])
    k = (a >= 0) & (b >= 0)
    W = np.zeros((P, P), dtype=np.int64)
    np.add.at(W, (a[k], b[k]), 1)
    W = W + W.T
    np.fill_diagonal(W, 0)
    alive = np.ones(P, bool)
    deg = W.sum(1).astype(float)
    rank = np.arange(P)                                  # position in the activity ranking (0 = most active)
    for _ in range(P - N):
        cand = np.flatnonzero(alive)
        key = np.lexsort((-rank[cand], deg[cand]))       # fewest internal transfers, then least active
        r = cand[key[0]]
        alive[r] = False
        deg -= W[:, r]
    return pool[np.flatnonzero(alive)]


def select_bfs(rows: np.ndarray, N: int):
    """Connected sample of the sampling spec (RB_Ethereum_Sampling_AR, section 3), selection window only.
    Undirected graph of all addresses in the window (link direction ignored). Start from the most active address
    of the largest connected component, then repeatedly add the most active not-yet-selected neighbour of any
    selected address. Activity = incoming + outgoing transfers in the window; ties by smaller address id.
    Returns (addresses in order of addition, info). If the component has fewer than N addresses the sample is
    short: info['shortfall'] > 0 and no other data are used to fill it."""
    import heapq
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ids = np.concatenate([rows[:, 0], rows[:, 1]])
    u, inv, c = np.unique(ids, return_inverse=True, return_counts=True)   # u sorted: index order = id order
    n, m = len(u), len(rows)
    a, b = inv[:m], inv[m:]
    G = coo_matrix((np.ones(2 * m, np.int8), (np.concatenate([a, b]), np.concatenate([b, a]))), shape=(n, n)).tocsr()
    G.sum_duplicates()
    ncomp, lab = connected_components(G, directed=False)
    sizes = np.bincount(lab)
    big = int(np.argmax(sizes))
    members = np.flatnonzero(lab == big)
    start = int(members[np.lexsort((members, -c[members]))[0]])
    chosen, seen = [start], {start}
    heap = []
    indptr, indices = G.indptr, G.indices

    def push(v):
        for w in indices[indptr[v]:indptr[v + 1]]:
            w = int(w)
            if w not in seen:
                heapq.heappush(heap, (-int(c[w]), w))
    push(start)
    while len(chosen) < N and heap:
        _, w = heapq.heappop(heap)
        if w in seen:
            continue
        seen.add(w); chosen.append(w); push(w)
    info = dict(window_addresses=int(n), components=int(ncomp), largest_component=int(sizes[big]),
                start_address=int(u[start]), start_activity=int(c[start]), shortfall=int(N - len(chosen)))
    return u[np.array(chosen)], info


def directed_counts(rows: np.ndarray, addrs: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """A[i,j] = number of transfers from node i to node j; addrs[k] is mapped to simulator node perm[k]."""
    N = len(addrs)
    o = np.argsort(addrs); sa = addrs[o]; node = np.asarray(perm)[o]

    def lookup(x):
        i = np.clip(np.searchsorted(sa, x), 0, N - 1)
        return np.where(sa[i] == x, node[i], -1)
    src, dst = lookup(rows[:, 0]), lookup(rows[:, 1])
    keep = (src >= 0) & (dst >= 0)
    A = np.zeros((N, N), dtype=np.int64)
    np.add.at(A, (src[keep], dst[keep]), 1)
    return A


def symmetric_matrix(A: np.ndarray) -> np.ndarray:
    B = A + A.T
    np.fill_diagonal(B, 0)
    return B


def coverage(rows: np.ndarray, addrs: np.ndarray, B: np.ndarray) -> dict:
    """Share of the window's transfers with both ends in the sample, idle nodes, link density, top share."""
    inset = np.isin(rows[:, 0], addrs) & np.isin(rows[:, 1], addrs) if len(rows) else np.zeros(0, bool)
    deg = B.sum(1)
    N = B.shape[0]
    tot = B[np.triu_indices(N, 1)].sum()
    return dict(transfers=int(len(rows)), both_in_sample=int(inset.sum()),
                both_in_sample_share=float(inset.mean()) if len(rows) else float("nan"),
                idle_nodes=int((deg == 0).sum()), link_density=float((B[np.triu_indices(N, 1)] > 0).mean()),
                top_node_share=float(deg.max() / (2 * tot)) if tot > 0 else float("nan"), volume=int(tot))
