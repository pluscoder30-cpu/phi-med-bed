# phibed/nanobots/tests/test_person.py
# -*- coding: utf-8 -*-
"""The ROOM person mapping — the proving tests.

The contract:
 (a) the carrier -> digit map is the DBW codec's inverse (f = 528·phi^(d-1)),
  digits 1-9, no zero (a sub-water carrier clamps to the floor digit 1);
 (b) the room person is the model's DBW with the carrier rung's digit set;
 (c) the room person's mission targets the SAME structures as the model's and
  carries the SAME heal deltas (the structure-level equivalence);
 (d) the healed person re-reads above C_crit (the hold);
 (e) the equivalence readout carries the targeted rungs + the deltas.

EVERY fixture is the build's own (seed.generate / mission.run_mission /
read_structures); nothing is invented.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, F_BASE, PHI
from phibed.nanobots import person
from phibed.nanobots.mission import read_structures, run_mission
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import N_RUNGS, build_seed_readout


def _model() -> dict:
 return build_seed_readout(live_ear=LiveEarModel())["person"]


# -- (a) the carrier -> digit map -------------------------------------------
def test_carrier_to_digit_is_the_dbw_codec_inverse():
 """f = 528·phi^(d-1) -> d for every digit 1-9 (no zero)."""
 for d in range(1, 10):
  assert person.carrier_to_digit(F_BASE * PHI ** (d - 1)) == d
 assert person.carrier_to_digit(528.0) == 1
 assert person.carrier_to_digit(40134.946166) == 9


def test_carrier_to_digit_clamps_a_sub_water_carrier_to_the_floor_digit():
 """A live motion carrier (< 528 Hz) clamps to the floor digit 1 (no zero)."""
 for f in (1e-9, 0.390625, 1.171875, 2.0, 100.0, 527.999):
  assert person.carrier_to_digit(f) == 1
 assert person.carrier_to_digit(0.0) == 1
 assert person.carrier_to_digit(-528.0) == 1


# -- (b) the room person -----------------------------------------------------
def test_room_person_sets_the_carrier_rung_and_keeps_the_rest():
 """The room person's DBW = the model's DBW with rung 0's digit set."""
 m = _model()
 r = person.room_person(m, 1.171875, carrier_rung=-13)
 assert r["carrier_digit"] == 1
 assert r["dbw"][0]["digit"] == 1
 assert r["dbw"][0]["coherence"] == pytest.approx(1.0 / 9.0)
 for n in range(1, N_RUNGS):
  assert r["dbw"][n]["digit"] == m["dbw"][n]["digit"]
 # the deeper octaves carry the atomic rungs 1..9 (unchanged by rung 0)
 for n in range(N_RUNGS, m["n_rungs"]):
  assert r["dbw"][n]["digit"] == m["dbw"][n]["digit"]
 assert r["atomic_digits"][0] == 1
 assert r["atomic_digits"][1:] == m["atomic_digits"][1:]
 assert r["n_rungs"] == m["n_rungs"] == 55
 assert r["model_person_id"] == m["person_id"]
 assert r["person_id"] != m["person_id"]


def test_room_person_is_self_similar_for_the_template():
 """The room person's DBW passes the Law-184 self-similarity proof."""
 from phibed.nanobots.template import build_template, self_similarity
 r = person.room_person(_model(), 1.171875)
 t = build_template(r)
 ss = self_similarity(t)
 assert ss["ok"] is True
 assert ss["n_violations"] == 0


# -- (c) the structure-level equivalence -------------------------------------
def test_room_mission_targets_the_same_structures_with_the_same_deltas():
 """A sub-water carrier (digit 1) targets the same rungs + the same deltas."""
 m = _model()
 r = person.room_person(m, 1.171875)
 mm = run_mission(m)
 mr = run_mission(r)
 eq = person.equivalence(mr, mm)
 assert eq["ok"] is True, eq
 assert eq["targeted_match"] is True
 assert eq["deltas_match"] is True
 assert eq["room_targeted_rungs"] == eq["model_targeted_rungs"]
 assert eq["max_delta_deviation"] == pytest.approx(0.0, abs=1e-12)
 # the room's carrier digit differs from the model's at rung 0...
 assert r["dbw"][0]["digit"] != m["dbw"][0]["digit"]
 #... yet the heal delta at rung 0 is unchanged (the splice digit is a
 # function of the field-carried reading, not of the original digit)
 assert (mr["structures"][0]["heal_delta"]
   == pytest.approx(mm["structures"][0]["heal_delta"], rel=1e-12))


def test_equivalence_carries_a_refused_room_mission():
 """A room with no registered person is REFUSED (absent is spoken)."""
 eq = person.equivalence({"refused": True, "refusal_reason": "no person"},
       run_mission(_model()))
 assert eq["ok"] is False
 assert eq["refused"] is True
 assert "no person" in eq["reason"]


# -- (d) the hold ------------------------------------------------------------
def test_healed_person_re_reads_above_c_crit():
 """The healed DBW's targeted structures re-read above C_crit (the hold)."""
 m = _model()
 mm = run_mission(m)
 hp = person.healed_person(m, mm)
 held = read_structures(hp)
 for s in mm["structures"]:
  h = held[s["rung"]]
  if s["targeted"]:
   assert s["healed_digit"] == 9
   assert h["coherence"] > C_CRIT
   assert h["digit"] == 9
  else:
   assert h["digit"] == s["digit"]
   assert h["coherence"] == pytest.approx(s["coherence"], rel=1e-12)


def test_healed_person_carries_a_refused_mission_unchanged():
 """A refused mission leaves the person unchanged (never a silent edit)."""
 m = _model()
 hp = person.healed_person(m, {"refused": True})
 assert hp["dbw"] == m["dbw"]
