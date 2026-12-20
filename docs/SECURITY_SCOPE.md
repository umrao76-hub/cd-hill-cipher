# Security scope and limitations

This is research code that reproduces a mathematical construction. It is
**not** a secure cipher and must not be used to protect real data.

## What the experiments show

- **Classical linear known-plaintext attack (Proposition 7).** The attack that
  breaks the static Hill cipher, solving K̂ = ΔC·ΔP⁻¹ from b+1 pairs, fails
  against CD-Hill in every trial: K̂ ≠ K, and no invertible K̂ decrypts a
  further block. Identity (10), K̂ = K + EΔP⁻¹, is verified exactly in every
  trial.

## What they do not show

- **No IND-CPA, IND-CCA or semantic-security claim.** Defeating one specific
  linear attack says nothing about chosen-plaintext, chosen-ciphertext or
  distinguishing attacks. No reduction to a hard problem is given.
- **No resistance to scheme-aware attacks.** An attacker who knows the scheme
  need not use the single-key solver. By Proposition 5(b) and Lemma 10 the round
  keys take few values per epoch and eventually freeze. In this repository's
  freezing experiment (no re-seeding) the key is constant from a median of
  block 19 onward. Such attacks are not analysed here.
- **The monotone key-stream limitation is not resolved.** For non-negative
  contractions the quantised key stream is monotone within each re-seeding
  epoch (Lemma 10) and therefore not uniform. Table 3 is reproduced exactly:
  only three of the twelve units ever appear, and log₁₀ p ≈ −23 752. For
  A = cJ the rotation re-seed leaves the trajectory *exactly* unchanged.
- **The extensions do not by themselves produce a uniform key stream.** In an
  exploratory frequency test (`results/keystream/keystream_exploratory.csv`,
  not a manuscript claim), φ(x_{n,1}) takes only 4 values under ciphertext
  feedback (ε = 0.1, Section 5 parameters) and 2 values under the Remark 21
  switching variant. Every configuration tested rejects uniformity
  decisively. No NIST SP 800-22 evaluation has been run, and none would be
  meaningful for these generators.
- **The power-map layer is not always nonlinear.** Under Definition 28 the
  exponent is 1 (mod p−1) whenever x_{n,1} < 1/(p−2) or x_{n,1} = 1. The layer
  is then the identity and that block is affine; over GF(3) it is always the
  identity. The revised Proposition 29 and Section 7.8 state this explicitly.
  Non-identity exponents are non-additive, but that establishes no formal
  security, and at best the layer multiplies the cost of a per-block linear
  attack by φ(p−1).
- **Composition is tested for correctness only.** With g_m(c) = c/m the
  feedback extension keeps the state in the cube for every modulus (revised
  Proposition 18), and the repository's joint tests of feedback with switching
  or adaptive re-seeding pass round trips over GF(257). No security property of
  any composition is claimed; the manuscript lists the unified GF(257) product
  cipher as future work.
- **Keyspace** (≈ 73.4 bits for K) is well below modern standards. The
  contraction parameters add secret material whose effective entropy is not
  quantified.
- **No side-channel or implementation security.** The code favours exactness
  and readability over constant-time behaviour.

Any claim of practical security would need, at minimum, a formal IND-CPA
analysis, an analysis of scheme-aware attacks that exploit freezing, and
statistical evaluation of a modified generator whose key stream is shown to be
uniform. All of these are future work (manuscript Section 8.2).
