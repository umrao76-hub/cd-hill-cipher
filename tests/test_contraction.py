from fractions import Fraction as F

import pytest

from cdhill.contraction import AffineContraction, ExactState, diag_frac, sup_dist
from cdhill import paper_inputs as I


def test_float_rejected():
    with pytest.raises(TypeError):
        AffineContraction(((0.5,),), (0.1,))


def test_section5_fixed_point_and_iterates():
    T = AffineContraction(I.SEC5_A, I.SEC5_B)
    assert T.k == F(1, 2)
    assert T.fixed_point() == (F(2, 5), F(3, 5), F(1, 5), F(4, 5))
    traj = T.trajectory(I.SEC5_X0, 3)
    assert traj[3] == (F(7, 20), F(21, 40), F(7, 40), F(7, 10))


def test_lemma2_detection():
    assert AffineContraction(I.SEC5_A, I.SEC5_B).satisfies_lemma2()
    assert not AffineContraction(diag_frac([F(1, 2)] * 2), (F(3, 5), 0)).satisfies_lemma2()


def test_exact_state_matches_fraction_iteration():
    T = AffineContraction(I.SEC62_A, I.SEC62_B)
    s = ExactState.from_fractions(I.SEC62_X0)
    x = tuple(F(0) for _ in range(4))
    for _ in range(40):
        T.step_state(s)
        x = T.apply(x)
        assert s.to_fractions() == x


def test_rotation_and_add():
    s = ExactState.from_fractions((F(1, 2), F(1, 3), F(1, 4)))
    s.rotate_left()
    assert s.to_fractions() == (F(1, 3), F(1, 4), F(1, 2))
    s.add_fractions((F(1, 6), 0, 0))
    assert s.to_fractions()[0] == F(1, 2)


def test_a_priori_bound_holds():
    T = AffineContraction(I.SEC62_A, I.SEC62_B)
    xs = T.fixed_point()
    for n, x in enumerate(T.trajectory(I.SEC62_X0, 60)):
        assert sup_dist(x, xs) <= T.a_priori_bound(I.SEC62_X0, n)
