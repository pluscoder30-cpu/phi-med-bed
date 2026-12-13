# -*- coding: utf-8 -*-
"""D3 — the TREATMENT PLAN (before the first step).

From the diagnosis: each finding's address, the declared family that treats its
tissue class, the protocol grammar, the dose grant, and the rehearsal
requirement. The plan points to the D4 step reports; it does not run anything.
"""
from __future__ import annotations

from phibed.reports.render import register
from phibed.reports.templates import ascii_, new_doc, table, wrap

#: The campaign's DECLARED correspondence: the atlas's tissue class -> the
#: family whose grammar treats it. A declared map, never an invented one.
TISSUE_FAMILY = {
    "rhythmic": "heart",
    "immune": "cleanse",
    "mineral": "rebuild",
    "axonal": "brain",
    "sensory": "reshape",
    "cell": "liver",
    "molecular": "rebuild",
    "whole": "survey",
}

#: The shared protocol grammar (every module speaks it).
PROTOCOL = "READ -> TARGET -> SPLICE -> RE-COHERE"

_PLAN_LAW = (
    "Law 190 (the recognition that names the finding) + Law 195/206 (the "
    "restoration) + Law 184 (the self-similar template at every scale) + "
    "Law 171 (the never-zero phi^-1 floor)")

_DECLARATION = (
    "the tissue-class -> family map is the campaign's DECLARED correspondence; "
    "the plan proposes, the rehearsal gates, the quorum releases")


def build_plan_document(suite: dict, *, seq=None, path_key=None, person_id=None,
                        session_id=None, dose_grant=None, law=_PLAN_LAW,
                        declaration=_DECLARATION) -> dict:
    """The D3 document from the DIAGNOSIS SUITE's result dict."""
    structures = suite.get("structures") or []
    findings = []
    for s in structures:
        if not s.get("n_match"):
            continue
        tissue = s.get("tissue_class")
        findings.append({
            "structure": s.get("name"),
            "concept_id": s.get("concept_id"),
            "rung": s.get("primary_rung"),
            "tissue_class": tissue,
            "family": TISSUE_FAMILY.get(tissue, "survey"),
            "codes": [c.get("code") for c in (s.get("match") or [])],
            "protocol": PROTOCOL,
        })
    body = {
        "n_structures": suite.get("n_structures"),
        "n_findings": len(findings),
        "findings": findings,
        "dose_grant": dose_grant,
        "rehearsal": ("every proposed step rehearses (RESOLVE / ANATOMY / "
                      "PHYSICS / EFFECT) before it seals"),
    }
    return new_doc("D3", "the treatment plan", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration)


@register("D3")
def render_d3(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "findings" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    out = [
        f"  structures {b['n_structures']} - findings {b['n_findings']}",
        f"  dose grant: {b['dose_grant'] if b['dose_grant'] is not None else '-'}",
        "-" * 78,
        "THE FINDINGS -> THE PROPOSED FAMILY",
    ]
    out += table(
        ["Structure", "Rung", "Tissue", "Family", "Codes", "Protocol"],
        [[f["structure"], f["rung"], ascii_(f["tissue_class"]),
          ascii_(f["family"]), ", ".join(map(str, f["codes"])) or "-",
          ascii_(f["protocol"])] for f in b["findings"]])
    out += ["-" * 78, "THE REHEARSAL", *wrap(ascii_(b["rehearsal"]))]
    return out


__all__ = ["TISSUE_FAMILY", "PROTOCOL", "build_plan_document", "render_d3"]
