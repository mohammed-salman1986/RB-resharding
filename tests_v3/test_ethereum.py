"""Mandatory tests of the Ethereum-traffic switch (expert spec, page 5). They use a small synthetic trace file, so
they run without the raw data; test_real_windows checks the prepared windows when they exist."""
import glob
import os
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from hdshard.config import Config            # noqa: E402
from hdshard_v3 import sim3, trace as T      # noqa: E402

RB, HY = "Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH"


def fake_trace(N, W, seed=0, density=0.15):
    r = np.random.default_rng(seed)
    B = np.zeros((W, N, N), dtype=np.int64)
    for k in range(W):
        m = r.poisson(3.0, (N, N)) * (r.random((N, N)) < density)
        B[k] = T.symmetric_matrix(np.triu(m, 1))
    return B


class Ethereum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.N, cls.cyc = 40, 6
        cls.path = os.path.join(cls.tmp, "t.npz")
        np.savez(cls.path, B=fake_trace(cls.N, cls.cyc + 1))

    def cfg(self, seed=3, path=None, mode="calibrated", **kw):
        return Config(N=self.N, D=4, h=8, seed=seed, cycles=self.cyc,
                      extra=dict(traffic_source="ethereum", trace_npz=path or self.path, trace_scale=2.5,
                                 trace_mode=mode), **kw)

    def test_toy_symmetric_volume(self):
        rows = np.array([[7, 9, 0, 1, 0], [7, 9, 0, 1, 1], [7, 9, 0, 1, 2], [9, 7, 0, 2, 0], [9, 7, 0, 2, 1]])
        B = T.symmetric_matrix(T.directed_counts(rows, np.array([7, 9]), np.array([1, 0])))
        self.assertEqual(B[0, 1], 5); self.assertEqual(B[1, 0], 5); self.assertEqual(np.triu(B, 1).sum(), 5)

    def test_cleaning_counts(self):
        rows = np.array([[1, 2, 10, 5, 0], [1, 2, 10, 5, 0], [3, 3, 10, 5, 1], [-1, 2, 10, 5, 2], [2, 1, 11, 6, 0]])

        class Tr(T.Trace):
            def files_for(self, a, b): return ["x"]
            def _get(self, name): return rows, 1
        r, st = Tr("", []).read_window(0, 100)
        self.assertEqual(st["duplicate_event"], 1); self.assertEqual(st["self_transfer"], 1)
        self.assertEqual(st["missing_address"], 1); self.assertEqual(st["corrupt_in_files"], 1)
        self.assertEqual(len(r), 2)                       # repeated contact between two addresses kept (1->2, 2->1)

    def test_traffic_matrix_properties_and_single_injection(self):
        net = sim3.Network3(self.cfg(mode="raw"), np.random.default_rng(3))
        B = np.load(self.path)["B"]
        d = net.dishonest
        for k in range(self.cyc + 1):
            phi = net.gen_tx()
            self.assertEqual(phi.shape, (self.N, self.N))
            self.assertTrue(np.allclose(phi, phi.T) and (np.diag(phi) == 0).all() and np.isfinite(phi).all() and (phi >= 0).all())
            bb = np.outer(d, d); np.fill_diagonal(bb, False)
            self.assertTrue(np.allclose(phi[bb], B[k][bb] + 12.0))          # spam added exactly once
            self.assertTrue(np.allclose(phi[~bb], B[k][~bb]))
        self.assertEqual(net.spam_injections, self.cyc + 1)
        net = sim3.Network3(self.cfg(), np.random.default_rng(3))
        for _ in range(self.cyc + 1):
            phi = net.gen_tx()
            self.assertTrue(np.allclose(phi, phi.T) and (np.diag(phi) == 0).all() and (phi >= 0).all())

    def test_same_external_inputs_for_all_methods(self):
        res = [sim3.run(self.cfg(), a) for a in (RB, HY, "Random", "Trust-based")]
        for r in res[1:]:
            self.assertEqual([x["phi_sha"] for x in r["rows"]], [x["phi_sha"] for x in res[0]["rows"]])
            for f in ("phi0_sha", "dish_sha", "alloc0_sha"):
                self.assertEqual(r["rows"][0][f], res[0]["rows"][0][f])

    def test_no_future_leakage(self):
        t = 3                                             # change only the window that evaluates decision t
        B = np.load(self.path)["B"].copy()
        B[t + 1] = fake_trace(self.N, 1, seed=99, density=0.5)[0]
        p2 = os.path.join(self.tmp, "t2.npz"); np.savez(p2, B=B)
        for a in (RB, HY):
            r1, r2 = sim3.run(self.cfg(), a), sim3.run(self.cfg(path=p2), a)
            for c in range(t + 1):                        # decisions 0..t are identical
                for f in ("moved", "triggered", "reward"):
                    self.assertEqual(r1["rows"][c][f], r2["rows"][c][f])
            for c in range(t):                            # and so are their evaluations before window t+1
                self.assertEqual(r1["rows"][c]["throughput"], r2["rows"][c]["throughput"])
            self.assertNotEqual(r1["rows"][t]["phi_sha"], r2["rows"][t]["phi_sha"])

    def test_synthetic_default_has_no_new_fields(self):
        r = sim3.run(Config(N=self.N, D=4, h=8, seed=3, cycles=2), RB)
        self.assertNotIn("phi_sha", r["rows"][0])

    def test_real_windows(self):
        d = os.path.join(ROOT, "revision", "12_ethereum", "traces")
        files = sorted(glob.glob(os.path.join(d, "seed*_N*.npz")))
        if not files:
            self.skipTest("prepared windows not present")
        for f in files:
            B = np.load(f)["B"]
            self.assertEqual(B.ndim, 3); self.assertGreaterEqual(B.shape[0], 13)
            self.assertTrue((B == B.transpose(0, 2, 1)).all() and (B >= 0).all())
            self.assertTrue((np.diagonal(B, axis1=1, axis2=2) == 0).all())


if __name__ == "__main__":
    unittest.main()
