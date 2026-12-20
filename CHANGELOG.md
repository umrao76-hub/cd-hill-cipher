# Changelog

## v1.0.0 (2026-12-20)

First public release of the reproducibility package.

- Exact-arithmetic implementation of the CD-Hill cipher (Algorithms 1–2) and all
  eight Section 7 extensions.
- `verify_cd_hill.py` reproduces every worked example (1–11), Tables 1–3, Remark 6,
  Remark 8, the 1000-trial linear KPA experiment, the key-stream distribution and
  freezing analyses, and the keyspace and storage arithmetic.
- Full-mode result: 185 checks, 167 PASS, 2 DISCREPANCY, 0 FAIL, 16 INFO
  (see `results/discrepancies.md` and `docs/MANUSCRIPT_CORRECTIONS.md`).
- 112 pytest unit tests.
