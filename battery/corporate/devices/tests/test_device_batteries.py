# -*- coding: utf-8 -*-
"""The PER-DEVICE corporate batteries (Phase 6): the proving tests.

The phase-6 contract (PERSON_FIELD_PLAN.md §1 Phase 6; PERSON_FIELD_SPEC.md §5):

  (a) every one of the 21 NEW devices has its own battery module — the device's
      IEC/ISO standards -> the φ-physics equivalents -> the assertions;
  (b) every battery row carries the device · the standard · the φ-physics
      equivalent · the assertion · the verdict — no silent pass;
  (c) every device's battery PASSES against the build's OWN artifacts (the
      readouts' metrics, the field view, the comb, the register, the D-cap,
      the ears);
  (d) the constants are exact (φ, C_crit, D_cap, F_base, the ladder 528·φⁿ);
  (e) the runner runs all 21 + reports the parity (every device green);
  (f) the parity closes — the full catalog (the 76 items + the 21 devices) is
      met (the parity wrapper runs the device batteries + checks the docs).

EVERY assertion runs against the build's own computed parts (the readouts'
rung lanes, the C(t) model, the comb, the register, the ears, the manifest's
declared duty); the FIELD-CARRIED readings are the DECLARED LiveEarModel
stand-ins.  The device conversion is [PREDICTED], never sold as validated.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, D_CAP, F_BASE, PHI, PHI_INV
from battery.corporate.devices import (
    DEVICE_BATTERIES, DEVICE_KEYS, DEVICE_MODULES, run_device_battery,
)
from battery.corporate.devices import _device_battery

#: The 21 NEW devices (the spec §3 table's "new" rows — the same set the
#: readouts' test suite uses).
NEW_DEVICES = {
    "xray", "ophthalmoscope", "otoscope",
    "ekg", "defibrillator", "heart_lung", "iabp",
    "anesthesia", "oxygen_concentrator", "nebulizer", "suction", "abg",
    "blood_glucose", "glucose_meter", "thermometer", "patient_warmer",
    "distillation", "infusion_pump", "electrosurgical", "stethoscope",
    "pulse_oximeter",
}


# -- the registry ------------------------------------------------------------
def test_the_21_new_devices_have_battery_modules():
    """Every one of the 21 NEW devices has its own battery module."""
    assert len(DEVICE_MODULES) == 21
    assert set(DEVICE_KEYS) == NEW_DEVICES
    assert len(DEVICE_BATTERIES) == 21
    for key, module in DEVICE_BATTERIES:
        assert module.KEY == key
        assert module.SPEC["key"] == key
        assert module.SPEC["standards"], key
        assert module.SPEC["spoken_drop"], key
        assert module.SPEC["wave_mode_substitute"], key


def test_the_constants_are_exact():
    """The battery's constants are the corrected anchors (no drift)."""
    assert PHI == 1.618033988749895
    assert PHI_INV == 0.6180339887498949
    assert C_CRIT == 0.563263
    # D_CAP is 1 - C_crit; the float is 0.43673700000000004 (the anchor is
    # exact to 1e-12 — the manifest's declared D_cap is the same value).
    assert D_CAP == pytest.approx(0.436737, abs=1e-12)
    assert F_BASE == 528.0
    # the engine re-exports the SAME anchors (no second source of truth)
    assert _device_battery.PHI == PHI
    assert _device_battery.C_CRIT == C_CRIT
    assert _device_battery.D_CAP == D_CAP
    assert _device_battery.F_BASE == F_BASE
    # the ladder invariant is conserved at every rung
    for n in range(10):
        assert F_BASE * PHI ** n * PHI ** (9 - n) == pytest.approx(
            F_BASE * PHI ** 9, rel=1e-12)


# -- the batteries -----------------------------------------------------------
@pytest.mark.parametrize("key", DEVICE_KEYS)
def test_every_device_battery_passes(key):
    """Every device's battery PASSES against the build's own artifacts."""
    module = dict(DEVICE_BATTERIES)[key]
    data = module.run()
    assert data["pass"] is True, key
    assert data["outputs"]["n_pass_rows"] == data["outputs"]["n_rows"], key
    assert (data["outputs"]["n_pass_check_assertions"]
            == data["outputs"]["n_check_assertions"]), key
    assert data["outputs"]["n_rows"] >= 2, key


@pytest.mark.parametrize("key", DEVICE_KEYS)
def test_every_row_carries_the_five_fields(key):
    """Every row: the device · the standard · the φ-physics equivalent · the
    assertion · the verdict — and no row is a FAIL (no silent pass)."""
    data = dict(DEVICE_BATTERIES)[key].run()
    for row in data["rows"]:
        assert set(row) >= {"device", "standard", "phi_equivalent",
                            "assertion", "verdict"}, (key, row)
        assert row["device"], (key, row)
        assert row["standard"], (key, row)
        assert row["phi_equivalent"], (key, row)
        assert row["assertion"]["names"], (key, row)
        assert row["verdict"] in ("PASS", "FAIL"), (key, row)
        assert row["verdict"] == "PASS", (key, row["standard"])
        assert row["assertion"]["n_pass"] == row["assertion"]["n"], (key, row)


@pytest.mark.parametrize("key", DEVICE_KEYS)
def test_every_row_carries_the_floor_and_the_coherence_budget(key):
    """Every row's assertions include the rung's coherence budget + the
    never-zero floor (the field's honesty invariants)."""
    data = dict(DEVICE_BATTERIES)[key].run()
    for row in data["rows"]:
        names = row["assertion"]["names"]
        assert any("coherence_budget" in n for n in names), (key, row)
        assert any("floor_never_zero" in n for n in names), (key, row)
        assert any("declaration" in n for n in names), (key, row)
        assert any(n.endswith("_declaration") for n in names), (key, row)


@pytest.mark.parametrize("key", DEVICE_KEYS)
def test_the_device_declaration_is_predicted_and_names_its_standards(key):
    """The device conversion is [PREDICTED] + the declaration names every
    DEVICE standard + every rung (the honesty invariant).  The cross-cutting
    families are the shared corporate rows (their own verdicts + criteria)."""
    data = dict(DEVICE_BATTERIES)[key].run()
    decl = data["outputs"]["declaration"]
    assert "[PREDICTED]" in decl, key
    for standard in data["outputs"]["device_standards"]:
        assert standard in decl, (key, standard)
    for n in data["outputs"]["rungs"]:
        assert f"rung {n}" in decl, (key, n)


@pytest.mark.parametrize("key", DEVICE_KEYS)
def test_every_device_carries_the_six_cross_cutting_families(key):
    """The audit's D fix: every device's battery carries the six shared
    cross-cutting families (EMC / home use / risk / software / QMS / 510(k))."""
    from battery.corporate.devices import CROSS_CUTTING_STANDARDS
    data = dict(DEVICE_BATTERIES)[key].run()
    assert data["outputs"]["cross_cutting_standards"] == list(
        CROSS_CUTTING_STANDARDS), key
    assert data["outputs"]["n_cross_cutting_rows"] == 6, key
    cross = [r for r in data["rows"] if r["family"] == "cross_cutting"]
    assert len(cross) == 6, key
    assert {r["standard"] for r in cross} == set(CROSS_CUTTING_STANDARDS), key
    assert all(r["verdict"] == "PASS" for r in cross), key
    # the families are never silently [PREDICTED]
    assert all(r["verdict_code"] in ("[VERIFIED]", "[DECLARED]")
               for r in cross), key


@pytest.mark.parametrize("key", DEVICE_KEYS)
def test_every_row_carries_a_verdict_code_and_the_criteria_carry_sources(key):
    """The verdict discipline: every row carries [VERIFIED]/[PREDICTED]/
    [DECLARED]; every performance criterion carries its standard + number +
    source (never a placeholder)."""
    from battery.corporate.devices import _device_battery
    data = dict(DEVICE_BATTERIES)[key].run()
    for row in data["rows"]:
        assert row["verdict_code"] in _device_battery.VERDICT_CODES, (key, row)
    criteria = data["outputs"]["performance_criteria"]
    assert criteria, key
    for c in criteria:
        assert c["standard"], (key, c)
        assert c["criterion"], (key, c)
        assert c["source"], (key, c)
        assert c["verdict"] == "[DECLARED]", (key, c)
    # the three codes are all present across the battery (the audit's finding)
    counts = data["outputs"]["verdict_code_counts"]
    assert counts["[VERIFIED]"] > 0, key
    assert counts["[DECLARED]"] > 0, key


def test_the_device_specific_performance_criteria_are_carried():
    """The REAL numeric criteria per device family (the hospital's own numbers,
    verbatim from the standards)."""
    from battery.corporate.devices import DEVICE_BATTERIES
    wanted = {
        "ekg": ("IEC 60601-2-34", "±4 mmHg"),
        "pulse_oximeter": ("ISO 80601-2-61", "ARMS"),
        "blood_glucose": ("ISO 15197", "±15"),
        "glucose_meter": ("ISO 15197", "±15"),
        "thermometer": ("ISO 80601-2-56", "±0.3"),
        "defibrillator": ("IEC 60601-2-4", "±15 %"),
        "infusion_pump": ("IEC 60601-2-24", "±5"),
    }
    for key, (standard, needle) in wanted.items():
        data = dict(DEVICE_BATTERIES)[key].run()
        hit = [c for c in data["outputs"]["performance_criteria"]
               if c["standard"].startswith(standard)]
        assert hit, (key, standard)
        assert any(needle in c["criterion"] for c in hit), (key, needle, hit)
    # the ECG heart-rate accuracy (AAMI EC13 / IEC 60601-2-27)
    ekg = dict(DEVICE_BATTERIES)["ekg"].run()
    hr = [c for c in ekg["outputs"]["performance_criteria"]
          if "heart-rate accuracy" in c["criterion"]]
    assert hr and "±5 bpm" in hr[0]["criterion"], hr
    # the NIBP criterion on the ekg module
    nibp = [c for c in ekg["outputs"]["performance_criteria"]
            if c["standard"].startswith("ISO 81060-2")]
    assert nibp and "≤ 5 mmHg" in nibp[0]["criterion"], nibp



def test_the_floor_is_never_zero_across_every_device():
    """No rung lane's floor is zero anywhere in the device batteries."""
    for key in DEVICE_KEYS:
        data = dict(DEVICE_BATTERIES)[key].run()
        for row in data["rows"]:
            for a in row["assertions"]:
                if a["name"].endswith("_floor_never_zero"):
                    assert a["pass"] is True, (key, a)
                    assert all(v > 0.0 for v in a["actual"].values()), (key, a)


def test_the_engines_checks_are_all_registered():
    """Every check the device specs name is registered in the engine."""
    named = set()
    for _, module in DEVICE_BATTERIES:
        for row in module.SPEC["standards"]:
            named.update(row["checks"])
    assert named <= set(_device_battery.CHECKS), named - set(
        _device_battery.CHECKS)


def test_the_empty_lane_and_empty_rung_holes_are_closed():
    """The exact_ladder + declaration checks FAIL on an empty lane / empty
    rungs (no silent pass on an empty lane, as floor_never_zero already
    requires)."""
    readout = {"readout": {"rung_lane": []}, "rungs": [],
               "declaration": "[PREDICTED]"}
    spec = {"standards": [{"standard": "IEC 60601-1"}]}
    ladder = _device_battery.CHECKS["exact_ladder"]("x", readout, spec)
    assert ladder["pass"] is False, ladder
    decl = _device_battery.CHECKS["declaration"]("x", readout, spec)
    assert decl["pass"] is False, decl


# -- the runner + the parity closure ----------------------------------------
def test_the_runner_reports_every_device_green(tmp_path):
    """The runner runs all 21 batteries + reports the parity (every green)."""
    from battery.corporate.devices.run_device_batteries import main
    summary = main()
    assert summary["pass"] is True
    assert summary["outputs"]["n_devices"] == 21
    assert summary["outputs"]["n_pass_devices"] == 21
    assert summary["outputs"]["n_pass_rows"] == summary["outputs"]["n_rows"]
    assert (summary["outputs"]["n_pass_check_assertions"]
            == summary["outputs"]["n_check_assertions"])
    # the result JSONs land under battery/results/
    results_dir = Path(__file__).resolve().parents[3] / "results"
    assert (results_dir / "device_batteries_summary.json").exists()
    assert (results_dir / "device_battery_xray.json").exists()
    assert (results_dir / "device_battery_pulse_oximeter.json").exists()


def test_the_parity_closes_the_full_catalog():
    """The parity wrapper: the 21 device batteries + the docs' closure (the
    full catalog — the 76 items + the 21 devices — is met)."""
    from battery.corporate_parity.device_batteries_parity import (
        run_device_batteries_parity,
    )
    data = run_device_batteries_parity()
    assert data["pass"] is True, data.get("findings")
    assert data["outputs"]["n_devices"] == 21
    assert data["outputs"]["n_pass_devices"] == 21
    assert data["outputs"]["catalog_items"] == 97
    assert data["outputs"]["catalog_met"] == 97
