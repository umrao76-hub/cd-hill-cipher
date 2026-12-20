"""Input parameters exactly as stated in the manuscript.

This module contains ONLY inputs (keys, contraction parameters, seeds,
plaintexts).  The manuscript's reported *outputs* live in
:mod:`cdhill.reported` and are used exclusively for comparison.

Decimal parameters are written as strings so that they become the exact
rationals the manuscript intends (e.g. "0.1" -> 1/10).
"""

from fractions import Fraction as F

# Section 5 base key and its stated inverse (the inverse is an input to check,
# not used for computation: the code computes K^{-1} itself).
K_BASE = ((3, 4, 1, 2),
          (1, 5, 2, 1),
          (0, 2, 7, 3),
          (4, 1, 3, 6))

# Section 5 contraction
SEC5_A = ((F(1, 2), 0, 0, 0), (0, F(1, 2), 0, 0), (0, 0, F(1, 2), 0), (0, 0, 0, F(1, 2)))
SEC5_B = (F("0.2"), F("0.3"), F("0.1"), F("0.4"))
SEC5_X0 = (0, 0, 0, 0)

EX1_PLAIN = "MATH"
EX2_PLAIN = "CODE"
EX3_PLAIN = "MEETMEATNOON"

# Table 1 grid
TABLE1_R = ("0.1", "0.4", "0.9")
TABLE1_K = ("0.50", "0.80", "0.90", "0.95", "0.99")

# Section 6.1 / 6.2 experiment seeds (as stated) and replication seeds (ours)
KPA_TRIALS = 1000
KPA_SEED = 1
FREEZE_SEED = 2
FREEZE_INSTANCES = 1000

# Section 6.2 key-stream configuration
SEC62_A = tuple(tuple(F("0.95") / 4 for _ in range(4)) for _ in range(4))
SEC62_B = (F("0.01"), F("0.02"), F("0.01"), F("0.01"))
SEC62_X0 = (0, 0, 0, 0)
SEC62_BLOCKS = 10_000
SEC62_RESEED = (30, 55)

# Example 4 (coupled)
EX4_A = tuple(tuple(F(1, 10) for _ in range(4)) for _ in range(4))
EX4_B = (F("0.10"), F("0.15"), F("0.05"), F("0.20"))
EX4_X0 = (0, 0, 0, 0)

# Example 5 / 11 (GF(31)); x1 = (0.10, 0.15, 0.05, 0.20) is obtained from x0 = 0
# with b = (0.10, 0.15, 0.05, 0.20); we use the Example 4 contraction.
EX5_P = 31
EX5_PLAIN = (3, 17, 9, 25)

# Example 6 (feedback)
EX6_EPS = F("0.10")
EX6_PLAIN = "MATHMATH"

# Example 7 (switching)
EX7_A1 = tuple(tuple(F("0.4") if i == j else 0 for j in range(4)) for i in range(4))
EX7_B1 = (F("0.10"), F("0.15"), F("0.05"), F("0.20"))
EX7_A2 = tuple(tuple(F("0.3") if i == j else 0 for j in range(4)) for i in range(4))
EX7_B2 = (F("0.30"), F("0.25"), F("0.35"), F("0.10"))
EX7_X0 = (F("0.6"), F("0.4"), F("0.7"), F("0.5"))
EX7_PLAIN = "HELP"
REMARK21_B1_FIRST = F("0.40")

# Example 8 (adaptive re-seeding)
EX8_M = 3

# Example 9 (full matrix) uses the Section 5 trajectory and MATH.

# Example 10 (2 x 2)
EX10_K = ((3, 5), (2, 7))
EX10_A = ((F("0.3"), F("0.1")), (F("0.1"), F("0.3")))
EX10_B = (F("0.2"), F("0.1"))
EX10_X0 = (0, 0)
EX10_PLAIN = "HI"

# Section 6.2 / 7.4 statements re-used in checks
SEC5_DELTA_PHI = F(1, 12)
