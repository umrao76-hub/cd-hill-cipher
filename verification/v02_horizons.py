"""Table 1 (re-seeding horizon), the a priori bound (2) and Proposition 5(a)."""

from __future__ import annotations

import random
from fractions import Fraction

from cdhill import paper_inputs as I
from cdhill.contraction import AffineContraction, diag_frac, sup_dist
from cdhill.horizons import horizon_N, horizon_N_mpmath, horizon_ratio, reseed_horizon
from cdhill.kpa import random_contraction
from cdhill.report import Recorder, write_csv

from .common import Context

NAME = "Re-seeding horizon (Table 1), a priori bound (2), Proposition 5(a)"


def run(ctx: Context):
    r = Recorder(NAME)
    delta = Fraction(1, 12)

    # --- Table 1 -----------------------------------------------------------
    rows, table, mp_agree = [], {}, True
    for R in I.TABLE1_R:
        vals = []
        for k in I.TABLE1_K:
            n_exact = horizon_N(delta, k, R)
            n_mp = horizon_N_mpmath(delta, k, R)
            mp_agree &= (n_exact == n_mp)
            vals.append(n_exact)
            rows.append({"R": R, "k": k, "ratio": round(horizon_ratio(delta, k, R), 6),
                         "N_star_exact": n_exact, "N_star_mpmath60": n_mp})
        table[R] = tuple(vals)
    write_csv(ctx.path("tables", "table1_reseed_horizon.csv"), rows)
    r.exact("table1", "N* for R in {0.1,0.4,0.9} x k in {0.5,...,0.99} (exact rational evaluation)",
            table, key="table1")
    r.prop("table1.mpmath_crosscheck", "Exact evaluation agrees with an independent 60-digit mpmath evaluation",
           mp_agree, location="Table 1")
    ctx.artifacts["table1_rows"] = rows

    # --- bound (2) and Proposition 5(a) on random instances -------------------
    rng = random.Random(20261)
    n_inst = 60 if ctx.quick else 300
    bound_ok, prop5a_ok, cells_ok, checked = True, True, True, 0
    examples = []
    for t in range(n_inst):
        a, b, x0 = random_contraction(rng)
        T = AffineContraction(diag_frac(a), b)
        xs = T.fixed_point()
        R = sup_dist(T.apply(x0), x0)
        if R == 0:
            continue
        n_star = reseed_horizon(T, x0)
        steps = max(n_star, 0) + 40
        traj = T.trajectory(x0, steps)
        k = T.k
        for n, x in enumerate(traj):
            err = sup_dist(x, xs)
            checked += 1
            if err > k ** n / (1 - k) * R:
                bound_ok = False
            if n > n_star:
                if not err < delta:
                    prop5a_ok = False
        # at most three phi-cells per coordinate after N*
        for i in range(4):
            cells = {min((12 * x[i].numerator) // x[i].denominator, 11)
                     for n, x in enumerate(traj) if n > n_star}
            if len(cells) > 3:
                cells_ok = False
        if t < 3:
            examples.append({"k": str(k), "R": str(R), "N_star": n_star})
    r.prop("bound2.random", "||x_n - x*|| <= k^n R/(1-k) at every iterate (exact)", bound_ok,
           {"instances": n_inst, "iterates_checked": checked}, location="Theorem 1, eq. (2)")
    r.prop("prop5a.random", "||x_n - x*|| < 1/12 for every n > N*", prop5a_ok,
           {"instances": n_inst}, location="Prop. 5(a)")
    r.prop("prop5a.three_cells", "After N*, each coordinate visits at most three phi-cells", cells_ok,
           {"instances": n_inst}, location="Prop. 5(a)")

    # convergence data for the figure (Section 5 and Section 6.2 configurations)
    conv = []
    for label, A, b, x0, steps in (("Section 5 (k=1/2)", I.SEC5_A, I.SEC5_B, I.SEC5_X0, 30),
                                   ("Section 6.2 (k=0.95)", I.SEC62_A, I.SEC62_B, I.SEC62_X0, 200)):
        T = AffineContraction(A, b)
        xs = T.fixed_point()
        traj = T.trajectory(x0, steps)
        R = sup_dist(traj[1], traj[0])
        for n, x in enumerate(traj):
            conv.append({"config": label, "n": n, "error": float(sup_dist(x, xs)),
                         "bound": float(T.k ** n / (1 - T.k) * R),
                         "x1": float(x[0]), "x2": float(x[1]), "x3": float(x[2]), "x4": float(x[3]),
                         "N_star": reseed_horizon(T, x0)})
    write_csv(ctx.path("data", "convergence.csv"), conv)
    ctx.artifacts["convergence"] = conv
    return r.checks
