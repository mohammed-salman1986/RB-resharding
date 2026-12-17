"""Tests of the rb-adaptive-memory branch (V15 action plan, section 4).   python3 -m unittest tests_v3.test_memory
Unit: constant trust, sudden drop, recovery after a transient error, repeated attacks, a value exactly at the
threshold, 0 <= G_eff <= S, persistent suspicion does not raise the onset counter every cycle, fixed weight.
Integration: memory off reproduces the stored v15 item-02 records exactly; with memory on, shard sizes never
change and every RB decision reaches the repair floor V_min = max(0, H - C) of the proof, also when infeasible."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np                                    # noqa: E402

from hdshard.agents.safety import caps_of             # noqa: E402
from hdshard.config import Config                     # noqa: E402
from hdshard_v3 import bounds as B                    # noqa: E402
from hdshard_v3 import sim3                           # noqa: E402
from hdshard_v3.sim3 import TrustMemory               # noqa: E402

THR = 0.67


def feed(seq, mode="adaptive"):
    m = TrustMemory({"mode": mode}, THR)
    out = [m.step(np.array([s])) for s in seq]
    return m, [float(g[0]) for g, _ in out], [float(a[0]) for _, a in out]


class Unit(unittest.TestCase):
    def test_constant(self):
        for v in (0.9, 0.3, THR):
            m, g, a = feed([v] * 30)
            self.assertTrue(np.allclose(g, v)); self.assertEqual(float(m.R[0]), 0.0); self.assertEqual(max(a), 0.0)

    def test_sudden_drop_not_raised(self):
        m, g, a = feed([0.9] * 10 + [0.3] * 5)
        self.assertTrue(np.allclose(g[10:], 0.3))               # S < L: memory never raises trust
        self.assertAlmostEqual(float(m.R[0]), sum(0.95 ** k for k in range(5)) * 0 + 0.95 ** 4, places=12)

    def test_recovery_after_transient_error(self):
        m, g, a = feed([0.9] * 10 + [0.3] + [0.9] * 20)
        self.assertLess(g[12], 0.9)                             # recovery is slowed after one onset
        self.assertAlmostEqual(a[11], 0.5 * min(1, 0.95 / 2))
        self.assertGreater(g[30], g[12])                        # and fades as L catches up and R decays

    def test_repeated_attacks_capped(self):
        seq = ([0.9] * 3 + [0.3] * 3) * 20
        m, g, a = feed(seq)
        self.assertLessEqual(max(a), 0.5 + 1e-12)
        self.assertAlmostEqual(max(a), 0.5)
        self.assertGreater(float(m.R[0]), 2.0)

    def test_exactly_at_threshold_is_not_suspicion(self):
        m, g, a = feed([0.9, THR, 0.9, THR, 0.9])
        self.assertEqual(float(m.R[0]), 0.0)
        m, g, a = feed([0.9, THR - 1e-9, 0.9])
        self.assertAlmostEqual(float(m.R[0]), 0.95, places=12)

    def test_bounds_random(self):
        rng = np.random.default_rng(1)
        for mode in ("adaptive", "fixed"):
            m = TrustMemory({"mode": mode}, THR)
            for _ in range(200):
                S = rng.uniform(0, 1, 50)
                G, a = m.step(S)
                self.assertTrue(np.all(G >= 0) and np.all(G <= S + 1e-15))
                self.assertTrue(np.all((a >= 0) & (a <= 0.5)))

    def test_persistent_suspicion_counts_once(self):
        m, g, a = feed([0.9] + [0.3] * 40)
        self.assertAlmostEqual(float(m.R[0]), 0.95 ** 39, places=12)

    def test_fixed_weight(self):
        m, g, a = feed([0.5] * 5 + [0.9] * 5, mode="fixed")
        self.assertTrue(all(x == 0.5 for x in a))
        L = 0.5
        for _ in range(5):
            L = 0.95 * L + 0.05 * 0.9
        self.assertAlmostEqual(g[-1], 0.9 - 0.5 * (0.9 - L))


class Integration(unittest.TestCase):
    def test_off_equals_v15(self):
        path = os.path.join(HERE, "revision", "02_onoff", "confirm_onoff.jsonl")
        if not os.path.exists(path):
            self.skipTest("item-02 records not present")
        want = {}
        for l in open(path):
            r = json.loads(l)
            if r["tag"] == "B_p8_startON" and r["seed"] in (400, 417) and r["agent"] in ("Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH"):
                want[(r["seed"], r["agent"])] = r
        self.assertEqual(len(want), 4)
        for (seed, agent), r in want.items():
            got = sim3.run(Config(**r["kw"]), agent)["rows"]
            for x, y in zip(r["rows"], got, strict=True):
                for k, v in x.items():
                    if k in ("decide_s", "train_s", "train_cpu_s", "infer_s"):
                        continue
                    self.assertEqual(v, y[k], (seed, agent, k))

    def test_sizes_and_repair_floor_with_memory(self):
        n_inf = 0
        for mode in ("adaptive", "fixed"):
            for kw in (dict(onoff_period=8), dict(trust_noise=0.10), dict(h=30)):
                for seed in (1, 2):
                    base = dict(N=100, D=8, h=20, seed=seed, cycles=20)
                    base.update(kw)
                    cfg = Config(**base, extra={"trust_memory": {"mode": mode}})
                    rows = sim3.run(cfg, "Trust-Safe-CST-RB+TH", diag=True)["rows"]
                    n0 = sorted(rows[0]["shard_n"])
                    for r in rows:
                        self.assertEqual(sorted(r["shard_n"]), n0)
                        if not r["triggered"]:
                            continue
                        H = np.array(r["shard_H"]); caps = caps_of(np.array(r["shard_n"]), int(r["log_m"]))
                        V = int(np.maximum(0, H - caps).sum())
                        self.assertEqual(V, B.v_min(int(H.sum()), caps))
                        n_inf += V > 0
        self.assertGreater(n_inf, 0)      # the 30% runs include infeasible decisions


if __name__ == "__main__":
    unittest.main(verbosity=2)
