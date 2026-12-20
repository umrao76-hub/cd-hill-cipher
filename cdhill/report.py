"""Verification records and report writers.

Status semantics (also documented in README and docs/VERIFICATION_PROTOCOL.md):

PASS         The computed value equals the manuscript value (exact checks), lies
             within the stated tolerance (numeric checks), is statistically
             consistent at the pre-declared level (statistical checks), or the
             mathematical property holds on every tested case (property checks).
DISCREPANCY  A manuscript number differs from the computed number, but the
             claim it supports is not contradicted (e.g. a typo, rounding, or a
             statistically unusual but possible value).  An explanation and a
             recommended correction are recorded.
FAIL         A mathematical claim is contradicted by computation (e.g. a
             decryption does not recover the plaintext, a proposition's
             conclusion is violated by an exact counterexample).
INFO         A computed quantity reported for transparency with no manuscript
             counterpart.  Records of kind "historical" also carry status INFO:
             they compare a value or claim of the *first submission* that the
             revised manuscript changed or withdrew, and state what the verdict
             was.  They keep the first-submission discrepancies documented
             without counting them against the revised manuscript.
"""

from __future__ import annotations

import csv
import json
import math
from dataclasses import asdict, dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Any, Optional

from .reported import REPORTED

PASS, FAIL, DISCREPANCY, INFO = "PASS", "FAIL", "DISCREPANCY", "INFO"


def jsonable(v: Any) -> Any:
    if isinstance(v, Fraction):
        return str(v) if v.denominator != 1 else v.numerator
    if isinstance(v, dict):
        return {str(k): jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        return [jsonable(x) for x in v]
    if isinstance(v, float) and (math.isinf(v) or math.isnan(v)):
        return str(v)
    return v


@dataclass
class Check:
    id: str
    module: str
    location: str
    description: str
    kind: str                 # exact | numeric | statistical | property | info | historical
    reported: Any
    computed: Any
    status: str
    criterion: str = ""
    explanation: str = ""
    recommendation: str = ""

    def row(self) -> dict:
        d = asdict(self)
        d["reported"] = json.dumps(jsonable(self.reported), ensure_ascii=False)
        d["computed"] = json.dumps(jsonable(self.computed), ensure_ascii=False)
        return d


class Recorder:
    def __init__(self, module: str):
        self.module = module
        self.checks: list[Check] = []

    # --- helpers ---------------------------------------------------------
    def _rep(self, key: Optional[str], reported):
        if key is not None:
            return REPORTED[key]["value"], REPORTED[key]["loc"]
        return reported, ""

    def exact(self, cid: str, description: str, computed, *, key: Optional[str] = None,
              reported=None, location: str = "", explanation: str = "", recommendation: str = "",
              fail_on_mismatch: bool = False) -> Check:
        rv, rloc = self._rep(key, reported)
        ok = _normalise(computed) == _normalise(rv)
        status = PASS if ok else (FAIL if fail_on_mismatch else DISCREPANCY)
        c = Check(cid, self.module, location or rloc, description, "exact", rv, computed, status,
                  "exact equality", "" if ok else explanation, "" if ok else recommendation)
        self.checks.append(c)
        return c

    def numeric(self, cid: str, description: str, computed: float, *, key: Optional[str] = None,
                reported=None, abs_tol: Optional[float] = None, rel_tol: Optional[float] = None,
                location: str = "", explanation: str = "", recommendation: str = "") -> Check:
        rv, rloc = self._rep(key, reported)
        if abs_tol is not None:
            ok = abs(float(computed) - float(rv)) <= abs_tol
            crit = f"|computed - reported| <= {abs_tol}"
        else:
            rel_tol = rel_tol if rel_tol is not None else 1e-9
            ok = math.isclose(float(computed), float(rv), rel_tol=rel_tol)
            crit = f"relative difference <= {rel_tol}"
        c = Check(cid, self.module, location or rloc, description, "numeric", rv, computed,
                  PASS if ok else DISCREPANCY, crit, "" if ok else explanation,
                  "" if ok else recommendation)
        self.checks.append(c)
        return c

    def statistical(self, cid: str, description: str, computed, ok: bool, criterion: str, *,
                    key: Optional[str] = None, reported=None, location: str = "",
                    explanation: str = "", recommendation: str = "") -> Check:
        rv, rloc = self._rep(key, reported)
        c = Check(cid, self.module, location or rloc, description, "statistical", rv, computed,
                  PASS if ok else DISCREPANCY, criterion, "" if ok else explanation,
                  "" if ok else recommendation)
        self.checks.append(c)
        return c

    def prop(self, cid: str, description: str, holds: bool, computed=None, *, location: str = "",
             criterion: str = "property holds on every tested case", explanation: str = "",
             recommendation: str = "", reported="holds") -> Check:
        c = Check(cid, self.module, location, description, "property", reported,
                  computed if computed is not None else holds, PASS if holds else FAIL, criterion,
                  "" if holds else explanation, "" if holds else recommendation)
        self.checks.append(c)
        return c

    def observation(self, cid: str, description: str, reported, computed, ok: bool, *,
                    location: str = "", criterion: str = "", explanation: str = "",
                    recommendation: str = "") -> Check:
        """A qualitative statement checked by computation.  If it is only
        partially true (an unstated exception exists) the status is
        DISCREPANCY, not FAIL, because the formal propositions still hold."""
        c = Check(cid, self.module, location, description, "property", reported, computed,
                  PASS if ok else DISCREPANCY, criterion, "" if ok else explanation,
                  "" if ok else recommendation)
        self.checks.append(c)
        return c

    def historical(self, cid: str, description: str, reported, computed, verdict: str, *,
                   location: str, criterion: str, explanation: str, resolution: str) -> Check:
        """A first-submission value or claim that the revision changed or
        withdrew.  ``verdict`` is what the check gave against the first
        submission (PASS or DISCREPANCY); the record itself has status INFO."""
        c = Check(cid, self.module, location, f"[first submission, verdict {verdict}] {description}",
                  "historical", reported, computed, INFO, criterion, explanation, resolution)
        self.checks.append(c)
        return c

    def info(self, cid: str, description: str, computed, *, location: str = "") -> Check:
        c = Check(cid, self.module, location, description, "info", None, computed, INFO, "")
        self.checks.append(c)
        return c


def _normalise(v):
    """Canonical form for comparisons: tuples/lists equal, numeric strings as Fractions."""
    if isinstance(v, (list, tuple)):
        return tuple(_normalise(x) for x in v)
    if isinstance(v, dict):
        return tuple(sorted((str(k), _normalise(x)) for k, x in v.items()))
    if isinstance(v, str):
        try:
            return Fraction(v)
        except (ValueError, ZeroDivisionError):
            return v
    if isinstance(v, bool):
        return v
    if isinstance(v, int):
        return Fraction(v)
    if isinstance(v, Fraction):
        return v
    return v


# ---------------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------------

def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8", newline="\n")
        return
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(jsonable(v)) if isinstance(v, (list, tuple, dict)) else jsonable(v))
                        for k, v in r.items()})


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(obj), indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def status_counts(checks: list[Check]) -> dict:
    out = {PASS: 0, DISCREPANCY: 0, FAIL: 0, INFO: 0}
    for c in checks:
        out[c.status] += 1
    return out


def write_reports(outdir: Path, checks: list[Check], meta: dict, prefix: str = "") -> None:
    write_csv(outdir / f"{prefix}verification_report.csv", [c.row() for c in checks])
    write_json(outdir / f"{prefix}verification_report.json",
               {"meta": meta, "summary": status_counts(checks), "checks": [asdict(c) for c in checks]})
    (outdir / f"{prefix}verification_report.txt").write_text(text_report(checks, meta), encoding="utf-8", newline="\n")
    (outdir / f"{prefix}verification_report.md").write_text(markdown_report(checks, meta), encoding="utf-8", newline="\n")
    (outdir / f"{prefix}discrepancies.md").write_text(discrepancy_report(checks, meta), encoding="utf-8", newline="\n")


def _fmt(v) -> str:
    s = json.dumps(jsonable(v), ensure_ascii=False)
    return s if len(s) <= 90 else s[:87] + "..."


def text_report(checks: list[Check], meta: dict) -> str:
    sc = status_counts(checks)
    lines = ["CD-Hill verification report", "=" * 27, "",
             f"Generated by verify_cd_hill.py  (package version {meta.get('package_version')})",
             f"Python {meta.get('python')}  |  mode: {meta.get('mode')}", "",
             "Summary: " + ", ".join(f"{k}={v}" for k, v in sc.items()), ""]
    module = None
    for c in checks:
        if c.module != module:
            module = c.module
            lines += ["", f"[{module}]", "-" * (len(module) + 2)]
        lines.append(f"{c.status:<11} {c.id:<34} {c.location:<16} {c.description}")
        if c.status != INFO:
            lines.append(f"{'':11} reported: {_fmt(c.reported)}")
        lines.append(f"{'':11} computed: {_fmt(c.computed)}")
        if c.status in (DISCREPANCY, FAIL):
            lines.append(f"{'':11} criterion: {c.criterion}")
            lines.append(f"{'':11} explanation: {c.explanation}")
            lines.append(f"{'':11} recommendation: {c.recommendation}")
    return "\n".join(lines) + "\n"


def _md_escape(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def markdown_report(checks: list[Check], meta: dict) -> str:
    sc = status_counts(checks)
    out = ["# CD-Hill verification report", "",
           "Generated automatically by `verify_cd_hill.py`. Do not edit by hand.", "",
           f"- Package version: `{meta.get('package_version')}`",
           f"- Python: `{meta.get('python')}`",
           f"- Mode: `{meta.get('mode')}`", "",
           "| Status | Count |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in sc.items()]
    module = None
    for c in checks:
        if c.module != module:
            module = c.module
            out += ["", f"## {module}", "",
                    "| Status | Check | Location | Description | Reported | Computed |",
                    "|---|---|---|---|---|---|"]
        rep = "" if c.status == INFO else _fmt(c.reported)
        out.append(f"| **{c.status}** | `{c.id}` | {_md_escape(c.location)} | {_md_escape(c.description)} "
                   f"| {_md_escape(rep)} | {_md_escape(_fmt(c.computed))} |")
    return "\n".join(out) + "\n"


def discrepancy_report(checks: list[Check], meta: dict) -> str:
    bad = [c for c in checks if c.status in (DISCREPANCY, FAIL)]
    hist = [c for c in checks if c.kind == "historical"]
    out = ["# Discrepancies and recommended manuscript corrections", "",
           "Generated automatically by `verify_cd_hill.py` from the checks whose status is "
           "DISCREPANCY or FAIL against the revised manuscript, followed by the historical record "
           "of the first submission.", ""]
    if not bad:
        out.append("No discrepancies or failures were found against the revised manuscript.")
    for c in bad:
        out += [f"## {c.status}: `{c.id}` ({c.location})", "",
                f"**Claim checked.** {c.description}", "",
                f"- **Reported:** `{json.dumps(jsonable(c.reported), ensure_ascii=False)}`",
                f"- **Computed:** `{json.dumps(jsonable(c.computed), ensure_ascii=False)}`",
                f"- **Criterion:** {c.criterion}", "",
                f"**Possible explanation.** {c.explanation or '(none recorded)'}", "",
                f"**Recommended correction.** {c.recommendation or '(none recorded)'}", ""]
    if hist:
        out += ["", "# Historical record: first submission", "",
                "Values and claims of the first submission that the revised manuscript changed or "
                "withdrew, re-checked against the current implementation. These records have status "
                "INFO; the verdict they had against the first submission is kept in the description.", ""]
        for c in hist:
            out += [f"## `{c.id}` ({c.location})", "",
                    f"**Claim checked.** {c.description}", "",
                    f"- **First submission:** `{json.dumps(jsonable(c.reported), ensure_ascii=False)}`",
                    f"- **Computed:** `{json.dumps(jsonable(c.computed), ensure_ascii=False)}`",
                    f"- **Criterion:** {c.criterion}", "",
                    f"**Finding.** {c.explanation}", "",
                    f"**Resolution in the revised manuscript.** {c.recommendation}", ""]
    return "\n".join(out) + "\n"
