"""python3 tests_v3/test_stats.py : DP exact Wilcoxon == the paper's enumeration (analyze.wilcoxon_exact) for n <= 20."""
import os, sys, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import numpy as np                                    # noqa: E402
from analyze import wilcoxon_exact as enum_exact      # noqa: E402
from hdshard_v3.stats import wilcoxon_exact           # noqa: E402


class Same(unittest.TestCase):
    def test_random_with_ties_and_zeros(self):
        rng = np.random.default_rng(1)
        for t in range(300):
            n = int(rng.integers(1, 17))
            a = rng.integers(0, 6, n) * 0.5 if t % 2 else rng.normal(size=n)
            b = rng.integers(0, 6, n) * 0.5 if t % 2 else rng.normal(size=n)
            self.assertEqual(wilcoxon_exact(a, b)[0], enum_exact(a, b)[0])
            self.assertAlmostEqual(wilcoxon_exact(a, b)[1], enum_exact(a, b)[1], places=12)

    def test_n20(self):
        rng = np.random.default_rng(2)
        a, b = rng.normal(size=20), rng.normal(size=20)
        self.assertAlmostEqual(wilcoxon_exact(a, b)[1], enum_exact(a, b)[1], places=12)


if __name__ == "__main__":
    unittest.main(verbosity=1)
