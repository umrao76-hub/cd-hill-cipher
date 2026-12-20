# Reproducibility

## One command

```bash
pip install -r requirements.txt        # or requirements-lock.txt for the exact versions
python verify_cd_hill.py --with-tests
```

| Option | Effect |
|---|---|
| (none) | Full run: all modules, 20 replication seeds, figures (about 3 min) |
| `--quick` | 5 replication seeds and smaller Monte Carlo samples (about 1 min). Statistical checks are less precise and may differ from the full run. |
| `--with-tests` | Runs `pytest tests/` first |
| `--outdir DIR` | Writes results to DIR instead of `results/` |
| `--modules v01_base_cipher v07_keyspace` | Runs only the named modules (no figures) |
| `--skip-figures` | Skips figure generation |

Exit status is 0 when no check FAILs and 1 otherwise.

## Environment used for the committed results

| Item | Value |
|---|---|
| Python | 3.14.2 (CPython), Windows 11 |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| sympy | 1.14.0 |
| mpmath | 1.3.0 |
| matplotlib | 3.11.2 |
| pytest | 9.2.0 |

`results/environment.json` records the versions found at run time. The code uses
only standard-library features available from Python 3.10.

What each dependency is used for:

- **Standard library only** (`fractions`, `math`, `random`): all cipher
  arithmetic, trajectories, quantizers, horizons and experiments.
- **SymPy**: symbolic proof of Proposition 26 and, in the tests, independent
  cross-checks of determinants and modular inverses.
- **mpmath**: independent 60-digit evaluation of eq. (9), and χ² p-values far
  below 10⁻³⁰⁰ (log-space incomplete gamma).
- **SciPy**: exact binomial tests and a χ² cross-check.
- **NumPy**: percentiles.
- **matplotlib**: figures.

## Random seeds

All random draws use `random.Random(seed)` (Mersenne Twister). Its output for a
given seed is the same on every platform and Python 3 version.

| Purpose | Seed(s) | Source |
|---|---|---|
| Section 6.1 KPA experiment (1000 trials) | 1 | stated in the manuscript |
| Section 6.2 freezing experiment (1000 instances) | 2 | stated in the manuscript |
| Replication ensemble for both experiments | 101–120 (full), 101–105 (quick) | this repository |
| Random instances for the bound (2) and Prop. 5(a) checks | 20261 | this repository |
| Lemma 2, Props 3–4, Lemma 10 checks | 20262 | this repository |
| Remark 8 Monte Carlo (200 000 random matrices) | 20263 | this repository |
| Exploratory key-stream comparison | 20264 | this repository |
| Extension property tests | 20265 | this repository |
| Composition tests (Sec. 7.10, Table 5) | 20266 | this repository |

The manuscript's seeds are reused, but its draw order and sampling code are
unknown, so its individual trials cannot be regenerated. The draw order used
here is documented in `cdhill/kpa.py::run_trial`: K, then (a, b, x0), then the
static shift v, then the plaintexts.

## Outputs (`results/`)

| File | Content |
|---|---|
| `verification_report.{md,txt,csv,json}` | Every check: id, manuscript location, reported value, computed value, criterion, status |
| `discrepancies.md` | DISCREPANCY/FAIL checks with explanation and recommended correction |
| `tables/table1_reseed_horizon.csv` | Table 1 with the real-valued ratio, exact N* and mpmath N* |
| `tables/table2_round_keys.json` | x_n, D_n, v_n for n = 1..12 (Section 5, no re-seeding) |
| `kpa/kpa_trials_seed1.csv` | 1000 trial-level records (main run) |
| `kpa/kpa_trials_seed1_noreseed.csv` | The same trials without re-seeding (sensitivity analysis) |
| `kpa/kpa_ensemble_summary.csv` | Aggregates for each replication seed |
| `kpa/kpa_summary.json` | Aggregated results, pooled rate, Wilson 99% interval |
| `keystream/` | Table 3 counts, χ², exploratory comparison (explicitly not a manuscript claim) |
| `freezing/` | Freezing block for each instance (seed 2), ensemble summaries |
| `keyspace/keyspace.json` | Exact group orders, Remark 8 factors, storage |
| `extensions/extensions_summary.json` | Prop. 13 checks, Prop. 26 symbolic determinant, power-map data |
| `extensions/composition_summary.json` | Joint-correctness tests over GF(257) (repository only) and the first-submission g(c) = c/26 regression |
| `data/convergence.csv` | Data behind Figure 1 |
| `figures/*.png, *.svg` | Figures 1–4 |
| `environment.json` | Platform, versions, seeds, module runtimes |
| `run_log.txt` | Console log |
| `SHA256SUMS.txt` | Hashes of all deterministic outputs |

## Checking that a re-run matches the committed results

After a full run in a clean checkout:

```bash
git status --short results/     # expect only environment.json and run_log.txt to change
```

Or compare checksums directly:

```bash
sha256sum -c results/SHA256SUMS.txt      # run from inside results/ (Linux/macOS)
```

PNG and SVG files are written without timestamps. If a different matplotlib or
FreeType version changes the figure bytes, only the figure hashes differ. Every
CSV, JSON and report file depends only on the code and the seeds.
