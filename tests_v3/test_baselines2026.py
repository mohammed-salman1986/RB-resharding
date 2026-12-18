"""Tests of the 2026 baselines (item 11).   python3 tests_v3/test_baselines2026.py
1. PH-CCP returns a complete assignment with C_min <= |S_k| <= C_max, and honours preferences when capacity allows.
2. Entropy-weight TOPSIS: closeness in [0, 1], ideal node = 1, anti-ideal node = 0, weights sum to 1.
3. Greedy MAP (incremental Cholesky) picks the same set as a naive log-det greedy on small kernels.
4. GNN-OSS analytic gradients match finite differences (rel. error < 1e-5).
5. Stored records of item 11 are reproduced exactly (one run per new method; needs baselines2026.jsonl)."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np                                            # noqa: E402

from hdshard.config import Config                             # noqa: E402
from hdshard_v3 import baselines2026 as B                     # noqa: E402
from hdshard_v3 import sim3                                   # noqa: E402

REC = os.path.join(HERE, "revision", "11_baselines2026", "baselines2026.jsonl")
SKIP = {"train_s", "train_cpu_s", "infer_s", "decide_s"}


class T(unittest.TestCase):
    def test_phccp(self):
        rng = np.random.default_rng(0)
        for N, K in [(50, 4), (100, 8), (37, 5), (200, 8)]:
            a = B.ph_ccp(rng.random((N, K)))
            s = np.bincount(a, minlength=K)
            self.assertTrue((a >= 0).all() and s.min() >= N // K and s.max() <= -(-N // K))
        P = np.eye(4).repeat(3, axis=0)              # 12 nodes, 3 prefer each shard
        self.assertTrue((B.ph_ccp(P) == np.arange(4).repeat(3)).all())

    def test_topsis(self):
        X = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5], [0.8, 0.2]])
        C, w = B.entropy_topsis(X, np.array([True, False]))
        self.assertAlmostEqual(C[0], 1.0); self.assertAlmostEqual(C[1], 0.0)
        self.assertTrue(((C >= 0) & (C <= 1)).all()); self.assertAlmostEqual(w.sum(), 1.0)

    def test_greedy_map(self):
        rng = np.random.default_rng(1)
        for _ in range(20):
            V = rng.normal(size=(12, 12)); L = V @ V.T + 0.1 * np.eye(12)
            pool = np.arange(12); k = 5
            Y = []
            for _ in range(k):
                best = max((j for j in pool if j not in Y), key=lambda j: np.linalg.slogdet(L[np.ix_(Y + [j], Y + [j])])[1])
                Y.append(int(best))
            self.assertEqual(sorted(B.greedy_map(L, pool, k)), sorted(Y))

    def test_gnn_grad(self):
        rng = np.random.default_rng(0); N, dim = 20, 5
        phi = rng.random((N, N)) * (rng.random((N, N)) < 0.3); phi = phi + phi.T; np.fill_diagonal(phi, 0)
        r = rng.random(N); X = rng.normal(size=(N, 3)); lam, mu = 1.3, 0.7
        Wh = phi / (phi.sum(1, keepdims=True) + 1e-9) + np.eye(N); Wh /= Wh.sum(1, keepdims=True)
        iu, ju = np.nonzero(np.triu(phi, 1)); w = phi[iu, ju]; w /= w.sum(); ce = (1 - r[iu]) * (1 - r[ju])

        def L(W1, W2, grad=False):
            WX = Wh @ X; H1 = np.tanh(WX @ W1); Z = np.tanh(Wh @ H1 @ W2)
            diff = Z[iu] - Z[ju]; lt = (w * (diff ** 2).sum(1)).sum()
            lr, g = B._cos_grad(Z, iu, ju, ce)
            M = Z.T @ Z / N - np.eye(dim); ld = (M ** 2).sum()
            if not grad:
                return lt + lam * lr + mu * ld
            dZ = np.zeros_like(Z); gd = 2 * w[:, None] * diff; np.add.at(dZ, iu, gd); np.add.at(dZ, ju, -gd)
            dZ += lam * g + mu * 4.0 / N * Z @ M; dU = dZ * (1 - Z ** 2)
            return WX.T @ ((Wh.T @ dU @ W2.T) * (1 - H1 ** 2)), (Wh @ H1).T @ dU
        W1 = rng.normal(size=(3, dim)); W2 = rng.normal(size=(dim, dim)); g1, g2 = L(W1, W2, True)
        for W, g in [(W1, g1), (W2, g2)]:
            num = np.zeros_like(W)
            for idx in np.ndindex(W.shape):
                W[idx] += 1e-6; a = L(W1, W2); W[idx] -= 2e-6; b = L(W1, W2); W[idx] += 1e-6
                num[idx] = (a - b) / 2e-6
            self.assertLess(np.abs(num - g).max() / np.abs(num).max(), 1e-5)

    @unittest.skipUnless(os.path.exists(REC), "raw records not present")
    def test_reproduce(self):
        want = {("HMMShard+TH", "100/8 h=20"), ("HMMShard-high+TH", "on-off 2"), ("GNN-OSS+TH", "50/4 h=10"),
                ("FT-DPP+TH", "200/8 h=40"), ("FT-DPP-half+TH", "30%"), ("Trust-Safe-CST-RB+TH", "sigma=0.10")}
        seen = set()
        with open(REC) as fh:
            lines = fh.readlines()
        for line in lines:
            r = json.loads(line)
            k = (r["agent"], r["tag"])
            if k in want and k not in seen and r["seed"] == 1200:
                seen.add(k)
                res = sim3.run(Config(**r["kw"]), r["agent"])
                for a, b in zip(res["rows"], r["rows"]):
                    for f in b:
                        if f not in SKIP:
                            self.assertEqual(a[f], b[f], (k, f))
        self.assertEqual(seen, want)


if __name__ == "__main__":
    unittest.main(verbosity=2)
