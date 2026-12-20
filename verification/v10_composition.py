"""Section 7.10 and Table 5: the extensions compose.

The manuscript's "richest instantiation" is a coupled contraction over GF(257)
combining seven of the eight axes, with 7.4 and 7.5 as alternatives:

* variant A: 7.1 + 7.2 + 7.3 + 7.4 + 7.6 + 7.7 + 7.8 (switching);
* variant B: 7.1 + 7.2 + 7.3 + 7.5 + 7.6 + 7.7 + 7.8 (adaptive re-seeding).

Both are built from :class:`cdhill.extensions.composed.ComposedSchedule`. The
schedule is first checked to reproduce every single-extension schedule (and
the manuscript examples that use them) exactly. The ciphertext-feedback rule
of Definition 17 (g(c) = c/26) is then tested over GF(p).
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
from cdhill.horizons import operational_horizon
from cdhill.quantizers import prime_field_quantizers
from cdhill.reported import loc, rep
from cdhill.report import Recorder, write_json

from .common import Context

NAME = "Composition of extensions (Sec. 7.10, Table 5)"
P_RICH, B_RICH = 257, 5          # GF(257), 5 x 5 blocks, as in Section 7.10
M_ADAPTIVE = 3                   # Definition 22 with M = 3, as in Example 8


def random_coupled(rng: random.Random, b: int) -> AffineContraction:
    """Fully coupled contraction (every A_ij > 0, Section 7.1) on a 1/1000 grid
    with row sums <= 0.705 and b_i <= 0.6 (1 - k), so that Lemma 2 holds and
    the feedback gain 1 - k - max b_i is positive."""
    hi = 700 // b
    A = [[Fraction(rng.randrange(10, hi + 1), 1000) for _ in range(b)] for _ in range(b)]
    k = max(sum(row) for row in A)
    bmax = int(600 * (1 - k))
    bb = [Fraction(rng.randrange(0, bmax + 1), 1000) for _ in range(b)]
    return AffineContraction(A, bb)


def random_point(rng: random.Random, b: int):
    return [Fraction(rng.randrange(1001), 1000) for _ in range(b)]


def rich_cipher(rng: random.Random, variant: str, g_modulus: int, enforce_bound: bool = True):
    """One random instance of the Section 7.10 cipher. eps is the largest
    gain Proposition 18 allows for every map in use (1 - k - max b_i)."""
    p, b = P_RICH, B_RICH
    T1 = random_coupled(rng, b)
    maps = (T1, random_coupled(rng, b)) if variant in ("A", "AB") else (T1,)
    x0 = random_point(rng, b)
    eps = min(feedback.max_admissible_gain(T) for T in maps)
    q = prime_field_quantizers(p)
    horizon = operational_horizon(T1, x0, Fraction(1, q.diag_cells))
    sch = ComposedSchedule(maps, x0, horizon=horizon, eps=eps, g_modulus=g_modulus, alphabet=p,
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
           all(eq.values()), eq, location="Sec. 7.10")

    # ===== 2. Prop 18 over GF(p): Definition 17 as written vs g(c) = c/p ======
    p = P_RICH
    worst26, worstp, runs26, escaped26, runsp, escapedp = [], [], 0, 0, 0, 0
    for _ in range(trials):
        T = random_coupled(rng, B_RICH)
        e = feedback.max_admissible_gain(T)
        worst26.append(feedback.worst_case_coordinate(T, e, alphabet=p, g_modulus=26))
        worstp.append(feedback.worst_case_coordinate(T, e, alphabet=p, g_modulus=p))
        for g, counter in ((26, "26"), (p, "p")):
            sch = ComposedSchedule(T, random_point(rng, B_RICH), eps=e, g_modulus=g, alphabet=p,
                                   enforce_bound=False)
            try:
                for _ in range(nblocks):
                    sch.next_point()
                    sch.after_block(tuple(rng.randrange(p) for _ in range(B_RICH)))
                escaped = False
            except AssertionError:
                escaped = True
            if counter == "26":
                runs26, escaped26 = runs26 + 1, escaped26 + escaped
            else:
                runsp, escapedp = runsp + 1, escapedp + escaped
    adversarial_ok = True
    for _ in range(trials):
        T = random_coupled(rng, B_RICH)
        sch = ComposedSchedule(T, [Fraction(1)] * B_RICH, eps=feedback.max_admissible_gain(T),
                               g_modulus=p, alphabet=p)
        for _ in range(nblocks):
            adversarial_ok &= in_unit_cube(sch.next_point())
            sch.after_block((p - 1,) * B_RICH)
    over26 = sum(w > 1 for w in worst26)
    summary["prop18_gfp"] = {
        "eps": "1 - k - max_i b_i (Proposition 18 as stated)",
        "g=c/26": {"instances_with_worst_case_above_1": over26, "instances": len(worst26),
                   "max_worst_case_coordinate": str(max(worst26)),
                   "random_runs": runs26, "runs_leaving_cube": escaped26},
        "g=c/p": {"max_worst_case_coordinate": str(max(worstp)), "random_runs": runsp,
                  "runs_leaving_cube": escapedp, "adversarial_runs_in_cube": adversarial_ok},
    }
    r.observation(
        "table5.feedback_gfp", "Ciphertext feedback (7.3) composes with the prime-field family (7.2) under "
        "Definition 17 and Proposition 18 as stated", rep("table5_feedback_composes"),
        {"instances whose worst case leaves [0,1]^b": f"{over26} / {len(worst26)}",
         "random-plaintext runs that left the cube": f"{escaped26} / {runs26}",
         "largest worst-case coordinate": float(max(worst26))},
        over26 == 0 and escaped26 == 0, location=loc("table5_feedback_composes"),
        criterion="x_n stays in [0,1]^b for every ciphertext over GF(257) with eps = 1 - k - max b_i",
        explanation="Definition 17 fixes g(c) = c/26. Over GF(p) ciphertext components reach p - 1, so "
                    "eps g(c) reaches eps (p-1)/26, about 9.85 eps for p = 257, and the worst case "
                    "k + max b_i + eps (p-1)/26 exceeds 1 whenever eps > 0. The iterate then leaves X, "
                    "the quantizers are no longer defined on it, and the GF(257) cipher of Section 7.10 "
                    "aborts (Proposition 18's invariance fails).",
        recommendation="Define g(c) = c/m for the alphabet Z_m or GF(p) in use (g(c) = c/p over GF(p)); "
                       "Proposition 18 and its proof then hold unchanged, because (m-1)/m < 1. "
                       "Alternatively keep c/26 and require eps <= (1 - k - max b_i) * 26/(p-1).")
    r.prop("prop18.gfp_corrected", "With g(c) = c/p and eps = 1 - k - max b_i, x_n stays in [0,1]^b over "
           "GF(257): worst-case bound <= 1, random runs and adversarial runs (x0 = 1, C = (256,...,256))",
           max(worstp) <= 1 and escapedp == 0 and adversarial_ok,
           {"max worst case": float(max(worstp)), "runs leaving cube": escapedp}, location="Prop. 18 (corrected)")

    # ===== 3. the richest instantiation, variants A and B ======================
    results = {}
    for variant, label in (("A", "7.1+7.2+7.3+7.4+7.6+7.7+7.8"), ("B", "7.1+7.2+7.3+7.5+7.6+7.7+7.8"),
                           ("AB", "all eight axes (7.4 and 7.5 together)")):
        ok, reseeds, triggers, switches, ident = True, 0, 0, 0, 0
        for _ in range(trials):
            c, maps, eps = rich_cipher(rng, variant, g_modulus=P_RICH)
            msg = [tuple(rng.randrange(P_RICH) for _ in range(B_RICH)) for _ in range(nblocks)]
            ct, rks = c.encrypt_blocks(msg)
            ok &= c.decrypt_blocks(ct)[0] == msg and all(in_unit_cube(rk.x) for rk in rks)
            reseeds += len(c.schedule.reseed_events)
            triggers += len(c.schedule.triggers)
            switches += sum(1 for a, b in zip(c.schedule.selectors, c.schedule.selectors[1:]) if a != b)
            ident += sum(rk.exponent % (P_RICH - 1) == 1 for rk in rks)
        results[variant] = {"axes": label, "round_trips_ok": ok, "reseeds": reseeds,
                            "adaptive_triggers": triggers, "selector_changes": switches,
                            "blocks_with_identity_power_map": ident, "blocks": trials * nblocks}
    summary["richest_instantiation"] = results
    for variant in ("A", "B"):
        r.prop(f"sec710.variant_{variant}", f"Section 7.10 cipher over GF(257), b = 5, {results[variant]['axes']} "
               "with g(c) = c/p: every random instance decrypts correctly and stays in X",
               results[variant]["round_trips_ok"], results[variant], location="Sec. 7.10, Table 5")
    r.info("sec710.variant_AB", "7.4 and 7.5 enabled together (Table 5 lists them as alternatives): "
           "correctness still holds; the exclusion is a design choice, not a correctness requirement. "
           "The trigger set [0, 1/M) of 7.5 lies inside the selector region s = 0 of 7.4, so the two "
           "read the same coordinate and are not independent",
           results["AB"], location="Table 5")
    c_bad, _, _ = rich_cipher(rng, "A", g_modulus=26, enforce_bound=False)
    try:
        bad_msg = [tuple(rng.randrange(P_RICH) for _ in range(B_RICH)) for _ in range(nblocks)]
        c_bad.encrypt_blocks(bad_msg)
        aborted = "no"
    except AssertionError as exc:
        aborted = f"yes, at block {c_bad.schedule.n}: {str(exc)[:60]}..."
    summary["variant_A_with_g_c_over_26"] = aborted
    r.info("sec710.variant_A_def17", "The same variant-A cipher with Definition 17 as written (g(c) = c/26): "
           "does encryption abort with Proposition 18 violated?", aborted, location="Sec. 7.10, Def. 17")

    write_json(ctx.path("extensions", "composition_summary.json"), summary)
    return r.checks
