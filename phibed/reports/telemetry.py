# -*- coding: utf-8 -*-
"""D5 — the NANOBOT TELEMETRY REPORT (the swarm's two-lane read-back).

The PHYSICAL lane (the capture's own RSSI/CSI amplitude + the PC mic) carries
``[MEASURED]`` / ``[NO MEASURED CHANGE]`` / ``[ABSENT]``. The FIELD lane (the
field's coherence per targeted rung) carries ``[FIELD]``. An absent side is
``[ABSENT]``, never a false "no change".
"""
from __future__ import annotations

from phibed.reports.render import register
from phibed.reports.templates import ascii_, fmt_number, new_doc, table

_TELEMETRY_LAW = (
    "Law 195 (the telemetry C(t)-proxy) + Law 206 (the coherence restoration) + "
    "Law 189 (the transport fidelity e^-1/phi) + Law 171 (the never-zero floor)")

_DECLARATION = (
    "the physical lane is the capture's own radio state (REAL); the field lane "
    "is the field's DECLARED reading; an absent side is [ABSENT], never a "
    "false 'no change'")


def build_telemetry_document(tel: dict, *, seq=None, path_key=None, person_id=None,
                             session_id=None, law=_TELEMETRY_LAW,
                             declaration=_DECLARATION) -> dict:
    """The D5 document from the nanobot telemetry result dict."""
    body = {
        "kappa": tel.get("kappa"),
        "n_rows": tel.get("n_rows"),
        "n_measured": tel.get("n_measured"),
        "n_no_change": tel.get("n_no_change"),
        "lanes": tel.get("lanes") or {},
        "deltas": tel.get("deltas") or [],
        "diagnostics": tel.get("diagnostics") or [],
        "machine_readable": tel.get("machine_readable") or {},
    }
    return new_doc("D5", "the nanobot telemetry", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration)


@register("D5")
def render_d5(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "lanes" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    phys = (b["lanes"] or {}).get("physical") or {}
    field = (b["lanes"] or {}).get("field") or {}
    out = [
        "1. THE TWO LANES",
        f"  physical: wifi {ascii_(phys.get('wifi', {}).get('verdict'))} - "
        f"mic_before {ascii_(phys.get('mic_before', {}).get('verdict'))} - "
        f"mic_after {ascii_(phys.get('mic_after', {}).get('verdict'))}",
        f"  field   : {ascii_(field.get('declaration')) or '[FIELD]'} "
        f"({field.get('n_targeted')} targeted rungs)",
        "-" * 78,
        "2. THE DELTAS (each carries its OWN verdict code)",
    ]
    out += table(
        ["Key", "Before", "After", "Delta", "Verdict", "Unit"],
        [[d.get("key"), ascii_(d.get("before")), ascii_(d.get("after")),
          fmt_number(d.get("delta") or 0.0), ascii_(d.get("verdict")),
          ascii_(d.get("unit"))] for d in b["deltas"]])
    out += ["-" * 78, "3. THE DIAGNOSTICS"]
    out += table(
        ["Code", "Chapter", "Title", "Rung", "Coherence"],
        [[d.get("code"), d.get("chapter"), ascii_(d.get("title")),
          d.get("rung"), fmt_number(d.get("coherence") or 0.0)]
         for d in b["diagnostics"]])
    mr = b.get("machine_readable") or {}
    out += ["-" * 78, "4. THE MACHINE READ",
            f"  format {ascii_(mr.get('format'))} - "
            f"sha256 {ascii_(mr.get('sha256'))}"]
    return out


__all__ = ["build_telemetry_document", "render_d5"]
