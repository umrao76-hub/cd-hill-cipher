"""Section 7.3 -- ciphertext-feedback trajectory perturbation (Definition 17,
Proposition 18 with the revised modulus-dependent normalisation).

    x_{n+1} = T(x_n) + eps * g_m(C_n),   g_m(c) = c / m  (coordinate-wise),
    0 < eps <= 1 - k - max_i b_i       (Proposition 18: keeps x in [0,1]^d).

Here m is the modulus of the cipher (26 for Z_26, p for GF(p)). Ciphertext
components use the canonical representatives 0 <= c_i <= m - 1, so
0 <= g_m(c)_i <= (m-1)/m < 1, and the bound of Proposition 18 applies
unchanged for every m >= 2 and every block dimension d. For m = 26 this is the
manuscript's g(c) = c/26.

x_1 = T(x_0): there is no ciphertext before the first block.

``divisor`` overrides the denominator of g. It exists only to reproduce the
first submission's formulation (g(c) = c/26 for every modulus), which is not
admissible over GF(p) for p > 27; the regression tests use it with
``enforce_bound=False`` to show the cube being left.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Optional, Sequence

from ..contraction import AffineContraction, ExactState, FracVec, frac_vec, in_unit_cube, to_fraction


def max_admissible_gain(T: AffineContraction) -> Fraction:
    """Proposition 18's stated condition: eps_max = 1 - k - max_i b_i."""
    return 1 - T.k - max(T.b)


def sufficient_gain_bound(T: AffineContraction, modulus: int = 26, divisor: Optional[int] = None) -> Fraction:
    """Largest eps with k + max_i b_i + eps * (modulus-1)/divisor <= 1, i.e. the
    exact worst case over x in X and every ciphertext. With divisor = modulus
    (the revised g_m) it equals (1 - k - max b) * m/(m-1), which is at least
    the stated bound. With the first submission's divisor 26 over GF(p) it is
    smaller than the stated bound by the factor 26/(p-1)."""
    divisor = modulus if divisor is None else divisor
    return max_admissible_gain(T) * Fraction(divisor, modulus - 1)


def admissible_gain(T: AffineContraction, modulus: int = 26, divisor: Optional[int] = None) -> Fraction:
    """Largest eps that both satisfies Proposition 18 as stated and keeps the
    iterate in the cube for this modulus and divisor. Under the revised
    normalisation (divisor = modulus) this is exactly 1 - k - max_i b_i."""
    return min(max_admissible_gain(T), sufficient_gain_bound(T, modulus, divisor))


def worst_case_coordinate(T: AffineContraction, eps, modulus: int = 26, divisor: Optional[int] = None) -> Fraction:
    """max over x in X and C in Z_m^d of x_{n+1,i}:  k_i + b_i + eps*(m-1)/divisor
    (k_i = row sum i), maximised over i. Attained at x = (1, ..., 1),
    C = (m-1, ..., m-1)."""
    eps = to_fraction(eps)
    divisor = modulus if divisor is None else divisor
    return max(sum(row) + bi + eps * Fraction(modulus - 1, divisor) for row, bi in zip(T.A, T.b))


class FeedbackSchedule:
    def __init__(self, T: AffineContraction, x0: Sequence, eps, horizon: Optional[int] = None,
                 modulus: int = 26, divisor: Optional[int] = None, enforce_bound: bool = True):
        T.require_lemma2()
        if modulus < 2:
            raise ValueError("modulus must be at least 2")
        self.T, self.x0 = T, frac_vec(x0)
        self.eps = to_fraction(eps)
        self.modulus = self.feedback_modulus = modulus
        self.divisor = modulus if divisor is None else divisor
        if enforce_bound:
            bound = admissible_gain(T, modulus, self.divisor)
            if not (0 < self.eps <= bound):
                raise ValueError(f"eps={self.eps} outside (0, {bound}] for modulus {modulus}, "
                                 f"g(c) = c/{self.divisor}")
        self.horizon = horizon
        self.reset()

    def reset(self) -> None:
        self.state = ExactState.from_fractions(self.x0)
        self.pending: Optional[FracVec] = None
        self.cnt, self.n = 0, 0
        self.reseed_events: list[int] = []

    def next_point(self) -> FracVec:
        self.T.step_state(self.state)
        if self.pending is not None:
            self.state.add_fractions(self.pending)
            self.pending = None
        self.n += 1
        x = self.state.to_fractions()
        if not in_unit_cube(x):
            raise AssertionError(f"Proposition 18 violated: {x}")
        return x

    def after_block(self, ciphertext: Sequence[int]) -> bool:
        if any(not (0 <= c < self.modulus) for c in ciphertext):
            raise ValueError("ciphertext components must be canonical representatives 0 <= c < m")
        self.pending = tuple(self.eps * Fraction(c, self.divisor) for c in ciphertext)
        self.cnt += 1
        if self.horizon is not None and self.cnt >= self.horizon:
            self.state.rotate_left()
            self.cnt = 0
            self.reseed_events.append(self.n)
            return True
        return False
