"""Section 7.10 and Table 5: composition of the extensions.

Revised manuscript. Table 5 lists conditional compatibility: feedback (7.3)
is "modulus-normalised; joint tests pending", switching (7.4) and adaptive
re-seeding (7.5) are "separate schedule; joint tests pending", and Sec. 7.10
calls a unified GF(257) product cipher "a direction for further
investigation rather than an established seven-extension construction".

This module therefore makes no claim on the manuscript's behalf.  It records:

* that :class:`cdhill.extensions.composed.ComposedSchedule` reproduces every
  single-extension schedule and Examples 6-8 exactly (a correctness check of
  the implementation);
* repository-only joint *correctness* tests (round trips, cube invariance) of
  feedback with switching and with adaptive re-seeding over GF(257), using the
  revised normalisation g_p(c) = c/p and a common admissible gain.  These are
  not security results;
* the first submission's claim that feedback "composes with All", which fails
  under g(c) = c/26 over GF(257), as a historical record and regression.
"""

from __future__ import annotations

import random
from fractions import Fraction

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import BaseSchedule, BidiagonalRoundKey, CDHillCipher, DiagonalRoundKey, PowerMapLayer
from cdhill.contraction import AffineContraction, in_unit_cube
from cdhill.extensions import adaptive_reseed, feedback, higher_dim, switching
from cdhill.extensions.composed import ComposedSchedule
from cdhill.extensions.coupled import random_fully_coupled
from cdhill.horizons import operational_horizon
from cdhill.quantizers import prime_field_quantizers
from cdhill.reported import orig, orig_loc, rep
from cdhill.report import Recorder, write_json

from .common import Context

NAME = "Composition of extensions (Sec. 7.10, Table 5)"
P_RICH, B_RICH = 257, 5          # GF(257), 5 x 5 blocks
M_ADAPTIVE = 3                   # Definition 22 with M = 3, as in Example 8


def random_point(rng: random.Random, b: int):
    return [Fraction(rng.randrange(1001), 1000) for _ in range(b)]


def joint_cipher(rng: random.Random, variant: str, divisor: int, enforce_bound: bool = True):
    """Coupled contraction(s) over GF(257), b = 5, feedback with a common
    admissible gain eps = min over the maps of 1 - k - max b_i, full-matrix
    round keys and the power map; variant A adds switching (7.4), B adaptive
    re-seeding (7.5), AB both."""
    p, b = P_RICH, B_RICH
    T1 = random_fully_coupled(rng, b)
    maps = (T1, random_fully_coupled(rng, b)) if variant in ("A", "AB") else (T1,)
    x0 = random_point(rng, b)
    eps = min(feedback.max_admissible_gain(T) for T in maps)
    q = prime_field_quantizers(p)
    horizon = operational_horizon(T1, x0, Fraction(1, q.diag_cells))
    sch = ComposedSchedule(maps, x0, horizon=horizon, eps=eps, modulus=p, divisor=divisor,
                           adaptive_M=M_ADAPTIVE if variant in ("B", "AB") else None,
                           enforce_bound=enforce_bound)
    K = higher_dim.random_invertible(b, p, rng)
    return CDHillCipher(K, sch, BidiagonalRoundKey(q), PowerMapLayer(p)), maps, eps


def _same_run(c1: CDHillCipher, c2: CDHillCipher, blocks) -> bool:
    ct1, rk1 = c1.encrypt_blocks(blocks)
    ct2, rk2 = c2.encrypt_blocks(blocks)
    return ct1 == ct2 and [r.material for r in rk1] == [r.material for r in rk2]


def run(ctx: Context):
    r = Recorder(NAME)
    rng = random.Random(20266)
    K = mz.as_matrix(I.K_BASE)
    trials = 10 if ctx.quick else 40
    nblocks = 40
    summary = {"p": P_RICH, "b": B_RICH, "adaptive_M": M_ADAPTIVE, "trials_per_variant": trials,
               "blocks_per_trial": nblocks}

    # ===== 1. ComposedSchedule reproduces the single-extension schedules =======
    T5 = AffineContraction(I.SEC5_A, I.SEC5_B)
    T1, T2 = AffineContraction(I.EX7_A1, I.EX7_B1), AffineContraction(I.EX7_A2, I.EX7_B2)
    msg = mz.split_blocks(mz.text_to_numbers("MATHEMATICSANDCRYPTOGRAPHYAREFRIENDS" * 2), 4)
    pairs = {
        "base, N* = 3 (Sec. 5)": (BaseSchedule(T5, I.SEC5_X0, 3), ComposedSchedule(T5, I.SEC5_X0, horizon=3)),
        "feedback (Example 6)": (feedback.FeedbackSchedule(T5, I.SEC5_X0, I.EX6_EPS),
                                 ComposedSchedule(T5, I.SEC5_X0, eps=I.EX6_EPS)),
        "switching (Example 7)": (switching.SwitchingSchedule(T1, T2, I.EX7_X0),
                                  ComposedSchedule((T1, T2), I.EX7_X0)),
        "adaptive (Example 8)": (adaptive_reseed.AdaptiveReseedSchedule(T5, I.SEC5_X0, I.EX8_M),
                                 ComposedSchedule(T5, I.SEC5_X0, adaptive_M=I.EX8_M)),
        "adaptive + N* = 3": (adaptive_reseed.AdaptiveReseedSchedule(T5, I.SEC5_X0, I.EX8_M, horizon=3),
                              ComposedSchedule(T5, I.SEC5_X0, adaptive_M=I.EX8_M, horizon=3)),
    }
    eq = {name: _same_run(CDHillCipher(K, a, DiagonalRoundKey()), CDHillCipher(K, b, DiagonalRoundKey()), msg)
          for name, (a, b) in pairs.items()}
    r.prop("comp.equivalence", "The composed schedule with one extension enabled reproduces the base, "
           "feedback, switching and adaptive schedules exactly (round keys and ciphertexts, 18 blocks)",
           all(eq.values()), eq, location="Sec. 7.10 (implementation)")

    # ===== 2. repository-only joint correctness tests ============================
    results = {}
    for variant, label in (("A", "feedback + switching (7.3 + 7.4)"), ("B", "feedback + adaptive re-seeding (7.3 + 7.5)"),
                           ("AB", "feedback + switching + adaptive re-seeding")):
        ok, reseeds, triggers, switches, ident = True, 0, 0, 0, 0
        for _ in range(trials):
            c, maps, eps = joint_cipher(rng, variant, divisor=P_RICH)
            msg = [tuple(rng.randrange(P_RICH) for _ in range(B_RICH)) for _ in range(nblocks)]
            ct, rks = c.encrypt_blocks(msg)
            ok &= c.decrypt_blocks(ct)[0] == msg and all(in_unit_cube(rk.x) for rk in rks)
            reseeds += len(c.schedule.reseed_events)
            triggers += len(c.schedule.triggers)
            switches += sum(1 for a, b in zip(c.schedule.selectors, c.schedule.selectors[1:]) if a != b)
            ident += sum(rk.exponent % (P_RICH - 1) == 1 for rk in rks)
        results[variant] = {"configuration": label, "with": "coupled A, GF(257), b = 5, full-matrix keys, power map",
                            "round_trips_ok": ok, "reseeds": reseeds, "adaptive_triggers": triggers,
                            "selector_changes": switches, "blocks_with_identity_power_map": ident,
                            "blocks": trials * nblocks}
    summary["joint_correctness"] = results
    for variant in ("A", "B", "AB"):
        r.prop(f"comp.joint_{variant}", f"Repository joint-correctness test (beyond the manuscript, which lists it "
               f"as pending): {results[variant]['configuration']} with g_p(c) = c/p and a common admissible gain "
               "decrypts correctly and stays in X. Correctness only; no security claim",
               results[variant]["round_trips_ok"], results[variant], location="Table 5 / Sec. 7.10 (repository)")
    r.info("table5.joint_status", "Revised Table 5 / Sec. 7.10 say joint operation of feedback with switching or "
           "adaptive re-seeding is 'pending' / 'unverified in the reference implementation'. The repository now "
           "tests joint correctness (comp.joint_A, comp.joint_B, comp.joint_AB); security of the composition and "
           "the unified GF(257) product cipher remain unestablished, as the manuscript states",
           {"manuscript": rep("table5_joint_status"),
            "repository": "joint round-trip and cube-invariance tests pass; no security analysis"},
           location="Table 5, Sec. 7.10")

    # ===== 3. historical: first-submission composability over GF(p) ============
    p = P_RICH
    worst26, escaped26, runs = [], 0, 0
    for _ in range(trials):
        T = random_fully_coupled(rng, B_RICH)
        e = feedback.max_admissible_gain(T)
        worst26.append(feedback.worst_case_coordinate(T, e, modulus=p, divisor=26))
        sch = ComposedSchedule(T, random_point(rng, B_RICH), eps=e, modulus=p, divisor=26, enforce_bound=False)
        runs += 1
        try:
            for _ in range(nblocks):
                sch.next_point()
                sch.after_block(tuple(rng.randrange(p) for _ in range(B_RICH)))
        except AssertionError:
            escaped26 += 1
    c_bad, _, _ = joint_cipher(rng, "A", divisor=26, enforce_bound=False)
    try:
        c_bad.encrypt_blocks([tuple(rng.randrange(P_RICH) for _ in range(B_RICH)) for _ in range(nblocks)])
        aborted = "no"
    except AssertionError:
        aborted = f"yes, at block {c_bad.schedule.n}"
    over26 = sum(w > 1 for w in worst26)
    summary["first_submission_g_c_over_26"] = {
        "instances_with_worst_case_above_1": over26, "instances": len(worst26),
        "max_worst_case_coordinate": str(max(worst26)), "random_runs": runs, "runs_leaving_cube": escaped26,
        "joint_cipher_aborts": aborted}
    r.historical("hist.table5_feedback_gfp", "Feedback (7.3) composes with the prime-field family (7.2) under "
                 "g(c) = c/26 and eps = 1 - k - max b_i (the GF(257) seven-axis instantiation)",
                 orig("table5_feedback_composes"),
                 {"instances whose worst case leaves [0,1]^5": f"{over26} / {len(worst26)}",
                  "random-plaintext runs that left the cube": f"{escaped26} / {runs}",
                  "largest worst-case coordinate": float(max(worst26)), "GF(257) joint cipher aborts": aborted},
                 "DISCREPANCY" if over26 or escaped26 else "PASS", location=orig_loc("table5_feedback_composes"),
                 criterion="x_n stays in [0,1]^b for every ciphertext over GF(257) with eps = 1 - k - max b_i",
                 explanation="With g(c) = c/26 over GF(257), eps g(c) reaches 256 eps/26, about 9.85 eps, so the "
                             "worst case k + max b_i + 256 eps/26 exceeds 1 whenever eps > 0 and Proposition 18's "
                             "invariance fails.",
                 resolution="Revised Prop. 18 normalises by the modulus (g_m(c) = c/m, verified in "
                            "prop18.general_modulus_*); revised Table 5 and Sec. 7.10 no longer claim universal "
                            "composability.")

    write_json(ctx.path("extensions", "composition_summary.json"), summary)
    return r.checks
