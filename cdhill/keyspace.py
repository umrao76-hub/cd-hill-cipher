"""Exact keyspace and storage arithmetic (manuscript Sections 6.3, 6.5, Remark 8, Prop. 16)."""

from __future__ import annotations

import itertools
import math
from fractions import Fraction

from . import modular as mz


def gl4_z26() -> dict:
    g2 = mz.gl_order_prime_field(4, 2)
    g13 = mz.gl_order_prime_field(4, 13)
    g26 = mz.gl_order_mod(4, 26)
    return {"GL4_Z2": g2, "GL4_Z13": g13, "GL4_Z26": g26, "crt_product_ok": g26 == g2 * g13,
            "bits": math.log2(g26)}


def singular_probability_z26() -> dict:
    """1 - |GL_4(Z_26)| / 26^16 as an exact fraction, and its CRT factors."""
    g = gl4_z26()
    f2 = Fraction(g["GL4_Z2"], 2 ** 16)
    f13 = Fraction(g["GL4_Z13"], 13 ** 16)
    p_inv = Fraction(g["GL4_Z26"], 26 ** 16)
    return {"factor_Z2": f2, "factor_Z13": f13, "p_invertible": p_inv,
            "p_singular": 1 - p_inv, "crt_factorisation_ok": p_inv == f2 * f13}


def brute_force_gl_order(n: int, p: int) -> int:
    """Count invertible n x n matrices over Z_p by enumeration (small cases only)."""
    count = 0
    for entries in itertools.product(range(p), repeat=n * n):
        M = tuple(tuple(entries[i * n:(i + 1) * n]) for i in range(n))
        if mz.is_invertible_mod(M, p):
            count += 1
    return count


def storage_bits(dense_A: bool = True, b: int = 4, float_bits: int = 64) -> dict:
    """Section 6.5 secret-key size: K uses ceil(log2 26) = 5 bits per entry."""
    bits_per_symbol = math.ceil(math.log2(26))
    K_bits = b * b * bits_per_symbol
    n_reals_A = b * b if dense_A else b
    total = K_bits + (n_reals_A + b + b) * float_bits
    return {"K_bits": K_bits, "total_bits": total, "total_bytes": Fraction(total, 8)}


def working_memory_bits(b: int = 4, float_bits: int = 64) -> dict:
    s = math.ceil(math.log2(26))
    parts = {"x_n": b * float_bits, "D_n": b * s, "v_n": b * s, "K_n": b * b * s, "K_inv": b * b * s}
    total = sum(parts.values())
    return {"parts": parts, "total_bits": total, "total_bytes": Fraction(total, 8)}
