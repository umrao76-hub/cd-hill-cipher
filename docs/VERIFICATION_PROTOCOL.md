# Verification protocol

## Status values

| Status | Meaning |
|---|---|
| **PASS** | Exact checks: computed equals reported. Numeric checks: within the stated tolerance (the manuscript's printed precision). Statistical checks: consistent at the pre-declared level. Property checks: holds on every tested case. |
| **DISCREPANCY** | A manuscript number differs from the computed number, or a qualitative statement has an unstated exception, but no proposition is contradicted. Each one records the computed result, the reported result, a possible explanation and a recommended correction. |
| **FAIL** | A mathematical claim is contradicted by computation, e.g. a decryption that does not recover the plaintext, or a counterexample to a proposition. |
| **INFO** | A computed quantity reported for transparency with no manuscript counterpart (diagnostics, exploratory analyses, ensemble context, repository-only notes). Records of kind **historical** also have status INFO; see below. |

The master script exits non-zero if any check FAILs.

## Check types

- **exact**: canonical equality (tuples, integers and exact fractions; decimal
  strings in the manuscript are parsed as exact rationals).
- **numeric**: absolute or relative tolerance matched to the precision printed
  in the manuscript. For example, 0.3076 is compared with tolerance 5×10⁻⁵,
  73.4 bits with 0.05, and "1.09×10⁵" with 500.
- **property**: the claim is tested exhaustively, symbolically, or on many
  random instances; the instance counts are recorded.
- **statistical**: see below.

## Comparison criteria for the stochastic experiments

The comparisons follow the **revised manuscript**
(CD_Hill_cipher_Final_Reviewer_Revised). Its Sections 6.1 and 6.2 state that
the reported counts "refer to the public reference implementation" and use
"the documented seeded protocol". They are therefore compared **exactly**:

1. **KPA (Section 6.1).** Seed 1: 698 singular / 302 invertible K̂, 152 trials
   with a re-seed inside the six blocks; sensitivity run without re-seeding:
   694 singular. Pooled over 20 seeds × 1000 trials: 14 350 / 20 000 = 71.75%,
   99% Wilson interval 70.9–72.6%. The pooled values need the full 20-seed
   ensemble and are compared in full mode only (quick mode records them as INFO).
2. **Freezing (Section 6.2).** Seed 2, 1000 instances: median 19, 90th
   percentile 48, maximum 158.
3. **Protocol conformance.** `kpa.protocol` checks, trial by trial, that K is a
   unit mod 26, that k = max aᵢ ∈ [0.3, 0.95], that the horizon is max(1, N*)
   and that a re-seed occurs inside the six blocks exactly when the horizon is
   at most 5.
4. **Remark 8.** The pooled count and the seed-1 count are each tested against
   the random-matrix value 1 − |GL₄(Z₂₆)|/26¹⁶ by an exact two-sided binomial
   test (consistent if p ≥ 0.01).
5. **Structural claims** (static recovery 1000/1000, K̂ ≠ K in every trial,
   zero correct decryptions, zero key recoveries, identity (10)) must hold
   exactly; a mismatch is a FAIL.

An exact match for a seeded statistic confirms that the manuscript reports
what the documented protocol produces. It is **not** an independent
replication; the 20-seed ensemble and the binomial tests against Remark 8
provide the statistical evidence.

## Historical records (first submission)

Values and claims of the first submission that the revision changed or
withdrew (732 / 268 singular, the 75.7% and 70.2% re-implementation rates,
freezing 18 / 46 / 124, "the layer removes per-block linearity", and
"feedback composes with All" under g(c) = c/26) are kept in
`cdhill/reported.py::ORIGINAL_SUBMISSION` and re-checked in records of kind
`historical` (ids `hist.*`). Their status is INFO, because the revised
manuscript no longer makes these claims; the verdict they had against the
first submission (PASS or DISCREPANCY) is stated in the description and listed
in the second part of `results/discrepancies.md`. Stochastic historical
values use the original pre-declared criteria: an exact binomial test against
the pooled rate (p ≥ 0.01) for KPA counts, and mean ± 2.576·SD of the
replication ensemble for freezing statistics.

## Separation of inputs, computation and reported values

- `cdhill/paper_inputs.py`: inputs only (keys, contraction parameters, seeds,
  plaintexts).
- `cdhill/*`, `verification/v*.py`: compute every quantity from those inputs.
- `cdhill/reported.py`: the revised manuscript's printed outputs (`REPORTED`) and
  the first submission's changed values (`ORIGINAL_SUBMISSION`), read only by the
  comparison methods of `cdhill/report.py::Recorder`.
