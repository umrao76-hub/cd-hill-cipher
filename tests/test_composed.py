"""Composition of the trajectory-level extensions (Sec. 7.10, Table 5)."""

import random
from fractions import Fraction

import pytest

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import BaseSchedule, BidiagonalRoundKey, CDHillCipher, DiagonalRoundKey, PowerMapLayer
from cdhill.contraction import AffineContraction, all_ones
from cdhill.extensions import adaptive_reseed, feedback, higher_dim, switching
from cdhill.extensions.composed import ComposedSchedule
from cdhill.quantizers import prime_field_quantizers

K = mz.as_matrix(I.K_BASE)
T5 = AffineContraction(I.SEC5_A, I.SEC5_B)
T1, T2 = AffineContraction(I.EX7_A1, I.EX7_B1), AffineContraction(I.EX7_A2, I.EX7_B2)
MSG = mz.split_blocks(mz.text_to_numbers("THECONTRACTIONDRIVESTHEKEYSCHEDULEXX"), 4)


def _run(schedule):
    c = CDHillCipher(K, schedule, DiagonalRoundKey())
    ct, rks = c.encrypt_blocks(MSG)
    return ct, [rk.material for rk in rks]


@pytest.mark.parametrize("reference, composed", [
    (lambda: BaseSchedule(T5, I.SEC5_X0, 3), lambda: ComposedSchedule(T5, I.SEC5_X0, horizon=3)),
    (lambda: BaseSchedule(T5, I.SEC5_X0), lambda: ComposedSchedule(T5, I.SEC5_X0)),
    (lambda: feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS),
     lambda: ComposedSchedule(T5, I.SEC5_X0, eps=I.EX6_EPS)),
    (lambda: feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS, horizon=3),
     lambda: ComposedSchedule(T5, I.SEC5_X0, eps=I.EX6_EPS, horizon=3)),
    (lambda: switching.SwitchingSchedule(T1, T2, I.EX7_X0), lambda: ComposedSchedule((T1, T2), I.EX7_X0)),
    (lambda: adaptive_reseed.AdaptiveReseedSchedule(T5, I.SEC5_X0, 3),
     lambda: ComposedSchedule(T5, I.SEC5_X0, adaptive_M=3)),
    (lambda: adaptive_reseed.AdaptiveReseedSchedule(T5, I.SEC5_X0, 5, horizon=4),
     lambda: ComposedSchedule(T5, I.SEC5_X0, adaptive_M=5, horizon=4)),
])
def test_single_extension_equivalence(reference, composed):
    assert _run(reference()) == _run(composed())


def test_example6_through_composed_schedule():
    c = CDHillCipher(K, ComposedSchedule(T5, I.SEC5_X0, eps=I.EX6_EPS), DiagonalRoundKey())
    ct, _ = c.encrypt_blocks(mz.split_blocks(mz.text_to_numbers("MATHMATH"), 4))
    assert mz.numbers_to_text(v for b in ct for v in b) == "EKSTXDDG"   # block 2 = XDDG (IQFO without feedback)


def test_sufficient_gain_bound():
    e = feedback.max_admissible_gain(T5)
    assert feedback.sufficient_gain_bound(T5) == e * Fraction(26, 25)
    assert feedback.sufficient_gain_bound(T5, 257, 257) == e * Fraction(257, 256)
    assert feedback.sufficient_gain_bound(T5, 257, 26) == e * Fraction(26, 256)
    assert feedback.admissible_gain(T5) == e                  # revised Prop. 18: stated bound
    assert feedback.admissible_gain(T5, 257) == e
    assert feedback.admissible_gain(T5, 257, 26) == e * Fraction(26, 256)
    assert feedback.worst_case_coordinate(T5, e) <= 1
    assert feedback.worst_case_coordinate(T5, e, 257, 257) <= 1
    assert feedback.worst_case_coordinate(T5, e, 257, 26) > 1


def test_bound_enforced_for_modulus():
    e = feedback.max_admissible_gain(T5)
    ComposedSchedule(T5, I.SEC5_X0, eps=e, modulus=257)
    with pytest.raises(ValueError):          # first-submission divisor 26 over GF(257)
        ComposedSchedule(T5, I.SEC5_X0, eps=e, modulus=257, divisor=26)


def test_switching_bound_uses_every_map():
    eps = feedback.admissible_gain(T2)     # T2 has the smaller bound
    assert eps < feedback.admissible_gain(T1)
    ComposedSchedule((T1, T2), I.EX7_X0, eps=eps)
    with pytest.raises(ValueError):
        ComposedSchedule((T1, T2), I.EX7_X0, eps=feedback.admissible_gain(T1))


def test_invalid_arguments():
    with pytest.raises(ValueError):
        ComposedSchedule((T1, T2, T5), I.EX7_X0)
    with pytest.raises(ValueError):
        ComposedSchedule(T5, I.SEC5_X0, adaptive_M=1)


def _coupled(b):
    return AffineContraction(all_ones(Fraction(1, 20), b), [Fraction(1, 10)] * b)   # k = b/20


@pytest.mark.parametrize("p, b", [(31, 4), (257, 5)])
@pytest.mark.parametrize("maps, M", [(1, 3), (2, None), (2, 3)])
def test_rich_instantiation_round_trip(p, b, maps, M):
    rng = random.Random(p * 10 + b + maps)
    T = _coupled(b)
    T_alt = AffineContraction(all_ones(Fraction(1, 25), b), [Fraction(3, 10)] + [Fraction(1, 20)] * (b - 1))
    ms = (T, T_alt)[:maps]
    eps = min(feedback.max_admissible_gain(t) for t in ms)
    x0 = [Fraction(rng.randrange(101), 100) for _ in range(b)]
    sch = ComposedSchedule(ms, x0, horizon=6, eps=eps, modulus=p, adaptive_M=M)
    c = CDHillCipher(higher_dim.random_invertible(b, p, rng), sch,
                     BidiagonalRoundKey(prime_field_quantizers(p)), PowerMapLayer(p))
    msg = [tuple(rng.randrange(p) for _ in range(b)) for _ in range(25)]
    ct, _ = c.encrypt_blocks(msg)
    assert c.decrypt_blocks(ct)[0] == msg


def test_regression_first_submission_def17_over_gf257_leaves_cube():
    """Regression: the first submission's g(c) = c/26 is not admissible over GF(257)."""
    p, b = 257, 5
    T = _coupled(b)
    sch = ComposedSchedule(T, [Fraction(1, 2)] * b, eps=feedback.max_admissible_gain(T), modulus=p,
                           divisor=26, enforce_bound=False)
    sch.next_point()
    sch.after_block((p - 1,) * b)
    with pytest.raises(AssertionError, match="Proposition 18"):
        sch.next_point()
