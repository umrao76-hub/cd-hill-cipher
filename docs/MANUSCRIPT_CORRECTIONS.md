# Manuscript verification: discrepancies, explanations and recommended corrections

This document interprets the automatically generated reports
([results/verification_report.md](../results/verification_report.md),
[results/discrepancies.md](../results/discrepancies.md)). Every number quoted
here comes from the full run committed in `results/`. Re-running
`verify_cd_hill.py` regenerates it.

**Overall:** 192 checks: **171 PASS, 3 DISCREPANCY, 0 FAIL**, 18 INFO. All
deterministic results in the manuscript are reproduced exactly: Section 5,
Tables 1–3, Examples 1–11, Remark 6, Remark 8's constants, the keyspace and the
storage figures. No proposition was contradicted as stated; the one composition
claim that fails (Table 5, feedback over GF(p)) is D3.

---

## 1. Discrepancies

### D1. Section 6.1: re-implementation singularity rate of 75.7%

| | Value |
|---|---|
| Reported | "An independent re-implementation with two further seeds gave singularity rates of 75.7% and 70.2%" |
| Computed | Pooled rate over 20 independent seeds × 1000 trials: **0.7175** (14 350 / 20 000; Wilson 99% interval 0.709–0.726). Per-seed range 0.693–0.738. |
| Test | Exact binomial test of 757/1000 against 0.7175: p = 0.0055 (below the pre-declared 0.01). 702/1000: p = 0.28 (consistent). |
| Status | DISCREPANCY (statistical) |

**Possible explanation.** A 1000-trial rate of 75.7% is about 2.8 standard
deviations from the pooled rate. It may be an unusual sample, but more likely
the independent re-implementation differed in protocol, for example in how
K, the contraction or the plaintexts were sampled, or whether re-seeding was
applied inside the six blocks.

**Recommended correction.** Either drop the single-run rates or report them
with their seeds and protocol. Preferably, report the singularity rate as a
pooled estimate with a confidence interval, e.g. "71.8% (99% CI 70.9–72.6%,
20 000 trials)", and cite this repository.

### D2. Section 7.8: "The layer removes per-block linearity"

| | Value |
|---|---|
| Reported | The power-map layer makes every block nonlinear |
| Computed | Under Definition 28, e_n = 1 when x_{n,1} < 1/(p−2), and e_n = p ≡ 1 (mod p−1) when x_{n,1} = 1. In both cases σ_e(c) = c, so the block map is linear. For p = 31 the start values e₀ ∈ {1, 30} give the identity; for p = 257, e₀ ∈ {1, 256}. |
| Status | DISCREPANCY (qualitative statement with an unstated exception) |

**Possible explanation.** Proposition 29 correctly assumes e ≥ 2, but the
exponent schedule of Definition 28 can produce e ≡ 1.

**Recommended correction.** Map x_{n,1} directly onto the non-trivial
admissible exponents, e.g. the φ(p−1) − 1 units of Z_{p−1} other than 1. If the
definition is kept, add: "If e_n ≡ 1 (mod p−1), which happens when
x_{n,1} < 1/(p−2) or x_{n,1} = 1, the layer is the identity for that block."

### D3. Table 5 and Section 7.10: ciphertext feedback does not compose with GF(p) as defined

| | Value |
|---|---|
| Reported | Table 5: 7.3 (ciphertext feedback) composes with "All". Section 7.10: "a coupled contraction over GF(257) combining seven of the eight axes" |
| Computed | Definition 17 fixes g(c) = c/26. Over GF(257), ciphertext components reach 256, so εg(c) reaches 256ε/26 ≈ 9.85ε. With ε = 1 − k − max bᵢ (Proposition 18), the worst-case coordinate k + max bᵢ + 256ε/26 exceeds 1 in **40/40** random fully coupled 5-D instances (largest value 4.55), and **40/40** random-plaintext runs leave [0,1]⁵. The quantizers are then undefined and the Section 7.10 cipher aborts. |
| With g(c) = c/p | Worst case ≤ 0.9992 < 1, no random or adversarial run (x₀ = 1, C = (256,…,256)) leaves the cube, and both Section 7.10 variants (7.4 or 7.5) round-trip exactly over GF(257) with b = 5, full-matrix round keys and the power map (40 instances × 40 blocks each) |
| Status | DISCREPANCY (composition claim fails under the definitions as written) |

**Possible explanation.** Definition 17 and Proposition 18 were written for the
base Z₂₆ cipher, where (m − 1)/26 = 25/26 < 1 makes the bound work. Table 5 then
asserts composability without re-checking the normalisation for the
prime-field family.

**Recommended correction.** In Definition 17 write g(c) = c/m, where m is the
alphabet size (26 for Z₂₆, p for GF(p)). Proposition 18 and its proof then hold
unchanged, because (m − 1)/m < 1. Alternatively, keep g(c) = c/26 and require
ε ≤ (1 − k − max bᵢ) · 26/(p − 1) over GF(p). Under switching (7.4 + 7.3), ε must
satisfy the bound for both maps: ε ≤ min_s (1 − k_s − max b_{s,i}).

**Related (not a discrepancy).** Table 5 lists 7.4 and 7.5 as alternatives.
With both enabled the cipher is still correct (40 instances, exact round
trips), so the exclusion is a design choice. It may help to say why: the
trigger set [0, 1/M) of 7.5 lies inside the selector region s = 0 of 7.4, so
the two mechanisms read the same coordinate and are not independent.

---

## 2. Results reproduced exactly (selection)

| Item | Manuscript | Computed |
|---|---|---|
| det K, K⁻¹ mod 26 | 137 ≡ 7; matrix as printed | identical |
| x*, x₁–x₃, R, N* | (0.4, 0.6, 0.2, 0.8), …, 0.4, 3 | identical; ratio 3.26303 |
| Table 1 (15 cells) | as printed | identical, exactly and with mpmath |
| Table 2 | as printed | identical |
| Examples 1–11 | EKST, EXGK/OPFB, BMFO·POUT·WHRW, RIFA, (3,1,16,3), XDDG/IQFO, IZWT, D₁′ = diag(9,9,7,15), KROE/FKMU, WG, (17,1,8,17) | identical, including every intermediate value |
| Remark 6 | η_φ = 1/60, η_ψ = 1/130, N(η) = 5, 6; constant from block 6 | identical |
| Table 3 | 1: 8, 3: 14, 5: 9978; χ² ≈ 1.09×10⁵; p < 10⁻³⁰⁰ | identical counts; χ² = 109 472.9; log₁₀ p = −23 752.1 |
| Remark 8 | 0.3076 × 0.9172, 0.718 | 0.307617 × 0.917165; 0.717864 |
| Keyspace | 20160 × 6.10×10¹⁷ ≈ 1.23×10²², 73.4 bits | 20160 × 610 296 923 230 525 440 = 12 303 585 972 327 392 870 400; 73.381 bits |
| Prop. 16, p = 31 | ≈ 2^79.2 | 2^79.22 |
| Storage | 1616 / 202, 848 / 106, 456 / 57 | identical |
| Remark 21 | x*(T₁) = 2/3, x*(T₂) = 3/7, cycle 0.4773 / 0.5909, period 2 | identical (cycle exactly 21/44 and 13/22) |

## 3. Stochastic results: consistent, but not reproducible exactly

| Claim | Manuscript | This repository |
|---|---|---|
| Static solver recovers (K, v) | 1000/1000 | 1000/1000 |
| CD-Hill K̂ ≠ K | 1000/1000 | 1000/1000 |
| Singular K̂ | 732 (73.2%) | seed 1: 698 (69.8%); pooled 71.75%; reported count consistent (binomial p ≥ 0.01) |
| Invertible K̂ decrypting block 6 | 0 of 268 | 0 of 302 |
| Base key recovered | 0 | 0 (also: no round matrix K·D_n recovered) |
| Freezing median / 90th / max | 18 / 46 / 124 | seed 2: 19 / 48 / 158; ensemble mean ± SD: 18.8 ± 0.9 / 48.0 ± 1.4 / 127.7 ± 18.3; all three consistent |

Exact counts differ because the manuscript's script, sampling code and draw
order are unpublished; the seed alone does not determine them.

**Contribution (vi) and Data availability claim that the script "reproduces
every numerical value".** This is true of this repository for every
deterministic value, but not for the stochastic ones above. To make the
sentence literally true, replace the stochastic numbers with this script's
output (all values are in `results/kpa/kpa_summary.json` and
`results/freezing/freezing_summary.json`):

| Manuscript sentence (Sec. 6) | Replace with |
|---|---|
| "K̂ was singular in 732 trials … the remaining 268" | "K̂ was singular in 698 trials (69.8%) … the remaining 302" (seed 1) |
| "rates of 75.7% and 70.2%" (independent re-implementation) | "a pooled rate of 71.75% over 20 further seeds (20 000 trials; Wilson 99% CI 70.9–72.6%), against the theoretical 71.79% of Remark 8" |
| Freezing "median 18, 90th percentile 46, maximum 124" | "median 19, 90th percentile 48, maximum 158" (seed 2); optionally add the 20-seed means 18.8 / 48.0 / 127.7 |

Also: in Data availability, cite the repository release (tag and Zenodo DOI).
Specify the protocol details in docs/MATHEMATICAL_ASSUMPTIONS.md items 7–12
(re-seeding inside the six blocks, the sampling of the static shift v, the
conditioning on ΔP) and the exact freezing-time definition.

## 4. Clarifications recommended (not discrepancies)

1. **Remark 11.** For the Section 6.2 configuration A = (0.95/4)J, Ax depends
   only on the sum of the coordinates, so the rotation re-seed leaves the
   trajectory *exactly* unchanged, not "almost unchanged". This also explains
   why Table 3 is identical with re-seeding every 30 or 55 blocks (and with no
   re-seeding at all).
2. **Remark 11 and Section 7.** The remark suggests that the non-monotone
   extensions of Section 7 might restore uniformity. In an exploratory test,
   φ(x_{n,1}) takes only 4 values under ciphertext feedback (Section 5
   parameters, ε = 0.1) and 2 values under the Remark 21 switching variant,
   with χ² rejecting uniformity at log₁₀ p < −2000. Consider wording that
   makes no implicit uniformity promise for those extensions.
3. **Section 6.1 protocol.** Under Algorithm 1, re-seeding occurs inside the six
   enciphered blocks in 152 of 1000 trials (whenever N* < 6). State whether
   re-seeding was active. A sensitivity run without it gives 694 singular K̂
   and leaves every structural claim unchanged.
4. **Lemma 10.** The sign condition (x₁ ≥ x₀ or x₁ ≤ x₀) is necessary for
   non-diagonal A ≥ 0: a random search finds non-monotone coordinates without
   it. The lemma states this correctly; the closing sentence about at most 11
   and 25 changes per epoch should say it relies on the diagonal case or on the
   sign condition holding in each epoch.

## 5. Reviewer observations checked computationally

| Reviewer observation | Finding | Suggested action |
|---|---|---|
| Remark 8 shows "\|GL₄(Z₂)\|²/2¹⁶" | The source (.docx) formula is \|GL₄(Z₂)\|/2¹⁶ · \|GL₄(Z₁₃)\|/13¹⁶; the CRT factorisation holds exactly (`rem8.crt_factorisation`). The square is a PDF rendering artefact. | Check the typeset PDF; no change to the mathematics. |
| Prop. 26: proof writes c₄c₁c₂c₃, formula c₁c₂c₃c₄ | det D = a₁a₂a₃a₄ − c₁c₂c₃c₄, proved symbolically with SymPy over Z[a, c]; the general b × b formula is prod(a) + (−1)^{b+1} prod(c). | Add "(= c₁c₂c₃c₄ by commutativity)". |
| Exact \|GL₄(Z₁₃)\| | 610 296 923 230 525 440 = (13⁴−1)(13⁴−13)(13⁴−13²)(13⁴−13³) | Give the exact value or the product formula. |
| Example 11: state gcd(7, 30) = 1 | Verified (`ex11.gcd_7_30`). | Add "gcd(7, 30) = 1, so e = 7 is accepted." |
| Eq. (9): ln k < 0 | The exact evaluation uses k^m ≥ ε(1−k)/R, which relies on ln k < 0. | Add the note under eq. (9). |
| Lemma 2: x_j ≥ 0 | Lemma 2 is verified exactly by mapping all 16 vertices of the cube (sufficient for affine T). | Add "since x_j ∈ [0, 1] and A_ij ≥ 0". |
| Data availability placeholder | This repository supplies the URL; a DOI comes from the release (docs/RELEASE.md). | Insert the repository URL and the Zenodo DOI. |
| Security scope in abstract | Not a computational item. The README and docs/SECURITY_SCOPE.md state the scope explicitly. | Add one sentence to the abstract: "Resistance to the linear KPA does not imply IND-CPA or IND-CCA security." |

Items the reviewer raised that code cannot check (the reference [17] year,
ORCID labelling, e-mail domains, grammar, literature survey) are outside the
scope of this repository.
