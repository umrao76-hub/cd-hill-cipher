# A Contraction-Driven Dynamic Hill Cipher with Modular Extensions

Reference implementation and reproducibility package for the manuscript
*"A contraction-driven dynamic Hill cipher with modular extensions"* by
U. R. Ramachandruni, S. Veladi, V. Bonuga and T. Thota. The comparisons follow
the revised manuscript (CD_Hill_cipher_Final_Reviewer_Revised); values the first
submission reported differently are kept as a historical record.

The CD-Hill cipher is a Hill cipher whose per-block key comes from iterating an
affine Banach contraction on the cube [0,1]⁴. The trajectory is quantised into
an invertible diagonal round key and an additive shift, so each block is still a
single modular matrix–vector product: `C_n = K D_n P_n + v_n (mod 26)`.

This repository contains:

- **`cdhill/`**: the cipher (Algorithms 1–2), all eight extensions of Section 7,
  the linear known-plaintext attack, key-stream and freezing analyses, and the
  keyspace arithmetic. Trajectories use exact rational arithmetic and matrix
  operations use exact modular arithmetic throughout.
- **`verify_cd_hill.py`**: the master script. It recomputes every number in the
  manuscript, compares each with the reported value and writes PASS / FAIL /
  DISCREPANCY reports, data files and figures.
- **`tests/`**: 170 pytest unit tests.
- **`results/`**: the committed output of a full run. Re-running the script
  regenerates it byte for byte; see [Reproducibility](#reproducibility).

> **Security scope.** Resistance to the *classical linear* known-plaintext
> attack (Proposition 7) does **not** establish IND-CPA, IND-CCA, semantic
> security or any other general security notion. The base scheme's key stream
> is **provably non-uniform** (Lemma 10), and this repository does **not**
> claim that this monotone key-stream limitation has been resolved. See
> [docs/SECURITY_SCOPE.md](docs/SECURITY_SCOPE.md). Do not use this code to
> protect real data.

## Quick start

```bash
git clone https://github.com/umrao76-hub/cd-hill-cipher.git
cd cd-hill-cipher
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python verify_cd_hill.py --with-tests
```

A full run takes about 3 minutes on a laptop. `--quick` uses smaller replication
ensembles (about 1 minute); its statistical checks are less precise, so the
reported results come from the full mode. The script exits with status 1 if any
check FAILs.

To reproduce with the exact package versions used for the committed results, run
`pip install -r requirements-lock.txt` instead.

## Results at a glance (full mode)

**221 checks: 195 PASS, 0 DISCREPANCY, 0 FAIL, 26 INFO.** The authoritative list is
[results/verification_report.md](results/verification_report.md).

| Manuscript item (revised) | Outcome |
|---|---|
| Base key, K⁻¹, Section 5 trajectory, N* = 3 | PASS (exact) |
| Table 1 (15 horizons), Table 2 (round keys) | PASS (exact; independent 60-digit mpmath check) |
| Examples 1–11 (all intermediate values, ciphertexts, decryptions) | PASS (exact) |
| Remark 6 (η values, freezing at block 6) | PASS (exact) |
| Table 3 counts 8 / 14 / 9978, χ² ≈ 1.09×10⁵, p < 10⁻³⁰⁰ | PASS (exact counts; log₁₀ p = −23 752) |
| Sec. 6.1 KPA, seed 1: static recovery 1000/1000; K̂ ≠ K; 698 singular / 302 invertible; 0 decryptions; 0 key recoveries; 152 re-seeds within six blocks; 694 singular without re-seeding | PASS (exact) |
| Sec. 6.1 pooled: 14 350 / 20 000 = 71.75%, 99% Wilson 70.9–72.6% | PASS (exact; binomial agreement with Remark 8's 0.717864, p = 0.91) |
| Sec. 6.2 freezing, seed 2: median 19, 90th percentile 48, maximum 158 | PASS (exact); Prop. 5(b) bound never violated in 21 000 instances |
| Remark 11: rotation leaves A = cJ trajectories unchanged; feedback and switching streams reject uniformity | PASS |
| Keyspace (20160, exact \|GL₄(Z₁₃)\| = 610296923230525440, 1.23×10²², 73.4 bits, 2^79.2), storage | PASS (exact) |
| Revised Prop. 18: g_m(c) = c/m keeps the state in [0,1]^d for every modulus | PASS (m ∈ {26, 3, 29, 31, 37, 257}, d ∈ {2, 3, 4, 5, 8}; bound, adversarial runs, round trips) |
| Revised Prop. 29 / Sec. 7.8: identity exactly when e ≡ 1 (mod p−1), i.e. x_{n,1} < 1/(p−2) or x_{n,1} = 1; otherwise non-additive | PASS (exhaustive over GF(p), p ≤ 257; correct decryption in both kinds of block) |
| Prop. 27: 3^d bound | PASS |
| Propositions 3, 4, 5, 7, 13, 15, 20, 24, 26; Lemmas 2, 10 | PASS (property checks; Prop. 26 proved symbolically) |

First-submission discrepancies, kept as historical records (status INFO,
`hist.*`): the 75.7% re-implementation rate (binomial p = 0.0055 against the
pooled rate), the claim that the power map makes every block nonlinear, and
feedback composability over GF(257) under g(c) = c/26. The revision withdrew or
corrected each of them. The unreproducible but statistically consistent values
732 / 268 and 18 / 46 / 124 were replaced by this implementation's seeded output.

**Not resolved, and not claimed to be:** the monotone key-stream limitation
(Lemma 10, Table 3) is retained as an acknowledged research limitation; see
[docs/SECURITY_SCOPE.md](docs/SECURITY_SCOPE.md).

Each discrepancy (current or historical), with an explanation and a recommended or applied correction, is in
[results/discrepancies.md](results/discrepancies.md) (generated) and
[docs/MANUSCRIPT_CORRECTIONS.md](docs/MANUSCRIPT_CORRECTIONS.md) (written analysis,
which also covers the reviewer's observations).

### Figures

| | |
|---|---|
| ![convergence](results/figures/fig1_contraction_convergence.png) | ![keystream](results/figures/fig2_keystream_distribution.png) |
| ![singularity](results/figures/fig3_singularity_rates.png) | ![freezing](results/figures/fig4_freezing.png) |

More figures (coordinate trajectories, key-stream staircases) are in
[results/figures/](results/figures/). Each is saved as PNG (300 dpi) and SVG.

## Repository layout

```
cdhill/                     library
  modular.py                exact Z_m linear algebra (Bareiss determinant, adjugate inverse, |GL_n|)
  contraction.py            affine contractions, exact shared-denominator iteration
  quantizers.py             phi, psi (eqs. 3-4) and the GF(p) quantizers
  horizons.py               N(eps), N*, eta, freezing bounds (Prop. 5), exact
  cipher.py                 CD-Hill cipher: schedules, round-key builders, power-map layer
  kpa.py                    linear KPA solver, identity (10), Section 6.1 experiment
  keystream.py              key-stream distribution and freezing analysis (Section 6.2)
  keyspace.py               keyspace and storage arithmetic (Sections 6.3, 6.5)
  stats.py                  chi-square (log-space p-values), binomial tests
  extensions/               the eight Section 7 extensions, one module each, and
                            composed.py (Sec. 7.10: feedback + switching + adaptive re-seeding)
  paper_inputs.py           manuscript INPUT parameters (keys, contractions, seeds)
  reported.py               manuscript REPORTED values, used only for comparison
  report.py                 check records and report writers
verification/               v01..v08 and v10 verification modules, v09 figures
tests/                      pytest suite
verify_cd_hill.py           master script
results/                    generated reports, CSV/JSON data, figures, checksums
docs/                       reproducibility, assumptions, protocol, security scope,
                            manuscript corrections, release instructions
```

The eight extensions map to modules as follows:

| Sec. | Extension | Module |
|---|---|---|
| 7.1 | Coupled contractions | `cdhill/extensions/coupled.py` |
| 7.2 | Prime-field family H_p | `cdhill/extensions/prime_field.py` |
| 7.3 | Ciphertext-feedback perturbation | `cdhill/extensions/feedback.py` |
| 7.4 | Multi-contraction switching | `cdhill/extensions/switching.py` |
| 7.5 | Adaptive re-seeding | `cdhill/extensions/adaptive_reseed.py` |
| 7.6 | Full-matrix round keys | `cdhill/extensions/full_matrix.py` + `cipher.BidiagonalRoundKey` |
| 7.7 | Higher-dimensional (b×b) | `cdhill/extensions/higher_dim.py` (the core cipher works for any b) |
| 7.8 | Power-map substitution | `cdhill/extensions/power_map.py` + `cipher.PowerMapLayer` |
| 7.10 | Composition (Table 5) | `cdhill/extensions/composed.py` (`ComposedSchedule`) + `verification/v10_composition.py`: joint *correctness* tests only (the manuscript lists joint operation as pending) |

## Using the library

```python
from fractions import Fraction as F
from cdhill import CDHillCipher

K  = ((3, 4, 1, 2), (1, 5, 2, 1), (0, 2, 7, 3), (4, 1, 3, 6))
A  = [[F(1, 2) if i == j else 0 for j in range(4)] for i in range(4)]
b  = ["0.2", "0.3", "0.1", "0.4"]        # strings -> exact rationals
x0 = [0, 0, 0, 0]

c = CDHillCipher.base(K, A, b, x0)       # re-seeds every N* = 3 blocks (Algorithm 1)
c.encrypt_text("MEETMEATNOON")           # 'BMFOPOUTWHRW'  (Example 3)
c.decrypt_text("BMFOPOUTWHRW")           # 'MEETMEATNOON'
```

Python `float` parameters are rejected on purpose, because `0.1` as a float is
not 1/10. Pass strings or `Fraction`s.

## Reproducibility

- **Determinism.** Every random draw uses `random.Random(seed)` (Mersenne
  Twister), which gives the same stream on every platform and Python version.
  All seeds are listed in [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) and
  written to `results/environment.json`.
- **Exactness.** No floating-point value enters a trajectory, a quantizer or a
  modular computation. Floats appear only in reported summary statistics and in
  plots.
- **Checksums.** `results/SHA256SUMS.txt` lists hashes of every generated file.
  After a full run, `git diff --stat results/` should show only
  `environment.json` (which records your platform and timings) and
  `run_log.txt`.
- **No hard-coded outputs.** Every computed value comes from running the
  algorithms on the inputs in `cdhill/paper_inputs.py`. The manuscript's numbers
  in `cdhill/reported.py` are read only by the comparison functions.
- **Seeded experiments.** The revised manuscript reports the seeded output of
  this implementation (seed 1 for the KPA, seed 2 for freezing, 20 further
  seeds for the pooled rate), so those numbers are compared exactly. An exact
  match confirms the documented protocol, not an independent replication; the
  binomial tests against Remark 8 supply the statistical evidence (see
  [docs/VERIFICATION_PROTOCOL.md](docs/VERIFICATION_PROTOCOL.md)).

Tested with Python 3.14.2 on Windows 11; requires Python ≥ 3.10. Dependency
versions are in [requirements-lock.txt](requirements-lock.txt).

## Documentation

- [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md): environment, seeds, outputs, runtime
- [docs/MATHEMATICAL_ASSUMPTIONS.md](docs/MATHEMATICAL_ASSUMPTIONS.md): every interpretation choice where the manuscript is silent
- [docs/VERIFICATION_PROTOCOL.md](docs/VERIFICATION_PROTOCOL.md): status semantics and statistical criteria
- [docs/SECURITY_SCOPE.md](docs/SECURITY_SCOPE.md): what is and is not claimed
- [docs/MANUSCRIPT_CORRECTIONS.md](docs/MANUSCRIPT_CORRECTIONS.md): discrepancies, explanations, recommended corrections
- [docs/RELEASE.md](docs/RELEASE.md): how to cut a versioned research release and get a DOI

## Citation

See [CITATION.cff](CITATION.cff). GitHub shows a "Cite this repository" button
generated from that file.

## License

MIT; see [LICENSE](LICENSE).
