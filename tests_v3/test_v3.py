"""Regression tests of the v3 revision code.   python3 tests_v3/test_v3.py
1. sim3.run reproduces hdshard.sim.run (v2) row by row when no v3 switch is set.
2. RBVariant with default switches == RB, with balance/cap off == Hybrid.
3. Reviewer's exploratory records (audit companion) are reproduced: shuffled weights (stream [seed,10101])
   and the 45-decision extension.
4. Item 04: exact over-limit condition, the corrected at-limit statement (FN = FP vs FN > FP), and the
   repair floor V_min = max(0, H - C) with swaps = V(x0) - V_min, including infeasible starts."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np                                           # noqa: E402

from hdshard import sim as S                                 # noqa: E402
from hdshard.agents.base import AllocState                   # noqa: E402
from hdshard.agents.safety import caps_of, choose_margin, repair, violation  # noqa: E402
from hdshard.config import Config                            # noqa: E402
from hdshard.env import f_intra, random_balanced             # noqa: E402
from hdshard_v3 import bounds as B                           # noqa: E402
from hdshard_v3 import sim3                                  # noqa: E402

AUDIT = os.path.join(HERE, "revision", "01_reference", "audit_data")
SKIP = {"train_s", "train_cpu_s", "infer_s"}


def same_rows(a, b):
    for x, y in zip(a, b, strict=True):
        for k in y:
            if k in SKIP:
                continue
            vx, vy = x[k], y[k]
            if isinstance(vy, float) and np.isnan(vy):
                assert np.isnan(vx), k
            else:
                assert vx == vy, (k, vx, vy)


class Sim3EqualsV2(unittest.TestCase):
    def test_rows(self):
        cases = [(dict(N=100, D=8, h=20, cycles=12, seed=200, onoff_period=8), a)
                 for a in ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "Trust-based", "SDE+TH"]]
        cases += [(dict(N=100, D=8, h=20, cycles=12, seed=101, trust_noise=0.1), "Trust-Safe-CST-RB+TH"),
                  (dict(N=50, D=4, h=10, cycles=12, seed=3), "Trust-Safe-CST-RB+TH"),
                  (dict(N=100, D=8, h=30, cycles=12, seed=7), "TBSD-GA+TH")]
        for kw, a in cases:
            same_rows(sim3.run(Config(**kw), a)["rows"], S.run(Config(**kw), a)["rows"])


class VariantsEqualV2(unittest.TestCase):
    def test_rb_and_hybrid(self):
        for kw in [dict(onoff_period=8), dict(trust_noise=0.1), dict(onoff_period=2), dict(h=30), {}]:
            for seed in (100, 205):
                c = dict(N=100, D=8, h=20, cycles=12, seed=seed); c.update(kw)
                for v, ref in [("RBv-both+TH", "Trust-Safe-CST-RB+TH"), ("RBv-exp+TH", "Trust-Safe-CST-RB+TH"),
                               ("RBv-none+TH", "Trust-Safe-CST+TH")]:
                    a = sim3.run(Config(**c), v)["rows"]
                    b = S.run(Config(**c), ref)["rows"]
                    self.assertEqual([r["corrupted"] for r in a], [r["corrupted"] for r in b])
                    self.assertEqual([r["moved"] for r in a], [r["moved"] for r in b])
                    self.assertEqual([r["throughput"] for r in a], [r["throughput"] for r in b])


class ReviewerRecords(unittest.TestCase):
    def test_shuffled_and_binary(self):
        rows = [json.loads(l) for l in open(os.path.join(AUDIT, "weight.jsonl")).read().splitlines()]
        case = {"p8": dict(onoff_period=8), "n1": dict(trust_noise=0.1), "p2": dict(onoff_period=2),
                "n05": dict(trust_noise=0.05)}
        name = {"shuffled": "RBv-shuffledR+TH", "binary": "RBv-binary+TH"}
        picked = [r for r in rows if r[0] in (200, 213, 104)]
        self.assertGreater(len(picked), 10)
        for seed, cs, kind, counts, thr, trig, mv in picked:
            out = sim3.run(Config(N=100, D=8, h=20, cycles=12, seed=seed, **case[cs]), name[kind])["rows"][1:]
            self.assertEqual([r["corrupted"] for r in out], counts, (seed, cs, kind))
            self.assertAlmostEqual(float(np.mean([r["throughput"] for r in out])), thr, places=12)

    def test_extension(self):
        rows = [json.loads(l) for l in open(os.path.join(AUDIT, "extend.jsonl")).read().splitlines()]
        name = {"Trust-Safe-CST-RB+TH": "Trust-Safe-CST-RB+TH", "binary": "RBv-binary+TH",
                "Trust-Safe-CST+TH": "Trust-Safe-CST+TH"}
        for seed, a, counts, thr, mv in [r for r in rows if r[0] in (200, 207) and r[1] in name]:
            out = sim3.run(Config(N=100, D=8, h=20, cycles=45, seed=seed, onoff_period=8), name[a])["rows"]
            self.assertEqual([r["corrupted"] for r in out], counts, (seed, a))


class ExactCondition(unittest.TestCase):
    def test_identity_and_at_limit(self):
        # shard of 10 nodes: f = 3
        f = np.array([3, 3, 3])
        H = np.array([3, 3, 3])
        FP = np.array([1, 1, 0])
        FN = np.array([1, 2, 1])
        A = H - FP + FN                                      # true attackers: 3, 4, 4
        self.assertEqual(B.exact_over(H, FP, FN, f).tolist(), [False, True, True])
        self.assertEqual(B.old_condition(H, FN, f).tolist(), [True, True, True])   # old: wrong for shard 0
        self.assertEqual(B.at_limit_condition(H, FP, FN, f).tolist(), (A > f).tolist())

    def test_reviewer_example(self):
        # committee suspects 3 nodes, one of them honest, and misses one attacker: true count 3 = f
        self.assertFalse(B.exact_over(3, 1, 1, 3))
        self.assertTrue(B.exact_over(3, 1, 2, 3))          # FN > FP

    def test_random_allocations(self):
        rng = np.random.default_rng(4)
        for _ in range(500):
            N, D = 60, 4
            alloc = random_balanced(N, D, rng)
            att = rng.random(N) < 0.2
            sus = np.where(rng.random(N) < 0.8, att, rng.random(N) < 0.1)
            sc = B.shard_counts(alloc, sus, att, D)
            np.testing.assert_array_equal(B.exact_over(sc["H"], sc["FP"], sc["FN"], sc["f"]), sc["A"] > sc["f"])
            lim = sc["H"] == sc["f"]
            np.testing.assert_array_equal(B.at_limit_condition(sc["H"], sc["FP"], sc["FN"], sc["f"])[lim],
                                          (sc["A"] > sc["f"])[lim])


class RepairFloor(unittest.TestCase):
    def test_feasible_and_infeasible(self):
        seen_inf = seen_feas = 0
        for seed in range(300):
            rng = np.random.default_rng(seed)
            N, D = 60, 4
            c = Config(N=N, D=D, seed=seed)
            alloc = random_balanced(N, D, rng)
            n_s = int(rng.integers(5, 30))                  # up to more suspects than the capacity (C = 4*4 = 16 for m=0)
            G = rng.uniform(c.rho_t + 0.01, 1.0, N)
            idx = np.argsort(alloc, kind="stable")[:n_s] if seed % 2 else rng.choice(N, n_s, replace=False)
            G[idx] = rng.uniform(0, c.rho_t - 0.01, n_s)
            phi = rng.gamma(2.0, 3.0, (N, N)); phi = np.triu(phi, 1); phi = phi + phi.T
            st = AllocState(c, alloc, alloc, G, phi)
            m = choose_margin(c, st.hr, st.sizes)
            V0 = violation(st, m)
            caps = caps_of(st.sizes, m)
            vmin = B.v_min(int(st.hr.sum()), caps)
            info = repair(st, m)
            self.assertEqual(info["V"], vmin)
            self.assertEqual(info["swaps"], B.min_repair_swaps(V0, int(st.hr.sum()), caps))
            if vmin > 0:
                seen_inf += 1
            else:
                seen_feas += 1
        self.assertGreater(seen_inf, 20)
        self.assertGreater(seen_feas, 20)


if __name__ == "__main__":
    unittest.main(verbosity=2)
