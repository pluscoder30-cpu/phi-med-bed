# -*- coding: utf-8 -*-
"""D6 — the QUORUM MINUTE (every release's vote).

The swarm agrees before it acts (Law 203). The minute records the voters, the
ayes/nays, the agreement coherence, the phi-lock, and the refusal (if any).
"""
from __future__ import annotations

from phibed import C_CRIT
from phibed.reports.render import register
from phibed.reports.templates import ascii_, fmt_number, new_doc, table

_QUORUM_LAW = (
    "Law 203 (synchronization locks at phi - the phi-coupling consensus) + "
    "Law 190 (the vote's match strength is the squared projection) + "
    "Law 195 (life = coherence maintenance above C_crit) + "
    "Law 171 (the never-zero phi^-1 floor)")

_DECLARATION = (
    "nobody acts alone: the release needs the target represented, a majority "
    "of ayes, at least two ayes, and the agreement coherence at or above "
    f"C_crit = {C_CRIT} (the phi-lock)")


def build_quorum_document(vote: dict, *, program_id=None, technique=None,
                          seq=None, path_key=None, person_id=None, session_id=None,
                          law=_QUORUM_LAW, declaration=_DECLARATION) -> dict:
    """The D6 document from a quorum vote's result dict."""
    body = {
        "program_id": program_id,
        "technique": technique,
        "n_voters": vote.get("n_voters"),
        "n_aye": vote.get("n_aye"),
        "n_nay": vote.get("n_nay"),
        "agreement_coherence": vote.get("agreement_coherence"),
        "mean_pairwise_overlap": vote.get("mean_pairwise_overlap"),
        "quorum_threshold": vote.get("quorum_threshold"),
        "quorum_floor": vote.get("quorum_floor"),
        "quorum_min_aye": vote.get("quorum_min_aye"),
        "target_represented": vote.get("target_represented"),
        "enough_ayes": vote.get("enough_ayes"),
        "majority": vote.get("majority"),
        "phi_locked": vote.get("phi_locked"),
        "quorum_ok": vote.get("quorum_ok"),
        "refusal_code": vote.get("refusal_code"),
        "k_c": vote.get("k_c"), "k_phi": vote.get("k_phi"),
        "collective_phi": vote.get("collective_phi"),
        "votes": vote.get("votes") or [],
    }
    verdict = "[DECLARED]" if vote.get("quorum_ok") else "[REFUSED]"
    return new_doc("D6", "the quorum minute", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration, verdict=verdict)


@register("D6")
def render_d6(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "n_voters" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    out = [
        f"  program {b.get('program_id') or '-'} - "
        f"technique {b.get('technique') or '-'}",
        f"  voters {b['n_voters']} - aye {b['n_aye']} - nay {b['n_nay']}",
        f"  agreement coherence {fmt_number(b['agreement_coherence'] or 0.0)} "
        f"- threshold {fmt_number(b['quorum_threshold'] or 0.0)} "
        f"- phi-locked {b['phi_locked']}",
        f"  target represented {b['target_represented']} - "
        f"enough ayes {b['enough_ayes']} - majority {b['majority']}",
        f"  released {b['quorum_ok']}"
        + (f" - refusal {b['refusal_code']}" if not b["quorum_ok"] else ""),
    ]
    if b.get("votes"):
        out += ["-" * 78, "THE VOTERS"]
        out += table(
            ["Squad", "Rung", "Aye", "Match", "Projection", "On ladder"],
            [[v.get("squad_id"), v.get("rung"), v.get("aye"),
              fmt_number(v.get("match_strength") or 0.0),
              fmt_number(v.get("projection") or 0.0),
              v.get("on_ladder")] for v in b["votes"]])
    if b.get("collective_phi") is not None:
        out += [f"  collective phi {fmt_number(b['collective_phi'])}",
                f"  k_c {fmt_number(b.get('k_c') or 0.0)} - "
                f"k_phi {fmt_number(b.get('k_phi') or 0.0)}"]
    return out


__all__ = ["build_quorum_document", "render_d6"]
