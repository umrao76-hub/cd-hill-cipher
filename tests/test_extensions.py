import random
from fractions import Fraction as F

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import CDHillCipher, DiagonalRoundKey, PowerMapLayer
from cdhill.contraction import AffineContraction
from cdhill.extensions import (adaptive_reseed, coupled, feedback, full_matrix, higher_dim, power_map,
                               prime_field, switching)

K = I.K_BASE
T5 = AffineContraction(I.SEC5_A, I.SEC5_B)


def test_example4_coupled():
    c = CDHillCipher.base(K, I.EX4_A, I.EX4_B, I.EX4_X0, horizon=None)
    assert c.encrypt_text("MATH") == "RIFA"


def test_prop13_patterns():
    res = coupled.verify_proposition13(AffineContraction(I.EX4_A, I.EX4_B).A, 5)
    assert res["class"] == "fully coupled" and not res["walk_mismatches"]


def test_example5_and_11():
    c5 = prime_field.make_prime_field_cipher(31, K, I.EX4_A, I.EX4_B, I.EX4_X0)
    assert c5.encrypt_blocks([I.EX5_PLAIN])[0] == [(3, 1, 16, 3)]
    c11 = power_map.make_power_map_cipher(31, K, I.EX4_A, I.EX4_B, I.EX4_X0)
    ct, rk = c11.encrypt_blocks([I.EX5_PLAIN])
    assert ct == [(17, 1, 8, 17)] and rk[0].exponent == 7
    assert c11.decrypt_blocks(ct)[0] == [I.EX5_PLAIN]


def test_example6_feedback():
    c = CDHillCipher(K, feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS), DiagonalRoundKey())
    assert c.encrypt_text("MATHMATH") == "EKSTXDDG"
    assert c.decrypt_text("EKSTXDDG") == "MATHMATH"


def test_feedback_gain_bound_enforced():
    import pytest
    with pytest.raises(ValueError):
        feedback.FeedbackSchedule(T5, I.SEC5_X0, F(11, 100))


def test_example7_switching_and_lock():
    T1, T2 = AffineContraction(I.EX7_A1, I.EX7_B1), AffineContraction(I.EX7_A2, I.EX7_B2)
    c = CDHillCipher(K, switching.SwitchingSchedule(T1, T2, I.EX7_X0), DiagonalRoundKey())
    assert c.encrypt_text("HELP") == "IZWT"
    _, sel = switching.run(T1, T2, I.EX7_X0, 20)
    assert sel[0] == 1 and set(sel[1:]) == {0}


def test_example8_adaptive():
    c = CDHillCipher(K, adaptive_reseed.AdaptiveReseedSchedule(T5, I.SEC5_X0, 3), DiagonalRoundKey())
    rks = c.round_keys(2)
    assert rks[0].reseeded_after and rks[1].diag == (9, 9, 7, 15)


def test_example9_full_matrix():
    c = full_matrix.make_full_matrix_cipher(K, I.SEC5_A, I.SEC5_B, I.SEC5_X0)
    assert c.encrypt_text("MATH") == "KROE"
    assert c.decrypt_text("KROE") == "MATH"


def test_prop26_symbolic():
    s = full_matrix.symbolic_determinant(4)
    assert s["formula_holds"] and s["fallback_is_prod_a"]


def test_example10_two_by_two():
    c = CDHillCipher.base(I.EX10_K, I.EX10_A, I.EX10_B, I.EX10_X0, horizon=None)
    assert c.encrypt_text("HI") == "WG"


def test_higher_dim_round_trip():
    rng = random.Random(3)
    for b in (2, 3, 7):
        c = higher_dim.random_cipher(b, rng)
        msg = [tuple(rng.randrange(26) for _ in range(b)) for _ in range(5)]
        assert c.decrypt_blocks(c.encrypt_blocks(msg)[0])[0] == msg


def test_power_map_properties():
    assert len(power_map.reachable_exponents(31)) == 8
    assert power_map.identity_exponent_starts(31) == [1, 30]
    assert power_map.is_permutation(31, 7)
    assert power_map.additivity_counterexample(31, 7) is not None
