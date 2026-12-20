"""Key-stream distribution and freezing analyses (manuscript Section 6.2).

* :func:`phi_stream` generates the quantised stream phi(x_{n,1}) (or any
  coordinate) for many blocks, with optional rotation re-seeding, using the
  exact shared-denominator engine (no rounding at any step).
* :func:`freeze_time` finds the block index from which the round key
  (D_n, v_n) is constant forever, for a contraction run without re-seeding.
  It iterates until the iterate is provably inside the final cells
  (Proposition 5(b)) and *additionally* confirms constancy over an extra
  window, so the reported value does not rest on the proposition alone.
"""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import Optional, Sequence

from .contraction import AffineContraction, ExactState, diag_frac, frac_vec
from .horizons import freezing_bounds, horizon_N, R_of, reseed_horizon
from .kpa import random_contraction, random_gl
from .quantizers import UNITS_26


def phi_stream(T: AffineContraction, x0: Sequence, blocks: int, reseed_every: Optional[int],
               coord: int = 0) -> list[int]:
    """phi(x_{n,coord}) for n = 1..blocks (Algorithm 1 ordering: quantise, then
    count, then re-seed by rotation when the counter reaches ``reseed_every``)."""
    s = ExactState.from_fractions(frac_vec(x0))
    out, cnt = [], 0
    for n in range(1, blocks + 1):
        T.step_state(s)
        j = min(s.floor_scaled(coord, 12), 11)
        out.append(UNITS_26[j])
        cnt += 1
        if reseed_every is not None and cnt >= reseed_every:
            s.rotate_left()
            cnt = 0
        if n % 512 == 0:
            s.normalize()
    return out


def key_material_stream(T: AffineContraction, x0: Sequence, blocks: int,
                        reseed_every: Optional[int]) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """Full (phi-indices, psi-values) per block, exact."""
    s = ExactState.from_fractions(frac_vec(x0))
    out, cnt = [], 0
    b = T.dim
    for n in range(1, blocks + 1):
        T.step_state(s)
        out.append((tuple(min(s.floor_scaled(i, 12), 11) for i in range(b)),
                    tuple(s.floor_scaled(i, 26) % 26 for i in range(b))))
        cnt += 1
        if reseed_every is not None and cnt >= reseed_every:
            s.rotate_left()
            cnt = 0
        if n % 512 == 0:
            s.normalize()
    return out


def unit_counts(stream: Sequence[int]) -> dict[int, int]:
    c = Counter(stream)
    return {u: c.get(u, 0) for u in UNITS_26}


def count_changes(seq: Sequence) -> int:
    return sum(1 for a, b in zip(seq, seq[1:]) if a != b)


# ---------------------------------------------------------------------------
# Freezing
# ---------------------------------------------------------------------------

@dataclass
class FreezeResult:
    seed: int
    instance: int
    k: str
    R: str
    N_star: Optional[int]
    freeze_block: int           # first block n >= 1 from which (D_n, v_n) is constant
    last_change_block: int      # last n with key_n != key_{n-1} (0 if never changes)
    N_eta_phi: Optional[int]
    N_eta_psi: Optional[int]
    guaranteed_bound: Optional[int]   # max(N(eta_phi), N(eta_psi)): constant for n > bound
    bound_respected: Optional[bool]   # freeze_block <= guaranteed_bound + 1
    distinct_keys: int
    blocks_examined: int
    on_boundary: bool


def freeze_time(T: AffineContraction, x0: Sequence, confirm_window: int = 64,
                hard_cap: int = 200_000) -> dict:
    """Exact freezing index of the key stream without re-seeding.

    Method: compute the key stream until block ``n_stop = guaranteed + 1 +
    confirm_window`` where ``guaranteed`` is max(N(eta_phi), N(eta_psi)) from
    Proposition 5(b).  If the fixed point lies on a cell boundary (eta = 0) the
    proposition gives no bound; we then use monotonicity per coordinate
    (Lemma 10, valid for diagonal A >= 0) to know the eventual cell and stop
    once every coordinate has reached it, plus the confirmation window.
    """
    fb = freezing_bounds(T, x0)
    guaranteed = fb["N_eta_max"]
    b = T.dim
    on_boundary = guaranteed is None and fb["R"] > 0
    s = ExactState.from_fractions(frac_vec(x0))
    keys = []
    if fb["R"] == 0:  # x0 is the fixed point: the key never changes
        return {"freeze_block": 1, "last_change_block": 0, "distinct": 1, "examined": 1,
                "bounds": fb, "on_boundary": False}

    if guaranteed is not None:
        n_stop = max(guaranteed, 0) + 1 + confirm_window
    else:
        n_stop = None
        if not (T.is_diagonal() and T.is_nonnegative()):
            raise ValueError("boundary case only supported for diagonal non-negative A")
        xs = fb["x_star"]
        x0f = frac_vec(x0)
        target = []
        for i in range(b):
            def eventual(q, cap):
                y = xs[i] * q
                fl = y.numerator // y.denominator
                if x0f[i] < xs[i] and y == fl:  # approaching a boundary from below
                    fl -= 1
                return min(fl, cap) if cap is not None else fl % q
            target.append((eventual(12, 11), eventual(26, None)))
    n = 0
    reach_n = None
    while True:
        n += 1
        T.step_state(s)
        key = (tuple(min(s.floor_scaled(i, 12), 11) for i in range(b)),
               tuple(s.floor_scaled(i, 26) % 26 for i in range(b)))
        keys.append(key)
        if n % 256 == 0:
            s.normalize()
        if n_stop is not None:
            if n >= n_stop:
                break
        else:
            reached = all(key[0][i] == target[i][0] and key[1][i] == target[i][1] for i in range(b))
            if reached and reach_n is None:
                reach_n = n
            if reach_n is not None and n >= reach_n + confirm_window:
                break
        if n > hard_cap:
            raise RuntimeError("freeze detection exceeded the hard cap")
    last_change = 0
    for j in range(1, len(keys)):
        if keys[j] != keys[j - 1]:
            last_change = j + 1  # block index of keys[j]
    freeze_block = max(last_change, 1)
    return {"freeze_block": freeze_block, "last_change_block": last_change,
            "distinct": len(set(keys)), "examined": len(keys), "bounds": fb,
            "on_boundary": on_boundary}


def freezing_experiment(seed: int, instances: int = 1000) -> list[FreezeResult]:
    """Section 6.2 last paragraph: the Section 6.1 setting (diagonal A,
    a_i ~ U(0.3,0.95), b_i ~ U(0,1-k), x0 ~ U(cube)), no re-seeding.  The base
    key K is drawn too (same draw order as the KPA experiment) although it
    does not influence (D_n, v_n)."""
    rng = random.Random(seed)
    out = []
    for t in range(1, instances + 1):
        random_gl(rng)
        a, bb, x0 = random_contraction(rng)
        T = AffineContraction(diag_frac(a), bb)
        fr = freeze_time(T, x0)
        fb = fr["bounds"]
        R = fb["R"]
        bound = fb["N_eta_max"]
        out.append(FreezeResult(
            seed=seed, instance=t, k=str(T.k), R=str(R),
            N_star=reseed_horizon(T, x0) if R > 0 else None,
            freeze_block=fr["freeze_block"], last_change_block=fr["last_change_block"],
            N_eta_phi=fb["N_eta_phi"], N_eta_psi=fb["N_eta_psi"], guaranteed_bound=bound,
            bound_respected=(fr["freeze_block"] <= max(bound, 0) + 1) if bound is not None else None,
            distinct_keys=fr["distinct"], blocks_examined=fr["examined"],
            on_boundary=fr["on_boundary"]))
    return out


def freeze_rows(results: Sequence[FreezeResult]) -> list[dict]:
    return [asdict(r) for r in results]
