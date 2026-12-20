"""Section 7: the eight modular extensions, Examples 4-11 and their propositions."""

from __future__ import annotations

import random
from fractions import Fraction
from math import gcd

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import BaseSchedule, BidiagonalRoundKey, CDHillCipher, DiagonalRoundKey, PowerMapLayer
from cdhill.contraction import AffineContraction, all_ones, diag_frac, in_unit_cube
from cdhill.extensions import adaptive_reseed, coupled, feedback, full_matrix, higher_dim, power_map, prime_field, switching
from cdhill.horizons import R_of, operational_horizon, reseed_horizon
from cdhill.kpa import delta_matrix, error_matrix, linear_kpa_solve, random_contraction, random_gl
from cdhill.quantizers import BASE_Z26, phi, prime_field_quantizers
from cdhill.reported import orig, orig_loc, rep
from cdhill.report import Recorder, write_json

from .common import Context

NAME = "Modular extensions (Section 7, Examples 4-11)"


def _txt(blocks):
    return mz.numbers_to_text(v for b in blocks for v in b)


def run(ctx: Context):
    r = Recorder(NAME)
    rng = random.Random(20265)
    K = mz.as_matrix(I.K_BASE)
    T5 = AffineContraction(I.SEC5_A, I.SEC5_B)
    record = {}

    # ===== 7.1 coupled contractions (Example 4, Proposition 13) ================
    T4 = AffineContraction(I.EX4_A, I.EX4_B)
    r.prop("ex4.lemma2", "Example 4 contraction (A = J/10, k = 0.4) satisfies Lemma 2", T4.satisfies_lemma2(),
           location="Example 4")
    c4 = CDHillCipher(K, BaseSchedule(T4, I.EX4_X0), DiagonalRoundKey())
    ct4, rk4 = c4.encrypt_blocks([mz.text_to_numbers("MATH")])
    r.exact("ex4.x1", "x_1", rk4[0].x, key="ex4_x1")
    r.exact("ex4.D1", "D_1", rk4[0].diag, key="ex4_D1")
    r.exact("ex4.v1", "v_1", rk4[0].shift, key="ex4_v1")
    r.exact("ex4.C1", "C_1", ct4[0], key="ex4_C1")
    r.exact("ex4.text", "Ciphertext of MATH", _txt(ct4), key="ex4_text")
    r.prop("ex4.decrypt", "Decryption recovers MATH", _txt(c4.decrypt_blocks(ct4)[0]) == "MATH", location="Example 4")

    patterns = {
        "diagonal": diag_frac(["0.5", "0.4", "0.3", "0.2"]),
        "fully coupled J/10": AffineContraction(I.EX4_A, I.EX4_B).A,
        "cycle with positive diagonal": tuple(tuple(Fraction(1, 4) if (i == j or j == (i + 1) % 4) else Fraction(0)
                                                    for j in range(4)) for i in range(4)),
        "cycle without diagonal": tuple(tuple(Fraction(1, 2) if j == (i + 1) % 4 else Fraction(0)
                                              for j in range(4)) for i in range(4)),
    }
    p13 = {name: coupled.verify_proposition13(A, 8) for name, A in patterns.items()}
    ok13 = all(not v["walk_mismatches"] and not v["padding_violations"] for v in p13.values())
    # independent check of d x_n / d x_0 = A^n by exact finite differences
    fd_ok = True
    for name, A in patterns.items():
        T = AffineContraction(A, (0, 0, 0, 0))
        for n in (1, 2, 3, 5):
            P = coupled.mat_pow_frac(T.A, n)
            for j in range(4):
                col = coupled.jacobian_by_finite_difference(T, (Fraction(1, 3),) * 4, n, j)
                fd_ok &= all(col[i] == P[i][j] for i in range(4))
    r.prop("prop13.walks", "(A^n)_ij > 0 iff G_A has a walk of length n from j to i; padding with self-loops "
           "(n = 1..8, four coupling patterns)", ok13,
           {k: {"class": v["class"], "mismatches": len(v["walk_mismatches"])} for k, v in p13.items()},
           location="Prop. 13")
    r.prop("prop13.jacobian", "d x_n / d x_0 = A^n (exact finite differences)", fd_ok, location="Prop. 13")

    # ===== 7.2 prime-field family (Example 5, Props 15-16) =====================
    r.exact("ex5.detK_mod31", "det K mod 31", mz.det_mod(K, 31), key="ex5_detK_mod31")
    c5 = prime_field.make_prime_field_cipher(I.EX5_P, K, I.EX4_A, I.EX4_B, I.EX4_X0)
    ct5, rk5 = c5.encrypt_blocks([I.EX5_PLAIN])
    r.exact("ex5.D1", "D_1 over GF(31)", rk5[0].diag, key="ex5_D1")
    r.exact("ex5.v1", "v_1 over GF(31)", rk5[0].shift, key="ex5_v1")
    r.exact("ex5.C1", "C_1 over GF(31)", ct5[0], key="ex5_C1")
    r.prop("ex5.decrypt", "Decryption over GF(31) recovers P", c5.decrypt_blocks(ct5)[0][0] == I.EX5_PLAIN,
           location="Example 5")
    pf_ok, never_zero = True, True
    for p in (3, 29, 31, 37, 257):
        never_zero &= prime_field.phi_p_never_zero(p)
        for _ in range(4):
            Kp = higher_dim.random_invertible(4, p, rng)
            a, b, x0 = random_contraction(rng)
            cp = prime_field.make_prime_field_cipher(p, Kp, diag_frac(a), b, x0, horizon=7)
            msg = [tuple(rng.randrange(p) for _ in range(4)) for _ in range(15)]
            cts, _ = cp.encrypt_blocks(msg)
            pf_ok &= cp.decrypt_blocks(cts)[0] == msg
    r.prop("prop15.roundtrip", "Correctness over GF(p) for p in {3, 29, 31, 37, 257} (random keys)", pf_ok,
           location="Prop. 15")
    r.prop("prop15.phi_nonzero", "phi_p never outputs 0 (all cell boundaries and a fine grid)", never_zero,
           location="Prop. 15")

    # ===== 7.3 ciphertext feedback (Example 6, Prop 18) ========================
    eps_max = feedback.max_admissible_gain(T5)
    r.exact("ex6.eps_max", "Admissible gain 1 - k - max b_i", eps_max, key="ex6_eps_max")
    c6 = CDHillCipher(K, feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS), DiagonalRoundKey())
    blocks6 = mz.split_blocks(mz.text_to_numbers(I.EX6_PLAIN), 4)
    ct6, rk6 = c6.encrypt_blocks(blocks6)
    r.exact("ex6.block1", "Block 1 ciphertext", mz.numbers_to_text(ct6[0]), key="ex6_block1_text")
    r.numeric("ex6.x2", "Feedback-shifted x_2 (4 decimals, max abs deviation)",
              max(abs(float(a) - b) for a, b in zip(rk6[1].x, (0.3154, 0.4885, 0.2192, 0.6731))),
              reported=0.0, abs_tol=5e-5, location="Example 6")
    r.info("ex6.x2_exact", "x_2 exactly", rk6[1].x, location="Example 6")
    r.exact("ex6.D2", "D_2", rk6[1].diag, key="ex6_D2")
    r.exact("ex6.v2", "v_2", rk6[1].shift, key="ex6_v2")
    r.exact("ex6.C2", "Block 2 ciphertext with feedback", mz.numbers_to_text(ct6[1]), key="ex6_C2_text")
    ecb = CDHillCipher.base(K, I.SEC5_A, I.SEC5_B, I.SEC5_X0, horizon=None)
    ct_ecb, _ = ecb.encrypt_blocks(blocks6)
    r.exact("ex6.ecb", "Block 2 ciphertext without feedback", mz.numbers_to_text(ct_ecb[1]), key="ex6_ecb_text")
    r.prop("ex6.decrypt", "Feedback decryption recovers MATHMATH", c6.decrypt_blocks(ct6)[0] == blocks6,
           location="Example 6")
    # Prop 18: worst case over the cube and all ciphertexts, and random runs
    inv_ok = True
    for _ in range(40):
        a, b, x0 = random_contraction(rng)
        T = AffineContraction(diag_frac(a), b)
        e = feedback.max_admissible_gain(T)
        if e <= 0:
            continue
        inv_ok &= feedback.worst_case_coordinate(T, e) <= 1
        sch = feedback.FeedbackSchedule(T, x0, e)
        for _ in range(30):
            sch.next_point()
            sch.after_block(tuple(25 for _ in range(4)))
    r.prop("prop18.invariance", "Cube invariance under feedback with eps = 1 - k - max b_i (worst-case bound "
           "and adversarial C = (25,...,25) runs)", inv_ok, location="Prop. 18")
    Tc = AffineContraction(diag_frac([Fraction(1, 2)] * 4), [Fraction(1, 2)] * 4)
    x_next = Tc.apply((1, 1, 1, 1))[0] + Fraction(1, 100) * Fraction(25, 26)
    r.prop("prop18.counterexample", "With k = 1/2, b_i = 1/2, x = 1, C = 25: any eps > 0 leaves the cube "
           "(checked for eps = 1/100)", x_next > 1, str(x_next), location="Sec. 7.3")

    # revised Prop. 18: g_m(c) = c/m, 0 < eps <= 1 - k - max b_i, any modulus m >= 2, any dimension d
    moduli, dims = (26, 3, 29, 31, 37, 257), (2, 3, 4, 5, 8)
    per_inst = 2 if ctx.quick else 4
    g_stats = {"instances": 0, "max_worst_case": Fraction(0), "adversarial_runs": 0, "round_trips": 0,
               "blocks": 0}
    g_analytic = g_adv = g_rt = True
    for m in moduli:
        q = BASE_Z26 if m == 26 else prime_field_quantizers(m)
        for d in dims:
            for i in range(per_inst):
                if i % 2 == 0:
                    T = coupled.random_fully_coupled(rng, d)
                    x0 = [Fraction(rng.randrange(1001), 1000) for _ in range(d)]
                else:
                    A_, b_, x0 = higher_dim.random_diagonal_instance(d, rng)
                    T = AffineContraction(A_, b_)
                e = feedback.max_admissible_gain(T)
                if e <= 0:
                    continue
                g_stats["instances"] += 1
                w = feedback.worst_case_coordinate(T, e, modulus=m)
                g_stats["max_worst_case"] = max(g_stats["max_worst_case"], w)
                g_analytic &= w < 1
                adv = feedback.FeedbackSchedule(T, [1] * d, e, modulus=m)
                try:
                    for _ in range(25):
                        g_adv &= in_unit_cube(adv.next_point())
                        adv.after_block((m - 1,) * d)
                except AssertionError:
                    g_adv = False
                g_stats["adversarial_runs"] += 1
                h = operational_horizon(T, x0, Fraction(1, q.diag_cells))
                builder = DiagonalRoundKey(q) if i % 2 else BidiagonalRoundKey(q)
                layer = PowerMapLayer(m) if m != 26 else None
                cph = CDHillCipher(higher_dim.random_invertible(d, m, rng),
                                   feedback.FeedbackSchedule(T, x0, e, horizon=h, modulus=m), builder, layer)
                msg = [tuple(rng.randrange(m) for _ in range(d)) for _ in range(20)]
                cts, rks = cph.encrypt_blocks(msg)
                g_rt &= cph.decrypt_blocks(cts)[0] == msg and all(in_unit_cube(rk.x) for rk in rks)
                g_stats["round_trips"] += 1
                g_stats["blocks"] += len(msg)
    g_stats["max_worst_case"] = float(g_stats["max_worst_case"])
    g_stats["moduli"], g_stats["dimensions"] = list(moduli), list(dims)
    r.prop("prop18.general_modulus_bound", "Revised Prop. 18: with g_m(c) = c/m and eps = 1 - k - max b_i the "
           "worst case k_i + b_i + eps (m-1)/m is < 1 (m in {26, 3, 29, 31, 37, 257}, d in {2, 3, 4, 5, 8}, "
           "diagonal and fully coupled A)", g_analytic, g_stats, location="Prop. 18 (general modulus)",
           reported=rep("prop18_general_modulus"))
    r.prop("prop18.general_modulus_adversarial", "Revised Prop. 18: adversarial runs from x0 = (1, ..., 1) with "
           "C = (m-1, ..., m-1) every block stay in [0,1]^d", g_adv, {"runs": g_stats["adversarial_runs"]},
           location="Prop. 18 (general modulus)")
    r.prop("prop18.general_modulus_roundtrip", "Feedback ciphers over Z_26 and GF(p) (diagonal and full-matrix "
           "round keys; power map over GF(p); re-seeding at N*) decrypt correctly and every iterate stays in "
           "[0,1]^d", g_rt, {"round_trips": g_stats["round_trips"], "blocks": g_stats["blocks"]},
           location="Sec. 7.3 / Prop. 18")
    mismatch = False
    try:
        CDHillCipher(higher_dim.random_invertible(4, 257, rng), feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS),
                     DiagonalRoundKey(prime_field_quantizers(257)))
    except ValueError:
        mismatch = True
    r.prop("prop18.modulus_enforced", "The implementation refuses a feedback normalisation whose modulus differs "
           "from the cipher modulus (g_26 with a GF(257) cipher)", mismatch, location="Sec. 7.3 (implementation)")

    # ===== 7.4 switching (Example 7, Prop 20, Remark 21) =========================
    T1, T2 = AffineContraction(I.EX7_A1, I.EX7_B1), AffineContraction(I.EX7_A2, I.EX7_B2)
    c7 = CDHillCipher(K, switching.SwitchingSchedule(T1, T2, I.EX7_X0), DiagonalRoundKey())
    ct7, rk7 = c7.encrypt_blocks([mz.text_to_numbers(I.EX7_PLAIN)])
    r.exact("ex7.s0", "Selector s_0", switching.selector(tuple(Fraction(v) for v in I.EX7_X0)), key="ex7_s0")
    r.exact("ex7.x1", "x_1", rk7[0].x, key="ex7_x1")
    r.exact("ex7.D1", "D_1", rk7[0].diag, key="ex7_D1")
    r.exact("ex7.v1", "v_1", rk7[0].shift, key="ex7_v1")
    r.exact("ex7.C1", "C_1", ct7[0], key="ex7_C1")
    r.exact("ex7.text", "Ciphertext of HELP", _txt(ct7), key="ex7_text")
    r.prop("ex7.decrypt", "Decryption recovers HELP", _txt(c7.decrypt_blocks(ct7)[0]) == I.EX7_PLAIN,
           location="Example 7")
    xs, sel = switching.run(T1, T2, I.EX7_X0, 60)
    r.exact("rem21.locks", "Example 7 locks onto T1 after one step (s_n = 0 for n >= 1)",
            all(s == 0 for s in sel[1:]), key="rem21_locks_to_T1")
    b1 = (I.REMARK21_B1_FIRST,) + tuple(I.EX7_B1[1:])
    T1m = AffineContraction(I.EX7_A1, b1)
    r.prop("rem21.lemma2", "Modified T1 (b_11 = 0.40) still satisfies Lemma 2", T1m.satisfies_lemma2(),
           location="Remark 21")
    r.exact("rem21.xstar_T1", "x*_1(T1) with b_11 = 0.40", T1m.fixed_point()[0], key="rem21_xstar_T1")
    r.exact("rem21.xstar_T2", "x*_1(T2)", T2.fixed_point()[0], key="rem21_xstar_T2")
    xs_m, sel_m = switching.run(T1m, T2, I.EX7_X0, 200)
    r.prop("rem21.alternates", "Selector sequence is 1,0,1,0,...", all(s == (1 - i % 2) for i, s in enumerate(sel_m)),
           sel_m[:8], location="Remark 21")
    r.prop("rem21.x1_unchanged", "x_1 and Example 7 are unchanged by the modification", xs_m[0] == rk7[0].x,
           location="Remark 21")
    # exact 2-cycle of T2 o T1 on the first coordinate: z = 0.3(0.4 z + 0.4) + 0.3
    z = Fraction(42, 100) / (1 - Fraction(12, 100))
    cyc = (float(z), float(Fraction(4, 10) * z + Fraction(4, 10)))
    r.numeric("rem21.cycle_low", "2-cycle value (first coordinate) after T2", cyc[0], reported=0.4773, abs_tol=5e-5,
              location="Remark 21")
    r.numeric("rem21.cycle_high", "2-cycle value (first coordinate) after T1", cyc[1], reported=0.5909, abs_tol=5e-5,
              location="Remark 21")
    r.prop("rem21.trajectory_converges_to_cycle", "Simulated trajectory approaches the 2-cycle",
           abs(float(xs_m[-1][0]) - cyc[0]) < 1e-9 or abs(float(xs_m[-1][0]) - cyc[1]) < 1e-9,
           [float(xs_m[-2][0]), float(xs_m[-1][0])], location="Remark 21")
    sw = CDHillCipher(K, switching.SwitchingSchedule(T1m, T2, I.EX7_X0), DiagonalRoundKey())
    mats = [rk.material for rk in sw.round_keys(200)]
    tail = mats[100:]
    period = next(p for p in range(1, 50) if all(tail[i] == tail[i + p] for i in range(len(tail) - p)))
    r.exact("rem21.period", "Eventual period of the round key", period, key="rem21_period")
    in_cube = True
    for _ in range(30):
        a1, bb1, _ = random_contraction(rng)
        a2, bb2, x0 = random_contraction(rng)
        xs_r, _ = switching.run(AffineContraction(diag_frac(a1), bb1), AffineContraction(diag_frac(a2), bb2), x0, 50)
        in_cube &= all(in_unit_cube(x) for x in xs_r)
    r.prop("prop20.in_cube", "Switching trajectories stay in X (random pairs of contractions)", in_cube,
           location="Prop. 20")

    # ===== 7.5 adaptive re-seeding (Example 8, Heuristic 23, Prop 24) ===========
    sch8 = adaptive_reseed.AdaptiveReseedSchedule(T5, I.SEC5_X0, I.EX8_M)
    c8 = CDHillCipher(K, sch8, DiagonalRoundKey())
    rk8 = c8.round_keys(2)
    r.exact("ex8.tau1", "tau_1 = floor(3 x_{1,1}) mod 3", adaptive_reseed.tau(rk8[0].x, 3), key="ex8_tau1")
    x0p = rk8[0].x[1:] + rk8[0].x[:1]
    r.exact("ex8.x0p", "Re-seeded state x0'", x0p, key="ex8_x0p")
    r.exact("ex8.x1p", "x1' = T(x0')", rk8[1].x, key="ex8_x1p")
    r.exact("ex8.D1p", "New round-key diagonal", rk8[1].diag, key="ex8_D1p")
    r.prop("ex8.differs", "New diagonal differs from D_1 = diag(5,7,3,9)", rk8[1].diag != rk8[0].diag,
           location="Example 8")
    trig_ok = True
    for M in (2, 3, 5, 12):
        for _ in range(10):
            a, b, x0 = random_contraction(rng)
            s = adaptive_reseed.AdaptiveReseedSchedule(AffineContraction(diag_frac(a), b), x0, M)
            for _ in range(40):
                x = s.next_point()
                fired = s.after_block((0,) * 4)
                expect = x[0] < Fraction(1, M) or x[0] == 1
                trig_ok &= (fired == expect) or (s.horizon is not None)
    r.prop("prop24.trigger_set", "tau_n = 0 iff x_{n,1} in [0, 1/M) or x_{n,1} = 1", trig_ok, location="Prop. 24")

    # ===== 7.6 full-matrix round keys (Example 9, Prop 26) =====================
    c9 = full_matrix.make_full_matrix_cipher(K, I.SEC5_A, I.SEC5_B, I.SEC5_X0)
    P9 = mz.text_to_numbers("MATH")
    ct9, rk9 = c9.encrypt_blocks([P9])
    a, cvec = rk9[0].diag, rk9[0].shift
    raw = (a[0] * a[1] * a[2] * a[3], cvec[0] * cvec[1] * cvec[2] * cvec[3],
           a[0] * a[1] * a[2] * a[3] - cvec[0] * cvec[1] * cvec[2] * cvec[3])
    r.exact("ex9.det_raw", "prod(a), prod(c), and their difference", raw, key="ex9_det_raw")
    r.exact("ex9.det_mod", "det D_1 mod 26", rk9[0].info["det"], key="ex9_det_mod")
    r.exact("ex9.C1", "C_1 = K D_1 P + v_1", ct9[0], key="ex9_C1")
    r.exact("ex9.text", "Ciphertext of MATH", mz.numbers_to_text(ct9[0]), key="ex9_text")
    noshift = mz.mat_vec(mz.mat_mul(K, rk9[0].M, 26), P9, 26)
    r.exact("ex9.noshift", "K D_1 P without the shift", noshift, key="ex9_noshift")
    r.exact("ex9.noshift_text", "... as text", mz.numbers_to_text(noshift), key="ex9_noshift_text")
    r.prop("ex9.decrypt", "Decryption recovers MATH", c9.decrypt_blocks(ct9)[0][0] == P9, location="Example 9")
    sym = full_matrix.symbolic_determinant(4)
    r.prop("prop26.symbolic", "det D = a1a2a3a4 - c1c2c3c4 proved symbolically over Z[a,c] (SymPy); "
           "c4 c1 c2 c3 = c1 c2 c3 c4 by commutativity", sym["formula_holds"] and sym["fallback_is_prod_a"],
           {"det": sym["det"], "fallback_det": sym["fallback_det"]}, location="Prop. 26")
    numc = full_matrix.random_formula_check(2000 if ctx.quick else 20000, rng)
    r.prop("prop26.numeric", "Bareiss determinant equals Prop. 26 and the fallback always yields a unit",
           numc["formula_mismatches"] == 0 and numc["fallback_failures"] == 0, numc, location="Prop. 26")
    gen_ok = all(full_matrix.symbolic_determinant(b)["formula_holds"] for b in (2, 3, 5, 6))
    r.info("prop26.general_b", "General b: det = prod(a) + (-1)^(b+1) prod(c) (symbolic, b = 2,3,5,6)",
           gen_ok, location="Sec. 7.6")
    fm_rt = True
    for _ in range(10):
        Kr, _ = random_gl(rng)
        a_, b_, x0_ = random_contraction(rng)
        cfm = full_matrix.make_full_matrix_cipher(Kr, diag_frac(a_), b_, x0_, horizon=5)
        msg = [tuple(rng.randrange(26) for _ in range(4)) for _ in range(20)]
        fm_rt &= cfm.decrypt_blocks(cfm.encrypt_blocks(msg)[0])[0] == msg
    r.prop("prop26.roundtrip", "Full-matrix round keys: random round trips", fm_rt, location="Prop. 26")

    # ===== 7.7 higher dimensions (Example 10, Prop 27) ===========================
    r.exact("ex10.detK", "det K (2x2)", mz.det_int(mz.as_matrix(I.EX10_K)), key="ex10_detK")
    T10 = AffineContraction(I.EX10_A, I.EX10_B)
    r.prop("ex10.lemma2", "Example 10 contraction satisfies Lemma 2 (k = 0.4)", T10.satisfies_lemma2(),
           location="Example 10")
    c10 = CDHillCipher.base(I.EX10_K, I.EX10_A, I.EX10_B, I.EX10_X0, horizon=None)
    ct10, rk10 = c10.encrypt_blocks([mz.text_to_numbers(I.EX10_PLAIN)])
    r.exact("ex10.x1", "x_1", rk10[0].x, key="ex10_x1")
    r.exact("ex10.D1", "D_1", rk10[0].diag, key="ex10_D1")
    r.exact("ex10.v1", "v_1", rk10[0].shift, key="ex10_v1")
    r.exact("ex10.C1", "C_1", ct10[0], key="ex10_C1")
    r.exact("ex10.text", "Ciphertext of HI", _txt(ct10), key="ex10_text")
    r.prop("ex10.decrypt", "Decryption recovers HI", _txt(c10.decrypt_blocks(ct10)[0]) == "HI", location="Example 10")
    hd_ok, id_ok = True, True
    for b in (2, 3, 5, 6, 8):
        for _ in range(3):
            cb = higher_dim.random_cipher(b, rng)
            msg = [tuple(rng.randrange(26) for _ in range(b)) for _ in range(b + 2)]
            cts, rks = cb.encrypt_blocks(msg)
            hd_ok &= cb.decrypt_blocks(cts)[0] == msg
            P = msg[:b + 1]
            if mz.is_invertible_mod(delta_matrix(P), 26):
                K_hat, _ = linear_kpa_solve(P, cts[:b + 1])
                E = error_matrix(cb.K, rks, P)
                id_ok &= K_hat == mz.mat_add(cb.K, mz.mat_mul(E, mz.mat_inv_mod(delta_matrix(P), 26), 26), 26)
    r.prop("prop27.roundtrip", "Correctness for b in {2,3,5,6,8}", hd_ok, location="Prop. 27")
    p27_ok, p27 = True, {}
    for bdim in (2, 3, 5, 6):
        worst_coord, worst_D, tested = 0, 0, 0
        for _ in range(6):
            A_, b_, x0_ = higher_dim.random_diagonal_instance(bdim, rng)
            T_ = AffineContraction(A_, b_)
            if R_of(T_, x0_) == 0:
                continue
            N = reseed_horizon(T_, x0_)
            xs = T_.trajectory(x0_, N + 80)[N + 1:]
            Ds = [tuple(phi(t) for t in x) for x in xs]
            per_coord = max(len({D[i] for D in Ds}) for i in range(bdim))
            worst_coord, worst_D = max(worst_coord, per_coord), max(worst_D, len(set(Ds)))
            p27_ok &= per_coord <= 3 and len(set(Ds)) <= 3 ** bdim
            tested += 1
        p27[bdim] = {"instances": tested, "max_values_per_coordinate": worst_coord,
                     "max_distinct_D": worst_D, "bound_3^d": 3 ** bdim}
    r.prop("prop27.bound_3d", "Prop. 27 / 5(a): for n > N*, each phi(x_{n,i}) takes at most 3 values and D_n at "
           "most 3^d values (d in {2, 3, 5, 6}, 80 blocks past N*)", p27_ok, p27, location="Prop. 27",
           reported=rep("prop27_bound"))
    r.prop("prop27.identity10", "Identity (10) with b+1 pairs for b in {2,3,5,6,8}", id_ok, location="Prop. 27")

    # ===== 7.8 power map (Example 11, Prop 29) =================================
    c11 = power_map.make_power_map_cipher(31, K, I.EX4_A, I.EX4_B, I.EX4_X0)
    ct11, rk11 = c11.encrypt_blocks([I.EX5_PLAIN])
    info = rk11[0].info
    r.exact("ex11.e_initial", "e_1 = 1 + floor(29 x_{1,1})", info["e_initial"], key="ex11_e_initial")
    r.exact("ex11.skipped", "Exponents rejected (gcd with 30 > 1)", info["e_skipped"], key="ex11_skipped")
    r.exact("ex11.e", "Accepted exponent (gcd(7, 30) = 1)", rk11[0].exponent, key="ex11_e")
    r.info("ex11.gcd_7_30", "gcd(7, 30) (reviewer asked for it to be stated)", gcd(7, 30), location="Example 11")
    r.exact("ex11.d", "d = e^{-1} mod 30", info["d"], key="ex11_d")
    r.exact("ex11.C1", "C_1 = sigma_7(y)", ct11[0], key="ex11_C1")
    layer = PowerMapLayer(31)
    r.prop("ex11.inverse", "sigma_13(C_1) recovers y = (3,1,16,3) and decryption recovers P",
           layer.backward(ct11[0], 7) == (3, 1, 16, 3) and c11.decrypt_blocks(ct11)[0][0] == I.EX5_PLAIN,
           location="Example 11")
    perm_ok, nonlin_ok, fixed_ok = True, True, True
    counts = {}
    for p in (31, 257):
        coprime = [e for e in range(1, p - 1) if gcd(e, p - 1) == 1]
        counts[p] = len(power_map.reachable_exponents(p))
        for e in coprime:
            perm_ok &= power_map.is_permutation(p, e)
            fixed_ok &= {0, 1, p - 1} <= set(power_map.fixed_points(p, e))
            if e != 1:
                nonlin_ok &= power_map.additivity_counterexample(p, e) is not None
    r.prop("prop29.bijection", "sigma_e is a permutation of GF(p) for every gcd(e, p-1) = 1 (p = 31, 257)",
           perm_ok, location="Prop. 29")
    r.prop("prop29.nonlinear", "sigma_e(a+b) != sigma_e(a) + sigma_e(b) for some a, b whenever e != 1",
           nonlin_ok, location="Prop. 29")
    r.prop("sec78.fixed_points", "sigma_e fixes 0, 1 and p-1 for every admissible (odd) e", fixed_ok,
           location="Sec. 7.8")
    r.exact("sec78.exponent_counts", "Number of distinct exponents reachable (= phi(p-1))", counts,
            key="power_map_phi_counts")
    # revised Prop. 29: identity iff e = 1 (mod p-1); every other admissible e is non-additive
    p29, id_ok, nonid_ok = {}, True, True
    for p in (3, 5, 7, 11, 13, 31, 257):
        adm = [e for e in range(1, p + 1) if gcd(e, p - 1) == 1]          # Definition 28 reaches e <= p
        ids, nonids = [], []
        for e in adm:
            is_id = all(pow(c, e, p) == c for c in range(p))
            id_ok &= is_id == (e % (p - 1) == 1)
            (ids if is_id else nonids).append(e)
            if not is_id:
                nonid_ok &= power_map.additivity_counterexample(p, e) is not None
        p29[p] = {"admissible_exponents": len(adm), "identity_exponents": ids,
                  "non_identity_exponents": len(nonids)}
    r.prop("prop29.identity_cases", "Revised Prop. 29: an admissible exponent gives the identity map exactly when "
           "e = 1 (mod p-1) (all admissible e <= p, p in {3, 5, 7, 11, 13, 31, 257}; exhaustive over GF(p))",
           id_ok, p29, location="Prop. 29", reported=rep("prop29_identity"))
    r.prop("prop29.non_identity_nonadditive", "Revised Prop. 29: every non-identity admissible power map is "
           "non-additive (explicit counterexample a, b for each e)", nonid_ok, location="Prop. 29",
           reported=rep("prop29_nonidentity"))
    r.info("prop29.gf3", "Over GF(3) every admissible exponent is odd, hence = 1 (mod 2): the layer is always the "
           "identity there", p29[3], location="Prop. 29")
    ident = {p: power_map.identity_exponent_starts(p) for p in (5, 7, 11, 13, 31, 257)}
    bnd_ok, bnd = True, {}
    for p in (5, 7, 11, 13, 31, 257):
        lay = PowerMapLayer(p)
        cases = {"x = 0": Fraction(0), "x just below 1/(p-2)": Fraction(1, p - 2) - Fraction(1, 10**9),
                 "x = 1/(p-2)": Fraction(1, p - 2), "x = (p-3)/(p-2)": Fraction(p - 3, p - 2), "x = 1": Fraction(1)}
        got = {name: lay.exponent((x,))[1] % (p - 1) == 1 for name, x in cases.items()}
        expect = {name: (x < Fraction(1, p - 2) or x == 1) for name, x in cases.items()}
        bnd_ok &= got == expect and ident[p] == [1, p - 1]
        bnd[p] = got
    r.prop("sec78.identity_conditions", "Sec. 7.8: Definition 28 selects e = 1 (mod p-1) exactly when "
           "x_{n,1} < 1/(p-2) (e = 1) or x_{n,1} = 1 (e = p); start values e0 in {1, p-1}",
           bnd_ok, {"identity_start_values": ident, "boundary_cases": bnd}, location="Sec. 7.8 (Security consequence)",
           reported=rep("sec78_identity_cases"))
    # correctness in identity and non-identity blocks
    p = 31
    q31 = prime_field_quantizers(p)
    blk = {"identity": 0, "non_identity": 0}
    rt_ok, id_layer_ok = True, True
    insts = [(diag_frac(["0.5", "0.4", "0.3", "0.2"]), ("0.5", "0.3", "0.2", "0.1"), (1, 0, 0, 0))]  # x_{n,1} = 1
    for i in range(16):
        a_, b_, x0_ = random_contraction(rng)
        if i % 2 == 0:                       # first coordinate pinned below 1/(p-2)
            a_[0], b_[0], x0_[0] = Fraction(3, 10), Fraction(rng.randrange(0, 20001), 10**6), Fraction(0)
        insts.append((diag_frac(a_), b_, x0_))
    for A_, b_, x0_ in insts:
        T_ = AffineContraction(A_, b_)
        cph = CDHillCipher(higher_dim.random_invertible(4, p, rng),
                           BaseSchedule(T_, x0_, operational_horizon(T_, x0_, Fraction(1, q31.diag_cells))),
                           DiagonalRoundKey(q31), PowerMapLayer(p))
        msg = [tuple(rng.randrange(p) for _ in range(4)) for _ in range(12)]
        cts, rks = cph.encrypt_blocks(msg)
        rt_ok &= cph.decrypt_blocks(cts)[0] == msg
        for rk, P_, C_ in zip(rks, msg, cts):
            y = mz.vec_add(mz.mat_vec(mz.mat_mul(cph.K, rk.M, p), P_, p), rk.shift, p)
            if rk.exponent % (p - 1) == 1:
                blk["identity"] += 1
                id_layer_ok &= tuple(C_) == tuple(y)
            else:
                blk["non_identity"] += 1
    r.prop("prop29.correctness_both_cases", "Power-map ciphers over GF(31) decrypt correctly in identity blocks "
           "(C_n = K_n P_n + v_n) and in non-identity blocks; both kinds occur", rt_ok and id_layer_ok
           and blk["identity"] > 0 and blk["non_identity"] > 0, blk, location="Prop. 29 / Sec. 7.8")
    r.historical("hist.sec78_every_block_nonlinear", "'The layer removes per-block linearity' for every block",
                 orig("sec78_claim"), {"identity start values e0": ident},
                 "DISCREPANCY", location=orig_loc("sec78_claim"),
                 criterion="no admissible block has e_n = 1 (mod p-1)",
                 explanation="Definition 28 yields e_n = 1 when x_{n,1} < 1/(p-2) and e_n = p (= 1 mod p-1) "
                             "when x_{n,1} = 1; sigma is then the identity and the block map is affine.",
                 resolution="Revised Prop. 29 states that e = 1 (mod p-1) gives the identity, and the Sec. 7.8 "
                            "security consequence names both cases.")
    write_json(ctx.path("extensions", "extensions_summary.json"),
               {"prop13": p13, "prop26_symbolic": sym, "prop26_numeric": numc, "power_map_reachable": counts,
                "power_map_identity_starts": ident, "remark21_selector_prefix": sel_m[:20],
                "remark21_period": period})
    return r.checks
