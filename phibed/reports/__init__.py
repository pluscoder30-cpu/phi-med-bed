# -*- coding: utf-8 -*-
"""phibed/reports — the D1-D10 document suite (every scan + every step).

Every scan makes a diagnosis report (D2); every treatment step makes a step
report (D4); every session makes a session record (D9). Each is written AND
printed, from a fixed professional template, hash-bound to the receipt chain.

The suite is a RENDERER + a WRITER — never a new source of numbers. Every
document is built from result dicts that already exist (the diagnosis suite,
the cure suite, the family runs, the nanobot telemetry, the quorum).

The floor is the phi-ground ``phi^-1 = 0.6180339887`` (Law 171), never zero.
"""
from __future__ import annotations

from phibed.reports.templates import (
    DECLARATION, DOCUMENTS, SCHEMAS, canonical_json, document_sha256, new_doc)
from phibed.reports.store import ReportStore

#: The import side effect that registers every per-kind body renderer.
from phibed.reports import render as _render  # noqa: F401,E402
from phibed.reports import cure as _cure  # noqa: F401,E402
from phibed.reports import diagnosis as _diagnosis  # noqa: F401,E402
from phibed.reports import plan as _plan  # noqa: F401,E402
from phibed.reports import progress as _progress  # noqa: F401,E402
from phibed.reports import quorum as _quorum  # noqa: F401,E402
from phibed.reports import refusal as _refusal  # noqa: F401,E402
from phibed.reports import scan as _scan  # noqa: F401,E402
from phibed.reports import session as _session  # noqa: F401,E402
from phibed.reports import step as _step  # noqa: F401,E402
from phibed.reports import telemetry as _telemetry  # noqa: F401,E402


def render_markdown(doc) -> str:
    """The document's markdown (the header + the registered body + the footer)."""
    from phibed.reports.render import render_markdown as _rm
    return _rm(doc)


def emit(doc, root) -> dict:
    """Write a document pair under ``root`` (a convenience over ReportStore)."""
    return ReportStore(root).emit(doc)


__all__ = ["DECLARATION", "DOCUMENTS", "SCHEMAS", "ReportStore",
           "canonical_json", "document_sha256", "emit", "new_doc",
           "render_markdown"]
