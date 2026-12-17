"""Minimal numpy MLP + Adam (no PyTorch, so it runs unchanged on a Raspberry Pi)."""
from __future__ import annotations

import numpy as np


class MLP:
    def __init__(self, sizes, rng: np.random.Generator, lr: float = 1e-3, out_scale: float = 1.0):
        self.W, self.b = [], []
        for i, (a, o) in enumerate(zip(sizes[:-1], sizes[1:])):
            s = np.sqrt(2.0 / a) * (out_scale if i == len(sizes) - 2 else 1.0)
            self.W.append((rng.standard_normal((a, o)) * s).astype(np.float32))
            self.b.append(np.zeros(o, dtype=np.float32))
        self.lr = lr
        self.t = 0
        self.m = [np.zeros_like(p) for p in self.params()]
        self.v = [np.zeros_like(p) for p in self.params()]

    def params(self):
        return self.W + self.b

    def n_params(self) -> int:
        return int(sum(p.size for p in self.params()))

    def nbytes(self) -> int:
        """Weights + Adam moments (what must be held in memory while training)."""
        return int(sum(p.nbytes for p in self.params()) * 3)

    def copy_from(self, other: "MLP") -> None:
        for p, q in zip(self.params(), other.params()):
            p[...] = q

    def forward(self, x: np.ndarray, keep: bool = False):
        h = x.astype(np.float32)
        cache = [h]
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            h = h @ W + b
            if i < len(self.W) - 1:
                h = np.maximum(h, 0)
            cache.append(h)
        return (h, cache) if keep else h

    def backward(self, cache, gout: np.ndarray):
        """Return grads for all params given dL/d(output)."""
        gW, gb = [None] * len(self.W), [None] * len(self.W)
        g = gout.astype(np.float32)
        for i in reversed(range(len(self.W))):
            a = cache[i]
            gW[i] = a.T @ g
            gb[i] = g.sum(0)
            if i > 0:
                g = (g @ self.W[i].T) * (cache[i] > 0)
        return gW + gb

    def step(self, grads, clip: float = 10.0) -> None:
        tot = np.sqrt(sum(float((g * g).sum()) for g in grads))
        scale = min(1.0, clip / (tot + 1e-8))
        self.t += 1
        b1, b2 = 0.9, 0.999
        lr = self.lr * np.sqrt(1 - b2 ** self.t) / (1 - b1 ** self.t)
        for p, g, m, v in zip(self.params(), grads, self.m, self.v):
            g = g * scale
            m *= b1
            m += (1 - b1) * g
            v *= b2
            v += (1 - b2) * g * g
            p -= (lr * m / (np.sqrt(v) + 1e-8)).astype(np.float32)
