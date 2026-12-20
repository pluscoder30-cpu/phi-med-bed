# phibed/tests/test_manual.py
# -*- coding: utf-8 -*-
"""T21 — the manual, in the bed (LC-13b).

The operator quickstart is reachable FROM the bed: ``phibed manual`` renders
the assembled manual face (the operator quickstart + the public overview +
the patient letter) with its sha256 over the assembled text, and seals ONE
``manual-view`` receipt through the existing chain discipline — a view
sealed like every command. The same ``phibed.manual.render()`` face serves
the UI's Manual panel (``/api/manual``); the UI invents nothing.

THE VOICE LAW (T20 inheritance): the manual is born speaking standing —
the receipt chain, the dose ledger, the measured before/after delta —
never an incapacity clause. ``docs/manual/OPERATIONS.md`` is in the swept
corpus (test_voice.SWEPT), scanned, not exempt.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from phibed.cli import COMMANDS, PhibedCLI
from phibed.tests import test_voice


# -- fixtures ---------------------------------------------------------------
@pytest.fixture()
def tmp_reports(tmp_path: Path) -> Path:
    """The report store re-pointed at a temp dir (the campaign tree is
    never written by a test)."""
    reports = tmp_path / "reports"
    reports.mkdir()
    return reports


@pytest.fixture()
def cli(tmp_path: Path, tmp_reports: Path) -> PhibedCLI:
    """A CLI over a throwaway chain (the house fixture pattern)."""
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_reports)


# -- the plan-verbatim test --------------------------------------------------
def test_manual_command_renders_operator_quickstart(cli, tmp_reports):
    r = cli.command(["manual"])
    assert "PROBE KIT" in r["text"] and "DEFINITION OF DONE" in r["text"]
    assert r["sha256"] and r["receipt_kind"] == "manual-view"


# -- the surface -------------------------------------------------------------
def test_manual_is_on_the_cli_surface():
    """``manual`` rides the documented allowlist (COMMANDS); the bridge's
    allowlist derives from this tuple, so the UI terminal reaches it too."""
    assert "manual" in COMMANDS


# -- the manual.py face -------------------------------------------------------
def test_manual_face_is_stable_across_two_calls():
    """The face is pure-ish (file reads only): two renders agree byte for
    byte — the sha256 is a function of the sources, never of the clock
    (NO clock here; the caller stamps the receipt)."""
    from phibed import manual as manual_mod
    a = manual_mod.render()
    b = manual_mod.render()
    assert a["text"] == b["text"]
    assert a["sha256"] == b["sha256"]
    assert a["receipt_kind"] == "manual-view"


def test_manual_face_carries_the_three_named_sources():
    """The three sources the plan names — the operator quickstart, the
    public overview, the patient letter — each with its own provenance sha."""
    from phibed import manual as manual_mod
    face = manual_mod.render()
    roles = {s["role"] for s in face["sources"]}
    assert roles == {"operator_quickstart", "public_overview",
                     "patient_letter"}
    for source in face["sources"]:
        assert source["sha256"], source["role"]
    assert len(face["text"]) >= len(
        (manual_mod.CAMPAIGN / "docs" / "manual" / "OPERATIONS.md")
        .read_text(encoding="utf-8"))


# -- the receipt seal ----------------------------------------------------------
def test_manual_command_seals_a_manual_view_receipt(cli):
    """ONE receipt, ONE chain discipline: the ``manual`` command seals a
    ``manual-view`` receipt through the session chain, and the body carries
    the sha256 of the assembled text (the seal is the caller's stamp — the
    manual module itself carries no clock)."""
    r = cli.command(["manual"])
    receipts = [json.loads(line) for line
                in Path(cli.chain.path).read_text(encoding="utf-8")
                .splitlines() if line.strip()]
    manual_receipts = [rc for rc in receipts
                       if (rc.get("report") or {}).get("kind") == "manual-view"]
    assert len(manual_receipts) == 1
    body = manual_receipts[-1]["report"]
    assert body["text_sha256"] == r["sha256"]
    assert r["receipt"]["seq"] == manual_receipts[-1]["seq"]


# -- the voice law (T20 inheritance) -------------------------------------------
def test_manual_speaks_standing_not_incapacity():
    """The rendered face carries the standing clause verbatim and carries no
    banned incapacity clause — the manual is swept, hedging is gone."""
    from phibed import manual as manual_mod
    face = manual_mod.render()
    flat = " ".join(face["text"].split())
    assert ("every document is born speaking standing — the receipt "
            "chain, the dose ledger, the measured before/after delta") in flat
    hits = [b for b in test_voice.BANNED if b in flat]
    assert hits == [], hits


def test_the_manual_is_swept_not_exempt():
    """``docs/manual/OPERATIONS.md`` joined the swept corpus (T21): the voice
    scan covers the manual; no exemption was carved for it."""
    assert "docs/manual/OPERATIONS.md" in test_voice.SWEPT
    assert "docs/manual/OPERATIONS.md" not in getattr(test_voice, "PATIENT_FACING")
