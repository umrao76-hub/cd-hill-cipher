"""Revised-manuscript statements (Prop. 18 general modulus, Prop. 29, Sec. 7.8)
and regression tests documenting the limitations of the first submission's
formulations and of the base scheme."""

import random
from fractions import Fraction
from math import gcd

import pytest

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import BaseSchedule, BidiagonalRoundKey, CDHillCipher, DiagonalRoundKey, PowerMapLayer
from cdhill.contraction import AffineContraction, diag_frac
from cdhill.extensions import feedback, higher_dim, power_map
from cdhill.extensions.coupled import random_fully_coupled
from cdhill.keystream import phi_stream
from cdhill.kpa import random_contraction
from cdhill.quantizers import BASE_Z26, prime_field_quantizers

T5 = AffineContraction(I.SEC5_A, I.SEC5_B)


# --- revised Prop. 18: g_m(c) = c/m ------------------------------------------

def test_example6_unchanged_under_g_m():
    c = CDHillCipher(I.K_BASE, feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS, modulus=26), DiagonalRoundKey())
    ct, _ = c.encrypt_blocks(mz.split_blocks(mz.text_to_numbers("MATHMATH"), 4))
    assert mz.numbers_to_text(v for b in ct for v in b) == "EKSTXDDG"


@pytest.mark.parametrize("m", [26, 3, 29, 31, 37, 257])
@pytest.mark.parametrize("d", [2, 4, 5])
def test_general_modulus_invariance_and_round_trip(m, d):
    rng = random.Random(1000 * m + d)
    T = random_fully_coupled(rng, d)
    e = feedback.max_admissible_gain(T)
    assert feedback.worst_case_coordinate(T, e, modulus=m) < 1
    assert feedback.admissible_gain(T, m) == e          # the stated bound is the binding one
    adv = feedback.FeedbackSchedule(T, [1] * d, e, modulus=m)
    for _ in range(20):
        assert all(0 <= t <= 1 for t in adv.next_point())
        adv.after_block((m - 1,) * d)
    q = BASE_Z26 if m == 26 else prime_field_quantizers(m)
    x0 = [Fraction(rng.randrange(101), 100) for _ in range(d)]
    c = CDHillCipher(higher_dim.random_invertible(d, m, rng), feedback.FeedbackSchedule(T, x0, e, horizon=4, modulus=m),
                     BidiagonalRoundKey(q), PowerMapLayer(m) if m != 26 else None)
    msg = [tuple(rng.randrange(m) for _ in range(d)) for _ in range(15)]
    assert c.decrypt_blocks(c.encrypt_blocks(msg)[0])[0] == msg


def test_feedback_modulus_must_match_cipher():
    with pytest.raises(ValueError):
        CDHillCipher(higher_dim.random_invertible(4, 31, random.Random(1)),
                     feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS, modulus=26),
                     DiagonalRoundKey(prime_field_quantizers(31)))


def test_feedback_rejects_non_canonical_ciphertext():
    s = feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS)
    s.next_point()
    with pytest.raises(ValueError):
        s.after_block((26, 0, 0, 0))


def test_regression_first_submission_g_c_over_26_over_gf257():
    """First submission: g(c) = c/26 for every modulus. Over GF(257) with the
    stated gain the worst case exceeds 1 and the iterate leaves the cube."""
    p = 257
    T = random_fully_coupled(random.Random(7), 4)
    e = feedback.max_admissible_gain(T)
    assert feedback.worst_case_coordinate(T, e, modulus=p, divisor=26) > 1
    with pytest.raises(ValueError):
        feedback.FeedbackSchedule(T, [0] * 4, e, modulus=p, divisor=26)
    s = feedback.FeedbackSchedule(T, [1] * 4, e, modulus=p, divisor=26, enforce_bound=False)
    s.next_point()
    s.after_block((p - 1,) * 4)
    with pytest.raises(AssertionError, match="Proposition 18"):
        s.next_point()


# --- revised Prop. 29 / Sec. 7.8 -------------------------------------------

@pytest.mark.parametrize("p", [3, 5, 7, 11, 13, 31, 257])
def test_power_map_identity_iff_e_congruent_1(p):
    for e in range(1, p + 1):
        if gcd(e, p - 1) != 1:
            continue
        is_id = all(pow(c, e, p) == c for c in range(p))
        assert is_id == (e % (p - 1) == 1)
        if not is_id:
            assert power_map.additivity_counterexample(p, e) is not None


@pytest.mark.parametrize("p", [5, 7, 11, 13, 31, 257])
def test_regression_identity_exponent_cases(p):
    """Regression for the first submission's 'every block nonlinear' claim:
    Definition 28 gives the identity for x_{n,1} < 1/(p-2) and x_{n,1} = 1."""
    layer = PowerMapLayer(p)
    assert power_map.identity_exponent_starts(p) == [1, p - 1]
    assert layer.exponent((Fraction(0),))[1] == 1
    assert layer.exponent((Fraction(1, p - 2) - Fraction(1, 10**9),))[1] == 1
    assert layer.exponent((Fraction(1),))[1] == p
    assert layer.exponent((Fraction(1, p - 2),))[1] % (p - 1) != 1


def test_gf3_power_map_is_always_identity():
    assert all(pow(c, e, 3) == c for e in (1, 3) for c in range(3))


def test_identity_block_is_affine_and_decrypts():
    p = 31
    T = AffineContraction(diag_frac(["0.3", "0.3", "0.3", "0.3"]), ["0.01", "0.2", "0.3", "0.4"])
    c = CDHillCipher(higher_dim.random_invertible(4, p, random.Random(3)), BaseSchedule(T, (0, 0, 0, 0)),
                     DiagonalRoundKey(prime_field_quantizers(p)), PowerMapLayer(p))
    msg = [(1, 2, 3, 4), (5, 6, 7, 8), (9, 10, 11, 12)]
    ct, rks = c.encrypt_blocks(msg)
    assert c.decrypt_blocks(ct)[0] == msg
    for rk, P, C in zip(rks, msg, ct):
        assert rk.exponent == 1                       # x_{n,1} < 1/29
        assert tuple(C) == mz.vec_add(mz.mat_vec(mz.mat_mul(c.K, rk.M, p), P, p), rk.shift, p)


# --- base-scheme limitation retained (Lemma 10) ------------------------------

def test_regression_monotone_keystream_within_epoch():
    """Lemma 10: for diagonal non-negative A the phi index sequence of every
    coordinate is monotone without re-seeding; the limitation is not resolved."""
    rng = random.Random(11)
    for _ in range(20):
        a, b, x0 = random_contraction(rng)
        T = AffineContraction(diag_frac(a), b)
        xs = T.trajectory(x0, 60)[1:]
        for i in range(4):
            seq = [x[i] for x in xs]
            assert all(u <= v for u, v in zip(seq, seq[1:])) or all(u >= v for u, v in zip(seq, seq[1:]))


def test_regression_table3_non_uniform():
    T = AffineContraction(I.SEC62_A, I.SEC62_B)
    stream = phi_stream(T, I.SEC62_X0, 10_000, 30)
    assert set(stream) <= {1, 3, 5}
