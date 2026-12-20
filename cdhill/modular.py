"""Exact modular arithmetic and linear algebra over Z_m.

Every routine here works on Python integers only, so all results are exact.
Matrices are represented as tuples of row tuples of ``int``; vectors as tuples
of ``int``.  Determinants are computed over the integers with the
fraction-free Bareiss algorithm and only then reduced modulo ``m``; inverses
modulo a composite ``m`` (such as 26) are obtained from the adjugate, which is
valid for every modulus.
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd, prod
from typing import Iterable, Sequence

Matrix = tuple[tuple[int, ...], ...]
Vector = tuple[int, ...]


# ---------------------------------------------------------------------------
# Construction helpers
# ---------------------------------------------------------------------------

def as_matrix(rows: Iterable[Iterable[int]]) -> Matrix:
    """Convert any nested iterable to an immutable integer matrix."""
    m = tuple(tuple(int(v) for v in row) for row in rows)
    if not m or any(len(r) != len(m[0]) for r in m):
        raise ValueError("matrix must be non-empty and rectangular")
    return m


def as_vector(values: Iterable[int]) -> Vector:
    return tuple(int(v) for v in values)


def identity(n: int) -> Matrix:
    return tuple(tuple(1 if i == j else 0 for j in range(n)) for i in range(n))


def diag(entries: Sequence[int]) -> Matrix:
    n = len(entries)
    return tuple(tuple(int(entries[i]) if i == j else 0 for j in range(n)) for i in range(n))


def transpose(a: Matrix) -> Matrix:
    return tuple(zip(*a))


def columns_to_matrix(cols: Sequence[Sequence[int]]) -> Matrix:
    """Build a matrix whose j-th column is ``cols[j]``."""
    return transpose(as_matrix(cols))


# ---------------------------------------------------------------------------
# Elementary operations modulo m
# ---------------------------------------------------------------------------

def mat_mod(a: Matrix, m: int) -> Matrix:
    return tuple(tuple(v % m for v in row) for row in a)


def vec_mod(v: Sequence[int], m: int) -> Vector:
    return tuple(x % m for x in v)


def mat_mul(a: Matrix, b: Matrix, m: int | None = None) -> Matrix:
    if len(a[0]) != len(b):
        raise ValueError("incompatible shapes")
    bt = transpose(b)
    out = tuple(tuple(sum(x * y for x, y in zip(row, col)) for col in bt) for row in a)
    return mat_mod(out, m) if m is not None else out


def mat_vec(a: Matrix, v: Sequence[int], m: int | None = None) -> Vector:
    if len(a[0]) != len(v):
        raise ValueError("incompatible shapes")
    out = tuple(sum(x * y for x, y in zip(row, v)) for row in a)
    return vec_mod(out, m) if m is not None else out


def vec_add(u: Sequence[int], v: Sequence[int], m: int | None = None) -> Vector:
    out = tuple(x + y for x, y in zip(u, v, strict=True))
    return vec_mod(out, m) if m is not None else out


def vec_sub(u: Sequence[int], v: Sequence[int], m: int | None = None) -> Vector:
    out = tuple(x - y for x, y in zip(u, v, strict=True))
    return vec_mod(out, m) if m is not None else out


def mat_sub(a: Matrix, b: Matrix, m: int | None = None) -> Matrix:
    out = tuple(tuple(x - y for x, y in zip(ra, rb)) for ra, rb in zip(a, b))
    return mat_mod(out, m) if m is not None else out


def mat_add(a: Matrix, b: Matrix, m: int | None = None) -> Matrix:
    out = tuple(tuple(x + y for x, y in zip(ra, rb)) for ra, rb in zip(a, b))
    return mat_mod(out, m) if m is not None else out


# ---------------------------------------------------------------------------
# Scalars
# ---------------------------------------------------------------------------

def is_unit(a: int, m: int) -> bool:
    return gcd(a % m, m) == 1


def inv_mod(a: int, m: int) -> int:
    """Multiplicative inverse of ``a`` modulo ``m`` (raises if not a unit)."""
    a %= m
    if gcd(a, m) != 1:
        raise ValueError(f"{a} is not a unit modulo {m}")
    return pow(a, -1, m)


def units(m: int) -> tuple[int, ...]:
    """Units of Z_m in increasing order."""
    return tuple(a for a in range(1, m) if gcd(a, m) == 1)


def euler_phi(n: int) -> int:
    result, x, p = n, n, 2
    while p * p <= x:
        if x % p == 0:
            while x % p == 0:
                x //= p
            result -= result // p
        p += 1
    if x > 1:
        result -= result // x
    return result


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            return False
        f += 2
    return True


def prime_factors(n: int) -> tuple[int, ...]:
    out, p = [], 2
    while p * p <= n:
        if n % p == 0:
            out.append(p)
            while n % p == 0:
                n //= p
        p += 1
    if n > 1:
        out.append(n)
    return tuple(out)


# ---------------------------------------------------------------------------
# Determinants and inverses
# ---------------------------------------------------------------------------

def det_int(a: Matrix) -> int:
    """Exact integer determinant via the fraction-free Bareiss algorithm."""
    n = len(a)
    if any(len(r) != n for r in a):
        raise ValueError("determinant requires a square matrix")
    m = [list(r) for r in a]
    sign, prev = 1, 1
    for k in range(n - 1):
        if m[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if m[i][k] != 0), None)
            if swap is None:
                return 0
            m[k], m[swap] = m[swap], m[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return sign * m[n - 1][n - 1]


def det_mod(a: Matrix, m: int) -> int:
    return det_int(a) % m


def is_invertible_mod(a: Matrix, m: int) -> bool:
    return is_unit(det_int(a), m)


def adjugate(a: Matrix) -> Matrix:
    """Exact integer adjugate, computed as det(A) * A^{-1} over Q."""
    n = len(a)
    d = det_int(a)
    if d != 0:
        inv = inverse_rational(a)
        adj = tuple(tuple(int(d * inv[i][j]) for j in range(n)) for i in range(n))
        return adj
    # Singular over Q: fall back to cofactors (still exact).
    def minor(i: int, j: int) -> Matrix:
        return tuple(tuple(a[r][c] for c in range(n) if c != j) for r in range(n) if r != i)
    if n == 1:
        return ((1,),)
    cof = [[(-1) ** (i + j) * det_int(minor(i, j)) for j in range(n)] for i in range(n)]
    return transpose(as_matrix(cof))


def inverse_rational(a: Matrix) -> tuple[tuple[Fraction, ...], ...]:
    """Exact inverse over Q by Gauss-Jordan elimination with Fractions."""
    n = len(a)
    aug = [[Fraction(v) for v in row] + [Fraction(int(i == j)) for j in range(n)]
           for i, row in enumerate(a)]
    for col in range(n):
        piv = next((r for r in range(col, n) if aug[r][col] != 0), None)
        if piv is None:
            raise ZeroDivisionError("matrix is singular over Q")
        aug[col], aug[piv] = aug[piv], aug[col]
        p = aug[col][col]
        aug[col] = [v / p for v in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                f = aug[r][col]
                aug[r] = [x - f * y for x, y in zip(aug[r], aug[col])]
    return tuple(tuple(row[n:]) for row in aug)


def mat_inv_mod(a: Matrix, m: int) -> Matrix:
    """Inverse of ``a`` modulo ``m``; valid for composite ``m``."""
    d = det_int(a)
    dinv = inv_mod(d, m)  # raises if not a unit
    adj = adjugate(a)
    return tuple(tuple((dinv * v) % m for v in row) for row in adj)


# ---------------------------------------------------------------------------
# Group orders
# ---------------------------------------------------------------------------

def gl_order_prime_field(n: int, p: int) -> int:
    """|GL_n(F_p)| = prod_{i=0}^{n-1} (p^n - p^i)."""
    return prod(p ** n - p ** i for i in range(n))


def gl_order_mod(n: int, m: int) -> int:
    """|GL_n(Z_m)| for arbitrary m via the CRT and Hensel lifting.

    For a prime power p^e, |GL_n(Z_{p^e})| = p^{n^2 (e-1)} |GL_n(F_p)|.
    """
    total, x = 1, m
    for p in prime_factors(m):
        e = 0
        while x % p == 0:
            x //= p
            e += 1
        total *= p ** (n * n * (e - 1)) * gl_order_prime_field(n, p)
    return total


# ---------------------------------------------------------------------------
# Text encoding (A -> 0, ..., Z -> 25)
# ---------------------------------------------------------------------------

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def text_to_numbers(text: str) -> Vector:
    cleaned = [c for c in text.upper() if c.isalpha()]
    bad = [c for c in cleaned if c not in ALPHABET]
    if bad:
        raise ValueError(f"non A-Z characters: {bad}")
    return tuple(ALPHABET.index(c) for c in cleaned)


def numbers_to_text(nums: Iterable[int]) -> str:
    return "".join(ALPHABET[n % 26] for n in nums)


def split_blocks(values: Sequence[int], b: int) -> list[Vector]:
    if len(values) % b:
        raise ValueError(f"length {len(values)} is not a multiple of the block size {b}")
    return [tuple(values[i:i + b]) for i in range(0, len(values), b)]
