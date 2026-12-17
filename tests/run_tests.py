"""Deterministic regression tests for the v2-audited code (modification spec, step 5).
Run from anywhere with one command:   python3 tests/run_tests.py
Every test uses fixed seeds; the whole file takes about one to two minutes on one core."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np                                    # noqa: E402

import hdshard.sim as S                               # noqa: E402
import resultsio as rio                               # noqa: E402
from hdshard.agents import safety as SF               # noqa: E402
from hdshard.agents.base import AllocState, Obs       # noqa: E402
from hdshard.config import Config                     # noqa: E402
from hdshard.env import Network, f_intra, random_balanced  # noqa: E402
from hdshard.version import CODE_VERSION              # noqa: E402

RB = "Trust-Safe-CST-RB+TH"


def random_state(seed, N=60, D=4, n_susp=10, concentrate=True, legacy=False):
    """A random allocation with symmetric traffic and n_susp suspects (trust below rho_t)."""
    rng = np.random.default_rng(seed)
    c = Config(N=N, D=D, h=n_susp, seed=seed, legacy_v1=legacy)
    alloc = random_balanced(N, D, rng)
    G = rng.uniform(c.rho_t + 0.01, 1.0, N)
    if concentrate:                                    # put the suspects in as few shards as possible
        susp = np.argsort(alloc, kind="stable")[:n_susp]
    else:
        susp = rng.choice(N, n_susp, replace=False)
    G[susp] = rng.uniform(0.0, c.rho_t - 0.01, n_susp)
    phi = rng.gamma(2.0, 3.0, (N, N))
    phi = np.triu(phi, 1)
    phi = phi + phi.T
    return c, alloc, G, phi


def intra(st):
    return st.T[np.arange(st.c.N), st.alloc].sum() / 2.0


class SwapLoss(unittest.TestCase):
    """The pre-swap loss formula used by _balance equals the directly computed loss of intra-shard traffic."""

    def test_formula(self):
        for seed in range(20):
            c, alloc, G, phi = random_state(seed)
            st = AllocState(c, alloc, alloc, G, phi)
            rng = np.random.default_rng(seed)
            for _ in range(20):
                i, j = rng.choice(c.N, 2, replace=False)
                a, b = int(st.alloc[i]), int(st.alloc[j])
                if a == b:
                    continue
                formula = st.T[i, a] - st.T[i, b] + st.T[j, b] - st.T[j, a] + 2 * st.phi[i, j]
                before = intra(st)
                st.move(i, b); st.move(j, a)
                direct = before - intra(st)
                legacy = st.T[i, a] - st.T[i, b] + st.T[j, b] - st.T[j, a] + 2 * st.phi[i, j]   # v1: after the swap
                st.move(i, a); st.move(j, b)
                self.assertAlmostEqual(formula, direct, places=6)
                # documents the v1 error: the same formula evaluated after the swap is off by 4*phi_ij
                self.assertAlmostEqual(legacy, direct + 4 * phi[i, j], places=6)


class TrafficIndependence(unittest.TestCase):
    """For one seed every method faces the same transaction matrices (separate tx / vote streams)."""

    def _hashes(self, agent, legacy=False):
        seen = []
        orig = Network.gen_tx

        def rec(net):
            phi = orig(net)
            seen.append(hashlib.sha256(phi.tobytes()).hexdigest())
            return phi
        Network.gen_tx = rec
        try:
            S.run(Config(N=50, D=4, h=10, cycles=6, seed=100, legacy_v1=legacy), agent)
        finally:
            Network.gen_tx = orig
        return seen

    def test_same_tx(self):
        ref = self._hashes("Random")
        self.assertEqual(len(ref), 7)
        for a in ("Trust-based", RB, "SDE+TH", "Trust-Safe-CST+TH"):
            self.assertEqual(self._hashes(a), ref, a)


class Repair(unittest.TestCase):
    """Feasible: final V = 0, number of swaps = initial V, shard sizes unchanged.
    Infeasible: flagged as such and V > 0 is kept (the constraint is never silently relaxed)."""

    def test_feasible(self):
        n = 0
        for seed in range(40):
            c, alloc, G, phi = random_state(seed, n_susp=12)
            st = AllocState(c, alloc, alloc, G, phi)
            m = SF.choose_margin(c, st.hr, st.sizes)
            V0, sizes0 = SF.violation(st, m), st.sizes.copy()
            info = SF.repair(st, m)
            np.testing.assert_array_equal(st.sizes, sizes0)
            np.testing.assert_array_equal(np.bincount(st.alloc, minlength=c.D), sizes0)
            if info["feasible"]:
                n += 1
                self.assertEqual(info["V"], 0.0)
                self.assertEqual(info["swaps"], V0)
        self.assertGreater(n, 30)

    def test_infeasible(self):
        c, alloc, G, phi = random_state(3, N=40, D=4, n_susp=16)     # capacity sum f(10) = 12 < 16
        st = AllocState(c, alloc, alloc, G, phi)
        m = SF.choose_margin(c, st.hr, st.sizes)
        self.assertEqual(m, 0)
        info = SF.repair(st, m)
        self.assertFalse(info["feasible"])
        self.assertGreater(info["V"], 0)
        self.assertEqual(info["V"], st.hr.sum() - f_intra(st.sizes).sum())   # least possible violation


class InfeasibleKept(unittest.TestCase):
    """Infeasible cycles are logged (feasible=False) and still produce a cycle row (kept in the means)."""

    def test_logged_and_kept(self):
        cap = {}
        orig = S._loop

        def loop(*a, **k):
            cap["agent"] = k["agent"]
            return orig(*a, **k)
        S._loop = loop
        try:
            res = S.run(Config(N=100, D=8, h=30, cycles=12, seed=100), RB)
        finally:
            S._loop = orig
        log = cap["agent"].log
        self.assertEqual(len(res["rows"]), 12)
        self.assertTrue(any(not x["feasible"] for x in log), "expected infeasible cycles at h=30")
        self.assertEqual(len(log), sum(r["triggered"] for r in res["rows"]))
        self.assertTrue(all(np.isfinite(r["throughput"]) for r in res["rows"]))


class RiskBalancing(unittest.TestCase):
    """Each accepted balancing swap never raises V and strictly lowers max_k L_k/f_k;
    the CST phase never pushes the ratio above the bound left by balancing."""

    def test_balance_steps(self):
        steps = 0
        for seed in range(30):
            c, alloc, G, phi = random_state(seed, n_susp=8, concentrate=False)
            st = AllocState(c, alloc, alloc, G, phi)
            m = SF.choose_margin(c, st.hr, st.sizes)
            SF.repair(st, m)
            w = SF.risk_weights(G, st.hr > 0, c.rho_t)
            fk = np.maximum(f_intra(st.sizes), 1)
            ratio = lambda al: float((np.bincount(al, weights=w, minlength=c.D) / fk).max())
            for _ in range(c.N):
                V0, r0 = SF.violation(st, m), ratio(st.alloc)
                if SF._balance(st, w, fk, m, ratio, max_iter=1) == 0:
                    break
                steps += 1
                self.assertLessEqual(SF.violation(st, m), V0)
                self.assertLess(ratio(st.alloc), r0)
        self.assertGreater(steps, 20)

    def test_cst_respects_bound(self):
        bounds = []
        orig = SF._balance

        def wrapped(st, w, fk, m, ratio, max_iter=None):
            n = orig(st, w, fk, m, ratio, max_iter)
            bounds.append((ratio(st.alloc), w, fk))
            return n
        SF._balance = wrapped
        try:
            for seed in range(15):
                c, alloc, G, phi = random_state(seed, n_susp=8, concentrate=False)
                ag = SF.TrustSafeCST(c, np.random.default_rng(seed), risk="balance")
                new = ag.reshard(Obs(c, alloc, G, phi))
                bound, w, fk = bounds[-1]
                final = float((np.bincount(new, weights=w, minlength=c.D) / fk).max())
                self.assertLessEqual(final, bound + 1e-9)
                self.assertEqual(SF.violation(AllocState(c, new, alloc, G, phi), ag.log[-1]["m"]) <=
                                 SF.violation(AllocState(c, alloc, alloc, G, phi), ag.log[-1]["m"]), True)
        finally:
            SF._balance = orig


class GroundTruthHidden(unittest.TestCase):
    """Allocation methods receive dishonest=None; only the Fed (attacker-simulation) agents get it."""

    def test_obs(self):
        seen = {}
        orig = S.Obs

        def spy(*a, **k):
            o = orig(*a, **k)
            seen.setdefault(spy.agent, []).append(o.dishonest)
            return o
        S.Obs = spy
        try:
            for a in ("Random", "Trust-based", RB, "SDE+TH", "TBSD-GA+TH", "HD-Shard-Full+TH", "HD-Shard-Fed"):
                spy.agent = a
                S.run(Config(N=16, D=2, h=3, cycles=2, seed=1, epochs=1), a)
        finally:
            S.Obs = orig
        for a, v in seen.items():
            if "Fed" in a:
                self.assertTrue(all(x is not None for x in v), a)
            else:
                self.assertTrue(all(x is None for x in v), a)


class Legacy(unittest.TestCase):
    """legacy_v1 reproduces a stored v1 record exactly, and v1 records are refused by the table preflight."""

    def test_reproduces_v1(self):
        kw = dict(N=50, D=4, h=10, cycles=12, seed=100)
        old = None
        with open(os.path.join(HERE, "results_v1", "stage6_final.jsonl")) as fh:
            for line in fh:
                r = json.loads(line)
                if r["agent"] == RB and r["kw"] == kw and r["status"] == "ok":
                    old = r
        self.assertIsNotNone(old)
        res = S.run(Config(**kw, legacy_v1=True), RB)
        for a, b in zip(res["rows"], old["rows"]):
            for f in ("throughput", "corrupted_frac", "moved", "cst_ratio"):
                self.assertEqual(a[f], b[f], f)

    def test_v1_blocked(self):
        tmp = tempfile.mkdtemp()
        saved = rio.RAW
        try:
            src = os.path.join(saved, "stage7_smart200.jsonl")
            with open(src) as fh:
                recs = [json.loads(l) for l in fh if l.strip()]
            rio.RAW = tmp
            dst = os.path.join(tmp, "stage7_smart200.jsonl")
            # 1) intact copy passes
            with open(dst, "w") as fh:
                fh.write("".join(json.dumps(r) + "\n" for r in recs))
            rio.preflight(["stage7_smart200"])
            # 2) one record from v1 (legacy cfg, old version) -> refused
            bad = copy.deepcopy(recs)
            cfg = json.loads(bad[0]["cfg"]); cfg["legacy_v1"] = True
            bad[0]["cfg"] = json.dumps(cfg); bad[0]["code_version"] = "v1-legacy"
            with open(dst, "w") as fh:
                fh.write("".join(json.dumps(r) + "\n" for r in bad))
            with self.assertRaises(rio.PreflightError):
                rio.preflight(["stage7_smart200"])
            # 3) a missing run -> refused
            with open(dst, "w") as fh:
                fh.write("".join(json.dumps(r) + "\n" for r in recs[1:]))
            with self.assertRaises(rio.PreflightError):
                rio.preflight(["stage7_smart200"])
            # 4) a missing file -> refused
            os.remove(dst)
            with self.assertRaises(rio.PreflightError):
                rio.preflight(["stage7_smart200"])
        finally:
            rio.RAW = saved
            shutil.rmtree(tmp)
        self.assertEqual(CODE_VERSION, "v2-audited")


if __name__ == "__main__":
    unittest.main(verbosity=2)
