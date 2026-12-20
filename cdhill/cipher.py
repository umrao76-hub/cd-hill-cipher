"""The CD-Hill cipher (manuscript Section 3, Algorithms 1 and 2) and its plumbing.

The cipher is assembled from three interchangeable parts so that every
extension of Section 7 is a different combination rather than a fork:

* a **schedule** produces the trajectory x_1, x_2, ... (base contraction with
  rotation re-seeding, ciphertext feedback, contraction switching or
  trajectory-triggered re-seeding);
* a **round-key builder** turns an iterate x_n into the round matrix
  M_n (diagonal D_n, or the cyclic bidiagonal matrix of Definition 25) and the
  shift v_n;
* an optional **substitution layer** (the power map of Definition 28).

Block map:   C_n = sigma_{e_n}( K M_n P_n + v_n )            (mod m)
Inverse:     P_n = M_n^{-1} K^{-1} ( sigma_{e_n}^{-1}(C_n) - v_n )

With the base schedule, the diagonal builder over Z_26 and no substitution
this is exactly eq. (6)/(7) together with Algorithms 1 and 2.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from math import gcd
from typing import Optional, Protocol, Sequence

from . import modular as mz
from .contraction import AffineContraction, ExactState, FracVec, frac_vec, in_unit_cube
from .horizons import operational_horizon
from .quantizers import BASE_Z26, QuantizerPair


# ---------------------------------------------------------------------------
# Round keys
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RoundKey:
    n: int                      # block index (1-based)
    x: FracVec                  # iterate x_n that produced the key
    diag: tuple[int, ...]       # phi(x_n,i)
    shift: tuple[int, ...]      # v_n = psi(x_n,i)
    M: mz.Matrix                # round matrix (D_n or bidiagonal D_n)
    exponent: Optional[int] = None   # power-map exponent e_n (Section 7.8)
    reseeded_after: bool = False     # state was re-seeded after this block
    info: dict = field(default_factory=dict, compare=False)

    @property
    def material(self) -> tuple:
        """Everything that determines the block map (used to detect key changes)."""
        return (self.M, self.shift, self.exponent)


# ---------------------------------------------------------------------------
# Round-key builders
# ---------------------------------------------------------------------------

class DiagonalRoundKey:
    """D_n = diag(phi(x_n,i)), v_n = (psi(x_n,i)) -- manuscript eq. (5)."""

    name = "diagonal"

    def __init__(self, quant: QuantizerPair = BASE_Z26):
        self.quant = quant

    def build(self, x: FracVec) -> tuple[tuple[int, ...], tuple[int, ...], mz.Matrix, dict]:
        if not in_unit_cube(x):
            raise ValueError(f"iterate left the cube: {x}")
        d = tuple(self.quant.diag_fn(t) for t in x)
        v = tuple(self.quant.shift_fn(t) for t in x)
        return d, v, mz.diag(d), {}


class BidiagonalRoundKey:
    """Cyclic bidiagonal round key of Definition 25 (Section 7.6).

        D_n = [[a1, c1, 0, 0], [0, a2, c2, 0], [0, 0, a3, c3], [c4, 0, 0, a4]]

    generalised to b x b (c_b in the bottom-left corner).  If det D_n is not a
    unit modulo m, c_b is set to 0 (fallback rule).  The shift is v_n = c.
    """

    name = "bidiagonal"

    def __init__(self, quant: QuantizerPair = BASE_Z26):
        self.quant = quant

    @staticmethod
    def matrix(a: Sequence[int], c: Sequence[int]) -> mz.Matrix:
        b = len(a)
        rows = [[0] * b for _ in range(b)]
        for i in range(b):
            rows[i][i] = a[i]
            if i + 1 < b:
                rows[i][i + 1] = c[i]
        rows[b - 1][0] = c[b - 1]
        return mz.as_matrix(rows)

    def build(self, x: FracVec):
        if not in_unit_cube(x):
            raise ValueError(f"iterate left the cube: {x}")
        m = self.quant.modulus
        a = tuple(self.quant.diag_fn(t) for t in x)
        c = tuple(self.quant.shift_fn(t) for t in x)
        M = self.matrix(a, c)
        det = mz.det_mod(M, m)
        fallback = False
        if not mz.is_unit(det, m):
            fallback = True
            M = self.matrix(a, c[:-1] + (0,))
        return a, c, M, {"det_before_fallback": det, "fallback": fallback,
                         "det": mz.det_mod(M, m)}


# ---------------------------------------------------------------------------
# Substitution layer (Section 7.8)
# ---------------------------------------------------------------------------

class PowerMapLayer:
    """sigma_e(c) = c^e mod p with e_n = 1 + floor((p-2) x_n,1), incremented
    until gcd(e, p-1) = 1 (Definition 28)."""

    def __init__(self, p: int):
        if not mz.is_prime(p):
            raise ValueError("the power map requires a prime modulus")
        self.p = p

    def exponent(self, x: FracVec) -> tuple[int, int, list[int]]:
        p = self.p
        t = x[0]
        e0 = 1 + ((p - 2) * t.numerator) // t.denominator
        e, skipped = e0, []
        while gcd(e, p - 1) != 1:
            skipped.append(e)
            e += 1
        return e0, e, skipped

    def inverse_exponent(self, e: int) -> int:
        return pow(e, -1, self.p - 1)

    def forward(self, y: Sequence[int], e: int) -> mz.Vector:
        return tuple(pow(v % self.p, e, self.p) for v in y)

    def backward(self, c: Sequence[int], e: int) -> mz.Vector:
        d = self.inverse_exponent(e)
        return tuple(pow(v % self.p, d, self.p) for v in c)


# ---------------------------------------------------------------------------
# Schedules
# ---------------------------------------------------------------------------

class Schedule(Protocol):
    def reset(self) -> None: ...
    def next_point(self) -> FracVec: ...
    def after_block(self, ciphertext: Sequence[int]) -> bool: ...


class BaseSchedule:
    """x_n = A x_{n-1} + b with rotation re-seeding (8) every ``horizon`` blocks.

    ``horizon=None`` disables re-seeding (used in Section 6 freezing analysis
    and in examples that only need the first few iterates).
    """

    def __init__(self, T: AffineContraction, x0: Sequence, horizon: Optional[int] = None,
                 check_lemma2: bool = True):
        if check_lemma2:
            T.require_lemma2()
        self.T = T
        self.x0 = frac_vec(x0)
        if not in_unit_cube(self.x0):
            raise ValueError("seed must lie in the unit cube")
        self.horizon = horizon
        self.reset()

    def reset(self) -> None:
        self.state = ExactState.from_fractions(self.x0)
        self.cnt = 0
        self.reseed_events: list[int] = []
        self.n = 0

    def next_point(self) -> FracVec:
        self.T.step_state(self.state)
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


# ---------------------------------------------------------------------------
# The cipher
# ---------------------------------------------------------------------------

class CDHillCipher:
    """Generic CD-Hill cipher; see the module docstring for the block map."""

    def __init__(self, K: Sequence[Sequence[int]], schedule: Schedule,
                 builder=None, substitution: Optional[PowerMapLayer] = None):
        self.builder = builder or DiagonalRoundKey(BASE_Z26)
        self.m = self.builder.quant.modulus
        self.K = mz.mat_mod(mz.as_matrix(K), self.m)
        if not mz.is_invertible_mod(self.K, self.m):
            raise ValueError(f"base key K is not invertible modulo {self.m}")
        self.K_inv = mz.mat_inv_mod(self.K, self.m)
        self.schedule = schedule
        self.substitution = substitution
        if substitution is not None and substitution.p != self.m:
            raise ValueError("substitution modulus must equal the cipher modulus")
        fm = getattr(schedule, "feedback_modulus", None)
        if fm is not None and fm != self.m:
            raise ValueError(f"feedback modulus {fm} must equal the cipher modulus {self.m} "
                             "(revised Prop. 18: g_m(c) = c/m)")

    # --- constructors -------------------------------------------------------
    @classmethod
    def base(cls, K, A, b, x0, horizon="auto", quant: QuantizerPair = BASE_Z26) -> "CDHillCipher":
        """Algorithms 1-2: diagonal round keys over Z_26 with rotation re-seeding
        every N* blocks (``horizon='auto'``), a fixed horizon, or none."""
        T = AffineContraction(A, b)
        if horizon == "auto":
            horizon = operational_horizon(T, x0, Fraction(1, quant.diag_cells))
        return cls(K, BaseSchedule(T, x0, horizon), DiagonalRoundKey(quant))

    # --- key schedule ---------------------------------------------------------
    def _round_key(self, n: int) -> RoundKey:
        x = self.schedule.next_point()
        diag, shift, M, info = self.builder.build(x)
        e = None
        if self.substitution is not None:
            e0, e, skipped = self.substitution.exponent(x)
            info = dict(info, e_initial=e0, e_skipped=skipped,
                        d=self.substitution.inverse_exponent(e))
        return RoundKey(n, x, diag, shift, M, e, False, info)

    def round_keys(self, L: int, ciphertexts: Optional[Sequence[Sequence[int]]] = None) -> list[RoundKey]:
        """Generate the first L round keys.  Feedback schedules need the
        ciphertext blocks; others ignore ``ciphertexts``."""
        self.schedule.reset()
        out = []
        for n in range(1, L + 1):
            rk = self._round_key(n)
            c = ciphertexts[n - 1] if ciphertexts is not None else (0,) * len(rk.x)
            re = self.schedule.after_block(c)
            out.append(RoundKey(rk.n, rk.x, rk.diag, rk.shift, rk.M, rk.exponent, re, rk.info))
        return out

    # --- block operations -------------------------------------------------------
    def encrypt_block_with(self, rk: RoundKey, P: Sequence[int]) -> mz.Vector:
        y = mz.vec_add(mz.mat_vec(mz.mat_mul(self.K, rk.M, self.m), P, self.m), rk.shift, self.m)
        if self.substitution is not None:
            y = self.substitution.forward(y, rk.exponent)
        return y

    def decrypt_block_with(self, rk: RoundKey, C: Sequence[int]) -> mz.Vector:
        y = tuple(C)
        if self.substitution is not None:
            y = self.substitution.backward(y, rk.exponent)
        M_inv = mz.mat_inv_mod(rk.M, self.m)
        return mz.mat_vec(M_inv, mz.mat_vec(self.K_inv, mz.vec_sub(y, rk.shift, self.m), self.m), self.m)

    def encrypt_blocks(self, blocks: Sequence[Sequence[int]]) -> tuple[list[mz.Vector], list[RoundKey]]:
        self.schedule.reset()
        cts, rks = [], []
        for n, P in enumerate(blocks, start=1):
            rk = self._round_key(n)
            C = self.encrypt_block_with(rk, P)
            re = self.schedule.after_block(C)
            cts.append(C)
            rks.append(RoundKey(rk.n, rk.x, rk.diag, rk.shift, rk.M, rk.exponent, re, rk.info))
        return cts, rks

    def decrypt_blocks(self, blocks: Sequence[Sequence[int]]) -> tuple[list[mz.Vector], list[RoundKey]]:
        self.schedule.reset()
        pts, rks = [], []
        for n, C in enumerate(blocks, start=1):
            rk = self._round_key(n)
            P = self.decrypt_block_with(rk, C)
            re = self.schedule.after_block(C)
            pts.append(P)
            rks.append(RoundKey(rk.n, rk.x, rk.diag, rk.shift, rk.M, rk.exponent, re, rk.info))
        return pts, rks

    # --- text convenience (Z_26 only) ----------------------------------------
    def block_size(self) -> int:
        return len(self.K)

    def encrypt_text(self, text: str, pad: str | None = None) -> str:
        if self.m != 26:
            raise ValueError("text helpers are defined for the Z_26 alphabet only")
        nums = list(mz.text_to_numbers(text))
        b = self.block_size()
        if len(nums) % b:
            if pad is None:
                raise ValueError("text length is not a multiple of the block size; pass pad='X'")
            nums += list(mz.text_to_numbers(pad)) * (b - len(nums) % b)
        cts, _ = self.encrypt_blocks(mz.split_blocks(nums, b))
        return mz.numbers_to_text(v for c in cts for v in c)

    def decrypt_text(self, text: str) -> str:
        if self.m != 26:
            raise ValueError("text helpers are defined for the Z_26 alphabet only")
        nums = mz.text_to_numbers(text)
        pts, _ = self.decrypt_blocks(mz.split_blocks(nums, self.block_size()))
        return mz.numbers_to_text(v for p in pts for v in p)
