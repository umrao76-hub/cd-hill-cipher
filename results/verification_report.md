# CD-Hill verification report

Generated automatically by `verify_cd_hill.py`. Do not edit by hand.

- Package version: `1.0.0`
- Python: `3.14.2`
- Mode: `full`

| Status | Count |
|---|---|
| PASS | 171 |
| DISCREPANCY | 3 |
| FAIL | 0 |
| INFO | 18 |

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
| **PASS** | `kpa.singular_count` | Sec. 6.1 | Number of singular K_hat in 1000 trials (manuscript seed 1 vs our replication ensemble) | 732 | {"this_run_seed1": 698, "this_run_invertible": 302, "ensemble_pooled_rate": 0.7175, "bi... |
| **INFO** | `kpa.seed1_vs_theory` | Sec. 6.1 | This repository's seed-1 run vs the Remark 8 prediction |  | {"singular": 698, "rate": 0.698, "theory": 0.71786, "binomial_p": 0.1706} |
| **DISCREPANCY** | `kpa.replication_rate_1` | Sec. 6.1 | Manuscript's independent re-implementation rate 75.7% vs our ensemble | 0.757 | {"ensemble_pooled_rate": 0.7175, "binomial_p": 0.0055, "ensemble_min_rate": 0.693, "ens... |
| **PASS** | `kpa.replication_rate_2` | Sec. 6.1 | Manuscript's independent re-implementation rate 70.2% vs our ensemble | 0.702 | {"ensemble_pooled_rate": 0.7175, "binomial_p": 0.2764, "ensemble_min_rate": 0.693, "ens... |
| **PASS** | `kpa.remark8_agreement` | Remark 8 | Pooled ensemble singularity rate agrees with Remark 8's random-matrix value | 0.718 | {"pooled_rate": 0.7175, "theory": 0.71786, "binomial_p": 0.9062} |
| **INFO** | `kpa.diagnostics` | Sec. 6.1 | Extra diagnostics (seed 1): round-matrix recovery, re-seeds within the six blocks, trials whose six round keys were all equal |  | {"K_hat_equals_a_round_matrix": 0, "reseed_within_6_blocks": 152, "all_six_round_keys_e... |
| **INFO** | `kpa.no_reseed_sensitivity` | Sec. 6.1 | Sensitivity variant without re-seeding (same random stream) |  | {"singular": 694, "sixth_block_decrypted": 0, "K_hat_equals_K": 0} |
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
| **INFO** | `rem11.rotation_no_effect` | Remark 11 | For A = (0.95/4) J the rotation re-seed leaves the whole trajectory exactly unchanged (A x depends only on the sum of x), not merely 'almost unchanged' |  | {"key_material_identical_first_300_blocks": true} |
| **INFO** | `keystream.exploratory_random` | Sec. 6.2 / Remark 11 | Exploratory: frequency test on random Sec 6.1 instances (2000 blocks each). Not a manuscript claim; no uniformity is claimed for any variant. |  | {"random Sec 6.1 instances (re-seed max(1,N*))": 100, "rejected at 1% level": 100, "mea... |
| **INFO** | `keystream.exploratory.Sec_5_base,_re-seed_N*=3` | exploratory | Exploratory frequency test: Sec 5 base, re-seed N*=3 |  | {"distinct_symbols": 4, "chi2": 21904.132, "log10_p": -4739.963} |
| **INFO** | `keystream.exploratory.Ext_7.3_feedback_eps=0.1` | exploratory | Exploratory frequency test: Ext 7.3 feedback eps=0.1 (random plaintext) |  | {"distinct_symbols": 5, "chi2": 10007.968, "log10_p": -2158.274} |
| **INFO** | `keystream.exploratory.Ext_7.4_switching_(Remar` | exploratory | Exploratory frequency test: Ext 7.4 switching (Remark 21 variant) |  | {"distinct_symbols": 2, "chi2": 10000.0, "log10_p": -2156.546} |

## Key-stream freezing without re-seeding (Section 6.2, Proposition 5(b))

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `freeze.median` | Sec. 6.2 | Median freezing block over 1000 instances (no re-seeding) | 18 | {"this_run_seed2": 19.0, "ensemble_mean": 18.77, "ensemble_sd": 0.91, "ensemble_range":... |
| **PASS** | `freeze.p90` | Sec. 6.2 | 90th percentile freezing block over 1000 instances (no re-seeding) | 46 | {"this_run_seed2": 48.0, "ensemble_mean": 48.03, "ensemble_sd": 1.44, "ensemble_range":... |
| **PASS** | `freeze.max` | Sec. 6.2 | Maximum freezing block over 1000 instances (no re-seeding) | 124 | {"this_run_seed2": 158, "ensemble_mean": 127.65, "ensemble_sd": 18.31, "ensemble_range"... |
| **PASS** | `prop5b.bound_random` | Prop. 5(b) | Freezing block <= max(N(eta_phi), N(eta_psi)) + 1 in every instance (Proposition 5(b)) | "holds" | {"instances": 21000} |

## Keyspace and storage (Sections 6.3, 6.5, Remark 8, Proposition 16)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `keyspace.GL4_Z2` | Sec. 6.3 | \|GL4(Z2)\| from the product formula | 20160 | 20160 |
| **PASS** | `keyspace.GL4_Z2_bruteforce` | Sec. 6.3 | \|GL4(Z2)\| by enumerating all 2^16 matrices equals the formula | "holds" | true |
| **PASS** | `keyspace.formula_small_cases` | Sec. 6.3 | Group-order formula agrees with brute-force enumeration on small cases | "holds" | {"GL2(Z13)": true, "GL3(Z3)": true, "GL2(Z5)": true, "GL2(Z26)": true} |
| **INFO** | `keyspace.GL4_Z13_exact` | Sec. 6.3 | \|GL4(Z13)\| exact value (reviewer request) |  | 610296923230525440 |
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
| **PASS** | `prop26.numeric` | Prop. 26 | Bareiss determinant equals Prop. 26 and the fallback always yields a unit | "holds" | {"cases": 20000, "formula_mismatches": 0, "fallback_cases": 2316, "fallback_failures": 0} |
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
| **DISCREPANCY** | `sec78.identity_exponent` | Sec. 7.8 (Security consequence) | 'The layer removes per-block linearity' for every block | "nonlinear for every block" | {"start values e0 giving sigma = identity": {"31": [1, 30], "257": [1, 256]}, "x_{n,1} ... |

## Composition of extensions (Sec. 7.10, Table 5)

| Status | Check | Location | Description | Reported | Computed |
|---|---|---|---|---|---|
| **PASS** | `comp.equivalence` | Sec. 7.10 | The composed schedule with one extension enabled reproduces the base, feedback, switching and adaptive schedules exactly (round keys and ciphertexts, 18 blocks) | "holds" | {"base, N* = 3 (Sec. 5)": true, "feedback (Example 6)": true, "switching (Example 7)": ... |
| **DISCREPANCY** | `table5.feedback_gfp` | Table 5, Def. 17, Prop. 18, Sec. 7.10 | Ciphertext feedback (7.3) composes with the prime-field family (7.2) under Definition 17 and Proposition 18 as stated | "7.3 composes with All (including 7.2: the GF(257) instantiation)" | {"instances whose worst case leaves [0,1]^b": "40 / 40", "random-plaintext runs that le... |
| **PASS** | `prop18.gfp_corrected` | Prop. 18 (corrected) | With g(c) = c/p and eps = 1 - k - max b_i, x_n stays in [0,1]^b over GF(257): worst-case bound <= 1, random runs and adversarial runs (x0 = 1, C = (256,...,256)) | "holds" | {"max worst case": 0.9991712062256809, "runs leaving cube": 0} |
| **PASS** | `sec710.variant_A` | Sec. 7.10, Table 5 | Section 7.10 cipher over GF(257), b = 5, 7.1+7.2+7.3+7.4+7.6+7.7+7.8 with g(c) = c/p: every random instance decrypts correctly and stays in X | "holds" | {"axes": "7.1+7.2+7.3+7.4+7.6+7.7+7.8", "round_trips_ok": true, "reseeds": 219, "adapti... |
| **PASS** | `sec710.variant_B` | Sec. 7.10, Table 5 | Section 7.10 cipher over GF(257), b = 5, 7.1+7.2+7.3+7.5+7.6+7.7+7.8 with g(c) = c/p: every random instance decrypts correctly and stays in X | "holds" | {"axes": "7.1+7.2+7.3+7.5+7.6+7.7+7.8", "round_trips_ok": true, "reseeds": 500, "adapti... |
| **INFO** | `sec710.variant_AB` | Table 5 | 7.4 and 7.5 enabled together (Table 5 lists them as alternatives): correctness still holds; the exclusion is a design choice, not a correctness requirement. The trigger set [0, 1/M) of 7.5 lies inside the selector region s = 0 of 7.4, so the two read the same coordinate and are not independent |  | {"axes": "all eight axes (7.4 and 7.5 together)", "round_trips_ok": true, "reseeds": 38... |
| **INFO** | `sec710.variant_A_def17` | Sec. 7.10, Def. 17 | The same variant-A cipher with Definition 17 as written (g(c) = c/26): does encryption abort with Proposition 18 violated? |  | "yes, at block 2: Proposition 18 violated: (Fraction(12886025879, 6500000000),..." |
