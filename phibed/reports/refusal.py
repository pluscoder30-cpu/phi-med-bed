# -*- coding: utf-8 -*-
"""D10 — the REFUSAL RECORD (every refusal is a sealed record).

A refusal is never a silent pass: it is a code, a reason, the sealed envelope,
and the step that refused. This is the only document whose verdict is
``[REFUSED]``.
"""
from __future__ import annotations

from phibed.reports.render import register
from phibed.reports.templates import ascii_, new_doc, wrap

_REFUSAL_LAW = (
    "Law 171 (the never-zero phi^-1 floor - a refusal never resets to zero) + "
    "Law 183 (the emergence threshold C_crit) + Law 203 (the quorum) + "
    "Law 7 (the metered dose - an overrun is refused, never truncated)")

_DECLARATION = (
    "a refusal is a sealed, hash-bound record: the code, the reason, the "
    "envelope, and the step that refused; a refusal is never a silent pass")


def build_refusal_record(receipt: dict, *, step=None, seq=None, path_key=None, person_id=None,
                         session_id=None, law=_REFUSAL_LAW,
                         declaration=_DECLARATION) -> dict:
    """The D10 document from a sealed refusal receipt."""
    report = receipt.get("report") or {}
    refusal = report.get("refusal") or {}
    body = {
        "code": refusal.get("code"),
        "reason": refusal.get("reason"),
        "step": step,
        "receipt_schema": report.get("schema"),
        "seal": {
            "seq": receipt.get("seq"),
            "hash": receipt.get("hash"),
            "input_sha256": (receipt.get("input") or {}).get("sha256"),
            "clock": receipt.get("clock"),
            "t_iso": receipt.get("t_iso"),
        },
        "physics": (report.get("model") or {}).get("physics"),
    }
    return new_doc("D10", f"the refusal - {refusal.get('code') or 'unknown'}",
                   body, person_id=person_id, session_id=session_id, seq=seq, path_key=path_key,
                   law=law, declaration=declaration, verdict="[REFUSED]")


@register("D10")
def render_d10(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "seal" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    seal = b["seal"]
    out = [
        f"  code   : {ascii_(b.get('code'))}",
        f"  step   : {ascii_(b.get('step')) or '-'}",
        "  reason :",
        *wrap(ascii_(b.get("reason")) or "-"),
        "-" * 78,
        "THE SEAL",
        f"  seq {seal.get('seq')} - clock {ascii_(seal.get('clock'))} - "
        f"t_iso {ascii_(seal.get('t_iso'))}",
        f"  hash {ascii_(seal.get('hash'))}",
        f"  input sha256 {ascii_(seal.get('input_sha256'))}",
        f"  physics {ascii_(b.get('physics'))}",
    ]
    return out


__all__ = ["build_refusal_record", "render_d10"]
