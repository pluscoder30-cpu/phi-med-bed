# phibed/nanobots/tests/test_training.py
# -*- coding: utf-8 -*-
"""The SQUAD TRAINING — the proving tests.

The contract:

 (a) the four lessons: what a human IS (the DBW + the helix readout), what a
  human NEEDS (the targets + the treatment modes), what it needs AFTER
  (the hold + the re-read schedule), the LOCK-ON (Law 190);
 (b) the training binds the squads to the model (the roster + the mission +
  the template), composed with the room's 528-carrier ground (Law 0030):
  at κ=0 the composed reading IS the static reading (the degenerate proof);
 (c) a person with no DBW is DROPPED; κ outside [0, 1] is REFUSED;
 (d) the floor is φ⁻¹ (Law 171), never zero; the verdict is [DECLARED].

EVERY fixture is the build's own (seed / helix / template / results /
squads); nothing is invented.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, PHI, PHI_INV
from phibed.nanobots import training, waver
from phibed.nanobots.results import run_mission
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import build_seed_readout


def _person():
 return build_seed_readout(live_ear=LiveEarModel())["person"]


# -- (a) the four lessons ----------------------------------------------------
def test_the_four_lessons_are_present():
 """The training carries the four lessons (the IS/NEEDS/AFTER/LOCK-ON)."""
 t = training.train_squads(_person())
 assert t["refused"] is False
 lessons = t["lessons"]
 # the case-insensitive key set (the lesson keys' casing is the module's own)
 assert {k.lower() for k in lessons} == {
  "what_a_human_is", "what_a_human_needs", "what_it_needs_after",
  "the_lock_on"}
 is_lesson = next(k for k in lessons if k.lower().startswith("what_a_human_is"))
 needs = next(k for k in lessons if k.lower() == "what_a_human_needs")
 after = next(k for k in lessons if k.lower() == "what_it_needs_after")
 assert lessons[is_lesson]["person_id"].startswith("PHIBED-")
 assert lessons[is_lesson]["atomic_digits"]
 assert lessons[needs]["n_targets"] > 0
 assert lessons[needs]["c_crit"] == C_CRIT
 assert lessons[needs]["c_target"] == C_TARGET
 assert set(lessons[needs]["treatment_modes"]) == {
  waver.VARIANTS[v]["op"] for v in waver.VARIANT_KEYS}


def test_the_after_lesson_carries_the_hold_and_the_schedule():
 """The AFTER lesson: the hold (the re-read above C_crit) + the schedule."""
 person = _person()
 m = run_mission(person)
 t = training.train_squads(person, mission=m)
 after = t["lessons"]["what_it_needs_AFTER"]
 assert after["hold_ok"] is True
 assert after["n_targeted"] == m["n_targeted"]
 assert after["n_healed_to_target"] == m["n_targeted"]
 assert after["session_cycles"] == training.SESSION_CYCLES > 0
 assert after["re_read"]


def test_the_lock_on_lesson_carries_the_squads_carriers():
 """The LOCK-ON lesson: every squad's carrier -> the Law-190 match."""
 t = training.train_squads(_person())
 lock = t["lessons"]["the_LOCK_ON"]
 assert len(lock) == t["n_squads_trained"] > 0
 for row in lock:
  assert row["carrier_hz"] > 0.0
  assert row["match_strength"] is not None
  assert row["squad_id"].startswith("SQ-")


# -- (b) the κ-form ----------------------------------------------------------
def test_kappa_zero_reproduces_the_static_reading():
 """At κ=0 the composed reading IS the static reading (degenerate proof).

 The reading is the Law-190 self-projection (= 1.0 for the identical
 template) — NEVER a hard zero (Law 171).
 """
 from phibed.nanobots.template import build_template, coherence_projection
 person = _person()
 t0 = training.train_squads(person, kappa=0.0)
 tmpl = build_template(person)
 reading = float(coherence_projection(tmpl, tmpl)["projection"])
 assert reading == pytest.approx(1.0)
 assert t0["composed_reading"] == pytest.approx(reading)
 assert t0["composed_reading"] > 0.0


def test_the_training_reports_the_self_similarity_truth():
 """The IS lesson's self_similar is the BUILT proof's verdict (True)."""
 from phibed.nanobots.template import build_template, self_similarity
 person = _person()
 t = training.train_squads(person)
 is_lesson = next(k for k in t["lessons"]
      if k.lower().startswith("what_a_human_is"))
 assert t["lessons"][is_lesson]["self_similar"] is True
 assert self_similarity(build_template(person))["ok"] is True


def test_kappa_one_enters_the_ground_term():
 """At κ=1 the ground term enters (Law 0030's φ-form)."""
 from phibed.sniffer.phi_coupling import phi_amplitude
 person = _person()
 t0 = training.train_squads(person, kappa=0.0)
 t1 = training.train_squads(person, kappa=1.0)
 reading = t0["composed_reading"]
 assert t1["composed_reading"] == pytest.approx(
  phi_amplitude(reading, t0["ground"], 1.0))


# -- (c)/(d) the refusals + the floor ----------------------------------------
def test_a_person_with_no_dbw_is_dropped():
 """A person with no DBW is DROPPED (never an invented person, Law 171)."""
 t = training.train_squads({"person_id": "X", "dbw": []})
 assert t["refused"] is True
 assert t["refusal_code"] == training.R2_TRAINING_NO_PERSON_REFUSED
 assert t["floor"] == PHI_INV > 0.0


def test_kappa_outside_the_domain_is_refused():
 """κ outside [0, 1] is REFUSED (Law 171)."""
 t = training.train_squads(_person(), kappa=2.0)
 assert t["refused"] is True
 assert t["refusal_code"] == training.R2_TRAINING_KAPPA_RANGE_REFUSED


def test_the_verdict_is_simulated():
 """The verdict is [DECLARED]; the constants are exact."""
 t = training.train_squads(_person())
 assert t["verdict"] == "[DECLARED]"
 assert C_CRIT == 0.563263 and C_TARGET == 0.95 and PHI == 1.618033988749895
