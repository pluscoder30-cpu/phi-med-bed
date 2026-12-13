# phibed/nanobots/tests/test_treatments.py
# -*- coding: utf-8 -*-
"""The NANOBOT TREATMENT LANE — the proving tests.

The lane's contract:

 (a) the REGISTRY — the five treatment modes (the key -> the mode -> the rungs
  -> the guard): the decoherence-repair (Law 206), the digit-splice
  (helix.splice, guarded), the protect (Law 195), the scale cascade
  (Law 184), the template-restore (the full DBW regeneration);
 (b) the DIAGNOSIS SOURCES — every source resolves to its targeted rungs +
  reading: the 22 ICD-10-CM chapters, the ClinVar pathogenic/benign, the
  five dataset cohorts, the viral lane, the unknown signature;
 (c) the MISSION — a diagnosis -> the targeted structures -> the five modes,
  each carrying the healed digits + the delta + the never-zero floor + the
  guard's refusal;
 (d) the constants are EXACT (PHI / C_CRIT / C_TARGET / GAMMA) and the floor is
  the phi-ground phi^-1 (Law 171), never zero.

EVERY fixture is the build's own (seed.generate / the register's LiveEarModel
reading / healing.restore / helix.splice / helix.protect / the coupling); nothing
is invented.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots import treatments
from phibed.nanobots.mission import read_structures
from phibed.nanobots.registry import digit_from_coherence
from phibed.nanobots.template import build_template
from phibed.register.dna_register import LiveEarModel
from phibed.register.helix import COHERENCE_FLOOR, protect, splice
from phibed.register.seed import N_RUNGS, atomic_rung_of, build_seed_readout


def _person() -> dict:
 """The generated person (the DECLARED saturating generation, Law 206)."""
 return build_seed_readout(live_ear=LiveEarModel())["person"]


def _structures() -> list[dict]:
 """The person's 10 body structures (the mission's READ)."""
 return read_structures(_person())


# -- (a) the registry --------------------------------------------------------
def test_treatment_registry_is_complete():
 """The registry carries EXACTLY the five treatment modes."""
 assert set(treatments.TREATMENTS) == {
  "decoherence_repair", "digit_splice", "protect", "scale_cascade",
  "template_restore"}
 assert tuple(treatments.TREATMENT_KEYS) == (
  "decoherence_repair", "digit_splice", "protect", "scale_cascade",
  "template_restore")
 for key, spec in treatments.TREATMENTS.items():
  assert spec["key"] == key
  assert spec["mode"] == key
  assert spec["rungs"]
  assert spec["guard"] == "C_crit"
  assert "Law" in spec["law"]
  assert spec["inputs"] and spec["op"] and spec["output"]


def test_treatment_constants_are_exact():
 """The constants are EXACT; the floor is the phi-ground phi^-1 (Law 171)."""
 assert treatments.PHI == 1.618033988749895
 assert treatments.C_CRIT == 0.563263
 assert treatments.C_TARGET == 0.95
 assert treatments.GAMMA == 0.0118
 assert treatments.FLOOR == PHI_INV == 0.6180339887498949
 assert treatments.FLOOR > 0.0
 assert treatments.F_BASE == 528.0


def test_scale_cascade_rungs_are_the_declared_scales():
 """The cascade is the molecular 1-2 -> the structural 3 -> the organ 5-6."""
 assert treatments.CASCADE_SCALES == {
  "molecular": (1, 2), "structural": (3,), "organ": (5, 6)}
 assert treatments.CASCADE_RUNGS == (1, 2, 3, 5, 6)


# -- (b) the decoherence-repair (Law 206) ------------------------------------
def test_decoherence_repair_is_the_gamma_progression():
 """The repair IS healing.restore: the delta + the healed digit match."""
 for s in _structures():
  r = treatments.decoherence_repair(s)
  rec = restore(s["coherence"])
  assert r["ok"] is True and r["refused"] is False
  assert r["c_restored"] == pytest.approx(rec["c_restored"], rel=1e-12)
  assert r["heal_delta"] == pytest.approx(rec["heal_delta"], rel=1e-12)
  assert r["healed_digit"] == digit_from_coherence(rec["c_restored"])
  assert 1 <= r["healed_digit"] <= 9
  assert r["n_cycles"] == SESSION_CYCLES
  assert r["gamma"] == GAMMA
  assert r["c_target"] == C_TARGET
  assert r["floor"] == treatments.FLOOR > 0.0
  assert r["law"] == ("Law 206 (the constructive progression) / "
       "Law 195 (life = coherence maintenance)")


def test_decoherence_repair_guard_refuses_a_below_crit_result():
 """A repair whose restored coherence is <= C_crit is REFUSED (the wall)."""
 s = {"rung": 0, "role": "the carrier anchor", "digit": 2,
   "field_carried": 0.5, "coherence": 0.1}
 r = treatments.decoherence_repair(s, n_cycles=0)
 assert r["refused"] is True
 assert r["ok"] is False
 assert r["code"] == treatments.R2_TREATMENT_DECOHERENCE_BELOW_CRIT
 assert r["c_restored"] <= C_CRIT
 assert "C_crit" in r["reason"]


# -- (c) the digit-splice (helix.splice, guarded) ----------------------------
def test_digit_splice_is_the_guarded_helix_splice():
 """The splice IS helix.splice: the coherence + the digit match."""
 for s in _structures():
  r = treatments.digit_splice(s)
  gene = {"key": f"rung-{s['rung']}", "field_carried": s["field_carried"],
    "digit": s["digit"]}
  sp = splice(gene, r["healed_digit"])
  assert r["ok"] is True and r["refused"] is False
  assert r["coherence_after"] == pytest.approx(sp["coherence"], rel=1e-12)
  assert r["heal_delta"] == pytest.approx(
   sp["coherence"] - s["coherence"], rel=1e-12)
  assert r["floor"] == treatments.FLOOR > 0.0


def test_digit_splice_guard_refuses_a_decohering_edit():
 """A splice that keeps the coherence <= C_crit is REFUSED (the wall)."""
 s = {"rung": 3, "role": "the DNA helix", "digit": 9,
   "field_carried": 0.75, "coherence": 0.75}
 r = treatments.digit_splice(s, new_digit=1)
 assert r["refused"] is True
 assert r["code"] == "R2_SPLICE_DECOHERES_REFUSED"
 assert r["coherence_after"] <= C_CRIT


# -- (d) the protect (Law 195) ----------------------------------------------
def test_protect_restores_a_decohered_structure_to_the_full_carrier():
 """A decohered structure is restored to the full carrier (digit 9)."""
 s = {"rung": 5, "role": "the heart rhythm", "digit": 2,
   "field_carried": 0.9, "coherence": 0.2}
 r = treatments.protect(s)
 assert r["ok"] is True and r["refused"] is False
 assert r["protected"] is True
 assert r["healed_digit"] == 9
 assert r["coherence_after"] > C_CRIT
 assert r["heal_delta"] > 0.0
 assert r["floor"] == treatments.FLOOR > 0.0
 assert r["law"] == "Law 195 (life = coherence maintenance)"


def test_protect_leaves_a_coherent_structure_unchanged():
 """A coherent structure is carried (no restoration, delta 0)."""
 s = {"rung": 7, "role": "the consciousness", "digit": 9,
   "field_carried": 0.9, "coherence": 0.9}
 r = treatments.protect(s)
 assert r["protected"] is False
 assert r["healed_digit"] == 9
 assert r["heal_delta"] == 0.0
 assert r["refused"] is False


def test_protect_guard_refuses_when_the_full_carrier_cannot_hold():
 """A reading whose full carrier is still <= C_crit is REFUSED."""
 s = {"rung": 0, "role": "the carrier anchor", "digit": 2,
   "field_carried": 0.5, "coherence": 0.1}
 r = treatments.protect(s)
 assert r["refused"] is True
 assert r["code"] == treatments.R2_TREATMENT_PROTECT_DECOHERED
 assert r["coherence_after"] <= C_CRIT


# -- (e) the scale cascade (Law 184) -----------------------------------------
def test_scale_cascade_covers_the_three_scales_with_the_same_template():
 """The cascade applies the SAME template at the molecular/structural/organ."""
 r = treatments.scale_cascade(_structures(),
         treatment_key="decoherence_repair")
 assert r["ok"] is True
 assert set(r["scales"]) == {"molecular", "structural", "organ"}
 assert r["scales"]["molecular"]["rungs"] == [1, 2]
 assert r["scales"]["structural"]["rungs"] == [3]
 assert r["scales"]["organ"]["rungs"] == [5, 6]
 assert r["rungs"] == list(treatments.CASCADE_RUNGS)
 flat = []
 for scale in ("molecular", "structural", "organ"):
  entries = r["scales"][scale]["results"]
  assert entries, scale
  for row in entries:
   assert row["treatment"] == "decoherence_repair"
   assert row["floor"] == treatments.FLOOR > 0.0
  flat.extend(row["healed_digit"] for row in entries)
 assert r["healed_digits"] == flat
 assert all(1 <= d <= 9 for d in flat)
 assert "Law 184" in r["law"]


def test_scale_cascade_guard_propagates_a_refused_template():
 """A cascade whose template refuses at a scale carries the refusal."""
 structs = [dict(s) for s in _structures()]
 for s in structs:
  if s["rung"] in (1, 2):
   s["field_carried"] = 0.1
   s["coherence"] = 0.1 * s["digit"] / 9.0
 r = treatments.scale_cascade(structs, treatment_key="digit_splice")
 assert r["scales"]["molecular"]["n_refused"] >= 1
 assert r["n_refused"] >= 1


# -- (f) the template-restore (the full DBW regeneration) --------------------
def test_template_restore_regenerates_the_full_dbw():
 """The restore resets every rung to the template's atomic digit (Law 184)."""
 person = _person()
 t = build_template(person)
 r = treatments.template_restore(person, t)
 assert r["ok"] is True and r["refused"] is False
 assert r["n_rungs"] == person["n_rungs"] == 55
 assert r["healed_digits"] == [row["digit"] for row in person["dbw"]]
 assert r["template_self_similar"] is True
 assert r["heal_delta"] == pytest.approx(0.0, abs=1e-15)
 assert r["floor"] == treatments.FLOOR > 0.0
 assert "Law 184" in r["law"]


def test_template_restore_repairs_a_tampered_dbw():
 """A tampered rung is regenerated from the template (the delta is spoken)."""
 person = _person()
 t = build_template(person)
 tampered = {**person, "dbw": [dict(r) for r in person["dbw"]]}
 tampered["dbw"][10]["digit"] = 1
 tampered["dbw"][10]["coherence"] = 1.0 / 9.0
 r = treatments.template_restore(tampered, t)
 assert r["ok"] is True
 row = r["rows"][10]
 assert row["digit_before"] == 1
 assert row["healed_digit"] == t["atomic_digits"][atomic_rung_of(10)]
 assert row["heal_delta"] != 0.0
 assert r["healed_digits"][10] == row["healed_digit"]


def test_template_restore_refuses_a_tampered_template():
 """A template that fails the Law-184 proof is REFUSED (never a bad reset)."""
 person = _person()
 t = build_template(person)
 bad = {**t, "rungs": [dict(r) for r in t["rungs"]]}
 bad["rungs"][10]["digit"] = 9 if bad["rungs"][10]["digit"] != 9 else 8
 r = treatments.template_restore(person, bad)
 assert r["refused"] is True
 assert r["code"] == treatments.R2_TREATMENT_TEMPLATE_NOT_SELF_SIMILAR
 assert r["healed_digits"] == []


def test_template_restore_refuses_a_decohered_template():
 """A template whose mean carrier coherence is <= C_crit is REFUSED."""
 person = _person()
 t = build_template(person)
 low = {**t, "atomic_digits": [1] * N_RUNGS,
   "rungs": [{**r, "digit": 1} for r in t["rungs"]]}
 r = treatments.template_restore(person, low)
 assert r["refused"] is True
 assert r["code"] == treatments.R2_TREATMENT_TEMPLATE_DECOHERED


# -- (g) the diagnosis sources ----------------------------------------------
def test_diagnosis_sources_are_complete():
 """The sources are EXACTLY the five diagnosis channels."""
 assert set(treatments.DIAGNOSIS_SOURCES) == {
  "icd10cm", "clinvar", "cohort", "viral", "unknown"}


def test_resolve_all_22_icd10cm_chapters():
 """Every ICD-10-CM chapter resolves to its declared rungs + reading."""
 from phibed.diagnoses.readout import _chapter_representatives
 reps = _chapter_representatives()
 assert len(reps) == 22
 for code in reps:
  dx = treatments.resolve_diagnosis("icd10cm", code)
  assert dx["ok"] is True, code
  assert dx["refused"] is False
  assert dx["rungs"], code
  assert dx["reading"] > 0.0
  assert dx["floor"] == treatments.FLOOR > 0.0
  assert all(0 <= r < N_RUNGS for r in dx["rungs"])
 # the circulatory representative (I00) -> the heart-rhythm rung 5
 assert treatments.resolve_diagnosis("icd10cm", "I00")["rungs"] == [5]


def test_resolve_clinvar_pathogenic_and_benign():
 """The pathogenic variant decoheres below the benign (the CLNSIG map)."""
 p = treatments.resolve_diagnosis("clinvar", "Pathogenic")
 b = treatments.resolve_diagnosis("clinvar", "Benign")
 assert p["ok"] and b["ok"]
 assert p["reading"] < b["reading"]
 assert 6 in p["rungs"] and 6 in b["rungs"]
 assert p["floor"] == treatments.FLOOR > 0.0


def test_resolve_the_five_dataset_cohorts():
 """Every calibration category resolves to its coupling rungs + baseline."""
 for cat in ("healthy_control", "brugada", "arrhythmia", "fracture",
    "viral"):
  dx = treatments.resolve_diagnosis("cohort", cat)
  assert dx["ok"] is True, cat
  assert dx["rungs"] == list(treatments.COHORT_RUNGS[cat])
  assert dx["reading"] > 0.0
  assert dx["floor"] == treatments.FLOOR > 0.0


def test_resolve_viral_and_unknown_signatures():
 """The viral lane + the unknown signature resolve to their rungs."""
 v = treatments.resolve_diagnosis("viral")
 u = treatments.resolve_diagnosis("unknown")
 assert v["ok"] and u["ok"]
 assert v["rungs"] == [6]
 assert u["rungs"]
 assert all(0 <= r < N_RUNGS for r in u["rungs"])
 assert v["floor"] == u["floor"] == treatments.FLOOR > 0.0


def test_resolve_refuses_an_unknown_source_and_code():
 """An unknown source / an unknown ICD-10-CM code is REFUSED (Law 171)."""
 bad_source = treatments.resolve_diagnosis("nonsense")
 assert bad_source["refused"] is True
 assert bad_source["code"] == treatments.R2_TREATMENT_UNKNOWN_SOURCE
 bad_code = treatments.resolve_diagnosis("icd10cm", "ZZZ.9")
 assert bad_code["refused"] is True
 assert bad_code["code"] == treatments.R2_TREATMENT_UNKNOWN_CODE


def test_diagnosis_set_spans_every_source():
 """The diagnosis set covers the 22 chapters + ClinVar + cohorts + viral +
 unknown (31 diagnoses)."""
 dxs = treatments.diagnosis_set()
 sources = [d["source"] for d in dxs]
 assert sources.count("icd10cm") == 22
 assert sources.count("clinvar") == 2
 assert sources.count("cohort") == 5
 assert sources.count("viral") == 1
 assert sources.count("unknown") == 1
 assert len(dxs) == 31
 assert all(d["ok"] for d in dxs)


# -- (h) the diagnosis-driven mission ----------------------------------------
def test_mission_runs_all_five_treatments_for_a_diagnosis():
 """A diagnosis -> the targeted structures -> the five modes."""
 person = _person()
 dx = treatments.resolve_diagnosis("icd10cm", "I00")
 m = treatments.run_treatment_mission(person, dx)
 assert m["refused"] is False
 assert m["diagnosis"]["key"] == "I00"
 assert set(m["treatments"]) == set(treatments.TREATMENTS)
 for key, res in m["treatments"].items():
  assert res["floor"] == treatments.FLOOR > 0.0
  assert "healed_digits" in res
  assert "heal_delta" in res
  assert "n_refused" in res
 assert m["verdict"] == "[DECLARED]"


def test_mission_targets_the_diagnosis_rungs():
 """The decoherence-repair/splice act on the diagnosis's rungs."""
 person = _person()
 dx = treatments.resolve_diagnosis("icd10cm", "I00") # rung 5
 m = treatments.run_treatment_mission(person, dx)
 rep = m["treatments"]["decoherence_repair"]
 assert [row["rung"] for row in rep["rows"]] == [5]
 sp = m["treatments"]["digit_splice"]
 assert [row["rung"] for row in sp["rows"]] == [5]


def test_the_clinvar_reading_drives_the_treatment():
 """The pathogenic/benign reading drives the targeted structures (the
 genetic decoherence lowers the field's reading at the rung)."""
 person = _person()
 p = treatments.resolve_diagnosis("clinvar", "Pathogenic")
 b = treatments.resolve_diagnosis("clinvar", "Benign")
 assert p["reading"] < b["reading"]
 mp = treatments.run_treatment_mission(person, p)
 mb = treatments.run_treatment_mission(person, b)
 assert (mp["treatments"]["digit_splice"]["heal_delta"]
   != mb["treatments"]["digit_splice"]["heal_delta"])
 # the diagnosis's reading IS the targeted structure's field-carried reading
 assert mp["treatments"]["digit_splice"]["rows"][0]["field_carried"] == \
  pytest.approx(p["reading"], rel=1e-12)



def test_mission_protect_covers_the_whole_body():
 """The protect (Law 195) maintains every body structure."""
 person = _person()
 dx = treatments.resolve_diagnosis("icd10cm", "I00")
 m = treatments.run_treatment_mission(person, dx)
 pr = m["treatments"]["protect"]
 assert len(pr["rows"]) == N_RUNGS


def test_mission_template_restore_covers_the_full_dbw():
 """The template-restore regenerates the person's full DBW (55 rungs)."""
 person = _person()
 dx = treatments.resolve_diagnosis("clinvar", "Pathogenic")
 m = treatments.run_treatment_mission(person, dx)
 tr = m["treatments"]["template_restore"]
 assert len(tr["healed_digits"]) == person["n_rungs"] == 55


def test_mission_floor_is_never_zero():
 """Every treatment's floor is the phi-ground, never zero (Law 171)."""
 person = _person()
 dx = treatments.resolve_diagnosis("cohort", "fracture")
 m = treatments.run_treatment_mission(person, dx)
 assert m["floor"] == treatments.FLOOR > 0.0
 for res in m["treatments"].values():
  assert res["floor"] == treatments.FLOOR > 0.0


def test_mission_refuses_a_person_without_a_dbw():
 """A person with no DBW is DROPPED (never an invented person, Law 171)."""
 dx = treatments.resolve_diagnosis("icd10cm", "I00")
 m = treatments.run_treatment_mission({}, dx)
 assert m["refused"] is True
 assert m["refusal_code"] == treatments.R2_TREATMENT_NO_PERSON


def test_apply_treatment_refuses_an_unknown_key():
 """An unknown treatment key is REFUSED (never a silent no-op)."""
 s = _structures()[0]
 r = treatments.apply_treatment("nonsense", s)
 assert r["refused"] is True
 assert r["code"] == treatments.R2_TREATMENT_UNKNOWN_KEY


def test_treatments_import_the_existing_build():
 """The lane imports the existing ops (never reimplements them)."""
 s = {"rung": 3, "role": "the DNA helix", "digit": 9,
   "field_carried": 0.75, "coherence": 0.75}
 r = treatments.digit_splice(s)
 assert r["coherence_after"] == pytest.approx(
  splice({"key": "rung-3", "field_carried": 0.75, "digit": 9},
    r["healed_digit"])["coherence"], rel=1e-12)
 p = {"rung": 0, "role": "the carrier anchor", "digit": 2,
   "field_carried": 0.9, "coherence": 0.2}
 pr = treatments.protect(p)
 assert pr["coherence_after"] == pytest.approx(
  protect({"key": "rung-0", "field_carried": 0.9, "digit": 2})
  ["coherence"], rel=1e-12)
 assert COHERENCE_FLOOR > 0.0


# -- (i) the CLI -------------------------------------------------------------
def _cli():
 from phibed.cli import PhibedCLI
 td = tempfile.TemporaryDirectory()
 cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
     chain_dir=Path(td.name) / "sessions")
 return td, cli


def test_cli_treatments_dispatches_and_seals():
 """`phibed treatments` dispatches the full matrix + seals a receipt."""
 from phibed.cli import COMMANDS
 assert "treatments" in COMMANDS
 td, cli = _cli()
 try:
  result = cli.command(["treatments"])
 finally:
  td.cleanup()
 assert "error" not in result, result
 assert result["receipt"]["input_sha256"]
 rep = result["treatments"]
 assert rep["verdict"] == "[DECLARED]"
 assert rep["n_treatments"] == 5
 assert rep["n_diagnoses"] == 31
 assert rep["n_cells"] == 155
 assert rep["floor"] == treatments.FLOOR > 0.0


def test_cli_treatments_restricts_to_one_diagnosis_and_one_mode():
 """``--diagnosis`` / ``--treatment`` restrict the matrix."""
 td, cli = _cli()
 try:
  result = cli.command(["treatments", "--diagnosis", "icd10cm:I00",
        "--treatment", "protect"])
 finally:
  td.cleanup()
 assert "error" not in result, result
 rep = result["treatments"]
 assert rep["n_treatments"] == 1
 assert rep["n_diagnoses"] == 1
 assert rep["n_cells"] == 1
 assert rep["rows"][0]["diagnosis"] == "I00"


def test_cli_treatments_refuses_an_unknown_mode_and_code():
 """An unknown ``--treatment`` / an unknown diagnosis code is REFUSED."""
 for argv, code in ((["treatments", "--treatment", "nonsense"],
      "R2_TREATMENT_UNKNOWN_KEY_REFUSED"),
      (["treatments", "--diagnosis", "icd10cm:ZZZ.9"],
      treatments.R2_TREATMENT_UNKNOWN_CODE)):
  td, cli = _cli()
  try:
   result = cli.command(argv)
  finally:
   td.cleanup()
  assert result["treatments"] is None, argv
  refusal = result["refusal"]["report"]["refusal"]
  assert refusal["code"] == code, argv
  assert result["refusal"]["hash"]

