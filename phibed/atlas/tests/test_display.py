# phibed/atlas/tests/test_display.py
# -*- coding: utf-8 -*-
"""The LIVE BODY DISPLAY — the proving tests.

The contract (each claim carries its falsified-if):

 (a) the PAINT is the built model ``max(field_carried(rung)·digit/9, φ⁻¹)``
     (Law 171) — FALSIFIED IF a paint reads below φ⁻¹ or a zero appears;
 (b) the DIGIT is 1-9, NO ZERO (the DBW codec; the paint digit is the codec
     reading of the paint) — FALSIFIED IF a digit is 0 or outside 1-9;
 (c) the TWO CLOCKS are shown: clock A the field's immediate reading at the
     rung's ladder ``528·φⁿ`` (the invariant ``528·φ⁹ = 40,134.946166 Hz``
     conserved); clock B the owner's declared tissue window ``4 + s·20`` in
     [4, 24] — FALSIFIED IF a clock is absent, a window is outside [4,24], or
     the invariant is not conserved;
 (d) the display REDACTS the mechanism (the work is shown; the dispatch's
     internals, the op's internals, the squad roster / lock-on and the
     κ-ground term are NOT rendered) — FALSIFIED IF a mechanism token appears
     in the human or the machine document;
 (e) the HUMAN and the MACHINE documents AGREE (the same structures, the same
     numbers) — FALSIFIED IF a painted structure is missing from either;
 (f) a REFUSED listen-back is SEALED (the module refuses; the CLI seals a
     receipt) — FALSIFIED IF a refusal has no code/no seal;
 (g) the EXPORT re-derives its ``display_sha256`` + the per-mesh
     ``phibed/body-paint-v1`` overlay is the paint — FALSIFIED IF a hash does
     not re-derive or the overlay's level is outside 1-9;
 (h) the NO-MUTATION rule: a paint leaves the atlas + the listen-back
     byte-identical — FALSIFIED IF any byte changes.

EVERY fixture is the build's own (the archive / seed / mission / telemetry /
the address book); nothing is invented.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas import display as display_mod
from phibed.atlas import address_book as atlas_mod
from phibed.atlas import rehearse as rehearse_mod
from phibed.cli import PhibedCLI
from phibed.nanobots.registry import (
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 digit_from_coherence,
)
from phibed.nanobots.results import run_mission
from phibed.register.dna_register import LiveEarModel
from phibed.register.helix import ladder_depth, ladder_rung_hz
from phibed.register.seed import build_seed_readout


# ---------------------------------------------------------------------------
# The fixtures (the build's own)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def book():
 """The address book (the module-scoped cache; the archive is read once)."""
 return atlas_mod.load_address_book()


@pytest.fixture(scope="module")
def person():
 return build_seed_readout(live_ear=LiveEarModel())["person"]


@pytest.fixture(scope="module")
def mission(person):
 return run_mission(person)


@pytest.fixture(scope="module")
def listen_back(mission):
 """The mission's per-structure field readings (the listen-back)."""
 return {"structures": mission["structures"],
  "source": "the mission's per-structure field readings",
  "at": "2026-11-19T12:00:00+00:00"}


@pytest.fixture(scope="module")
def field_lane(person, mission):
 """The telemetry FIELD lane (the second listen-back shape)."""
 from phibed.nanobots.telemetry import field_lane
 return field_lane(person, mission=mission, kappa=0.0)


@pytest.fixture(scope="module")
def display(book, listen_back, person):
 return display_mod.paint(listen_back, atlas=book,
  person_id=person["person_id"], source=listen_back["source"],
  at=listen_back["at"], pcm_payload_sha256="0" * 64)


# ---------------------------------------------------------------------------
# (a) the paint is floored at φ⁻¹; a zero never appears
# ---------------------------------------------------------------------------
def test_the_paint_is_floored_at_phi_inv_and_never_zero(book):
 """H4 — a sub-floor reading paints φ⁻¹, never zero (Law 171).

 FALSIFIED IF a paint reads below φ⁻¹, or a zero appears in the coherence
 fields.
 """
 lb = {"rows": [
  {"rung": 3, "field_carried": 0.0, "digit": 1},
  {"rung": 3, "field_carried": 1e-9, "digit": 1},
  {"rung": 5, "field_carried": 0.0, "digit": 9},
 ]}
 doc = display_mod.paint(lb, atlas=book, at="2026-11-19T12:00:00+00:00")
 assert doc["refused"] is False, doc
 for row in doc["paint"]:
  assert row["coherence"] >= PHI_INV
  assert row["coherence"] > 0.0
  assert row["clock_a"]["reading"] > 0.0
  assert row["healthy"] > 0.0
 assert doc["floor"] == PHI_INV
 assert doc["deep_floor"] == VOID_GUARD
 # the femur (rung 3) is floored exactly at the φ-ground
 femur = next(r for r in doc["paint"] if r["concept_id"] == "FMA9611")
 assert femur["coherence"] == pytest.approx(PHI_INV)


def test_the_paint_is_the_built_field_carried_times_digit_over_9(book, mission):
 """H4 — the paint re-derives from the mission's own reading.

 FALSIFIED IF the paint differs from ``max(field·digit/9, φ⁻¹)``.
 """
 doc = display_mod.paint({"structures": mission["structures"]}, atlas=book,
  at="2026-11-19T12:00:00+00:00")
 by_rung = {int(s["rung"]): s for s in mission["structures"]}
 for row in doc["paint"]:
  s = by_rung[row["rung"]]
  expect = max(float(s["field_carried"]) * int(s["digit"]) / 9.0, PHI_INV)
  assert row["coherence"] == pytest.approx(expect, abs=1e-12)
  assert row["digit"] == int(s["digit"])


# ---------------------------------------------------------------------------
# (b) the digit is 1-9 (no zero)
# ---------------------------------------------------------------------------
def test_the_digit_is_one_to_nine(display):
 """H4 — every digit is in the DBW set 1-9 (no zero, Law 171).

 FALSIFIED IF a digit is 0 or outside 1-9.
 """
 for row in display["paint"]:
  assert row["digit"] in DBW_DIGITS
  assert row["paint_digit"] in DBW_DIGITS
  assert row["digit_nominal"] in DBW_DIGITS
  if row.get("digit_after") is not None:
   assert row["digit_after"] in DBW_DIGITS
  # the paint digit is the codec reading of the paint
  assert row["paint_digit"] == digit_from_coherence(row["coherence"])
  assert row["paint_digit"] == max(1, min(9, int(round(row["coherence"] * 9))))


def test_a_zero_digit_in_the_listen_back_is_refused(book):
 """A listen-back digit outside 1-9 is REFUSED (never a silent clamp).

 FALSIFIED IF a digit-0 row paints.
 """
 lb = {"rows": [{"rung": 3, "field_carried": 0.9, "digit": 0}]}
 doc = display_mod.paint(lb, atlas=book, at="2026-11-19T12:00:00+00:00")
 assert doc["refused"] is True
 assert doc["refusal_code"] == display_mod.R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED
 assert doc["floor"] == PHI_INV


# ---------------------------------------------------------------------------
# (c) the two clocks
# ---------------------------------------------------------------------------
def test_the_two_clocks_are_shown(display):
 """H4 — clock A (the field, immediate) + clock B (the tissue window).

 FALSIFIED IF a clock is absent, a window is outside [4,24], or the rung's
 invariant is not conserved.
 """
 for row in display["paint"]:
  a, b = row["clock_a"], row["clock_b"]
  assert a["kind"] == "field"
  assert a["hz"] == pytest.approx(ladder_rung_hz(row["rung"]))
  assert a["reading"] >= PHI_INV
  assert a["at"] == "2026-11-19T12:00:00+00:00"
  assert b["kind"] == "tissue"
  assert rehearse_mod.WINDOW_MIN_H <= b["window_h"] <= rehearse_mod.WINDOW_MAX_H
  assert 0.0 <= b["severity"] <= 1.0
  assert b["window_h"] == pytest.approx(4.0 + b["severity"] * 20.0)
  assert b["window_h"] == pytest.approx(
   rehearse_mod.tissue_window(row["coherence"]))
  # the due time is t_issue + window_h (the declared tissue clock)
  assert b["due"] is not None
  from datetime import datetime
  issued = datetime.fromisoformat(a["at"])
  due = datetime.fromisoformat(b["due"])
  assert (due - issued).total_seconds() == pytest.approx(
   b["window_h"] * 3600.0, abs=1.0)
  # the ladder invariant is conserved on the rung
  assert row["invariant_hz"] == pytest.approx(
   LADDER_INVARIANT_HZ, rel=1e-9)
  assert row["rung_hz"] == pytest.approx(ladder_rung_hz(row["rung"]))
  assert row["depth"] == pytest.approx(ladder_depth(row["rung"]))


def test_the_tissue_window_endpoints_are_the_declared_scale():
 """Clock B — the owner's 4 h / 24 h endpoints (the declared map).

 FALSIFIED IF the endpoints differ.
 """
 assert rehearse_mod.tissue_window(C_TARGET) == pytest.approx(4.0)
 assert rehearse_mod.tissue_window(C_CRIT) == pytest.approx(24.0)


# ---------------------------------------------------------------------------
# (d) the mechanism is redacted
# ---------------------------------------------------------------------------
def test_the_display_redacts_the_mechanism(display):
 """H4 — the work is shown; the mechanism is NOT rendered.

 FALSIFIED IF a mechanism token appears in the human or the machine document,
 or the per-paint ``op`` key is present.
 """
 assert display["mechanism_redacted"] is True
 blob = json.dumps(display, sort_keys=True, ensure_ascii=False, default=str)
 panel = display_mod.render_human(display)
 for token in display_mod.MECHANISM_TOKENS:
  assert token.lower() not in blob.lower(), token
  assert token.lower() not in panel.lower(), token
 for row in display["paint"]:
  assert "op" not in row
  assert "lock_on" not in row
  assert "squad" not in row
 # the overlay is redacted too
 overlay = display_mod.paint_overlay(display)
 assert overlay["mechanism_redacted"] is True
 assert not any(token.lower() in json.dumps(overlay).lower()
  for token in display_mod.MECHANISM_TOKENS)


# ---------------------------------------------------------------------------
# (e) the human and the machine documents agree
# ---------------------------------------------------------------------------
def test_the_human_and_machine_documents_agree(display):
 """H4 — the panel and the document carry the SAME structures + numbers.

 FALSIFIED IF a painted structure is missing from either.
 """
 panel = display_mod.render_human(display)
 assert display["schema"] in display_mod.SCHEMA
 assert "THE DISPLAY SHOWS THE WORK" in panel
 assert panel.count("clock A  ") == len(display["paint"])
 for row in display["paint"]:
  assert row["concept_id"] in panel
  assert str(row["name"]).upper() in panel
  assert f"{row['coherence']:.6f}" in panel
  assert f"{row['delta']:+.6f}" in panel
  assert f"clock A  {row['clock_a']['hz']:.6f} Hz" in panel
  assert f"clock B  {row['clock_b']['window_h']:.1f} h" in panel
  # the carried fields: the source (the real bytes), the law, the verdict
  assert row["source"]
  assert row["law"]
  assert row["verdict"] == "[FIELD]"
  assert row["atlas_source"]
 # the clocks' legend + the declaration ride in the panel
 assert "CLOCKS : A = the field's coherence (immediate)" in panel
 assert "B = the tissue window (4-24 h)" in panel
 assert "DECLARATION" in panel


# ---------------------------------------------------------------------------
# (f) a refused listen-back is sealed
# ---------------------------------------------------------------------------
def test_an_absent_listen_back_is_refused():
 """An absent/empty listen-back is REFUSED (never an invented reading).

 FALSIFIED IF a paint is produced.
 """
 for lb in (None, {}, {"rows": []}, {"structures": []}):
  doc = display_mod.paint(lb)
  assert doc["refused"] is True, lb
  assert doc["refusal_code"] in (
   display_mod.R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED,
   display_mod.R2_BODY_DISPLAY_NO_ROWS_REFUSED)
  assert doc["floor"] == PHI_INV


def test_a_refused_listen_back_envelope_is_carried_through():
 """A listen-back that is itself a refusal is carried, never re-painted."""
 doc = display_mod.paint({"refused": True,
  "refusal_code": "R2_TELEMETRY_KAPPA_RANGE_REFUSED",
  "refusal_reason": "the coupling κ is outside [0, 1]"})
 assert doc["refused"] is True
 assert doc["refusal_code"] == "R2_TELEMETRY_KAPPA_RANGE_REFUSED"
 assert "κ" in doc["refusal_reason"]


def test_the_cli_seals_a_body_refusal(tmp_path):
 """H4 — the CLI seals a body-display refusal into the chain.

 FALSIFIED IF the refusal has no sealed receipt.
 """
 cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
  chain_dir=tmp_path / "sessions")
 r = cli.command(["body", "--structure", "not a structure"])
 assert r["display"] is None
 assert r["refusal"] is not None
 assert r["receipt"]["seq"] >= 1
 assert r["receipt"]["hash"]
 # the chain carries the sealed refusal receipt
 chain = (tmp_path / "chain.jsonl").read_text(encoding="utf-8")
 assert "phibed/refusal-v1" in chain
 assert "R2_BODY_DISPLAY_STRUCTURE_REFUSED" in chain


def test_the_cli_paints_the_body(tmp_path):
 """The CLI's ``body`` paints + seals a ``body-display`` receipt."""
 cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
  chain_dir=tmp_path / "sessions")
 r = cli.command(["body"])
 assert r["command"] == "body"
 assert r["display"]["schema"] == display_mod.SCHEMA
 assert r["display"]["n_paint"] > 0
 assert r["panel"].startswith("===")
 assert r["receipt"]["hash"]
 chain = (tmp_path / "chain.jsonl").read_text(encoding="utf-8")
 assert '"kind":"body-display"' in chain


# ---------------------------------------------------------------------------
# (g) the export + the overlay
# ---------------------------------------------------------------------------
def test_the_export_re_derives_its_hash(display, tmp_path):
 """H5 — the ``display_sha256`` re-derives; the file is written.

 FALSIFIED IF the hash does not re-derive.
 """
 out = tmp_path / "body_display.json"
 doc = display_mod.export_display(display, out=out)
 assert doc["display_sha256"] == display_mod.document_sha256(doc)
 assert out.exists()
 loaded = json.loads(out.read_text(encoding="utf-8"))
 assert loaded["display_sha256"] == doc["display_sha256"]
 assert loaded["schema"] == display_mod.SCHEMA
 assert loaded["pcm_payload_sha256"] == "0" * 64


def test_the_overlay_is_the_per_mesh_paint(display):
 """H5 — the ``phibed/body-paint-v1`` overlay is the per-mesh paint.

 FALSIFIED IF a level is outside 1-9 or a mesh is missing.
 """
 overlay = display_mod.paint_overlay(display)
 assert overlay["schema"] == display_mod.PAINT_SCHEMA
 assert overlay["n"] == sum(r["n_meshes"] for r in display["paint"])
 seen = set()
 for row in overlay["paint"]:
  assert row["level"] in DBW_DIGITS
  assert row["color"] == row["level"]
  assert row["file_id"]
  seen.add((row["concept_id"], row["file_id"]))
 assert len(seen) == overlay["n"]


# ---------------------------------------------------------------------------
# The listen-back shapes
# ---------------------------------------------------------------------------
def test_the_field_lane_listen_back_paints(book, field_lane):
 """The telemetry FIELD lane is a listen-back: the paint is its c_before.

 FALSIFIED IF the paint differs from the lane's coherence.
 """
 doc = display_mod.paint(field_lane, atlas=book,
  at="2026-11-19T12:00:00+00:00")
 assert doc["refused"] is False, doc
 rows = {int(r["rung"]): r for r in field_lane["rows"]}
 for row in doc["paint"]:
  if row["rung"] in rows:
   # the lane's c_before IS field_carried·digit/9; the paint floors it
   assert row["coherence"] == pytest.approx(
    max(rows[row["rung"]]["c_before"], PHI_INV))
   assert row["clock_a"]["reading"] == pytest.approx(
    rows[row["rung"]]["composed_before"])


def test_the_read_lane_binding_shape_paints(book):
 """A read-lane binding (``{field_carried: {rung: C}}``) is a listen-back.

 FALSIFIED IF the paint is not ``field_carried·digit/9`` floored.
 """
 lb = {"field_carried": {3: 0.79, 5: 0.75},
  "readout_digits": {3: 7, 5: 7},
  "capture": {"path": "datasets/live/cont_before.json"}}
 doc = display_mod.paint(lb, atlas=book, at="2026-11-19T12:00:00+00:00")
 assert doc["refused"] is False, doc
 by_rung = {r["rung"]: r for r in doc["paint"]}
 assert by_rung[3]["coherence"] == pytest.approx(max(0.79 * 7 / 9.0, PHI_INV))
 assert by_rung[5]["coherence"] == pytest.approx(max(0.75 * 7 / 9.0, PHI_INV))


def test_a_bad_rung_is_refused(book):
 """A listen-back rung outside 0..9 is REFUSED (never a wrapped index)."""
 doc = display_mod.paint({"rows": [{"rung": 12, "coherence": 0.9}]},
  atlas=book)
 assert doc["refused"] is True
 assert doc["refusal_code"] == display_mod.R2_BODY_DISPLAY_BAD_RUNG_REFUSED


# ---------------------------------------------------------------------------
# The structure filter
# ---------------------------------------------------------------------------
def test_the_structure_filter_paints_one_structure(book, listen_back, person):
 """``body --structure <name>`` paints exactly that structure.

 FALSIFIED IF another structure is painted.
 """
 doc = display_mod.paint(listen_back, atlas=book,
  person_id=person["person_id"], structure="femur",
  at=listen_back["at"])
 assert doc["refused"] is False, doc
 assert doc["n_paint"] == 1
 assert doc["paint"][0]["concept_id"] == "FMA9611"
 # the whole-body key resolves to the rung-0 row
 whole = display_mod.paint(listen_back, atlas=book, structure="body",
  at=listen_back["at"])
 assert whole["refused"] is False
 assert [r["concept_id"] for r in whole["paint"]] == ["*"]


def test_the_structure_filter_refuses_an_unknown_structure(book, listen_back):
 doc = display_mod.paint(listen_back, atlas=book,
  structure="the left femur of a giraffe")
 assert doc["refused"] is True
 assert doc["refusal_code"] == display_mod.R2_BODY_DISPLAY_STRUCTURE_REFUSED


def test_the_structure_filter_refuses_a_structure_the_lane_does_not_address(
  book, listen_back):
 """A structure whose rung the listen-back does not address is REFUSED.

 The listen-back addresses rungs 0..9; the read-lane shape addresses 0..8 —
 the whole-body row (rung 0) is addressed, so the falsifier uses a listen-back
 that omits the femur's rung.
 """
 lb = {"rows": [{"rung": 7, "coherence": 0.9}]}
 doc = display_mod.paint(lb, atlas=book, structure="femur")
 assert doc["refused"] is True
 assert doc["refusal_code"] == display_mod.R2_BODY_DISPLAY_NO_PAINT_REFUSED


# ---------------------------------------------------------------------------
# (h) the no-mutation rule
# ---------------------------------------------------------------------------
def test_the_paint_mutates_nothing(book, listen_back):
 """H6 — a paint leaves the atlas + the listen-back byte-identical.

 FALSIFIED IF any byte changes.
 """
 before_rows = json.dumps(book.list_addresses(), sort_keys=True, default=str)
 before_lb = json.dumps(listen_back, sort_keys=True, default=str)
 display_mod.paint(listen_back, atlas=book, at=listen_back["at"])
 assert json.dumps(book.list_addresses(), sort_keys=True,
  default=str) == before_rows
 assert json.dumps(listen_back, sort_keys=True, default=str) == before_lb


# ---------------------------------------------------------------------------
# The constants + the live-capture guard
# ---------------------------------------------------------------------------
def test_the_constants_are_the_exact_built_ones():
 """The display binds the exact anchors (never a rounded copy)."""
 assert PHI == 1.618033988749895
 assert C_CRIT == 0.563263
 assert C_TARGET == 0.95
 assert F_BASE == 528.0
 assert PHI_INV == 0.6180339887498949
 assert VOID_GUARD == PHI_INV ** 3
 assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9


def test_the_live_capture_refuses_a_non_positive_duration():
 """The live path refuses a non-positive capture duration (no hardware)."""
 doc = display_mod.capture_listen_back("unused.json", duration_s=0.0)
 assert doc["refused"] is True
 assert doc["refusal_code"] == display_mod.R2_BODY_DISPLAY_DURATION_REFUSED
