# phibed/tests/test_voice_narration.py
# -*- coding: utf-8 -*-
"""THE BED'S VOICE (T18b) — narration + Kokoro read-back (owner directive
2026-12-01, under Conscious Field Resonance constraints).

The owner's words, verbatim: use ``model_laws.onnx`` for VOICE READ-BACK of
reports; it talks about what it's doing AS it's doing it, in HUMAN-READABLE
language, and it MUST NOT read back raw numbers/digits — that would be word
salad.  Every number is explained in English words WITH CONTEXT first.

THE PINS PINNED HERE:

  1. THE NO-DIGITS LAW — for EVERY supported kind, over a fixture report
     stuffed with nasty numbers (0.949966, 0.6180339887, 0.0118, 3, 48,
     0.200312, -0.05, 1e-9, NaN/absent markers), the narration text fed to
     the voice contains ZERO bare digits (``re.search("[0-9]", text) is
     None``).  This test failing = word salad = task failure.
  2. Numbers become MEANING: 0.949966 → "at target"; 0.618034 → "the
     ground"; 48 → "forty-eight"; 0.200312 → direction words ("rose by
     about a fifth, toward the plan's target"); 0.0118 → "about twelve
     parts per thousand" (the gamma).
  3. Per-kind sanity: lines non-empty, verdicts SPOKEN in words, ABSENT
     faces spoken ("the liver has no reading yet — absent is spoken").
  4. Unknown kind → sealed refusal-as-data ``R2_VOICE_KIND_UNKNOWN_REFUSED``.
  5. ONE synthesis test only: a SHORT line ("the bed is listening") makes
     a real WAV (RIFF header, nonzero size) — skipped-with-spoken when the
     owner's model file is absent (hermetic CI).
  6. Model-absent refusal-as-data ``R2_VOICE_MODEL_ABSENT_REFUSED``.
  7. CLI ``say delta`` (no ``--speak``): narration text only, fast, keys
     additive.
  8. Narrator PURITY: narrator.py imports no IO, no clock, no onnx.
  9. The narrate-beat env gate: default OFF (the cassette's output speaks
     nothing new); with ``PHIBED_VOICE_NARRATE=1`` the D7's facts narrate
     (T18's cassette completion — the bed talking about what it is doing
     as it does it).

ENV isolation: all tests are pure/dry except test 5, which uses the REAL
model only when the file exists; the CLI lanes run over throwaway chains +
report stores (the house pattern — a test never writes the live lanes).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from phibed import C_TARGET, GAMMA, PHI_INV
from phibed.verify_delta import (
    AGG_PARTIAL, V_COASTED, V_REGRESSED, V_UNMEASURED, V_UNVERIFIED,
    V_VERIFIED)
from phibed.voice.narrator import (
    R2_VOICE_KIND_UNKNOWN_REFUSED, SUPPORTED_KINDS, narrate)
from phibed.voice.speaker import (
    DEFAULT_VOICE, SPEAKER_MODEL, R2_VOICE_MODEL_ABSENT_REFUSED,
    narrate_and_speak, speak)

#: The owner's permanent law-baked voice — INSIDE the campaign.
OWNER_MODEL = (Path(__file__).resolve().parents[2] / "kokoro"
               / "Kokoro-82M-v1.0-ONNX" / "onnx" / "model_laws.onnx")


# ---------------------------------------------------------------------------
# the fixture reports — REAL shapes, stuffed with NASTY numbers
# ---------------------------------------------------------------------------
def _nasty_map_report() -> dict:
    """The joint map's shape (the ``map`` CLI face, trimmed): the room +
    the body structures (one ABSENT marker, one NaN face) + the roster."""
    return {
        "command": "map",
        "session_map": {
            "room": {
                "kappa": 0.0,
                "boundaries": {"bounded": True,
                               "delay_spread_m": 7.4948114},
                "coherence_transport": {
                    "n_reflectors": 2,
                    "reflectors": [
                        {"tap": 2, "coherence": 0.6180339887},
                        {"tap": 3, "coherence": 0.2},
                    ],
                },
            },
            "body": {"structures": [
                {"name": "heart", "rung_coherence": 0.949966},
                {"name": "liver", "absent_spoken": True,
                 "value": PHI_INV},
                {"name": "gut", "rung_coherence": 0.6180339887},
                {"name": "bone", "rung_coherence": 0.200312},
                {"name": "skin", "rung_coherence": float("nan")},
            ]},
            "roster": ["alpha", "bravo", "charlie"],
        },
        "roster": ["alpha", "bravo", "charlie"],
        "roster_source": "live-people-lane",
        "body_source": "atlas-address-book",
        "room_source": "live-feed (the certified module)",
    }


def _nasty_delta_report() -> dict:
    """The ``verify`` table's shape (T10's lane output, trimmed): verdict
    rows over six structures covering the whole honest ladder."""
    return {
        "structures": {
            "heart": {"before": 0.9, "after": 0.949966,
                      "delta": 0.049966, "target": 0.95, "rung": 5,
                      "gap_to_target": 3.4e-05, "measured": True,
                      "verdict": V_VERIFIED,
                      "spoken": "0.9 -> 0.949966, delta 0.049966"},
            "liver": {"before": None, "after": None, "delta": None,
                      "measured": False, "target": None, "rung": None,
                      "gap_to_target": None, "verdict": V_UNMEASURED,
                      "spoken": "liver: UNMEASURED — the BEFORE map "
                                "carries missing (no entry)"},
            "bone": {"before": 0.15, "after": 0.350312,
                     "delta": 0.200312, "target": 0.95, "rung": 3,
                     "gap_to_target": 0.599688, "measured": True,
                     "verdict": V_VERIFIED,
                     "spoken": "0.15 -> 0.350312, delta 0.200312"},
            "skin": {"before": 0.7, "after": 0.65, "delta": -0.05,
                     "target": 0.95, "rung": 2, "gap_to_target": 0.3,
                     "measured": True, "verdict": V_REGRESSED,
                     "spoken": "0.7 -> 0.65, delta -0.05"},
            "brain": {"before": 0.6180339887,
                      "after": 0.6180339887 + 1e-9, "delta": 1e-9,
                      "target": 0.95, "rung": 4,
                      "gap_to_target": 0.95 - 0.6180339887 - 1e-9,
                      "measured": True, "verdict": V_COASTED,
                      "spoken": "delta 1e-09 — physically noise"},
            "gait": {"before": 0.9382, "after": 0.95, "delta": 0.0118,
                     "target": 0.95, "rung": 5, "gap_to_target": 0.0,
                     "measured": True, "verdict": V_VERIFIED,
                     "spoken": "delta 0.0118 — at-target within gamma"},
            "lung": {"before": 0.8, "after": 0.8, "delta": 0.0,
                     "target": 0.95, "rung": 5, "gap_to_target": 0.15,
                     "measured": True, "verdict": V_UNVERIFIED,
                     "spoken": "delta 0 — no measured motion"},
        },
        "verdict": AGG_PARTIAL,
        "C_TARGET": C_TARGET, "gamma": GAMMA,
        "spoken": "PARTIAL: 3/6 structures VERIFIED (+1 COASTED), "
                  "1 UNVERIFIED, 1 UNMEASURED",  # digits — NEVER copied
    }


def _nasty_census_report(balanced: bool = False) -> dict:
    """The census FACE's shape (``Roster.census_face``, T11/T09)."""
    out, served = 48, (48 if balanced else 45)
    return {
        "out": out, "in": served,
        "stale": ["n-alpha", "n-bravo", "n-charlie"],
        "map_state": "live",
        "spoken": ("map live — 3 row(s) ride a stale witness; flagged as "
                   "data, spoken, halting nothing"),
    }


def _nasty_agreements_report() -> dict:
    """The diagnose agreements' shape (LC-12 witness rows)."""
    return {
        "agreements": [
            {"structure": "heart", "rung": 5, "C": 0.949966,
             "agreement": "AGREE", "source": "mitdb",
             "metric": "ecg_rmssd",
             "spoken": "the field and the mitdb witness agree"},
            {"structure": "bone", "rung": 3, "C": 0.200312,
             "agreement": "UNCERTAIN", "source": "fracatlas",
             "metric": "edge_density",
             "spoken": "the field and the fracatlas witness diverge"},
            {"structure": "liver", "rung": 1, "C": float("nan"),
             "agreement": "UNKNOWN", "source": "icd",
             "metric": "icd_token_hits",
             "spoken": "a face is missing — unknown, spoken"},
        ],
        "agreements_basis": {"sources": ["fracatlas", "icd", "mitdb"]},
    }


def _nasty_cassette_report() -> dict:
    """The regen cassette's body (the receipt's ``cassette`` dict, T18)."""
    return {
        "organ": "heart", "sex": "female",
        "remnant_r": 0.9, "void_cells": 1234,
        "c0_of_void": 0.6180339887, "cascade_hours": 16.18,
        "void_mass_g": 0.0118, "lots_sum_g": 0.200312,
        "lots": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        "ledger": 50.0, "viability": 0.949966,
        "refused": False, "refusal_code": None,
    }


def _nasty_cassette_refused_report() -> dict:
    doc = _nasty_cassette_report()
    doc["refused"] = True
    doc["refusal_code"] = "R2_DISPATCH_SHORTFALL_REFUSED"
    return doc


def _nasty_recall_report() -> dict:
    """The recall close-out's shape (T11's ``recall`` return)."""
    return {
        "ok": True, "store": "datasets/live/nanoid_rosters/x.json",
        "recalled": ["n-alpha", "n-bravo"],
        "counts_before": {"out": 48, "in": 45},
        "counts_after": {"out": 48, "in": 48},
        "balanced": True, "already_closed": False, "refusal": None,
        "measurement": _nasty_delta_report(),
        "marks": ["walk", "walk"], "spoken": ["two souls walked home"],
    }


def _nasty_recall_open_report() -> dict:
    doc = _nasty_recall_report()
    doc["counts_after"] = {"out": 48, "in": 46}
    doc["balanced"] = False
    doc["measurement"] = None
    return doc


#: every kind over its nasty fixture (the no-digits pin's full sweep)
NASTY_FIXTURES = {
    "map": _nasty_map_report,
    "census": _nasty_census_report,
    "delta": _nasty_delta_report,
    "agreements": _nasty_agreements_report,
    "cassette": _nasty_cassette_report,
    "cassette-refused": _nasty_cassette_refused_report,
    "recall": _nasty_recall_report,
    "recall-open": _nasty_recall_open_report,
}


@pytest.fixture(autouse=True)
def _isolate_voice_store_dirs(tmp_path, monkeypatch):
    """The map/roster/baseline store dirs point at per-test temp paths, so
    the ``say`` lanes (and the cassette beat) read and write NOTHING of
    the campaign's live stores — deterministic, hermetic."""
    monkeypatch.setenv("PHIBED_SESSION_MAP_DIR", str(tmp_path / "maps"))
    monkeypatch.setenv("PHIBED_NANOID_ROSTER_DIR",
                       str(tmp_path / "rosters"))
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))


# ---------------------------------------------------------------------------
# 1. THE NO-DIGITS LAW (the pin)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("kind", sorted(NASTY_FIXTURES))
def test_no_digits_ever_reach_the_voice(kind):
    """THE OWNER'S SHARPEST PIN: for EVERY supported kind, over a report
    stuffed with nasty numbers, the narration TEXT fed to the voice holds
    ZERO bare digits — a single digit is word salad, and word salad is
    task failure."""
    narration = narrate(NASTY_FIXTURES[kind](),
                        "cassette" if kind.startswith("cassette")
                        else ("recall" if kind.startswith("recall")
                              else kind))
    assert narration["lines"], f"{kind}: the narration is empty"
    text = narration["text"]
    assert text.strip(), f"{kind}: the spoken text is empty"
    assert re.search(r"[0-9]", text) is None, (
        f"{kind}: a bare DIGIT reached the voice (word salad): {text!r}")


# ---------------------------------------------------------------------------
# 2. numbers become MEANING
# ---------------------------------------------------------------------------
def test_numbers_become_meaning():
    m = narrate(_nasty_map_report(), "map")["text"]
    assert "at target" in m, "0.949966 must be spoken AT TARGET"
    assert "the ground" in m, "the phi^-1 reading must be NAMED"
    assert "liver has no reading" in m

    d = narrate(_nasty_delta_report(), "delta")["text"]
    assert "about a fifth" in d, "0.200312 must be spoken as a fraction"
    assert "toward the plan's target" in d
    assert "against the plan's target" in d, "-0.05 speaks its direction"
    assert "twelve parts per thousand" in d, (
        "the gamma 0.0118 must be spoken as parts per thousand")

    c = narrate(_nasty_census_report(), "census")["text"]
    assert "forty-eight" in c and "forty-five" in c, (
        "census counts must be full words")
    assert "three" in c, "the owed count must be words"


# ---------------------------------------------------------------------------
# 3. per-kind narration sanity
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("kind", sorted(NASTY_FIXTURES))
def test_per_kind_narration_sanity(kind):
    narration = narrate(NASTY_FIXTURES[kind](),
                        "cassette" if kind.startswith("cassette")
                        else ("recall" if kind.startswith("recall")
                              else kind))
    assert narration["lines"], kind
    assert narration["spoken"].strip(), kind
    assert narration["verdict"], kind


def test_absent_faces_are_spoken_not_skipped():
    d = narrate(_nasty_delta_report(), "delta")["text"]
    assert "liver has no reading yet" in d
    assert "absent is spoken" in d
    m = narrate(_nasty_map_report(), "map")["text"]
    assert "liver has no reading yet" in m


def test_verdicts_are_spoken_in_words():
    d = narrate(_nasty_delta_report(), "delta")["text"]
    assert "does not dress a no-motion as progress" in d
    assert "does not dress retreat as progress" in d


def test_cassette_refusal_spoken_in_words():
    r = narrate(_nasty_cassette_refused_report(), "cassette")["text"]
    assert "refused" in r
    # the refusal code's digit(s) ride as WORDS, never raw
    assert "R two" in r


# ---------------------------------------------------------------------------
# 4. unknown kind → sealed refusal-as-data
# ---------------------------------------------------------------------------
def test_unknown_kind_refused_as_data():
    narration = narrate({"whatever": 1}, "poetry")
    assert narration["verdict"] == R2_VOICE_KIND_UNKNOWN_REFUSED
    assert re.search(r"[0-9]", narration["text"]) is None
    assert R2_VOICE_KIND_UNKNOWN_REFUSED not in narration["text"] or (
        # the code may appear only with its digits spoken as words
        "R two voice kind unknown refused" in narration["text"])
    assert set(SUPPORTED_KINDS) == {"map", "census", "delta", "agreements",
                                    "cassette", "recall"}


def test_sealed_refusal_face_is_spoken():
    """The SEALED receipt shape (``session._refusal``'s seal wraps its
    report in a ``phibed/receipt-v1``) is read: the verdict is the code,
    spoken in words, zero digits (the real ``say map`` refusal face)."""
    receipt = {"command": "map", "room_map": None,
               "refusal": {"schema": "phibed/receipt-v1", "seq": 1,
                           "report": {"schema": "phibed/refusal-v1",
                                      "refusal": {
                                          "code":
                                          "R2_MAP_ROOM_ABSENT_REFUSED",
                                          "reason": "no source"}}}}
    n = narrate(receipt, "map")
    assert n["verdict"] == "R2_MAP_ROOM_ABSENT_REFUSED"
    assert "refused as data" in n["text"]
    assert "R two MAP ROOM ABSENT REFUSED" in n["text"]
    assert re.search(r"[0-9]", n["text"]) is None


# ---------------------------------------------------------------------------
# 5. the ONE synthesis test (a SHORT line; the real model, when present)
# ---------------------------------------------------------------------------
@pytest.mark.skipif(not OWNER_MODEL.is_file(),
                    reason="the law voice's model file is absent — "
                           "spoken, hermetic CI")
def test_speaker_synthesizes_short_line(tmp_path):
    result = speak("the bed is listening", out_path=tmp_path / "beat.wav")
    assert result["verdict"] == "REAL"
    assert result["model"] == "model_laws.onnx"
    assert result["voice"] == DEFAULT_VOICE
    wav = Path(result["wav"])
    assert wav.is_file() and wav.stat().st_size > 0
    assert wav.read_bytes()[:4] == b"RIFF"
    assert result["seconds"] > 0.0
    assert len(result["text_sha256"]) == 64


# ---------------------------------------------------------------------------
# 6. model-absent refusal-as-data (never a crash, never a silent no-op)
# ---------------------------------------------------------------------------
def test_model_absent_refusal(tmp_path, monkeypatch):
    monkeypatch.setenv("PHIBED_VOICE_MODEL", str(tmp_path / "no-such.onnx"))
    result = speak("hello", out_path=tmp_path / "x.wav")
    assert result["verdict"] == R2_VOICE_MODEL_ABSENT_REFUSED
    assert result["wav"] is None
    # the composition keeps the narration intact — the bed speaks in TEXT
    composed = narrate_and_speak(_nasty_delta_report(), "delta",
                                 out_path=tmp_path / "y.wav")
    assert composed["narration"]["lines"]
    assert composed["speak"]["verdict"] == R2_VOICE_MODEL_ABSENT_REFUSED


# ---------------------------------------------------------------------------
# 7. the CLI lane: ``say delta`` (no --speak) — text only, fast, additive
# ---------------------------------------------------------------------------
def test_cli_say_delta_narration(tmp_path):
    from phibed.cli import COMMANDS, PhibedCLI
    assert "say" in COMMANDS
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                    chain_dir=tmp_path / "sessions",
                    report_dir=tmp_path / "reports")
    out = cli.command(["say", "delta"])
    assert out["command"] == "say"
    assert out["kind"] == "delta"
    narration = out["narration"]
    assert narration["lines"]
    assert narration["text"].strip()
    assert re.search(r"[0-9]", narration["text"]) is None
    assert out["wav"] is None          # no --speak: no synthesis, fast
    assert out["speak_refusal"] is None


def test_cli_say_delta_over_stored_maps(tmp_path):
    """Two stored session maps → a REAL measured delta narration."""
    import time as _t
    from phibed.cli import PhibedCLI
    from phibed.session_map import SessionMap
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                    chain_dir=tmp_path / "sessions",
                    report_dir=tmp_path / "reports")
    now = _t.time()
    before = SessionMap(
        room={"boundaries": {"bounded": True}},
        body={"structures": [
            {"name": "heart", "rung_coherence": 0.9},
            {"name": "bone", "rung_coherence": 0.15}]},
        roster=["operator"], created_ts=now, tick=now)
    after = SessionMap(
        room={"boundaries": {"bounded": True}},
        body={"structures": [
            {"name": "heart", "rung_coherence": 0.949966},
            {"name": "bone", "rung_coherence": 0.350312}]},
        roster=["operator"], created_ts=now + 1, tick=now + 1)
    before.save(tmp_path / "maps" / "a.json")
    after.save(tmp_path / "maps" / "b.json")
    out = cli.command(["say", "delta"])
    assert out["narration"]["lines"]
    text = out["narration"]["text"]
    assert "heart" in text
    assert re.search(r"[0-9]", text) is None
    assert out["narration"]["verdict"]


# ---------------------------------------------------------------------------
# the mtime pin: the census narrates the FRESHEST flight, not the
# lexicographic-last store (content-tied roster names sort by CONTENT)
# ---------------------------------------------------------------------------
def _build_flight(plan_id: str, n_souls: int):
    """One roster flight, fully RETURNED, saved under the store dir."""
    from phibed.nanoid.roster import IN_FLIGHT, RETURNED, WORKING, Roster
    roster = Roster(plan_id=plan_id)
    for seq in range(1, n_souls + 1):
        nid = roster.issue(seq, "PALM", 5, 1, "v1", "heart")
        for state in (IN_FLIGHT, WORKING, RETURNED):
            roster.mark(nid, state)
    return roster.save()


def test_census_reads_the_mtime_freshest_flight(tmp_path):
    """TWO stores: the OLDER mtime carries the lexicographically LARGER
    name (roster names are content-tied, so a `sorted(glob)[-1]` pick
    would read the WRONG flight) — the narration reads the MTIME-FRESH
    one and NAMES it (the plan, spoken through the no-digits machinery)."""
    import os as _os
    import time as _t
    from phibed.cli import PhibedCLI
    older = _build_flight("PLAN-XYZ999", 2)   # lexicographically LARGER
    newer = _build_flight("PLAN-ABC123", 3)   # lexicographically smaller
    now = _t.time()
    _os.utime(older, (now - 100.0, now - 100.0))
    _os.utime(newer, (now, now))
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                    chain_dir=tmp_path / "sessions",
                    report_dir=tmp_path / "reports")
    out = cli.command(["say", "census"])
    text = out["narration"]["text"]
    assert "three souls granted" in text, (
        "the MTIME-fresh flight (three souls) must be the one narrated")
    assert "two souls granted" not in text, (
        "the lexicographic-last store (two souls) was read — WRONG flight")
    # the flight is NAMED — the plan's digits ride as structured words
    assert "PLAN-ABC" in text and "one two three" in text
    assert re.search(r"[0-9]", text) is None


# ---------------------------------------------------------------------------
# the STRUCTURAL-GATE pins: zero digits BY CONSTRUCTION, not fixture luck
# ---------------------------------------------------------------------------
def test_structural_gate_scrubs_digit_laden_identifiers():
    """Belt two, unit pin: the gate speaks any surviving digit-run the way
    the words machinery would, and reports the scrub (its absence of a
    cleaner name is SPOKEN)."""
    from phibed.voice.narrator import SCRUB_NOTE, scrub_digits
    scrubbed, hit = scrub_digits("run17 stage two T7 sit at target")
    assert hit is True
    assert re.search(r"[0-9]", scrubbed) is None
    assert "run seventeen" in scrubbed and "stage two" in scrubbed
    assert "T seven" in scrubbed
    clean, hit = scrub_digits("the heart reads coherence at point nine five")
    assert hit is False and clean == (
        "the heart reads coherence at point nine five")


def test_narrate_survives_digit_laden_identifiers():
    """Belt one + two end to end: a delta fixture whose structure NAMES
    ride raw digits — the final text is still ZERO digits (the
    structural guarantee, not fixture luck)."""
    nasty_names = {"stage_2": dict(verdict=V_VERIFIED, before=0.9,
                                   after=0.949966, delta=0.049966,
                                   target=0.95, measured=True),
                   "T7": dict(verdict=V_UNMEASURED, before=None,
                              after=None, delta=None, measured=False),
                   "run17": dict(verdict=V_COASTED, before=0.6180339887,
                                 after=0.6180339887 + 1e-9, delta=1e-9,
                                 target=0.95, measured=True)}
    narration = narrate({"structures": nasty_names,
                         "verdict": "PARTIAL"}, "delta")
    assert re.search(r"[0-9]", narration["text"]) is None
    assert "stage two" in narration["text"]
    assert "T seven" in narration["text"]
    assert "run one seven" in narration["text"]


def test_the_wire_gate_scrubs_before_synthesis():
    """Belt two at the WIRE (speaker.speak's own gate): whatever text it
    is handed, zero bare digits reach a phoneme — pinned on the gate
    function itself (no synthesis; the one synthesis test stays alone)."""
    from phibed.voice.speaker import _scrub_for_the_wire
    wire = _scrub_for_the_wire("flight T7 ran stage two over run17 lots")
    assert re.search(r"[0-9]", wire) is None
    assert "T seven" in wire and "stage two" in wire
    assert "run seventeen" in wire
    assert "structural gate" in wire   # the scrub is SPOKEN, not silent


# ---------------------------------------------------------------------------
# the SING POLICY: refusals speak, not sing
# ---------------------------------------------------------------------------
def test_refusals_speak_not_sing(tmp_path):
    """THE POLICY (speaker.py docstring, all three call sites aligned): a
    refusal verdict is narrated on-screen but NEVER synthesized — the
    voice sings only the bed's work and its absences."""
    from phibed.cli import PhibedCLI
    composed = narrate_and_speak({"x": 1}, "poetry")
    assert composed["speak"]["verdict"] == R2_VOICE_KIND_UNKNOWN_REFUSED
    assert composed["speak"]["wav"] is None
    assert "refusals speak, not sing" in composed["speak"]["spoken"]
    # the CLI call site: `say map --speak` on a refusal face (no source,
    # no registered baseline) → the refusal is spoken, no wav rendered
    cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                    chain_dir=tmp_path / "sessions",
                    report_dir=tmp_path / "reports")
    out = cli.command(["say", "map", "--speak"])
    assert out["narration"]["verdict"].startswith("R2_")
    assert out["wav"] is None
    assert out["speak_refusal"]["verdict"] == out["narration"]["verdict"]
    assert "refusals speak, not sing" in out["speak_refusal"]["spoken"]


# ---------------------------------------------------------------------------
# 8. narrator PURITY (no IO, no clock, no onnx — the T10-style AST pin)
# ---------------------------------------------------------------------------
def test_narrator_purity():
    source = (Path(__file__).resolve().parents[1]
              / "voice" / "narrator.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    roots = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            if node.module:
                roots.add(node.module.split(".")[0])
    allowed = {"__future__", "math", "re", "phibed", "typing"}
    assert roots <= allowed, (
        f"narrator.py imports beyond the pure face: {roots - allowed}")


# ---------------------------------------------------------------------------
# 9. the narrate-beat env gate (default OFF; with env the D7 narrates)
# ---------------------------------------------------------------------------
@pytest.fixture()
def cassette_cli(tmp_path):
    from phibed.cli import PhibedCLI
    return PhibedCLI(chain_path=tmp_path / "chain.jsonl",
                     chain_dir=tmp_path / "sessions",
                     report_dir=tmp_path / "reports")


def test_narrate_beat_default_off(cassette_cli):
    out = cassette_cli.command(["regen", "--organ", "heart",
                                "--remnant", "0.9", "--ledger", "50"])
    beat = out["voice_beat"]
    assert beat["narrated"] is False
    assert beat["text"] is None


def test_narrate_beat_env_on_narrates_the_d7(cassette_cli, monkeypatch):
    monkeypatch.setenv("PHIBED_VOICE_NARRATE", "1")
    out = cassette_cli.command(["regen", "--organ", "heart",
                                "--remnant", "0.9", "--ledger", "50"])
    beat = out["voice_beat"]
    assert beat["narrated"] is True
    assert beat["text"].strip()
    assert re.search(r"[0-9]", beat["text"]) is None
    assert beat["wav"] is None   # speaking is a second, explicit env gate
