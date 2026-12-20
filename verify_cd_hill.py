#!/usr/bin/env python3
"""Master verification script for "A Contraction-Driven Dynamic Hill Cipher with
Modular Extensions".

Runs every verification module and computational experiment, compares each
computed value with the value reported in the manuscript, and writes CSV,
JSON, text and Markdown reports plus figures into the results directory.

Usage
-----
    python verify_cd_hill.py                 # full run (about 5 minutes)
    python verify_cd_hill.py --quick         # smaller ensembles (~1 minute)
    python verify_cd_hill.py --with-tests    # also run the pytest suite first
    python verify_cd_hill.py --outdir out/   # write somewhere else

Exit status: 0 if no check FAILed, 1 otherwise.  DISCREPANCY does not change
the exit status: it marks a manuscript number that differs from the computed
one and is documented in results/discrepancies.md.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import platform
import subprocess
import sys
import time
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import cdhill  # noqa: E402
from cdhill import paper_inputs as I  # noqa: E402
from cdhill.report import FAIL, status_counts, write_json, write_reports  # noqa: E402
from verification import MODULES  # noqa: E402
from verification.common import Context  # noqa: E402

DEPENDENCIES = ("numpy", "scipy", "sympy", "mpmath", "matplotlib", "pytest")


def environment(mode: str, ctx: Context) -> dict:
    versions = {}
    for d in DEPENDENCIES:
        try:
            versions[d] = metadata.version(d)
        except metadata.PackageNotFoundError:
            versions[d] = None
    return {
        "package": "cdhill", "package_version": cdhill.__version__,
        "python": platform.python_version(), "implementation": platform.python_implementation(),
        "platform": platform.platform(), "dependencies": versions, "mode": mode,
        "random_generator": "Python random.Random (Mersenne Twister), one instance per experiment",
        "seeds": {
            "kpa_experiment (Sec. 6.1, as stated in manuscript)": I.KPA_SEED,
            "freezing_experiment (Sec. 6.2, as stated in manuscript)": I.FREEZE_SEED,
            "replication_ensemble (this repository)": list(ctx.ensemble_seeds[:5] if ctx.quick else ctx.ensemble_seeds),
            "v02 random instances": 20261, "v03 random instances": 20262, "v04 Remark 8 Monte Carlo": 20263,
            "v05 exploratory key streams": 20264, "v08 extension tests": 20265,
            "v10 composition tests": 20266,
        },
    }


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--outdir", default=str(ROOT / "results"))
    ap.add_argument("--quick", action="store_true", help="smaller ensembles and samples")
    ap.add_argument("--with-tests", action="store_true", help="run the pytest suite before verification")
    ap.add_argument("--skip-figures", action="store_true")
    ap.add_argument("--modules", nargs="*", help="run only these modules (e.g. v01_base_cipher)")
    args = ap.parse_args(argv)

    outdir = Path(args.outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    mode = "quick" if args.quick else "full"
    ctx = Context(outdir=outdir, mode=mode)
    log = []

    def say(msg: str) -> None:
        print(msg, flush=True)
        log.append(msg)

    say(f"CD-Hill verification  |  cdhill {cdhill.__version__}  |  Python {platform.python_version()}  |  {mode} mode")
    say(f"Results directory: {outdir}")

    if args.with_tests:
        say("\n== pytest ==")
        rc = subprocess.call([sys.executable, "-m", "pytest", "-q", str(ROOT / "tests")], cwd=ROOT)
        say(f"pytest exit status: {rc}")
        if rc != 0:
            say("Unit tests failed; continuing with verification so the report shows the state.")

    checks, timings = [], {}
    for name in (args.modules or MODULES):
        mod = importlib.import_module(f"verification.{name}")
        say(f"\n== {name}: {mod.NAME} ==")
        t = time.time()
        res = mod.run(ctx)
        timings[name] = round(time.time() - t, 2)
        sc = status_counts(res)
        say(f"   {len(res)} checks  " + "  ".join(f"{k}={v}" for k, v in sc.items() if v) + f"  ({timings[name]} s)")
        for c in res:
            if c.status in ("FAIL", "DISCREPANCY"):
                say(f"   -> {c.status}: {c.id} ({c.location})")
        checks.extend(res)

    figures = []
    if not args.skip_figures and not args.modules:
        say("\n== v09_figures ==")
        t = time.time()
        figures = importlib.import_module("verification.v09_figures").run(ctx)
        timings["v09_figures"] = round(time.time() - t, 2)
        say(f"   {len(figures)} figure files ({timings['v09_figures']} s)")

    env = environment(mode, ctx)
    meta = {"package_version": cdhill.__version__, "python": env["python"], "mode": mode}
    partial = bool(args.modules)
    prefix = "partial_" if partial else ""
    write_reports(outdir, checks, meta, prefix=prefix)
    write_json(outdir / f"{prefix}environment.json", {**env, "module_runtime_s": timings})
    summary = status_counts(checks)
    say("\n== Summary ==")
    say("   " + "  ".join(f"{k}={v}" for k, v in summary.items()))
    say(f"   Reports: {outdir / (prefix + 'verification_report.md')}  |  {outdir / (prefix + 'discrepancies.md')}")
    if partial:
        say("   Partial run: reports written with the 'partial_' prefix; checksums not updated.")
        return 1 if summary[FAIL] else 0

    # checksums of deterministic outputs (environment.json and run_log.txt are excluded)
    manifest = {}
    for p in sorted(outdir.rglob("*")):
        if p.is_file() and p.name not in ("environment.json", "run_log.txt", "SHA256SUMS.txt") \
                and not p.name.startswith("partial_"):
            manifest[p.relative_to(outdir).as_posix()] = sha256(p)
    (outdir / "SHA256SUMS.txt").write_text("".join(f"{h}  {f}\n" for f, h in manifest.items()), encoding="utf-8", newline="\n")
    (outdir / "run_log.txt").write_text("\n".join(log) + "\n", encoding="utf-8", newline="\n")
    return 1 if summary[FAIL] else 0


if __name__ == "__main__":
    sys.exit(main())
