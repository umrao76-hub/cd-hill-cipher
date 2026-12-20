# Creating a versioned research release

A tagged release freezes the exact code and results that the manuscript cites.
Archiving it on Zenodo gives it a citable DOI for the Data availability
statement.

## 1. Before tagging

```bash
python -m venv .venv-release && . .venv-release/bin/activate   # Windows: .venv-release\Scripts\activate
pip install -r requirements-lock.txt
python verify_cd_hill.py --with-tests        # must end with FAIL=0
git status --short                           # only results/environment.json and results/run_log.txt may differ
```

Then:

- Set `__version__` in `cdhill/__init__.py`, `version` in `pyproject.toml` and
  `version` / `date-released` in `CITATION.cff` to the new version (e.g. `1.0.0`).
- Add an entry to `CHANGELOG.md`.
- Commit the regenerated `results/` together with the version bump.

## 2. Connect Zenodo (once, before the first release)

1. Sign in at https://zenodo.org with the GitHub account that owns the repository.
2. Open *Account → GitHub*, find `cd-hill-cipher` and switch it **On**.

Zenodo now archives every GitHub release automatically and mints a DOI for it,
plus a "concept DOI" that always resolves to the latest version.

## 3. Tag and publish

```bash
git tag -a v1.0.0 -m "CD-Hill reproducibility package v1.0.0 (manuscript submission)"
git push origin v1.0.0
```

On GitHub open *Releases → Draft a new release*, choose tag `v1.0.0`, title it
"v1.0.0: reproducibility package for the CD-Hill manuscript", paste the summary
line from `results/verification_report.md` (PASS/DISCREPANCY/FAIL counts) into
the notes, and publish. With the GitHub CLI:

```bash
gh release create v1.0.0 --title "v1.0.0: CD-Hill reproducibility package" \
  --notes-file CHANGELOG.md
```

## 4. After Zenodo mints the DOI

- Add the DOI to `CITATION.cff` (`doi:` field and an `identifiers` entry) and to
  the README badge line, and commit it as a patch release (`v1.0.1`) or as part
  of the next release.
- In the manuscript's Data availability section, replace
  "[repository URL / DOI to be inserted]" with
  `https://github.com/umrao76-hub/cd-hill-cipher` and the version DOI
  (cite the *version* DOI for the exact code used, not the concept DOI).
- Authors should add their ORCID iDs to `CITATION.cff` (the `orcid:` field for
  each author). They are omitted for now because the manuscript's title-page
  assignment of ORCIDs to authors is ambiguous, as the reviewer noted.

## 5. Versioning policy

- **MAJOR**: a change to the cipher definition or the experiment protocol that
  changes any result.
- **MINOR**: new analyses or checks; existing results unchanged.
- **PATCH**: documentation, metadata or refactoring with byte-identical results.

Each release must ship the `results/` directory produced by its own code.
