# Mathematical assumptions and interpretation choices

This file lists every place where the implementation had to choose an
interpretation the manuscript does not fix explicitly. Each choice is the most
literal reading of the manuscript's definitions and algorithms. No choice was
tuned to make a result match.

## Arithmetic

1. **Exact rationals.** Every parameter written as a decimal in the manuscript
   (e.g. b = (0.2, 0.3, 0.1, 0.4)) is the exact rational it denotes (1/5,
   3/10, ...). Trajectories are computed in Q with no rounding. A point is
   stored as integer numerators over one shared denominator, so iterating
   x ← Ax + b needs only integer arithmetic (`cdhill/contraction.py`). Floats
   are rejected as inputs.
2. **Quantizer boundaries.** Cells are left-closed, as the manuscript defines
   them: φ-cell j is [j/12, (j+1)/12), and φ(1) = u₁₁ = 25 because of the
   `min(·, 11)` cap. ψ(1) = ⌊26⌋ mod 26 = 0. Floors are computed with integer
   division, so a coordinate exactly on a boundary is classified exactly.
3. **Modular inverses modulo 26** come from the integer adjugate
   (A⁻¹ = det(A)⁻¹ · adj(A) mod m), which is valid for composite moduli. The
   determinant uses the fraction-free Bareiss algorithm over Z.
4. **Equation (9)** is evaluated exactly via N(ε) = max{m ∈ Z : k^m ≥ ε(1−k)/R}.
   This is equivalent to the logarithmic formula because ln k < 0. It is
   cross-checked against a 60-digit mpmath evaluation.

## Algorithms 1 and 2

5. **Order of operations** follows Algorithm 1 literally: contraction step,
   quantise, encrypt, increment the counter, then re-seed by rotation when
   `cnt ≥ N*`. Block n uses x_n = T(x_{n−1}); the seed x₀ itself is never
   quantised.
6. **Degenerate horizons.** If R = ‖x₁ − x₀‖∞ = 0 (x₀ is the fixed point) or
   N* < 1, the operational horizon is max(1, N*), i.e. re-seed after every
   block. This affects none of the manuscript's examples.
7. **Re-seeding during the KPA experiment.** As the revised Section 6.1
   states, re-seeding follows Algorithm 1: the main run re-seeds every
   max(1, N*) blocks, which happens inside the six blocks in 152 of 1000 trials
   (checked exactly, `kpa.reseed_within_6`). The sensitivity run without
   re-seeding, on the same random stream, gives 694 singular K̂ instead of 698,
   with every structural claim unchanged (`kpa.no_reseed_singular`).

## Random sampling (Sections 6.1 and 6.2)

8. **Uniform draws on a rational grid.** a_i ~ U(0.3, 0.95), b_i ~ U(0, 1−k)
   and x₀ ~ U([0,1]⁴) are drawn uniformly from grids of resolution 10⁻⁶
   (`lo + (hi − lo)·j/10⁶`, j uniform in {0, …, 10⁶}). This keeps the arithmetic
   exact. It differs from a continuous uniform by at most 10⁻⁶ per parameter,
   far below the cell widths 1/12 and 1/26.
9. **K uniform on GL₄(Z₂₆)** by rejection sampling of uniform matrices, as stated.
10. **Plaintexts.** P₀..P₄ are redrawn together until ΔP is invertible mod 26;
    P₅ is drawn independently and unconditioned. The revised Section 6.1 says
    "six random plaintext blocks P₀, …, P₅ were drawn, conditioned on
    ΔP ∈ GL₄(Z₂₆)"; because ΔP involves only P₀..P₄, the two descriptions give
    the same distribution. (They consume the random stream differently, so the
    seeded counts refer to this implementation's draw order: K, (a, b, x₀),
    static v, P₀..P₄ with rejection, P₅.) The KPA uses this repository's exact
    integer arithmetic; SymPy is used only for the symbolic proof of
    Proposition 26.
11. **Static affine cipher.** Its shift v is drawn uniformly from Z₂₆⁴; it uses
    the same K as the CD-Hill trial.
12. **Decryption check.** "Decrypted the sixth block correctly" means
    K̂⁻¹(C₅ − v̂) = P₅, with v̂ = C₀ − K̂P₀, applied only when K̂ is invertible.

## Freezing (Section 6.2)

13. **Freezing block F** is the first block n ≥ 1 such that (D_m, v_m) = (D_n, v_n)
    for all m ≥ n (the block of the last key change; F = 1 if the key never
    changes). This matches Remark 6 ("constant from block 6 on").
14. **Computing F exactly.** Iteration stops at max(N(η_φ), N(η_ψ)) + 1 + 64
    blocks. Proposition 5(b) guarantees that nothing changes after
    max(N(η_φ), N(η_ψ)), and the extra 64-block window confirms it empirically.
    If the fixed point lies exactly on a cell boundary (η = 0; this happened in
    0 of 21 000 instances), monotonicity (Lemma 10) determines the eventual
    cell instead.
15. The same random draw order as the KPA experiment is used (K is drawn but
    does not affect (D_n, v_n)).

## Extensions

16. **Example 5 / Example 11 trajectory.** The manuscript gives
    x₁ = (0.10, 0.15, 0.05, 0.20) without restating the contraction. The
    Example 4 contraction (A = J/10, b = x₁, x₀ = 0) is used. Any contraction
    with x₀ = 0 and b = x₁ gives the same x₁.
17. **Feedback (Def. 17, revised Prop. 18).** x₁ = T(x₀) (there is no C₀);
    x_{n+1} = T(x_n) + ε g_m(C_n) with g_m(c) = c/m, where m is the cipher modulus
    (26 for Z₂₆, p for GF(p)) and cᵢ the canonical representatives 0 ≤ cᵢ ≤ m − 1.
    The admissibility condition 0 < ε ≤ 1 − k − max bᵢ is enforced for every m;
    a feedback schedule whose modulus differs from the cipher's is refused.
18. **Adaptive re-seeding (Def. 22), timing.** Block n is enciphered with the key
    from x_n; τ_n is then evaluated on x_n and, if it is 0, block n+1 uses
    T(rotate(x_n)). Under this reading, the "new round-key material D₁′" of
    Example 8 is the key of block 2.
19. **Full-matrix round key (Def. 25).** The shift v_n is c = ψ(x_n), as in
    Example 9. For b ≠ 4 the corner entry c_b sits in position (b, 1).
20. **Switching (Def. 19)** and the other extension schedules have no re-seeding
    unless a horizon is passed explicitly.
21. **Power map (Def. 28).** The exponent incrementation is unbounded (e may
    reach p). The selected e is the first integer ≥ e₀ coprime to p − 1.
22. **Composition (Sec. 7.10).** `ComposedSchedule` combines 7.3, 7.4 and 7.5
    in this order within a step: the selector s_n is read from the current
    state, the selected map is applied, the pending feedback εg(C_{n−1}) is
    added, block n is enciphered, then the adaptive trigger τ_n and the hard
    horizon N* decide whether to rotate. With a single extension enabled the
    schedule reproduces the stand-alone one exactly. Under switching, ε must
    satisfy the Proposition 18 bound for *both* maps.
23. **First-submission feedback rule.** The first submission used g(c) = c/26
    for every modulus, which is not admissible over GF(p) for p > 27. It is kept
    only as an explicit override (`divisor=26`, `enforce_bound=False`) for the
    regression test and the historical record `hist.table5_feedback_gfp`.
24. **Joint-correctness tests (repository only).** b = 5, p = 257; every A_ij
    drawn from {0.010, …, 0.140} (fully coupled, row sums ≤ 0.705), bᵢ ≤ 0.6(1 − k);
    common gain ε = min over the maps of 1 − k − max bᵢ; horizon N* from the first
    map with δ_φ = 1/(p − 1); M = 3; full-matrix round keys over GF(257) and the
    power map. The revised manuscript lists joint operation as pending; these
    tests establish correctness only.
25. **Power map (revised Prop. 29).** "Admissible" exponents are the e reachable
    by Definition 28, 1 ≤ e ≤ p with gcd(e, p − 1) = 1. The identity/non-identity
    classification is checked exhaustively over GF(p) for p ∈ {3, 5, 7, 11, 13,
    31, 257}.
