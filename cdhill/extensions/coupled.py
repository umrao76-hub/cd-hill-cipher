"""Section 7.1 -- coupled (non-diagonal) contractions and the coupling graph.

Proposition 13: for x_n = A x_{n-1} + b, d x_{n,i} / d x_{0,j} = (A^n)_{ij}, and
(A^n)_{ij} > 0 iff the coupling graph G_A has a walk of length exactly n from
j to i (edge j -> i whenever A_ij > 0).  With a positive diagonal,
(A^n)_{ij} > 0 for every n >= dist(j, i).
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from typing import Optional

from ..contraction import AffineContraction, FracMat


def mat_pow_frac(A: FracMat, n: int) -> FracMat:
    size = len(A)
    R = tuple(tuple(Fraction(int(i == j)) for j in range(size)) for i in range(size))
    for _ in range(n):
        R = tuple(tuple(sum(R[i][k] * A[k][j] for k in range(size)) for j in range(size))
                  for i in range(size))
    return R


def coupling_edges(A: FracMat) -> set[tuple[int, int]]:
    """Edges (j, i) of G_A, meaning coordinate i reads coordinate j."""
    n = len(A)
    return {(j, i) for i in range(n) for j in range(n) if A[i][j] > 0}


def walk_exists(A: FracMat, j: int, i: int, length: int) -> bool:
    """Is there a walk j -> ... -> i of exactly ``length`` edges in G_A? (BFS on layers)"""
    n = len(A)
    frontier = {j}
    for _ in range(length):
        frontier = {t for s in frontier for t in range(n) if A[t][s] > 0}
    return i in frontier


def graph_distance(A: FracMat, j: int, i: int) -> Optional[int]:
    n = len(A)
    dist = {j: 0}
    q = deque([j])
    while q:
        s = q.popleft()
        for t in range(n):
            if A[t][s] > 0 and t not in dist:
                dist[t] = dist[s] + 1
                q.append(t)
    return dist.get(i)


def classify(A: FracMat) -> str:
    n = len(A)
    off = [(i, j) for i in range(n) for j in range(n) if i != j]
    if all(A[i][j] == 0 for i, j in off):
        return "diagonal"
    if all(A[i][j] > 0 for i in range(n) for j in range(n)):
        return "fully coupled"
    return "partially coupled"


def jacobian_by_finite_difference(T: AffineContraction, x0, n: int, j: int, h=Fraction(1, 10**9)):
    """Exact finite difference (x_n(x0 + h e_j) - x_n(x0)) / h.  For an affine map
    this equals column j of A^n exactly, which independently checks Prop. 13."""
    x0 = tuple(Fraction(v) for v in x0)
    xp = tuple(v + (h if t == j else 0) for t, v in enumerate(x0))
    a = T.trajectory(x0, n)[-1]
    b = T.trajectory(xp, n)[-1]
    return tuple((bb - aa) / h for aa, bb in zip(a, b))


def verify_proposition13(A: FracMat, max_n: int = 6) -> dict:
    """Compare positivity of (A^n)_{ij} with walk existence for n = 1..max_n,
    and the padding claim when the diagonal is positive."""
    size = len(A)
    mismatches, padding_violations = [], []
    pos_diag = all(A[i][i] > 0 for i in range(size))
    for n in range(1, max_n + 1):
        P = mat_pow_frac(A, n)
        for i in range(size):
            for j in range(size):
                if (P[i][j] > 0) != walk_exists(A, j, i, n):
                    mismatches.append((n, i, j))
                if pos_diag:
                    d = graph_distance(A, j, i)
                    if d is not None and n >= d and not P[i][j] > 0:
                        padding_violations.append((n, i, j))
    return {"class": classify(A), "positive_diagonal": pos_diag, "checked_up_to": max_n,
            "walk_mismatches": mismatches, "padding_violations": padding_violations}


def random_fully_coupled(rng, b: int) -> AffineContraction:
    """Random fully coupled contraction (every A_ij > 0) on a 1/1000 grid:
    A_ij in {0.010, ..., 0.700/b}, so row sums are at most 0.705, and
    b_i <= 0.6 (1 - k).  Lemma 2 holds and 1 - k - max_i b_i > 0."""
    hi = 700 // b
    A = [[Fraction(rng.randrange(10, hi + 1), 1000) for _ in range(b)] for _ in range(b)]
    k = max(sum(row) for row in A)
    bmax = int(600 * (1 - k))
    bb = [Fraction(rng.randrange(0, bmax + 1), 1000) for _ in range(b)]
    return AffineContraction(A, bb)
