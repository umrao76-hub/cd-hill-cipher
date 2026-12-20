"""Statistical helpers (chi-square with log-space p-values, binomial intervals)."""

from __future__ import annotations

import math
from typing import Sequence


def chi_square_uniform(counts: Sequence[int]) -> tuple[float, int]:
    """Pearson chi-square statistic against the uniform distribution."""
    n = sum(counts)
    k = len(counts)
    e = n / k
    stat = sum((c - e) ** 2 / e for c in counts)
    return stat, k - 1


def chi2_log10_sf(stat: float, df: int, dps: int = 50) -> float:
    """log10 P(X >= stat) for X ~ chi^2(df), via mpmath's regularised upper
    incomplete gamma at high precision (no underflow for huge statistics)."""
    import mpmath as mp
    with mp.workdps(dps):
        q = mp.gammainc(mp.mpf(df) / 2, mp.mpf(stat) / 2, mp.inf, regularized=True)
        return float(mp.log10(q))


def chi2_sf_scipy(stat: float, df: int) -> float:
    """SciPy cross-check (underflows to 0.0 for very large statistics)."""
    from scipy.stats import chi2
    return float(chi2.sf(stat, df))


def binomial_interval(p: float, n: int, z: float = 2.5758293035489) -> tuple[float, float]:
    """Normal-approximation interval p +/- z sqrt(p(1-p)/n) (default 99%)."""
    half = z * math.sqrt(p * (1 - p) / n)
    return p - half, p + half


def wilson_interval(successes: int, n: int, z: float = 2.5758293035489) -> tuple[float, float]:
    phat = successes / n
    denom = 1 + z * z / n
    centre = (phat + z * z / (2 * n)) / denom
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def binomial_two_sided_p(successes: int, n: int, p: float) -> float:
    """Exact two-sided binomial test p-value (SciPy)."""
    from scipy.stats import binomtest
    return float(binomtest(successes, n, p).pvalue)


def percentile(values: Sequence[float], q: float) -> float:
    """Linear-interpolation percentile (NumPy default method)."""
    import numpy as np
    return float(np.percentile(np.asarray(values, dtype=float), q))
