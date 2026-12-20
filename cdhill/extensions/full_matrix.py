"""Section 7.6 -- full-matrix (cyclic bidiagonal) round keys (Definition 25,
Proposition 26).  The builder itself is :class:`cdhill.cipher.BidiagonalRoundKey`.
"""

from __future__ import annotations

import itertools

from .. import modular as mz
from ..cipher import BaseSchedule, BidiagonalRoundKey, CDHillCipher
from ..contraction import AffineContraction
from ..quantizers import BASE_Z26, UNITS_26


def det_formula(a, c, m: int = 26) -> int:
    """Proposition 26 for b = 4: det D = a1 a2 a3 a4 - c1 c2 c3 c4 (mod m)."""
    return (a[0] * a[1] * a[2] * a[3] - c[0] * c[1] * c[2] * c[3]) % m


def det_formula_general(a, c, m: int) -> int:
    """General b: det = prod(a) + (-1)^(b+1) prod(c) (sign of a b-cycle)."""
    from math import prod
    b = len(a)
    return (prod(a) + (-1) ** (b + 1) * prod(c)) % m


def symbolic_determinant(b: int = 4) -> dict:
    """Symbolic proof (SymPy) of det D = prod(a) + (-1)^(b+1) prod(c) over Z[a, c],
    hence modulo every m, and of det = prod(a) after the fallback c_b <- 0."""
    import sympy as sp
    a = sp.symbols(f"a1:{b + 1}")
    c = sp.symbols(f"c1:{b + 1}")
    M = sp.zeros(b, b)
    for i in range(b):
        M[i, i] = a[i]
        if i + 1 < b:
            M[i, i + 1] = c[i]
    M[b - 1, 0] = c[b - 1]
    det = sp.expand(M.det())
    claim = sp.expand(sp.Mul(*a) + (-1) ** (b + 1) * sp.Mul(*c))
    det_fb = sp.expand(M.subs(c[b - 1], 0).det())
    return {"b": b, "det": str(det), "formula_holds": sp.simplify(det - claim) == 0,
            "fallback_det": str(det_fb), "fallback_is_prod_a": sp.simplify(det_fb - sp.Mul(*a)) == 0}


def random_formula_check(samples: int, rng) -> dict:
    """Numerical cross-check: Bareiss determinant vs Prop. 26 on random
    a in U^4, c in Z_26^4, and invertibility after the fallback rule."""
    mismatches = fallbacks = fallback_failures = 0
    for _ in range(samples):
        a = tuple(rng.choice(UNITS_26) for _ in range(4))
        c = tuple(rng.randrange(26) for _ in range(4))
        M = BidiagonalRoundKey.matrix(a, c)
        d = mz.det_mod(M, 26)
        if d != det_formula(a, c):
            mismatches += 1
        if not mz.is_unit(d, 26):
            fallbacks += 1
            M2 = BidiagonalRoundKey.matrix(a, c[:3] + (0,))
            if not mz.is_unit(mz.det_mod(M2, 26), 26):
                fallback_failures += 1
    return {"cases": samples, "formula_mismatches": mismatches,
            "fallback_cases": fallbacks, "fallback_failures": fallback_failures}


def make_full_matrix_cipher(K, A, b, x0, horizon=None, quant=BASE_Z26) -> CDHillCipher:
    return CDHillCipher(K, BaseSchedule(AffineContraction(A, b), x0, horizon), BidiagonalRoundKey(quant))
