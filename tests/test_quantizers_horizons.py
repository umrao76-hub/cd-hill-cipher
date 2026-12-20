from fractions import Fraction as F

import pytest

from cdhill.horizons import dist_to_lattice, eta, horizon_N, horizon_N_mpmath
from cdhill.quantizers import phi, phi_p, psi, psi_p


def test_phi_psi_boundaries():
    assert phi(F(0)) == 1 and phi(F(1)) == 25
    assert phi(F(1, 12)) == 3          # left-closed cells
    assert phi(F(1, 12) - F(1, 10**9)) == 1
    assert psi(F(1)) == 0              # floor(26) mod 26
    assert psi(F(5, 26)) == 5


def test_phi_p_range():
    for p in (3, 31, 257):
        vals = {phi_p(F(j, 997), p) for j in range(998)}
        assert min(vals) >= 1 and max(vals) <= p - 1
        assert psi_p(F(1), p) == 0


def test_quantizer_rejects_outside_cube():
    with pytest.raises(ValueError):
        phi(F(11, 10))


@pytest.mark.parametrize("R", ["0.1", "0.4", "0.9"])
@pytest.mark.parametrize("k", ["0.5", "0.8", "0.9", "0.95", "0.99"])
def test_horizon_exact_vs_mpmath(k, R):
    assert horizon_N(F(1, 12), k, R) == horizon_N_mpmath(F(1, 12), k, R)


def test_horizon_characterisation():
    # N = max{m : k^m >= c}
    k, R, eps = F(1, 2), F(2, 5), F(1, 12)
    N = horizon_N(eps, k, R)
    c = eps * (1 - k) / R
    assert k ** N >= c > k ** (N + 1)


def test_horizon_integer_ratio_edge_case():
    # ln(c)/ln(k) exactly an integer: c = k^3 -> N = 3
    k = F(1, 2)
    R = F(1, 2)
    eps = k ** 3 * R / (1 - k)
    assert horizon_N(eps, k, R) == 3


def test_eta():
    assert dist_to_lattice(F(2, 5), 12) == F(1, 60)
    assert eta((F(2, 5), F(3, 5), F(1, 5), F(4, 5)), 26) == F(1, 130)
