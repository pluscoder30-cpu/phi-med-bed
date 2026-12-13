# -*- coding: utf-8 -*-
"""D7 — the CURE SUMMARY (the whole program's sealed summary).

Sections: THE SCOPE · THE FAMILIES · THE HEAL (Law 206) · FALSIFIED-IF.
Every number is the cure suite's own; the document adds nothing.
"""
from __future__ import annotations

from phibed import F_BASE, PHI
from phibed.reports.render import register
from phibed.reports.templates import fmt_number, new_doc, table, wrap

#: The invariant, WOVEN from the anchors (never typed as a literal).
_LADDER_HZ = F_BASE * PHI ** 9

_CURE_LAW = (
    "Law 206 (the constructive progression) / Law 195 (coherence maintenance) / "
    "Law 203 (the quorum - the swarm agrees first) / Law 7 (the metered dose) / "
    "Law 2394/2395 (the ladder + the invariant 528*phi^9 = "
    f"{_LADDER_HZ:.6f} Hz) / "
    "Law 171 (the never-zero phi^-1 floor)")


def build_cure_document(cure: dict, *, person_id=None, session_id=None,
                        seq=None, path_key=None, law=_CURE_LAW,
                        declaration="the whole program's sealed summary") -> dict:
    """The D7 document from the CURE SUITE's result dict."""
    body = {
        "n_families": cure.get("n_families"),
        "n_modules": cure.get("n_modules"),
        "n_modules_ok": cure.get("n_modules_ok"),
        "n_programs": cure.get("n_programs"),
        "n_valid": cure.get("n_valid"),
        "n_quorum_ok": cure.get("n_quorum_ok"),
        "n_quorum_refused": cure.get("n_quorum_refused"),
        "all_modules_ok": cure.get("all_modules_ok"),
        "all_programs_valid": cure.get("all_programs_valid"),
        "family_scope": cure.get("family_scope"),
        "families": cure.get("families") or {},
        "roster": cure.get("roster"),
        "falsified_if": cure.get("falsified_if"),
        # THE ONE-SCAN VERDICTS (LC-06, T19): the cure summary carries the
        # sealed one-scan verdict face (additive; the gap "not in cure
        # summary" closed — every verdict computed through the law).
        "one_scan": cure.get("one_scan"),
    }
    return new_doc("D7", "the cure summary", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration)


@register("D7")
def render_d7(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "families" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    out = [
        "1. THE SCOPE",
        f"  families {b['n_families']} - modules {b['n_modules']} "
        f"(ok {b['n_modules_ok']}) - programs {b['n_programs']} "
        f"(valid {b['n_valid']})",
        f"  quorum ok {b['n_quorum_ok']} / refused {b['n_quorum_refused']}"
        f" (every refusal is sealed, never a silent pass)",
        f"  scope: {b.get('family_scope') or 'all families'}",
        "-" * 78,
        "2. THE FAMILIES",
    ]
    out += table(
        ["Family", "Modules", "Ok", "Programs", "Valid", "Quorum ok", "Refused"],
        [[k, v.get("n_modules"), v.get("n_modules_ok"), v.get("n_programs"),
          v.get("n_valid"), v.get("n_quorum_ok"), v.get("n_quorum_refused")]
         for k, v in sorted((b["families"] or {}).items())])
    out += ["-" * 78, "3. THE HEAL (Law 206)"]
    for fam, v in sorted((b["families"] or {}).items()):
        for key, e in sorted((v.get("modules") or {}).items()):
            h = e.get("heal") or {}
            out.append(f"  {fam}/{key}: {fmt_number(h.get('c0', 0.0))} -> "
                       f"{fmt_number(h.get('c_restored', 0.0))} "
                       f"(+{fmt_number(h.get('heal_delta', 0.0))}, "
                       f"digit {h.get('healed_digit')})")
    out += ["-" * 78, "FALSIFIED-IF",
            *wrap(b.get("falsified_if") or "absent")]
    # THE ONE-SCAN VERDICTS (LC-06, T19): the sealed verdict face's counts,
    # additive (the document adds nothing — the block is the suite's own).
    # When the block is SPOKEN-only (the face unavailable — an absent
    # atlas, a spoken narrow-except), the text face renders the spoken
    # line too: the record and the text AGREE (the review's Minor 3,
    # Law 171 — a spoken absence is rendered, never silently dropped).
    oc = b.get("one_scan") or {}
    if oc.get("structures"):
        counts = oc.get("counts") or {}
        out += ["-" * 78, "4. THE ONE-SCAN VERDICTS (LC-06)",
                f"  {oc.get('law', '')}"]
        out += table(
            ["Verdict", "Structures"],
            [[k, counts.get(k, 0)]
             for k in ("NEEDS FOLD", "CHANNEL LOW", "RECONSTRUCTED")])
    elif oc.get("spoken"):
        out += ["-" * 78, "4. THE ONE-SCAN VERDICTS (LC-06)",
                f"  {oc.get('law', '')}",
                f"  {oc['spoken']}"]
    return out


__all__ = ["build_cure_document", "render_d7"]
