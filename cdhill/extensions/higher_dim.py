"""Section 7.7 -- arbitrary block size b >= 2 (Proposition 27).

The base cipher in :mod:`cdhill.cipher` is already dimension-agnostic; this
module provides random instance generators used to verify correctness and the
KPA identity (10) for several b.
"""

from __future__ import annotations

import random
from fractions import Fraction

from .. import modular as mz
from ..cipher import CDHillCipher
from ..contraction import diag_frac


def random_invertible(b: int, m: int, rng: random.Random) -> mz.Matrix:
    while True:
        K = mz.as_matrix([[rng.randrange(m) for _ in range(b)] for _ in range(b)])
        if mz.is_invertible_mod(K, m):
            return K


def random_diagonal_instance(b: int, rng: random.Random, grid: int = 10**6):
    """Random diagonal contraction satisfying Lemma 2 coordinate-wise."""
    a = [Fraction(rng.randrange(3 * grid // 10, 95 * grid // 100 + 1), grid) for _ in range(b)]
    k = max(a)
    bb = [(1 - k) * Fraction(rng.randrange(grid + 1), grid) for _ in range(b)]
    x0 = [Fraction(rng.randrange(grid + 1), grid) for _ in range(b)]
    return diag_frac(a), bb, x0


def random_cipher(b: int, rng: random.Random, horizon="auto") -> CDHillCipher:
    K = random_invertible(b, 26, rng)
    A, bb, x0 = random_diagonal_instance(b, rng)
    return CDHillCipher.base(K, A, bb, x0, horizon=horizon)
