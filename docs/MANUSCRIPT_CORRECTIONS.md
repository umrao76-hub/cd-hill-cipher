# Manuscript verification: revised manuscript and first-submission record

This document interprets the generated reports
([results/verification_report.md](../results/verification_report.md),
[results/discrepancies.md](../results/discrepancies.md)) for the **revised
manuscript** (CD_Hill_cipher_Final_Reviewer_Revised). Every number quoted here
comes from the full run committed in `results/`; re-running `verify_cd_hill.py`
regenerates it.

**Overall (revised manuscript):** 221 checks: **195 PASS, 0 DISCREPANCY,
0 FAIL**, 26 INFO. Every numerical result printed in the revised manuscript that
can be computed is reproduced: exactly for the deterministic results and the
seeded experiments, and within the printed precision where the manuscript
rounds. No proposition is contradicted.

Part 1 records how each first-submission discrepancy was resolved. Part 2
compares every number in the revised text. Part 3 lists non-numerical notes,
Part 4 the limitations that are acknowledged and not resolved, and Part 5 the
reviewer's observations.

---

## 1. First-submission discrepancies and their resolution

These remain in the reports as `historical` records (ids `hist.*`, status
INFO), recomputed on every run, so the original findings stay documented.

### D1. Section 6.1: re-implementation singularity rate of 75.7% (resolved: withdrawn)

| | Value |
|---|---|
| First submission | "An independent re-implementation with two further seeds gave singularity rates of 75.7% and 70.2%"; seed-1 run 732 singular / 268 invertible |
| Computed | Pooled over 20 seeds × 1000 trials: 14 350 / 20 000 = 0.7175 (Wilson 99% 0.709–0.726); per-seed range 0.693–0.738 |
| Verdict then | 757/1000: exact binomial p = 0.0055 → **DISCREPANCY**. 702/1000 (p = 0.28) and 732/1000 (p = 0.33): consistent, but not reproducible (unpublished script and random stream) |
| Revision | The 75.7% / 70.2% rates are withdrawn. Section 6.1 reports the reference implementation's seed-1 counts (698 / 302), the pooled 71.75% with its 99% Wilson interval, the 152 trials with a re-seed inside the six blocks and the 694 singular estimates without re-seeding |
| Now | All compared exactly: PASS (`kpa.*`, `rem8.pooled_*`) |

The freezing statistics were handled the same way. First submission
18 / 46 / 124: consistent with the replication ensemble (mean ± SD
18.8 ± 0.9, 48.0 ± 1.4, 127.7 ± 18.3) but not reproducible. Revised: 19 / 48 / 158,
the seed-2 output of this implementation, compared exactly (`freeze.median`,
`freeze.p90`, `freeze.max`).

### D2. Section 7.8: "the layer removes per-block linearity" (resolved: Proposition 29 revised)

| | Value |
|---|---|
| First submission | The power-map layer makes every block nonlinear |
| Computed | Definition 28 gives e_n = 1 when x_{n,1} < 1/(p−2) and e_n = p ≡ 1 (mod p−1) when x_{n,1} = 1; σ_e is then the identity. Start values e₀ ∈ {1, p−1} for every p tested |
| Revision | Proposition 29: "the power map is the identity if e ≡ 1 (mod p−1). Otherwise it is non-additive". The Section 7.8 security consequence names both cases |
| Now | All PASS: `prop29.identity_cases` (identity ⇔ e ≡ 1 mod p−1 for every admissible e ≤ p, exhaustive over GF(p), p ∈ {3, 5, 7, 11, 13, 31, 257}); `prop29.non_identity_nonadditive` (an explicit additivity counterexample for every other e); `sec78.identity_conditions` (both x-conditions, including the boundary x = 1/(p−2)); `prop29.correctness_both_cases` (89 identity and 115 non-identity blocks over GF(31) all decrypt correctly; identity blocks satisfy C_n = K_nP_n + v_n). The verification does not require every admissible exponent to be nonlinear |

Over GF(3) every admissible exponent is odd, hence ≡ 1 (mod 2), so the layer is
always the identity there (`prop29.gf3`, INFO). This agrees with the revised
Proposition 29.

### D3. Table 5 / Section 7.10: feedback "composes with All" over GF(p) (resolved: Proposition 18 generalised)

| | Value |
|---|---|
| First submission | Definition 17 with g(c) = c/26 for every modulus; Table 5: 7.3 composes with All; Section 7.10: a seven-axis GF(257) instantiation |
| Computed | Over GF(257) with ε = 1 − k − max bᵢ, the worst case k + max bᵢ + 256ε/26 exceeds 1 in 40/40 random fully coupled instances (largest 4.47); 40/40 random runs leave [0,1]⁵; the joint GF(257) cipher aborts at block 2 |
| Revision | Proposition 18 states the general normalisation g_m(c) = c/m with canonical representatives 0 ≤ cᵢ ≤ m−1, so the same bound 0 < ε ≤ 1 − k − max bᵢ holds for every modulus m ≥ 2 and dimension d. Table 5: "modulus-normalised; joint tests pending". Section 7.10 treats the GF(257) product cipher as future work |
| Now | All PASS, for m ∈ {26, 3, 29, 31, 37, 257} and d ∈ {2, 3, 4, 5, 8} (120 instances, diagonal and fully coupled): `prop18.general_modulus_bound` (worst case < 1; largest 0.99999); `prop18.general_modulus_adversarial` (x₀ = 1 and C = (m−1, …, m−1) every block); `prop18.general_modulus_roundtrip` (2400 blocks; diagonal and full-matrix keys, power map over GF(p), re-seeding at N*); `prop18.modulus_enforced` (a feedback schedule whose modulus differs from the cipher's is refused) |

The implementation follows the revised formulation:
`FeedbackSchedule(..., modulus=m)` uses g_m(c) = c/m by default and enforces
0 < ε ≤ 1 − k − max bᵢ. The first-submission rule survives only as an explicit
override (`divisor=26`, `enforce_bound=False`), used by the regression tests
`test_regression_first_submission_g_c_over_26_over_gf257` and
`test_regression_first_submission_def17_over_gf257_leaves_cube`.

---

## 2. Revised manuscript: comparison of every reported number

| Item | Manuscript | Computed | Check |
|---|---|---|---|
| det K, K⁻¹ mod 26 | 137 ≡ 7; matrix as printed | identical | exact |
| x*, x₁–x₃, R, N* | (0.4, 0.6, 0.2, 0.8), …, 0.4, 3 (ratio 3.263) | identical; ratio 3.26303 | exact |
| Table 1 (15 cells) | as printed | identical, exactly and with 60-digit mpmath | exact |
| Table 2 | as printed | identical | exact |
| Examples 1–11 | EKST, EXGK/OPFB, BMFO·POUT·WHRW, RIFA, (3,1,16,3), XDDG/IQFO, IZWT, D₁′ = diag(9,9,7,15), KROE/FKMU, WG, (17,1,8,17) | identical, including every intermediate value | exact |
| Remark 6 | η_φ = 1/60, η_ψ = 1/130, N(η) = 5, 6; changes at 4, 5, 6; constant from block 6 | identical | exact |
| Remark 8 | 0.3076 × 0.9172 ≈ 0.718; theory 0.717864; pooled 0.7175 (14 350 of 20 000) | 0.307617 × 0.917165; 0.717864; 14 350 / 20 000 | numeric / exact |
| Sec. 6.1, seed 1 | static 1000/1000; K̂ ≠ K 1000/1000; 698 singular (69.8%); 302 invertible; 0 decrypted; 0 key recoveries; 152 re-seeds within six blocks; 694 singular without re-seeding | identical; seed-1 count consistent with Remark 8 (binomial p = 0.17) | exact |
| Sec. 6.1, pooled | 20 seeds; 14 350 / 20 000 = 71.75%; 99% Wilson 70.9–72.6% | identical; agrees with Remark 8 (binomial p = 0.91) | exact + statistical |
| Sec. 6.1 protocol | K uniform on GL₄(Z₂₆) by rejection; aᵢ ~ U(0.3, 0.95), k = max aᵢ; bᵢ ~ U(0, 1−k); x₀ ~ U([0,1]⁴); ΔP conditioned; re-seeding per Algorithm 1 | checked trial by trial (`kpa.protocol`) | property |
| Table 3 | 1: 8, 3: 14, 5: 9978; χ² ≈ 1.09×10⁵; p < 10⁻³⁰⁰; identical with re-seeding every 30 or 55 | identical; χ² = 109 472.9; log₁₀ p = −23 752.1 | exact |
| Sec. 6.2 | R = 0.02, N* = 30, x* = (0.2475, 0.2575, 0.2475, 0.2475), values 1, 3, 5 | identical | exact |
| Remark 11 | rotation preserves the coordinate sum, so the next iterate is unchanged; feedback and switching reject uniformity | key stream identical with and without rotation (300 blocks); feedback 4 symbols, switching 2, log₁₀ p < −2000 | property |
| Sec. 6.2 freezing, seed 2 | median 19, 90th 48, maximum 158; consistent with Prop. 5(b) | identical; bound never violated in 21 000 instances | exact + property |
| Sec. 6.3 | 20160 × 6.10×10¹⁷ ≈ 1.23×10²², 73.4 bits; \|GL₄(Z₁₃)\| = 610296923230525440 | 12 303 585 972 327 392 870 400; 73.381 bits; identical | exact / numeric |
| Prop. 16 | p = 31: ≈ 2^79.2 | 2^79.22 | numeric |
| Sec. 6.5 | 1616 / 202, 848 / 106, 456 / 57 | identical | exact |
| Example 6 | ε ≤ 0.1; x₂ = (0.3154, 0.4885, 0.2192, 0.6731); D₂ = diag(7,11,5,19); v₂ = (8,12,5,17) | identical | exact / numeric |
| Remark 21 | x*(T₁) = 2/3, x*(T₂) = 3/7; 2-cycle 0.4773 / 0.5909; period 2 | identical (cycle exactly 21/44 and 13/22) | exact |
| Prop. 27 | 3^d replaces 81 | at most 3 values per coordinate and ≤ 3^d diagonals after N* (d = 2, 3, 5, 6) | property |
| Prop. 18, Prop. 29, Sec. 7.8 | see D2, D3 | see D2, D3 | property |

The seeded values in Sections 6.1 and 6.2 are, as the manuscript says, the
output of this reference implementation. An exact match therefore confirms that
the manuscript reports what the documented protocol produces; it is not an
independent replication. The 20-seed ensemble and the binomial agreement with
Remark 8 provide the statistical evidence.

## 3. Notes on the revised text (no numerical discrepancy)

1. **Table 5 / Section 7.10: "joint tests pending" and "remains unverified in
   the reference implementation".** The repository now contains
   joint-correctness tests of feedback with switching (`comp.joint_A`), with
   adaptive re-seeding (`comp.joint_B`) and with both (`comp.joint_AB`) over
   GF(257), using g_p(c) = c/p and a common admissible gain, as Section 7.10
   requires. They pass (40 instances × 40 blocks each) but test correctness
   only. If the authors want the text to match the repository, suggested
   wording is: "Joint correctness (round trips and cube invariance) of feedback
   with switching or adaptive re-seeding is tested in the reference
   implementation; the security of such compositions has not been analysed."
   The current wording is conservative and makes no false claim, so this is
   recorded as INFO (`table5.joint_status`).
2. **Section 6.1 protocol wording.** "Six random plaintext blocks P₀, …, P₅
   were drawn, conditioned on ΔP ∈ GL₄(Z₂₆)" gives the same distribution as the
   implementation (P₀..P₄ redrawn until ΔP is invertible, P₅ drawn
   independently), because ΔP involves only P₀..P₄. The seeded counts depend on
   the documented draw order (docs/MATHEMATICAL_ASSUMPTIONS.md, items 7–12).
   On "Python 3 with SymPy": the KPA uses exact integer arithmetic implemented
   in the repository; SymPy is used only for the symbolic proof of
   Proposition 26.
3. **Definition 17** is still stated on Z₂₆⁴ with g(c) = c/26; the general
   g_m(c) = c/m appears in the paragraph after Proposition 18. The
   implementation uses the general form, which reduces to Definition 17 for
   m = 26.

## 4. Limitations acknowledged and not resolved

- **Monotone key stream (Lemma 10, Table 3).** For diagonal non-negative
  contractions, and for coupled ones under the sign condition, the quantised
  key stream is monotone within each epoch and not uniform. Table 3 is
  reproduced exactly (only 1, 3 and 5 occur). The regression tests
  `test_regression_monotone_keystream_within_epoch` and
  `test_regression_table3_non_uniform` keep this visible. Neither feedback nor
  switching restores uniformity in the exploratory tests. **This limitation is
  not resolved.**
- **No IND-CPA / IND-CCA claim.** Failure of the classical linear solver is not
  a security proof; scheme-aware attacks that exploit freezing are not analysed.
- **Power map.** Identity blocks occur (always, over GF(3)); non-identity
  exponents are non-additive but give no formal security.
- **Composition.** Tested for correctness only; the unified GF(257) product
  cipher is future work.

See [SECURITY_SCOPE.md](SECURITY_SCOPE.md).

## 5. Reviewer observations: status in the revised manuscript

| Reviewer observation | Status |
|---|---|
| Remark 8 rendering "\|GL₄(Z₂)\|²/2¹⁶" | The CRT factorisation holds exactly (`rem8.crt_factorisation`); check the typeset PDF |
| Prop. 26: c₄c₁c₂c₃ vs c₁c₂c₃c₄ | Resolved: the proof cites commutativity; formula proved symbolically |
| Exact \|GL₄(Z₁₃)\| | Resolved: 610296923230525440 stated and checked exactly |
| Example 11: gcd(7, 30) = 1 | Resolved: stated |
| Eq. (9): ln k < 0 | Resolved: noted in the proof of Proposition 5 |
| Lemma 2: xⱼ ≥ 0 | Resolved: stated in the proof |
| Lemma 10: sign condition for coupled A | Resolved: the epoch claim is restricted to diagonal A or the sign condition |
| Remark 11: "almost unchanged" | Resolved: now "unchanged", verified exactly |
| Data availability placeholder | Resolved: repository URL given; tag and DOI per docs/RELEASE.md |
| Security scope in abstract | Resolved: "This evidence does not establish IND-CPA or IND-CCA security." |
