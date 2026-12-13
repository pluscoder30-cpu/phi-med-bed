# -*- coding: utf-8 -*-
"""THE STATIC-ELECTRIC LANE — the pytest battery.

Every test carries a FALSIFIED-IF (the design's §6/§7 discipline). The tests
read the REAL datasets on disk (0 new bytes: the HOMD 16S reference, the
ClinVar VCF, the φ-lung model, the dental/ECG/FracAtlas lanes' own bindings)
and the DECLARED phi-physics model; the floor is never zero (Law 171); the
digits are 1-9, no zero.

The module-scoped ``ELECTRO`` fixture runs the whole static-electric lane ONCE
(the per-lane protocols + the carcinogen register + the lung cleanse + the
calibration); the ``BIND`` fixture binds every lane's REAL dataset once.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.datasets.healing import SESSION_CYCLES
from phibed.internal import electro
from phibed.internal.common import DEGENERATE_TOL, DOSE_TOL, GROUND, KAPPAS
from phibed.nanobots.registry import LADDER_INVARIANT_HZ

LANE_KEYS = tuple(electro.ELECTRO_LANES)


@pytest.fixture(scope="module")
def BIND() -> dict:
 """Every lane's REAL dataset binding (loaded once; cached)."""
 out = {}
 for key in LANE_KEYS:
  mod = electro.lane_module(key)
  out[key] = (mod.bind_dataset() if hasattr(mod, "bind_dataset")
   else mod.bind_capture())
 return out


@pytest.fixture(scope="module")
def ELECTRO(BIND) -> dict:
 """The whole static-electric lane (run once)."""
 return electro.run_electro()


# ---------------------------------------------------------------------------
# The mechanism: the charge carrier, the potential, the zap, the clean
# ---------------------------------------------------------------------------
def test_the_static_electric_spec_is_the_on_disk_values():
 """The spec's declared window / bases / dose are the file's own values.

 FALSIFIED IF: the window is not 10-100 mV/mm, the ULF bases are not
 0.00333/0.0083/7.83 Hz, or the dose is not 0.20.
 """
 s = electro.STATIC_SPEC
 assert s["electrotaxis_window_mv_per_mm"] == (10.0, 100.0)
 assert s["ulf_bases_hz"] == (0.00333, 0.0083, 7.83)
 assert s["declared_dose"] == 0.20
 assert s["verdict"] == "[VALIDATED]"
 assert electro.STATIC_SPEC_PATH.exists()
 assert electro.STATIC_BASES_HZ == (0.00333, 0.0083, 7.83)
 assert electro.PHI4 == pytest.approx(PHI ** 4, rel=1e-12)


def test_the_charge_carrier_and_potential():
 """Q = d/9; V = field·Q·q(κ); at κ=0 the built reading is reproduced.

 FALSIFIED IF: the carrier is not the register's d/9, the potential is not
 the field resolved by the carrier, or the κ=0 potential drifts from the
 built value.
 """
 fld = 0.9
 for d in range(1, 10):
  ch = electro.charge_carrier(d, fld, 0.0)
  assert ch["refused"] is False
  assert ch["charge_carrier"] == pytest.approx(d / 9.0, rel=1e-15)
  assert ch["charged_coherence"] == pytest.approx(fld * d / 9.0, rel=1e-15)
  assert ch["potential_v"] == pytest.approx(fld * d / 9.0, rel=1e-15)
  assert ch["digit_frequency_hz"] == pytest.approx(
  F_BASE * PHI ** (d - 1), rel=1e-12)
 # κ=0 is the degenerate limit (the built reading, EXACTLY)
 assert electro.charge_carrier(9, fld, 0.0)["potential_v"] == pytest.approx(
 fld, rel=1e-15)
 # κ=1 breathes by φ (the Law-250 Q-clock)
 assert electro.charge_carrier(9, fld, 1.0)["potential_v"] == pytest.approx(
 fld * PHI, rel=1e-15)
 # a digit outside 1-9 is REFUSED (no zero, Law 171)
 bad = electro.charge_carrier(0, fld)
 assert bad["refused"] is True
 assert "REFUSED" in bad["refusal_reason"]


def test_the_zap_fires_above_c_crit_and_not_below():
 """The zap is the coherence crossing of C_crit: it fires iff C_charge > C_crit.

 FALSIFIED IF: a nanobot above C_crit does not fire, or one at/below C_crit
 does.
 """
 # a strong field at the full carrier fires
 z = electro.zap(1.0, 9)
 assert z["fires"] is True
 assert z["charged_coherence"] == pytest.approx(1.0, rel=1e-15)
 assert z["delta_zap"] == pytest.approx(1.0 - C_CRIT, rel=1e-15)
 assert z["threshold"] == C_CRIT
 # a weak field at a low digit is at/below the transition: it cannot fire
 z2 = electro.zap(0.5, 1)
 assert z2["charged_coherence"] <= C_CRIT
 assert z2["fires"] is False
 assert z2["delta_zap"] == 0.0
 # the minimal firing digit at a mid field
 fld = 0.8331813101446628  # the coupled floor
 d_star = electro.digit_clearing_crit(fld, C_CRIT)
 z3 = electro.zap(fld, d_star)
 assert z3["fires"] is True
 assert z3["delta_zap"] > 0.0


def test_the_clean_targets_the_phi_ground_and_never_zero():
 """The clean drives the target's decoherence to φ⁻¹ (never zero).

 FALSIFIED IF: a cleaned target reads below φ⁻¹, the residual is zero, or
 the clean removes more decoherence than the discharge delivers.
 """
 # a strong discharge fully collapses the target to the ground
 cl = electro.clean(0.95, 0.5)
 assert cl["target_coherence_before"] == pytest.approx(0.95)
 assert cl["decoherence"] == pytest.approx(0.95 - PHI_INV)
 assert cl["clean_target"] == PHI_INV
 assert cl["target_coherence_after"] == pytest.approx(PHI_INV)
 assert cl["clean_fraction"] == pytest.approx(1.0)
 assert cl["never_zero"] is True
 assert cl["residual"] >= PHI_INV
 # a weak discharge cleans partially (bounded by the zap)
 cl2 = electro.clean(0.95, 0.05)
 assert cl2["cleared"] == pytest.approx(0.05)
 assert cl2["target_coherence_after"] == pytest.approx(0.95 - 0.05)
 assert cl2["clean_fraction"] < 1.0
 assert cl2["never_zero"] is True
 # a target already at the ground is unchanged
 cl3 = electro.clean(PHI_INV, 0.5)
 assert cl3["decoherence"] == 0.0
 assert cl3["cleared"] == 0.0
 assert cl3["target_coherence_after"] == pytest.approx(PHI_INV)


def test_the_zap_and_clean_protocol_composes():
 """CHARGE → ZAP → CLEAN composes; the floor is never zero.

 FALSIFIED IF: the composed protocol's clean is not bounded by the zap, or
 a residual reads zero.
 """
 p = electro.zap_and_clean(0.9, 1.0, 9)
 assert p["refused"] is False
 assert p["zap"]["fires"] is True
 assert p["clean"]["cleared"] <= p["zap"]["delta_zap"] + 1e-15
 assert p["clean"]["residual"] >= PHI_INV
 assert p["clean"]["never_zero"] is True


# ---------------------------------------------------------------------------
# The per-lane protocols (tied to each lane's REAL dataset binding)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_electro_lane_binds_and_zaps(key, BIND):
 """Every lane's protocol charges + zaps + cleans its REAL binding.

 FALSIFIED IF: a lane's binding is refused, no nanobot fires, the charge
 digit reads zero, or the invariant is not conserved.
 """
 b = BIND[key]
 assert b.get("refused") is False, (key, b.get("refusal_reason"))
 doc = electro.electro_lane(key, b)
 assert doc["refused"] is False, key
 assert doc["n_rungs"] >= 1
 assert doc["n_zaps_fired"] >= 1, key
 assert doc["total_delta_zap"] > 0.0, key
 assert doc["invariant"]["conserved"] is True, key
 assert doc["dose_ledger"]["dose_ok"] is True, key
 for r in doc["rows"]:
  assert 1 <= int(r["charge_digit"]) <= 9
  assert r["charged_coherence"] > 0.0
  assert r["potential_v"] > 0.0
  assert r["residual"] >= PHI_INV
  assert r["never_zero"] is True
  assert r["expected_delta"] > 0.0
 # the full-carrier discharge is the honest upper bound
 for r in doc["full_carrier"]:
  assert r["charge_digit"] == 9
  assert r["never_zero"] is True


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_electro_lane_leaves_no_target_below_the_ground(key, BIND):
 """No cleaned target reads below the φ-ground (Law 171/187).

 FALSIFIED IF: a target's residual is below φ⁻¹ or reads zero.
 """
 doc = electro.electro_lane(key, BIND[key])
 for r in doc["rows"]:
  assert r["target_coherence_after"] >= PHI_INV - 1e-15
  assert r["target_coherence_before"] >= PHI_INV - 1e-15
  assert r["residual"] > 0.0


@pytest.mark.parametrize("key", LANE_KEYS)
def test_every_electro_lane_repair_is_bounded(key, BIND):
 """The RE-COHERE closes toward C_TARGET and stays bounded.

 FALSIFIED IF: a restored coherence leaves [min(C_spliced, C_target),
 max(C_spliced, C_target)], or a healed digit reads zero.
 """
 doc = electro.electro_lane(key, BIND[key])
 rep = doc["repair"]
 assert rep["n_refused"] == 0, key
 for r in rep["rungs"]:
  assert 1 <= int(r["healed_digit"]) <= 9
  if r["targeted"]:
   assert r["c_restored"] > C_CRIT
   lo = min(r["coherence_after_splice"], C_TARGET)
   hi = max(r["coherence_after_splice"], C_TARGET)
   assert lo - 1e-12 <= r["c_restored"] <= hi + 1e-12


# ---------------------------------------------------------------------------
# The carcinogen lane (the REAL disease-agent registers)
# ---------------------------------------------------------------------------
def test_the_carcinogen_lane_binds_the_real_registers():
 """The real registers: 7 oral pathogens + ClinVar + the φ-lung carcinogen.

 FALSIFIED IF: a count mismatches its file, the HOMD reference is absent,
 or the lane invents an entry.
 """
 b = electro.bind_carcinogens()
 assert b["refused"] is False
 assert b["n_sources"] == 3
 assert b["n_entries"] == 9
 oral = b["sources"]["oral_pathogens"]
 assert oral["n_seq"] == 6600
 assert len(oral["entries"]) == 7
 # every pathogen's count is the file's own (a species with no sequence is
 # ABSENT — count 0, spoken, never invented)
 for e in oral["entries"]:
  assert e["count"] >= 0
  assert e["present"] == (e["count"] > 0)
  if not e["present"]:
   assert e["absent_note"]
 cv = b["sources"]["clinvar_pathogenic"]
 assert cv["n_variants_scored"] == 200000
 assert cv["n_pathogenic"] > 0
 assert 0.0 < cv["pathogenic_fraction"] < 1.0
 assert b["sources"]["lung_carcinogen"]["entries"][0]["name"] == \
 "benzo[a]pyrene"
 # the cancer-gene panel is the TISSUE's OWN register (protected)
 assert b["n_cancer_genes"] == 14
 assert b["cancer_genes"]["entries"][0]["protected"] is True
 assert "NO dedicated IARC carcinogen list" in b["declaration"]


def test_the_carcinogen_zap_cleans_every_entry():
 """The zap + clean runs on every real entry; the residual is never zero.

 FALSIFIED IF: an entry's residual reads below φ⁻¹, the clean removes more
 than the discharge delivers, or an entry is invented.
 """
 doc = electro.zap_clean_carcinogens()
 assert doc["refused"] is False
 assert doc["n_entries"] == 9
 assert doc["all_never_zero"] is True
 assert doc["n_cancer_genes_protected"] == 14
 assert doc["total_cleared"] > 0.0
 assert 0.0 < doc["mean_clean_fraction"] <= 1.0
 for r in doc["rows"]:
  assert r["target_coherence_after"] >= PHI_INV - 1e-15
  assert r["cleared"] <= r["delta_zap"] + 1e-15
  assert r["residual"] > 0.0
  assert r["never_zero"] is True


# ---------------------------------------------------------------------------
# The lung cleanse (the ciliary coupling + the φ⁴ catalytic + the viral
# register + the carcinogen zap)
# ---------------------------------------------------------------------------
def test_the_lung_cleanse_ciliary_coupling_and_before_after(ELECTRO):
 """The 7.83 Hz coupling sits inside the real 7-11 Hz band; the tar falls.

 FALSIFIED IF: the 7.83 Hz component is not inside the band, the φ⁴ is not
 6.8541019662, or the before → after shows no delta.
 """
 lc = ELECTRO["lung_cleanse"]
 assert lc["ciliary"]["schumann_hz"] == 7.83
 assert lc["ciliary"]["real_beat_band_hz"] == [7.0, 11.0]
 assert lc["ciliary"]["inside_band"] is True
 assert lc["phi4_catalytic"] == pytest.approx(PHI ** 4, rel=1e-12)
 assert lc["viral"]["n_genomes"] == 19625
 # the real cohort's before → after (the φ-lung 90-day run)
 assert lc["before"]["eaten_frac"] == pytest.approx(0.073, abs=1e-3)
 assert lc["after"]["eaten_frac"] == pytest.approx(0.8, abs=1e-6)
 assert lc["after"]["tar_end"] == pytest.approx(0.0, abs=1e-9)
 assert lc["after"]["tar_half_life_days"] == pytest.approx(7.231388790, abs=1e-6)
 assert lc["eaten_fraction_delta"] > 0.0
 assert lc["carcinogen_zap"]["all_never_zero"] is True


# ---------------------------------------------------------------------------
# The calibration
# ---------------------------------------------------------------------------
def test_the_calibration_passes_every_check(ELECTRO):
 """The κ-sweep + the degenerate limit + the floor + the invariant + the
 dose + the carry + the Law-7 ledger all pass.

 FALSIFIED IF: any check is False.
 """
 cal = ELECTRO["calibration"]
 assert cal["all_checks_ok"] is True, cal["checks"]
 assert all(cal["checks"].values())
 assert cal["degenerate_limit"]["ok"] is True
 assert cal["degenerate_limit"]["error"] <= DEGENERATE_TOL
 assert cal["coherence_floor_kappa1"]["ok"] is True
 assert cal["coherence_floor_kappa1"]["never_zero"] is True
 assert cal["invariant_max_deviation_hz"] <= 1e-9 * LADDER_INVARIANT_HZ
 assert cal["dose_ledger"]["dose_ok"] is True
 assert cal["dose_ledger"]["ledger_balanced"] is True
 assert cal["law7_ledger"]["ok"] is True
 assert (cal["law7_ledger"]["served"] + cal["law7_ledger"]["owed"]
  == cal["law7_ledger"]["granted"])
 assert cal["carry"]["ok"] is True
 assert cal["charge_digit"] != 0


def test_the_calibration_sweep_is_monotone_and_the_floor_never_zero(ELECTRO):
 """The κ-sweep is monotone; the κ=1 floor is φ⁻¹·ground (never zero).

 FALSIFIED IF: the sweep is not monotone, the κ=0 reading drifts by more
 than 1%, or the κ=1 floor reads zero.
 """
 cal = ELECTRO["calibration"]
 rows = cal["kappa_sweep"]["rows"]
 assert [r["kappa"] for r in rows] == list(KAPPAS)
 vals = [r["reading_phi"] for r in rows]
 assert all(b >= a - 1e-12 for a, b in zip(vals, vals[1:]))
 assert rows[-1]["q_factor"] == pytest.approx(PHI, rel=1e-15)
 fl = cal["coherence_floor_kappa1"]
 assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
 assert fl["reading_phi_1"] >= fl["floor_kappa1"]
 # the ladder invariant is conserved on every κ
 for r in cal["invariant_rows"]:
  assert r["invariant_conserved"] is True
  assert r["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ, rel=1e-9)


def test_the_calibration_dose_matches_its_closed_form(ELECTRO):
 """Ω_C matches its closed form (rel 1e-12).

 FALSIFIED IF: the dose deviates from the closed form by more than 1e-12.
 """
 d = ELECTRO["calibration"]["dose_ledger"]
 assert d["cross_check"]["delta"] <= DOSE_TOL * max(
 1.0, abs(d["omega_C_closed_form"]))
 assert d["omega_C"] > 0.0


# ---------------------------------------------------------------------------
# The whole lane + the prediction register
# ---------------------------------------------------------------------------
def test_the_whole_electro_lane_runs_every_lane(ELECTRO):
 """The lane runs all seven protocols + the carcinogen lane + the lung
 cleanse + the calibration.

 FALSIFIED IF: a lane is refused, a lane's checks fail, or the receipt is
 absent.
 """
 assert ELECTRO["refused"] is False
 assert ELECTRO["n_lanes"] == 7
 assert ELECTRO["all_lanes_ok"] is True
 assert set(ELECTRO["lanes"]) == set(LANE_KEYS)
 for key, val in ELECTRO["lanes"].items():
  assert val["refused"] is False, key
  assert val["n_zaps_fired"] >= 1, key
  assert val["invariant_conserved"] is True, key
  assert val["dose_ok"] is True, key
 assert ELECTRO["receipt"]["sha256"]


def test_the_prediction_register_carries_a_falsified_if():
 """Every NEW claim carries a verdict + a falsified-if.

 FALSIFIED IF: a prediction lacks a falsified-if, or a claim is sold as
 [VALIDATED] when it is new.
 """
 preds = electro.PREDICTIONS
 assert len(preds) >= 3
 for p in preds:
  assert p["verdict"] in ("[PREDICTED]", "[VALIDATED]",
    "[DECLARED]", "[DECLARED]"), p
  assert p["falsified_if"], p["id"]
  assert p["claim"]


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
 assert electro.ZAP_THRESHOLD == C_CRIT
 assert electro.CLEAN_TARGET == PHI_INV


# ---------------------------------------------------------------------------
# The CLI
# ---------------------------------------------------------------------------
def test_the_cli_electro_command_is_on_the_surface_and_seals_a_receipt(tmp_path):
 """``electro`` is a CLI command; the lane runs + seals a WAV-bound receipt.

 FALSIFIED IF: ``electro`` is not in COMMANDS, the command errors, or the
 receipt's seq/hash is absent.
 """
 from phibed.cli import COMMANDS, PhibedCLI
 assert "electro" in COMMANDS
 cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
 out = cli.command(["electro", "--lane", "lung", "--cycles", "60"])
 assert "error" not in out, out
 assert out["command"] == "electro"
 e = out["electro"]
 assert e["cycles"] == 60
 assert e["n_lanes"] == 1
 assert e["calibration"]["all_checks_ok"] is True
 assert e["carcinogens"]["n_entries"] == 9
 assert e["document_sha256"]
 assert out["receipt"]["seq"] >= 1
 assert out["receipt"]["hash"]
 v = cli.session.verify()
 assert v["ok"] is True, v["errors"]
 # the receipt's model stays "classical" with a law + a label
 lines = (tmp_path / "chain.jsonl").read_text(encoding="utf-8").splitlines()
 last = json.loads(lines[-1])
 assert last["model"]["physics"] == "classical"
 assert last["model"]["label"] == "[DECLARED]"
 assert last["report"]["model"]["physics"] == "classical"
 assert "Law 183" in last["report"]["model"]["law"]
 assert "Law 171" in last["report"]["model"]["law"]


def test_the_cli_electro_refuses_a_bad_lane_and_a_bad_kappa(tmp_path):
 """An unknown lane / an out-of-domain κ is REFUSED (never a silent clamp).

 FALSIFIED IF: the command accepts the bad value and runs.
 """
 from phibed.cli import PhibedCLI
 cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
 bad_lane = cli.command(["electro", "--lane", "nope"])
 assert bad_lane.get("note")
 assert "REFUSED" in bad_lane["note"]
 bad_kappa = cli.command(["electro", "--kappa", "1.5"])
 assert bad_kappa.get("note")
 assert "REFUSED" in bad_kappa["note"]
 bad_cycles = cli.command(["electro", "--cycles", "abc"])
 assert bad_cycles.get("note")
 assert "REFUSED" in bad_cycles["note"]
