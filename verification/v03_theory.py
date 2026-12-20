"""Lemma 2, Propositions 3-4 and Lemma 10 (monotone trajectories)."""

from __future__ import annotations

import itertools
import random
from fractions import Fraction

from cdhill import modular as mz
from cdhill.cipher import CDHillCipher
from cdhill.contraction import AffineContraction, diag_frac, in_unit_cube
from cdhill.keystream import count_changes, key_material_stream
from cdhill.kpa import GRID, random_contraction, random_gl
from cdhill.report import Recorder

from .common import Context

NAME = "Lemma 2, Propositions 3-4, Lemma 10"


def random_dense_contraction(rng: random.Random, b: int = 4):
    """Dense A >= 0 with all row sums equal to k ~ U(0.3, 0.95) and b_i ~ U(0, 1-k)."""
    k = Fraction(rng.randrange(3 * GRID // 10, 95 * GRID // 100 + 1), GRID)
    A = []
    for _ in range(b):
        w = [Fraction(rng.randrange(1, GRID + 1), GRID) for _ in range(b)]
        s = sum(w)
        A.append([k * v / s for v in w])
    bb = [(1 - k) * Fraction(rng.randrange(GRID + 1), GRID) for _ in range(b)]
    return A, bb


def is_monotone(seq) -> bool:
    inc = all(x <= y for x, y in zip(seq, seq[1:]))
    dec = all(x >= y for x, y in zip(seq, seq[1:]))
    return inc or dec


def run(ctx: Context):
    r = Recorder(NAME)
    rng = random.Random(20262)
    n_inst = 50 if ctx.quick else 200

    # --- Lemma 2 (exact proof per instance: affine image of the 16 vertices) ----
    lemma2_ok = True
    for _ in range(n_inst):
        A, b = random_dense_contraction(rng)
        T = AffineContraction(A, b)
        assert T.satisfies_lemma2()
        for v in itertools.product((0, 1), repeat=4):
            if not in_unit_cube(T.apply(v)):
                lemma2_ok = False
    r.prop("lemma2.vertices", "T(X) is contained in X (checked exactly on all 16 cube vertices; "
           "sufficient because T is affine and X is convex)", lemma2_ok, {"instances": n_inst},
           location="Lemma 2")

    # --- Proposition 3: fixed point -----------------------------------------
    fp_ok = True
    for _ in range(n_inst):
        A, b = random_dense_contraction(rng)
        T = AffineContraction(A, b)
        xs = T.fixed_point()
        if T.apply(xs) != xs or not in_unit_cube(xs):
            fp_ok = False
    r.prop("prop3.fixed_point", "x* = (I-A)^{-1} b satisfies T(x*) = x* exactly and lies in X", fp_ok,
           {"instances": n_inst}, location="Prop. 3")

    # --- Proposition 4: correctness ---------------------------------------------
    rt_ok, det_ok, blocks_done = True, True, 0
    for _ in range(n_inst // 2):
        K, _ = random_gl(rng)
        a, b, x0 = random_contraction(rng)
        c = CDHillCipher.base(K, diag_frac(a), b, x0)
        msg = [tuple(rng.randrange(26) for _ in range(4)) for _ in range(40)]
        cts, rks = c.encrypt_blocks(msg)
        pts, _ = c.decrypt_blocks(cts)
        rt_ok &= (pts == msg)
        blocks_done += len(msg)
        for rk in rks:
            det_ok &= mz.is_unit(mz.det_mod(mz.mat_mul(c.K, rk.M, 26), 26), 26)
    r.prop("prop4.roundtrip", "Decryption (7) inverts encryption (6) for random keys, seeds and "
           "40-block messages with re-seeding", rt_ok, {"blocks": blocks_done}, location="Prop. 4")
    r.prop("prop4.round_keys_invertible", "Every round matrix K_n = K D_n is invertible mod 26", det_ok,
           location="Prop. 4")

    # --- Lemma 10 ---------------------------------------------------------------
    # (a) diagonal A: every coordinate monotone for every seed
    diag_ok = True
    for _ in range(n_inst // 2):
        a, b, x0 = random_contraction(rng)
        T = AffineContraction(diag_frac(a), b)
        traj = T.trajectory(x0, 80)
        for i in range(4):
            diag_ok &= is_monotone([x[i] for x in traj])
    r.prop("lemma10.diagonal", "Diagonal A >= 0: each coordinate sequence is monotone (random seeds)",
           diag_ok, location="Lemma 10")

    # (b) dense A >= 0 with x1 >= x0 (x0 = 0) or x1 <= x0 (x0 = (1,1,1,1))
    dense_ok = True
    for _ in range(n_inst // 2):
        A, b = random_dense_contraction(rng)
        T = AffineContraction(A, b)
        for x0 in ((0, 0, 0, 0), (1, 1, 1, 1)):
            traj = T.trajectory(x0, 60)
            for i in range(4):
                dense_ok &= is_monotone([x[i] for x in traj])
    r.prop("lemma10.dense_signed", "Dense A >= 0 with x1 >= x0 (or x1 <= x0): componentwise monotone",
           dense_ok, location="Lemma 10")

    # (c) the sign hypothesis matters for non-diagonal A: search for a counterexample
    found = None
    for _ in range(200):
        A, b = random_dense_contraction(rng)
        T = AffineContraction(A, b)
        x0 = [Fraction(rng.randrange(GRID + 1), GRID) for _ in range(4)]
        traj = T.trajectory(x0, 30)
        bad = [i for i in range(4) if not is_monotone([x[i] for x in traj])]
        if bad:
            found = {"coordinate": bad[0] + 1}
            break
    r.info("lemma10.hypothesis_needed", "Without the sign condition a dense A >= 0 can give a "
           "non-monotone coordinate (counterexample found by random search)", found or "none found",
           location="Lemma 10")

    # (d) change counts per epoch: phi at most 11, psi at most 25 (diagonal A)
    counts_ok, max_phi, max_psi = True, 0, 0
    for _ in range(n_inst // 4):
        a, b, x0 = random_contraction(rng)
        T = AffineContraction(diag_frac(a), b)
        epoch = rng.randrange(5, 120)
        stream = key_material_stream(T, x0, epoch * 4, epoch)
        for e in range(4):
            seg = stream[e * epoch:(e + 1) * epoch]
            for i in range(4):
                cp = count_changes([s[0][i] for s in seg])
                cs = count_changes([s[1][i] for s in seg])
                max_phi, max_psi = max(max_phi, cp), max(max_psi, cs)
                counts_ok &= (cp <= 11 and cs <= 25)
    r.prop("lemma10.change_counts", "Within an epoch each phi-coordinate changes <= 11 times and each "
           "psi-coordinate <= 25 times", counts_ok, {"max_phi_changes": max_phi, "max_psi_changes": max_psi},
           location="Lemma 10")
    return r.checks
