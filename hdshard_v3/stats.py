"""Exact Wilcoxon signed-rank test for any n (dynamic programming over the rank-sum distribution).

Same test as analyze.wilcoxon_exact (paper): two-sided, zero differences dropped, tied |d| get average ranks,
p = P(W <= min(W+, W-)) + P(W >= max(...)) under the 2^n equally likely sign patterns. analyze.wilcoxon_exact
enumerates the 2^n patterns, which is infeasible beyond n ~ 25; here the distribution of W+ is counted by DP on
doubled ranks (average ranks are multiples of 1/2). Identical p-values for n <= 20 (tests_v3/test_stats.py)."""
from __future__ import annotations

import numpy as np


def wilcoxon_exact(a, b):
    d = np.asarray(a, float) - np.asarray(b, float)
    d = d[np.abs(d) > 1e-12]
    n = len(d)
    if n == 0:
        return 0, 1.0
    order = np.argsort(np.abs(d))
    ranks = np.empty(n)
    absd = np.abs(d)[order]
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(absd[j + 1] - absd[i]) < 1e-12:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    r2 = np.rint(2 * ranks).astype(int)
    tot2 = int(r2.sum())
    dist = np.zeros(tot2 + 1, dtype=object)            # exact integer counts (Python ints)
    dist[0] = 1
    for r in r2:
        nd = dist.copy()
        nd[r:] = nd[r:] + dist[: tot2 + 1 - r]
        dist = nd
    w2 = int(r2[d > 0].sum())
    obs = min(w2, tot2 - w2)
    k = np.arange(tot2 + 1)
    hit = (k <= obs) | (k >= tot2 - obs)
    p = sum(dist[hit]) / (2 ** n)
    return n, float(min(1.0, p))
