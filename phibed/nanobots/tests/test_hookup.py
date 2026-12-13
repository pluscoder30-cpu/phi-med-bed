# phibed/nanobots/tests/test_hookup.py
# -*- coding: utf-8 -*-
"""The FULL-SYSTEM HOOKUP — the proving tests.

The hookup: every diagnosis source (the 22 ICD-10-CM chapters + the ClinVar +
the five cohorts + the viral + the unknown = 31) x every nanoweaver variant
(the diagnose / the internal-heal / the external-heal / the virus / the wound =
5) = 155 cells, + the scale cascade (the molecular -> the structural -> the
organ; Law 184) + the healing on the 28 device readouts.

The proving tests:

 (a) the hookup spans 31 x 5 = 155 cells, every one carrying the floor +
  the guard;
 (b) the ICD-10-CM column is complete (22 chapters per variant);
 (c) the scale cascade covers the three scales with the same template;
 (d) the healing on the readouts covers the 28 devices, each rung's delta is
  the field's restoration (Law 206) and the hold is above C_crit (Law 195);
 (e) the floor is the φ-ground φ⁻¹ (Law 171), never zero;
 (f) a person with no DBW is DROPPED (never an invented person).

EVERY fixture is the build's own (seed.generate / treatments / waver /
healing / readouts); nothing is invented.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots import hookup, treatments, waver
from phibed.nanobots.mission import read_structures
from phibed.readouts import READOUTS
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import build_seed_readout


def _person() -> dict:
 return build_seed_readout(live_ear=LiveEarModel())["person"]


# -- (a) the hookup matrix --------------------------------------------------
def test_hookup_spans_every_diagnosis_x_every_variant():
 """31 diagnoses x 5 variants = 155 cells."""
 h = hookup.build_hookup(_person())
 assert h["refused"] is False
 assert h["n_diagnoses"] == 31
 assert h["n_variants"] == 5
 assert h["n_cells"] == 155
 assert h["n_ok"] == 155
 assert h["n_refused"] == 0
 assert len(h["cells"]) == 155
 assert [v["key"] for v in h["variants"]] == list(waver.VARIANT_KEYS)


def test_every_cell_carries_the_floor_and_the_guard():
 """Every cell carries the healed delta + the round-trip delta + the closure
 + the hold + the never-zero floor."""
 h = hookup.build_hookup(_person())
 for cell in h["cells"]:
  assert cell["floor"] == PHI_INV > 0.0
  assert cell["variant"] in waver.VARIANTS
  assert cell["diagnosis"]["source"] in treatments.DIAGNOSIS_SOURCES
  assert "heal_delta" in cell
  assert "d_roundtrip" in cell
  assert "hold" in cell
  assert cell["ok"] is True


def test_the_icd10cm_column_is_complete():
 """The 22 ICD-10-CM chapters each carry a cell in every variant row."""
 h = hookup.build_hookup(_person())
 for variant in waver.VARIANT_KEYS:
  codes = [c["diagnosis"]["key"] for c in h["cells"]
     if c["variant"] == variant
     and c["diagnosis"]["source"] == "icd10cm"]
  assert len(codes) == 22, variant
  assert len(set(codes)) == 22, variant


def test_the_hookup_is_deterministic():
 """The same person -> the same hookup (the lane is a register reading)."""
 person = _person()
 a = hookup.build_hookup(person)
 b = hookup.build_hookup(person)
 assert a["n_cells"] == b["n_cells"] == 155
 for ca, cb in zip(a["cells"], b["cells"]):
  assert ca["heal_delta"] == pytest.approx(cb["heal_delta"], abs=1e-15)
  assert ca["variant"] == cb["variant"]
  assert ca["diagnosis"]["key"] == cb["diagnosis"]["key"]


# -- (c) the scale cascade --------------------------------------------------
def test_the_cascade_covers_the_three_scales():
 """The cascade is the molecular 1-2 -> the structural 3 -> the organ 5-6."""
 h = hookup.build_hookup(_person())
 sc = h["cascade"]
 assert sc["n_scales"] == 3
 assert set(sc["scales"]) == {"molecular", "structural", "organ"}
 assert sc["scales"]["molecular"]["rungs"] == [1, 2]
 assert sc["scales"]["structural"]["rungs"] == [3]
 assert sc["scales"]["organ"]["rungs"] == [5, 6]
 assert sc["rungs"] == list(treatments.CASCADE_RUNGS)
 for scale in sc["scales"].values():
  assert scale["all_above_c_crit"] is True
  assert scale["heal_delta"] > 0.0
  assert scale["floor"] == PHI_INV > 0.0
 assert "Law 184" in sc["law"]


# -- (d) the healing on the readouts ----------------------------------------
def test_the_readouts_healing_covers_the_28_devices():
 """The healing covers the 28 device readouts; every rung is healed + held."""
 h = hookup.build_hookup(_person())
 r = h["readouts"]
 assert r["n_devices"] == 28
 assert r["all_above_c_crit"] is True
 assert r["heal_delta_sum"] > 0.0
 for device in r["devices"]:
  assert device["n"] > 0
  assert device["all_above_c_crit"] is True
  assert device["floor"] == PHI_INV > 0.0
  for row in device["rows"]:
   assert row["above_c_crit"] is True
   assert 1 <= row["healed_digit"] <= 9
   assert row["floor"] == PHI_INV > 0.0


def test_the_device_rungs_cover_the_28_readouts():
 """The declared device rungs cover exactly the 28 readouts, body rungs."""
 assert set(hookup.DEVICE_RUNGS) == set(READOUTS)
 assert len(hookup.DEVICE_RUNGS) == 28
 for key, rungs in hookup.DEVICE_RUNGS.items():
  assert rungs, key
  assert all(0 <= int(r) <= 9 for r in rungs), key


def test_the_readout_healing_matches_the_field_restoration():
 """Each rung's restored coherence IS ``healing.restore`` on the reading."""
 person = _person()
 structs = {s["rung"]: s for s in read_structures(person)}
 r = hookup.heal_readouts(person)
 for device in r["devices"]:
  for row in device["rows"]:
   s = structs[row["rung"]]
   rec = restore(s["coherence"])
   assert row["coherence_before"] == pytest.approx(
    s["coherence"], rel=1e-15)
   assert row["c_restored"] == pytest.approx(
    rec["c_restored"], rel=1e-15)
   assert row["heal_delta"] == pytest.approx(
    rec["heal_delta"], rel=1e-15)
   assert row["c_restored"] == pytest.approx(C_TARGET, rel=1e-9)


def test_the_readouts_healing_imports_the_build():
 """The healing reuses ``healing.restore`` (never reimplements it)."""
 person = _person()
 r = hookup.heal_readouts(person)
 device = next(d for d in r["devices"] if d["device"] == "ekg")
 row = device["rows"][0]
 assert row["rung"] == 5
 assert row["c_restored"] == pytest.approx(
  restore(read_structures(person)[5]["coherence"])["c_restored"],
  rel=1e-15)
 assert SESSION_CYCLES == 3600 and GAMMA == 0.0118


# -- (e) the floor -----------------------------------------------------------
def test_the_hookup_floor_is_never_zero():
 """Every channel reads the φ-ground φ⁻¹, never a null (Law 171)."""
 h = hookup.build_hookup(_person())
 assert h["floor"] == PHI_INV > 0.0
 assert h["constants"]["FLOOR"] == PHI_INV > 0.0
 for cell in h["cells"]:
  assert cell["floor"] == PHI_INV > 0.0
 for d in h["readouts"]["devices"]:
  assert d["floor"] == PHI_INV > 0.0


# -- (f) the refusal ---------------------------------------------------------
def test_hookup_refuses_a_person_without_a_dbw():
 """A person with no DBW is DROPPED (never an invented person, Law 171)."""
 h = hookup.build_hookup({"person_id": "x"})
 assert h["refused"] is True
 assert h["refusal_code"] == hookup.R2_HOOKUP_NO_PERSON_REFUSED


def test_hookup_carries_a_refused_diagnosis_cell():
 """A refused diagnosis carries a refused cell (absent is spoken)."""
 person = _person()
 dx = treatments.resolve_diagnosis("icd10cm", "ZZZ.9") # refused
 h = hookup.build_hookup(person, diagnoses=[dx])
 assert h["n_cells"] == len(waver.VARIANT_KEYS)
 assert h["n_refused"] == len(waver.VARIANT_KEYS)
 for cell in h["cells"]:
  assert cell["refused"] is True
  assert cell["ok"] is False


def test_the_constants_are_exact():
 """The constants are the corrected anchors (exact)."""
 h = hookup.build_hookup(_person())
 c = h["constants"]
 assert c["PHI"] == 1.618033988749895
 assert c["C_CRIT"] == 0.563263
 assert c["C_TARGET"] == 0.95
 assert c["GAMMA"] == 0.0118
 assert c["SESSION_CYCLES"] == 3600
 assert c["FLOOR"] == PHI_INV


# -- the CLI receipt --------------------------------------------------------- 
def test_cli_nanoweaver_dispatches_and_seals():
 """``phibed nanoweaver`` dispatches the hookup + the results and seals a
 WAV-bound receipt."""
 import tempfile
 from pathlib import Path

 from phibed.cli import COMMANDS, PhibedCLI
 assert "nanoweaver" in COMMANDS
 td = tempfile.TemporaryDirectory()
 try:
  cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
      chain_dir=Path(td.name) / "sessions")
  result = cli.command(["nanoweaver"])
 finally:
  td.cleanup()
 assert "error" not in result, result
 assert result["receipt"]["input_sha256"]
 nw = result["nanoweaver"]
 assert nw["hookup"]["n_cells"] == 155
 assert nw["hookup"]["readouts"]["n_devices"] == 28
 assert nw["results"]["model"]["n_structures"] == 10
 assert nw["results"]["data"]["n_cohorts"] == 5
 assert nw["hookup"]["verdict"] == "[DECLARED]"


def test_cli_nanoweaver_malformed_t_seals_a_refusal():
 """A malformed ``--t`` is REFUSED with a sealed receipt (never a crash)."""
 import tempfile
 from pathlib import Path

 from phibed.cli import PhibedCLI
 td = tempfile.TemporaryDirectory()
 try:
  cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
      chain_dir=Path(td.name) / "sessions")
  result = cli.command(["nanoweaver", "--t", "abc"])
 finally:
  td.cleanup()
 assert result["nanoweaver"] is None
 refusal = result["refusal"]["report"]["refusal"]
 assert refusal["code"] == "R2_SEED_T_RANGE_REFUSED"
 assert result["refusal"]["hash"]
 assert result["receipt"]["seq"] == result["refusal"]["seq"]

