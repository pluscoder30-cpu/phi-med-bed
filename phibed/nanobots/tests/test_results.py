# phibed/nanobots/tests/test_results.py
# -*- coding: utf-8 -*-
"""The MEASURABLE RESULTS — the proving tests.

The results on BOTH lanes:

 (a) the MODEL — the seed's the person: the mission's per-structure
  before/after coherence deltas + the five variants + the wound/virus
  closure + the hold;
 (b) the DATA — the datasets' the cohorts: the coupled + restored baselines +
  the heal delta + the separation closed + the variants driven by each
  cohort's diagnosis (the wound/virus closure + the hold).

The proving tests:

 (a) the model's per-structure deltas are the mission's (the READ -> TARGET ->
  SPLICE -> RE-COHERE) + the hold is above C_crit;
 (b) the wound/virus closures are the declared measurables;
 (c) the data's five cohorts carry the dataset-driven baselines (the numbers
  match the calibration JSON) + the hold;
 (d) the floor is the φ-ground φ⁻¹ (Law 171), never zero.

EVERY fixture is the build's own (seed.generate / mission / waver / the
dataset calibration); nothing is invented.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV
from phibed.datasets.calibrate import CATEGORIES
from phibed.datasets.healing import SESSION_CYCLES
from phibed.diagnoses.readout import load_calibration
from phibed.nanobots import results, waver
from phibed.nanobots.mission import run_mission
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import N_RUNGS, build_seed_readout


# -- (a) the model lane ------------------------------------------------------
def test_model_results_carry_the_per_structure_deltas():
 """The model's per-structure before/after deltas are the mission's."""
 person = build_seed_readout(live_ear=LiveEarModel())["person"]
 mission = run_mission(person)
 r = results.model_results()
 assert r["refused"] is not True
 assert r["n_structures"] == N_RUNGS == 10
 assert len(r["structures"]) == 10
 assert r["n_targeted"] == mission["n_targeted"]
 for row, s in zip(r["structures"], mission["structures"]):
  assert row["rung"] == s["rung"]
  assert row["coherence_before"] == pytest.approx(
   s["coherence"], rel=1e-15)
  assert row["coherence_after"] == pytest.approx(
   s["c_restored"], rel=1e-15)
  assert row["heal_delta"] == pytest.approx(
   s["heal_delta"], rel=1e-15)
  assert row["healed_digit"] == s["healed_digit"]
  assert row["targeted"] == s["targeted"]
 # the hold: the targeted structures re-read above C_crit (Law 195)
 assert r["all_targeted_held_above_crit"] is True
 for row in r["structures"]:
  if row["targeted"]:
   assert row["held_above_c_crit"] is True
   assert row["held_coherence"] > C_CRIT
  else:
   assert row["heal_delta"] == 0.0


def test_model_results_carry_the_five_variants():
 """The model's variants are the five nanoweaver variants."""
 r = results.model_results()
 assert set(r["variants"]) == set(waver.VARIANT_KEYS)
 for key, v in r["variants"].items():
  assert v["op"] == waver.VARIANTS[key]["op"]
  assert v["n_structures"] > 0
  assert v["floor"] == PHI_INV > 0.0


# -- (b) the wound / virus closure ------------------------------------------
def test_the_wound_and_virus_closures_are_the_measurables():
 """The wound closure is 1.0 (the restoration closes the gap); the virus
 closure is the protect's fraction (0, 1]."""
 r = results.model_results()
 assert r["wound_closure"] == pytest.approx(1.0, rel=1e-9)
 assert r["virus_closure"] == pytest.approx(
  r["variants"]["virus"]["closure_min"], rel=1e-15)
 assert 0.0 < r["virus_closure"] <= 1.0
 assert r["wound_hold"] is True
 assert r["virus_hold"] is True


# -- (c) the data lane -------------------------------------------------------
def test_data_results_span_the_five_cohorts():
 """The data's five cohorts carry the dataset-driven baselines + the hold."""
 r = results.data_results()
 assert r["refused"] is not True
 assert r["n_cohorts"] == len(CATEGORIES) == 5
 assert [c["category"] for c in r["cohorts"]] == list(CATEGORIES)
 for c in r["cohorts"]:
  assert c["n"] > 0
  assert c["coupled_baseline"] > 0.0
  assert c["restored_baseline"] > c["coupled_baseline"]
  assert c["heal_delta"] > 0.0
  assert c["hold_above_c_crit"] is True
  assert c["floor"] == PHI_INV > 0.0
  assert set(c["variants"]) == set(waver.VARIANT_KEYS)
 assert r["all_hold_above_c_crit"] is True
 assert r["heal_delta_sum"] > 0.0


def test_the_data_numbers_match_the_calibration():
 """The cohort baselines ARE the dataset calibration's numbers."""
 cal = load_calibration()
 assert cal, "the dataset calibration must be present"
 r = results.data_results()
 for c in r["cohorts"]:
  cc = cal["categories"][c["category"]]
  assert c["n"] == cc["n"]
  assert c["coupled_baseline"] == pytest.approx(
   cc["baseline_mean"], rel=1e-15)
  assert c["restored_baseline"] == pytest.approx(
   cc["restored_baseline_mean"], rel=1e-15)
  assert c["heal_delta"] == pytest.approx(cc["heal_delta"], rel=1e-15)
  assert c["separation_closed_frac"] == pytest.approx(
   cc["separation_closed_frac"], rel=1e-12)


def test_data_results_refuses_an_absent_calibration():
 """An absent calibration is DROPPED (absent is spoken, Law 171)."""
 r = results.data_results(calibration={})
 assert r["refused"] is True
 assert r["refusal_code"] == results.R2_RESULTS_NO_CALIBRATION_REFUSED
 assert r["floor"] == PHI_INV > 0.0


# -- (d) the combined results + the floor ------------------------------------
def test_build_results_carries_both_lanes():
 """The combined results carry the model + the data."""
 r = results.build_results()
 assert r["id"] == "nanoweaver-results"
 assert r["model"]["n_structures"] == 10
 assert r["data"]["n_cohorts"] == 5
 assert r["floor"] == PHI_INV > 0.0
 assert r["verdict"] == "[DECLARED]"
 assert "DECLARED" in r["declaration"]


def test_the_results_floor_is_never_zero():
 """Every channel reads the φ-ground φ⁻¹, never a null (Law 171)."""
 r = results.build_results()
 assert r["floor"] == PHI_INV > 0.0
 assert r["model"]["floor"] == PHI_INV > 0.0
 assert r["data"]["floor"] == PHI_INV > 0.0
 for row in r["model"]["structures"]:
  assert row["floor"] > 0.0
 for c in r["data"]["cohorts"]:
  assert c["floor"] == PHI_INV > 0.0


def test_the_constants_are_exact():
 """The constants are the corrected anchors (exact)."""
 r = results.build_results()
 c = r["constants"]
 assert c["PHI"] == 1.618033988749895
 assert c["C_CRIT"] == 0.563263
 assert c["C_TARGET"] == 0.95
 assert c["GAMMA"] == 0.0118
 assert c["SESSION_CYCLES"] == 3600
 assert c["FLOOR"] == PHI_INV
 assert c["F_BASE"] == 528.0


# -- the proving test --------------------------------------------------------
def test_results_prove():
 """The full prove: the model's deltas -> the wound/virus closure -> the
 data's cohorts -> the floor."""
 r = results.build_results()
 m, d = r["model"], r["data"]
 assert m["n_structures"] == 10
 assert m["all_targeted_held_above_crit"] is True
 assert m["wound_closure"] == pytest.approx(1.0, rel=1e-9)
 assert 0.0 < m["virus_closure"] <= 1.0
 assert d["n_cohorts"] == 5
 assert d["all_hold_above_c_crit"] is True
 assert r["floor"] == PHI_INV > 0.0
 assert SESSION_CYCLES == 3600 and GAMMA == 0.0118
