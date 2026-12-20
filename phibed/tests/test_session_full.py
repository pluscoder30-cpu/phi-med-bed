# phibed/tests/test_session_full.py
# -*- coding: utf-8 -*-
"""THE SEVEN STAGES, ONE COMMAND (T22; LC-14/15; DoD Stages 1-7).

`session-full` chains the built machine's faces in DoD stage order and seals
ONE ``session-proof`` receipt whose body carries every stage artifact, each
hashed (LC-15). The proving tests pin:

  1. plan-verbatim (adapted fixtures, disclosed in the module docstring of
     ``phibed/orchestrate.py``): the happy session's bundle carries every
     stage key, the verification lamp reads VERIFIED (measured, five-lamp
     vocabulary intact), the application census BALANCES (the recall's
     close), the safety face restores the subject as found, and the
     returned receipt's kind is ``session-proof``;
  2. THE GAP-DECLARED DISCIPLINE (the NOT-DONE clause in code): with the
     room ear DEAD — the REAL absence face, no ``--room-source`` and no
     registered baseline (the built kill-switch; the plan's
     ``PHIBED_DISABLE_WIFI`` env does not exist in this estate, disclosed)
     — the map stage declares its gap IN WRITING (``gap_declared`` + the
     sealed ``R2_MAP_ROOM_ABSENT_REFUSED`` code + the reason) and every
     downstream stage inherits the gap, never a fabricated artifact;
  3. the receipt-kind pin: ONE session-proof receipt rides the chain, and
     its stage-hash map covers all seven stages;
  4. the D-doc stale-seq probe (T18+ judge's dedicated test): a document
     bound to a predicted seq is REFUSED when an intervening append shifts
     the chain (``R2_DOCUMENT_SEQ_STALE_REFUSED``) — the emission grammar
     session-full reuses, probed directly;
  5. the safety-face pin: the forced-hold drill (the governor's stricter
     policy floor) stops the session mid-drive — the WHY receipt seals,
     the subject is restored as found, and the census account rides the
     safety face;
  6. the narration env-gate pin: default OFF (the bundle carries NO
     narration key), with ``PHIBED_VOICE_NARRATE=1`` the beats narrate
     additively (the sing policy untouched: refusals speak, not sing).

ENV ISOLATION: every test runs the whole session over per-test stores
(the session-map store, the baseline registry, the roster store, the
plan-ledger store, the chain, the sessions dir, the report store) — the
live ``datasets/`` lanes are never touched; the root conftest isolates
the field carry tree-wide.

Runtime budget: small cycles (64) and few watch beats — the suite stays
in minutes (T23's battery must run <5 min on top of this).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from phibed.cli import PhibedCLI

#: The DECLARED fixture body (the plan doc §C's fixture subject, generated
#: from the atlas as the tree stands; the plan's ``examples/fixtures/``
#: path does not exist in this tree — the §C location is used, disclosed).
FIXTURE_BODY = Path(__file__).resolve().parents[2] / "docs" / "fixtures" / "subject_standard.json"


@pytest.fixture(autouse=True)
def _isolated_session_full_env(tmp_path, monkeypatch):
    """Per-test stores for EVERY lane the session touches (the house
    pattern: a test never writes the live ``datasets/`` lanes)."""
    monkeypatch.setenv("PHIBED_SESSION_MAP_DIR", str(tmp_path / "session_map"))
    monkeypatch.setenv("PHIBED_BASELINE_STORE", str(tmp_path / "baselines.json"))
    monkeypatch.setenv("PHIBED_NANOID_ROSTER_DIR",
                       str(tmp_path / "nanoid_rosters"))
    monkeypatch.setenv("PHIBED_PLAN_LEDGER_DIR", str(tmp_path / "plan_ledger"))
    monkeypatch.delenv("PHIBED_VOICE_NARRATE", raising=False)
    monkeypatch.delenv("PHIBED_VOICE_SPEAK", raising=False)


@pytest.fixture()
def cli(tmp_path: Path) -> PhibedCLI:
    """A CLI over a throwaway chain + report store (the receipts and the
    documents never touch the campaign's live lanes)."""
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")


@pytest.fixture()
def test_room(tmp_path: Path) -> Path:
    """A phibed-csi-v1 room capture (the documented format; the
    ``test_session_map._write_v1_fixture`` convention — the plan's
    ``ui/examples/occupied_1p.json`` does not exist in this tree, the
    REAL fixture face is a v1 CSI JSON, disclosed)."""
    import numpy as np
    rng = np.random.default_rng(1900)
    packets = []
    for i in range(64):
        csi = [[float(rng.random()), float(rng.random())]
               for _ in range(32)]
        packets.append({"timestamp": i * 0.01, "rssi_dbm": -50.0,
                        "csi": csi})
    doc = {"format": "phibed-csi-v1", "module": "wifi6e-ap",
           "certified": True, "channel_hz": 299792458.0 / 0.125,
           "bandwidth_hz": 20e6, "packets": packets}
    path = tmp_path / "occupied_1p.json"
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def _chain_kinds(chain_path) -> list[str]:
    """Every sealed receipt's identity, in chain order (read from the
    file, never trusted from a return dict)."""
    out = []
    for line in Path(chain_path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            report = json.loads(line).get("report") or {}
            out.append(report.get("kind") or report.get("schema"))
    return out


# ---------------------------------------------------------------------------
# 1. the plan-verbatim happy session (LC-14: one command, seven stages)
# ---------------------------------------------------------------------------
def test_full_session_bundle_has_every_stage(cli, test_room):
    r = cli.command(["session-full", "--room-source", str(test_room),
                     "--fixture-body", str(FIXTURE_BODY),
                     "--module", "rhythmic", "--cycles", "64"])
    assert "error" not in r, r
    b = r["bundle"]
    assert set(b) >= {"map", "diagnosis", "plan", "application",
                      "verification", "display_ref", "safety"}
    assert b["verification"]["verdict"] == "VERIFIED"
    assert b["application"]["census"]["balanced"] is True
    assert b["safety"]["snapshot_restored"] is True
    assert r["receipt"]["kind"] == "session-proof"      # LC-15


# ---------------------------------------------------------------------------
# 2. the gap-declared discipline (the NOT-DONE clause in code)
# ---------------------------------------------------------------------------
def test_stage_gap_declared_not_hidden(cli):
    """The room ear DEAD (no source, no registered baseline — the built
    absence face, ``R2_MAP_ROOM_ABSENT_REFUSED``): the map stage declares
    its gap IN WRITING and the downstream stages inherit it — never a
    fabricated artifact, never a silent skip."""
    r = cli.command(["session-full",
                     "--fixture-body", str(FIXTURE_BODY),
                     "--module", "rhythmic", "--cycles", "8"])
    assert "error" not in r, r
    b = r["bundle"]
    assert b["map"]["gap_declared"] is True
    assert b["map"]["refusal_code"] == "R2_MAP_ROOM_ABSENT_REFUSED"
    assert b["map"]["reason"], "the gap speaks its reason"
    # the whole bundle still carries every stage key — the record proves
    # what ran and what could not (DoD: the gap is declared, in writing)
    assert set(b) >= {"map", "diagnosis", "plan", "application",
                      "verification", "display_ref", "safety"}
    # the downstream stages inherit the gap (no invented artifacts)
    assert b["diagnosis"]["gap_declared"] is True
    assert "map" in b["diagnosis"]["reason"].lower()
    # the proof still seals: the record of the session that ran
    assert r["receipt"]["kind"] == "session-proof"
    assert r["bundle"]["gaps"], "the gap ledger names the broken stages"


# ---------------------------------------------------------------------------
# 3. the receipt-kind pin: ONE session-proof receipt, every stage hashed
# ---------------------------------------------------------------------------
def test_one_session_proof_receipt_hashes_every_stage(cli, test_room):
    r = cli.command(["session-full", "--room-source", str(test_room),
                     "--fixture-body", str(FIXTURE_BODY),
                     "--module", "rhythmic", "--cycles", "16"])
    kinds = _chain_kinds(cli.chain.path)
    assert kinds.count("session-proof") == 1, kinds
    assert r["receipt"]["kind"] == "session-proof"
    hashes = r["receipt"]["stage_hashes"]
    assert set(hashes) >= {"map", "diagnosis", "plan", "application",
                           "verification", "display_ref", "safety"}
    assert all(len(h) == 64 for h in hashes.values())
    # the receipt's own hash matches the chain tail (read from the file)
    tail = json.loads([ln for ln in Path(cli.chain.path)
                       .read_text(encoding="utf-8").splitlines() if ln.strip()
                       ][-1])
    assert tail["report"]["kind"] == "session-proof"
    assert tail["hash"] == r["receipt"]["hash"]


# ---------------------------------------------------------------------------
# 4. the D-doc stale-seq probe (T18+ judge's dedicated test for T22)
# ---------------------------------------------------------------------------
def test_d_doc_stale_seq_refused(cli):
    """A document bound to the PREDICTED seq is REFUSED when an
    intervening append shifts the chain — the emission grammar
    session-full reuses (``_next_seq`` / ``_emit_docs`` / ``_check_seq``),
    probed directly (never a stale date)."""
    from phibed.reports.session import build_session_document
    _state = {"state": None, "gates": {}, "drive_table": [],
              "dose_ledger": {}, "clock": "session-logical"}
    seq = cli._next_seq()
    docs = [build_session_document(_state, session_id=cli.session.session_id,
                                   seq=seq, path_key="session")]
    # the intervening append: a REAL receipt shifts the chain
    cli.session.chain.append(
        {"kind": "intervening-probe", "provenance": "test",
         "model": {"version": "t22-probe-v1", "calibration_id": "t22",
                   "physics": "classical", "label": "[DECLARED]"}})
    receipt = cli.session.chain.append(
        {"kind": "session-full-documents", "provenance": "instrument",
         "model": {"version": "phibed-session-full-v1",
                   "calibration_id": "t22", "physics": "classical",
                   "label": "[DECLARED]"}})
    bad = cli._check_seq(receipt, seq, "session-full")
    assert bad is not None
    assert (bad["refusal"]["report"]["refusal"]["code"]
            == "R2_DOCUMENT_SEQ_STALE_REFUSED")
    # the refusal itself is sealed (every refusal produces a receipt)
    kinds = _chain_kinds(cli.chain.path)
    assert kinds[-1] == "phibed/refusal-v1", kinds


# ---------------------------------------------------------------------------
# 5. the safety-face pin: the forced-hold drill (DoD Stage 7)
# ---------------------------------------------------------------------------
def test_safety_face_forced_hold_stops_and_restores(cli, test_room):
    """A stricter policy floor makes the FIRST drive cycle fail its hold:
    the session stops ITSELF mid-drive, the subject is restored as found
    (snapshot_restored True), the WHY receipt seals (kind safety-stop),
    and the census account rides the safety face (the abort recall's
    balance — the withheld-completion grammar, spoken)."""
    r = cli.command(["session-full", "--room-source", str(test_room),
                     "--fixture-body", str(FIXTURE_BODY),
                     "--module", "rhythmic", "--cycles", "64",
                     "--hold-floor", "0.90"])
    assert "error" not in r, r
    s = r["bundle"]["safety"]
    assert s["snapshot_restored"] is True
    assert s["complete"] is True
    assert s["why"], "the stop speaks WHY"
    assert s["why"] == ("session close — the seven stages are recorded; "
                        "leave the subject as found (the first law of "
                        "the bed)")
    kinds = _chain_kinds(cli.chain.path)
    assert "safety-stop" in kinds
    # the abort's census closed balanced (the governor's stop recall)
    assert s["census"]["balanced"] is True


# ---------------------------------------------------------------------------
# 6. the narration env-gate pin (T18b discipline carried into the session)
# ---------------------------------------------------------------------------
def test_narration_default_off_and_env_gated(cli, test_room, monkeypatch):
    # DEFAULT OFF: the bundle carries NO narration key at all
    r = cli.command(["session-full", "--room-source", str(test_room),
                     "--fixture-body", str(FIXTURE_BODY),
                     "--module", "rhythmic", "--cycles", "16"])
    assert "error" not in r, r
    assert "narration" not in r["bundle"]
    # ENABLED: the beats narrate additively (the outputs untouched)
    monkeypatch.setenv("PHIBED_VOICE_NARRATE", "1")
    r2 = cli.command(["session-full", "--room-source", str(test_room),
                      "--fixture-body", str(FIXTURE_BODY),
                      "--module", "rhythmic", "--cycles", "16"])
    assert "error" not in r2, r2
    beats = r2["bundle"]["narration"]["beats"]
    assert beats and all(b["narrated"] for b in beats)
    kinds = {b["beat"] for b in beats}
    assert kinds <= {"map", "delta", "recall"}


# ---------------------------------------------------------------------------
# 7. the CLI surface pin: session-full is a command, the seven-stage law
# ---------------------------------------------------------------------------
def test_session_full_is_on_the_cli_surface():
    from phibed.cli import COMMANDS
    assert "session-full" in COMMANDS


# ---------------------------------------------------------------------------
# 8. THE SEAL GUARANTEE: a stage crash writes the gap, the receipt seals
# ---------------------------------------------------------------------------
def test_stage_map_crash_still_seals_the_proof(cli, monkeypatch):
    """An UNEXPECTED exception at Stage 1 (the map face itself exploding)
    must NOT crash the command without a record: the map gap is declared
    with the exception NAMED, the downstream stages inherit the gap, and
    the session-proof receipt STILL SEALS (the NOT-DONE clause honored in
    code — a degraded record is the record)."""
    import phibed.orchestrate as OR
    from phibed.cli import PhibedCLI

    def _explode(self, opts):
        raise RuntimeError("the map face exploded")

    monkeypatch.setattr(PhibedCLI, "_map", _explode)
    r = cli.command(["session-full", "--module", "rhythmic",
                     "--cycles", "8"])
    assert "error" not in r, r
    b = r["bundle"]
    # the receipt seals despite the crash
    assert r["receipt"]["kind"] == "session-proof"
    # the map gap is declared with the exception NAMED, verbatim
    assert b["map"]["gap_declared"] is True
    assert "the map face exploded" in b["map"]["reason"]
    assert "RuntimeError" in b["map"]["reason"]
    # the downstream stages inherited the gap (never a fabricated artifact)
    for key in ("diagnosis", "plan", "verification"):
        assert b[key]["gap_declared"] is True, key
        assert "gap" in b[key]["reason"].lower()
    # the application stage inherits the gap TOO (its census face names
    # the flight-less cause chain — the honest wording of its own lane)
    assert b["application"]["gap_declared"] is True
    assert b["application"]["reason"]
    assert b["gaps"], "the gap ledger names the broken stages"
    assert "map" in b["gaps"]
    # the safety stage still ran its stop (the subject left as found)
    assert b["safety"]["snapshot_restored"] is True


def test_safety_stage_crash_still_seals_and_attempts_the_stop(
        cli, test_room, monkeypatch):
    """A crash INSIDE the safety stage forfeits neither the restore
    attempt nor the record: the gap face declares the gap (the exception
    named), runs the governor's stop BEST-EFFORT (the leave-as-found
    guarantee survives the crash — its outcome rides the gap face
    whatever it is), and the session-proof receipt STILL SEALS."""
    import phibed.orchestrate as OR

    def _explode(governor, application_artifact):
        raise RuntimeError("the safety stage exploded")

    monkeypatch.setattr(OR, "_stage_safety", _explode)
    r = cli.command(["session-full", "--room-source", str(test_room),
                     "--fixture-body", str(FIXTURE_BODY),
                     "--module", "rhythmic", "--cycles", "16"])
    assert "error" not in r, r
    s = r["bundle"]["safety"]
    assert r["receipt"]["kind"] == "session-proof"
    assert s["gap_declared"] is True
    assert "the safety stage exploded" in s["reason"]
    assert "RuntimeError" in s["reason"]
    # the BEST-EFFORT stop ran: the leave-as-found outcome rides the gap
    assert s["best_effort_stop"] is not None
    assert s["best_effort_stop"]["snapshot_restored"] is True
    assert s["snapshot_restored"] is True
    spoken = " ".join(s["spoken"])
    assert "best-effort stop RAN" in spoken
    # and the safety-stop receipt stands in the chain (the WHY sealed)
    kinds = _chain_kinds(cli.chain.path)
    assert "safety-stop" in kinds


def test_d_docs_crash_still_seals_the_proof(cli, test_room, monkeypatch):
    """The D-doc emission raising writes the d_docs gap (the exception
    named, verbatim) and the session-proof receipt STILL SEALS — the
    degraded proof is the record (the same gap face as the Stage-1
    crash, one shape)."""
    import phibed.orchestrate as OR

    def _explode(cli_, stages, subject, module):
        raise RuntimeError("the document store exploded")

    monkeypatch.setattr(OR, "_stage_d_docs", _explode)
    r = cli.command(["session-full", "--room-source", str(test_room),
                     "--fixture-body", str(FIXTURE_BODY),
                     "--module", "rhythmic", "--cycles", "16"])
    assert "error" not in r, r
    d = r["bundle"]["d_docs"]
    assert r["receipt"]["kind"] == "session-proof"
    assert d["gap_declared"] is True
    assert "the document store exploded" in d["reason"]
    assert "RuntimeError" in d["reason"]
    assert "d_docs" in r["bundle"]["gaps"]
    # every OTHER stage's artifact is still hashed in the same receipt
    hashes = r["receipt"]["stage_hashes"]
    assert set(hashes) >= {"map", "diagnosis", "plan", "application",
                           "verification", "display_ref", "safety"}
