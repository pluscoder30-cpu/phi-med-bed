# phibed/nanobots/tests/test_waver.py
# -*- coding: utf-8 -*-
"""The NANOWEAVER — the five nanobot VARIANTS + the field<->physical round-trip.

The variants: the DIAGNOSE (the Law-190 recognition), the INTERNAL-HEAL (the
field's coherence restoration, Law 206), the EXTERNAL-HEAL (the rung-level digit
edit, the DBW codec), the VIRUS (the immune-response rung 6, the coherence
maintenance), the WOUND (the wound-healing rung 7). Each carries the
quantized -> physical -> read-back -> quantized round-trip (reused from
``roundtrip.py``) + its own op.

The proving tests:

 (a) the registry — the five variants with their declared scope + source + op;
 (b) the round-trip — the leg deltas TELESCOPE, the restoration is BOUNDED,
  the ladder invariant is CONSERVED, the floor is NEVER ZERO (Law 171);
 (c) the op — the diagnose's Law-190 projection; the internal/wound heal to
  C_target (the closure 1.0); the virus's protect closure; the external's
  guarded splice;
 (d) the diagnosis-driven variant — the diagnosis's reading IS the targeted
  structure's field-carried reading;
 (e) the HOLD — the healed DBW's re-read above C_crit (Law 195);
 (f) the refusals — an unknown variant / a person without a DBW.

EVERY fixture is the build's own (seed.generate / roundtrip / treatments /
the coupling); nothing is invented.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES
from phibed.nanobots import waver
from phibed.nanobots.mission import read_structures
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
)
from phibed.nanobots.roundtrip import (
 physical_to_readback,
 quantized_state,
 quantized_to_physical,
 readback_to_quantized,
)
from phibed.nanobots.template import build_template, match
from phibed.register.dna_register import LiveEarModel
from phibed.register.helix import COHERENCE_FLOOR as HELIX_FLOOR
from phibed.register.seed import N_RUNGS, atomic_rung_of, build_seed_readout


def _person() -> dict:
 return build_seed_readout(live_ear=LiveEarModel())["person"]


# -- (a) the registry --------------------------------------------------------
def test_the_five_variants_are_the_declared_registry():
 """The registry is EXACTLY the five variants with their scope/source/op."""
 assert tuple(waver.VARIANT_KEYS) == (
  "diagnose", "internal-heal", "external-heal", "virus", "wound")
 assert set(waver.VARIANTS) == set(waver.VARIANT_KEYS)
 for key, spec in waver.VARIANTS.items():
  assert spec["key"] == key
  assert spec["variant"] == key
  assert spec["source"] in ("icd10cm", "clinvar", "cohort", "viral",
         "unknown")
  assert spec["op"] in ("recognize", "decoherence_repair", "digit_splice",
        "protect", "template_restore")
  assert spec["law"]
  assert spec["description"]
 assert waver.VARIANTS["virus"]["rungs"] == (6,)
 assert waver.VARIANTS["wound"]["rungs"] == (7,)
 assert waver.VARIANTS["internal-heal"]["rungs"] == (1, 2, 3, 5, 6)
 assert waver.VARIANTS["diagnose"]["op"] == "recognize"
 assert waver.VARIANTS["external-heal"]["op"] == "digit_splice"


def test_the_variant_constants_are_exact():
 """The constants are EXACT; the floor is the φ-ground (Law 171)."""
 assert waver.PHI == 1.618033988749895
 assert waver.C_CRIT == 0.563263
 assert waver.C_TARGET == 0.95
 assert waver.GAMMA == 0.0118
 assert waver.F_BASE == 528.0
 assert waver.FLOOR == PHI_INV == 0.6180339887498949
 assert waver.FLOOR > 0.0


# -- the DBW structures ------------------------------------------------------
def test_read_dbw_structures_spans_the_full_dbw():
 """The full-DBW read spans the person's 55 rungs (the self-similar octaves)."""
 person = _person()
 rows = waver.read_dbw_structures(person)
 assert len(rows) == person["n_rungs"] == 55
 assert [r["rung"] for r in rows] == list(range(55))
 assert all(1 <= r["digit"] <= 9 for r in rows)
 assert all(r["floor"] == COHERENCE_FLOOR for r in rows)
 # the deeper rung's field reading is its atomic counterpart's (Law 184)
 body = {s["rung"]: s for s in read_structures(person)}
 for r in rows:
  assert r["field_carried"] == pytest.approx(
   body[atomic_rung_of(r["rung"])]["field_carried"], rel=1e-15)
  assert r["coherence"] == pytest.approx(
   max(r["field_carried"] * r["digit"] / 9.0, COHERENCE_FLOOR),
   rel=1e-15)


# -- (b) the round-trip ------------------------------------------------------
@pytest.mark.parametrize("variant", waver.VARIANT_KEYS)
def test_every_variant_round_trip_telescopes_and_is_bounded(variant):
 """The quantized -> physical -> read-back -> quantized round-trip telescopes,
 is bounded, conserves the ladder invariant, and is never zero."""
 person = _person()
 res = waver.run_variant(person, variant)
 assert res["refused"] is False
 assert res["n_structures"] > 0
 assert res["all_telescope"] is True
 assert res["all_bounded"] is True
 assert res["all_zero_free"] is True
 assert res["all_invariant_conserved"] is True
 for row in res["rows"]:
  assert row["quantized"] == pytest.approx(
   quantized_state(row["digit"]), rel=1e-15)
  assert row["physical"] == pytest.approx(
   quantized_to_physical(row["digit"], row["field_carried"]), rel=1e-15)
  assert row["readback"] == pytest.approx(
   physical_to_readback(row["physical"])["c_readback"], rel=1e-15)
  assert row["healed_digit"] == readback_to_quantized(row["readback"])
  assert row["d_roundtrip"] == pytest.approx(
   row["d1_quantized_to_physical"] + row["d2_physical_to_readback"]
   + row["d3_readback_to_quantized"], rel=1e-12, abs=1e-12)
  assert 1 <= row["healed_digit"] <= 9
  assert row["floor"] == COHERENCE_FLOOR > 0.0


def test_the_variant_round_trip_reuses_the_built_roundtrip():
 """The variant's legs ARE ``roundtrip.round_trip_structure``'s legs."""
 from phibed.nanobots.roundtrip import round_trip_structure
 person = _person()
 res = waver.run_variant(person, "internal-heal")
 structs = {s["rung"]: s for s in read_structures(person)}
 for row in res["rows"]:
  s = structs[row["rung"]]
  rt = round_trip_structure({
   "rung": s["rung"], "digit": s["digit"],
   "field_carried": s["field_carried"], "scale": s["scale"],
   "role": s["role"]})
  assert row["quantized"] == pytest.approx(rt["quantized"], rel=1e-15)
  assert row["physical"] == pytest.approx(rt["physical"], rel=1e-15)
  assert row["readback"] == pytest.approx(rt["readback"], rel=1e-15)
  assert row["healed_digit"] == rt["healed_digit"]


# -- (c) the ops -------------------------------------------------------------
def test_the_diagnose_variant_is_the_law190_recognition():
 """The diagnose variant's projection IS the Law-190 coherence projection."""
 person = _person()
 res = waver.run_variant(person, "diagnose")
 assert res["op"] == "recognize"
 assert res["recognition"]["ok"] is True
 template = build_template(person)
 body = {"rungs": [r for r in template["rungs"] if r["rung"] < N_RUNGS]}
 expect = match(read_structures(person), body)
 assert res["recognition"]["projection"] == pytest.approx(
  expect["projection"], rel=1e-12)
 assert 0.0 < res["recognition"]["projection"] <= 1.0
 # the diagnose reads; it does not heal
 assert all(row["op_heal_delta"] == 0.0 for row in res["rows"])
 assert all(row["closure"] is None for row in res["rows"])


def test_the_internal_and_wound_variants_heal_to_the_target():
 """The internal-heal + wound variants run decoherence_repair -> the closure
 is 1.0 (the gap to C_target is closed)."""
 person = _person()
 for variant in ("internal-heal", "wound"):
  res = waver.run_variant(person, variant)
  assert res["op"] == "decoherence_repair"
  assert res["heal_delta_sum"] > 0.0
  for row in res["rows"]:
   assert row["op_coherence"] == pytest.approx(C_TARGET, rel=1e-9)
   assert row["closure"] == pytest.approx(1.0, rel=1e-9)
   assert row["op_healed_digit"] == 9
  assert res["closure_min"] == pytest.approx(1.0, rel=1e-9)
  assert res["closure_max"] == pytest.approx(1.0, rel=1e-9)


def test_the_virus_variant_is_the_protect_coherence_maintenance():
 """The virus variant (rung 6) restores the carrier (protect, Law 195)."""
 person = _person()
 res = waver.run_variant(person, "virus")
 assert res["op"] == "protect"
 assert res["n_structures"] == 1 and res["rows"][0]["rung"] == 6
 row = res["rows"][0]
 assert row["op_healed_digit"] == 9
 # the protect's coherence = the full carrier at the rung's field reading
 assert row["op_coherence"] == pytest.approx(row["field_carried"], rel=1e-12)
 assert row["op_coherence"] > C_CRIT
 gap = C_TARGET - row["coherence"]
 assert row["closure"] == pytest.approx(row["op_heal_delta"] / gap,
           rel=1e-12)
 assert 0.0 < row["closure"] <= 1.0


def test_the_external_heal_variant_is_the_guarded_splice():
 """The external-heal variant runs the guarded digit splice (helix.splice)."""
 person = _person()
 res = waver.run_variant(person, "external-heal")
 assert res["op"] == "digit_splice"
 assert res["n_refused"] == 0
 for row in res["rows"]:
  assert row["op_coherence"] > C_CRIT
  assert 1 <= row["op_healed_digit"] <= 9
  assert row["closure"] is not None
  # the closure may be NEGATIVE on a coherent high-digit structure: the
  # splice sets the minimal digit clearing C_crit (the declared op), so a
  # coherent carrier can be lowered — the honest delta, never hidden
  assert isinstance(row["closure"], float)


# -- (d) the diagnosis-driven variant ----------------------------------------
def test_the_diagnosis_reading_drives_the_variant():
 """A diagnosis's reading IS the targeted structure's field-carried reading."""
 from phibed.nanobots.treatments import resolve_diagnosis
 person = _person()
 dx = resolve_diagnosis("icd10cm", "I00")  # the heart-rhythm rung 5
 res = waver.run_variant(person, "internal-heal", diagnosis=dx)
 rows = {row["rung"]: row for row in res["rows"]}
 assert 5 in rows
 assert rows[5]["field_carried"] == pytest.approx(dx["reading"], rel=1e-12)
 assert rows[5]["coherence"] == pytest.approx(
  max(dx["reading"] * rows[5]["carrier"], COHERENCE_FLOOR), rel=1e-12)
 # a diagnosis-driven virus variant targets the immune rung 6
 v = waver.run_variant(person, "virus", diagnosis=resolve_diagnosis("viral"))
 assert v["rows"][0]["field_carried"] == pytest.approx(
  resolve_diagnosis("viral")["reading"], rel=1e-12)


def test_a_refused_diagnosis_drops_the_variant():
 """A refused diagnosis drops the variant (absent is spoken, Law 171)."""
 person = _person()
 res = waver.run_variant(person, "virus",
       diagnosis={"refused": True, "code": "X",
          "reason": "no diagnosis"})
 assert res["refused"] is True
 assert res["refusal_code"] == "X"


# -- (e) the HOLD ------------------------------------------------------------
@pytest.mark.parametrize("variant", ["internal-heal", "external-heal", "virus",
          "wound"])
def test_the_healed_dbw_re_reads_above_c_crit(variant):
 """The HOLD: the healed DBW's re-read is above C_crit (Law 195)."""
 person = _person()
 res = waver.run_variant(person, variant)
 assert res["hold"]["all_above_c_crit"] is True
 assert res["hold"]["n_structures"] == res["n_structures"]
 for row in res["hold"]["rows"]:
  assert row["held_coherence"] > C_CRIT
  assert row["held_digit"] == row["op_healed_digit"]


def test_the_diagnose_variant_does_not_claim_a_hold():
 """The diagnose variant reads; its hold is the un-healed re-read (honest)."""
 person = _person()
 res = waver.run_variant(person, "diagnose")
 assert res["hold"]["all_above_c_crit"] is False
 # the decohered structures stay decohered (no silent heal)
 decoh = [s for s in read_structures(person) if s["coherence"] <= C_CRIT]
 assert decoh


# -- (f) the refusals --------------------------------------------------------
def test_run_variant_refuses_an_unknown_variant():
 """An unknown variant is REFUSED (never an invented variant, Law 171)."""
 res = waver.run_variant(_person(), "no-such-variant")
 assert res["refused"] is True
 assert res["refusal_code"] == waver.R2_WAVER_UNKNOWN_VARIANT_REFUSED


def test_run_variant_refuses_a_person_without_a_dbw():
 """A person with no DBW is DROPPED (never an invented person, Law 171)."""
 res = waver.run_variant({"person_id": "x"}, "virus")
 assert res["refused"] is True
 assert res["refusal_code"] == waver.R2_WAVER_NO_PERSON_REFUSED


# -- the proving test --------------------------------------------------------
def test_waver_prove():
 """The full prove: the registry -> the round-trip -> the ops -> the hold."""
 person = _person()
 assert tuple(waver.VARIANT_KEYS) == (
  "diagnose", "internal-heal", "external-heal", "virus", "wound")
 for variant in waver.VARIANT_KEYS:
  res = waver.run_variant(person, variant)
  assert res["refused"] is False, variant
  assert res["all_telescope"] is True, variant
  assert res["all_bounded"] is True, variant
  assert res["all_zero_free"] is True, variant
  assert res["floor"] == waver.FLOOR == PHI_INV > 0.0
  assert res["verdict"] == "[DECLARED]"
 # the wound + virus closures are the declared measurables
 assert waver.run_variant(person, "wound")["closure_min"] == pytest.approx(
  1.0, rel=1e-9)
 assert 0.0 < waver.run_variant(person, "virus")["closure_min"] <= 1.0
 assert LADDER_INVARIANT_HZ == pytest.approx(40134.946166, rel=1e-9)
 assert HELIX_FLOOR > 0.0
 assert GAMMA == 0.0118 and SESSION_CYCLES == 3600
