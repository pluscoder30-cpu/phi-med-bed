# -*- coding: utf-8 -*-
"""The CLI wiring: every scan emits a diagnosis report; every step a step report.

The contract:

* ``diagnose`` emits the D1 scan + the D2 diagnosis report + the D3 plan, and
  the chain's LAST receipt is still the suite's own (the chain stays gapless —
  the suite's single seal covers the documents it emitted).
* ``cure`` emits the D7 summary + one D4 step report per module; the D4 count
  equals the family's module count, and EVERY D4 lands on its OWN file (a suite
  that emits several documents of one kind never collides on the disk).
* A family command emits a D4 per module.
* ``nanobot-suite`` emits the D5 telemetry + the D6 quorum minute.
* A refusal emits the D10 record.
* The suite's own ``receipt.sha256`` is the hash of the report INCLUDING the
  documents block, and the chain's sealed sub-report carries that block.

FALSIFIED IF: a document is missing, two documents share a path, a document's
file is absent, the suite's hash does not cover the documents, or the chain's
last receipt is not the suite's own.
"""
from __future__ import annotations

from pathlib import Path

from phibed.cli import PhibedCLI
from phibed.reports import document_sha256


def _cli(tmp_path: Path) -> PhibedCLI:
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")


def test_diagnose_emits_the_scan_the_diagnosis_and_the_plan(tmp_path):
    cli = _cli(tmp_path)
    r = cli.command(["diagnose"])
    assert "error" not in r, r
    kinds = [d["kind"] for d in r["documents"]]
    assert kinds == ["D1", "D2", "D3"], kinds
    for d in r["documents"]:
        assert Path(d["path_md"]).is_file()
        assert Path(d["path_json"]).is_file()
        assert len(d["sha256"]) == 64
    # the chain's LAST receipt is still the suite's own
    assert cli.chain.last()["report"]["kind"] == "diagnosis-suite"
    # and the chain's sealed sub-report carries the documents
    assert cli.chain.last()["report"]["diagnose"]["documents"]


def test_cure_emits_d7_and_a_d4_per_module_each_on_its_own_file(tmp_path):
    cli = _cli(tmp_path)
    r = cli.command(["cure", "--family", "cleanse"])
    assert "error" not in r, r
    kinds = [d["kind"] for d in r["documents"]]
    assert kinds[0] == "D7"
    assert kinds.count("D4") == 5, kinds
    paths = [d["path_md"] for d in r["documents"]]
    assert len(set(paths)) == len(paths), "two documents share a file name"
    for d in r["documents"]:
        assert Path(d["path_md"]).is_file()
    assert cli.chain.last()["report"]["kind"] == "cure-suite"
    # the document's seq is the suite receipt's own seq
    assert r["documents"][0]["seq"] == cli.chain.last()["seq"]


def test_the_suites_own_hash_covers_the_documents_it_emitted(tmp_path):
    """The receipt's sha256 is the content hash of the report WITHOUT its own
    (self-referential) ``receipt`` block — the same convention the chain's
    ``seal`` uses. The point: the hash is taken AFTER the documents block is
    attached, so it COVERS the emitted documents."""
    from phibed.reports import document_sha256
    for argv in (["diagnose"], ["cure", "--family", "cleanse"],
                 ["nanobot-suite"]):
        cli = _cli(tmp_path / argv[0])
        r = cli.command(argv)
        assert "error" not in r, (argv, r)
        sub = cli.chain.last()["report"]
        body = (sub.get("diagnose") or sub.get("cure")
                or sub.get("nanobot_suite"))
        assert body["documents"], argv
        content = {k: v for k, v in body.items() if k != "receipt"}
        assert document_sha256(content) == body["receipt"]["sha256"], argv
        # and the documents' own hashes are the ones the records carry
        for rec, d in zip(body["documents"], r["documents"]):
            assert rec["sha256"] == d["sha256"], argv


def test_a_family_command_emits_a_d4_per_module(tmp_path):
    cli = _cli(tmp_path)
    r = cli.command(["cleanse", "--module", "lung"])
    assert "error" not in r, r
    kinds = [d["kind"] for d in r["documents"]]
    assert kinds == ["D4"], kinds
    assert Path(r["documents"][0]["path_md"]).is_file()


def test_the_nanobot_suite_emits_the_telemetry_and_the_quorum(tmp_path):
    cli = _cli(tmp_path)
    r = cli.command(["nanobot-suite"])
    assert "error" not in r, r
    kinds = {d["kind"] for d in r["documents"]}
    assert "D5" in kinds and "D6" in kinds


def test_a_refusal_emits_the_d10_record(tmp_path):
    cli = _cli(tmp_path)
    r = cli.command(["cure", "--family", "not_a_family"])
    assert r.get("refusal"), r
    kinds = [d["kind"] for d in r["documents"]]
    assert kinds == ["D10"], kinds
    assert Path(r["documents"][0]["path_md"]).is_file()
    assert r["documents"][0]["sha256"]


def test_every_document_is_ascii_safe(tmp_path):
    cli = _cli(tmp_path)
    r = cli.command(["cure", "--family", "kidney"])
    for d in r["documents"]:
        Path(d["path_md"]).read_text(encoding="utf-8").encode("ascii", "strict")


def test_the_written_json_carries_its_own_hash(tmp_path):
    import json
    cli = _cli(tmp_path)
    r = cli.command(["cleanse", "--module", "lung"])
    payload = json.loads(Path(r["documents"][0]["path_json"]).read_text(
        encoding="utf-8"))
    assert payload["sha256"] == r["documents"][0]["sha256"]
