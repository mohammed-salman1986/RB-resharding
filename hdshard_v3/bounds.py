"""Item 04 of the expert report: repair floor and the exact over-limit condition.

Notation (per shard k, one cycle): n_k size, f_k = floor((n_k-1)/3), s_i = 1[G_i < rho_t] suspect flag,
H_k suspects, A_k true attackers, FP_k honest suspects (false positives), FN_k attackers that are not
suspects (false negatives / missed). Always A_k = H_k - FP_k + FN_k.

* exact condition: the shard is over the true fault limit  <=>  H_k - FP_k + FN_k > f_k.
* at H_k = f_k:     over-limit  <=>  FN_k > FP_k.
  (v14 p. 22 said "a shard at f suspects with one undetected attacker exceeds the limit"; that is
   only true if it holds no false positive; the reviewer found 6 counter-examples in 23 cases.)
* repair floor: with sizes fixed, H = sum_k H_k and C = sum_k c_k (c_k = max(f_k - m, 0)),
  every allocation has V >= V_min = max(0, H - C); repair reaches exactly V_min with
  swaps_min = V(x0) - V_min swaps, and no swap sequence is shorter.
"""
from __future__ import annotations

import numpy as np

from hdshard.env import f_intra


def v_min(H_total: int, caps) -> int:
    """Lowest violation any allocation with these shard capacities can reach."""
    return max(0, int(H_total) - int(np.sum(caps)))


def min_repair_swaps(V0: int, H_total: int, caps) -> int:
    return int(V0) - v_min(H_total, caps)


def shard_counts(alloc: np.ndarray, suspect: np.ndarray, attacker: np.ndarray, D: int) -> dict:
    """Per-shard n, f, H, A, FP, FN for one allocation."""
    bc = lambda m: np.bincount(alloc[m], minlength=D)
    n = np.bincount(alloc, minlength=D)
    return dict(n=n, f=f_intra(n), H=bc(suspect), A=bc(attacker), FP=bc(suspect & ~attacker),
                FN=bc(attacker & ~suspect))


def exact_over(H, FP, FN, f) -> np.ndarray:
    """True fault limit exceeded (identical to A > f, written in observed + error terms)."""
    return (np.asarray(H) - np.asarray(FP) + np.asarray(FN)) > np.asarray(f)


def old_condition(H, FN, f) -> np.ndarray:
    """The v14 p. 22 statement: 'H_k = f(n_k) and at least one undetected attacker => over-limit'."""
    return (np.asarray(H) == np.asarray(f)) & (np.asarray(FN) >= 1)


def at_limit_condition(H, FP, FN, f) -> np.ndarray:
    """Corrected statement for shards at the limit: H_k = f_k and FN_k > FP_k."""
    return (np.asarray(H) == np.asarray(f)) & (np.asarray(FN) > np.asarray(FP))
