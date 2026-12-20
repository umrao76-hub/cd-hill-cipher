"""Re-seeding horizon and freezing bounds of Proposition 5, in exact arithmetic.

    N(eps) = floor( ln(eps (1-k) / R) / ln k ),   N* = N(delta_phi),  delta_phi = 1/12.

Because 0 < k < 1 we have ln k < 0, so for every integer m

    m <= ln(c)/ln(k)   <=>   m ln k >= ln c   <=>   k^m >= c,      c = eps (1-k)/R.

Hence N(eps) = max{ m in Z : k^m >= c }.  This characterisation involves only
rational numbers when k, eps and R are rational, so we evaluate it with exact
:class:`~fractions.Fraction` comparisons (a floating estimate is used only as a
starting point and is always corrected exactly).  An independent
high-precision (mpmath) evaluation of the logarithmic formula is provided for
cross-checking.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Sequence

from .contraction import AffineContraction, frac_vec, sup_dist, to_fraction


def horizon_N(eps, k, R) -> int:
    """Exact N(eps) = floor(ln(eps(1-k)/R) / ln k) for rational eps, k in (0,1), R > 0."""
    eps, k, R = to_fraction(eps), to_fraction(k), to_fraction(R)
    if not (0 < k < 1):
        raise ValueError("k must lie in (0,1)")
    if R <= 0 or eps <= 0:
        raise ValueError("R and eps must be positive")
    c = eps * (1 - k) / R
    # floating starting guess, then exact correction
    def _ln(f: Fraction) -> float:  # works for arbitrarily large numerators/denominators
        return math.log(f.numerator) - math.log(f.denominator)
    m = math.floor(_ln(c) / _ln(k))
    # k^m >= c is monotone decreasing in truth value as m grows
    def ok(j: int) -> bool:
        return (k ** j) >= c  # Fraction power, exact (negative j allowed)
    while not ok(m):
        m -= 1
    while ok(m + 1):
        m += 1
    return m


def horizon_N_mpmath(eps, k, R, dps: int = 60) -> int:
    """Independent evaluation of (9) with mpmath at ``dps`` decimal digits."""
    import mpmath as mp
    with mp.workdps(dps):
        eps, k, R = (mp.mpf(to_fraction(v).numerator) / to_fraction(v).denominator for v in (eps, k, R))
        return int(mp.floor(mp.log(eps * (1 - k) / R) / mp.log(k)))


def horizon_ratio(eps, k, R) -> float:
    """The real number ln(eps(1-k)/R)/ln k (for reporting, e.g. 3.263)."""
    import mpmath as mp
    with mp.workdps(40):
        e, kk, r = (mp.mpf(to_fraction(v).numerator) / to_fraction(v).denominator for v in (eps, k, R))
        return float(mp.log(e * (1 - kk) / r) / mp.log(kk))


def dist_to_lattice(x: Fraction, q: int) -> Fraction:
    """dist(x, (1/q) Z) exactly."""
    y = x * q
    frac = y - (y.numerator // y.denominator)
    return min(frac, 1 - frac) / q


def eta(x_star: Sequence[Fraction], q: int) -> Fraction:
    """eta = min_i dist(x*_i, (1/q) Z) (Proposition 5(b))."""
    return min(dist_to_lattice(to_fraction(v), q) for v in x_star)


def R_of(T: AffineContraction, x0: Sequence) -> Fraction:
    x0 = frac_vec(x0)
    return sup_dist(T.apply(x0), x0)


def reseed_horizon(T: AffineContraction, x0: Sequence, delta_phi=Fraction(1, 12)) -> int:
    """N* = N(delta_phi) for the contraction T started at x0."""
    return horizon_N(delta_phi, T.k, R_of(T, x0))


def operational_horizon(T: AffineContraction, x0: Sequence, delta_phi=Fraction(1, 12)) -> int:
    """Horizon actually used by Algorithms 1-2.

    Assumption (documented in docs/MATHEMATICAL_ASSUMPTIONS.md): when R = 0
    (x0 is already the fixed point) or N* < 1 the manuscript's rule
    "re-seed when cnt >= N*" is read as re-seeding after every block, i.e. the
    operational horizon is max(1, N*).
    """
    R = R_of(T, x0)
    if R == 0:
        return 1
    return max(1, horizon_N(delta_phi, T.k, R))


def freezing_bounds(T: AffineContraction, x0: Sequence, diag_cells: int = 12,
                    shift_cells: int = 26) -> dict:
    """N(eta_phi), N(eta_psi) and the guaranteed freezing index (Prop. 5(b)).

    Returns ``None`` for a bound whose eta is zero (fixed point on a boundary).
    """
    xs = T.fixed_point()
    R = R_of(T, x0)
    k = T.k
    e_phi, e_psi = eta(xs, diag_cells), eta(xs, shift_cells)
    n_phi = horizon_N(e_phi, k, R) if (e_phi > 0 and R > 0) else None
    n_psi = horizon_N(e_psi, k, R) if (e_psi > 0 and R > 0) else None
    guaranteed = None
    if n_phi is not None and n_psi is not None:
        guaranteed = max(n_phi, n_psi)
    return {"x_star": xs, "R": R, "k": k, "eta_phi": e_phi, "eta_psi": e_psi,
            "N_eta_phi": n_phi, "N_eta_psi": n_psi, "N_eta_max": guaranteed}
