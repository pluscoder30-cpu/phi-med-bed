# -*- coding: utf-8 -*-
"""D1 — the SCAN REPORT (every capture's provenance).

The scan is the reading's provenance: where it came from, whether it is LIVE,
how many packets carried it, and the rungs read. A declared reading says so.
"""
from __future__ import annotations

from phibed import F_BASE, PHI
from phibed.reports.render import register
from phibed.reports.templates import ascii_, fmt_number, new_doc, table

#: The invariant, WOVEN from the anchors (never typed as a literal).
_LADDER_HZ = F_BASE * PHI ** 9

_SCAN_LAW = (
    "Law 2394/2395 (the ladder 528*phi^n, depth phi^(9-n), the invariant "
    f"528*phi^9 = {_LADDER_HZ:.6f} Hz) + "
    "Law 171 (the never-zero phi^-1 floor)")

_DECLARATION = (
    "the scan's provenance is named: a LIVE capture is the adapter's own radio "
    "state; a DECLARED reading is the field's model — never a silent stand-in")


def build_scan_document(reading: dict, *, seq=None, path_key=None, person_id=None,
                        session_id=None, law=_SCAN_LAW,
                        declaration=_DECLARATION) -> dict:
    """The D1 document from a reading dict."""
    body = {
        "source": reading.get("source"),
        "live": bool(reading.get("live")),
        "n_packets": reading.get("n_packets"),
        "channel_hz": reading.get("channel_hz"),
        "rungs": reading.get("rungs") or [],
    }
    return new_doc("D1", "the scan", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration)


@register("D1")
def render_d1(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "rungs" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    out = [
        "1. THE PROVENANCE",
        f"  source    : {ascii_(b.get('source')) or '-'}",
        f"  live      : {b['live']}",
        f"  packets   : {b['n_packets'] if b['n_packets'] is not None else '-'}",
        f"  channel   : {ascii_(b.get('channel_hz')) if b.get('channel_hz') else '-'}",
        "-" * 78,
        "2. THE READING (per rung)",
    ]
    out += table(
        ["Rung", "Rung Hz", "Depth", "Digit", "Coherence", "Floor"],
        [[r.get("rung"), fmt_number(r.get("rung_hz") or 0.0),
          fmt_number(r.get("depth") or 0.0), r.get("digit"),
          fmt_number(r.get("coherence") or 0.0),
          fmt_number(r.get("floor") or 0.0)] for r in b["rungs"]])
    return out


__all__ = ["build_scan_document", "render_d1"]
