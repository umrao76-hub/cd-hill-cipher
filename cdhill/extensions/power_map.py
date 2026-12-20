"""Section 7.8 -- nonlinear power-map substitution over GF(p) (Definition 28).

    C_n = sigma_{e_n}(K_n P_n + v_n),  sigma_e(c) = c^e mod p,  gcd(e, p-1) = 1.

The layer is :class:`cdhill.cipher.PowerMapLayer`; this module adds analysis
helpers used by the verification suite.
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd

from .. import modular as mz
from ..cipher import BaseSchedule, CDHillCipher, DiagonalRoundKey, PowerMapLayer
from ..contraction import AffineContraction
from ..quantizers import prime_field_quantizers


def make_power_map_cipher(p: int, K, A, b, x0, horizon=None) -> CDHillCipher:
    return CDHillCipher(K, BaseSchedule(AffineContraction(A, b), x0, horizon),
                        DiagonalRoundKey(prime_field_quantizers(p)), PowerMapLayer(p))


def is_permutation(p: int, e: int) -> bool:
    return len({pow(c, e, p) for c in range(p)}) == p


def reachable_exponents(p: int) -> list[int]:
    """Distinct exponents (mod p-1) produced by Definition 28 over all start
    values e0 = 1 .. p-1."""
    layer = PowerMapLayer(p)
    out = set()
    for e0 in range(1, p):
        # x with 1 + floor((p-2)x) = e0
        x = Fraction(e0 - 1, p - 2) if e0 <= p - 1 else Fraction(1)
        _, e, _ = layer.exponent((min(x, Fraction(1)),))
        out.add(e % (p - 1))
    return sorted(out)


def fixed_points(p: int, e: int) -> list[int]:
    return [c for c in range(p) if pow(c, e, p) == c]


def additivity_counterexample(p: int, e: int):
    for a in range(p):
        for b in range(p):
            if pow((a + b) % p, e, p) != (pow(a, e, p) + pow(b, e, p)) % p:
                return a, b
    return None


def identity_exponent_starts(p: int) -> list[int]:
    """Start values e0 in 1..p-1 whose final exponent is congruent to 1 mod (p-1),
    i.e. sigma_e is the identity and the layer is linear for that block.

    e0 = 1 occurs when x_{n,1} < 1/(p-2); e0 = p-1 (x_{n,1} = 1) is not coprime
    to p-1 and is incremented to e = p, and c^p = c by Fermat's little theorem.
    """
    layer = PowerMapLayer(p)
    out = []
    for e0 in range(1, p):
        x = Fraction(e0 - 1, p - 2)
        _, e, _ = layer.exponent((x,))
        if e % (p - 1) == 1:
            out.append(e0)
    return out
