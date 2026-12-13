# -*- coding: utf-8 -*-
"""D9 — the SESSION RECORD (the drive, the dose, the gates, the receipts)."""
from __future__ import annotations

from phibed.reports.render import register
from phibed.reports.templates import ascii_, fmt_number, new_doc, table

_SESSION_LAW = (
    "Law 7 (the metered dose: served + owed == granted) + Law 195/206 (the "
    "carried coherence) + Law 171 (the never-zero phi^-1 floor) + "
    "the four gates (LOCK / BOX / REGISTER / BIOCOUPLE)")

_DECLARATION = (
    "the session's drive table, dose ledger, gates and receipts; the drive is "
    "the only actuator — every treatment's RE-COHERE is a drive row")


def build_session_document(state: dict, *, seq=None, path_key=None, person_id=None,
                           session_id=None, law=_SESSION_LAW,
                           declaration=_DECLARATION) -> dict:
    """The D9 document from a session state dict."""
    body = {
        "state": state.get("state"),
        "gates": state.get("gates") or {},
        "n_drive_rows": len(state.get("drive_table") or []),
        "drive_table_sha256": state.get("drive_table_sha256"),
        "dose_ledger": state.get("dose_ledger") or {},
        "omega_C_cross_check": state.get("omega_C_cross_check") or {},
        "quarantined": state.get("quarantined"),
        "clock": state.get("clock"),
        "chain": state.get("chain"),
    }
    return new_doc("D9", "the session record", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration)


@register("D9")
def render_d9(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "gates" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    out = [
        f"  state {ascii_(b.get('state'))} - clock {ascii_(b.get('clock'))} - "
        f"quarantined {b.get('quarantined')}",
        "-" * 78,
        "1. THE GATES",
    ]
    out += table(["Gate", "Passed"],
                 [[k, v] for k, v in sorted((b["gates"] or {}).items())])
    out += ["-" * 78, "2. THE DRIVE",
            f"  rows {b['n_drive_rows']} - "
            f"table sha256 {ascii_(b.get('drive_table_sha256'))}"]
    out += ["-" * 78, "3. THE DOSE LEDGER (Law 7)"]
    out += table(["Field", "Value"],
                 [[k, ascii_(v)] for k, v in sorted((b["dose_ledger"] or {}).items())])
    out += ["-" * 78, "4. THE CROSS-CHECK",
            f"  {ascii_(b.get('omega_C_cross_check'))}"]
    return out


__all__ = ["build_session_document", "render_d9"]
