# phibed/manual.py
# -*- coding: utf-8 -*-
"""manual.py — the operator quickstart, assembled and viewable (T21, LC-13b).

The bed's manual is not a static page somewhere in the tree: it is a
RENDERED FACE the bed itself serves. ``phibed.manual.render()`` assembles
the three sources the plan names —

    1. the operator quickstart   (docs/manual/OPERATIONS.md: the probe kit,
                                  the DoD stage gates, the command map, the
                                  one-clock discipline, the honesty register),
    2. the public overview       (docs/2026-11-20-MEDBED-PUBLIC-OVERVIEW.md),
    3. the patient letter        (reports/2026-11-21-PHI-BED-PATIENT-LETTER.md)

into ONE text, hashes the assembled text (sha256 over the bytes), and
returns the face:

    {"text": ..., "sha256": ..., "receipt_kind": "manual-view", "sources": [...]}

THE ONE-CLOCK DISCIPLINE: the face carries NO clock — it is a pure
assembly of its sources, and the CALLER stamps the receipt at seal time
(the CLI's ``manual`` command seals the ``manual-view`` receipt through
the session chain; the UI's ``/api/manual`` route serves the same face
without sealing). Pure-ish: file reads only, no sockets, no side effects.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

#: The campaign root (phibed/manual.py -> 17_PHI_BED_CAMPAIGN).
CAMPAIGN = Path(__file__).resolve().parents[1]

#: The receipt kind the manual's VIEW seals under (the CLI's ``manual``
#: command; the UI route serves the same face, read-only).
MANUAL_VIEW_KIND = "manual-view"

#: The face's schema (the receipt body's shape marker).
MANUAL_SCHEMA = "phibed/manual-view-v1"

#: The face's model block — the chain seal requires
#: version / calibration_id / physics / classical (the house grammar).
MODEL = {
    "name": "phibed_manual_view",
    "version": "phibed-manual-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical",
    "label": "[DECLARED]",
    "method": ("the assembled operator manual: the quickstart + the public "
               "overview + the patient letter, hashed over the assembled "
               "text"),
}

#: The three sources the plan names, in render order: (role, path). Each
#: role is the honest provenance the face speaks.
_SOURCES = (
    ("operator_quickstart",
     CAMPAIGN / "docs" / "manual" / "OPERATIONS.md"),
    ("public_overview",
     CAMPAIGN / "docs" / "2026-11-20-MEDBED-PUBLIC-OVERVIEW.md"),
    ("patient_letter",
     CAMPAIGN / "reports" / "2026-11-21-PHI-BED-PATIENT-LETTER.md"),
)

#: The section dividers the assembled text carries (the reader sees where
#: one source ends and the next begins — no source is silently swallowed).
_DIVIDER = "\n\n---\n\n"


def _source_sha256(body: str) -> str:
    """The source's sha256 over the DECODED TEXT AS READ — the same bytes
    the face serves. ONE read per source (no read_text/read_bytes pair),
    so the spoken sha and the served text cannot disagree (no TOCTOU
    window); a CRLF-rewritten file hashes as it reads, not as it lies."""
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def render() -> dict:
    """Assemble the manual face from the three named sources.

    Returns the face dict with the assembled ``text``, its ``sha256``
    (over the assembled text), the ``receipt_kind`` (``manual-view``), the
    per-source provenance (role, path, sha256), and the ``model`` block
    the chain seal consumes. The face carries no clock — the caller stamps.

    A missing source raises the read's own error (OSError/UnicodeDecodeError)
    — the caller speaks it (the CLI's lane and the UI route's error face);
    the renderer never substitutes an empty file.
    """
    sections: list[str] = []
    sources: list[dict] = []
    for role, path in _SOURCES:
        body = path.read_text(encoding="utf-8")
        sections.append(
            f"## SOURCE: {role} ({path.relative_to(CAMPAIGN).as_posix()})\n\n"
            + body)
        sources.append({
            "role": role,
            "path": path.relative_to(CAMPAIGN).as_posix(),
            "sha256": _source_sha256(body),
        })
    text = _DIVIDER.join(sections).rstrip() + "\n"
    return {
        "schema": MANUAL_SCHEMA,
        "kind": MANUAL_VIEW_KIND,
        "receipt_kind": MANUAL_VIEW_KIND,
        "text": text,
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "n_sources": len(sources),
        "sources": sources,
        "model": dict(MODEL),
    }
