"""Section 7.4 -- multi-contraction switching (Definition 19).

    s_n = floor(2 x_{n,1})  (s_n = 1 if x_{n,1} = 1),   x_{n+1} = T_{s_n + 1}(x_n).
"""

from __future__ import annotations

from typing import Optional, Sequence

from ..contraction import AffineContraction, ExactState, FracVec, frac_vec


def selector(x: FracVec) -> int:
    t = x[0]
    return 1 if t == 1 else (2 * t.numerator) // t.denominator


class SwitchingSchedule:
    def __init__(self, T1: AffineContraction, T2: AffineContraction, x0: Sequence,
                 horizon: Optional[int] = None):
        T1.require_lemma2()
        T2.require_lemma2()
        self.maps = (T1, T2)
        self.x0 = frac_vec(x0)
        self.horizon = horizon
        self.reset()

    def reset(self) -> None:
        self.state = ExactState.from_fractions(self.x0)
        self.cnt, self.n = 0, 0
        self.selectors: list[int] = []
        self.reseed_events: list[int] = []

    def next_point(self) -> FracVec:
        s = selector(self.state.to_fractions())
        self.selectors.append(s)
        self.maps[s].step_state(self.state)
        self.n += 1
        return self.state.to_fractions()

    def after_block(self, ciphertext: Sequence[int]) -> bool:
        self.cnt += 1
        if self.horizon is not None and self.cnt >= self.horizon:
            self.state.rotate_left()
            self.cnt = 0
            self.reseed_events.append(self.n)
            return True
        return False


def run(T1: AffineContraction, T2: AffineContraction, x0: Sequence, steps: int):
    """Trajectory and selector sequence (s_0, s_1, ...) without re-seeding."""
    sch = SwitchingSchedule(T1, T2, x0)
    xs = [sch.next_point() for _ in range(steps)]
    return xs, list(sch.selectors)
