"""Section 6.2: key-stream distribution (Table 3) and an exploratory comparison.

The exploratory part (``keystream_exploratory.csv``) is NOT a manuscript
claim and is NOT evidence that any variant produces a uniform key stream; it
only documents how far each configuration is from uniformity under the same
frequency test.
"""

from __future__ import annotations

import random
from fractions import Fraction

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import CDHillCipher, DiagonalRoundKey
from cdhill.contraction import AffineContraction, diag_frac, sup_dist
from cdhill.extensions.feedback import FeedbackSchedule
from cdhill.extensions.switching import SwitchingSchedule
from cdhill.horizons import operational_horizon, reseed_horizon
from cdhill.keystream import key_material_stream, phi_stream, unit_counts
from cdhill.kpa import random_contraction
from cdhill.quantizers import UNITS_26, phi_index
from cdhill.reported import rep
from cdhill.report import Recorder, write_csv, write_json
from cdhill.stats import chi2_log10_sf, chi2_sf_scipy, chi_square_uniform

from .common import Context

NAME = "Key-stream distribution and structural limitation (Section 6.2, Table 3, Remark 11)"


def _row(label, stream, note=""):
    c = unit_counts(stream)
    chi, df = chi_square_uniform(list(c.values()))
    return {"configuration": label, "entries": len(stream), "distinct_symbols": sum(1 for v in c.values() if v),
            **{f"u{u}": c[u] for u in UNITS_26}, "chi2": round(chi, 3), "df": df,
            "log10_p": round(chi2_log10_sf(chi, df), 3), "note": note}


def run(ctx: Context):
    r = Recorder(NAME)
    T = AffineContraction(I.SEC62_A, I.SEC62_B)
    r.prop("sec62.lemma2", "Section 6.2 contraction satisfies Lemma 2", T.satisfies_lemma2(), location="Sec. 6.2")
    xs = T.fixed_point()
    r.exact("sec62.x_star", "Fixed point x*", xs, key="sec62_x_star")
    R = sup_dist(T.apply(I.SEC62_X0), I.SEC62_X0)
    r.exact("sec62.R", "R = ||x1 - x0||", R, key="sec62_R")
    r.exact("sec62.N_star", "N* from (9)", reseed_horizon(T, I.SEC62_X0), key="sec62_N_star")
    r.prop("sec62.x_star_cells", "All x*_i lie in phi-cell [2/12, 3/12) or just above it (cell 3)",
           all(phi_index(v) in (2, 3) for v in xs), [phi_index(v) for v in xs], location="Sec. 6.2")

    streams = {rs: phi_stream(T, I.SEC62_X0, I.SEC62_BLOCKS, rs) for rs in I.SEC62_RESEED}
    s30 = streams[30]
    counts = unit_counts(s30)
    nonzero = {u: c for u, c in counts.items() if c}
    r.exact("table3.counts", "Counts of phi(x_{n,1}) over 10 000 blocks (re-seeding every 30)", nonzero,
            key="table3_counts")
    r.exact("sec62.values_taken", "Values taken by phi(x_{n,1})", tuple(sorted(nonzero)), key="sec62_values_taken")
    r.prop("table3.identical_30_55", "Identical counts with re-seeding every 30 or every 55 blocks",
           streams[30] == streams[55], location="Table 3")
    chi, df = chi_square_uniform(list(counts.values()))
    r.numeric("table3.chi2", "Pearson chi-square against uniform on the 12 units", chi, key="table3_chi2",
              abs_tol=500)
    l10 = chi2_log10_sf(chi, df)
    r.statistical("table3.p_value", "p-value of the frequency test (11 d.f.), via log-space incomplete gamma",
                  {"log10_p": round(l10, 2), "scipy_sf": chi2_sf_scipy(chi, df)}, l10 < -300,
                  "computed log10 p < -300", key="table3_log10p_below")
    r.info("table3.df", "Degrees of freedom", df, location="Table 3")

    # rotation is exactly ineffective for A = c J (A x depends only on sum(x))
    full_rs = key_material_stream(T, I.SEC62_X0, 300, 30)
    full_nr = key_material_stream(T, I.SEC62_X0, 300, None)
    sum_ok = all(len(set(row)) == 1 and row == T.A[0] for row in T.A)
    r.prop("rem11.rotation_no_effect", "Remark 11: for A = (0.95/4) J the contraction depends only on the "
           "coordinate sum, which rotation preserves, so the next iterate (and the whole key stream) is "
           "unchanged by re-seeding", sum_ok and full_rs == full_nr,
           {"A_is_constant_matrix": sum_ok, "key_material_identical_first_300_blocks": full_rs == full_nr},
           location="Remark 11", reported=rep("rem11_rotation_unchanged"))

    # --- data for figures ---------------------------------------------------
    T5 = AffineContraction(I.SEC5_A, I.SEC5_B)
    h5 = operational_horizon(T5, I.SEC5_X0)
    ctx.artifacts["table3"] = {"counts": counts, "chi2": chi, "log10p": l10}
    ctx.artifacts["staircase"] = {
        "Section 6.2 config (re-seed every 30)": s30[:120],
        f"Section 5 config (re-seed every N*={h5})": phi_stream(T5, I.SEC5_X0, 120, h5),
    }

    # --- exploratory comparison ------------------------------------------------
    rows = [_row("Sec 6.2 base, re-seed 30", s30, "manuscript Table 3 configuration")]
    n_blocks = 2000
    rows.append(_row(f"Sec 5 base, re-seed N*={h5}", phi_stream(T5, I.SEC5_X0, n_blocks, h5)))

    rng = random.Random(20264)
    n_rand = 20 if ctx.quick else 100
    rej, distinct = 0, []
    for _ in range(n_rand):
        a, b, x0 = random_contraction(rng)
        Tr = AffineContraction(diag_frac(a), b)
        st = phi_stream(Tr, x0, n_blocks, operational_horizon(Tr, x0))
        c = unit_counts(st)
        ch, d = chi_square_uniform(list(c.values()))
        if chi2_log10_sf(ch, d) < -2:
            rej += 1
        distinct.append(sum(1 for v in c.values() if v))
    rows_random = {"random Sec 6.1 instances (re-seed max(1,N*))": n_rand,
                   "rejected at 1% level": rej, "mean distinct symbols": sum(distinct) / len(distinct)}

    # feedback (Sec 5 parameters, eps = 0.1, random plaintext) and switching (Remark 21 variant)
    plain = [tuple(rng.randrange(26) for _ in range(4)) for _ in range(n_blocks)]
    fb = CDHillCipher(I.K_BASE, FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS), DiagonalRoundKey())
    _, rks_fb = fb.encrypt_blocks(plain)
    rows.append(_row("Ext 7.3 feedback eps=0.1 (random plaintext)", [rk.diag[0] for rk in rks_fb],
                     "exploratory; plaintext-dependent"))
    b1 = (I.REMARK21_B1_FIRST,) + tuple(I.EX7_B1[1:])
    sw = CDHillCipher(I.K_BASE, SwitchingSchedule(AffineContraction(I.EX7_A1, b1),
                                                  AffineContraction(I.EX7_A2, I.EX7_B2), I.EX7_X0),
                      DiagonalRoundKey())
    rks_sw = sw.round_keys(n_blocks)
    rows.append(_row("Ext 7.4 switching (Remark 21 variant)", [rk.diag[0] for rk in rks_sw],
                     "exploratory; converges to a 2-cycle"))
    write_csv(ctx.path("keystream", "keystream_exploratory.csv"), rows)
    write_json(ctx.path("keystream", "keystream_summary.json"),
               {"table3_counts": counts, "chi2": chi, "df": df, "log10_p": l10,
                "random_instances": rows_random, "exploratory_rows": rows})
    ctx.artifacts["keystream_exploratory"] = rows
    r.info("keystream.exploratory_random", "Exploratory: frequency test on random Sec 6.1 instances "
           "(2000 blocks each). Not a manuscript claim; no uniformity is claimed for any variant.",
           rows_random, location="Sec. 6.2 / Remark 11")
    fb_row, sw_row = rows[-2], rows[-1]
    r.prop("rem11.exploratory_reject", "Remark 11: exploratory tests reject uniformity for both the feedback "
           "and the switching configuration (frequency test, log10 p < -2); no uniformity is claimed",
           fb_row["log10_p"] < -2 and sw_row["log10_p"] < -2,
           {"feedback": {"distinct_symbols": fb_row["distinct_symbols"], "log10_p": fb_row["log10_p"]},
            "switching": {"distinct_symbols": sw_row["distinct_symbols"], "log10_p": sw_row["log10_p"]}},
           location="Remark 11", reported=rep("rem11_exploratory_reject"))
    for row in rows[1:]:
        r.info(f"keystream.exploratory.{row['configuration'][:24].replace(' ', '_')}",
               f"Exploratory frequency test: {row['configuration']}",
               {"distinct_symbols": row["distinct_symbols"], "chi2": row["chi2"], "log10_p": row["log10_p"]},
               location="exploratory")
    return r.checks
