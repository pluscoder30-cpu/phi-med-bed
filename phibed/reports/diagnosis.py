# -*- coding: utf-8 -*-
"""D2 — the DIAGNOSIS REPORT (every scan's full diagnosis).

Six sections: THE READING · THE ATLAS COMPARISON · THE FINDINGS · THE DIAGNOSIS
LINE · THE PLAN · the standing DECLARATION. Every row is traced to the diagnosis
suite's dict — the document never invents a number.

The ICD-10-CM is a classification (a billing nomenclature); the chapter -> rung
map is the campaign's DECLARED correspondence and its standing is the sealed
register; the coherence is the field's LIVE reading; the heal is the field's
restoration toward C_target = 0.95.
"""
from __future__ import annotations

from phibed.reports.render import register
from phibed.reports.templates import ascii_, fmt_number, new_doc, table

_DIAGNOSIS_LAW = (
    "Law 190 (recognition = coherence matching, <input|stored>^2) + "
    "Law 3D-007 clause 3 (the two-field composite is the ARITHMETIC MEAN) + "
    "Law 195/206 (the coherence-restoration program) + "
    "Law 171 (the never-zero phi^-1 floor)")

_DECLARATION = (
    "the ICD-10-CM is a classification (a billing nomenclature); the "
    "chapter -> rung map is the campaign's DECLARED correspondence and its "
    "standing is the sealed register; the coherence is the field's LIVE "
    "reading; the heal is the field's restoration toward C_target = 0.95; "
    "the floor is never zero (Law 171)")


def build_diagnosis_document(suite: dict, *, person_id=None, session_id=None,
                             seq=None, path_key=None, law=_DIAGNOSIS_LAW,
                             declaration=_DECLARATION) -> dict:
    """The D2 document from the DIAGNOSIS SUITE's result dict."""
    reg = suite.get("register") or {}
    structures = suite.get("structures") or []
    readouts = suite.get("readouts") or []
    body = {
        "register": reg,
        "n_structures": suite.get("n_structures"),
        "n_matched": suite.get("n_matched"),
        "n_unmatched": suite.get("n_unmatched"),
        "n_codes": suite.get("n_codes"),
        "n_readouts": suite.get("n_readouts"),
        "structures": structures,
        "readouts": readouts,
        "unmatched": suite.get("unmatched") or [],
        "matcher_law": suite.get("matcher_law"),
        "readout_law": suite.get("readout_law"),
    }
    return new_doc("D2", "the full diagnosis", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration)


@register("D2")
def render_d2(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "register" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    reg = b["register"] or {}
    n_codes = reg.get("n_codes")
    codes_txt = f"{int(n_codes):,}" if isinstance(n_codes, (int, float)) else "-"
    out = [
        "1. THE READING",
        f"  register      : {reg.get('version') or '-'} - {codes_txt} codes",
        f"  structures    : {b['n_structures']} (matched {b['n_matched']}, "
        f"unmatched {b['n_unmatched']})",
        f"  findings      : {b['n_codes']} codes - {b['n_readouts']} readouts",
        f"  matcher       : {ascii_(b.get('matcher_law')) or '-'}",
        f"  readout law   : {ascii_(b.get('readout_law')) or '-'}",
        "-" * 78,
        "2. THE ATLAS COMPARISON",
    ]
    out += table(
        ["Structure", "Rung", "Matches", "Codes"],
        [[x.get("name"), x.get("primary_rung"), x.get("n_match"),
          ", ".join(str(c.get("code")) for c in (x.get("match") or [])) or "-"]
         for x in b["structures"]])
    out += ["-" * 78, "3. THE FINDINGS"]
    out += table(
        ["Code", "System", "Rung", "Coherence", "Heal delta", "Baseline"],
        [[r.get("code"), r.get("system"), r.get("rung"),
          fmt_number(r.get("coherence", 0.0)),
          fmt_number(r.get("heal_delta", 0.0)),
          fmt_number(r.get("baseline", 0.0))] for r in b["readouts"]])
    out += [f"  unmatched: {', '.join(map(str, b['unmatched'])) or 'none'}",
             "-" * 78, "4. THE DIAGNOSIS LINE"]
    for r in b["readouts"]:
        out.append(f"  {r.get('code')} @ rung {r.get('rung')} - the field's "
                   f"reading {fmt_number(r.get('coherence', 0.0))} "
                   f"(heal {fmt_number(r.get('heal_delta', 0.0))})")
    out += ["-" * 78, "5. THE PLAN",
            "  the proposed protocol per finding is the D3 treatment plan:",
            "  the addressed structure + the technique + the dose grant",
            "  + the rehearsal requirement (the dry run seals before the act)"]
    return out


__all__ = ["build_diagnosis_document", "render_d2"]
