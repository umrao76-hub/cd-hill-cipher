# Changelog

## v1.0.0 (2026-12-20)

First public release of the reproducibility package.

- Exact-arithmetic implementation of the CD-Hill cipher (Algorithms 1–2) and all
  eight Section 7 extensions.
- `verify_cd_hill.py` reproduces every worked example (1–11), Tables 1–3, Remark 6,
  Remark 8, the 1000-trial linear KPA experiment, the key-stream distribution and
  freezing analyses, and the keyspace and storage arithmetic.
- Full-mode result: 192 checks, 171 PASS, 3 DISCREPANCY, 0 FAIL, 18 INFO
  (see `results/discrepancies.md` and `docs/MANUSCRIPT_CORRECTIONS.md`).
- Section 7.10 / Table 5 composition: `cdhill/extensions/composed.py`
  (`ComposedSchedule`: feedback + switching + adaptive re-seeding) and
  `verification/v10_composition.py`, which builds the paper's GF(257)
  "richest instantiation" in both variants and checks Proposition 18 over GF(p).
  New discrepancy D3: Definition 17's g(c) = c/26 does not compose with GF(p).
- `feedback.sufficient_gain_bound` / `worst_case_coordinate` take the alphabet
  size and the feedback divisor.
- 131 pytest unit tests.
