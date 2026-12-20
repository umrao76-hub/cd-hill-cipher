# Changelog

## v1.0.0 (2026-12-20)

Synchronised with the revised manuscript (CD_Hill_cipher_Final_Reviewer_Revised).

- `cdhill/reported.py`: revised values (`REPORTED`); first-submission values kept
  in `ORIGINAL_SUBMISSION` and re-checked as `historical` records (`hist.*`).
- Sec. 6.1 / 6.2: the seeded counts (698 / 302, 152, 694, pooled 14 350 / 20 000,
  Wilson 70.9–72.6%, freezing 19 / 48 / 158) are compared exactly; trial-level
  protocol conformance check `kpa.protocol`.
- Revised Prop. 18: `FeedbackSchedule(modulus=m)` uses g_m(c) = c/m; verified for
  m ∈ {26, 3, 29, 31, 37, 257} and d ∈ {2, 3, 4, 5, 8}; ciphers refuse a feedback
  modulus that differs from theirs.
- Revised Prop. 29: identity exactly for e ≡ 1 (mod p−1), non-additive otherwise;
  correctness verified in both kinds of block.
- New checks: exact |GL₄(Z₁₃)|, Prop. 27 3^d bound, Remark 11 claims.
- Regression tests for the first submission's formulations and for the
  monotone key-stream limitation (`tests/test_revised_manuscript.py`).
- Figures 3 and 4 show the revised values and mark the withdrawn ones.

First public release of the reproducibility package.

- Exact-arithmetic implementation of the CD-Hill cipher (Algorithms 1–2) and all
  eight Section 7 extensions.
- `verify_cd_hill.py` reproduces every worked example (1–11), Tables 1–3, Remark 6,
  Remark 8, the 1000-trial linear KPA experiment, the key-stream distribution and
  freezing analyses, and the keyspace and storage arithmetic.
- Full-mode result: 221 checks, 195 PASS, 0 DISCREPANCY, 0 FAIL, 26 INFO
  (see `results/discrepancies.md` and `docs/MANUSCRIPT_CORRECTIONS.md`).
- Section 7.10 / Table 5 composition: `cdhill/extensions/composed.py`
  (`ComposedSchedule`: feedback + switching + adaptive re-seeding) and
  `verification/v10_composition.py`, which builds the paper's GF(257)
  "richest instantiation" in both variants and checks Proposition 18 over GF(p).
  New discrepancy D3: Definition 17's g(c) = c/26 does not compose with GF(p).
- `feedback.sufficient_gain_bound` / `worst_case_coordinate` take the alphabet
  size and the feedback divisor.
- 170 pytest unit tests.
