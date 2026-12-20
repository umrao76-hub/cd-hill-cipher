"""Section 7.5 -- trajectory-dependent adaptive re-seeding (Definition 22).

After each contraction step compute tau_n = floor(M x_{n,1}) mod M.  If
tau_n = 0 the state is re-seeded by rotation, x0' = (x_{n,2}, ..., x_{n,1}).
N* remains a hard ceiling.

Timing convention (documented assumption): as in Algorithm 1, block n is
enciphered with the key from x_n; the trigger is then evaluated on x_n and,
if it fires, block n+1 uses T(x0').
"""

from __future__ import annotations

from typing import Optional, Sequence

from ..contraction import AffineContraction, ExactState, FracVec, frac_vec


def tau(x: FracVec, M: int) -> int:
    t = x[0]
    return ((M * t.numerator) // t.denominator) % M


class AdaptiveReseedSchedule:
    def __init__(self, T: AffineContraction, x0: Sequence, M: int, horizon: Optional[int] = None):
        if M < 2:
            raise ValueError("M must be at least 2")
        T.require_lemma2()
        self.T, self.x0, self.M, self.horizon = T, frac_vec(x0), M, horizon
        self.reset()

    def reset(self) -> None:
        self.state = ExactState.from_fractions(self.x0)
        self.cnt, self.n = 0, 0
        self.triggers: list[int] = []
        self.reseed_events: list[int] = []
        self.last: Optional[FracVec] = None

    def next_point(self) -> FracVec:
        self.T.step_state(self.state)
        self.n += 1
        self.last = self.state.to_fractions()
        return self.last

    def after_block(self, ciphertext: Sequence[int]) -> bool:
        self.cnt += 1
        fired = tau(self.last, self.M) == 0
        if fired:
            self.triggers.append(self.n)
        if fired or (self.horizon is not None and self.cnt >= self.horizon):
            self.state.rotate_left()
            self.cnt = 0
            self.reseed_events.append(self.n)
            return True
        return False
