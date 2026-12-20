"""Values REPORTED in the manuscript, transcribed for comparison only.

Nothing in this module is used to compute any result.  The verification
modules compute every quantity from :mod:`cdhill.paper_inputs` and the
algorithms, and only afterwards compare with the numbers below.  Each entry
records where in the manuscript the value appears.

``REPORTED`` transcribes the revised manuscript
(CD_Hill_cipher_Final_Reviewer_Revised).  ``ORIGINAL_SUBMISSION`` keeps the
values and claims of the first submission that the revision changed or
withdrew; they are compared only in "historical" records, so that the
discrepancies found in the first submission stay documented.
"""

REPORTED = {
    # --- Section 5 ---
    "K_inv": {"loc": "Sec. 5", "value": ((6, 5, 1, 1), (7, 19, 9, 16), (5, 25, 17, 3), (1, 7, 24, 17))},
    "det_K_int": {"loc": "Sec. 5", "value": 137},
    "det_K_mod26": {"loc": "Sec. 5", "value": 7},
    "sec5_x_star": {"loc": "Sec. 5", "value": ("0.4", "0.6", "0.2", "0.8")},
    "sec5_x1": {"loc": "Sec. 5", "value": ("0.2", "0.3", "0.1", "0.4")},
    "sec5_x2": {"loc": "Sec. 5", "value": ("0.3", "0.45", "0.15", "0.6")},
    "sec5_x3": {"loc": "Sec. 5", "value": ("0.35", "0.525", "0.175", "0.7")},
    "sec5_R": {"loc": "Sec. 5", "value": "0.4"},
    "sec5_ratio": {"loc": "Sec. 5", "value": 3.263},
    "sec5_N_star": {"loc": "Sec. 5 / Remark 6", "value": 3},
    "table2": {"loc": "Table 2", "value": [
        {"n": 1, "D": (5, 7, 3, 9), "v": (5, 7, 2, 10)},
        {"n": 2, "D": (7, 11, 3, 17), "v": (7, 11, 3, 15)},
        {"n": 3, "D": (9, 15, 5, 19), "v": (9, 13, 4, 18)},
    ]},
    "ex1_D1P_raw": {"loc": "Example 1", "value": (60, 0, 57, 63)},
    "ex1_D1P_mod": {"loc": "Example 1", "value": (8, 0, 5, 11)},
    "ex1_KD1P_raw": {"loc": "Example 1", "value": (51, 29, 68, 113)},
    "ex1_KD1P_mod": {"loc": "Example 1", "value": (25, 3, 16, 9)},
    "ex1_C1": {"loc": "Example 1", "value": (4, 10, 18, 19)},
    "ex1_text": {"loc": "Example 1", "value": "EKST"},
    "ex2_C2": {"loc": "Example 2", "value": (4, 23, 6, 10)},
    "ex2_text": {"loc": "Example 2", "value": "EXGK"},
    "ex2_round1_text": {"loc": "Example 2", "value": "OPFB"},
    "ex3_blocks": {"loc": "Example 3", "value": [(1, 12, 5, 14), (15, 14, 20, 19), (22, 7, 17, 22)]},
    "ex3_text": {"loc": "Example 3", "value": "BMFOPOUTWHRW"},
    # --- Remark 6 ---
    "rem6_eta_phi": {"loc": "Remark 6", "value": "1/60"},
    "rem6_eta_psi": {"loc": "Remark 6", "value": "1/130"},
    "rem6_N_eta_phi": {"loc": "Remark 6", "value": 5},
    "rem6_N_eta_psi": {"loc": "Remark 6", "value": 6},
    "rem6_constant_from": {"loc": "Remark 6", "value": 6},
    "rem6_changes_at": {"loc": "Remark 6", "value": (4, 5, 6)},
    # --- Table 1 ---
    "table1": {"loc": "Table 1", "value": {
        "0.1": (1, 8, 23, 61, 476),
        "0.4": (3, 14, 36, 88, 614),
        "0.9": (4, 17, 44, 104, 694)}},
    # --- Remark 8 ---
    "rem8_factor_Z2": {"loc": "Remark 8", "value": 0.3076},
    "rem8_factor_Z13": {"loc": "Remark 8", "value": 0.9172},
    "rem8_p_singular": {"loc": "Remark 8", "value": 0.718},
    "rem8_theory_exact6": {"loc": "Remark 8", "value": 0.717864},
    "rem8_pooled_rate": {"loc": "Remark 8 / Sec. 6.1", "value": 0.7175},
    "rem8_pooled_counts": {"loc": "Remark 8 / Sec. 6.1", "value": (14350, 20000)},
    # --- Section 6.1 ---
    "kpa_static_recovered": {"loc": "Sec. 6.1", "value": 1000},
    "kpa_K_hat_differs": {"loc": "Sec. 6.1", "value": 1000},
    "kpa_singular": {"loc": "Sec. 6.1", "value": 698},
    "kpa_singular_rate": {"loc": "Sec. 6.1", "value": 0.698},
    "kpa_invertible": {"loc": "Sec. 6.1", "value": 302},
    "kpa_sixth_decrypted": {"loc": "Sec. 6.1", "value": 0},
    "kpa_key_recovered": {"loc": "Sec. 6.1", "value": 0},
    "kpa_reseed_within_6": {"loc": "Sec. 6.1", "value": 152},
    "kpa_noreseed_singular": {"loc": "Sec. 6.1", "value": 694},
    "kpa_ensemble_seeds": {"loc": "Sec. 6.1", "value": 20},
    "kpa_pooled_singular": {"loc": "Sec. 6.1 / Abstract", "value": 14350},
    "kpa_pooled_trials": {"loc": "Sec. 6.1 / Abstract", "value": 20000},
    "kpa_pooled_rate_pct": {"loc": "Sec. 6.1 / Abstract", "value": 71.75},
    "kpa_pooled_wilson99_pct": {"loc": "Sec. 6.1", "value": (70.9, 72.6)},
    # --- Section 6.2 ---
    "sec62_R": {"loc": "Sec. 6.2", "value": "0.02"},
    "sec62_N_star": {"loc": "Sec. 6.2", "value": 30},
    "sec62_x_star": {"loc": "Sec. 6.2", "value": ("0.2475", "0.2575", "0.2475", "0.2475")},
    "sec62_values_taken": {"loc": "Sec. 6.2", "value": (1, 3, 5)},
    "table3_counts": {"loc": "Table 3", "value": {1: 8, 3: 14, 5: 9978}},
    "table3_chi2": {"loc": "Table 3", "value": 1.09e5},
    "table3_log10p_below": {"loc": "Table 3", "value": -300},
    "freeze_median": {"loc": "Sec. 6.2", "value": 19},
    "freeze_p90": {"loc": "Sec. 6.2", "value": 48},
    "freeze_max": {"loc": "Sec. 6.2", "value": 158},
    "rem11_rotation_unchanged": {"loc": "Remark 11", "value": "rotation preserves the coordinate sum exactly; "
                                 "the next contraction iterate is unchanged"},
    "rem11_exploratory_reject": {"loc": "Remark 11", "value": "exploratory repository tests reject uniformity "
                                 "for both configurations examined (feedback, switching)"},
    # --- Section 6.3 / 6.5 ---
    "GL4_Z2": {"loc": "Sec. 6.3", "value": 20160},
    "GL4_Z13_approx": {"loc": "Sec. 6.3", "value": 6.10e17},
    "GL4_Z13_exact": {"loc": "Sec. 6.3", "value": 610296923230525440},
    "GL4_Z26_approx": {"loc": "Sec. 6.3", "value": 1.23e22},
    "GL4_Z26_bits": {"loc": "Sec. 6.3", "value": 73.4},
    "storage_dense_bits": {"loc": "Sec. 6.5", "value": 1616},
    "storage_dense_bytes": {"loc": "Sec. 6.5", "value": 202},
    "storage_diag_bits": {"loc": "Sec. 6.5", "value": 848},
    "storage_diag_bytes": {"loc": "Sec. 6.5", "value": 106},
    "working_bits": {"loc": "Sec. 6.5", "value": 456},
    "working_bytes": {"loc": "Sec. 6.5", "value": 57},
    # --- Section 7 ---
    "ex4_x1": {"loc": "Example 4", "value": ("0.10", "0.15", "0.05", "0.20")},
    "ex4_D1": {"loc": "Example 4", "value": (3, 3, 1, 5)},
    "ex4_v1": {"loc": "Example 4", "value": (2, 3, 1, 5)},
    "ex4_C1": {"loc": "Example 4", "value": (17, 8, 5, 0)},
    "ex4_text": {"loc": "Example 4", "value": "RIFA"},
    "ex5_detK_mod31": {"loc": "Example 5", "value": 13},
    "ex5_D1": {"loc": "Example 5", "value": (4, 5, 2, 7)},
    "ex5_v1": {"loc": "Example 5", "value": (3, 4, 1, 6)},
    "ex5_C1": {"loc": "Example 5", "value": (3, 1, 16, 3)},
    "prop16_bits_p31": {"loc": "Prop. 16", "value": 79.2},
    "ex6_eps_max": {"loc": "Example 6", "value": "0.1"},
    "ex6_block1_text": {"loc": "Example 6", "value": "EKST"},
    "ex6_x2": {"loc": "Example 6", "value": (0.3154, 0.4885, 0.2192, 0.6731)},
    "ex6_D2": {"loc": "Example 6", "value": (7, 11, 5, 19)},
    "ex6_v2": {"loc": "Example 6", "value": (8, 12, 5, 17)},
    "ex6_C2_text": {"loc": "Example 6", "value": "XDDG"},
    "ex6_ecb_text": {"loc": "Example 6", "value": "IQFO"},
    "ex7_s0": {"loc": "Example 7", "value": 1},
    "ex7_x1": {"loc": "Example 7", "value": ("0.48", "0.37", "0.56", "0.25")},
    "ex7_D1": {"loc": "Example 7", "value": (11, 9, 15, 7)},
    "ex7_v1": {"loc": "Example 7", "value": (12, 9, 14, 6)},
    "ex7_C1": {"loc": "Example 7", "value": (8, 25, 22, 19)},
    "ex7_text": {"loc": "Example 7", "value": "IZWT"},
    "rem21_locks_to_T1": {"loc": "Remark 21", "value": True},
    "rem21_xstar_T1": {"loc": "Remark 21", "value": "2/3"},
    "rem21_xstar_T2": {"loc": "Remark 21", "value": "3/7"},
    "rem21_cycle": {"loc": "Remark 21", "value": (0.4773, 0.5909)},
    "rem21_period": {"loc": "Remark 21", "value": 2},
    "ex8_tau1": {"loc": "Example 8", "value": 0},
    "ex8_x0p": {"loc": "Example 8", "value": ("0.3", "0.1", "0.4", "0.2")},
    "ex8_x1p": {"loc": "Example 8", "value": ("0.35", "0.35", "0.30", "0.50")},
    "ex8_D1p": {"loc": "Example 8", "value": (9, 9, 7, 15)},
    "ex9_det_raw": {"loc": "Example 9", "value": (945, 700, 245)},
    "ex9_det_mod": {"loc": "Example 9", "value": 11},
    "ex9_C1": {"loc": "Example 9", "value": (10, 17, 14, 4)},
    "ex9_text": {"loc": "Example 9", "value": "KROE"},
    "ex9_noshift": {"loc": "Example 9", "value": (5, 10, 12, 20)},
    "ex9_noshift_text": {"loc": "Example 9", "value": "FKMU"},
    "ex10_detK": {"loc": "Example 10", "value": 11},
    "ex10_x1": {"loc": "Example 10", "value": ("0.2", "0.1")},
    "ex10_D1": {"loc": "Example 10", "value": (5, 3)},
    "ex10_v1": {"loc": "Example 10", "value": (5, 2)},
    "ex10_C1": {"loc": "Example 10", "value": (22, 6)},
    "ex10_text": {"loc": "Example 10", "value": "WG"},
    "ex11_e_initial": {"loc": "Example 11", "value": 3},
    "ex11_skipped": {"loc": "Example 11", "value": (3, 4, 5, 6)},
    "ex11_e": {"loc": "Example 11", "value": 7},
    "ex11_d": {"loc": "Example 11", "value": 13},
    "ex11_C1": {"loc": "Example 11", "value": (17, 1, 8, 17)},
    "power_map_phi_counts": {"loc": "Sec. 7.8", "value": {31: 8, 257: 128}},
    # --- Section 7.3 (revised Prop. 18) ---
    "prop18_general_modulus": {"loc": "Prop. 18 (general modulus)",
                               "value": "with g_m(c) = c/m and 0 < eps <= 1 - k - max_i b_i, x_{n+1} in [0,1]^d "
                                        "for every modulus m >= 2 and dimension d (incl. GF(p), m = p)"},
    # --- Section 7.7 ---
    "prop27_bound": {"loc": "Prop. 27", "value": "3^d replaces 81 in Prop. 5(a)"},
    # --- Section 7.8 (revised Prop. 29) ---
    "prop29_identity": {"loc": "Prop. 29", "value": "admissible e with e = 1 (mod p-1) gives the identity map"},
    "prop29_nonidentity": {"loc": "Prop. 29", "value": "every other admissible e gives a non-additive map"},
    "sec78_identity_cases": {"loc": "Sec. 7.8 (Security consequence)",
                             "value": "Definition 28 can select e = 1 (mod p-1), including when "
                                      "x_{n,1} < 1/(p-2) or x_{n,1} = 1; the block map is then affine"},
    # --- Table 5 / Section 7.10 (revised) ---
    "table5_joint_status": {"loc": "Table 5, Sec. 7.10",
                            "value": "joint operation of feedback with switching or adaptive re-seeding: "
                                     "joint tests pending / unverified in the reference implementation"},
}


# First-submission values and claims changed or withdrawn by the revision.
ORIGINAL_SUBMISSION = {
    "kpa_singular": {"loc": "Sec. 6.1 (first submission)", "value": 732},
    "kpa_invertible": {"loc": "Sec. 6.1 (first submission)", "value": 268},
    "kpa_replication_rates": {"loc": "Sec. 6.1 (first submission)", "value": (0.757, 0.702)},
    "freeze_median": {"loc": "Sec. 6.2 (first submission)", "value": 18},
    "freeze_p90": {"loc": "Sec. 6.2 (first submission)", "value": 46},
    "freeze_max": {"loc": "Sec. 6.2 (first submission)", "value": 124},
    "sec78_claim": {"loc": "Sec. 7.8 (first submission)",
                    "value": "the layer removes per-block linearity (every block nonlinear)"},
    "def17_g": {"loc": "Def. 17 / Prop. 18 (first submission)", "value": "g(c) = c/26 for every cipher modulus"},
    "table5_feedback_composes": {"loc": "Table 5, Sec. 7.10 (first submission)",
                                 "value": "7.3 composes with All (including 7.2: the GF(257) instantiation)"},
}


def rep(key: str):
    return REPORTED[key]["value"]


def orig(key: str):
    return ORIGINAL_SUBMISSION[key]["value"]


def orig_loc(key: str) -> str:
    return ORIGINAL_SUBMISSION[key]["loc"]


def loc(key: str) -> str:
    return REPORTED[key]["loc"]
