"""Section 6.2 (last paragraph): freezing of the key stream without re-seeding.

Definition used: the freezing block F of an instance is the first block index
n >= 1 such that (D_m, v_m) = (D_n, v_n) for every m >= n (equivalently the
last block at which the key changes; F = 1 if it never changes).  This matches
Remark 6, where "constant from block 6 on" is the block of the last change.

The revised manuscript reports the seed-2 statistics (median, 90th
percentile, maximum of F over 1000 instances) of this reference
implementation; they are compared exactly.  The ensemble mean and SD
of each statistic (independent seeds, 1000 instances each) are reported as
INFO for context; the manuscript makes no claim about them.  The first
submission's values are kept as historical records, judged "consistent" if
they lie within mean +/- 2.576 SD of the ensemble.
"""

from __future__ import annotations

import statistics
import time

from cdhill import paper_inputs as I
from cdhill.keystream import freeze_rows, freezing_experiment
from cdhill.reported import orig, orig_loc, rep
from cdhill.report import Recorder, write_csv, write_json
from cdhill.stats import percentile

from .common import Context

NAME = "Key-stream freezing without re-seeding (Section 6.2, Proposition 5(b))"
Z99 = 2.5758293035489


def stats_of(fr) -> dict:
    f = [r.freeze_block for r in fr]
    return {"median": statistics.median(f), "p90": percentile(f, 90), "max": max(f),
            "mean": statistics.fmean(f)}


def run(ctx: Context):
    r = Recorder(NAME)
    t0 = time.time()
    main = freezing_experiment(I.FREEZE_SEED, I.FREEZE_INSTANCES)
    write_csv(ctx.path("freezing", f"freezing_instances_seed{I.FREEZE_SEED}.csv"), freeze_rows(main))
    S = stats_of(main)

    seeds = ctx.ensemble_seeds[:5] if ctx.quick else ctx.ensemble_seeds
    ens_rows, all_bound_ok, boundary_cases = [], all(x.bound_respected is not False for x in main), 0
    for s in seeds:
        fr = freezing_experiment(s, I.FREEZE_INSTANCES)
        st = stats_of(fr)
        all_bound_ok &= all(x.bound_respected is not False for x in fr)
        boundary_cases += sum(x.on_boundary for x in fr)
        ens_rows.append({"seed": s, **st})
    write_csv(ctx.path("freezing", "freezing_ensemble_summary.csv"), ens_rows)

    def band(name):
        vals = [e[name] for e in ens_rows]
        m, sd = statistics.fmean(vals), statistics.stdev(vals) if len(vals) > 1 else 0.0
        return m, sd, min(vals), max(vals)

    summary = {"seed": I.FREEZE_SEED, "instances": I.FREEZE_INSTANCES, "this_run": S,
               "ensemble_seeds": list(seeds), "ensemble": ens_rows,
               "prop5b_bound_violations": 0 if all_bound_ok else "see instances",
               "fixed_point_on_boundary_cases": boundary_cases + sum(x.on_boundary for x in main)}
    write_json(ctx.path("freezing", "freezing_summary.json"), summary)
    ctx.artifacts["freezing"] = {"main": [x.freeze_block for x in main], "bounds":
                                 [(x.freeze_block, x.guaranteed_bound) for x in main], "ensemble": ens_rows,
                                 "stats": S}

    for stat, key, label in (("median", "freeze_median", "median"), ("p90", "freeze_p90", "90th percentile"),
                             ("max", "freeze_max", "maximum")):
        m, sd, lo, hi = band(stat)
        r.exact(f"freeze.{stat}", f"Seed 2: {label} freezing block over 1000 instances (no re-seeding)",
                S[stat], key=key,
                explanation="The seed-2 statistic of the documented protocol differs from the manuscript.",
                recommendation="Copy the value from results/freezing/freezing_summary.json.")
        r.info(f"freeze.{stat}_ensemble", f"Seed-2 {label} in the context of the replication ensemble "
               f"(no manuscript claim; band = mean +/- {Z99:.3f} SD)",
               {"seed2": S[stat], "ensemble_mean": round(m, 2), "ensemble_sd": round(sd, 2),
                "ensemble_range": [lo, hi], "within_band": abs(S[stat] - m) <= Z99 * sd}, location="Sec. 6.2")
        o = orig(key)
        r.historical(f"hist.freeze_{stat}", f"{label.capitalize()} freezing block {o} (unpublished script)", o,
                     {"seed2_this_implementation": S[stat], "ensemble_mean": round(m, 2),
                      "ensemble_sd": round(sd, 2)}, "PASS" if abs(o - m) <= Z99 * sd else "DISCREPANCY",
                     location=orig_loc(key),
                     criterion=f"within ensemble mean +/- {Z99:.3f} SD",
                     explanation="Statistically consistent with the ensemble but not reproducible: the "
                                 "first submission's script and random stream were unpublished.",
                     resolution="Replaced by the reference implementation's seed-2 values 19 / 48 / 158.")
    r.prop("prop5b.bound_random", "Freezing block <= max(N(eta_phi), N(eta_psi)) + 1 in every instance "
           "(Proposition 5(b))", all_bound_ok,
           {"instances": I.FREEZE_INSTANCES * (1 + len(seeds))}, location="Prop. 5(b)")
    return r.checks
