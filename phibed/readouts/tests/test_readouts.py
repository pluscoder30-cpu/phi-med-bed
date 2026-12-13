# phibed/readouts/tests/test_readouts.py
# -*- coding: utf-8 -*-
"""The device readouts (Phase 5): the FULL device list + the rung lane.

The proving tests (the phase-5 contract):

 (a) the full device list: the 7 existing readouts + the 21 new device
  readouts, each carrying the readouts.py pattern (device / standards /
  function / phi_equivalent / readout / metrics / meets) + the
  declaration (the rung's coherence + the standard + the verdict);
 (b) the rung lane: the exact ladder ``528·φⁿ`` + the depth ``φ^(9−n)`` +
  the COMPENDIUM_LADDER's role + the FIELD-CARRIED coherence (a DECLARED
  reading) + the never-zero floor (Law 171);
 (c) the declaration: the rung's coherence + the standard + the verdict;
 (d) the CLI dispatches every readout + seals a WAV-bound receipt;
 (e) the honesty: no readout invents a reading; the absent channels are
  spoken (a DROPPED ear never carries a reading); the floor is never
  zero; the device conversion is [PREDICTED], never sold as validated.

EVERY fixture is the built chain's own computed parts (the comb / the
register / the telemetry ear / the acoustic field / the wave ear / the
LiveEarModel); the FIELD-CARRIED readings are the LIVE readings (a
deterministic function of the wave-ear readback, 
reading). The VoxelGrid's 2000-step FDTD is NOT re-run by the new readouts
(the field view is the MRI/CT/industrial readouts' lane); the new readouts
frame the fast lanes (the rung / the comb / the register / the ears).
"""
from __future__ import annotations

import functools
import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, F_BASE, PHI, PHI_INV
from phibed.cli import COMMANDS, PhibedCLI
from phibed.readouts import READOUTS, _rung_lane
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import COHERENCE_FLOOR, ladder_depth, ladder_rung_hz

#: The 21 new device readouts (the spec §3 table's "new" rows).
NEW_DEVICES = (
    # the imaging
    "xray", "ophthalmoscope", "otoscope",
    # the cardiac
    "ekg", "defibrillator", "heart_lung", "iabp",
    # the respiratory
    "anesthesia", "oxygen_concentrator", "nebulizer", "suction", "abg",
    # the metabolic / thermal
    "blood_glucose", "glucose_meter", "thermometer", "patient_warmer",
    "distillation",
    # the infusion / surgical
    "infusion_pump", "electrosurgical", "stethoscope",
    # the life support
    "pulse_oximeter",
)

#: The 7 existing readouts (the Phase-1..4 build).
EXISTING_DEVICES = ("mri", "ct", "pet", "us", "monitor", "life_support",
                    "industrial")

#: The rung(s) each new device answers (the spec §3 table).
DEVICE_RUNGS = {
    "xray": (6, 7, 8),
    "ophthalmoscope": (7,),
    "otoscope": (1, 2),
    "ekg": (5,),
    "defibrillator": (5,),
    "heart_lung": (5,),
    "iabp": (5,),
    "anesthesia": (7, 8),
    "oxygen_concentrator": (5, 6),
    "nebulizer": (1, 2),
    "suction": (1,),
    "abg": (5,),
    "blood_glucose": (1,),
    "glucose_meter": (1,),
    "thermometer": (1,),
    "patient_warmer": (1,),
    "distillation": (0,),
    "infusion_pump": (5,),
    "electrosurgical": (6, 7),
    "stethoscope": (1, 2),
    "pulse_oximeter": (6, 7),
}


# -- the full device list ----------------------------------------------------
def test_full_device_list_is_the_cli_surface():
    """The 7 existing + the 21 new readouts are the CLI's device surface."""
    assert set(EXISTING_DEVICES) <= set(READOUTS)
    assert set(NEW_DEVICES) <= set(READOUTS)
    assert set(READOUTS) <= set(COMMANDS)
    assert len(READOUTS) == len(EXISTING_DEVICES) + len(NEW_DEVICES) == 28


@functools.lru_cache(maxsize=None)
def _all_readouts() -> dict:
    """The full readout set, computed ONCE (the MRI/CT/industrial readouts run
 the 2000-step FDTD; the suite never re-runs them for a second assert)."""
    return {key: fn() for key, fn in READOUTS.items()}


def test_every_readout_carries_the_pattern():
    """Every readout carries the readouts.py pattern + the declaration; no
 computed channel reads an exact zero (Law 171)."""
    for key, r in _all_readouts().items():
        assert set(r) >= {"device", "standards", "function", "phi_equivalent",
                            "readout", "metrics", "meets"}, key
        assert r["device"], key
        assert r["function"], key
        assert r["meets"], key
        assert r["standards"], key
        assert isinstance(r["phi_equivalent"], dict) and r["phi_equivalent"], key
        assert isinstance(r["readout"], dict) and r["readout"], key
        assert isinstance(r["metrics"], dict) and r["metrics"], key
        # no readout's computed channel reads an exact zero (Law 171)
        for lane in r.get("readout", {}).get("rung_lane", []):
            assert lane["coherence"] > 0.0, key
            assert lane["floor"] > 0.0, key
        ct = r.get("readout", {}).get("C_model") or r.get("readout", {}).get(
            "ct_model")
        if ct is not None:
            assert ct["c_min"] > 0.0, key


# -- the rung lane -----------------------------------------------------------
def test_rung_lane_is_the_exact_ladder():
    """The rung lane is the exact ``528·φⁿ`` + the depth ``φ^(9−n)`` + the
 COMPENDIUM_LADDER's role (Law 2394/2395)."""
    for n in range(10):
        lane = _rung_lane(n)
        assert lane["rung"] == n
        assert lane["rung_hz"] == pytest.approx(ladder_rung_hz(n), rel=1e-15)
        assert lane["depth"] == pytest.approx(ladder_depth(n), rel=1e-15)
        assert lane["role"] == COMPENDIUM_LADDER[n]["role"]
        assert lane["rung_hz"] == pytest.approx(F_BASE * PHI ** n, rel=1e-15)
        assert lane["depth"] == pytest.approx(PHI ** (9 - n), rel=1e-15)


def test_rung_lane_carries_the_coherence_and_the_never_zero_floor():
    """The rung lane's coherence is the FIELD-CARRIED reading (> C_crit) and
 the floor is never zero (Law 171)."""
    for n in range(10):
        lane = _rung_lane(n)
        assert lane["coherence"] > C_CRIT
        assert lane["floor"] == COHERENCE_FLOOR
        assert lane["floor"] > 0.0
        assert "LiveEarModel" in lane["stand_in"]


def test_rung_lane_refuses_an_out_of_range_rung():
    """A rung outside the COMPENDIUM_LADDER's 10 body rungs is REFUSED — never
 a wrapped/negative index (Law 171)."""
    for bad in (-4, -1, 10, 99):
        with pytest.raises(ValueError, match="rung"):
            _rung_lane(bad)


def test_rung_lane_freq_depth_invariant_is_conserved():
    """The rung lane's ``freq·depth = 528·φ⁹ = 40,134.946166`` (the invariant)."""
    for n in range(10):
        lane = _rung_lane(n)
        assert lane["rung_hz"] * lane["depth"] == pytest.approx(
            F_BASE * PHI ** 9, rel=1e-12)


# -- the new devices ---------------------------------------------------------
@pytest.mark.parametrize("key", NEW_DEVICES)
def test_new_device_carries_its_rung_and_declaration(key):
    """Each new device carries its rung lane + the declaration (the rung's
 coherence + the standard + the verdict)."""
    r = READOUTS[key]()
    assert r["rungs"] == list(DEVICE_RUNGS[key]), key
    # the rung lane(s) are carried in the readout
    lanes = r["readout"]["rung_lane"]
    assert [lane["rung"] for lane in lanes] == list(DEVICE_RUNGS[key]), key
    for lane in lanes:
        assert lane["coherence"] > C_CRIT
        assert lane["floor"] == COHERENCE_FLOOR
    # the declaration carries the rung + the coherence + the standard + verdict
    decl = r["declaration"]
    assert "verdict" in decl.lower(), key
    assert "LiveEarModel" in decl, key
    for std in r["standards"]:
        assert std in decl, (key, std)
    for n in DEVICE_RUNGS[key]:
        assert f"rung {n}" in decl or f"rung(s) {n}" in decl, (key, n)
    assert "[PREDICTED]" in decl, key


@pytest.mark.parametrize("key", NEW_DEVICES)
def test_new_device_reads_its_function_back(key):
    """Each new device's readout carries the real computed channel (never an
 empty register / a labeled-but-unread quantity)."""
    r = READOUTS[key]()
    readout = r["readout"]
    # every new device carries the rung lane + at least one field channel
    assert readout["rung_lane"], key
    channels = [k for k in ("comb_ladder", "register", "telemetry", "acoustic",
                            "wave_ear", "ct_model", "floor_drone", "xrf_lane",
                            "dcap_ceiling")
                if k in readout]
    assert channels, key
    # the carried channel is computed, not empty
    for ch in channels:
        assert readout[ch], (key, ch)


# -- the device groups -------------------------------------------------------
def test_the_imaging_devices():
    """The X-ray (the XRF lane, rungs 6-8) + the Ophthalmoscope (rung 7) +
 the Otoscope (rungs 1-2)."""
    xray = READOUTS["xray"]()
    assert "X-ray" in xray["device"]
    assert "XRF" in xray["phi_equivalent"]["xrf_lane"]
    assert xray["rungs"] == [6, 7, 8]
    assert "xrf_lane" in xray["readout"]
    assert xray["readout"]["xrf_lane"]["status"] in ("LIVE", "DROPPED")
    # the DROPPED xrf ear never carries a reading (the absent is spoken)
    if xray["readout"]["xrf_lane"]["status"] == "DROPPED":
        assert xray["readout"]["xrf_lane"]["reading"] is None

    oph = READOUTS["ophthalmoscope"]()
    assert oph["rungs"] == [7]
    assert "Photon energy" in oph["readout"]["rung_lane"][0]["role"]

    oto = READOUTS["otoscope"]()
    assert oto["rungs"] == [1, 2]
    assert "acoustic" in oto["readout"]


def test_the_cardiac_devices():
    """The EKG/ECG + the Defibrillator + the Heart-lung machine + the IABP
 (the rung-5 heart rhythm + the C(t) cardiac coherence)."""
    for key in ("ekg", "defibrillator", "heart_lung", "iabp"):
        r = READOUTS[key]()
        assert r["rungs"] == [5], key
        assert r["readout"]["rung_lane"][0]["rung"] == 5, key
        assert "heart rhythm" in r["readout"]["rung_lane"][0]["role"], key
        assert r["readout"]["ct_model"]["c_min"] > C_CRIT, key
    # the EKG carries the telemetry ear (the C(t)-proxy)
    assert "telemetry" in READOUTS["ekg"]()["readout"]


def test_the_respiratory_devices():
    """The Anesthesia machine (rungs 7-8) + the Oxygen concentrator (5-6) +
 the Nebulizer (1-2) + the Suction pump (1) + the ABG (5)."""
    assert READOUTS["anesthesia"]()["rungs"] == [7, 8]
    assert READOUTS["oxygen_concentrator"]()["rungs"] == [5, 6]
    assert READOUTS["nebulizer"]()["rungs"] == [1, 2]
    assert READOUTS["suction"]()["rungs"] == [1]
    assert READOUTS["abg"]()["rungs"] == [5]
    # the ABG carries the register (the blood-gas/metabolic coherence)
    assert "register" in READOUTS["abg"]()["readout"]


def test_the_metabolic_thermal_devices():
    """The Blood glucose + the Glucose meter + the Thermometer + the Patient
 warmer (rung 1) + the Distillation machine (rung 0, the water coherence)."""
    for key in ("blood_glucose", "glucose_meter", "thermometer",
                "patient_warmer"):
        assert READOUTS[key]()["rungs"] == [1], key
    assert READOUTS["distillation"]()["rungs"] == [0]
    # the distillation machine carries the 54-deck rung-0 floor drone (the
    # water anchor; NOT the body ladder's rung 0 = 528 Hz)
    assert "floor_drone" in READOUTS["distillation"]()["readout"]
    assert "floor_drone" in READOUTS["patient_warmer"]()["readout"]


def test_the_infusion_surgical_devices():
    """The Infusion pump (rung 5) + the Electrosurgical unit (rungs 6-7) +
 the Stethoscope (rungs 1-2)."""
    assert READOUTS["infusion_pump"]()["rungs"] == [5]
    assert READOUTS["electrosurgical"]()["rungs"] == [6, 7]
    assert READOUTS["stethoscope"]()["rungs"] == [1, 2]
    assert "acoustic" in READOUTS["stethoscope"]()["readout"]
    # the electrosurgical unit carries the D-cap ceiling (the electrocautery
    # coherence is the energy-deposition budget)
    assert "dcap_ceiling" in READOUTS["electrosurgical"]()["readout"]


def test_the_life_support_device():
    """The Pulse oximeter (the optical coherence, rungs 6-7)."""
    r = READOUTS["pulse_oximeter"]()
    assert r["rungs"] == [6, 7]
    assert "telemetry" in r["readout"]


# -- the CLI + the honesty ---------------------------------------------------
def test_cli_dispatches_every_readout_and_seals():
    """The CLI dispatches every readout + seals a WAV-bound receipt."""
    with tempfile.TemporaryDirectory() as td:
        cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
                        chain_dir=Path(td) / "sessions")
        for key in READOUTS:
            result = cli.command([key])
            assert "error" not in result, (key, result)
            assert result["receipt"]["input_sha256"], key
            assert result["readout"]["device"], key


def test_the_device_conversion_is_predicted_not_validated():
    """The new devices' declarations carry the [PREDICTED] verdict (the
 conversion is the rung's coherence, never sold as a physical claim)."""
    for key in NEW_DEVICES:
        assert "[PREDICTED]" in READOUTS[key]()["declaration"], key


# -- the review-gate fixes ---------------------------------------------------
def test_existing_readouts_carry_the_predicted_declaration():
    """The 7 existing readouts carry the [PREDICTED] declaration (the device
 conversion is the field's coherence, never a physical sensor claim)."""
    all_readouts = _all_readouts()
    for key in EXISTING_DEVICES:
        assert "declaration" in all_readouts[key], key
        assert "[PREDICTED]" in all_readouts[key]["declaration"], key


def test_floor_drone_carries_the_54_deck_note():
    """The floor drone's carrier is the 54-deck rung 0 (7.83 Hz) — NOT the body
 ladder's rung 0 (528 Hz); the carrier_note is carried + the deck qualified
 in the device metrics."""
    from phibed.readouts import _floor_drone
    drone = _floor_drone()
    assert drone["carrier_hz"] == 7.83
    assert "54 deck" in drone["carrier_note"]
    for key in ("heart_lung", "suction", "patient_warmer", "distillation"):
        metrics = READOUTS[key]()["metrics"]
        floor_txt = " ".join(str(v) for v in metrics.values())
        assert "54-deck" in floor_txt, key
        assert "528" in floor_txt, key


def test_dcap_citation_points_at_line_134():
    """The D-cap citation is 05_WAVE_CLI_DEVICE.md:134 (the BOX receipt line),
 not :132."""
    from phibed.box.grid import D_CAP_CATEGORY_MAPPING
    from phibed.readouts import _dcap_ceiling
    assert "05_WAVE_CLI_DEVICE.md:134" in _dcap_ceiling()["model"]
    assert "05_WAVE_CLI_DEVICE.md:134" in D_CAP_CATEGORY_MAPPING["model"]
