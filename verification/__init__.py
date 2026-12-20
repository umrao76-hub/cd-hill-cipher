"""Verification modules executed by ``verify_cd_hill.py``.

Each module exposes ``run(ctx) -> list[cdhill.report.Check]`` and writes its
own data files (CSV/JSON) into ``ctx.outdir``.  Modules compute every value
from :mod:`cdhill.paper_inputs` and the algorithms in :mod:`cdhill`; the
manuscript's reported values (:mod:`cdhill.reported`) are used only inside
the comparison calls.
"""

MODULES = [
    "v01_base_cipher",
    "v02_horizons",
    "v03_theory",
    "v04_kpa",
    "v05_keystream",
    "v06_freezing",
    "v07_keyspace",
    "v08_extensions",
    "v10_composition",
]
