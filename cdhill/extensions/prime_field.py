"""Section 7.2 -- the prime-field cipher family {H_p} (Definition 14).

Z_26 is replaced by GF(p); round keys use phi_p(t) = 1 + min(floor((p-1)t), p-2)
(never 0, so D_n is invertible) and psi_p(t) = floor(p t) mod p.
"""

from __future__ import annotations

import math
from fractions import Fraction

from .. import modular as mz
from ..cipher import BaseSchedule, CDHillCipher, DiagonalRoundKey
from ..contraction import AffineContraction
from ..quantizers import prime_field_quantizers


def make_prime_field_cipher(p: int, K, A, b, x0, horizon=None) -> CDHillCipher:
    q = prime_field_quantizers(p)
    T = AffineContraction(A, b)
    return CDHillCipher(K, BaseSchedule(T, x0, horizon), DiagonalRoundKey(q))


def gl4_order(p: int) -> int:
    return mz.gl_order_prime_field(4, p)


def gl_bits(n: int, p: int) -> float:
    return math.log2(mz.gl_order_prime_field(n, p))


def phi_p_never_zero(p: int, samples: int = 2000) -> bool:
    """phi_p(t) in {1, ..., p-1} on a fine rational grid including the endpoints
    and every cell boundary (exhaustive over boundaries)."""
    q = prime_field_quantizers(p)
    pts = {Fraction(i, samples) for i in range(samples + 1)}
    pts |= {Fraction(j, p - 1) for j in range(p)}
    return all(1 <= q.diag_fn(t) <= p - 1 for t in pts)
