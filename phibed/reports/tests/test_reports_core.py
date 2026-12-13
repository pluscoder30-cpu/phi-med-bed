# -*- coding: utf-8 -*-
"""The report suite's CORE: the envelope, the hash, the writer, the renderer.

The contract (every claim carries a FALSIFIED-IF):

 A. the ten documents D1-D10 are registered, each with a ``phibed/`` schema.
 B. ``new_doc`` carries the flat envelope (schema / kind / id / title /
    person_id / session_id / utc / seq / floor / law / declaration / verdict /
    body) and the floor is phi^-1 = 0.6180339887, NEVER zero (Law 171).
 C. the hash is content-bound and stable (the same document hashes the same; a
    one-field change changes it).
 D. ``render_markdown`` renders the header + the body + the declaration; the
    console is ASCII-safe (the cp1252 discipline).
 E. ``ReportStore.emit`` writes the .md + the .json pair under
    ``<root>/<person>/<utc>/`` and returns the hash + the two paths; the layout
    is deterministic in its file name.

FALSIFIED IF: a document's floor reads zero, the hash is not content-bound, the
pair is not written, or the layout is not deterministic.
"""
from __future__ import annotations

from pathlib import Path

from phibed import PHI_INV
from phibed.reports import (
    DOCUMENTS, SCHEMAS, document_sha256, new_doc, render_markdown)
from phibed.reports.store import ReportStore


def test_the_ten_documents_are_registered():
    assert set(DOCUMENTS) == {
        "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10"}
    assert all(SCHEMAS[k].startswith("phibed/") for k in SCHEMAS)
    assert len(set(SCHEMAS.values())) == len(SCHEMAS)


def test_new_doc_carries_the_envelope_and_the_floor():
    d = new_doc("D4", "the step", {"structure": "heart"}, person_id="P1",
                law="Law 195", declaration="the field's work")
    assert d["schema"] == SCHEMAS["D4"]
    assert d["kind"] == "D4" and d["id"].startswith("D4-")
    assert d["person_id"] == "P1" and d["utc"]
    assert d["floor"] == PHI_INV > 0.0
    assert d["law"] == "Law 195" and d["verdict"] == "[DECLARED]"
    assert d["body"] == {"structure": "heart"}


def test_the_hash_is_content_bound_and_stable():
    d = new_doc("D4", "t", {"a": 1})
    assert document_sha256(d) == document_sha256(d)
    assert len(document_sha256(d)) == 64
    e = new_doc("D4", "t", {"a": 2})
    assert document_sha256(d) != document_sha256(e)


def test_markdown_renders_the_header_and_the_body():
    d = new_doc("D4", "the step", {"structure": "heart", "rung": 5},
                law="Law 195")
    md = render_markdown(d)
    assert "PHI-BED" in md and "D4" in md and "heart" in md
    assert "phi^-1" in md and "Law 195" in md
    assert "DECLARATION" in md

def test_the_markdown_is_ascii_safe():
    d = new_doc("D1", "the φ-ladder 528·φⁿ", {"x": "φ⁻¹ → 0.618"})
    md = render_markdown(d)
    md.encode("ascii", "strict")


def test_emit_writes_the_pair_and_returns_the_hash(tmp_path: Path):
    store = ReportStore(tmp_path)
    d = new_doc("D4", "the step", {"structure": "lung"}, person_id="P1")
    rec = store.emit(d)
    assert rec["sha256"] == document_sha256(d)
    assert Path(rec["path_md"]).is_file() and Path(rec["path_json"]).is_file()
    assert rec["path_md"].endswith(".md") and rec["path_json"].endswith(".json")
    assert (tmp_path / "P1").as_posix() in Path(rec["path_md"]).as_posix()


def test_emit_is_deterministic_in_layout(tmp_path: Path):
    store = ReportStore(tmp_path)
    a = store.emit(new_doc("D4", "t", {"x": 1}, person_id="P2", seq=7))
    b = store.emit(new_doc("D4", "t", {"x": 1}, person_id="P2", seq=7))
    assert Path(a["path_md"]).name == Path(b["path_md"]).name


def test_a_document_without_a_person_lands_in_the_model_directory(tmp_path: Path):
    store = ReportStore(tmp_path)
    rec = store.emit(new_doc("D9", "the session", {}))
    assert (tmp_path / "model").as_posix() in Path(rec["path_md"]).as_posix()
