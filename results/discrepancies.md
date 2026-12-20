# Discrepancies and recommended manuscript corrections

Generated automatically by `verify_cd_hill.py` from the checks whose status is DISCREPANCY or FAIL against the revised manuscript, followed by the historical record of the first submission.

No discrepancies or failures were found against the revised manuscript.

# Historical record: first submission

Values and claims of the first submission that the revised manuscript changed or withdrew, re-checked against the current implementation. These records have status INFO; the verdict they had against the first submission is kept in the description.

## `hist.kpa_singular_732` (Sec. 6.1 (first submission))

**Claim checked.** [first submission, verdict PASS] Singular K_hat = 732 of 1000 (unpublished script)

- **First submission:** `732`
- **Computed:** `{"seed1_this_implementation": 698, "pooled_rate": 0.7175, "binomial_p": 0.3254}`
- **Criterion:** exact two-sided binomial test against the pooled rate: p >= 0.01

**Finding.** Statistically consistent with the pooled rate but not reproducible: the first submission's script and random stream were unpublished.

**Resolution in the revised manuscript.** Replaced by the reference implementation's seed-1 counts 698 / 302.

## `hist.kpa_replication_rate_1` (Sec. 6.1 (first submission))

**Claim checked.** [first submission, verdict DISCREPANCY] Independent re-implementation singularity rate 75.7%

- **First submission:** `0.757`
- **Computed:** `{"pooled_rate": 0.7175, "binomial_p": 0.0055, "ensemble_min_rate": 0.693, "ensemble_max_rate": 0.738}`
- **Criterion:** exact two-sided binomial test against the pooled rate: p >= 0.01

**Finding.** Inconsistent with the pooled rate (binomial probability below 1%); the re-implementation's protocol and seeds were not documented.

**Resolution in the revised manuscript.** Withdrawn; the revision reports the pooled rate 71.75% over 20 000 trials with its 99% Wilson interval.

## `hist.kpa_replication_rate_2` (Sec. 6.1 (first submission))

**Claim checked.** [first submission, verdict PASS] Independent re-implementation singularity rate 70.2%

- **First submission:** `0.702`
- **Computed:** `{"pooled_rate": 0.7175, "binomial_p": 0.2764, "ensemble_min_rate": 0.693, "ensemble_max_rate": 0.738}`
- **Criterion:** exact two-sided binomial test against the pooled rate: p >= 0.01

**Finding.** Consistent with the pooled rate, but undocumented seeds and protocol.

**Resolution in the revised manuscript.** Withdrawn; the revision reports the pooled rate 71.75% over 20 000 trials with its 99% Wilson interval.

## `hist.freeze_median` (Sec. 6.2 (first submission))

**Claim checked.** [first submission, verdict PASS] Median freezing block 18 (unpublished script)

- **First submission:** `18`
- **Computed:** `{"seed2_this_implementation": 19.0, "ensemble_mean": 18.77, "ensemble_sd": 0.91}`
- **Criterion:** within ensemble mean +/- 2.576 SD

**Finding.** Statistically consistent with the ensemble but not reproducible: the first submission's script and random stream were unpublished.

**Resolution in the revised manuscript.** Replaced by the reference implementation's seed-2 values 19 / 48 / 158.

## `hist.freeze_p90` (Sec. 6.2 (first submission))

**Claim checked.** [first submission, verdict PASS] 90th percentile freezing block 46 (unpublished script)

- **First submission:** `46`
- **Computed:** `{"seed2_this_implementation": 48.0, "ensemble_mean": 48.03, "ensemble_sd": 1.44}`
- **Criterion:** within ensemble mean +/- 2.576 SD

**Finding.** Statistically consistent with the ensemble but not reproducible: the first submission's script and random stream were unpublished.

**Resolution in the revised manuscript.** Replaced by the reference implementation's seed-2 values 19 / 48 / 158.

## `hist.freeze_max` (Sec. 6.2 (first submission))

**Claim checked.** [first submission, verdict PASS] Maximum freezing block 124 (unpublished script)

- **First submission:** `124`
- **Computed:** `{"seed2_this_implementation": 158, "ensemble_mean": 127.65, "ensemble_sd": 18.31}`
- **Criterion:** within ensemble mean +/- 2.576 SD

**Finding.** Statistically consistent with the ensemble but not reproducible: the first submission's script and random stream were unpublished.

**Resolution in the revised manuscript.** Replaced by the reference implementation's seed-2 values 19 / 48 / 158.

## `hist.sec78_every_block_nonlinear` (Sec. 7.8 (first submission))

**Claim checked.** [first submission, verdict DISCREPANCY] 'The layer removes per-block linearity' for every block

- **First submission:** `"the layer removes per-block linearity (every block nonlinear)"`
- **Computed:** `{"identity start values e0": {"5": [1, 4], "7": [1, 6], "11": [1, 10], "13": [1, 12], "31": [1, 30], "257": [1, 256]}}`
- **Criterion:** no admissible block has e_n = 1 (mod p-1)

**Finding.** Definition 28 yields e_n = 1 when x_{n,1} < 1/(p-2) and e_n = p (= 1 mod p-1) when x_{n,1} = 1; sigma is then the identity and the block map is affine.

**Resolution in the revised manuscript.** Revised Prop. 29 states that e = 1 (mod p-1) gives the identity, and the Sec. 7.8 security consequence names both cases.

## `hist.table5_feedback_gfp` (Table 5, Sec. 7.10 (first submission))

**Claim checked.** [first submission, verdict DISCREPANCY] Feedback (7.3) composes with the prime-field family (7.2) under g(c) = c/26 and eps = 1 - k - max b_i (the GF(257) seven-axis instantiation)

- **First submission:** `"7.3 composes with All (including 7.2: the GF(257) instantiation)"`
- **Computed:** `{"instances whose worst case leaves [0,1]^5": "40 / 40", "random-plaintext runs that left the cube": "40 / 40", "largest worst-case coordinate": 4.471307692307692, "GF(257) joint cipher aborts": "yes, at block 2"}`
- **Criterion:** x_n stays in [0,1]^b for every ciphertext over GF(257) with eps = 1 - k - max b_i

**Finding.** With g(c) = c/26 over GF(257), eps g(c) reaches 256 eps/26, about 9.85 eps, so the worst case k + max b_i + 256 eps/26 exceeds 1 whenever eps > 0 and Proposition 18's invariance fails.

**Resolution in the revised manuscript.** Revised Prop. 18 normalises by the modulus (g_m(c) = c/m, verified in prop18.general_modulus_*); revised Table 5 and Sec. 7.10 no longer claim universal composability.

