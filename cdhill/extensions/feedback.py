"""Section 7.3 -- ciphertext-feedback trajectory perturbation (Definition 17).

    x_{n+1} = T(x_n) + eps * g(C_n),   g(c) = c / 26,
    0 < eps <= 1 - k - max_i b_i       (Proposition 18: keeps x in [0,1]^b).

x_1 = T(x_0): there is no ciphertext before the first block.

Over GF(p) (Section 7.2) ciphertext components reach p - 1. With g(c) = c/26
the perturbation eps*(p-1)/26 can exceed eps, and the bound of Proposition 18
no longer keeps x in the cube. :func:`sufficient_gain_bound` gives the exact
sufficient bound for any alphabet size m and divisor g_modulus:
eps * (m-1)/g_modulus <= 1 - k - max_i b_i.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Optional, Sequence

from ..contraction import AffineContraction, ExactState, FracVec, frac_vec, in_unit_cube, to_fraction


def max_admissible_gain(T: AffineContraction) -> Fraction:
    """Proposition 18 as stated: eps_max = 1 - k - max_i b_i."""
    return 1 - T.k - max(T.b)


def sufficient_gain_bound(T: AffineContraction, alphabet: int = 26, g_modulus: int = 26) -> Fraction:
    """Largest eps with k + max b + eps * (alphabet-1)/g_modulus <= 1.

    It is at least :func:`max_admissible_gain` exactly when
    g_modulus >= alphabet - 1 (e.g. the manuscript's Z_26 case, or g(c) = c/p
    over GF(p)). Over GF(p) with g(c) = c/26 it is smaller by the factor
    26/(p-1)."""
    return max_admissible_gain(T) * Fraction(g_modulus, alphabet - 1)


class FeedbackSchedule:
    def __init__(self, T: AffineContraction, x0: Sequence, eps, horizon: Optional[int] = None,
                 g_modulus: int = 26, enforce_bound: bool = True):
        T.require_lemma2()
        self.T, self.x0 = T, frac_vec(x0)
        self.eps = to_fraction(eps)
        if enforce_bound and not (0 < self.eps <= max_admissible_gain(T)):
            raise ValueError(f"eps={self.eps} outside (0, {max_admissible_gain(T)}]")
        self.horizon, self.g_modulus = horizon, g_modulus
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
        self.pending = tuple(self.eps * Fraction(c, self.g_modulus) for c in ciphertext)
        self.cnt += 1
        if self.horizon is not None and self.cnt >= self.horizon:
            self.state.rotate_left()
            self.cnt = 0
            self.reseed_events.append(self.n)
            return True
        return False


def worst_case_coordinate(T: AffineContraction, eps, alphabet: int = 26, g_modulus: int = 26) -> Fraction:
    """max over x in X and C in Z_m^b of x_{n+1,i}:
    k_i + b_i + eps*(m-1)/g_modulus (row-wise; m = alphabet)."""
    eps = to_fraction(eps)
    return max(sum(row) + bi + eps * Fraction(alphabet - 1, g_modulus) for row, bi in zip(T.A, T.b))
