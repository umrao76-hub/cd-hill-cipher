# Discrepancies and recommended manuscript corrections

Generated automatically by `verify_cd_hill.py` from the checks whose status is DISCREPANCY or FAIL.

## DISCREPANCY: `kpa.replication_rate_1` (Sec. 6.1)

**Claim checked.** Manuscript's independent re-implementation rate 75.7% vs our ensemble

- **Reported:** `0.757`
- **Computed:** `{"ensemble_pooled_rate": 0.7175, "binomial_p": 0.0055, "ensemble_min_rate": 0.693, "ensemble_max_rate": 0.738}`
- **Criterion:** exact two-sided binomial test against the pooled ensemble rate: p >= 0.01

**Possible explanation.** A 1000-trial rate this far from the pooled rate has binomial probability below 1%; it may come from a different sampling protocol or be an unusual sample.

**Recommended correction.** Give the seeds and protocol of the independent re-implementation, or report the pooled rate with its confidence interval instead of single-run values.

## DISCREPANCY: `sec78.identity_exponent` (Sec. 7.8 (Security consequence))

**Claim checked.** 'The layer removes per-block linearity' for every block

- **Reported:** `"nonlinear for every block"`
- **Computed:** `{"start values e0 giving sigma = identity": {"31": [1, 30], "257": [1, 256]}, "x_{n,1} range for e0 = 1": {"31": "[0, 1/29)", "257": "[0, 1/255)"}}`
- **Criterion:** no admissible block has e_n = 1 (mod p-1)

**Possible explanation.** Definition 28 yields e_n = 1 whenever x_{n,1} < 1/(p-2), and e_n = p (= 1 mod p-1, so c^p = c) when x_{n,1} = 1; in those blocks sigma is the identity and the block map is linear. Proposition 29 itself is correct (it assumes e >= 2).

**Recommended correction.** Either restrict the exponent to admissible values e >= 3 (e.g. map x_{n,1} onto the phi(p-1)-1 non-trivial units of Z_{p-1}) or state the exception explicitly in the security consequence of Section 7.8.

## DISCREPANCY: `table5.feedback_gfp` (Table 5, Def. 17, Prop. 18, Sec. 7.10)

**Claim checked.** Ciphertext feedback (7.3) composes with the prime-field family (7.2) under Definition 17 and Proposition 18 as stated

- **Reported:** `"7.3 composes with All (including 7.2: the GF(257) instantiation)"`
- **Computed:** `{"instances whose worst case leaves [0,1]^b": "40 / 40", "random-plaintext runs that left the cube": "40 / 40", "largest worst-case coordinate": 4.553538461538461}`
- **Criterion:** x_n stays in [0,1]^b for every ciphertext over GF(257) with eps = 1 - k - max b_i

**Possible explanation.** Definition 17 fixes g(c) = c/26. Over GF(p) ciphertext components reach p - 1, so eps g(c) reaches eps (p-1)/26, about 9.85 eps for p = 257, and the worst case k + max b_i + eps (p-1)/26 exceeds 1 whenever eps > 0. The iterate then leaves X, the quantizers are no longer defined on it, and the GF(257) cipher of Section 7.10 aborts (Proposition 18's invariance fails).

**Recommended correction.** Define g(c) = c/m for the alphabet Z_m or GF(p) in use (g(c) = c/p over GF(p)); Proposition 18 and its proof then hold unchanged, because (m-1)/m < 1. Alternatively keep c/26 and require eps <= (1 - k - max b_i) * 26/(p-1).

