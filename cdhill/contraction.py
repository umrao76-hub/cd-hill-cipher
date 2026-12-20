"""Affine Banach contractions T(x) = A x + b on the cube [0,1]^b, in exact arithmetic.

Two representations are provided:

* :class:`ExactState` stores a point of Q^b as integer numerators over one
  shared positive denominator.  An affine step then needs only integer
  multiplications and additions (no gcd reductions), which keeps runs of
  10 000+ iterations exact *and* fast.  Values are converted to
  :class:`fractions.Fraction` only on request.
* Plain tuples of :class:`~fractions.Fraction` are accepted and returned by
  the public API for readability.

All parameters (A, b, x0) are converted to Fractions on input.  Passing a
Python ``float`` is rejected unless ``allow_float=True`` because a float such
as 0.1 is *not* the rational number 1/10; use strings ("0.1") or Fractions.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from math import lcm
from typing import Iterable, Sequence

FracVec = tuple[Fraction, ...]
FracMat = tuple[tuple[Fraction, ...], ...]


def to_fraction(v, allow_float: bool = False) -> Fraction:
    if isinstance(v, Fraction):
        return v
    if isinstance(v, bool):
        raise TypeError("bool is not a number here")
    if isinstance(v, int):
        return Fraction(v)
    if isinstance(v, str):
        return Fraction(v)
    if isinstance(v, float):
        if not allow_float:
            raise TypeError(
                f"float {v!r} given: pass a str or Fraction so the value is an exact rational")
        return Fraction(v)
    return Fraction(v)


def frac_vec(values: Iterable, allow_float: bool = False) -> FracVec:
    return tuple(to_fraction(v, allow_float) for v in values)


def frac_mat(rows: Iterable[Iterable], allow_float: bool = False) -> FracMat:
    m = tuple(frac_vec(r, allow_float) for r in rows)
    if not m or any(len(r) != len(m[0]) for r in m):
        raise ValueError("matrix must be non-empty and rectangular")
    return m


def diag_frac(entries: Sequence) -> FracMat:
    e = frac_vec(entries)
    n = len(e)
    return tuple(tuple(e[i] if i == j else Fraction(0) for j in range(n)) for i in range(n))


def scalar_identity(c, n: int) -> FracMat:
    return diag_frac([to_fraction(c)] * n)


def all_ones(c, n: int) -> FracMat:
    c = to_fraction(c)
    return tuple(tuple(c for _ in range(n)) for _ in range(n))


def sup_norm(v: Sequence[Fraction]) -> Fraction:
    return max(abs(x) for x in v)


def sup_dist(u: Sequence[Fraction], v: Sequence[Fraction]) -> Fraction:
    return max(abs(a - b) for a, b in zip(u, v, strict=True))


# ---------------------------------------------------------------------------
# Exact state with shared denominator
# ---------------------------------------------------------------------------

@dataclass
class ExactState:
    """A point x = nums / den of Q^b (den > 0)."""

    nums: list[int]
    den: int

    @classmethod
    def from_fractions(cls, x: Sequence[Fraction]) -> "ExactState":
        x = frac_vec(x)
        d = lcm(*(v.denominator for v in x)) if x else 1
        return cls([int(v * d) for v in x], d)

    def to_fractions(self) -> FracVec:
        return tuple(Fraction(n, self.den) for n in self.nums)

    def copy(self) -> "ExactState":
        return ExactState(list(self.nums), self.den)

    def floor_scaled(self, i: int, q: int) -> int:
        """floor(q * x_i) computed exactly."""
        return (q * self.nums[i]) // self.den

    def rotate_left(self) -> None:
        """(x1, x2, ..., xb) -> (x2, ..., xb, x1): the re-seeding rule (8)."""
        self.nums = self.nums[1:] + self.nums[:1]

    def add_fractions(self, delta: Sequence[Fraction]) -> None:
        """x <- x + delta, exactly."""
        delta = frac_vec(delta)
        dd = lcm(*(v.denominator for v in delta))
        g = lcm(self.den, dd)
        s1, s2 = g // self.den, g // dd
        self.nums = [n * s1 + int(v * dd) * s2 for n, v in zip(self.nums, delta, strict=True)]
        self.den = g

    def normalize(self) -> None:
        from math import gcd
        g = self.den
        for n in self.nums:
            g = gcd(g, n)
            if g == 1:
                return
        self.nums = [n // g for n in self.nums]
        self.den //= g


# ---------------------------------------------------------------------------
# Affine contraction
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AffineContraction:
    """T(x) = A x + b with exact rational A and b.

    ``k`` is the sup-norm operator norm ||A||_inf = max_i sum_j |A_ij|.
    """

    A: FracMat
    b: FracVec
    _q: int = field(init=False, repr=False, compare=False)
    _A_int: tuple[tuple[int, ...], ...] = field(init=False, repr=False, compare=False)
    _b_int: tuple[int, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        A = frac_mat(self.A)
        b = frac_vec(self.b)
        if len(A) != len(b) or any(len(r) != len(b) for r in A):
            raise ValueError("A must be square with the dimension of b")
        object.__setattr__(self, "A", A)
        object.__setattr__(self, "b", b)
        q = lcm(*(v.denominator for r in A for v in r), *(v.denominator for v in b))
        object.__setattr__(self, "_q", q)
        object.__setattr__(self, "_A_int", tuple(tuple(int(v * q) for v in r) for r in A))
        object.__setattr__(self, "_b_int", tuple(int(v * q) for v in b))

    # --- basic properties -------------------------------------------------
    @property
    def dim(self) -> int:
        return len(self.b)

    @property
    def k(self) -> Fraction:
        return max(sum(abs(v) for v in row) for row in self.A)

    def is_diagonal(self) -> bool:
        return all(self.A[i][j] == 0 for i in range(self.dim) for j in range(self.dim) if i != j)

    def is_nonnegative(self) -> bool:
        return all(v >= 0 for r in self.A for v in r)

    def satisfies_lemma2(self) -> bool:
        """Lemma 2: A >= 0, every row sum <= k < 1 and 0 <= b_i <= 1 - k."""
        k = self.k
        return (self.is_nonnegative() and k < 1
                and all(0 <= bi <= 1 - k for bi in self.b))

    def require_lemma2(self) -> None:
        if not self.satisfies_lemma2():
            raise ValueError(f"contraction violates Lemma 2 (k={self.k}, b={self.b})")

    # --- dynamics -----------------------------------------------------------
    def apply(self, x: Sequence[Fraction]) -> FracVec:
        x = frac_vec(x)
        return tuple(sum(a * xi for a, xi in zip(row, x)) + bi for row, bi in zip(self.A, self.b))

    def step_state(self, s: ExactState) -> None:
        """In-place exact step s <- A s + b using integer arithmetic only."""
        den = s.den
        nums = s.nums
        s.nums = [sum(a * n for a, n in zip(row, nums) if a) + bi * den
                  for row, bi in zip(self._A_int, self._b_int)]
        s.den = den * self._q

    def fixed_point(self) -> FracVec:
        """x* = (I - A)^{-1} b, exactly."""
        from .modular import inverse_rational  # local import to avoid a cycle
        n = self.dim
        # inverse_rational works with int matrices; scale to integers first.
        q = self._q
        IminusA = tuple(tuple(q * int(i == j) - self._A_int[i][j] for j in range(n)) for i in range(n))
        inv = inverse_rational(IminusA)  # = ((I-A) q)^{-1} = (I-A)^{-1} / q
        return tuple(sum(inv[i][j] * q * self.b[j] for j in range(n)) for i in range(n))

    def trajectory(self, x0: Sequence[Fraction], n: int) -> list[FracVec]:
        """[x_0, x_1, ..., x_n] without re-seeding."""
        s = ExactState.from_fractions(x0)
        out = [s.to_fractions()]
        for _ in range(n):
            self.step_state(s)
            out.append(s.to_fractions())
        return out

    def a_priori_bound(self, x0: Sequence[Fraction], n: int) -> Fraction:
        """Right-hand side of (2): k^n / (1-k) * ||x1 - x0||_inf."""
        x0 = frac_vec(x0)
        R = sup_dist(self.apply(x0), x0)
        k = self.k
        return k ** n / (1 - k) * R


def in_unit_cube(x: Sequence[Fraction]) -> bool:
    return all(0 <= v <= 1 for v in x)
