# phibed/nanobots/tests/test_squads.py
# -*- coding: utf-8 -*-
"""The SQUAD roster + the DISPATCH — the proving tests.

The contract:

 (a) the assignment: a single-rung scope takes its variant (the virus = the
  immune rung 6; the wound = the rung 7), a cascade rung takes the
  internal-heal, every other target takes the external-heal;
 (b) the roster is ONE SQUAD PER TARGETED RUNG (NO hardcoded count) + the
  SCOUT (the diagnose variant — it reads, it does not heal);
 (c) the carrier is the rung's ladder frequency (528·φ^n) with the DECLARED
  linear normalisation digit/9 alongside;
 (d) the dispatch composes the reading with the room's 528-carrier ground
  (Law 0030): at κ=0 the composed reading IS the static reading (the
  degenerate proof);
 (e) a person with no DBW is DROPPED; κ outside [0, 1] is REFUSED; the floor
  is φ⁻¹ (Law 171), never zero; the verdict is [DECLARED].

EVERY fixture is the build's own (seed / waver / template / results /
sniffer.people); nothing is invented.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, PHI, PHI_INV
from phibed.nanobots import squads, waver
from phibed.nanobots.results import run_mission
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import build_seed_readout
from phibed.sniffer.phi_coupling import phi_amplitude


def _person():
 return build_seed_readout(live_ear=LiveEarModel())["person"]


# -- (a) the assignment ------------------------------------------------------
def test_assignment_the_specific_scopes_win():
 """The virus = the rung 6; the wound = the rung 7; the cascade = internal."""
 assert squads.assign_type(6) == "virus"
 assert squads.assign_type(7) == "wound"
 for n in (1, 2, 3, 5):
  assert squads.assign_type(n) == "internal-heal"
 assert squads.assign_type(0) == "external-heal"
 assert squads.assign_type(9) == "external-heal"


def test_the_five_squad_types_are_the_wavers_variants():
 """The squad types ARE the waver's five variants (woven, never re-declared)."""
 assert set(squads.SQUAD_TYPES) == set(waver.VARIANT_KEYS)
 assert len(squads.SQUAD_TYPES) == 5


# -- (b) the roster -----------------------------------------------------------
def test_the_roster_is_one_squad_per_targeted_rung():
 """The roster's count is the mission's targets — NO hardcoded count."""
 person = _person()
 m = run_mission(person)
 d = squads.dispatch(person, mission=m)
 assert d["refused"] is False
 assert d["n_squads"] == m["n_targeted"] > 0
 assert len(d["squads"]) == d["n_squads"]
 assert d["scout"]["type"] == "diagnose"
 assert d["scout"]["heals"] is False
 assert d["scout"]["op"] == "recognize"


def test_the_roster_carries_the_law190_lock_on():
 """Every squad carries its carrier + the Law-190 lock-on."""
 person = _person()
 d = squads.dispatch(person, mission=run_mission(person))
 for s in d["squads"]:
  assert s["carrier_hz"] > 0.0
  assert s["rung_hz"] == pytest.approx(528.0 * PHI ** int(s["rung"]))
  assert s["digit_carrier"] == pytest.approx(int(s["digit"]) / 9.0)
  assert s["lock_on"]["rung"] is not None
  assert s["law"]


def test_the_scout_reading_is_the_self_projection_never_zero():
 """The scout's reading is the Law-190 self-projection (1.0), never 0.0."""
 d = squads.dispatch(_person(), mission=run_mission(_person()))
 assert d["scout"]["reading"] == pytest.approx(1.0)
 assert d["scout"]["composed_reading"] > 0.0


def test_the_ground_is_declared_and_spoken():
 """The ground's source is SPOKEN (the live reading, Law 171)."""
 d = squads.dispatch(_person(), mission=run_mission(_person()))
 assert d["ground"] > 0.0
 assert "LIVE reading" in d["ground_source"]


# -- (c)/(d) the dispatch + the κ-form ---------------------------------------
def test_kappa_zero_reproduces_the_static_reading():
 """At κ=0 the composed reading IS the field-carried reading (degenerate)."""
 person = _person()
 d = squads.dispatch(person, mission=run_mission(person), kappa=0.0)
 for s in d["squads"]:
  assert s["composed_reading"] == pytest.approx(s["field_carried"])


def test_kappa_one_enters_the_ground_term():
 """At κ=1 the ground term enters (Law 0030's φ-form)."""
 person = _person()
 d0 = squads.dispatch(person, mission=run_mission(person), kappa=0.0)
 d1 = squads.dispatch(person, mission=run_mission(person), kappa=1.0)
 g = d0["ground"]
 for s0, s1 in zip(d0["squads"], d1["squads"]):
  expect = phi_amplitude(s0["field_carried"], g, 1.0)
  assert s1["composed_reading"] == pytest.approx(expect)
  assert s1["composed_reading"] != pytest.approx(s0["composed_reading"])


# -- (e) the refusals + the floor --------------------------------------------
def test_a_person_with_no_dbw_is_dropped():
 """A person with no DBW is DROPPED (never an invented person, Law 171)."""
 d = squads.dispatch({"person_id": "X", "dbw": []})
 assert d["refused"] is True
 assert d["refusal_code"] == squads.R2_SQUADS_NO_PERSON_REFUSED
 assert d["floor"] == PHI_INV > 0.0


def test_kappa_outside_the_domain_is_refused():
 """κ outside [0, 1] is REFUSED (never a silent clamp, Law 171)."""
 d = squads.dispatch(_person(), kappa=1.5)
 assert d["refused"] is True
 assert d["refusal_code"] == squads.R2_SQUADS_KAPPA_RANGE_REFUSED


def test_the_verdict_is_simulated_and_the_floor_never_zero():
 """The verdict is [DECLARED]; the floor is φ⁻¹, never zero."""
 d = squads.dispatch(_person(), mission=run_mission(_person()))
 assert d["verdict"] == "[DECLARED]"
 assert d["floor"] == PHI_INV > 0.0
 assert d["kappa"] == 0.0
 assert C_CRIT == 0.563263
