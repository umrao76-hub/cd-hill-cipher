"""Section 6.1: the 1000-trial linear known-plaintext experiment, Remark 8.

Pre-declared statistical criteria (fixed before running the ensemble):

* The revised manuscript reports the seed-1 counts, the no-re-seeding
  sensitivity count, the re-seeding count and the pooled 20-seed results of
  this reference implementation; they are compared exactly (full mode).
* The first submission's counts (732, 75.7%, 70.2%) are kept as historical
  records: a count is "statistically consistent" if an exact two-sided
  binomial test against the pooled rate gives p >= 0.01.
* Remark 8's heuristic value (1 - |GL4(Z26)|/26^16) is "consistent" with the
  experiment if the pooled ensemble count passes the same test against it.
* Structural claims (static recovery 1000/1000, K_hat != K in every trial, no
  correct decryption, identity (10)) must hold exactly.
"""

from __future__ import annotations

import random
import time
from fractions import Fraction

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.keyspace import singular_probability_z26
from cdhill.kpa import run_experiment, summarize, trial_rows
from cdhill.reported import orig, orig_loc, rep
from cdhill.report import Recorder, write_csv, write_json
from cdhill.stats import binomial_two_sided_p, wilson_interval

from .common import Context

NAME = "Linear known-plaintext experiment (Section 6.1, Proposition 7, Remark 8)"
ALPHA = 0.01


def run(ctx: Context):
    r = Recorder(NAME)
    t0 = time.time()
    seed, trials = I.KPA_SEED, I.KPA_TRIALS
    main = run_experiment(seed, trials)
    S = summarize(main)
    write_csv(ctx.path("kpa", f"kpa_trials_seed{seed}.csv"), trial_rows(main))

    # sensitivity: same random stream, no re-seeding inside the six blocks
    noreseed = run_experiment(seed, trials, reseed=False)
    S_nr = summarize(noreseed)
    write_csv(ctx.path("kpa", f"kpa_trials_seed{seed}_noreseed.csv"), trial_rows(noreseed))

    # replication ensemble (independent seeds, disjoint from the manuscript seeds)
    seeds = ctx.ensemble_seeds[:5] if ctx.quick else ctx.ensemble_seeds
    ens = []
    for s in seeds:
        res = run_experiment(s, trials)
        ens.append(summarize(res))
    write_csv(ctx.path("kpa", "kpa_ensemble_summary.csv"), ens)
    pooled_sing = sum(e["cd_singular"] for e in ens)
    pooled_n = sum(e["trials"] for e in ens)
    p_pool = pooled_sing / pooled_n
    theory = singular_probability_z26()["p_singular"]

    summary = {"seed": seed, "trials": trials, "main": S, "no_reseed_variant": S_nr,
               "ensemble_seeds": list(seeds), "ensemble_pooled_singular": pooled_sing,
               "ensemble_pooled_trials": pooled_n, "ensemble_pooled_rate": p_pool,
               "ensemble_pooled_rate_wilson99": wilson_interval(pooled_sing, pooled_n),
               "theory_p_singular": float(theory)}
    write_json(ctx.path("kpa", "kpa_summary.json"), summary)
    ctx.artifacts["kpa"] = {"main": S, "ensemble": ens, "theory": float(theory), "pooled": p_pool,
                            "no_reseed": S_nr}

    # --- structural claims -------------------------------------------------
    r.exact("kpa.static_recovered", "Static affine cipher: solver recovers (K, v) exactly",
            S["static_recovered"], key="kpa_static_recovered", fail_on_mismatch=True)
    r.exact("kpa.K_hat_differs", "CD-Hill: K_hat != K", S["cd_K_hat_differs"], key="kpa_K_hat_differs",
            fail_on_mismatch=True)
    r.exact("kpa.key_recovered", "CD-Hill: trials in which the base key K was recovered",
            S["cd_K_hat_equals_K"], key="kpa_key_recovered", fail_on_mismatch=True)
    r.exact("kpa.sixth_decrypted", "CD-Hill: invertible K_hat decrypted the sixth block correctly",
            S["cd_sixth_block_decrypted"], key="kpa_sixth_decrypted", fail_on_mismatch=True)
    r.prop("kpa.identity10", "Identity (10) K_hat = K + E (Delta P)^{-1} holds exactly in every trial",
           S["identity10_holds"] == trials and all(e["identity10_holds"] == e["trials"] for e in ens),
           {"main": S["identity10_holds"], "ensemble_trials": pooled_n}, location="Prop. 7(b)")

    # --- revised manuscript: seed-1 counts and the documented protocol -------
    # The revised Sec. 6.1 reports the output of this reference implementation
    # ("These counts refer to the public reference implementation"), so the
    # counts are compared exactly.  This confirms that the manuscript reports
    # what the documented protocol produces; it is not an independent replication.
    r.exact("kpa.singular_count", "Seed 1: number of singular K_hat in 1000 trials", S["cd_singular"],
            key="kpa_singular",
            explanation="The seed-1 count of the documented protocol differs from the manuscript.",
            recommendation="Re-run verify_cd_hill.py and copy the seed-1 count from results/kpa/kpa_summary.json.")
    r.exact("kpa.invertible_count", "Seed 1: number of invertible K_hat", S["cd_invertible"], key="kpa_invertible")
    r.exact("kpa.singular_rate", "Seed 1: singular fraction", round(S["cd_singular"] / trials, 3),
            key="kpa_singular_rate")
    r.exact("kpa.reseed_within_6", "Seed 1: trials in which Algorithm 1 re-seeds within the six blocks",
            S["reseed_within_6"], key="kpa_reseed_within_6")
    r.exact("kpa.no_reseed_singular", "Sensitivity run without re-seeding: singular K_hat",
            S_nr["cd_singular"], key="kpa_noreseed_singular")
    rows = trial_rows(main)
    proto = {
        "K invertible mod 26 in every trial": all(mz.is_unit(t.det_K, 26) for t in main),
        "k = max a_i in [0.3, 0.95]": all(0.3 <= float(Fraction(t.k)) <= 0.95 for t in main),
        "horizon = max(1, N*) (Algorithm 1)": all(t.horizon_used == max(1, t.N_star) for t in main),
        "re-seed within six blocks iff horizon <= 5": all(t.reseed_within_6 == (t.horizon_used <= 5) for t in main),
        "trial records written": len(rows) == trials,
    }
    r.prop("kpa.protocol", "Trials follow the protocol documented in Sec. 6.1 and docs/MATHEMATICAL_ASSUMPTIONS.md "
           "(K uniform on GL4(Z26) by rejection; diagonal a_i ~ U(0.3, 0.95), k = max a_i; re-seeding per "
           "Algorithm 1)", all(proto.values()), proto, location="Sec. 6.1")

    # --- pooled ensemble (20 seeds x 1000 trials) ----------------------------
    w_lo, w_hi = wilson_interval(pooled_sing, pooled_n)
    if ctx.quick:
        r.info("kpa.pooled", "Pooled ensemble (quick mode: 5 seeds; the manuscript's 20-seed values are "
               "compared in full mode only)", {"singular": pooled_sing, "trials": pooled_n,
                                               "rate": round(p_pool, 4)}, location="Sec. 6.1")
    else:
        r.exact("kpa.ensemble_seeds", "Number of independent seeds in the pooled experiment", len(seeds),
                key="kpa_ensemble_seeds")
        r.exact("kpa.pooled_singular", "Pooled singular count", pooled_sing, key="kpa_pooled_singular")
        r.exact("kpa.pooled_trials", "Pooled number of trials", pooled_n, key="kpa_pooled_trials")
        r.exact("kpa.pooled_rate", "Pooled singular rate (percent, 2 decimals)", round(100 * p_pool, 2),
                key="kpa_pooled_rate_pct")
        r.exact("kpa.pooled_wilson99", "99% Wilson interval of the pooled rate (percent, 1 decimal)",
                (round(100 * w_lo, 1), round(100 * w_hi, 1)), key="kpa_pooled_wilson99_pct")
        r.exact("rem8.pooled_counts", "Remark 8: pooled counts quoted", (pooled_sing, pooled_n),
                key="rem8_pooled_counts")
        r.numeric("rem8.pooled_rate", "Remark 8: pooled rate quoted", p_pool, key="rem8_pooled_rate", abs_tol=5e-5)
    p_s1 = binomial_two_sided_p(S["cd_singular"], trials, float(theory))
    r.statistical("kpa.seed1_vs_theory", "Seed-1 singular count is consistent with Remark 8's random-matrix value",
                  {"singular": S["cd_singular"], "theory": round(float(theory), 6), "binomial_p": round(p_s1, 4)},
                  p_s1 >= ALPHA, f"exact two-sided binomial test against 1-|GL4(Z26)|/26^16: p >= {ALPHA}",
                  reported="consistent with Remark 8", location="Sec. 6.1")
    p_th = binomial_two_sided_p(pooled_sing, pooled_n, float(theory))
    r.statistical("kpa.remark8_agreement",
                  "Pooled ensemble singularity rate agrees with Remark 8's random-matrix value",
                  {"pooled_rate": round(p_pool, 5), "theory": round(float(theory), 5),
                   "binomial_p": round(p_th, 4)}, p_th >= ALPHA,
                  f"exact two-sided binomial test of the pooled count against 1-|GL4(Z26)|/26^16: p >= {ALPHA}",
                  key="rem8_p_singular",
                  explanation="The heuristic that E behaves like a uniformly random matrix is only "
                              "approximately true; the measured rate differs significantly from it.",
                  recommendation="Present 0.718 as a heuristic approximation and report the measured rate "
                                 "with a confidence interval.")
    r.info("kpa.diagnostics", "Extra diagnostics (seed 1): round-matrix recovery, trials whose six round "
           "keys were all equal", {"K_hat_equals_a_round_matrix": S["cd_round_matrix_recovered"],
                                    "all_six_round_keys_equal": S["all_round_keys_equal"]}, location="Sec. 6.1")
    r.info("kpa.no_reseed_structural", "Sensitivity variant without re-seeding: structural outcomes",
           {"sixth_block_decrypted": S_nr["cd_sixth_block_decrypted"],
            "K_hat_equals_K": S_nr["cd_K_hat_equals_K"]}, location="Sec. 6.1")

    # --- historical: first-submission values (withdrawn in the revision) -----
    for key, comp in (("kpa_singular", S["cd_singular"]),):
        cnt = orig(key)
        p_o = binomial_two_sided_p(cnt, trials, p_pool)
        r.historical("hist.kpa_singular_732", f"Singular K_hat = {cnt} of 1000 (unpublished script)", cnt,
                     {"seed1_this_implementation": comp, "pooled_rate": round(p_pool, 4),
                      "binomial_p": round(p_o, 4)}, "PASS" if p_o >= ALPHA else "DISCREPANCY",
                     location=orig_loc(key),
                     criterion=f"exact two-sided binomial test against the pooled rate: p >= {ALPHA}",
                     explanation="Statistically consistent with the pooled rate but not reproducible: the "
                                 "first submission's script and random stream were unpublished.",
                     resolution="Replaced by the reference implementation's seed-1 counts 698 / 302.")
    for i, rate in enumerate(orig("kpa_replication_rates")):
        cnt = round(rate * trials)
        p_r = binomial_two_sided_p(cnt, trials, p_pool)
        verdict = "PASS" if p_r >= ALPHA else "DISCREPANCY"
        r.historical(f"hist.kpa_replication_rate_{i + 1}",
                     f"Independent re-implementation singularity rate {rate:.1%}", rate,
                     {"pooled_rate": round(p_pool, 4), "binomial_p": round(p_r, 4),
                      "ensemble_min_rate": min(e["cd_singular_rate"] for e in ens),
                      "ensemble_max_rate": max(e["cd_singular_rate"] for e in ens)}, verdict,
                     location=orig_loc("kpa_replication_rates"),
                     criterion=f"exact two-sided binomial test against the pooled rate: p >= {ALPHA}",
                     explanation=("Inconsistent with the pooled rate (binomial probability below 1%); "
                                  "the re-implementation's protocol and seeds were not documented."
                                  if verdict == "DISCREPANCY" else
                                  "Consistent with the pooled rate, but undocumented seeds and protocol."),
                     resolution="Withdrawn; the revision reports the pooled rate 71.75% over 20 000 trials "
                                "with its 99% Wilson interval.")

    # --- Remark 8: Monte Carlo of uniformly random matrices ------------------
    rng = random.Random(20263)
    n_mc = 50_000 if ctx.quick else 200_000
    sing = 0
    for _ in range(n_mc):
        M = tuple(tuple(rng.randrange(26) for _ in range(4)) for _ in range(4))
        if not mz.is_invertible_mod(M, 26):
            sing += 1
    p_mc = binomial_two_sided_p(sing, n_mc, float(theory))
    r.prop("rem8.monte_carlo", "Uniformly random 4x4 matrices mod 26 are singular at the rate "
           "1-|GL4(Z26)|/26^16 (Monte Carlo, binomial p >= 0.01)", p_mc >= ALPHA,
           {"samples": n_mc, "singular_rate": sing / n_mc, "theory": round(float(theory), 6),
            "binomial_p": round(p_mc, 4)}, location="Remark 8")
    return r.checks
