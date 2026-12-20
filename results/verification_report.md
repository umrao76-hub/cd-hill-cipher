# CD-Hill verification report

Generated automatically by `verify_cd_hill.py`. Do not edit by hand.

- Package version: `1.0.0`
- Python: `3.14.2`
- Mode: `full`

| Status | Count |
|---|---|
| PASS | 195 |
| DISCREPANCY | 0 |
| FAIL | 0 |
| INFO | 26 |

## Base cipher and Section 5 worked examples (Examples 1-3)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `sec5.det_K_int` | Sec. 5 | det K over the integers | 137 | 137 |
| **PASS** | `sec5.det_K_mod26` | Sec. 5 | det K mod 26 (must be a unit) | 7 | 7 |
| **PASS** | `sec5.K_inv` | Sec. 5 | K^{-1} mod 26 computed from the adjugate | [[6, 5, 1, 1], [7, 19, 9, 16], [5, 25, 17, 3], [1, 7, 24, 17]] | [[6, 5, 1, 1], [7, 19, 9, 16], [5, 25, 17, 3], [1, 7, 24, 17]] |
| **PASS** | `sec5.K_Kinv_identity` | Sec. 5 | K K^{-1} = I (mod 26) for the computed inverse | "holds" | true |
| **PASS** | `sec5.lemma2` | Sec. 5 | Section 5 contraction satisfies Lemma 2 | "holds" | true |
| **PASS** | `sec5.x_star` | Sec. 5 | fixed point x* = b/(1-k) | ["0.4", "0.6", "0.2", "0.8"] | ["2/5", "3/5", "1/5", "4/5"] |
| **PASS** | `sec5.x1` | Sec. 5 | iterate x_1 | ["0.2", "0.3", "0.1", "0.4"] | ["1/5", "3/10", "1/10", "2/5"] |
| **PASS** | `sec5.x2` | Sec. 5 | iterate x_2 | ["0.3", "0.45", "0.15", "0.6"] | ["3/10", "9/20", "3/20", "3/5"] |
| **PASS** | `sec5.x3` | Sec. 5 | iterate x_3 | ["0.35", "0.525", "0.175", "0.7"] | ["7/20", "21/40", "7/40", "7/10"] |
| **PASS** | `sec5.R` | Sec. 5 | R = \|\|x1 - x0\|\|_inf | "0.4" | "2/5" |
| **PASS** | `sec5.horizon_ratio` | Sec. 5 | ln((1/12) 0.5 / 0.4) / ln 0.5 (value inside the floor) | 3.263 | 3.263034405833794 |
| **PASS** | `sec5.N_star` | Sec. 5 / Remark 6 | N* from eq. (9) (exact evaluation) | 3 | 3 |
| **PASS** | `table2` | Table 2 | Round-key material (D_n, v_n) for n = 1, 2, 3 | [{"n": 1, "D": [5, 7, 3, 9], "v": [5, 7, 2, 10]}, {"n": 2, "D": [7, 11, 3, 17], "v": [7... | [{"n": 1, "D": [5, 7, 3, 9], "v": [5, 7, 2, 10]}, {"n": 2, "D": [7, 11, 3, 17], "v": [7... |
| **PASS** | `ex1.D1P_raw` | Example 1 | D_1 P before reduction | [60, 0, 57, 63] | [60, 0, 57, 63] |
| **PASS** | `ex1.D1P_mod` | Example 1 | D_1 P mod 26 | [8, 0, 5, 11] | [8, 0, 5, 11] |
| **PASS** | `ex1.KD1P_raw` | Example 1 | K (D_1 P) before reduction | [51, 29, 68, 113] | [51, 29, 68, 113] |
| **PASS** | `ex1.KD1P_mod` | Example 1 | K (D_1 P) mod 26 | [25, 3, 16, 9] | [25, 3, 16, 9] |
| **PASS** | `ex1.C1` | Example 1 | C_1 = K D_1 P + v_1 (mod 26) | [4, 10, 18, 19] | [4, 10, 18, 19] |
| **PASS** | `ex1.text` | Example 1 | Example 1 ciphertext | "EKST" | "EKST" |
| **PASS** | `ex1.decrypt` | Example 1 | Decryption (eq. 7) recovers MATH | "holds" | "MATH" |
| **PASS** | `ex2.C2` | Example 2 | CODE under the round-2 key | [4, 23, 6, 10] | [4, 23, 6, 10] |
| **PASS** | `ex2.text` | Example 2 | Example 2 ciphertext | "EXGK" | "EXGK" |
| **PASS** | `ex2.round1_text` | Example 2 | CODE under the round-1 key | "OPFB" | "OPFB" |
| **PASS** | `ex2.decrypt` | Example 2 | Decryption under round-2 key recovers CODE | "holds" | true |
| **PASS** | `ex3.blocks` | Example 3 | MEET\|MEAT\|NOON ciphertext blocks | [[1, 12, 5, 14], [15, 14, 20, 19], [22, 7, 17, 22]] | [[1, 12, 5, 14], [15, 14, 20, 19], [22, 7, 17, 22]] |
| **PASS** | `ex3.text` | Example 3 | Example 3 ciphertext | "BMFOPOUTWHRW" | "BMFOPOUTWHRW" |
| **PASS** | `ex3.decrypt` | Example 3 | Decryption recovers MEETMEATNOON | "holds" | "MEETMEATNOON" |
| **PASS** | `rem6.eta_phi` | Remark 6 | eta_phi = min_i dist(x*_i, Z/12) | "1/60" | "1/60" |
| **PASS** | `rem6.eta_psi` | Remark 6 | eta_psi = min_i dist(x*_i, Z/26) | "1/130" | "1/130" |
| **PASS** | `rem6.N_eta_phi` | Remark 6 | N(eta_phi) | 5 | 5 |
| **PASS** | `rem6.N_eta_psi` | Remark 6 | N(eta_psi) | 6 | 6 |
| **PASS** | `rem6.constant_from` | Remark 6 | First block from which the key stream (no re-seeding) is constant | 6 | 6 |
| **PASS** | `rem6.changes_at_4_5_6` | Remark 6 | The key changes at blocks 4, 5 and 6 | "holds" | {"blocks_where_key_changes": [2, 3, 4, 5, 6]} |
| **PASS** | `rem6.consistent_with_prop5b` | Remark 6 / Prop. 5(b) | Key constant for n > max(N(eta_phi), N(eta_psi)) | "holds" | {"guaranteed_constant_after": 6, "observed_constant_from": 6} |

## Re-seeding horizon (Table 1), a priori bound (2), Proposition 5(a)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `table1` | Table 1 | N* for R in {0.1,0.4,0.9} x k in {0.5,...,0.99} (exact rational evaluation) | {"0.1": [1, 8, 23, 61, 476], "0.4": [3, 14, 36, 88, 614], "0.9": [4, 17, 44, 104, 694]} | {"0.1": [1, 8, 23, 61, 476], "0.4": [3, 14, 36, 88, 614], "0.9": [4, 17, 44, 104, 694]} |
| **PASS** | `table1.mpmath_crosscheck` | Table 1 | Exact evaluation agrees with an independent 60-digit mpmath evaluation | "holds" | true |
| **PASS** | `bound2.random` | Theorem 1, eq. (2) | \|\|x_n - x*\|\| <= k^n R/(1-k) at every iterate (exact) | "holds" | {"instances": 300, "iterates_checked": 19548} |
| **PASS** | `prop5a.random` | Prop. 5(a) | \|\|x_n - x*\|\| < 1/12 for every n > N* | "holds" | {"instances": 300} |
| **PASS** | `prop5a.three_cells` | Prop. 5(a) | After N*, each coordinate visits at most three phi-cells | "holds" | {"instances": 300} |

## Lemma 2, Propositions 3-4, Lemma 10

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `lemma2.vertices` | Lemma 2 | T(X) is contained in X (checked exactly on all 16 cube vertices; sufficient because T is affine and X is convex) | "holds" | {"instances": 200} |
| **PASS** | `prop3.fixed_point` | Prop. 3 | x* = (I-A)^{-1} b satisfies T(x*) = x* exactly and lies in X | "holds" | {"instances": 200} |
| **PASS** | `prop4.roundtrip` | Prop. 4 | Decryption (7) inverts encryption (6) for random keys, seeds and 40-block messages with re-seeding | "holds" | {"blocks": 4000} |
| **PASS** | `prop4.round_keys_invertible` | Prop. 4 | Every round matrix K_n = K D_n is invertible mod 26 | "holds" | true |
| **PASS** | `lemma10.diagonal` | Lemma 10 | Diagonal A >= 0: each coordinate sequence is monotone (random seeds) | "holds" | true |
| **PASS** | `lemma10.dense_signed` | Lemma 10 | Dense A >= 0 with x1 >= x0 (or x1 <= x0): componentwise monotone | "holds" | true |
| **INFO** | `lemma10.hypothesis_needed` | Lemma 10 | Without the sign condition a dense A >= 0 can give a non-monotone coordinate (counterexample found by random search) |  | {"coordinate": 1} |
| **PASS** | `lemma10.change_counts` | Lemma 10 | Within an epoch each phi-coordinate changes <= 11 times and each psi-coordinate <= 25 times | "holds" | {"max_phi_changes": 10, "max_psi_changes": 22} |

## Linear known-plaintext experiment (Section 6.1, Proposition 7, Remark 8)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `kpa.static_recovered` | Sec. 6.1 | Static affine cipher: solver recovers (K, v) exactly | 1000 | 1000 |
| **PASS** | `kpa.K_hat_differs` | Sec. 6.1 | CD-Hill: K_hat != K | 1000 | 1000 |
| **PASS** | `kpa.key_recovered` | Sec. 6.1 | CD-Hill: trials in which the base key K was recovered | 0 | 0 |
| **PASS** | `kpa.sixth_decrypted` | Sec. 6.1 | CD-Hill: invertible K_hat decrypted the sixth block correctly | 0 | 0 |
| **PASS** | `kpa.identity10` | Prop. 7(b) | Identity (10) K_hat = K + E (Delta P)^{-1} holds exactly in every trial | "holds" | {"main": 1000, "ensemble_trials": 20000} |
| **PASS** | `kpa.singular_count` | Sec. 6.1 | Seed 1: number of singular K_hat in 1000 trials | 698 | 698 |
| **PASS** | `kpa.invertible_count` | Sec. 6.1 | Seed 1: number of invertible K_hat | 302 | 302 |
| **PASS** | `kpa.singular_rate` | Sec. 6.1 | Seed 1: singular fraction | 0.698 | 0.698 |
| **PASS** | `kpa.reseed_within_6` | Sec. 6.1 | Seed 1: trials in which Algorithm 1 re-seeds within the six blocks | 152 | 152 |
| **PASS** | `kpa.no_reseed_singular` | Sec. 6.1 | Sensitivity run without re-seeding: singular K_hat | 694 | 694 |
| **PASS** | `kpa.protocol` | Sec. 6.1 | Trials follow the protocol documented in Sec. 6.1 and docs/MATHEMATICAL_ASSUMPTIONS.md (K uniform on GL4(Z26) by rejection; diagonal a_i ~ U(0.3, 0.95), k = max a_i; re-seeding per Algorithm 1) | "holds" | {"K invertible mod 26 in every trial": true, "k = max a_i in [0.3, 0.95]": true, "horiz... |
| **PASS** | `kpa.ensemble_seeds` | Sec. 6.1 | Number of independent seeds in the pooled experiment | 20 | 20 |
| **PASS** | `kpa.pooled_singular` | Sec. 6.1 / Abstract | Pooled singular count | 14350 | 14350 |
| **PASS** | `kpa.pooled_trials` | Sec. 6.1 / Abstract | Pooled number of trials | 20000 | 20000 |
| **PASS** | `kpa.pooled_rate` | Sec. 6.1 / Abstract | Pooled singular rate (percent, 2 decimals) | 71.75 | 71.75 |
| **PASS** | `kpa.pooled_wilson99` | Sec. 6.1 | 99% Wilson interval of the pooled rate (percent, 1 decimal) | [70.9, 72.6] | [70.9, 72.6] |
| **PASS** | `rem8.pooled_counts` | Remark 8 / Sec. 6.1 | Remark 8: pooled counts quoted | [14350, 20000] | [14350, 20000] |
| **PASS** | `rem8.pooled_rate` | Remark 8 / Sec. 6.1 | Remark 8: pooled rate quoted | 0.7175 | 0.7175 |
| **PASS** | `kpa.seed1_vs_theory` | Sec. 6.1 | Seed-1 singular count is consistent with Remark 8's random-matrix value | "consistent with Remark 8" | {"singular": 698, "theory": 0.717864, "binomial_p": 0.1706} |
| **PASS** | `kpa.remark8_agreement` | Remark 8 | Pooled ensemble singularity rate agrees with Remark 8's random-matrix value | 0.718 | {"pooled_rate": 0.7175, "theory": 0.71786, "binomial_p": 0.9062} |
| **INFO** | `kpa.diagnostics` | Sec. 6.1 | Extra diagnostics (seed 1): round-matrix recovery, trials whose six round keys were all equal |  | {"K_hat_equals_a_round_matrix": 0, "all_six_round_keys_equal": 0} |
| **INFO** | `kpa.no_reseed_structural` | Sec. 6.1 | Sensitivity variant without re-seeding: structural outcomes |  | {"sixth_block_decrypted": 0, "K_hat_equals_K": 0} |
| **INFO** | `hist.kpa_singular_732` | Sec. 6.1 (first submission) | [first submission, verdict PASS] Singular K_hat = 732 of 1000 (unpublished script) |  | {"seed1_this_implementation": 698, "pooled_rate": 0.7175, "binomial_p": 0.3254} |
| **INFO** | `hist.kpa_replication_rate_1` | Sec. 6.1 (first submission) | [first submission, verdict DISCREPANCY] Independent re-implementation singularity rate 75.7% |  | {"pooled_rate": 0.7175, "binomial_p": 0.0055, "ensemble_min_rate": 0.693, "ensemble_max... |
| **INFO** | `hist.kpa_replication_rate_2` | Sec. 6.1 (first submission) | [first submission, verdict PASS] Independent re-implementation singularity rate 70.2% |  | {"pooled_rate": 0.7175, "binomial_p": 0.2764, "ensemble_min_rate": 0.693, "ensemble_max... |
| **PASS** | `rem8.monte_carlo` | Remark 8 | Uniformly random 4x4 matrices mod 26 are singular at the rate 1-\|GL4(Z26)\|/26^16 (Monte Carlo, binomial p >= 0.01) | "holds" | {"samples": 200000, "singular_rate": 0.71767, "theory": 0.717864, "binomial_p": 0.8464} |

## Key-stream distribution and structural limitation (Section 6.2, Table 3, Remark 11)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `sec62.lemma2` | Sec. 6.2 | Section 6.2 contraction satisfies Lemma 2 | "holds" | true |
| **PASS** | `sec62.x_star` | Sec. 6.2 | Fixed point x* | ["0.2475", "0.2575", "0.2475", "0.2475"] | ["99/400", "103/400", "99/400", "99/400"] |
| **PASS** | `sec62.R` | Sec. 6.2 | R = \|\|x1 - x0\|\| | "0.02" | "1/50" |
| **PASS** | `sec62.N_star` | Sec. 6.2 | N* from (9) | 30 | 30 |
| **PASS** | `sec62.x_star_cells` | Sec. 6.2 | All x*_i lie in phi-cell [2/12, 3/12) or just above it (cell 3) | "holds" | [2, 3, 2, 2] |
| **PASS** | `table3.counts` | Table 3 | Counts of phi(x_{n,1}) over 10 000 blocks (re-seeding every 30) | {"1": 8, "3": 14, "5": 9978} | {"1": 8, "3": 14, "5": 9978} |
| **PASS** | `sec62.values_taken` | Sec. 6.2 | Values taken by phi(x_{n,1}) | [1, 3, 5] | [1, 3, 5] |
| **PASS** | `table3.identical_30_55` | Table 3 | Identical counts with re-seeding every 30 or every 55 blocks | "holds" | true |
| **PASS** | `table3.chi2` | Table 3 | Pearson chi-square against uniform on the 12 units | 109000.0 | 109472.89279999997 |
| **PASS** | `table3.p_value` | Table 3 | p-value of the frequency test (11 d.f.), via log-space incomplete gamma | -300 | {"log10_p": -23752.13, "scipy_sf": 0.0} |
| **INFO** | `table3.df` | Table 3 | Degrees of freedom |  | 11 |
| **PASS** | `rem11.rotation_no_effect` | Remark 11 | Remark 11: for A = (0.95/4) J the contraction depends only on the coordinate sum, which rotation preserves, so the next iterate (and the whole key stream) is unchanged by re-seeding | "rotation preserves the coordinate sum exactly; the next contraction iterate is unchanged" | {"A_is_constant_matrix": true, "key_material_identical_first_300_blocks": true} |
| **INFO** | `keystream.exploratory_random` | Sec. 6.2 / Remark 11 | Exploratory: frequency test on random Sec 6.1 instances (2000 blocks each). Not a manuscript claim; no uniformity is claimed for any variant. |  | {"random Sec 6.1 instances (re-seed max(1,N*))": 100, "rejected at 1% level": 100, "mea... |
| **PASS** | `rem11.exploratory_reject` | Remark 11 | Remark 11: exploratory tests reject uniformity for both the feedback and the switching configuration (frequency test, log10 p < -2); no uniformity is claimed | "exploratory repository tests reject uniformity for both configurations examined (feedb... | {"feedback": {"distinct_symbols": 5, "log10_p": -2158.274}, "switching": {"distinct_sym... |
| **INFO** | `keystream.exploratory.Sec_5_base,_re-seed_N*=3` | exploratory | Exploratory frequency test: Sec 5 base, re-seed N*=3 |  | {"distinct_symbols": 4, "chi2": 21904.132, "log10_p": -4739.963} |
| **INFO** | `keystream.exploratory.Ext_7.3_feedback_eps=0.1` | exploratory | Exploratory frequency test: Ext 7.3 feedback eps=0.1 (random plaintext) |  | {"distinct_symbols": 5, "chi2": 10007.968, "log10_p": -2158.274} |
| **INFO** | `keystream.exploratory.Ext_7.4_switching_(Remar` | exploratory | Exploratory frequency test: Ext 7.4 switching (Remark 21 variant) |  | {"distinct_symbols": 2, "chi2": 10000.0, "log10_p": -2156.546} |

## Key-stream freezing without re-seeding (Section 6.2, Proposition 5(b))

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `freeze.median` | Sec. 6.2 | Seed 2: median freezing block over 1000 instances (no re-seeding) | 19 | 19.0 |
| **INFO** | `freeze.median_ensemble` | Sec. 6.2 | Seed-2 median in the context of the replication ensemble (no manuscript claim; band = mean +/- 2.576 SD) |  | {"seed2": 19.0, "ensemble_mean": 18.77, "ensemble_sd": 0.91, "ensemble_range": [17.0, 2... |
| **INFO** | `hist.freeze_median` | Sec. 6.2 (first submission) | [first submission, verdict PASS] Median freezing block 18 (unpublished script) |  | {"seed2_this_implementation": 19.0, "ensemble_mean": 18.77, "ensemble_sd": 0.91} |
| **PASS** | `freeze.p90` | Sec. 6.2 | Seed 2: 90th percentile freezing block over 1000 instances (no re-seeding) | 48 | 48.0 |
| **INFO** | `freeze.p90_ensemble` | Sec. 6.2 | Seed-2 90th percentile in the context of the replication ensemble (no manuscript claim; band = mean +/- 2.576 SD) |  | {"seed2": 48.0, "ensemble_mean": 48.03, "ensemble_sd": 1.44, "ensemble_range": [45.1000... |
| **INFO** | `hist.freeze_p90` | Sec. 6.2 (first submission) | [first submission, verdict PASS] 90th percentile freezing block 46 (unpublished script) |  | {"seed2_this_implementation": 48.0, "ensemble_mean": 48.03, "ensemble_sd": 1.44} |
| **PASS** | `freeze.max` | Sec. 6.2 | Seed 2: maximum freezing block over 1000 instances (no re-seeding) | 158 | 158 |
| **INFO** | `freeze.max_ensemble` | Sec. 6.2 | Seed-2 maximum in the context of the replication ensemble (no manuscript claim; band = mean +/- 2.576 SD) |  | {"seed2": 158, "ensemble_mean": 127.65, "ensemble_sd": 18.31, "ensemble_range": [104, 1... |
| **INFO** | `hist.freeze_max` | Sec. 6.2 (first submission) | [first submission, verdict PASS] Maximum freezing block 124 (unpublished script) |  | {"seed2_this_implementation": 158, "ensemble_mean": 127.65, "ensemble_sd": 18.31} |
| **PASS** | `prop5b.bound_random` | Prop. 5(b) | Freezing block <= max(N(eta_phi), N(eta_psi)) + 1 in every instance (Proposition 5(b)) | "holds" | {"instances": 21000} |

## Keyspace and storage (Sections 6.3, 6.5, Remark 8, Proposition 16)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `keyspace.GL4_Z2` | Sec. 6.3 | \|GL4(Z2)\| from the product formula | 20160 | 20160 |
| **PASS** | `keyspace.GL4_Z2_bruteforce` | Sec. 6.3 | \|GL4(Z2)\| by enumerating all 2^16 matrices equals the formula | "holds" | true |
| **PASS** | `keyspace.formula_small_cases` | Sec. 6.3 | Group-order formula agrees with brute-force enumeration on small cases | "holds" | {"GL2(Z13)": true, "GL3(Z3)": true, "GL2(Z5)": true, "GL2(Z26)": true} |
| **PASS** | `keyspace.GL4_Z13_exact` | Sec. 6.3 | \|GL4(Z13)\| exact value, product of (13^4 - 13^i), i = 0..3 | 610296923230525440 | 610296923230525440 |
| **PASS** | `keyspace.GL4_Z13` | Sec. 6.3 | \|GL4(Z13)\| (manuscript gives 6.10e17) | 6.1e+17 | 6.102969232305254e+17 |
| **INFO** | `keyspace.GL4_Z26_exact` | Sec. 6.3 | \|GL4(Z26)\| exact value |  | 12303585972327392870400 |
| **PASS** | `keyspace.crt` | Sec. 6.3 | \|GL4(Z26)\| = \|GL4(Z2)\| \|GL4(Z13)\| (CRT) | "holds" | true |
| **PASS** | `keyspace.GL4_Z26` | Sec. 6.3 | \|GL4(Z26)\| (manuscript gives 1.23e22) | 1.23e+22 | 1.2303585972327394e+22 |
| **PASS** | `keyspace.bits` | Sec. 6.3 | log2 \|GL4(Z26)\| | 73.4 | 73.38149694865541 |
| **PASS** | `rem8.factor_Z2` | Remark 8 | \|GL4(Z2)\|/2^16 | 0.3076 | 0.3076171875 |
| **PASS** | `rem8.factor_Z13` | Remark 8 | \|GL4(Z13)\|/13^16 | 0.9172 | 0.9171651485821558 |
| **PASS** | `rem8.p_singular` | Remark 8 | 1 - \|GL4(Z26)\|/26^16 | 0.718 | 0.7178642365201376 |
| **PASS** | `rem8.crt_factorisation` | Remark 8 | \|GL4(Z26)\|/26^16 = (\|GL4(Z2)\|/2^16)(\|GL4(Z13)\|/13^16) exactly (no squared factor; reviewer's 'squared' reading is a PDF artefact) | "holds" | true |
| **PASS** | `prop16.bits_p31` | Prop. 16 | log2 \|GL4(GF(31))\| | 79.2 | 79.21828323605374 |
| **INFO** | `prop16.bits_p257` | Prop. 16 | log2 \|GL4(GF(257))\| (for the GF(257) instantiation of Sec. 7.10) |  | 128.084 |
| **PASS** | `storage.dense_bits` | Sec. 6.5 | Secret size, dense A (bits) | 1616 | 1616 |
| **PASS** | `storage.dense_bytes` | Sec. 6.5 | Secret size, dense A (bytes) | 202 | 202 |
| **PASS** | `storage.diag_bits` | Sec. 6.5 | Secret size, diagonal A (bits) | 848 | 848 |
| **PASS** | `storage.diag_bytes` | Sec. 6.5 | Secret size, diagonal A (bytes) | 106 | 106 |
| **PASS** | `storage.working_bits` | Sec. 6.5 | Per-block working memory (bits) | 456 | 456 |
| **PASS** | `storage.working_bytes` | Sec. 6.5 | Per-block working memory (bytes, manuscript rounds 57) | 57 | 57.0 |

## Modular extensions (Section 7, Examples 4-11)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `ex4.lemma2` | Example 4 | Example 4 contraction (A = J/10, k = 0.4) satisfies Lemma 2 | "holds" | true |
| **PASS** | `ex4.x1` | Example 4 | x_1 | ["0.10", "0.15", "0.05", "0.20"] | ["1/10", "3/20", "1/20", "1/5"] |
| **PASS** | `ex4.D1` | Example 4 | D_1 | [3, 3, 1, 5] | [3, 3, 1, 5] |
| **PASS** | `ex4.v1` | Example 4 | v_1 | [2, 3, 1, 5] | [2, 3, 1, 5] |
| **PASS** | `ex4.C1` | Example 4 | C_1 | [17, 8, 5, 0] | [17, 8, 5, 0] |
| **PASS** | `ex4.text` | Example 4 | Ciphertext of MATH | "RIFA" | "RIFA" |
| **PASS** | `ex4.decrypt` | Example 4 | Decryption recovers MATH | "holds" | true |
| **PASS** | `prop13.walks` | Prop. 13 | (A^n)_ij > 0 iff G_A has a walk of length n from j to i; padding with self-loops (n = 1..8, four coupling patterns) | "holds" | {"diagonal": {"class": "diagonal", "mismatches": 0}, "fully coupled J/10": {"class": "f... |
| **PASS** | `prop13.jacobian` | Prop. 13 | d x_n / d x_0 = A^n (exact finite differences) | "holds" | true |
| **PASS** | `ex5.detK_mod31` | Example 5 | det K mod 31 | 13 | 13 |
| **PASS** | `ex5.D1` | Example 5 | D_1 over GF(31) | [4, 5, 2, 7] | [4, 5, 2, 7] |
| **PASS** | `ex5.v1` | Example 5 | v_1 over GF(31) | [3, 4, 1, 6] | [3, 4, 1, 6] |
| **PASS** | `ex5.C1` | Example 5 | C_1 over GF(31) | [3, 1, 16, 3] | [3, 1, 16, 3] |
| **PASS** | `ex5.decrypt` | Example 5 | Decryption over GF(31) recovers P | "holds" | true |
| **PASS** | `prop15.roundtrip` | Prop. 15 | Correctness over GF(p) for p in {3, 29, 31, 37, 257} (random keys) | "holds" | true |
| **PASS** | `prop15.phi_nonzero` | Prop. 15 | phi_p never outputs 0 (all cell boundaries and a fine grid) | "holds" | true |
| **PASS** | `ex6.eps_max` | Example 6 | Admissible gain 1 - k - max b_i | "0.1" | "1/10" |
| **PASS** | `ex6.block1` | Example 6 | Block 1 ciphertext | "EKST" | "EKST" |
| **PASS** | `ex6.x2` | Example 6 | Feedback-shifted x_2 (4 decimals, max abs deviation) | 0.0 | 3.8461538461542766e-05 |
| **INFO** | `ex6.x2_exact` | Example 6 | x_2 exactly |  | ["41/130", "127/260", "57/260", "35/52"] |
| **PASS** | `ex6.D2` | Example 6 | D_2 | [7, 11, 5, 19] | [7, 11, 5, 19] |
| **PASS** | `ex6.v2` | Example 6 | v_2 | [8, 12, 5, 17] | [8, 12, 5, 17] |
| **PASS** | `ex6.C2` | Example 6 | Block 2 ciphertext with feedback | "XDDG" | "XDDG" |
| **PASS** | `ex6.ecb` | Example 6 | Block 2 ciphertext without feedback | "IQFO" | "IQFO" |
| **PASS** | `ex6.decrypt` | Example 6 | Feedback decryption recovers MATHMATH | "holds" | true |
| **PASS** | `prop18.invariance` | Prop. 18 | Cube invariance under feedback with eps = 1 - k - max b_i (worst-case bound and adversarial C = (25,...,25) runs) | "holds" | true |
| **PASS** | `prop18.counterexample` | Sec. 7.3 | With k = 1/2, b_i = 1/2, x = 1, C = 25: any eps > 0 leaves the cube (checked for eps = 1/100) | "holds" | "105/104" |
| **PASS** | `prop18.general_modulus_bound` | Prop. 18 (general modulus) | Revised Prop. 18: with g_m(c) = c/m and eps = 1 - k - max b_i the worst case k_i + b_i + eps (m-1)/m is < 1 (m in {26, 3, 29, 31, 37, 257}, d in {2, 3, 4, 5, 8}, diagonal and fully coupled A) | "with g_m(c) = c/m and 0 < eps <= 1 - k - max_i b_i, x_{n+1} in [0,1]^d for every modul... | {"instances": 120, "max_worst_case": 0.9999925015867027, "adversarial_runs": 120, "roun... |
| **PASS** | `prop18.general_modulus_adversarial` | Prop. 18 (general modulus) | Revised Prop. 18: adversarial runs from x0 = (1, ..., 1) with C = (m-1, ..., m-1) every block stay in [0,1]^d | "holds" | {"runs": 120} |
| **PASS** | `prop18.general_modulus_roundtrip` | Sec. 7.3 / Prop. 18 | Feedback ciphers over Z_26 and GF(p) (diagonal and full-matrix round keys; power map over GF(p); re-seeding at N*) decrypt correctly and every iterate stays in [0,1]^d | "holds" | {"round_trips": 120, "blocks": 2400} |
| **PASS** | `prop18.modulus_enforced` | Sec. 7.3 (implementation) | The implementation refuses a feedback normalisation whose modulus differs from the cipher modulus (g_26 with a GF(257) cipher) | "holds" | true |
| **PASS** | `ex7.s0` | Example 7 | Selector s_0 | 1 | 1 |
| **PASS** | `ex7.x1` | Example 7 | x_1 | ["0.48", "0.37", "0.56", "0.25"] | ["12/25", "37/100", "14/25", "1/4"] |
| **PASS** | `ex7.D1` | Example 7 | D_1 | [11, 9, 15, 7] | [11, 9, 15, 7] |
| **PASS** | `ex7.v1` | Example 7 | v_1 | [12, 9, 14, 6] | [12, 9, 14, 6] |
| **PASS** | `ex7.C1` | Example 7 | C_1 | [8, 25, 22, 19] | [8, 25, 22, 19] |
| **PASS** | `ex7.text` | Example 7 | Ciphertext of HELP | "IZWT" | "IZWT" |
| **PASS** | `ex7.decrypt` | Example 7 | Decryption recovers HELP | "holds" | true |
| **PASS** | `rem21.locks` | Remark 21 | Example 7 locks onto T1 after one step (s_n = 0 for n >= 1) | true | true |
| **PASS** | `rem21.lemma2` | Remark 21 | Modified T1 (b_11 = 0.40) still satisfies Lemma 2 | "holds" | true |
| **PASS** | `rem21.xstar_T1` | Remark 21 | x*_1(T1) with b_11 = 0.40 | "2/3" | "2/3" |
| **PASS** | `rem21.xstar_T2` | Remark 21 | x*_1(T2) | "3/7" | "3/7" |
| **PASS** | `rem21.alternates` | Remark 21 | Selector sequence is 1,0,1,0,... | "holds" | [1, 0, 1, 0, 1, 0, 1, 0] |
| **PASS** | `rem21.x1_unchanged` | Remark 21 | x_1 and Example 7 are unchanged by the modification | "holds" | true |
| **PASS** | `rem21.cycle_low` | Remark 21 | 2-cycle value (first coordinate) after T2 | 0.4773 | 0.4772727272727273 |
| **PASS** | `rem21.cycle_high` | Remark 21 | 2-cycle value (first coordinate) after T1 | 0.5909 | 0.5909090909090909 |
| **PASS** | `rem21.trajectory_converges_to_cycle` | Remark 21 | Simulated trajectory approaches the 2-cycle | "holds" | [0.4772727272727273, 0.5909090909090909] |
| **PASS** | `rem21.period` | Remark 21 | Eventual period of the round key | 2 | 2 |
| **PASS** | `prop20.in_cube` | Prop. 20 | Switching trajectories stay in X (random pairs of contractions) | "holds" | true |
| **PASS** | `ex8.tau1` | Example 8 | tau_1 = floor(3 x_{1,1}) mod 3 | 0 | 0 |
| **PASS** | `ex8.x0p` | Example 8 | Re-seeded state x0' | ["0.3", "0.1", "0.4", "0.2"] | ["3/10", "1/10", "2/5", "1/5"] |
| **PASS** | `ex8.x1p` | Example 8 | x1' = T(x0') | ["0.35", "0.35", "0.30", "0.50"] | ["7/20", "7/20", "3/10", "1/2"] |
| **PASS** | `ex8.D1p` | Example 8 | New round-key diagonal | [9, 9, 7, 15] | [9, 9, 7, 15] |
| **PASS** | `ex8.differs` | Example 8 | New diagonal differs from D_1 = diag(5,7,3,9) | "holds" | true |
| **PASS** | `prop24.trigger_set` | Prop. 24 | tau_n = 0 iff x_{n,1} in [0, 1/M) or x_{n,1} = 1 | "holds" | true |
| **PASS** | `ex9.det_raw` | Example 9 | prod(a), prod(c), and their difference | [945, 700, 245] | [945, 700, 245] |
| **PASS** | `ex9.det_mod` | Example 9 | det D_1 mod 26 | 11 | 11 |
| **PASS** | `ex9.C1` | Example 9 | C_1 = K D_1 P + v_1 | [10, 17, 14, 4] | [10, 17, 14, 4] |
| **PASS** | `ex9.text` | Example 9 | Ciphertext of MATH | "KROE" | "KROE" |
| **PASS** | `ex9.noshift` | Example 9 | K D_1 P without the shift | [5, 10, 12, 20] | [5, 10, 12, 20] |
| **PASS** | `ex9.noshift_text` | Example 9 | ... as text | "FKMU" | "FKMU" |
| **PASS** | `ex9.decrypt` | Example 9 | Decryption recovers MATH | "holds" | true |
| **PASS** | `prop26.symbolic` | Prop. 26 | det D = a1a2a3a4 - c1c2c3c4 proved symbolically over Z[a,c] (SymPy); c4 c1 c2 c3 = c1 c2 c3 c4 by commutativity | "holds" | {"det": "a1*a2*a3*a4 - c1*c2*c3*c4", "fallback_det": "a1*a2*a3*a4"} |
| **PASS** | `prop26.numeric` | Prop. 26 | Bareiss determinant equals Prop. 26 and the fallback always yields a unit | "holds" | {"cases": 20000, "formula_mismatches": 0, "fallback_cases": 2359, "fallback_failures": 0} |
| **INFO** | `prop26.general_b` | Sec. 7.6 | General b: det = prod(a) + (-1)^(b+1) prod(c) (symbolic, b = 2,3,5,6) |  | true |
| **PASS** | `prop26.roundtrip` | Prop. 26 | Full-matrix round keys: random round trips | "holds" | true |
| **PASS** | `ex10.detK` | Example 10 | det K (2x2) | 11 | 11 |
| **PASS** | `ex10.lemma2` | Example 10 | Example 10 contraction satisfies Lemma 2 (k = 0.4) | "holds" | true |
| **PASS** | `ex10.x1` | Example 10 | x_1 | ["0.2", "0.1"] | ["1/5", "1/10"] |
| **PASS** | `ex10.D1` | Example 10 | D_1 | [5, 3] | [5, 3] |
| **PASS** | `ex10.v1` | Example 10 | v_1 | [5, 2] | [5, 2] |
| **PASS** | `ex10.C1` | Example 10 | C_1 | [22, 6] | [22, 6] |
| **PASS** | `ex10.text` | Example 10 | Ciphertext of HI | "WG" | "WG" |
| **PASS** | `ex10.decrypt` | Example 10 | Decryption recovers HI | "holds" | true |
| **PASS** | `prop27.roundtrip` | Prop. 27 | Correctness for b in {2,3,5,6,8} | "holds" | true |
| **PASS** | `prop27.bound_3d` | Prop. 27 | Prop. 27 / 5(a): for n > N*, each phi(x_{n,i}) takes at most 3 values and D_n at most 3^d values (d in {2, 3, 5, 6}, 80 blocks past N*) | "3^d replaces 81 in Prop. 5(a)" | {"2": {"instances": 6, "max_values_per_coordinate": 2, "max_distinct_D": 2, "bound_3^d"... |
| **PASS** | `prop27.identity10` | Prop. 27 | Identity (10) with b+1 pairs for b in {2,3,5,6,8} | "holds" | true |
| **PASS** | `ex11.e_initial` | Example 11 | e_1 = 1 + floor(29 x_{1,1}) | 3 | 3 |
| **PASS** | `ex11.skipped` | Example 11 | Exponents rejected (gcd with 30 > 1) | [3, 4, 5, 6] | [3, 4, 5, 6] |
| **PASS** | `ex11.e` | Example 11 | Accepted exponent (gcd(7, 30) = 1) | 7 | 7 |
| **INFO** | `ex11.gcd_7_30` | Example 11 | gcd(7, 30) (reviewer asked for it to be stated) |  | 1 |
| **PASS** | `ex11.d` | Example 11 | d = e^{-1} mod 30 | 13 | 13 |
| **PASS** | `ex11.C1` | Example 11 | C_1 = sigma_7(y) | [17, 1, 8, 17] | [17, 1, 8, 17] |
| **PASS** | `ex11.inverse` | Example 11 | sigma_13(C_1) recovers y = (3,1,16,3) and decryption recovers P | "holds" | true |
| **PASS** | `prop29.bijection` | Prop. 29 | sigma_e is a permutation of GF(p) for every gcd(e, p-1) = 1 (p = 31, 257) | "holds" | true |
| **PASS** | `prop29.nonlinear` | Prop. 29 | sigma_e(a+b) != sigma_e(a) + sigma_e(b) for some a, b whenever e != 1 | "holds" | true |
| **PASS** | `sec78.fixed_points` | Sec. 7.8 | sigma_e fixes 0, 1 and p-1 for every admissible (odd) e | "holds" | true |
| **PASS** | `sec78.exponent_counts` | Sec. 7.8 | Number of distinct exponents reachable (= phi(p-1)) | {"31": 8, "257": 128} | {"31": 8, "257": 128} |
| **PASS** | `prop29.identity_cases` | Prop. 29 | Revised Prop. 29: an admissible exponent gives the identity map exactly when e = 1 (mod p-1) (all admissible e <= p, p in {3, 5, 7, 11, 13, 31, 257}; exhaustive over GF(p)) | "admissible e with e = 1 (mod p-1) gives the identity map" | {"3": {"admissible_exponents": 2, "identity_exponents": [1, 3], "non_identity_exponents... |
| **PASS** | `prop29.non_identity_nonadditive` | Prop. 29 | Revised Prop. 29: every non-identity admissible power map is non-additive (explicit counterexample a, b for each e) | "every other admissible e gives a non-additive map" | true |
| **INFO** | `prop29.gf3` | Prop. 29 | Over GF(3) every admissible exponent is odd, hence = 1 (mod 2): the layer is always the identity there |  | {"admissible_exponents": 2, "identity_exponents": [1, 3], "non_identity_exponents": 0} |
| **PASS** | `sec78.identity_conditions` | Sec. 7.8 (Security consequence) | Sec. 7.8: Definition 28 selects e = 1 (mod p-1) exactly when x_{n,1} < 1/(p-2) (e = 1) or x_{n,1} = 1 (e = p); start values e0 in {1, p-1} | "Definition 28 can select e = 1 (mod p-1), including when x_{n,1} < 1/(p-2) or x_{n,1} ... | {"identity_start_values": {"5": [1, 4], "7": [1, 6], "11": [1, 10], "13": [1, 12], "31"... |
| **PASS** | `prop29.correctness_both_cases` | Prop. 29 / Sec. 7.8 | Power-map ciphers over GF(31) decrypt correctly in identity blocks (C_n = K_n P_n + v_n) and in non-identity blocks; both kinds occur | "holds" | {"identity": 89, "non_identity": 115} |
| **INFO** | `hist.sec78_every_block_nonlinear` | Sec. 7.8 (first submission) | [first submission, verdict DISCREPANCY] 'The layer removes per-block linearity' for every block |  | {"identity start values e0": {"5": [1, 4], "7": [1, 6], "11": [1, 10], "13": [1, 12], "... |

## Composition of extensions (Sec. 7.10, Table 5)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `comp.equivalence` | Sec. 7.10 (implementation) | The composed schedule with one extension enabled reproduces the base, feedback, switching and adaptive schedules exactly (round keys and ciphertexts, 18 blocks) | "holds" | {"base, N* = 3 (Sec. 5)": true, "feedback (Example 6)": true, "switching (Example 7)": ... |
| **PASS** | `comp.joint_A` | Table 5 / Sec. 7.10 (repository) | Repository joint-correctness test (beyond the manuscript, which lists it as pending): feedback + switching (7.3 + 7.4) with g_p(c) = c/p and a common admissible gain decrypts correctly and stays in X. Correctness only; no security claim | "holds" | {"configuration": "feedback + switching (7.3 + 7.4)", "with": "coupled A, GF(257), b = ... |
| **PASS** | `comp.joint_B` | Table 5 / Sec. 7.10 (repository) | Repository joint-correctness test (beyond the manuscript, which lists it as pending): feedback + adaptive re-seeding (7.3 + 7.5) with g_p(c) = c/p and a common admissible gain decrypts correctly and stays in X. Correctness only; no security claim | "holds" | {"configuration": "feedback + adaptive re-seeding (7.3 + 7.5)", "with": "coupled A, GF(... |
| **PASS** | `comp.joint_AB` | Table 5 / Sec. 7.10 (repository) | Repository joint-correctness test (beyond the manuscript, which lists it as pending): feedback + switching + adaptive re-seeding with g_p(c) = c/p and a common admissible gain decrypts correctly and stays in X. Correctness only; no security claim | "holds" | {"configuration": "feedback + switching + adaptive re-seeding", "with": "coupled A, GF(... |
| **INFO** | `table5.joint_status` | Table 5, Sec. 7.10 | Revised Table 5 / Sec. 7.10 say joint operation of feedback with switching or adaptive re-seeding is 'pending' / 'unverified in the reference implementation'. The repository now tests joint correctness (comp.joint_A, comp.joint_B, comp.joint_AB); security of the composition and the unified GF(257) product cipher remain unestablished, as the manuscript states |  | {"manuscript": "joint operation of feedback with switching or adaptive re-seeding: join... |
| **INFO** | `hist.table5_feedback_gfp` | Table 5, Sec. 7.10 (first submission) | [first submission, verdict DISCREPANCY] Feedback (7.3) composes with the prime-field family (7.2) under g(c) = c/26 and eps = 1 - k - max b_i (the GF(257) seven-axis instantiation) |  | {"instances whose worst case leaves [0,1]^5": "40 / 40", "random-plaintext runs that le... |
