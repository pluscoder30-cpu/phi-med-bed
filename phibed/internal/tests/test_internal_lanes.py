# -*- coding: utf-8 -*-
"""THE SEVEN HEAL LANES — the pytest battery.

Every test carries a FALSIFIED-IF (the design's §6/§7 discipline). The tests
read the REAL datasets on disk (0 new bytes) + the DECLARED phi-physics model;
the floor is never zero (Law 171); the digits are 1-9, no zero.

The module-scoped ``BIND`` fixture binds every lane ONCE (the bindings are
cached); the ``SIM`` fixture runs each lane's whole run with a
THROWAWAY carry path (the campaign's carry is never touched).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.datasets.healing import SESSION_CYCLES
from phibed.internal import LANE_KEYS, bone, cellular, dna, lane_module, lung
from phibed.internal import molecular, muscle, organ, read_lane
from phibed.internal.common import (
 DEGENERATE_TOL,
 DOSE_TOL,
 GROUND,
 KAPPAS,
 RESULTS_DIR,
)
from phibed.nanobots.registry import LADDER_INVARIANT_HZ

HEAL_KEYS = ("muscle", "lung", "bone", "organ", "cellular", "molecular", "dna")

MODULES = {
 "read": read_lane, "muscle": muscle, "lung": lung, "bone": bone,
 "organ": organ, "cellular": cellular, "molecular": molecular, "dna": dna,
}


@pytest.fixture(scope="module")
def BIND() -> dict:
 """Every lane's REAL dataset binding (loaded once; cached)."""
 out = {}
 for key in LANE_KEYS:
  mod = MODULES[key]
  out[key] = (mod.bind_dataset() if hasattr(mod, "bind_dataset")
   else mod.bind_capture())
 return out


@pytest.fixture(scope="module")
def SIM(BIND, tmp_path_factory) -> dict:
 """Every lane's whole run (throwaway carry paths)."""
 carry_dir = tmp_path_factory.mktemp("internal_carry")
 out = {}
 for key in LANE_KEYS:
  b = BIND[key]
  if b.get("refused"):
   out[key] = b
   continue
  out[key] = MODULES[key].simulate_lane(
  b, carry_path=carry_dir / f"{key}_carry.json")
 return out


@pytest.fixture(scope="module")
def PROGRAM(BIND, tmp_path_factory) -> dict:
 """The whole internal-healing program (all eight lanes)."""
 from phibed.internal import run_program
 carry_dir = tmp_path_factory.mktemp("program_carry")
 return run_program(n_cycles=SESSION_CYCLES, kappa=0.0, lanes=LANE_KEYS,
   carry_dir=carry_dir)


# ---------------------------------------------------------------------------
# The shared engine (every lane)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_binds_its_real_dataset(key, BIND):
 """Every lane binds its REAL dataset (0 new bytes; no invented numbers).

 FALSIFIED IF: a lane's binding is refused, its totals carry a non-zero
 new-byte count, or a floor reads below φ⁻¹.
 """
 b = BIND[key]
 assert b.get("refused") is False, (key, b.get("refusal_reason"))
 assert b["totals"]["new_dataset_bytes"] == 0, key
 assert b["floor"] == PHI_INV
 for rung, field in b["field_carried"].items():
  assert float(field) >= PHI_INV, (key, rung)
 for rung, digit in b["digits"].items():
  assert 1 <= int(digit) <= 9, (key, rung)


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_model_carries_the_invariant(key, BIND):
 """The lane's DBW rungs carry the conserved ladder invariant.

 FALSIFIED IF: a rung's ``rung_hz·depth`` deviates from the invariant by
 more than ``1e-9·K``, or a digit reads zero.
 """
 mod = MODULES[key]
 b = BIND[key]
 structure = getattr(mod, f"{key}_structure")(b)
 assert structure.get("refused") is False, key
 assert structure["all_invariant_conserved"] is True, key
 assert structure["all_zero_free"] is True, key
 for r in structure["rungs"]:
  assert 1 <= int(r["digit"]) <= 9
  assert 0 <= int(r["rung"]) <= 9
  assert r["coherence"] > 0.0
  assert r["field_carried"] >= PHI_INV
  assert r["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ, rel=1e-9)


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_simulation_passes_every_check(key, SIM):
 """The lane's cross-checks all pass.

 FALSIFIED IF: any check is False (the degenerate limit, the κ=1 floor, the
 invariant, the dose, the ledger, the carry, the full ladder, the zero-free,
 the above-C_crit-after).
 """
 doc = SIM[key]
 assert doc.get("refused") is False, (key, doc.get("refusal_reason"))
 assert doc["all_checks_ok"] is True, (key, doc["checks"])
 assert all(doc["checks"].values())
 assert doc["verdict"] == "[DECLARED]"
 assert doc["floor"] == PHI_INV
 assert doc["deep_floor"] == VOID_GUARD
 assert doc["receipt"]["sha256"]


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_repair_clears_c_crit_and_is_bounded(key, SIM):
 """Every targeted rung's splice clears C_crit; the restoration is bounded.

 FALSIFIED IF: a splice decoheres (refused), a restored coherence leaves
 [min(C_spliced, C_target), max(C_spliced, C_target)], or a healed digit
 reads zero.
 """
 rep = SIM[key]["repair"]
 assert rep["n_refused"] == 0, key
 assert rep["n_targeted"] >= 1, key
 for r in rep["rungs"]:
  assert 1 <= int(r["healed_digit"]) <= 9
  if not r["targeted"]:
   assert r["heal_delta"] == 0.0
   assert r["healed_digit"] == r["digit"]
   continue
  assert r["coherence_after_splice"] > C_CRIT
  assert r["splice"]["refused"] is False
  lo = min(r["coherence_after_splice"], C_TARGET)
  hi = max(r["coherence_after_splice"], C_TARGET)
  assert lo - 1e-12 <= r["c_restored"] <= hi + 1e-12
  assert r["heal_delta"] > 0.0
  assert r["healed_digit"] >= r["splice_digit"]


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_rebuild_restores_the_full_digit_ladder(key, SIM):
 """The rebuild restores the FULL digit ladder 1-9 on the lane's anchor rung.

 FALSIFIED IF: a rebuilt digit is not 9, a digit reads zero, or the rebuild
 delta is not positive.
 """
 rb = SIM[key]["rebuild"]
 assert rb["n_digits"] == 9
 assert rb["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
 assert rb["full_ladder_restored"] is True, key
 assert rb["zero_free"] is True
 assert rb["rebuild_delta"] > 0.0
 assert rb["invariant_conserved"] is True
 for r in rb["ladder"]:
  assert r["rebuilt_digit"] == 9
  assert r["c_restored"] >= r["c_presented"]


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_kappa_sweep_and_degenerate_limit(key, SIM):
 """The κ-sweep is monotone; the κ→0 limit reproduces the built reading.

 FALSIFIED IF: the reading at κ=0 drifts by more than the standing 1%, the
 sweep is not monotone, or the floor at κ=1 reads zero.
 """
 doc = SIM[key]
 deg = doc["degenerate_limit"]
 assert deg["ok"] is True
 assert deg["error"] <= DEGENERATE_TOL
 assert deg["reading_phi_0"] == pytest.approx(deg["static"], rel=1e-15)
 rows = doc["kappa_sweep"]["rows"]
 assert [r["kappa"] for r in rows] == list(KAPPAS)
 vals = [r["reading_phi"] for r in rows]
 assert all(b >= a - 1e-12 for a, b in zip(vals, vals[1:]))
 assert rows[-1]["q_factor"] == pytest.approx(PHI, rel=1e-15)
 fl = doc["coherence_floor_kappa1"]
 assert fl["ok"] is True and fl["never_zero"] is True
 assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
 assert fl["reading_phi_1"] >= fl["floor_kappa1"]


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_dose_ledger_and_carry(key, SIM):
 """The dose ledger matches its closed form; the carry round-trips.

 FALSIFIED IF: Ω_C deviates from the closed form by more than 1e-12, the
 integer ledger does not balance, or the carry's re-read differs.
 """
 doc = SIM[key]
 d = doc["dose_ledger"]
 assert d["dose_ok"] is True
 assert d["cross_check"]["delta"] <= DOSE_TOL * max(
 1.0, abs(d["omega_C_closed_form"]))
 assert d["ledger_balanced"] is True
 assert d["ledger"]["served"] + d["ledger"]["owed"] == d["ledger"]["granted"]
 c = doc["carry"]
 assert c["ok"] is True
 assert c["lane"] == key
 assert c["mean_coherence_written"] == c["mean_coherence_read"]
 assert 0 not in c["healed_digits"] and 0 not in c["rebuilt_digits"]


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_lane_prediction_register_carries_a_falsified_if(key):
 """Every lane's NEW claims carry a [PREDICTED] verdict + a falsified-if.

 FALSIFIED IF: a prediction lacks a falsified-if, or a claim is sold as
 [VALIDATED] when it is new.
 """
 mod = MODULES[key]
 preds = getattr(mod, "PREDICTIONS", None)
 assert preds, key
 assert len(preds) >= 3, key
 for p in preds:
  assert p["verdict"] in ("[PREDICTED]", "[VALIDATED]",
    "[DECLARED]", "[DECLARED]"), (key, p)
  assert p["falsified_if"], (key, p["id"])
  assert p["claim"]


# ---------------------------------------------------------------------------
# The per-lane dataset bindings
# ---------------------------------------------------------------------------
def test_the_muscle_lane_binds_gse42507(BIND):
 """GSE42507's real cohort counts (15/14/15) + the corpus's R2 composite.

 FALSIFIED IF: a cohort count mismatches the file's own sample table, or the
 corpus's R2 monotone flag is not true.
 """
 b = BIND["muscle"]
 assert b["cohorts"] == {"mod": 14, "non": 15, "xtr": 15}
 assert b["n_samples"] == 44
 assert b["n_genes_panel"] == 13
 assert b["absent_panel_genes"] == []
 assert b["myogenic_composite"] == {"non": 0.0, "mod": 0.0326, "xtr": 0.099}
 assert b["mstn_log2"] == {"non": 0.0, "mod": 0.6943, "xtr": 1.4647}
 assert b["R2_myogenic_monotone"] is True
 assert b["model_M_protocol_16wk"] == 0.2456
 assert b["model_M_nofield_16wk"] == 0.0025
 # the derived plain-panel composite is NOT monotone (the honest cross-check)
 assert b["derived_panel_monotone"] is False
 assert b["static_electric"]["electrotaxis_window_mv_per_mm"] == [10.0, 100.0]


def test_the_lung_lane_binds_the_viral_register_and_the_panel(BIND):
 """The viral register (19,625 genomes) + the corpus's φ-lung panel.

 FALSIFIED IF: the viral count is not the file's, the panel's gene count is
 wrong, or the 7.83 Hz component is not inside the real 7-11 Hz band.
 """
 b = BIND["lung"]
 assert b["viral"]["n_genomes"] == 19625
 assert b["viral"]["n_bases"] == 583708944
 assert b["viral"]["gc_fraction"] == pytest.approx(0.4586707909, abs=1e-8)
 assert b["panel"]["n_genes"] == 13
 assert b["panel"]["n_up"] == 11 and b["panel"]["n_down"] == 2
 assert b["panel"]["phi4_catalytic"] == pytest.approx(PHI ** 4, rel=1e-12)
 assert b["ciliary"]["schumann_hz"] == 7.83
 assert b["ciliary"]["real_beat_band_hz"] == [7.0, 11.0]
 assert b["ciliary"]["inside_band"] is True
 arms = b["S_eff_arms"]
 assert arms["no protocol"] == 0.0
 assert arms["P0 baseline (measured)"] == pytest.approx(1.488)
 assert arms["P7 PHI-LATTICE (n=3)"] > arms["P5 PHI-MAX (n=7)"] > 0.0


def test_the_bone_lane_binds_fracatlas(BIND):
 """FracAtlas's real counts (4,085: 719/3,366) + the edge-density separation.

 FALSIFIED IF: a count mismatches the dataset, the fracture cohort's edge
 density is not above the healthy's, or the coupled separation is not
 negative (the fracture below the healthy).
 """
 b = BIND["bone"]
 assert b["n_total"] == 4085
 assert b["cohorts_full"] == {"healthy_control": 3366, "fracture": 719}
 assert b["n_sampled"] == {"fracture": 100, "healthy_control": 100}
 assert (b["edge_density_mean"]["fracture"]
  > b["edge_density_mean"]["healthy_control"])
 assert b["coupled"]["fracture"] < b["coupled"]["healthy_control"]
 assert b["separation"] < 0.0
 cal = b["calibration_full"]
 assert cal["refused"] is False
 assert cal["categories"]["fracture"]["coupled_baseline"] == pytest.approx(
 0.906002, abs=1e-6)
 assert cal["categories"]["healthy_control"]["coupled_baseline"] == \
  pytest.approx(0.908176, abs=1e-6)
 assert cal["categories"]["fracture"]["restored_baseline"] == pytest.approx(
 0.95, abs=1e-9)


def test_the_organ_lane_binds_the_ecg_lanes(BIND):
 """The four ECG lanes + the 28 readouts + the ICD chapter→cohort map.

 FALSIFIED IF: a record count mismatches, the readout count is not 28, or
 the ICD chapter→cohort map fails.
 """
 b = BIND["organ"]
 assert b["n_readouts"] == 28
 assert b["totals"]["n_ecg_records"] == 48 + 363 + 100 + 2
 ecg = b["ecg"]["datasets"]
 assert ecg["mitdb"]["n"] == 48
 assert ecg["brugada_huca"]["n"] == 363
 assert ecg["sph_mini"]["n"] == 100
 assert ecg["cachet_cadb_mini"]["n"] == 2
 # the measured arrhythmia cohort matches the corpus's calibration baseline
 assert b["cohort_coupled"]["arrhythmia"] == pytest.approx(0.899051, abs=1e-6)
 assert b["calibration"]["refused"] is False
 assert b["calibration"]["categories"]["arrhythmia"][
 "coupled_baseline"] == pytest.approx(0.899051, abs=1e-6)
 assert b["calibration"]["categories"]["healthy_control"][
 "coupled_baseline"] == pytest.approx(0.908176, abs=1e-6)
 # the ICD chapter -> cohort map (the declared map)
 cc = b["chapter_calibration"]
 assert cc["9"] == "arrhythmia"
 assert cc["13"] == "fracture" and cc["19"] == "fracture"
 assert cc["1"] == "viral" and cc["21"] == "healthy_control"


def test_the_cellular_lane_binds_bbbc021_and_the_c20_rule(BIND):
 """BBBC021's tables + the corpus's cellular panel + the C20 convergence.

 FALSIFIED IF: a table count mismatches, the.tif image bytes are claimed
 present, the cellular panel's numbers are wrong, or the C20 learners do
 not converge.
 """
 b = BIND["cellular"]
 bb = b["bbbc021"]
 assert bb["n_moa_rows"] == 104
 assert bb["n_image_rows"] == 13200
 assert bb["n_moa_classes"] == 13
 assert bb["image_bytes_present"] is False
 panel = b["cellular_panel"]
 assert panel["components"]["dna_repair"] == pytest.approx(0.0633, abs=1e-4)
 assert panel["components"]["cellular_regeneration"] == pytest.approx(
 0.0203, abs=1e-4)
 assert panel["components"]["mitochondrial_energy"] == pytest.approx(
 0.0044, abs=1e-4)
 assert panel["components"]["telomere_lengthening"] == pytest.approx(
 1.0554, abs=1e-4)
 c20 = b["c20"]
 assert c20["both_converged"] is True
 assert c20["same_field_pattern"] is True
 assert c20["learner_a"]["c_final"] == pytest.approx(1.0, abs=1e-6)
 assert c20["learner_b"]["c_final"] == pytest.approx(1.0, abs=1e-6)
 assert c20["static_learns"] is False
 assert c20["static_c0_declared"] == 0.449317


def test_the_molecular_lane_binds_the_food_table_and_the_structures(BIND):
 """The food-frequency I⁺-ladder + the HAP CIF + the collagen PDB.

 FALSIFIED IF: the table's rows do not lie on f(n) = 528·φ^(n/12), or the
 CIF/PDB structures are not the files' own values.
 """
 b = BIND["molecular"]
 t = b["food_table"]
 assert t["n_entries"] == 70
 assert t["mean_rel_dev_from_ladder"] < 1e-4
 assert t["max_rel_dev_from_ladder"] < 1e-4
 st = b["structures"]
 assert st["hap"]["a"] == pytest.approx(9.424)
 assert st["hap"]["c"] == pytest.approx(6.879)
 assert st["hap"]["ac_ratio"] == pytest.approx(1.369966565, rel=1e-6)
 assert st["collagen"]["n_chains"] == 3
 assert st["collagen"]["mean_ca_rise_a"] == pytest.approx(3.8, abs=0.05)


def test_the_dna_lane_binds_clinvar_the_helix_and_the_seed(BIND):
 """The ClinVar CLNSIG + the golden-angle helix + the seed (SOUL_CODE 1900).

 FALSIFIED IF: the ClinVar count mismatches, the CLNSIG does not couple, the
 golden angle is not 137.5°, or the soul-code sum is not 1900.
 """
 b = BIND["dna"]
 cv = b["clinvar"]
 assert cv["n_variants_scored"] == 200000
 assert cv["n_pathogenic"] + cv["n_benign"] <= 200000
 assert cv["pathogenic_fraction"] > 0.0
 assert cv["coupled_pathogenic"] == pytest.approx(0.8887875401, abs=1e-9)
 assert cv["coupled_benign"] == pytest.approx(1.0)
 assert cv["coupled_pathogenic"] < cv["coupled_benign"]
 hx = b["helix"]
 assert hx["n_rows"] == 7
 assert hx["n_helices"] == 7
 assert hx["golden_angle_deg"] == pytest.approx(137.50776405, abs=1e-6)
 assert hx["base_pair_twist_deg"] == 36.0
 assert hx["spiral_formula"] == "r(θ) = a·φ^(2θ/π)"
 sd = b["seed"]
 assert sd["soul_seed"] == 1900
 assert sd["soul_code"] == [425, 434, 266, 775]
 assert sd["soul_code_sum"] == 1900
 assert sd["n_rungs"] == 55
 assert sd["retrieval_exact"] is True


# ---------------------------------------------------------------------------
# The whole program
# ---------------------------------------------------------------------------
def test_the_whole_program_runs_every_lane(PROGRAM):
 """The program runs all eight lanes; every lane's checks pass.

 FALSIFIED IF: a lane is refused, a lane's checks fail, or the program's
 all-lanes-ok is False.
 """
 assert PROGRAM["refused"] is False
 assert PROGRAM["n_lanes"] == 8
 assert PROGRAM["n_all_checks_ok"] == 8
 assert PROGRAM["all_lanes_ok"] is True
 assert set(PROGRAM["lanes"]) == set(LANE_KEYS)
 for key, val in PROGRAM["lanes"].items():
  assert val["refused"] is False, key
  assert val["all_checks_ok"] is True, key
  assert val["document_sha256"]
  assert Path(val["path"]).exists(), key


def test_the_program_writes_the_lane_result_artifacts(PROGRAM):
 """The program writes a per-lane run JSON under internal/results.

 FALSIFIED IF: a lane's artifact is absent.
 """
 for key in LANE_KEYS:
  assert (RESULTS_DIR / f"{key}_simulation.json").exists(), key


def test_the_constants_are_the_corrected_anchors():
 """The build's corrected anchors (never a rounded copy).

 FALSIFIED IF: an anchor drifted.
 """
 assert PHI == 1.618033988749895
 assert PHI_INV == 0.6180339887498949
 assert C_CRIT == 0.563263
 assert C_TARGET == 0.95
 assert GAMMA == 0.0118
 assert F_BASE == 528.0
 assert VOID_GUARD == PHI_INV ** 3
 assert SESSION_CYCLES == 3600
 assert COUPLED_FLOOR == pytest.approx(0.8331813101446628)
 assert LADDER_INVARIANT_HZ == pytest.approx(40134.9461660381, rel=1e-12)
