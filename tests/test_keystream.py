from fractions import Fraction as F

from cdhill import paper_inputs as I
from cdhill.contraction import AffineContraction, diag_frac
from cdhill.keystream import freeze_time, phi_stream, unit_counts
from cdhill.stats import chi2_log10_sf, chi2_sf_scipy, chi_square_uniform


def test_table3_counts():
    T = AffineContraction(I.SEC62_A, I.SEC62_B)
    c = unit_counts(phi_stream(T, I.SEC62_X0, 10_000, 30))
    assert {u: n for u, n in c.items() if n} == {1: 8, 3: 14, 5: 9978}


def test_chi2_log_sf_agrees_with_scipy_in_range():
    for stat, df in ((5.0, 3), (30.0, 11), (100.0, 11)):
        import math
        assert abs(chi2_log10_sf(stat, df) - math.log10(chi2_sf_scipy(stat, df))) < 1e-9


def test_chi_square_uniform():
    stat, df = chi_square_uniform([10] * 12)
    assert stat == 0 and df == 11


def test_section5_freeze_time():
    T = AffineContraction(I.SEC5_A, I.SEC5_B)
    r = freeze_time(T, I.SEC5_X0)
    assert r["freeze_block"] == 6


def test_boundary_fixed_point_case():
    # x* = 1/2 exactly on a phi- and psi-boundary, approached from below
    T = AffineContraction(diag_frac([F(1, 2)]), (F(1, 4),))
    r = freeze_time(T, (0,))
    assert r["on_boundary"]
    assert r["freeze_block"] >= 1
