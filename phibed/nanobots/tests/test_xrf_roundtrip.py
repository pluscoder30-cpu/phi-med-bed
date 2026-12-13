# phibed/nanobots/tests/test_xrf_roundtrip.py
# -*- coding: utf-8 -*-
"""The XRF MAPPING + the QUANTIZED<->PHYSICAL ROUND-TRIP + the TASK INVENTORY.

The proving tests for the three stages this lane adds:

 (a) the XRF mapping (``xrf_map.py``) — the XRF's stage grammar (the ear ->
  the classical chain -> the register -> the reading layer -> the CLI ->
  the receipt) read onto the nanobot lane; the CLASSICAL CHAIN (the
  datasets' features -> the coupling's phi-FREE u) is wired, and the
  READING LAYER is the explicit phi step;
 (b) the round-trip (``roundtrip.py``) — quantized (the digit/9) -> physical
  (the field's structure coherence, Law 198) -> read-back (the diagnosis
  re-read, Law 206) -> quantized (the healed digit), with the leg deltas
  TELESCOPING, the restoration BOUNDED, the ladder invariant CONSERVED,
  and the floor NEVER ZERO (Law 171);
 (c) the task inventory (``tasks.py``) — the healing (5 wired) + the
  candidate tasks (3), each with its law + its verdict; the wired tasks
  run the existing build.

EVERY fixture is the build's own (seed.generate / the coupling / healing /
the register); nothing is invented.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.coupling import COUPLING, couple, normalized_feature
from phibed.datasets.healing import SESSION_CYCLES
from phibed.nanobots.roundtrip import (
 physical_to_readback,
 quantized_state,
 quantized_to_physical,
 readback_to_quantized,
 round_trip,
 round_trip_structure,
)
from phibed.nanobots.tasks import TASKS, run_task, task_inventory
from phibed.nanobots.xrf_map import (
 NANOBOT_STAGES,
 XRF_STAGES,
 XRF_TO_NANOBOT,
 classical_chain,
 reading_layer,
 run_classical_chain,
 xrf_mapping,
)
from phibed.register.dna_register import LiveEarModel
from phibed.register.helix import COHERENCE_FLOOR, ladder_depth, ladder_rung_hz
from phibed.register.seed import build_seed_readout
from phibed.nanobots.registry import (
 DBW_DIGITS,
 LADDER_INVARIANT_DECLARED,
 LADDER_INVARIANT_HZ,
)


def _person() -> dict:
 """The generated person (the DECLARED saturating generation, Law 206)."""
 return build_seed_readout(live_ear=LiveEarModel())["person"]


# -- (a) the XRF mapping -----------------------------------------------------
def test_mapping_covers_every_xrf_stage():
 """Every XRF stage is mapped to a nanobot module + law + status."""
 m = xrf_mapping()
 assert m["xrf_stages"] == list(XRF_STAGES)
 assert m["nanobot_stages"] == list(NANOBOT_STAGES)
 assert [row["stage"] for row in XRF_TO_NANOBOT] == list(XRF_STAGES)
 assert m["n_stages"] == len(XRF_STAGES) == 7
 assert m["n_wired"] == len(XRF_STAGES)
 for row in XRF_TO_NANOBOT:
  assert row["module"], row
  assert row["law"], row
  assert row["status"].startswith("WIRED"), row
  assert row["verdict"] in ("[DECLARED]", "[PREDICTED]", "[VERIFIED]")
 # the XRF's certified readouts are carried
 assert len(m["xrf_readouts"]) == 2
 assert "71/71" in m["xrf_readouts"][0]["numbers"]
 assert "5/5" in m["xrf_readouts"][1]["numbers"]


def test_mapping_names_the_missing_stage_and_wires_it():
 """The missing stage (the classical chain) is named + wired."""
 m = xrf_mapping()
 assert m["wired_stage"] == "classical_chain"
 assert "classical chain" in m["missing_stage"].lower()
 row = next(r for r in XRF_TO_NANOBOT if r["stage"] == "classical_chain")
 assert "WIRED" in row["status"]
 assert "datasets/features.py" in row["module"]
 assert "datasets/coupling.py" in row["module"]


def test_classical_chain_is_phi_free_and_matches_the_coupling():
 """The classical chain's ``u`` is the DECLARED phi-FREE normalization."""
 for lane, feats in (("ecg", {"rmssd_ms": 120.0}),
      ("bone", {"edge_density": 0.02}),
      ("genome", {"gc_fraction": 0.55}),
      ("virus", {"gc_fraction": 0.60}),
      ("clinvar", {"pathogenicity_score": 0.8})):
  spec = COUPLING[lane]
  value = float(feats[spec.feature])
  chain = classical_chain(lane, feats)
  assert chain["refused"] is False, lane
  assert chain["u"] == pytest.approx(
   normalized_feature(value, spec.half_scale, spec.direction), rel=1e-15)
  # phi-FREE: u is the declared monotone normalization, no phi anywhere
  assert chain["u"] == pytest.approx(
   value / (value + spec.half_scale) if spec.direction > 0
   else spec.half_scale / (spec.half_scale + value), rel=1e-15)
  assert chain["c_classical"] == pytest.approx(
   C_CRIT + (1.0 - C_CRIT) * chain["u"], rel=1e-15)
  # the classical coherence is the kappa->0 reading (no phi-ground):
  # it is strictly below the reading layer's kappa=1 field reading
  layer = reading_layer(chain["u"])
  assert layer["c_field"] > chain["c_classical"]
  assert layer["phi_delta"] == pytest.approx(
   (1.0 - C_CRIT) * PHI_INV * (1.0 - chain["u"]), rel=1e-15)
  assert layer["c_field"] == pytest.approx(
   couple(value, spec.half_scale, spec.direction), rel=1e-15)


def test_classical_chain_reads_the_floor_for_an_absent_feature():
 """An absent/unreadable feature reads the floor, never a synthesized value."""
 chain = classical_chain("ecg", {})
 assert chain["refused"] is False
 assert chain["u"] == 0.0
 assert chain["c_classical"] == C_CRIT
 assert "floor" in chain["reason"]
 assert classical_chain("ecg", {"rmssd_ms": None})["u"] == 0.0
 assert classical_chain("ecg", {"rmssd_ms": "abc"})["u"] == 0.0


def test_classical_chain_refuses_an_unknown_lane():
 """An unknown lane is REFUSED (never an invented lane, Law 171)."""
 bad = classical_chain("no-such-lane", {"x": 1.0})
 assert bad["refused"] is True
 assert bad["refusal_code"] == "R2_NANOBOT_CLASSICAL_CHAIN_LANE_REFUSED"
 full = run_classical_chain("no-such-lane", {"x": 1.0})
 assert full["refused"] is True
 assert full["reading_layer"] is None


def test_reading_layer_is_the_explicit_phi_step():
 """The reading layer lifts u by the phi-ground (Law 2396's kappa=1 step)."""
 layer = reading_layer(0.0)
 assert layer["g"] == pytest.approx(PHI_INV, rel=1e-15)
 assert layer["c_field"] == pytest.approx(C_CRIT + (1.0 - C_CRIT) * PHI_INV,
            rel=1e-15)
 assert layer["kappa"] == 1.0
 assert layer["floor"] == COHERENCE_FLOOR > 0.0
 # the full carrier reads 1.0
 assert reading_layer(1.0)["c_field"] == pytest.approx(1.0, rel=1e-15)


def test_run_classical_chain_carries_the_exact_ladder():
 """The wired stage's rung_hz is the EXACT 528*phi^n (never the rounded)."""
 full = run_classical_chain("ecg", {"rmssd_ms": 120.0})
 assert full["refused"] is False
 assert full["rung"] == COUPLING["ecg"].rung
 assert full["rung_hz"] == pytest.approx(F_BASE * PHI ** full["rung"], rel=1e-15)
 assert full["rung_hz"] == pytest.approx(ladder_rung_hz(full["rung"]), rel=1e-15)
 assert full["c_field"] == pytest.approx(
  full["reading_layer"]["c_field"], rel=1e-15)


# -- (b) the quantized<->physical round-trip ---------------------------------
def test_roundtrip_stages_are_the_declared_map():
 """The four stages: digit/9 -> field*digit/9 -> restore -> healed digit."""
 person = _person()
 rt = round_trip(person)
 assert rt["refused"] is False
 assert rt["n_structures"] == 10
 assert len(rt["rows"]) == 10
 for r in rt["rows"]:
  digit = r["digit"]
  assert r["quantized"] == pytest.approx(digit / 9.0, rel=1e-15)
  assert r["quantized"] == pytest.approx(quantized_state(digit), rel=1e-15)
  assert r["physical"] == pytest.approx(
   quantized_to_physical(digit, r["field_carried"]), rel=1e-15)
  assert r["physical"] == pytest.approx(
   r["field_carried"] * digit / 9.0, rel=1e-15)
  assert r["readback"] == pytest.approx(
   physical_to_readback(r["physical"])["c_readback"], rel=1e-15)
  assert r["healed_digit"] == readback_to_quantized(r["readback"])
  assert 1 <= r["healed_digit"] <= 9
  assert r["zero_free"] is True


def test_roundtrip_leg_deltas_telescope():
 """The round-trip delta = d1 + d2 + d3 (the accounting is conserved)."""
 rt = round_trip(_person())
 for r in rt["rows"]:
  assert r["d_roundtrip"] == pytest.approx(
   r["d1_quantized_to_physical"] + r["d2_physical_to_readback"]
   + r["d3_readback_to_quantized"], rel=1e-12, abs=1e-12)
  assert r["telescopes"] is True
 assert rt["all_telescope"] is True
 assert rt["d_roundtrip_sum"] == pytest.approx(sum(rt["d_roundtrip"]),
             rel=1e-12)


def test_roundtrip_floor_is_never_zero():
 """Every leg reads a floor, never a null (Law 171)."""
 rt = round_trip(_person())
 assert rt["floor"] == COHERENCE_FLOOR > 0.0
 assert rt["floor_ok"] is True
 for r in rt["rows"]:
  for key in ("quantized", "physical", "readback", "quantized_after"):
   assert r[key] >= COHERENCE_FLOOR > 0.0, (r["structure"], key)
  assert r["floor"] == COHERENCE_FLOOR > 0.0


def test_roundtrip_conservation_bounded_and_invariant():
 """The restoration is bounded (Law 206) + the ladder invariant is conserved."""
 rt = round_trip(_person())
 assert rt["all_bounded"] is True
 assert rt["all_invariant_conserved"] is True
 assert rt["all_above_c_crit"] is True
 assert rt["conservation"]["delta_telescopes"] is True
 assert rt["conservation"]["restoration_bounded"] is True
 assert rt["conservation"]["ladder_invariant_conserved"] is True
 for r in rt["rows"]:
  lo = min(r["physical"], C_TARGET) - 1e-12
  hi = max(r["physical"], C_TARGET) + 1e-12
  assert lo <= r["readback"] <= hi
  assert r["readback"] > C_CRIT
  assert r["rung_hz"] == pytest.approx(ladder_rung_hz(r["structure"]),
            rel=1e-15)
  assert r["depth"] == pytest.approx(ladder_depth(r["structure"]), rel=1e-15)
  assert r["rung_hz"] * r["depth"] == pytest.approx(
   LADDER_INVARIANT_HZ, rel=1e-9)
  assert r["rung_hz"] == pytest.approx(F_BASE * PHI ** r["structure"],
            rel=1e-15)
 assert LADDER_INVARIANT_HZ == pytest.approx(40134.946166, rel=1e-9)
 assert LADDER_INVARIANT_DECLARED == 40134.946166


def test_roundtrip_readback_is_the_restoration_program():
 """The read-back is the Law-206 restoration (the closed form = the iterative)."""
 from phibed.datasets.healing import restore_iterative
 rt = round_trip(_person())
 for r in rt["rows"]:
  closed = physical_to_readback(r["physical"])["c_readback"]
  it = restore_iterative(r["physical"])["c_restored"]
  assert closed == pytest.approx(it, rel=1e-12, abs=1e-12)
  assert r["readback"] == pytest.approx(C_TARGET, rel=1e-6)
  assert r["n_cycles"] == SESSION_CYCLES
  assert r["gamma"] == GAMMA
  assert r["c_target"] == C_TARGET


def test_roundtrip_structure_matches_the_mission_coherence():
 """The round-trip's physical leg IS the mission's structure coherence."""
 from phibed.nanobots.mission import read_structures
 person = _person()
 rt = round_trip(person)
 for r, s in zip(rt["rows"], read_structures(person)):
  assert r["structure"] == s["rung"]
  assert r["physical"] == pytest.approx(s["coherence"], rel=1e-15)
  assert r["field_carried"] == pytest.approx(s["field_carried"], rel=1e-15)


def test_roundtrip_refuses_a_person_without_dbw():
 """A person with no DBW is REFUSED (never an invented person, Law 171)."""
 rt = round_trip({"person_id": "x"})
 assert rt["refused"] is True
 assert rt["refusal_code"] == "R2_NANOBOT_ROUNDTRIP_NO_PERSON_REFUSED"
 assert rt["floor"] == COHERENCE_FLOOR > 0.0


def test_roundtrip_healed_digit_is_the_full_carrier():
 """The restoration drives every structure to C_target -> the digit 9."""
 rt = round_trip(_person())
 assert all(d == 9 for d in rt["healed_digits"])
 # the round-trip delta is the heal's delta: 1 - digit/9 (zero at the
 # full carrier, where the round-trip is already closed)
 for r in rt["rows"]:
  assert r["d_roundtrip"] == pytest.approx(1.0 - r["digit"] / 9.0,
             rel=1e-12)
 full = next(r for r in rt["rows"] if r["digit"] == 9)
 assert full["d_roundtrip"] == pytest.approx(0.0, abs=1e-12)


# -- (c) the task inventory --------------------------------------------------
def test_task_inventory_carries_the_law_and_the_verdict():
 """Every task carries its module + law + verdict; the counts are exact."""
 inv = task_inventory()
 assert inv["n_tasks"] == len(TASKS) == 8
 assert inv["n_wired"] == 5
 assert inv["n_candidate"] == 3
 assert inv["healing"] == ["decoherence-repair", "splice", "protect",
        "template-restore", "scale-cascade"]
 assert inv["candidates"] == ["imaging-the-structure", "delivery-the-field",
         "measurement"]
 for t in TASKS:
  assert t["module"], t
  assert "Law" in t["law"], t
  assert t["verdict"] in ("[DECLARED]", "[PREDICTED]"), t
  assert t["status"] in ("WIRED", "CANDIDATE")
 assert inv["floor"] == COHERENCE_FLOOR > 0.0


def test_wired_tasks_run_the_existing_build():
 """The wired tasks dispatch to the existing modules over the person."""
 person = _person()
 repair = run_task("decoherence-repair", person)
 assert repair["refused"] is not True
 assert repair["verdict"] == "[DECLARED]"
 assert repair["n_structures"] == 10
 assert all(d >= 0.0 for d in repair["heal_deltas"])
 assert all(r["above_c_crit"] for r in repair["rows"])

 sp = run_task("splice", person)
 assert sp["n_targets"] > 0
 assert sp["n_refused"] == 0

 pr = run_task("protect", person)
 assert pr["n_genes"] > 0
 assert all("Law 195" in r["law"] for r in pr["rows"])

 tr = run_task("template-restore", person)
 assert tr["master"]["exact"] is True
 assert tr["partial"]["exact"] is False
 assert tr["n_rungs"] == 55

 sc = run_task("scale-cascade", person)
 assert sc["n_structures"] == 10
 assert sc["scales"] == sorted(["carrier", "molecular", "structural",
         "organ", "nuclear", "vacuum"])


def test_run_task_refuses_an_unknown_or_candidate_task():
 """An unknown/candidate task is REFUSED (never an invented task, Law 171)."""
 person = _person()
 for name in ("no-such-task", "imaging-the-structure", "delivery-the-field",
     "measurement"):
  r = run_task(name, person)
  assert r["refused"] is True, name
  assert r["refusal_code"] == "R2_NANOBOT_TASK_UNKNOWN_REFUSED"
 assert run_task("decoherence-repair", {"person_id": "x"})["refused"] is True


# -- the CLI wiring ----------------------------------------------------------
def _cli():
 from phibed.cli import PhibedCLI
 td = tempfile.TemporaryDirectory()
 cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
     chain_dir=Path(td.name) / "sessions")
 return td, cli


def test_cli_nanobots_seals_the_mapping_roundtrip_and_tasks():
 """``phibed nanobots`` seals the XRF mapping + the round-trip + the tasks."""
 td, cli = _cli()
 try:
  result = cli.command(["nanobots"])
 finally:
  td.cleanup()
 assert "error" not in result, result
 assert result["receipt"]["input_sha256"]
 # the XRF mapping
 xrf = result["xrf_map"]
 assert xrf["n_stages"] == 7
 assert xrf["wired_stage"] == "classical_chain"
 # the round-trip
 rt = result["roundtrip"]
 assert rt["n_structures"] == 10
 assert rt["floor_ok"] is True
 assert rt["all_telescope"] is True
 assert rt["all_bounded"] is True
 assert rt["all_invariant_conserved"] is True
 assert all(1 <= d <= 9 for d in rt["healed_digits"])
 # the task inventory
 inv = result["task_inventory"]
 assert inv["n_tasks"] == 8
 assert inv["n_wired"] == 5
 # the mission report is unchanged
 assert result["nanobots"]["verdict"] == "[DECLARED]"


def test_cli_nanobots_malformed_t_still_seals_a_refusal():
 """A malformed --t is REFUSED with a sealed receipt (never a crash)."""
 td, cli = _cli()
 try:
  result = cli.command(["nanobots", "--t", "abc"])
 finally:
  td.cleanup()
 assert result["nanobots"] is None
 assert result["refusal"]["report"]["refusal"]["code"] == \
  "R2_SEED_T_RANGE_REFUSED"
 assert result["receipt"]["seq"] == result["refusal"]["seq"]


# -- the proving test --------------------------------------------------------
def test_xrf_roundtrip_prove():
 """The full prove: the mapping -> the classical chain -> the round-trip ->
 the tasks -> the CLI receipt."""
 m = xrf_mapping()
 assert m["n_stages"] == 7 and m["n_wired"] == 7
 assert m["wired_stage"] == "classical_chain"

 chain = run_classical_chain("ecg", {"rmssd_ms": 120.0})
 assert chain["refused"] is False
 assert chain["reading_layer"]["c_field"] > chain["classical_chain"]["c_classical"]

 rt = round_trip(_person())
 assert rt["n_structures"] == 10
 assert rt["floor_ok"] is True
 assert rt["all_telescope"] is True
 assert rt["all_bounded"] is True
 assert rt["all_invariant_conserved"] is True
 assert all(1 <= d <= 9 for d in rt["healed_digits"])

 inv = task_inventory()
 assert inv["n_tasks"] == 8 and inv["n_wired"] == 5
 for name in inv["healing"]:
  assert run_task(name, _person())["refused"] is not True

 td, cli = _cli()
 try:
  ok = cli.command(["nanobots"])
 finally:
  td.cleanup()
 assert "error" not in ok, ok
 assert ok["receipt"]["input_sha256"]
 assert ok["roundtrip"]["n_structures"] == 10
 assert ok["xrf_map"]["n_stages"] == 7
