"""Section 6.1: the 1000-trial linear known-plaintext experiment, Remark 8.

Pre-declared statistical criteria (fixed before running the ensemble):

* A count reported by the manuscript for a 1000-trial run is "statistically
  consistent" if an exact two-sided binomial test of that count against the
  pooled singularity rate of our independent replication ensemble gives
  p >= 0.01.
* Remark 8's heuristic value (1 - |GL4(Z26)|/26^16) is "consistent" with the
  experiment if the pooled ensemble count passes the same test against it.
* Structural claims (static recovery 1000/1000, K_hat != K in every trial, no
  correct decryption, identity (10)) must hold exactly.
"""

from __future__ import annotations

import random
import time

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.keyspace import singular_probability_z26
from cdhill.kpa import run_experiment, summarize, trial_rows
from cdhill.reported import rep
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

    # --- singularity rate ------------------------------------------------------
    rep_count = rep("kpa_singular")
    p_rep = binomial_two_sided_p(rep_count, trials, p_pool)
    r.statistical(
        "kpa.singular_count",
        "Number of singular K_hat in 1000 trials (manuscript seed 1 vs our replication ensemble)",
        {"this_run_seed1": S["cd_singular"], "this_run_invertible": S["cd_invertible"],
         "ensemble_pooled_rate": round(p_pool, 4), "binomial_p_of_reported_count": round(p_rep, 4)},
        p_rep >= ALPHA, f"exact two-sided binomial test of the reported count against the pooled "
        f"ensemble rate ({pooled_n} trials, seeds {seeds[0]}-{seeds[-1]}): p >= {ALPHA}",
        key="kpa_singular",
        explanation="The manuscript's run used an unpublished script and random stream, so the exact "
                    "count cannot be reproduced; the reported count is unusually far from the pooled "
                    "rate of the independent replications.",
        recommendation="Report the singularity rate with a confidence interval, publish the exact "
                       "script and seed, and state whether re-seeding was active within the six blocks.")
    p_s1 = binomial_two_sided_p(S["cd_singular"], trials, float(theory))
    r.info("kpa.seed1_vs_theory", "This repository's seed-1 run vs the Remark 8 prediction",
           {"singular": S["cd_singular"], "rate": S["cd_singular_rate"], "theory": round(float(theory), 5),
            "binomial_p": round(p_s1, 4)}, location="Sec. 6.1")
    for i, rate in enumerate(rep("kpa_replication_rates")):
        cnt = round(rate * trials)
        p_r = binomial_two_sided_p(cnt, trials, p_pool)
        r.statistical(
            f"kpa.replication_rate_{i + 1}",
            f"Manuscript's independent re-implementation rate {rate:.1%} vs our ensemble",
            {"ensemble_pooled_rate": round(p_pool, 4), "binomial_p": round(p_r, 4),
             "ensemble_min_rate": min(e["cd_singular_rate"] for e in ens),
             "ensemble_max_rate": max(e["cd_singular_rate"] for e in ens)},
            p_r >= ALPHA, f"exact two-sided binomial test against the pooled ensemble rate: p >= {ALPHA}",
            reported=rate, location="Sec. 6.1",
            explanation="A 1000-trial rate this far from the pooled rate has binomial probability below "
                        "1%; it may come from a different sampling protocol or be an unusual sample.",
            recommendation="Give the seeds and protocol of the independent re-implementation, or report "
                           "the pooled rate with its confidence interval instead of single-run values.")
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
    r.info("kpa.diagnostics", "Extra diagnostics (seed 1): round-matrix recovery, re-seeds within the six "
           "blocks, trials whose six round keys were all equal",
           {"K_hat_equals_a_round_matrix": S["cd_round_matrix_recovered"],
            "reseed_within_6_blocks": S["reseed_within_6"], "all_six_round_keys_equal": S["all_round_keys_equal"]},
           location="Sec. 6.1")
    r.info("kpa.no_reseed_sensitivity", "Sensitivity variant without re-seeding (same random stream)",
           {"singular": S_nr["cd_singular"], "sixth_block_decrypted": S_nr["cd_sixth_block_decrypted"],
            "K_hat_equals_K": S_nr["cd_K_hat_equals_K"]}, location="Sec. 6.1")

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
