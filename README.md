# A Contraction-Driven Dynamic Hill Cipher with Modular Extensions

Reference implementation and reproducibility package for the manuscript
*"A contraction-driven dynamic Hill cipher with modular extensions"* by
U. R. Ramachandruni, S. Veladi, V. Bonuga and T. Thota.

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
- **`tests/`**: 131 pytest unit tests.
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

**192 checks: 171 PASS, 3 DISCREPANCY, 0 FAIL, 18 INFO.** The authoritative list is
[results/verification_report.md](results/verification_report.md).

| Manuscript item | Outcome |
|---|---|
| Base key, K⁻¹, Section 5 trajectory, N* = 3 | PASS (exact) |
| Table 1 (15 horizons), Table 2 (round keys) | PASS (exact; independent 60-digit mpmath check) |
| Examples 1–11 (all intermediate values, ciphertexts, decryptions) | PASS (exact) |
| Remark 6 (η values, freezing at block 6) | PASS (exact) |
| Table 3 counts 8 / 14 / 9978, χ² ≈ 1.09×10⁵, p < 10⁻³⁰⁰ | PASS (exact counts; log₁₀ p = −23 752) |
| KPA: static recovery 1000/1000; CD-Hill K̂ ≠ K, 0 decryptions, 0 key recoveries | PASS (exact) |
| KPA: 732 singular K̂ (73.2%) | PASS (statistically consistent; our seed 1 gives 698, pooled rate over 20 000 trials is 0.7175) |
| Remark 8: singular probability 0.718 | PASS (exact 0.71786; pooled experiment 0.7175, binomial p = 0.91) |
| KPA re-implementation rates 75.7% / 70.2% | **DISCREPANCY** for 75.7% (binomial p = 0.0055 vs pooled rate); PASS for 70.2% |
| Freezing median 18, 90th percentile 46, maximum 124 | PASS (statistically consistent with 20 replication seeds) |
| Keyspace (20160, 6.10×10¹⁷, 1.23×10²², 73.4 bits, 2^79.2), storage | PASS (exact) |
| Propositions 3, 4, 5, 7, 13, 15, 18, 20, 24, 26, 27, 29; Lemmas 2, 10 | PASS (property checks; Prop. 26 proved symbolically) |
| Sec. 7.8: "the layer removes per-block linearity" | **DISCREPANCY**: exponent e_n ≡ 1 (identity map) when x_{n,1} < 1/(p−2) or x_{n,1} = 1 |
| Sec. 7.10 richest instantiation over GF(257), both variants (7.4 or 7.5) | PASS with g(c) = c/p (exact round trips, iterates stay in X) |
| Table 5: feedback (7.3) composes with GF(p) (7.2) under Definition 17 | **DISCREPANCY**: g(c) = c/26 breaks Prop. 18 over GF(257); every instance leaves the cube |

Each discrepancy, with a possible explanation and a recommended correction, is in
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
| 7.10 | Composition (Table 5) | `cdhill/extensions/composed.py` (`ComposedSchedule`) + `verification/v10_composition.py` |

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
- **Manuscript seeds.** The manuscript states seeds 1 (KPA) and 2 (freezing), but
  its script and random-draw order are not published. Its exact trial-level
  counts therefore cannot be reproduced, and the stochastic claims are compared
  statistically using criteria fixed in advance (see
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
