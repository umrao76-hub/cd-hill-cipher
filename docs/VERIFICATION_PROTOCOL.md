# Verification protocol

## Status values

| Status | Meaning |
|---|---|
| **PASS** | Exact checks: computed equals reported. Numeric checks: within the stated tolerance (the manuscript's printed precision). Statistical checks: consistent at the pre-declared level. Property checks: holds on every tested case. |
| **DISCREPANCY** | A manuscript number differs from the computed number, or a qualitative statement has an unstated exception, but no proposition is contradicted. Each one records the computed result, the reported result, a possible explanation and a recommended correction. |
| **FAIL** | A mathematical claim is contradicted by computation, e.g. a decryption that does not recover the plaintext, or a counterexample to a proposition. |
| **INFO** | A computed quantity reported for transparency with no manuscript counterpart (e.g. exact |GL₄(Z₁₃)|, diagnostics, exploratory analyses). |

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

## Statistical criteria (declared before the ensemble was run)

The manuscript's stochastic results come from an unpublished script and
random-number stream, so exact counts cannot be reproduced. Instead:

1. **KPA singularity counts** (Section 6.1). A reported 1000-trial count is
   *consistent* if an exact two-sided binomial test against the pooled
   singularity rate of the replication ensemble (20 independent seeds × 1000
   trials) gives p ≥ 0.01.
2. **Remark 8.** The heuristic random-matrix value 1 − |GL₄(Z₂₆)|/26¹⁶ is
   *consistent* with the experiment if the pooled ensemble count passes the
   same test against it.
3. **Freezing statistics** (median, 90th percentile, maximum over 1000
   instances). A reported value is *consistent* if it lies within
   mean ± 2.576·SD of the same statistic across the replication ensemble.
4. **Structural claims** (static recovery 1000/1000, K̂ ≠ K in every trial,
   zero correct decryptions, zero key recoveries, identity (10)) must hold
   *exactly*. A mismatch is a FAIL.

At α = 0.01 with several stochastic comparisons, roughly one false
DISCREPANCY in 100 comparisons is expected by chance. Each DISCREPANCY is
therefore reported with its p-value so readers can judge it.

## Separation of inputs, computation and reported values

- `cdhill/paper_inputs.py`: inputs only (keys, contraction parameters, seeds,
  plaintexts).
- `cdhill/*`, `verification/v0*.py`: compute every quantity from those inputs.
- `cdhill/reported.py`: the manuscript's printed outputs, read only by the
  comparison methods of `cdhill/report.py::Recorder`.
