# -*- coding: utf-8 -*-
"""The report writer: the path convention + the hash (never a chain append).

``<root>/<person>/<UTC>/<document-id>[-<seq>].md`` + ``.json``

The writer writes; it never seals. The CALLER decides whether the document's
hash is bound into a chain receipt — that keeps the chain gapless and lets a
suite seal ONE receipt that covers every document it emitted.
"""
from __future__ import annotations

import json
from pathlib import Path

from phibed.reports.templates import document_sha256


class ReportStore:
    """Writes the document pair for a root directory."""

    def __init__(self, root):
        self.root = Path(root)

    def path_for(self, doc) -> tuple:
        """The ``(md, json)`` pair's paths (the deterministic layout).

        The ``id`` is unique per document — ``new_doc(..., path_key=...)`` — so
        a suite that emits several documents of one kind writes several files,
        never one file overwritten by its sibling.
        """
        person = str(doc.get("person_id") or "model")
        stamp = str(doc["utc"])
        seq = doc.get("seq")
        tail = doc["id"] + (f"-{seq}" if seq is not None else "")
        out = self.root / person / stamp
        out.mkdir(parents=True, exist_ok=True)
        return out / f"{tail}.md", out / f"{tail}.json"

    def emit(self, doc) -> dict:
        """Write the ``.md`` + the ``.json``; return the paths + the hash.

        The ``.json`` carries its OWN ``sha256`` — the content hash of the
        document. The field is added AFTER the hash is taken, so the hash is
        the hash of the document's content, never of its own label.
        """
        from phibed.reports.render import render_markdown
        md_path, json_path = self.path_for(doc)
        md_path.write_text(render_markdown(doc), encoding="utf-8")
        payload = dict(doc)
        payload["sha256"] = document_sha256(doc)
        json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=True,
                                        default=str), encoding="utf-8")
        return {"kind": doc["kind"], "id": doc["id"], "seq": doc.get("seq"),
                "sha256": document_sha256(doc), "path_md": str(md_path),
                "path_json": str(json_path)}


__all__ = ["ReportStore"]
