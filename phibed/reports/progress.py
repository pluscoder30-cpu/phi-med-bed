# -*- coding: utf-8 -*-
"""D8 — the PROGRESS NOTE (the chain read-back across sessions).

The note reads the append-only chain and states the trajectory: what was sealed,
in what order, under which law. It invents nothing — every row is a receipt.
"""
from __future__ import annotations

import json
from pathlib import Path

from phibed.reports.render import register
from phibed.reports.templates import ascii_, new_doc, table

_PROGRESS_LAW = (
    "the append-only chain (C43/C46) + Law 201 (memory conservation) + "
    "Law 195/206 (the maintained coherence) + Law 171 (the never-zero floor)")

_DECLARATION = (
    "the progress note is the chain's own read-back: every row is a sealed "
    "receipt; a receipt that is not in the chain is not a record")


def read_chain(path) -> list:
    """Read the chain's receipts (read-only; a missing file is an empty chain)."""
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def build_progress_note(chain, *, seq=None, path_key=None, person_id=None, session_id=None,
                        law=_PROGRESS_LAW, declaration=_DECLARATION) -> dict:
    """The D8 document from a chain path (or a list of receipts)."""
    rows = read_chain(chain) if isinstance(chain, (str, Path)) else list(chain)
    entries = []
    for r in rows:
        report = r.get("report") or {}
        entries.append({
            "seq": r.get("seq"),
            "t_iso": r.get("t_iso"),
            "kind": report.get("kind") or report.get("schema"),
            "physics": (r.get("model") or {}).get("physics"),
            "law": (r.get("model") or {}).get("law"),
            "hash": r.get("hash"),
        })
    body = {
        "n_records": len(entries),
        "first_seq": entries[0]["seq"] if entries else None,
        "last_seq": entries[-1]["seq"] if entries else None,
        "entries": entries,
    }
    return new_doc("D8", "the progress note", body, person_id=person_id,
                   session_id=session_id, seq=seq, path_key=path_key, law=law,
                   declaration=declaration)


@register("D8")
def render_d8(doc) -> list:
    from phibed.reports.render import render_body_generic
    if "entries" not in doc["body"]:
        return render_body_generic(doc)
    b = doc["body"]
    out = [
        f"  records {b['n_records']} - first seq {b['first_seq']} - "
        f"last seq {b['last_seq']}",
        "-" * 78,
        "THE TRAJECTORY",
    ]
    out += table(
        ["Seq", "UTC", "Kind", "Physics", "Hash"],
        [[e.get("seq"), ascii_(e.get("t_iso")), ascii_(e.get("kind")),
          ascii_(e.get("physics")), ascii_(e.get("hash"))]
         for e in b["entries"]])
    return out


__all__ = ["read_chain", "build_progress_note", "render_d8"]
