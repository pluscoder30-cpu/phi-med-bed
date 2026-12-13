# phibed/tests/test_regen_docs.py
# -*- coding: utf-8 -*-
"""THE REGEN D-DOCUMENT LOCKS (LC-05) — every regen beat its document.

The regen estate GROWS the lattice — and a growth without a record is a
growth nobody can audit. T18's contract:

 (a) the cassette run seals a D4 per STAGE (the cast / the clock / the
     dispatch — the step template: stage name + order + parameters +
     the seat/cast reference, T17's ``cast_ref`` when a stage consumed
     a published cast, ABSENT-spoken when it did not) + the completion
     D7 — every document carrying its ``sha256``;
 (b) the D4 bodies speak the stage facts (no invented number; the
     no-cast stage speaks ``cast_ref`` ABSENT — the T17 interplay);
 (c) the completion D7 carries the stage summary, the counts, the
     emitted documents' kinds/shas, and the final coherence state
     spoken (chain-cite-able for the session record, T03/T11);
 (d) ONE chain receipt covers the emitted documents (the house's
     established suite pattern — the suite's own hash covers the
     documents block it sealed);
 (e) the watch path seals D5 beats reusing the monitor's EXISTING beat
     bodies (body parity with the pre-existing ``regen-watch`` receipt
     facts — no new body computation);
 (f) additive-only: the existing regen output keys are untouched (the
     pre-existing cassette/monitor contracts stay green unchanged);
 (g) emit-path failure containment: if the report store is unwritable,
     the run SPEAKS the failure and CONTINUES — the facts live in the
     receipt body (the house's session-map posture: unwritable is
     spoken, Law 171), never a crash, never a silent loss.

ENV isolation: every CLI here runs over a THROWAWAY chain + a tmp
report store (the reports/tests house pattern) — a test never writes
the campaign's live record lane.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from phibed.cli import PhibedCLI


@pytest.fixture()
def cli(tmp_path: Path) -> PhibedCLI:
    """A CLI over a throwaway chain + report store (the receipts and the
    documents never touch the campaign's live lanes)."""
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")


@pytest.fixture()
def regen_cassette_run(cli: PhibedCLI) -> dict:
    """One full cassette run (the laid posture: the ledger funds the fold)."""
    return cli.command(["regen", "--organ", "heart",
                        "--remnant", "0.9", "--ledger", "50"])


# ---------------------------------------------------------------------------
# (a) the plan-verbatim lock: D4s + the completion D7, all hash-bound
# ---------------------------------------------------------------------------
def test_cassette_seals_d4_and_completion_d7(cli, regen_cassette_run):
    docs = regen_cassette_run["documents"]
    kinds = {d["kind"] for d in docs}
    assert {"D4", "D7"} <= kinds and all(d["sha256"] for d in docs)


def test_cassette_seals_a_d4_per_stage_on_its_own_file(
        cli, regen_cassette_run):
    """Three stages (the cast -> the clock -> the dispatch), each a D4 on
    its OWN file (a suite that emits several documents of one kind never
    collides on the disk)."""
    docs = regen_cassette_run["documents"]
    d4s = [d for d in docs if d["kind"] == "D4"]
    assert len(d4s) == 3, kinds(documents=docs)
    paths = [d["path_md"] for d in d4s]
    assert len(set(paths)) == len(paths), "two D4s share a file name"
    for d in d4s:
        assert Path(d["path_md"]).is_file()
        assert Path(d["path_json"]).is_file()
    orders = sorted(json.loads(Path(d["path_json"]).read_text(
        encoding="utf-8"))["body"]["order"] for d in d4s)
    assert orders == [1, 2, 3], orders
    stages = [json.loads(Path(d["path_json"]).read_text(
        encoding="utf-8"))["body"]["stage"] for d in d4s]
    assert stages == ["the cast", "the clock", "the dispatch"], stages


# ---------------------------------------------------------------------------
# (b) the D4 bodies speak the stage's template facts (the T17 interplay)
# ---------------------------------------------------------------------------
def test_d4_bodies_carry_the_stage_template_facts(cli, regen_cassette_run):
    docs = regen_cassette_run["documents"]
    d4s = [d for d in docs if d["kind"] == "D4"]
    bodies = [json.loads(Path(d["path_json"]).read_text(
        encoding="utf-8"))["body"] for d in d4s]
    clock = next(b for b in bodies if b["stage"] == "the clock")
    # the clock stage's own computed facts ride the body verbatim
    cas = regen_cassette_run["cassette"]
    assert clock["facts"]["cascade_hours"] == cas["cascade_hours"]
    assert clock["facts"]["void_cells"] == cas["void_cells"]
    assert clock["parameters"]["cells"] > 0
    dispatch = next(b for b in bodies if b["stage"] == "the dispatch")
    assert dispatch["facts"]["lots_sum_g"] == cas["lots_sum_g"]
    assert len(dispatch["facts"]["lots"]) == len(cas["lots"])
    cast = next(b for b in bodies if b["stage"] == "the cast")
    assert cast["facts"]["seat_histogram"], "the seat mix is absent"


def test_no_cast_stage_speaks_cast_ref_absent(cli, regen_cassette_run):
    """The cassette path computes its register inline (the Foundry's
    ``canon_register``) — no T17 published cast envelope is consumed, so
    EVERY stage's D4 speaks ``cast_ref`` ABSENT, never a fabricated ref."""
    docs = regen_cassette_run["documents"]
    d4s = [d for d in docs if d["kind"] == "D4"]
    for d in d4s:
        body = json.loads(Path(d["path_json"]).read_text(
            encoding="utf-8"))["body"]
        assert body["cast"]["cast_ref"] is None
        spoken = body["cast"]["spoken"]
        assert "ABSENT" in spoken, spoken
        assert "inline" in spoken or "canon_register" in spoken, spoken


# ---------------------------------------------------------------------------
# (c) the completion D7 (the session-record's chain-cite-able close)
# ---------------------------------------------------------------------------
def test_completion_d7_carries_the_run_close(cli, regen_cassette_run):
    docs = regen_cassette_run["documents"]
    d7 = next(d for d in docs if d["kind"] == "D7")
    payload = json.loads(Path(d7["path_json"]).read_text(encoding="utf-8"))
    body = payload["body"]
    cas = regen_cassette_run["cassette"]
    # the stage summary + the counts
    assert body["organ"] == "heart"
    assert body["n_stages"] == 3
    assert body["counts"]["n_lots"] == len(cas["lots"])
    assert body["counts"]["void_mass_g"] == cas["void_mass_g"]
    # the emitted documents' kinds/shas (the D4 records, chain-cite-able)
    assert {b["kind"] for b in body["documents"]} == {"D4"}
    assert all(len(b["sha256"]) == 64 for b in body["documents"])
    # the final coherence state SPOKEN (never an invented number)
    fc = body["final_coherence"]
    assert 0.0 < fc["c_carried"] <= 1.0
    assert fc["c_target"] == 0.95
    assert fc["c_crit"] == 0.563263   # Law 183 — never phi_constants.C_CRIT
    assert fc["verdict"], "the final coherence's verdict code is absent"


# ---------------------------------------------------------------------------
# (d) ONE receipt covers the emitted documents (the house suite pattern)
# ---------------------------------------------------------------------------
def test_one_receipt_covers_the_emitted_docs(cli, regen_cassette_run):
    last = cli.chain.last()["report"]
    cas_doc = last["cassette"]
    # the sealed sub-report carries the documents block
    assert cas_doc["documents"], "the receipt's documents block is absent"
    kinds = [d["kind"] for d in cas_doc["documents"]]
    assert kinds.count("D4") == 3 and kinds.count("D7") == 1, kinds
    # the records' hashes are the ones the returned documents carry
    for rec, d in zip(cas_doc["documents"], regen_cassette_run["documents"]):
        assert rec["sha256"] == d["sha256"]
    # the suite's own hash covers the documents it emitted
    from phibed.reports import document_sha256
    content = {k: v for k, v in cas_doc.items() if k != "receipt"}
    assert document_sha256(content) == cas_doc["receipt"]["sha256"]


# ---------------------------------------------------------------------------
# (e) the watch path: D5 beats reusing the EXISTING beat bodies (parity)
# ---------------------------------------------------------------------------
def test_watch_seals_d5_beats_with_body_parity(cli):
    r = cli.command(["regen", "--watch", "3", "--organ", "femur"])
    assert r["mode"] == "watch"
    docs = r["documents"]
    assert [d["kind"] for d in docs] == ["D5", "D5", "D5"], docs
    for i, d in enumerate(docs):
        payload = json.loads(Path(d["path_json"]).read_text(
            encoding="utf-8"))
        # BODY PARITY: the D5's beat body is the pre-existing receipt
        # fact, lifted verbatim — the document and the receipt can
        # never disagree (no new body computation, LC-05)
        assert payload["body"]["beat"] == r["beats"][i]
        assert payload["body"]["organ"] == "femur"
        assert d["sha256"] == payload["sha256"]


def test_watch_receipt_covers_its_d5s(cli):
    r = cli.command(["regen", "--watch", "2"])
    last = cli.chain.last()["report"]
    recs = last["documents"]
    assert [d["kind"] for d in recs] == ["D5", "D5"], recs
    for rec, d in zip(recs, r["documents"]):
        assert rec["sha256"] == d["sha256"]


# ---------------------------------------------------------------------------
# (f) additive-only: the existing regen output keys are untouched
# ---------------------------------------------------------------------------
def test_additive_only_existing_cassette_keys(cli, regen_cassette_run):
    assert regen_cassette_run["command"] == "regen"
    assert regen_cassette_run["mode"] == "cassette"
    cas = regen_cassette_run["cassette"]
    # every pre-existing cassette body key still carries its value
    for k in ("organ", "sex", "remnant_r", "void_cells", "c0_of_void",
              "cascade_hours", "tower_gait", "seat_gates", "void_mass_g",
              "lots", "lots_sum_g", "ledger", "viability", "refused",
              "refusal_code"):
        assert k in cas, k
    assert regen_cassette_run["declaration"]
    assert regen_cassette_run["residency"]
    assert regen_cassette_run["receipt"]["seq"] > 0


def test_additive_only_refused_cassette_still_seals(cli):
    """The shortfall run's existing surface (the refusal keys) is untouched
    — and the refused run STILL seals its record (a refusal is a record)."""
    r = cli.command(["regen", "--organ", "heart", "--ledger", "0.001"])
    assert r["cassette"]["refused"] is True
    assert r["cassette"]["refusal_code"] == \
        "R2_DISPATCH_LEDGER_SHORTFALL_REFUSED"
    assert "note" in r
    kinds = {d["kind"] for d in r["documents"]}
    assert {"D4", "D7"} <= kinds, kinds
    d7 = next(d for d in r["documents"] if d["kind"] == "D7")
    body = json.loads(Path(d7["path_json"]).read_text(
        encoding="utf-8"))["body"]
    assert body["counts"]["refusal_code"] == \
        "R2_DISPATCH_LEDGER_SHORTFALL_REFUSED"


def test_additive_only_watch_keys(cli):
    r = cli.command(["regen", "--watch", "2"])
    assert r["command"] == "regen" and r["mode"] == "watch"
    assert r["watch"]["n_beats"] == 2
    assert len(r["beats"]) == 2
    assert r["declaration"]
    assert r["receipt"]["seq"] > 0


# ---------------------------------------------------------------------------
# (g) emit-path failure containment: the house posture (spoken, continue)
# ---------------------------------------------------------------------------
def test_emit_failure_is_spoken_and_the_run_continues(cli, monkeypatch):
    from phibed.reports.store import ReportStore

    def _unwritable(self, doc):
        raise OSError("disk full (the test's unwritable store)")

    monkeypatch.setattr(ReportStore, "emit", _unwritable)
    r = cli.command(["regen", "--organ", "heart",
                     "--remnant", "0.9", "--ledger", "50"])
    # the run CONTINUES (the house's session-map posture: the save
    # failure is spoken, the record lives in the receipt body)
    assert r["mode"] == "cassette"
    assert r["cassette"]["refused"] is False
    assert r["documents"] == []
    assert "unwritable" in r["spoken"], r["spoken"]
    assert "Law 171" in r["spoken"] or "spoken" in r["spoken"]
    # the facts live in the receipt body (the record is not lost)
    last = cli.chain.last()["report"]
    assert last["cassette"]["lots_sum_g"] > 0
    assert last["cassette"]["documents"] == []
    assert "unwritable" in last["cassette"]["spoken"]
    # and the chain's own receipt is still sealed (the run never crashes)
    assert last["kind"] == "regen-cassette"


def test_watch_emit_failure_is_spoken_and_the_run_continues(
        cli, monkeypatch):
    from phibed.reports.store import ReportStore

    def _unwritable(self, doc):
        raise OSError("disk full (the test's unwritable store)")

    monkeypatch.setattr(ReportStore, "emit", _unwritable)
    r = cli.command(["regen", "--watch", "2"])
    assert r["mode"] == "watch"
    assert r["documents"] == []
    assert "unwritable" in r["spoken"], r["spoken"]
    assert len(r["beats"]) == 2
    assert cli.chain.last()["report"]["documents"] == []


def kinds(documents):
    return {d["kind"] for d in documents}
