"""Section 7.10 / Table 5 -- one schedule that composes the trajectory-level
extensions: ciphertext feedback (7.3), switching (7.4) and adaptive re-seeding
(7.5), on top of rotation re-seeding with a hard horizon N*.

The other axes need no schedule support. 7.1 (coupled A) and 7.7 (block size b)
are properties of the contraction. 7.2 (GF(p)) is chosen by the quantizers, 7.6
(full-matrix keys) by the round-key builder, and 7.8 (power map) by the
substitution layer of :class:`cdhill.cipher.CDHillCipher`.

One step, for block n (Algorithm 1 order, extended):

1. selector s_n = floor(2 x_{n-1,1}) from the current state (Definition 19);
   with a single map, s_n = 0;
2. x_n = T_{s_n}(x_{n-1}) + eps * g(C_{n-1})   (Definition 17; no feedback before
   the first block);
3. block n is enciphered with the key from x_n;
4. cnt <- cnt + 1; if tau_n = floor(M x_{n,1}) mod M = 0 (Definition 22) or
   cnt >= N*, rotate the state and set cnt <- 0.

With only one feature enabled, the schedule reproduces
:class:`~cdhill.cipher.BaseSchedule`,
:class:`~cdhill.extensions.feedback.FeedbackSchedule`,
:class:`~cdhill.extensions.switching.SwitchingSchedule` or
:class:`~cdhill.extensions.adaptive_reseed.AdaptiveReseedSchedule` exactly;
``tests/test_composed.py`` checks this.

Feedback normalisation follows the revised Proposition 18: g_m(c) = c/m with
m the cipher modulus (``modulus``), and eps must satisfy the stated bound
1 - k - max_i b_i for every map in use (a common admissible gain, Sec. 7.10).
``divisor`` reproduces the first submission's g(c) = c/26 for regression tests.

The revised manuscript (Table 5, Sec. 7.10) lists joint operation of feedback
with switching or adaptive re-seeding as "joint tests pending". This class and
``verification/v10_composition.py`` test joint *correctness* (round trips and
cube invariance) only; no security property of the composition is claimed.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Optional, Sequence, Union

from ..contraction import AffineContraction, ExactState, FracVec, frac_vec, in_unit_cube, to_fraction
from .adaptive_reseed import tau
from .feedback import admissible_gain
from .switching import selector

Maps = Union[AffineContraction, Sequence[AffineContraction]]


class ComposedSchedule:
    def __init__(self, maps: Maps, x0: Sequence, *, horizon: Optional[int] = None,
                 eps=None, modulus: int = 26, divisor: Optional[int] = None,
                 adaptive_M: Optional[int] = None, enforce_bound: bool = True):
        self.maps = (maps,) if isinstance(maps, AffineContraction) else tuple(maps)
        if len(self.maps) not in (1, 2):
            raise ValueError("one map, or two maps for switching (Definition 19)")
        for T in self.maps:
            T.require_lemma2()
        if adaptive_M is not None and adaptive_M < 2:
            raise ValueError("M must be at least 2")
        self.x0 = frac_vec(x0)
        self.horizon, self.adaptive_M = horizon, adaptive_M
        self.modulus = modulus
        self.divisor = modulus if divisor is None else divisor
        self.eps = None if eps is None else to_fraction(eps)
        self.feedback_modulus = modulus if self.eps is not None else None
        if self.eps is not None and enforce_bound:
            bound = min(admissible_gain(T, modulus, self.divisor) for T in self.maps)
            if not (0 < self.eps <= bound):
                raise ValueError(f"eps={self.eps} outside (0, {bound}] for modulus {modulus}, "
                                 f"g(c) = c/{self.divisor}")
        self.reset()

    @property
    def switching(self) -> bool:
        return len(self.maps) == 2

    def reset(self) -> None:
        self.state = ExactState.from_fractions(self.x0)
        self.pending: Optional[FracVec] = None
        self.cnt, self.n = 0, 0
        self.last: Optional[FracVec] = None
        self.selectors: list[int] = []
        self.triggers: list[int] = []
        self.reseed_events: list[int] = []

    def next_point(self) -> FracVec:
        s = selector(self.state.to_fractions()) if self.switching else 0
        if self.switching:
            self.selectors.append(s)
        self.maps[s].step_state(self.state)
        if self.pending is not None:
            self.state.add_fractions(self.pending)
            self.pending = None
        self.n += 1
        self.last = self.state.to_fractions()
        if self.eps is not None and not in_unit_cube(self.last):
            raise AssertionError(f"Proposition 18 violated: {self.last}")
        return self.last

    def after_block(self, ciphertext: Sequence[int]) -> bool:
        if self.eps is not None:
            if any(not (0 <= c < self.modulus) for c in ciphertext):
                raise ValueError("ciphertext components must be canonical representatives 0 <= c < m")
            self.pending = tuple(self.eps * Fraction(c, self.divisor) for c in ciphertext)
        self.cnt += 1
        fired = self.adaptive_M is not None and tau(self.last, self.adaptive_M) == 0
        if fired:
            self.triggers.append(self.n)
        if fired or (self.horizon is not None and self.cnt >= self.horizon):
            self.state.rotate_left()
            self.cnt = 0
            self.reseed_events.append(self.n)
            return True
        return False
