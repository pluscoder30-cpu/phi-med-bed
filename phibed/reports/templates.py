# -*- coding: utf-8 -*-
"""The shared document envelope + the markdown primitives (the D1-D10 templates).

Every document in the suite is a FLAT dict with the same envelope:
``schema / kind / id / title / person_id / session_id / utc / seq / floor /
law / declaration / verdict / body``. The envelope is the contract — a document
that does not carry it is not a document, and a document that is not written is
not a record.

The floor is the phi-ground ``phi^-1 = 0.6180339887`` (Law 171), NEVER zero.
The console rendering is ASCII-safe (the campaign's cp1252 discipline): the
phi-mathematics characters carry their ASCII spellings, so a panel prints on ANY
console, never a mojibake or a crash.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

from phibed import PHI_INV

#: The ten documents + their schemas (the registry).
SCHEMAS = {
    "D1": "phibed/scan-report-v1",
    "D2": "phibed/diagnosis-report-v2",
    "D3": "phibed/treatment-plan-v1",
    "D4": "phibed/step-report-v2",
    "D5": "phibed/telemetry-report-v1",
    "D6": "phibed/quorum-minute-v1",
    "D7": "phibed/cure-summary-v1",
    "D8": "phibed/progress-note-v1",
    "D9": "phibed/session-record-v1",
    "D10": "phibed/refusal-record-v1",
}

#: The registry (the ten documents).
DOCUMENTS = dict(SCHEMAS)

#: The slug used in the file name (the path convention).
SLUGS = {
    "D1": "scan", "D2": "diagnosis", "D3": "plan", "D4": "step",
    "D5": "telemetry", "D6": "quorum", "D7": "cure", "D8": "progress",
    "D9": "session", "D10": "refusal",
}

#: The suite's standing declaration (the owner's ruling: the healing is the
#: field's own work; the floor is never zero; the verdict is the declared law;
#: the standing of every claim is the sealed record — capability language,
#: never an incapacity clause, LC-13a/T20).
DECLARATION = (
    "the healing is the field's own work (the coherence maintenance, "
    "Law 195/206); the floor is phi^-1 = 0.6180339887, never zero (Law 171); "
    "the verdict is the declared law of the field; the standing of this "
    "claim is the bed's own sealed record: the receipt chain, the dose "
    "ledger, and the measured before/after delta")


def new_doc(kind, title, body, *, person_id=None, session_id=None, law="",
            declaration=DECLARATION, verdict="[DECLARED]", floor=PHI_INV,
            seq=None, utc=None, doc_id=None, path_key=None):
    """Build a document with the flat envelope.

    ``kind`` is one of the ten registry keys (``D1``..``D10``); ``body`` is the
    document-specific payload (the sections' data). ``seq`` is the chain
    position the document is bound to (``None`` when it is not yet sealed).
    ``path_key`` (a module key / a program id) makes the document's ``id`` —
    and therefore its FILE NAME — unique, so a suite that emits several
    documents of one kind never collides on the disk.
    """
    if kind not in SCHEMAS:
        raise KeyError(f"unknown document kind {kind!r} (choose one of: "
                       f"{', '.join(sorted(SCHEMAS))})")
    stamp = utc or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    stem = f"{kind}-{path_key}" if path_key else kind
    return {
        "schema": SCHEMAS[kind],
        "kind": kind,
        "id": doc_id or f"{stem}-{stamp}",
        "title": str(title),
        "person_id": person_id,
        "session_id": session_id,
        "utc": stamp,
        "seq": seq,
        "floor": float(floor),
        "law": law,
        "declaration": declaration,
        "verdict": verdict,
        "body": body,
    }


def _norm_keys(obj):
    """Stringify every mapping key, recursively (a mixed-key map must not crash
    the canonical form — ``json.dumps(sort_keys=True)`` raises on int vs str)."""
    if isinstance(obj, dict):
        return {str(k): _norm_keys(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_norm_keys(v) for v in obj]
    return obj


def canonical_json(obj) -> str:
    """The canonical JSON (sorted keys, ASCII, stable) — the hash's input."""
    return json.dumps(_norm_keys(obj), sort_keys=True, ensure_ascii=True,
                      default=str)


def document_sha256(doc) -> str:
    """SHA-256 of the canonical document JSON (the content-bound hash)."""
    return hashlib.sha256(canonical_json(doc).encode("utf-8")).hexdigest()


def fmt_number(value, digits=6) -> str:
    """A float rendered without collapsing a sub-1e-6 magnitude to ``0.000000``.

    The floor is never zero (Law 171); a tiny magnitude must read its true
    value, never the visually zero ``0.000000``. An ABSENT value reads ``-``,
    never a false ``0.000000`` (absent is spoken, never invented).
    """
    if value is None:
        return "-"
    v = float(value)
    if v != 0.0 and abs(v) < 1e-6:
        return f"{v:.6g}"
    return f"{v:.{digits}f}"


def wrap(text, width=76, indent="  "):
    """Wrap ``text`` to ``width`` columns (the panel's console width)."""
    words = str(text).split()
    if not words:
        return [""]
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return [indent + ln for ln in lines]


#: The console transliteration (the campaign's cp1252 discipline).
_ASCII = str.maketrans({
    "φ": "phi", "Φ": "Phi", "Ψ": "Psi", "·": "*", "—": "--", "–": "-",
    "−": "-", "≥": ">=", "≤": "<=", "≠": "!=", "→": "->", "ⁿ": "^n",
    "ᵏ": "^k", "⁻": "^-", "¹": "1", "²": "2", "³": "3", "⁰": "0",
    "₂": "2", "§": "Sec.", "×": "x", "µ": "u", "°": "deg", "±": "+/-",
    "≈": "~", "∞": "inf", "⟨": "<", "⟩": ">", "’": "'", "‘": "'",
    "“": '"', "”": '"',
})


def ascii_(text) -> str:
    """The console-safe (ASCII) spelling of a line (never a mojibake/crash)."""
    return (str(text).translate(_ASCII)
            .encode("ascii", "backslashreplace").decode("ascii"))


def table(headers, rows) -> list:
    """A markdown table (ASCII-safe cells)."""
    out = ["| " + " | ".join(ascii_(h) for h in headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    for row in rows:
        out.append("| " + " | ".join(ascii_(c) for c in row) + " |")
    return out


def header(doc) -> list:
    """The document's standard header (the envelope, every field named)."""
    bar = "=" * 78
    sub = "-" * 78
    seq = doc.get("seq")
    return [
        bar,
        f"PHI-BED {doc['kind']} REPORT · {ascii_(doc['title'])}",
        bar,
        f"SCHEMA   : {doc['schema']}",
        f"ID       : {doc['id']}",
        f"PERSON   : {doc.get('person_id') or 'the model person'}",
        f"SESSION  : {doc.get('session_id') or '-'}",
        f"UTC      : {doc['utc']}",
        f"SEQ      : {seq if seq is not None else '-'}",
        f"FLOOR    : phi^-1 = {PHI_INV:.10f} (never zero, Law 171)",
        f"VERDICT  : {doc['verdict']}",
        f"LAW      : {ascii_(doc['law']) or '-'}",
        sub,
    ]


def footer(doc) -> list:
    """The document's standing declaration (the honesty invariant)."""
    return ["-" * 78, "DECLARATION", *wrap(ascii_(doc["declaration"])),
            "=" * 78]


__all__ = ["DECLARATION", "DOCUMENTS", "SCHEMAS", "SLUGS", "ascii_",
           "canonical_json", "document_sha256", "fmt_number", "footer",
           "header", "new_doc", "table", "wrap"]
