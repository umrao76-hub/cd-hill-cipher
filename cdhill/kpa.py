"""Classical linear known-plaintext attack (manuscript Proposition 7, Section 6.1).

Solver (Proposition 7(a)): from b+1 pairs (P_i, C_i), i = 0..b, with
Delta P = [P_1 - P_0 | ... | P_b - P_0] invertible modulo m,

    K_hat = Delta C (Delta P)^{-1},    v_hat = C_0 - K_hat P_0.

Experiment protocol (Section 6.1, reproduced as stated; every random choice
is drawn from ``random.Random(seed)`` in the fixed order documented in
:func:`run_trial`):

* K uniform on GL_4(Z_26) by rejection sampling;
* diagonal contraction a_i ~ U(0.3, 0.95), k = max a_i, b_i ~ U(0, 1-k),
  x0 ~ U([0,1]^4).  To keep the arithmetic exact, each uniform draw is taken
  on a rational grid of resolution 10^-6 (see docs/MATHEMATICAL_ASSUMPTIONS.md);
* six plaintext blocks P_0..P_5, with P_0..P_4 resampled until Delta P is
  invertible modulo 26;
* the CD-Hill cipher enciphers P_0..P_5 as blocks n = 1..6 of one message
  (Algorithm 1, re-seeding every max(1, N*) blocks);
* the static affine cipher C = K P + v uses the same K and a uniform shift v.

Diagnostics recorded beyond the manuscript: whether K_hat equals one of the
round matrices K D_n (round-key recovery), the number of distinct round keys
among the six blocks, and whether a re-seed occurred inside the six blocks.
"""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import Sequence

from . import modular as mz
from .cipher import CDHillCipher, RoundKey
from .contraction import diag_frac
from .horizons import operational_horizon, reseed_horizon, R_of
from .contraction import AffineContraction

GRID = 10 ** 6  # resolution of the rational grid used for uniform draws


# ---------------------------------------------------------------------------
# Static affine Hill cipher and the solver
# ---------------------------------------------------------------------------

def static_encrypt(K: mz.Matrix, v: Sequence[int], P: Sequence[int], m: int = 26) -> mz.Vector:
    return mz.vec_add(mz.mat_vec(K, P, m), v, m)


def delta_matrix(blocks: Sequence[Sequence[int]], m: int = 26) -> mz.Matrix:
    """[B_1 - B_0 | ... | B_b - B_0] (columns)."""
    return mz.columns_to_matrix([mz.vec_sub(B, blocks[0], m) for B in blocks[1:]])


def linear_kpa_solve(P: Sequence[Sequence[int]], C: Sequence[Sequence[int]], m: int = 26):
    """Return (K_hat, v_hat) from b+1 pairs; raises if Delta P is singular."""
    dP = delta_matrix(P, m)
    dC = delta_matrix(C, m)
    K_hat = mz.mat_mul(dC, mz.mat_inv_mod(dP, m), m)
    v_hat = mz.vec_sub(C[0], mz.mat_vec(K_hat, P[0], m), m)
    return K_hat, v_hat


def error_matrix(K: mz.Matrix, rks: Sequence[RoundKey], P: Sequence[Sequence[int]], m: int = 26) -> mz.Matrix:
    """E = [e_1 | ... | e_b], e_i = K((D_i - I)P_i - (D_0 - I)P_0) + (v_i - v_0)   (eq. (10))."""
    b = len(K)
    I = mz.identity(b)
    def term(i):
        return mz.mat_vec(mz.mat_sub(rks[i].M, I), P[i])
    cols = []
    for i in range(1, b + 1):
        inner = mz.vec_sub(term(i), term(0))
        cols.append(mz.vec_add(mz.mat_vec(K, inner, m), mz.vec_sub(rks[i].shift, rks[0].shift, m), m))
    return mz.columns_to_matrix(cols)


# ---------------------------------------------------------------------------
# Random instance generation
# ---------------------------------------------------------------------------

def uniform_grid(rng: random.Random, lo: Fraction, hi: Fraction) -> Fraction:
    """Uniform draw on {lo + (hi-lo) j / GRID : j = 0..GRID} (exact rational)."""
    return lo + (hi - lo) * Fraction(rng.randrange(GRID + 1), GRID)


def random_gl(rng: random.Random, b: int = 4, m: int = 26) -> tuple[mz.Matrix, int]:
    """Uniform element of GL_b(Z_m) by rejection sampling; returns (K, attempts)."""
    attempts = 0
    while True:
        attempts += 1
        K = mz.as_matrix([[rng.randrange(m) for _ in range(b)] for _ in range(b)])
        if mz.is_invertible_mod(K, m):
            return K, attempts


def random_contraction(rng: random.Random, b: int = 4,
                       a_lo=Fraction(3, 10), a_hi=Fraction(95, 100)):
    a = [uniform_grid(rng, a_lo, a_hi) for _ in range(b)]
    k = max(a)
    bb = [uniform_grid(rng, Fraction(0), 1 - k) for _ in range(b)]
    x0 = [uniform_grid(rng, Fraction(0), Fraction(1)) for _ in range(b)]
    return a, bb, x0


def random_plaintexts(rng: random.Random, b: int = 4, m: int = 26):
    """P_0..P_b conditioned on Delta P invertible, then one extra block P_{b+1}."""
    tries = 0
    while True:
        tries += 1
        P = [tuple(rng.randrange(m) for _ in range(b)) for _ in range(b + 1)]
        if mz.is_invertible_mod(delta_matrix(P, m), m):
            break
    extra = tuple(rng.randrange(m) for _ in range(b))
    return P + [extra], tries


# ---------------------------------------------------------------------------
# One trial
# ---------------------------------------------------------------------------

@dataclass
class TrialResult:
    seed: int
    trial: int
    k: str
    R: str
    N_star: int
    horizon_used: int
    reseed_within_6: bool
    distinct_round_keys: int
    det_K: int
    # static affine cipher
    static_recovered: bool
    # CD-Hill
    det_K_hat: int
    K_hat_equals_K: bool
    K_hat_singular: bool
    v_hat_equals_v1: bool
    K_hat_equals_some_round_matrix: bool
    sixth_block_decrypted: bool
    identity10_holds: bool
    E_is_zero: bool


def run_trial(rng: random.Random, seed: int, trial: int, b: int = 4, m: int = 26,
              keep_objects: bool = False, reseed: bool = True):
    """Draw order: K, (a, b, x0), static shift v, plaintexts.  Changing this
    order changes the random stream and therefore the trial-level results."""
    K, _ = random_gl(rng, b, m)
    a, bb, x0 = random_contraction(rng, b)
    v_static = tuple(rng.randrange(m) for _ in range(b))
    P, _ = random_plaintexts(rng, b, m)

    # --- static affine Hill cipher ---
    C_static = [static_encrypt(K, v_static, p, m) for p in P]
    Ks, vs = linear_kpa_solve(P[:b + 1], C_static[:b + 1], m)
    static_ok = (Ks == K and vs == v_static)

    # --- CD-Hill (Algorithm 1) ---
    A = diag_frac(a)
    T = AffineContraction(A, bb)
    horizon = operational_horizon(T, x0) if reseed else None
    R = R_of(T, x0)
    n_star = reseed_horizon(T, x0) if R > 0 else 0
    cipher = CDHillCipher.base(K, A, bb, x0, horizon=horizon)
    C, rks = cipher.encrypt_blocks(P)
    K_hat, v_hat = linear_kpa_solve(P[:b + 1], C[:b + 1], m)
    det_hat = mz.det_mod(K_hat, m)
    singular = not mz.is_unit(det_hat, m)
    decrypted = False
    if not singular:
        K_hat_inv = mz.mat_inv_mod(K_hat, m)
        guess = mz.mat_vec(K_hat_inv, mz.vec_sub(C[b + 1], v_hat, m), m)
        decrypted = guess == tuple(P[b + 1])

    # identity (10): K_hat = K + E (Delta P)^{-1}
    E = error_matrix(K, rks, P, m)
    dP_inv = mz.mat_inv_mod(delta_matrix(P[:b + 1], m), m)
    rhs = mz.mat_add(K, mz.mat_mul(E, dP_inv, m), m)
    round_mats = {mz.mat_mul(K, rk.M, m) for rk in rks}

    res = TrialResult(
        seed=seed, trial=trial, k=str(T.k), R=str(R), N_star=n_star,
        horizon_used=horizon if horizon is not None else 0,
        reseed_within_6=any(rk.reseeded_after for rk in rks[:-1]),
        distinct_round_keys=len({rk.material for rk in rks}),
        det_K=mz.det_mod(K, m),
        static_recovered=static_ok,
        det_K_hat=det_hat,
        K_hat_equals_K=(K_hat == K),
        K_hat_singular=singular,
        v_hat_equals_v1=(v_hat == rks[0].shift),
        K_hat_equals_some_round_matrix=(K_hat in round_mats),
        sixth_block_decrypted=decrypted,
        identity10_holds=(rhs == K_hat),
        E_is_zero=all(v == 0 for row in E for v in row),
    )
    if keep_objects:
        return res, {"K": K, "A": A, "b": bb, "x0": x0, "P": P, "C": C, "rks": rks,
                     "K_hat": K_hat, "v_hat": v_hat, "E": E}
    return res


def run_experiment(seed: int, trials: int = 1000, reseed: bool = True) -> list[TrialResult]:
    """``reseed=False`` is a sensitivity variant (no rotation inside the six blocks);
    the random stream is identical, so trials are paired with the main run."""
    rng = random.Random(seed)
    return [run_trial(rng, seed, t, reseed=reseed) for t in range(1, trials + 1)]


def summarize(results: Sequence[TrialResult]) -> dict:
    n = len(results)
    cnt = lambda f: sum(1 for r in results if f(r))
    inv = [r for r in results if not r.K_hat_singular]
    return {
        "seed": results[0].seed if results else None,
        "trials": n,
        "static_recovered": cnt(lambda r: r.static_recovered),
        "cd_K_hat_equals_K": cnt(lambda r: r.K_hat_equals_K),
        "cd_K_hat_differs": cnt(lambda r: not r.K_hat_equals_K),
        "cd_singular": cnt(lambda r: r.K_hat_singular),
        "cd_singular_rate": cnt(lambda r: r.K_hat_singular) / n if n else None,
        "cd_invertible": len(inv),
        "cd_sixth_block_decrypted": sum(1 for r in inv if r.sixth_block_decrypted),
        "cd_round_matrix_recovered": cnt(lambda r: r.K_hat_equals_some_round_matrix),
        "identity10_holds": cnt(lambda r: r.identity10_holds),
        "E_zero": cnt(lambda r: r.E_is_zero),
        "reseed_within_6": cnt(lambda r: r.reseed_within_6),
        "all_round_keys_equal": cnt(lambda r: r.distinct_round_keys == 1),
    }


def trial_rows(results: Sequence[TrialResult]) -> list[dict]:
    return [asdict(r) for r in results]
