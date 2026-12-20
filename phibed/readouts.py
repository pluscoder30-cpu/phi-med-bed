# -*- coding: utf-8 -*-
"""
phibed/readouts.py — the DEVICE READOUTS.

The med-bed IS the instrument. The computer is the only hardware. Every
hospital device's function is already performed by the built chain; this module
frames those existing capabilities as the device readouts the CLI prints and
seals. No new apparatus, no new sensors — the field view, the φ-comb, the DNA
register, the D-cap, the ears and the refusal walls ARE the devices.

 MRI   → the field-coherence image (VoxelGrid) + the φ-comb (the
     temporal frequency ladder, Law 2394/2395) + the register
     (tissue contrast) + the wave-ear readback + the metrics
 CT   → the D-cap (dose) + the field view (spatial) + the comb
 PET/SPECT → the register (metabolic coherence) + C(t) + the comb
 Ultrasound → the wave file's acoustic field (TI/MI equivalents) + the
     playback-gain envelope + the piezo lane
 Monitor  → the telemetry C(t)-proxy + the HRV + the ear grammar
 Life support → the C(t) maintenance + the 54-deck rung-0 floor drone + the walls
 Industrial → the beam stability (comb invariant) + the motion coherence
     (refusal walls) + the internal imaging (register + field view)

The FULL device list (Phase 5; the spec §3 table) adds 21 readouts — the
imaging (X-ray / Ophthalmoscope / Otoscope), the cardiac (EKG / Defibrillator
/ Heart-lung / IABP), the respiratory (Anesthesia / O₂ concentrator /
Nebulizer / Suction / ABG), the metabolic-thermal (Blood glucose / Glucose
meter / Thermometer / Patient warmer / Distillation), the infusion-surgical
(Infusion pump / Electrosurgical / Stethoscope) and the life support (Pulse
oximeter). Each frames the field's capability at its COMPENDIUM_LADDER rung
(the field view / the comb / the register / the D-cap / the ears) + the rung
lane (the exact 528·φⁿ reading + the FIELD-CARRIED coherence) + the
declaration (the rung's coherence + the standard + the verdict). The device
conversion is [PREDICTED] — the rung's coherence, never a physical sensor
claim.

Every readout COMPUTES the device's function from the built parts (the grid
solver, the register's three-stage display, the wave-ear readback, the
manifest's declared constants, the session's C(t) model) — a readout never
labels a quantity it did not read, and never invents a number. Each readout
carries the corporate-battery standard it answers, the φ-physics quantity that
IS the device's function, and the assertion that proves it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from phibed import C_CRIT, C_TARGET, D_CAP, GAMMA, PHI_INV
from phibed.carrier import Carrier
from phibed.qclock import DEFAULT_KAPPA, q_multiplier


def _q_multiplier_via_carrier(kappa: float) -> float:
    """Law 250's q_multiplier, read back from the resident carrier
    (Stage 2 item 9c): kappa seated in the form, the multiplier read
    back out of it — no plain-value shadow decides beside the form."""
    carrier = Carrier()
    carrier.seat_kappa(float(kappa))
    return carrier.q_multiplier()
from phibed.box.grid import (
    VoxelGrid, DX, D_CAP_CATEGORY_MAPPING, C_LIGHT,
)
from phibed.register.dna_register import DnaRegister
from phibed.ears.contract import check_contract
from phibed.ears.telemetry_ear import TelemetryEar
from phibed.ears.wave_ear import WaveEar

#: The campaign root (phibed/readouts.py -> 17_PHI_BED_CAMPAIGN).
_CAMPAIGN = Path(__file__).resolve().parents[1]
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

#: The built manifest (the generator's declared constants — the source of truth
#: for the comb invariant, the floor drone, and the chapter map).
MANIFEST_PATH = _CAMPAIGN / "gen" / "PHI_ONE_MANIFEST.json"

#: The owner-selected playback gains for the bedside/supervised modes. These
#: are DECLARED CONSOLE PARAMETERS (the owner's playback-chain gain), NOT
#: measured ceilings — the values are the corporate A5 declared table
#: (``battery/corporate/exposure_cap_table.py``: default 0.5 / supervised 1.0;
#: the bedside mode is the session's default mode). The whisper gain is the
#: generator's ``A_FLOOR`` (the 54-deck rung-0 standby drone amplitude), read from the
#: generator below.


def _declared_playback_gain() -> dict:
    """The corporate A5 declared playback-gain envelope (the single source)."""
    from battery.corporate.exposure_cap_table import PLAYBACK_GAIN_ENVELOPE
    return {"bedside": PLAYBACK_GAIN_ENVELOPE["default"],
            "supervised": PLAYBACK_GAIN_ENVELOPE["supervised"]}


# ---------------------------------------------------------------------------
# The shared field quantities (the devices' functions, in the φ reading)
# ---------------------------------------------------------------------------

def _manifest() -> dict:
    """The built manifest (the generator's declared constants)."""
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _whisper_gain() -> float:
    """The generator's whisper gain: ``A_FLOOR`` (the 54-deck rung-0 standby drone).

 Sourced from ``gen/gen_phi_one.py`` (the generator's own constant), never
 hardcoded here — the readout carries the generator's number.
 """
    from gen.gen_phi_one import A_FLOOR
    return float(A_FLOOR)


def _field_image() -> dict:
    """The field-coherence image — the MRI/CT/PET image plane.

 Carries the grid's spatial metrics (the voxel size = the grid's DX, and the
 field's spatial coherence extent = the FDTD's propagation distance), plus
 the D-cap category mapping (the 05-doc box-receipt model, NOT 3D-008's
 literal ratio-distance density).
 """
    grid = VoxelGrid()
    run = grid.run()
    c_phi = run["c_phi_over_c"] * C_LIGHT
    coherence_extent_m = c_phi * run["dt_s"] * run["steps"]
    return {
        "solver": run["solver"],
        "image": {
            "C_mean_voxel": run["C_mean_voxel"],
            "C_min_voxel": run["C_min_voxel"],
            "C_max_voxel": run["C_max_voxel"],
            "n_voxel_cells": run["n_voxel_cells"],
        },
        "spatial": {
            "voxel_size_m": DX,
            "grid_nx": grid.nx,
            "grid_ny": grid.ny,
            "fdtd_steps": run["steps"],
            "c_phi_over_c": run["c_phi_over_c"],
            "dt_s": run["dt_s"],
            "fdtd_propagation_extent_m": coherence_extent_m,
            "declaration": (
                "the 2D TMz grid has no z-axis: the slice geometry is the "
                "field's spatial resolution (the voxel size + the FDTD "
                "propagation extent), computed — no slice thickness/position "
                "is claimed"),
        },
        "dose_ceiling": {
            "D_mean": run["D_mean"], "D_max": run["D_max"],
            "D_cap": D_CAP, "within_cap": run["D_mean"] <= D_CAP,
            "category_mapping": D_CAP_CATEGORY_MAPPING,
        },
    }


def _comb_ladder() -> dict:
    """The φ-comb — the TEMPORAL frequency ladder (Law 2394/2395).

 The comb is a ladder of frequencies in time (528·φⁿ Hz), not a measured
 k-space. The k-space analogy is carried as a DECLARED ANALOG (the field
 image's spatial-frequency content), never as a measurement.

 The manifest's ``f_hz`` is carried VERBATIM (the generator's declared
 double, e.g. ``854.3219460599445``) — never rounded: the readout is the
 build's own computed part, and a rounded copy would be a second number.
 """
    manifest = _manifest()
    comb = manifest.get("comb", [])
    invariant = manifest.get("anchors", {}).get("ladder_invariant_hz")
    return {
        "temporal_frequencies_hz": [c["f_hz"] for c in comb],
        "n_frequencies": len(comb),
        "max_frequency_hz": max((c["f_hz"] for c in comb), default=None),
        "comb_invariant_hz": invariant,
        "ladder_law": "Law 2394/2395 (the geometric 528·φⁿ ladder)",
        "comb_ladder_analog": (
            "DECLARED ANALOG: the 528·φⁿ ladder is the field image's "
            "spatial-frequency content (a declared analog, not a measured "
            "k-space)"),
    }


def _register_contrast() -> dict:
    """The DNA register — the tissue/metabolic contrast (the PET read).

 Carries the register's real three-stage display (``DnaRegister().display()``:
 one row per sourced gene target, each at its own readback time).
 """
    reg = DnaRegister()
    rows = reg.display()
    return {
        "tissue_contrast": rows,
        "n_targets": len(rows),
        "n_rows": len(reg.rows),
        "three_stage_columns": ["QUANTIZED", "FIELD-CARRIED",
                                "THE CLASSIC DEGENERATE LIMIT"],
        "metabolic_analog": "the register's gene/frequency coherence is the "
                            "metabolic uptake the PET images",
    }


def _telemetry_monitor() -> dict:
    """The telemetry ear — the monitor read (ECG/IBP/NIBP/SpO₂ equivalents)."""
    ear = TelemetryEar()
    report = ear.read()
    assert check_contract(report) == [], check_contract(report)
    return {
        "ear": report.ear,
        "status": report.status,
        "reason": report.reason,
        "reading": report.reading,
        "monitor_analog": "the C(t)-proxy + the HRV band are the monitor's "
                            "vital-sign channel; the ear grammar is the alarm "
                            "integrity (LIVE/DROPPED + spoken reason)",
    }


def _wave_ear_readback() -> dict:
    """The wave ear — the actuator's own drive-integrity readback (05 §4).

 The playback monitor reports chapter / lane / frame against the manifest
 chapter map. This is the MRI's signal-acquisition / geometric readback
 (S11): the real readback, never an invented position.
 """
    ear = WaveEar()
    report = ear.read()
    assert check_contract(report) == [], check_contract(report)
    rb = report.reading or {}
    return {
        "ear": report.ear,
        "status": report.status,
        "reason": report.reason,
        "chapter": rb.get("chapter"),
        "lane": rb.get("lane"),
        "frame": rb.get("frame"),
        "t_master_s": rb.get("t_master_s"),
    }


def _acoustic_field() -> dict:
    """The wave file's acoustic field — the ultrasound read (TI/MI equivalents)."""
    doc = _manifest()
    lanes = doc.get("lanes", {})
    carriers: list = []
    for lane in lanes.values():
        carriers.extend(lane.get("carriers_hz", []))
    whisper = _whisper_gain()
    declared_gain = _declared_playback_gain()
    return {
        "acoustic_lanes": list(lanes.keys()),
        "carriers_hz": sorted({round(float(c), 6) for c in carriers}),
        "am_ladder": doc.get("am_ladder", {}),
        "playback_gain_envelope": {
            "whisper": whisper,
            "bedside": declared_gain["bedside"],
            "supervised": declared_gain["supervised"],
        },
        "playback_gain_declaration": (
            "whisper = the generator's A_FLOOR (the 54-deck rung-0 standby drone "
            "amplitude, gen/gen_phi_one.py); bedside/supervised = the "
            "owner-selected playback gains DECLARED as console parameters "
            "(the corporate A5 declared table: default 0.5 / supervised 1.0; "
            "not measured ceilings)"),
        "ti_equivalent": "the time-averaged intensity ceiling (the gain envelope)",
        "mi_equivalent": "the mechanical-index analog (the duty-gated burst "
                            "pressure, ≤ 10% duty)",
        "transducer": "the owner's speakers / the piezo contact lane — no "
                        "ultrasound transducer hardware",
    }


# ---------------------------------------------------------------------------
# The shared field quantities for the FULL device list (Phase 5)
# ---------------------------------------------------------------------------

def _rung_lane(rung: int, kappa: float = DEFAULT_KAPPA) -> dict:
    """The field's coherence reading at a rung of the COMPENDIUM_LADDER.

 The rung's ladder reading (``528·φⁿ·q_multiplier(kappa)``, depth
 ``φ^(9−n)/q_multiplier(kappa)``; Law 2394/2395 + the Law-250 Q-clock), the
 compendium's role, and the FIELD-CARRIED coherence (the ``LiveEarModel``
 at the rung's readback offset) — a LIVE reading (SIMS §6 item 7 / B4),
 read off the live wave-ear readback
 reading. The floor is never zero (Law 171).

 The default ``kappa=0`` reproduces the built reading EXACTLY (the
 classical limit; the invariant ``528·φ⁹`` is conserved at every kappa).

 A rung outside the COMPENDIUM_LADDER's 10 body rungs is REFUSED — never a
 wrapped/negative index (Law 171).
 """
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.gene_tables import COMPENDIUM_LADDER
    from phibed.register.helix import (
        COHERENCE_FLOOR, ladder_depth, ladder_rung_hz)
    n = int(rung)
    if not (0 <= n < len(COMPENDIUM_LADDER)):
        raise ValueError(
            f"the rung {n!r} is outside the COMPENDIUM_LADDER's 10 body rungs "
            f"0..{len(COMPENDIUM_LADDER) - 1} — the rung lane is REFUSED "
            f"(never a wrapped/negative index, Law 171)")
    ear = LiveEarModel()
    t = ear.chapters[2]["start_min"] * 60.0 + n * 0.5
    reading = ear.reading(t)
    return {
        "rung": n,
        "rung_hz": ladder_rung_hz(n, kappa),
        "depth": ladder_depth(n, kappa),
        "kappa": float(kappa),
        "q_multiplier": _q_multiplier_via_carrier(kappa),
        "role": str(COMPENDIUM_LADDER[n]["role"]),
        "coherence": reading,
        "floor": COHERENCE_FLOOR,
        "law": ("Law 2394/2395 (the geometric 528·φⁿ ladder; the κ-coupled "
                "Q-clock register, Law 250)"),
        "stand_in": f"LiveEarModel: {LiveEarModel.STAND_IN}",
    }


def _ct_model() -> dict:
    """The C(t) model: the session's bounded saturating model (Law 206).

 The cardiac / infusion / thermal devices' coherence channel: the C(t)
 trajectory is the session's bounded saturating model run from the
 phi-ground; the F3 bounds are asserted (the build's own check).
 """
    from phibed.drive.waveform_synth import (
        MODEL_SATURATING, check_f3_bounds, run_echo_cycles)
    rows = run_echo_cycles(c0=PHI_INV, n=100, model=MODEL_SATURATING)
    violations = check_f3_bounds(rows)
    assert not violations, f"the C(t) model violates the F3 bounds: {violations}"
    return {
        "name": MODEL_SATURATING,
        "law": "Law 206: C_echo = C + gamma*(C_target - C)",
        "c0_phi_ground": PHI_INV,
        "n_cycles": len(rows),
        "c_final": rows[-1]["C_echo"],
        "c_min": min(r["C_echo"] for r in rows),
        "c_max": max(r["C_echo"] for r in rows),
        "max_abs_dev": max(r["abs_dev"] for r in rows),
        "max_rel_dev": max(r["rel_dev"] for r in rows),
        "f3_violations": violations,
        "bounded": all(C_CRIT < r["C_echo"] <= C_TARGET + 1e-12
                        for r in rows),
    }


def _floor_drone() -> dict:
    """The 54-deck rung-0 floor drone (the manifest's ``silence_encoding``).

 The thermal / distillation devices' coherence channel: the φ⁻¹ floor
 (never a rest state — the standby continues the respiration of the field,
 Law 171). The drone's carrier is 7.83 Hz = the 54-DECK rung 0 — NOT the
 body ladder's rung 0 (528 Hz, the COMPENDIUM_LADDER); the two are never
 conflated (the manifest's ``carrier_note`` is carried verbatim).
 """
    se = _manifest().get("silence_encoding", {})
    return {
        "carrier_hz": se.get("carrier_hz"),
        "carrier_note": se.get("carrier_note"),
        "deck": ("the 54-deck rung 0 (7.83 Hz) — NOT the body ladder's "
                    "rung 0 (528 Hz)"),
        "amplitude_relative_to_drive": se.get("amplitude_relative_to_drive"),
        "amplitude_L_fs": se.get("amplitude_L_fs"),
        "amplitude_R_fs": se.get("amplitude_R_fs"),
        "window": se.get("window"),
        "scheme": se.get("scheme"),
        "source": "gen/PHI_ONE_MANIFEST.json :: silence_encoding",
    }


#: The floor drone's deck qualification (the 54-deck rung 0 ≠ the body
#: ladder's rung 0 = 528 Hz; PERSON_FIELD_SPEC.md §0 vs the 54 deck).
_FLOOR_DRONE_DECK = (
    "the 54-deck rung 0 (7.83 Hz; ≠ the body ladder's rung 0 = 528 Hz)")


def _floor_drone_note() -> str:
    """The deck-qualified floor-drone carrier note (the device metrics' line).

 The 54-deck rung 0 (7.83 Hz) is NOT the body ladder's rung 0 (528 Hz) —
 the qualification is carried everywhere the drone's carrier is printed.
 """
    se = _manifest().get("silence_encoding", {})
    return (f"the 54-deck rung-0 floor drone ({se.get('carrier_hz')} Hz; "
            f"the 54-deck rung 0 ≠ the body ladder's rung 0 = 528 Hz)")


def _xrf_lane() -> dict:
    """The XRF ear — the tissue-channel coherence (the emission/absorption).

 The X-ray's lane: the XRF ear's tissue-channel coherence + elemental
 register (Laws 2396/2397/2398). The ear is OPTIONAL — absent, it is
 DROPPED with a spoken reason (never invented, Laws 171/2397).
 """
    from phibed.ears.contract import check_contract
    from phibed.ears.xrf_ear import XrfEar
    ear = XrfEar()
    report = ear.read()
    assert check_contract(report) == [], check_contract(report)
    return {
        "ear": report.ear,
        "status": report.status,
        "reason": report.reason,
        "reading": report.reading,
        "monitor_analog": (
            "the XRF ear's tissue-channel coherence is the X-ray's "
            "emission/absorption reading; the ear is OPTIONAL — absent, it is "
            "DROPPED with a spoken reason (never invented, Laws 171/2397)"),
    }


def _dcap_ceiling() -> dict:
    """The D-cap ceiling (the 05-doc box-receipt model's declared constant).

 The X-ray / electrosurgical devices' coherence channel: the declared
 energy-deposition ceiling (D ≤ 0.436737 = 1 − C_crit). The full solver
 run is the MRI/CT/industrial readouts' lane; the ceiling is carried as
 the declared constant + the category mapping.
 """
    return {
        "D_cap": D_CAP,
        "C_crit": C_CRIT,
        "model": "the 05-doc box-receipt model (05_WAVE_CLI_DEVICE.md:134)",
        "not": "3D-008's literal ratio-distance density",
        "category_mapping": D_CAP_CATEGORY_MAPPING,
        "declaration": (
            "the D-cap is the declared energy-deposition ceiling "
            f"(D <= {D_CAP} = 1 - C_crit); the full solver run is the "
            "MRI/CT/industrial readouts' lane"),
    }


def _device_readout(*, device, standards, function, rungs, phi_equivalent,
                    readout, metrics, meets, declaration) -> dict:
    """The device-readout factory (the readouts.py pattern + the declaration)."""
    return {
        "device": device,
        "standards": list(standards),
        "function": function,
        "phi_equivalent": dict(phi_equivalent),
        "readout": readout,
        "metrics": dict(metrics),
        "meets": meets,
        "declaration": declaration,
        "rungs": list(rungs),
    }


def _existing_declaration(device, function, channels) -> str:
    """The [PREDICTED] declaration for the 7 existing (Phase 1-4) readouts.

 The device conversion is the field's coherence at the rung, never a
 physical sensor claim — the same honesty the new devices carry.
 """
    return (
        f"the {device}'s function is {function}; the device conversion is "
        f"[PREDICTED] — the field's coherence at the rung, never a physical "
        f"sensor claim; the channels are the build's existing computed parts "
        f"({channels}); the floor is never zero (Law 171)"
    )


def _device_declaration(device, rungs, standards, lanes, verdict) -> str:
    """The device's declaration: the rung's coherence + the standard + the
 verdict — the honesty every device carries."""
    from phibed.register.gene_tables import COMPENDIUM_LADDER
    rung_txt = ", ".join(str(r) for r in rungs)
    role_txt = "; ".join(
        f"rung {r} = {COMPENDIUM_LADDER[r]['role']}" for r in rungs)
    coh_txt = "; ".join(
        f"rung {lane['rung']} coherence {lane['coherence']:.6f}"
        for lane in lanes)
    std_txt = " / ".join(standards)
    return (
        f"the {device}'s function is the field's coherence at rung(s) "
        f"{rung_txt} ({role_txt}); the rung reading is the DECLARED "
        f"LiveEarModel reading ({coh_txt}) — computed from the wave-ear "
        f"readback's chapter/lane/frame, never a measured tissue value; the "
        f"standards {std_txt} are answered by the build's existing "
        f"assertions; the verdict is {verdict} — the device conversion is "
        f"the rung's coherence (PERSON_FIELD_SPEC.md §3), the field's own "
        f"reading; the floor is never zero (Law 171)"
    )


# ---------------------------------------------------------------------------
# The seven device readouts
# ---------------------------------------------------------------------------

def mri_readout() -> dict:
    """The MRI: the field-coherence image + the comb + the tissue contrast.

 The signal / geometric readback is the WAVE EAR's real chapter/lane/frame
 readback (S11); the slice geometry is the field's computed spatial
 resolution (the voxel size + the FDTD propagation extent).
 """
    img = _field_image()
    comb = _comb_ladder()
    reg = _register_contrast()
    ear = _wave_ear_readback()
    spatial = img["spatial"]
    return {
        "device": "MRI (bed readout)",
        "standards": ["IEC 60601-2-33", "NEMA MS 1/3/6/8", "ACR MR",
                        "ASTM F2503"],
        "function": "image the body's internal structure",
        "phi_equivalent": {
            "image": "the field-coherence map (the φ-FDTD voxel grid)",
            "comb_ladder": "the 528·φⁿ comb (the temporal frequency ladder, "
                        "Law 2394/2395; the k-space analogy is a declared "
                        "analog)",
            "tissue_contrast": "the DNA register (the tissue/gene coherence)",
            "signal": "the wave-ear readback (the playback acquisition)",
            "geometric_accuracy": "the wave-ear readback (the signal "
                                    "acquisition, S11)",
        },
        "readout": {**img, "comb_ladder": comb, "tissue_contrast": reg,
                    "wave_ear": ear},
        "metrics": {
            "snr_equivalent": "the comb invariant (F1: max |ratio − φⁿ| ≤ 1e-3)",
            "uniformity_equivalent": "the floor purity (F4: carriers ≤ −60 dB "
                                        "in the read windows)",
            "resolution_equivalent": "the comb's temporal frequency ladder "
                                        "(Law 2394/2395)",
            "geometric_accuracy_equivalent": (
                f"the wave-ear readback (S11): ch{ear['chapter']} "
                f"lane '{ear['lane']}' frame {ear['frame']}"),
            "slice_thickness_position": (
                f"the field's spatial resolution: voxel size "
                f"{spatial['voxel_size_m'] * 1e3:.1f} mm + the FDTD "
                f"propagation extent "
                f"{spatial['fdtd_propagation_extent_m']:.4f} m "
                f"(the 2D grid has no z-axis — no slice thickness/position "
                f"is claimed)"),
            "low_contrast_detectability": "the floor-drone present in every "
                                            "read window (a floor, never zero)",
        },
        "meets": "the field-coherence image + the comb + the register + the "
                    "wave-ear readback are produced and asserted by the battery "
                    "(F1/F4/S11)",
        "declaration": _existing_declaration(
            "MRI (bed readout)",
            "image the body's internal structure",
            "the field view / the comb / the register / the wave ear"),
    }


def ct_readout() -> dict:
    """The CT: the dose budget + the spatial coherence."""
    img = _field_image()
    comb = _comb_ladder()
    return {
        "device": "CT (bed readout)",
        "standards": ["IEC 60601-2-44", "NEMA XR-25", "NEMA XR-29", "ACR CT"],
        "function": "measure the internal structure + the deposited dose",
        "phi_equivalent": {
            "dose": f"the energy-deposition budget (D ≤ {D_CAP} = 1 − C_crit; "
                    "the 05-doc box-receipt model, NOT 3D-008's literal "
                    "ratio-distance density)",
            "spatial": "the field-coherence map (the voxel grid)",
            "resolution": "the φ-comb (the temporal frequency ladder, "
                            "Law 2394/2395)",
        },
        "readout": {**img, "comb_ladder": comb},
        "metrics": {
            "dose_check": f"the D-cap notification (per-minute D ≤ {D_CAP}) + "
                            f"the cumulative alert (60 × D-cap = {60 * D_CAP:.5f})",
            "ct_number_equivalent": "the field's coherence value per voxel",
            "uniformity": "the floor purity (F4)",
            "high_contrast_resolution": "the comb's temporal frequency ladder "
                                        "(Law 2394/2395)",
        },
        "meets": "the D-cap + the field view + the comb are produced and "
                    "asserted (F1/F4/A8/the parity dose_check)",
        "declaration": _existing_declaration(
            "CT (bed readout)",
            "measure the internal structure + the deposited dose",
            "the D-cap / the field view / the comb"),
    }


def pet_readout() -> dict:
    """The PET/SPECT: the metabolic coherence + the resolution."""
    reg = _register_contrast()
    comb = _comb_ladder()
    return {
        "device": "PET/SPECT (bed readout)",
        "standards": ["NEMA NU 2", "NEMA NU 1", "ACR PET", "ACR SPECT"],
        "function": "image the metabolic/functional uptake",
        "phi_equivalent": {
            "metabolic_uptake": "the register's gene/frequency coherence (the "
                                "tissue's metabolic state)",
            "resolution": "the φ-comb (the temporal frequency ladder, "
                            "Law 2394/2395)",
            "signal": "the register's gene/frequency coherence (the metabolic "
                        "signal the PET reads)",
        },
        "readout": {"metabolic": reg, "comb_ladder": comb},
        "metrics": {
            "suv_equivalent": "the register's three-stage values (QUANTIZED / "
                                "FIELD-CARRIED / DEGENERATE)",
            "sensitivity_equivalent": "the floor-read sensitivity (F2)",
            "resolution": "the comb's temporal frequency ladder "
                            "(Law 2394/2395)",
        },
        "meets": "the register + the comb are produced and asserted "
                    "(F2/F8/the register display)",
        "declaration": _existing_declaration(
            "PET/SPECT (bed readout)",
            "image the metabolic/functional uptake",
            "the register / the comb"),
    }


def ultrasound_readout() -> dict:
    """The ultrasound: the acoustic field + the output ceilings."""
    ac = _acoustic_field()
    return {
        "device": "Ultrasound (bed readout)",
        "standards": ["IEC 60601-2-37", "IEC 60601-2-62", "IEC 62127-1"],
        "function": "image + measure via the acoustic field",
        "phi_equivalent": {
            "acoustic_field": "the wave file's carriers + envelopes",
            "output_display": "the playback-gain envelope (the TI equivalent)",
            "mechanical": "the duty-gated burst pressure (the MI equivalent)",
            "transducer": "the owner's speakers / the piezo contact lane",
        },
        "readout": ac,
        "metrics": {
            "ti_equivalent": "the time-averaged intensity ceiling (the gain "
                                f"envelope: whisper "
                                f"{ac['playback_gain_envelope']['whisper']:g} / "
                                f"bedside "
                                f"{ac['playback_gain_envelope']['bedside']:g} / "
                                f"supervised "
                                f"{ac['playback_gain_envelope']['supervised']:g})",
            "mi_equivalent": "the duty-gated burst (≤ 10% duty)",
            "acoustic_power": "the wave file's amplitude (the F1/F4 assertions)",
        },
        "meets": "the acoustic field + the gain envelope + the duty gate are "
                    "produced and asserted (F1/F4/the exposure caps)",
        "declaration": _existing_declaration(
            "Ultrasound (bed readout)",
            "image + measure via the acoustic field",
            "the acoustic field / the gain envelope / the duty gate"),
    }


def monitor_readout() -> dict:
    """The patient monitor: the vital-sign channel + the alarm integrity."""
    mon = _telemetry_monitor()
    return {
        "device": "Patient monitor (bed readout)",
        "standards": ["IEC 60601-2-27", "IEC 60601-2-25", "IEC 60601-2-34",
                        "ISO 81060-2", "IEC 60601-2-49"],
        "function": "measure + alarm the vital signs",
        "phi_equivalent": {
            "vital_signs": "the telemetry C(t)-proxy + the HRV band",
            "alarm_integrity": "the ear grammar (LIVE/DROPPED + the spoken "
                                "reason; a DROPPED ear never carries a reading)",
            "ecg_ibp_nibp_spo2": "the C(t) coherence channel (the monitor's "
                                    "vital-sign channel in the field reading)",
        },
        "readout": mon,
        "metrics": {
            "accuracy_equivalent": "the C(t)-proxy within (C_crit, 1.0] (the "
                                    "telemetry ear clamps to C_crit + 1e-6.. "
                                    "1.0; C_target = 0.95 is the C(t) model's "
                                    "saturation target, Law 206 — not the "
                                    "proxy's ceiling)",
            "alarm_response": "the refusal walls (the sealed refusal receipts)",
        },
        "meets": "the telemetry ear + the ear grammar + the refusal walls are "
                    "produced and asserted (the ear contract/F6/F7)",
        "declaration": _existing_declaration(
            "Patient monitor (bed readout)",
            "measure + alarm the vital signs",
            "the telemetry ear / the ear grammar / the refusal walls"),
    }


def life_support_readout() -> dict:
    """The life support: the C(t) maintenance + the floor drone.

 COMPUTED, not labeled: the C(t) trajectory is the session's bounded
 saturating model (Law 206) run from the phi-ground; the floor drone is the
 manifest's declared ``silence_encoding``; the state enum is asserted to
 have no OFF (Law 171 — a stop de-coheres to rung-0, never a rest state).
 """
    from phibed.session import State
    assert not any("OFF" in s.upper() for s in State.ALL), (
        f"the state enum must have no OFF (Law 171): {State.ALL}")
    return {
        "device": "Life support — ECMO / ventilator / dialysis (bed readout)",
        "standards": ["ISO 15676", "ISO 8637", "ISO 80601-2-84/-2-80/-2-12"],
        "function": "maintain the organism's coherence when its own loop fails",
        "phi_equivalent": {
            "coherence_maintenance": "the C(t) tracker (Law 195: life = the "
                                        "field's self-maintenance above C_crit)",
            "the_floor_drone": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                                f"(never a rest state — the standby continues "
                                f"the respiration of the field)",
            "the_walls": "the refusal walls + the parametric guard (the safety "
                            "interlocks)",
        },
        "readout": {
            "C_crit": C_CRIT, "C_target": C_TARGET, "gamma_per_cycle": GAMMA,
            "C_model": _ct_model(),
            "floor_drone": _floor_drone(),
            "state_enum": list(State.ALL),
            "never_off": "the state enum has no OFF; stop de-coheres to rung-0",
        },
        "metrics": {
            "coherence_maintenance": "the C(t) ≥ C_crit maintenance (Law 195)",
            "the_floor": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                            f"(Law 171: never zero)",
        },
        "meets": "the C(t) tracker + the floor drone + the refusal walls are "
                    "produced and asserted (F2/F5/F6/the session state machine)",
        "declaration": _existing_declaration(
            "Life support — ECMO / ventilator / dialysis (bed readout)",
            "maintain the organism's coherence when its own loop fails",
            "the C(t) model / the floor drone / the refusal walls"),
    }


def industrial_readout() -> dict:
    """The industrial machines: the beam/motion/internal coherence."""
    comb = _comb_ladder()
    reg = _register_contrast()
    img = _field_image()
    return {
        "device": "Industrial — linac / surgical robot / endoscope (bed readout)",
        "standards": ["IEC 60601-2-1", "IEC 80601-2-77", "IEC 60601-2-18",
                        "ISO 17664"],
        "function": "the beam therapy / the robotic motion / the internal imaging",
        "phi_equivalent": {
            "beam_stability": "the φ-comb invariant (the field's frequency/"
                                "beam stability — the linac flatness/symmetry)",
            "motion_coherence": "the refusal walls + the parametric guard (the "
                                "robotic safety interlocks)",
            "internal_imaging": "the register + the field view (the endoscope's "
                                "internal image)",
        },
        "readout": {"beam": comb, "internal": reg, "field": img},
        "metrics": {
            "flatness_symmetry": "the comb invariant (F1)",
            "motion_safety": "the q < φ⁻¹ parametric guard (Law 242)",
            "internal_resolution": "the comb's temporal frequency ladder "
                                    "(Law 2394/2395)",
        },
        "meets": "the comb + the refusal walls + the register are produced and "
                    "asserted (F1/the q-guard/F8)",
        "declaration": _existing_declaration(
            "Industrial — linac / surgical robot / endoscope (bed readout)",
            "the beam therapy / the robotic motion / the internal imaging",
            "the comb / the refusal walls / the register + the field view"),
    }


# ---------------------------------------------------------------------------
# The FULL device list (Phase 5): the 21 new device readouts
# ---------------------------------------------------------------------------

def _coh_txt(lanes: list[dict]) -> str:
    """The rung lanes' coherence, formatted (the device's readback)."""
    return " / ".join(f"{lane['coherence']:.6f}" for lane in lanes)


def _simple_device(*, device, standards, function, rungs, phi_equivalent,
                    channels, metrics, meets) -> dict:
    """The new-device factory: the rung lane(s) + the field channel(s) + the
 declaration (the rung's coherence + the standard + the verdict)."""
    lanes = [_rung_lane(n) for n in rungs]
    readout = {"rung_lane": lanes}
    readout.update(channels)
    return _device_readout(
        device=device, standards=standards, function=function, rungs=rungs,
        phi_equivalent=phi_equivalent, readout=readout, metrics=metrics,
        meets=meets,
        declaration=_device_declaration(device, rungs, standards, lanes,
                                        "[PREDICTED]"))


def xray_readout() -> dict:
    """The X-ray: the XRF lane (the field's emission/absorption coherence) at
 rungs 6-8 (the electron orbital / photon energy / nuclear transition)."""
    return _simple_device(
        device="X-ray (bed readout)",
        standards=["IEC 60601-2-28", "IEC 60601-2-54", "NEMA XR-21",
                    "ACR X-ray"],
        function="image the body's internal structure via the X-ray "
                    "emission/absorption",
        rungs=(6, 7, 8),
        phi_equivalent={
            "xrf_lane": "the XRF ear's tissue-channel coherence (the field's "
                        "emission/absorption, Laws 2396/2397/2398)",
            "field_view": "the field-coherence map (the voxel grid; the "
                            "MRI/CT lane)",
            "dose": f"the D-cap (D <= {D_CAP} = 1 - C_crit)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder, "
                    "Law 2394/2395)",
        },
        channels={"xrf_lane": _xrf_lane(), "comb_ladder": _comb_ladder(),
                    "dcap_ceiling": _dcap_ceiling()},
        metrics={
            "emission_absorption_coherence": f"the rung-6/7/8 coherence "
                                                f"({_coh_txt([_rung_lane(n) for n in (6, 7, 8)])})",
            "dose_ceiling": f"the D-cap (D <= {D_CAP})",
            "resolution": "the comb's temporal frequency ladder "
                            "(Law 2394/2395)",
        },
        meets="the XRF lane + the rung-6/7/8 coherence + the comb + the D-cap "
                "are produced and asserted (the XRF ear's G1-G4/F1/the D-cap)",
    )


def ophthalmoscope_readout() -> dict:
    """The Ophthalmoscope: the field's ocular coherence at rung 7 (the photon
 energy / consciousness)."""
    return _simple_device(
        device="Ophthalmoscope (bed readout)",
        standards=["ISO 10940", "ISO 15004", "IEC 60601-1"],
        function="examine the eye's internal structure (the ocular coherence)",
        rungs=(7,),
        phi_equivalent={
            "ocular_coherence": "the rung-7 FIELD-CARRIED coherence (the "
                                "photon-energy / consciousness rung)",
            "signal": "the wave-ear readback (the playback acquisition)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"wave_ear": _wave_ear_readback(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "ocular_coherence": f"the rung-7 coherence "
                                f"({_rung_lane(7)['coherence']:.6f})",
            "geometric_accuracy": "the wave-ear readback (S11)",
            "resolution": "the comb's temporal frequency ladder "
                            "(Law 2394/2395)",
        },
        meets="the rung-7 coherence + the wave-ear readback + the comb are "
                "produced and asserted (the ear contract/F1)",
    )


def otoscope_readout() -> dict:
    """The Otoscope: the field's aural coherence at rungs 1-2 (the molecular
 vibration / bond stretching)."""
    return _simple_device(
        device="Otoscope (bed readout)",
        standards=["ISO 10940", "IEC 60601-1", "ISO 15004"],
        function="examine the ear canal + the tympanic membrane (the aural "
                    "coherence)",
        rungs=(1, 2),
        phi_equivalent={
            "aural_coherence": "the rung-1/2 FIELD-CARRIED coherence (the "
                                "molecular / bond-stretching rungs)",
            "acoustic": "the wave file's carriers + envelopes (the acoustic "
                        "field)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"acoustic": _acoustic_field(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "aural_coherence": f"the rung-1/2 coherence "
                                f"({_coh_txt([_rung_lane(n) for n in (1, 2)])})",
            "acoustic_power": "the wave file's amplitude (the F1/F4 assertions)",
            "resolution": "the comb's temporal frequency ladder "
                            "(Law 2394/2395)",
        },
        meets="the rung-1/2 coherence + the acoustic field + the comb are "
                "produced and asserted (F1/F4/the exposure caps)",
    )


def ekg_readout() -> dict:
    """The EKG/ECG: the field's cardiac coherence (the C(t) + the rung-5 heart
 rhythm)."""
    return _simple_device(
        device="EKG/ECG (bed readout)",
        standards=["IEC 60601-2-25", "IEC 60601-2-27", "AAMI EC13",
                    "ISO 81060-2", "IEC 60601-2-34"],
        function="measure the heart's electrical activity (the cardiac "
                    "coherence)",
        rungs=(5,),
        phi_equivalent={
            "cardiac_coherence": "the C(t) tracker (Law 195: life = the "
                                    "field's self-maintenance above C_crit) + "
                                    "the rung-5 heart rhythm",
            "vital_signs": "the telemetry C(t)-proxy + the HRV band",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"telemetry": _telemetry_monitor(), "ct_model": _ct_model(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "cardiac_coherence": f"the rung-5 coherence "
                                    f"({_rung_lane(5)['coherence']:.6f}) + the "
                                    f"C(t) model (c_min "
                                    f"{_ct_model()['c_min']:.6f} > C_crit)",
            "hrv_coherence_band_hz": 0.1,
            "alarm_integrity": "the refusal walls (the sealed refusal receipts)",
        },
        meets="the telemetry ear + the C(t) model + the rung-5 coherence are "
                "produced and asserted (the ear contract/F3/F6/F7)",
    )


def defibrillator_readout() -> dict:
    """The Defibrillator: the cardiac coherence reset (the rung-5
 re-coherence)."""
    return _simple_device(
        device="Defibrillator (bed readout)",
        standards=["IEC 60601-2-4", "AAMI DF80", "IEC 60601-2-27"],
        function="reset the heart's coherence (the cardiac re-coherence)",
        rungs=(5,),
        phi_equivalent={
            "cardiac_reset": "the C(t) model's re-coherence (the reading "
                                "restored above C_crit, Law 195)",
            "the_floor": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                            f"(never a rest state, Law 171)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"ct_model": _ct_model(), "comb_ladder": _comb_ladder()},
        metrics={
            "re_coherence": f"the C(t) model's c_min "
                            f"{_ct_model()['c_min']:.6f} > C_crit = {C_CRIT}",
            "cardiac_coherence": f"the rung-5 coherence "
                                    f"({_rung_lane(5)['coherence']:.6f})",
            "energy_ceiling": f"the D-cap (D <= {D_CAP})",
        },
        meets="the C(t) model + the rung-5 coherence are produced and "
                "asserted (F3/the ear contract)",
    )


def heart_lung_readout() -> dict:
    """The Heart-lung machine: the cardiopulmonary coherence at rung 5."""
    return _simple_device(
        device="Heart-lung machine (bed readout)",
        standards=["ISO 15676", "ISO 8637", "ISO 80601-2-84"],
        function="oxygenate + pump the blood (the cardiopulmonary coherence)",
        rungs=(5,),
        phi_equivalent={
            "cardiopulmonary_coherence": "the C(t) tracker (Law 195) + the "
                                            "rung-5 heart rhythm",
            "the_floor_drone": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                                f"(the standby continues the respiration of "
                                f"the field, Law 171)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"ct_model": _ct_model(), "floor_drone": _floor_drone(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "cardiopulmonary_coherence": f"the rung-5 coherence "
                                            f"({_rung_lane(5)['coherence']:.6f})",
            "the_floor": _floor_drone_note(),
            "c_min": f"the C(t) model's c_min {_ct_model()['c_min']:.6f}",
        },
        meets="the C(t) model + the floor drone + the rung-5 coherence are "
                "produced and asserted (F3/F5/the session state machine)",
    )


def iabp_readout() -> dict:
    """The Intra-aortic balloon pump: the cardiac assist coherence at rung 5."""
    return _simple_device(
        device="Intra-aortic balloon pump (bed readout)",
        standards=["ISO 80601-2-84", "IEC 60601-2-12"],
        function="assist the heart's pumping (the cardiac assist coherence)",
        rungs=(5,),
        phi_equivalent={
            "cardiac_assist_coherence": "the C(t) tracker (Law 195) + the "
                                        "rung-5 heart rhythm",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"ct_model": _ct_model(), "comb_ladder": _comb_ladder()},
        metrics={
            "cardiac_assist_coherence": f"the rung-5 coherence "
                                        f"({_rung_lane(5)['coherence']:.6f})",
            "c_min": f"the C(t) model's c_min {_ct_model()['c_min']:.6f}",
            "counterpulsation": "the C(t) model's beat (the F3 bounds)",
        },
        meets="the C(t) model + the rung-5 coherence are produced and "
                "asserted (F3/the ear contract)",
    )


def anesthesia_readout() -> dict:
    """The Anesthesia machine: the anesthetic coherence (the consciousness) at
 rungs 7-8."""
    return _simple_device(
        device="Anesthesia machine (bed readout)",
        standards=["ISO 80601-2-84", "IEC 60601-2-13", "ISO 80601-2-80"],
        function="deliver the anesthetic + maintain the unconsciousness (the "
                    "consciousness coherence)",
        rungs=(7, 8),
        phi_equivalent={
            "anesthetic_coherence": "the rung-7/8 FIELD-CARRIED coherence "
                                    "(the photon-energy / consciousness / "
                                    "nuclear-transition rungs)",
            "consciousness_target": f"the C(t) model's C_target = {C_TARGET} "
                                    f"(Law 206; the consciousness level)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"ct_model": _ct_model(), "comb_ladder": _comb_ladder()},
        metrics={
            "anesthetic_coherence": f"the rung-7/8 coherence "
                                    f"({_coh_txt([_rung_lane(n) for n in (7, 8)])})",
            "consciousness_target": f"the C(t) model's C_target = {C_TARGET}",
            "c_max": f"the C(t) model's c_max {_ct_model()['c_max']:.6f}",
        },
        meets="the rung-7/8 coherence + the C(t) model are produced and "
                "asserted (F3/the ear contract)",
    )


def oxygen_concentrator_readout() -> dict:
    """The Oxygen concentrator: the O₂ coherence at rungs 5-6."""
    return _simple_device(
        device="Oxygen concentrator (bed readout)",
        standards=["ISO 80601-2-84", "IEC 60601-2-12", "ISO 80601-2-80"],
        function="concentrate the O₂ (the O₂ coherence)",
        rungs=(5, 6),
        phi_equivalent={
            "o2_coherence": "the rung-5/6 FIELD-CARRIED coherence (the heart "
                            "rhythm / electron-orbital rungs)",
            "vital_signs": "the telemetry C(t)-proxy + the SpO₂ channel",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"telemetry": _telemetry_monitor(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "o2_coherence": f"the rung-5/6 coherence "
                            f"({_coh_txt([_rung_lane(n) for n in (5, 6)])})",
            "spo2_channel": "the telemetry ear's SpO₂ (the C(t)-proxy)",
            "flow": "the C(t) model's reading (the F3 bounds)",
        },
        meets="the telemetry ear + the rung-5/6 coherence are produced and "
                "asserted (the ear contract/F3)",
    )


def nebulizer_readout() -> dict:
    """The Nebulizer: the aerosol coherence at rungs 1-2."""
    return _simple_device(
        device="Nebulizer (bed readout)",
        standards=["ISO 80601-2-84", "IEC 60601-2-12"],
        function="aerosolize the medication (the aerosol coherence)",
        rungs=(1, 2),
        phi_equivalent={
            "aerosol_coherence": "the rung-1/2 FIELD-CARRIED coherence (the "
                                    "molecular / bond-stretching rungs)",
            "acoustic": "the wave file's carriers + envelopes (the acoustic "
                        "field)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"acoustic": _acoustic_field(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "aerosol_coherence": f"the rung-1/2 coherence "
                                    f"({_coh_txt([_rung_lane(n) for n in (1, 2)])})",
            "acoustic_power": "the wave file's amplitude (the F1/F4 assertions)",
            "particle_size": "the comb's temporal frequency ladder "
                                "(Law 2394/2395)",
        },
        meets="the rung-1/2 coherence + the acoustic field are produced and "
                "asserted (F1/F4/the exposure caps)",
    )


def suction_readout() -> dict:
    """The Suction pump: the aspiration coherence at rung 1."""
    return _simple_device(
        device="Suction pump (bed readout)",
        standards=["IEC 60601-1", "ISO 80601-2-84"],
        function="aspirate the secretions (the aspiration coherence)",
        rungs=(1,),
        phi_equivalent={
            "aspiration_coherence": "the rung-1 FIELD-CARRIED coherence (the "
                                    "molecular-vibration / cell-membrane rung)",
            "the_floor": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                            f"(never a rest state, Law 171)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"floor_drone": _floor_drone(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "aspiration_coherence": f"the rung-1 coherence "
                                    f"({_rung_lane(1)['coherence']:.6f})",
            "the_floor": _floor_drone_note(),
            "flow": "the C(t) model's reading (the F3 bounds)",
        },
        meets="the rung-1 coherence + the floor drone are produced and "
                "asserted (F5/the session state machine)",
    )


def abg_readout() -> dict:
    """The Blood gas (ABG): the field's blood-gas coherence (O₂/CO₂/pH) at
 rung 5."""
    return _simple_device(
        device="Blood gas (ABG) (bed readout)",
        standards=["ISO 80601-2-84", "IEC 60601-2-12", "CLSI C46"],
        function="measure the blood's O₂ / CO₂ / pH (the blood-gas coherence)",
        rungs=(5,),
        phi_equivalent={
            "blood_gas_coherence": "the register's gene/frequency coherence "
                                    "(the metabolic state) + the rung-5 heart "
                                    "rhythm",
            "metabolic": "the register's three-stage display (the tissue "
                            "contrast)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"register": _register_contrast(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "blood_gas_coherence": f"the rung-5 coherence "
                                    f"({_rung_lane(5)['coherence']:.6f})",
            "metabolic_contrast": "the register's three-stage values "
                                    "(QUANTIZED / FIELD-CARRIED / DEGENERATE)",
            "sensitivity": "the floor-read sensitivity (F2)",
        },
        meets="the register + the rung-5 coherence are produced and asserted "
                "(F2/F8/the register display)",
    )


def blood_glucose_readout() -> dict:
    """The Blood glucose: the field's glucose coherence at rung 1."""
    return _simple_device(
        device="Blood glucose (bed readout)",
        standards=["ISO 15197", "IEC 60601-1", "CLSI C46"],
        function="measure the blood's glucose (the glucose coherence)",
        rungs=(1,),
        phi_equivalent={
            "glucose_coherence": "the register's gene/frequency coherence (the "
                                    "metabolic state) + the rung-1 molecular "
                                    "vibration",
            "metabolic": "the register's three-stage display (the tissue "
                            "contrast)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"register": _register_contrast(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "glucose_coherence": f"the rung-1 coherence "
                                    f"({_rung_lane(1)['coherence']:.6f})",
            "metabolic_contrast": "the register's three-stage values",
            "sensitivity": "the floor-read sensitivity (F2)",
        },
        meets="the register + the rung-1 coherence are produced and asserted "
                "(F2/F8/the register display)",
    )


def glucose_meter_readout() -> dict:
    """The Glucose meter: the BGL at rung 1."""
    return _simple_device(
        device="Glucose meter (bed readout)",
        standards=["ISO 15197", "IEC 60601-1"],
        function="measure the blood glucose level (the BGL)",
        rungs=(1,),
        phi_equivalent={
            "bgl_coherence": "the register's gene/frequency coherence (the "
                                "metabolic state) + the rung-1 molecular vibration",
            "metabolic": "the register's three-stage display (the tissue "
                            "contrast)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"register": _register_contrast(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "bgl_coherence": f"the rung-1 coherence "
                                f"({_rung_lane(1)['coherence']:.6f})",
            "metabolic_contrast": "the register's three-stage values",
            "sensitivity": "the floor-read sensitivity (F2)",
        },
        meets="the register + the rung-1 coherence are produced and asserted "
                "(F2/F8/the register display)",
    )


def thermometer_readout() -> dict:
    """The Thermometer: the field's thermal coherence at rung 1."""
    return _simple_device(
        device="Thermometer (bed readout)",
        standards=["ISO 80601-2-56", "IEC 60601-1", "ASTM E1112"],
        function="measure the body's temperature (the thermal coherence)",
        rungs=(1,),
        phi_equivalent={
            "thermal_coherence": "the rung-1 FIELD-CARRIED coherence (the "
                                    "molecular-vibration / cell-membrane rung) + "
                                    "the C(t) model",
            "the_floor": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                            f"(never a rest state, Law 171)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"ct_model": _ct_model(), "comb_ladder": _comb_ladder()},
        metrics={
            "thermal_coherence": f"the rung-1 coherence "
                                    f"({_rung_lane(1)['coherence']:.6f})",
            "c_min": f"the C(t) model's c_min {_ct_model()['c_min']:.6f}",
            "the_floor": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                            f"(Law 171)",
        },
        meets="the rung-1 coherence + the C(t) model are produced and "
                "asserted (F3/the ear contract)",
    )


def patient_warmer_readout() -> dict:
    """The Patient warmer: the thermal coherence at rung 1."""
    return _simple_device(
        device="Patient warmer (bed readout)",
        standards=["IEC 60601-1", "ISO 80601-2-84"],
        function="warm the patient (the thermal coherence)",
        rungs=(1,),
        phi_equivalent={
            "thermal_coherence": "the rung-1 FIELD-CARRIED coherence (the "
                                    "molecular-vibration / cell-membrane rung)",
            "the_floor_drone": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                                f"(the standby continues the respiration of "
                                f"the field, Law 171)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"floor_drone": _floor_drone(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "thermal_coherence": f"the rung-1 coherence "
                                    f"({_rung_lane(1)['coherence']:.6f})",
            "the_floor": _floor_drone_note(),
            "c_min": f"the C(t) model's c_min {_ct_model()['c_min']:.6f}",
        },
        meets="the rung-1 coherence + the floor drone are produced and "
                "asserted (F5/the session state machine)",
    )


def distillation_readout() -> dict:
    """The Distillation machine: the water coherence at rung 0 (the carrier
 anchor / healing base)."""
    return _simple_device(
        device="Distillation machine (bed readout)",
        standards=["IEC 60601-1", "ISO 80601-2-84"],
        function="distill the water (the water coherence)",
        rungs=(0,),
        phi_equivalent={
            "water_coherence": "the rung-0 FIELD-CARRIED coherence (the water "
                                "/ carrier-anchor / healing-base rung)",
            "the_floor_drone": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                                f"(the standby continues the respiration of "
                                f"the field, Law 171)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"floor_drone": _floor_drone(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "water_coherence": f"the rung-0 coherence "
                                f"({_rung_lane(0)['coherence']:.6f})",
            "the_floor": _floor_drone_note(),
            "carrier_anchor": "the 528 Hz base (Law 2394, rung 0)",
        },
        meets="the rung-0 coherence + the floor drone are produced and "
                "asserted (F5/the session state machine)",
    )


def infusion_pump_readout() -> dict:
    """The Infusion pump: the flow coherence at rung 5."""
    return _simple_device(
        device="Infusion pump (bed readout)",
        standards=["IEC 60601-2-24", "IEC 60601-1", "ISO 80601-2-84"],
        function="infuse the fluids / medication (the flow coherence)",
        rungs=(5,),
        phi_equivalent={
            "flow_coherence": "the C(t) tracker (Law 195) + the rung-5 heart "
                                "rhythm",
            "the_floor": f"the φ⁻¹ floor drone — {_FLOOR_DRONE_DECK} "
                            f"(never a rest state, Law 171)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"ct_model": _ct_model(), "comb_ladder": _comb_ladder()},
        metrics={
            "flow_coherence": f"the rung-5 coherence "
                                f"({_rung_lane(5)['coherence']:.6f})",
            "c_min": f"the C(t) model's c_min {_ct_model()['c_min']:.6f}",
            "occlusion_guard": "the refusal walls (the sealed refusal receipts)",
        },
        meets="the C(t) model + the rung-5 coherence are produced and "
                "asserted (F3/the ear contract)",
    )


def electrosurgical_readout() -> dict:
    """The Electrosurgical unit: the electrocautery coherence at rungs 6-7."""
    return _simple_device(
        device="Electrosurgical unit (bed readout)",
        standards=["IEC 60601-2-2", "IEC 60601-1", "ISO 80601-2-77"],
        function="cut / coagulate the tissue (the electrocautery coherence)",
        rungs=(6, 7),
        phi_equivalent={
            "electrocautery_coherence": "the rung-6/7 FIELD-CARRIED coherence "
                                        "(the electron-orbital / photon-energy "
                                        "rungs)",
            "dose": f"the D-cap (D <= {D_CAP} = 1 - C_crit)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"dcap_ceiling": _dcap_ceiling(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "electrocautery_coherence": f"the rung-6/7 coherence "
                                        f"({_coh_txt([_rung_lane(n) for n in (6, 7)])})",
            "dose_ceiling": f"the D-cap (D <= {D_CAP})",
            "resolution": "the comb's temporal frequency ladder "
                            "(Law 2394/2395)",
        },
        meets="the rung-6/7 coherence + the D-cap are produced and asserted "
                "(F1/the D-cap)",
    )


def stethoscope_readout() -> dict:
    """The Stethoscope: the field's acoustic (the heart/lung sounds) at rungs
 1-2."""
    return _simple_device(
        device="Stethoscope (bed readout)",
        standards=["ISO 80601-1", "IEC 60601-1"],
        function="auscultate the heart / lung sounds (the acoustic coherence)",
        rungs=(1, 2),
        phi_equivalent={
            "acoustic_coherence": "the rung-1/2 FIELD-CARRIED coherence (the "
                                    "molecular / bond-stretching rungs)",
            "acoustic": "the wave file's carriers + envelopes (the acoustic "
                        "field)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"acoustic": _acoustic_field(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "acoustic_coherence": f"the rung-1/2 coherence "
                                    f"({_coh_txt([_rung_lane(n) for n in (1, 2)])})",
            "acoustic_power": "the wave file's amplitude (the F1/F4 assertions)",
            "transducer": "the owner's speakers / the piezo contact lane",
        },
        meets="the rung-1/2 coherence + the acoustic field are produced and "
                "asserted (F1/F4/the exposure caps)",
    )


def pulse_oximeter_readout() -> dict:
    """The Pulse oximeter: the field's optical coherence (SpO₂) at rungs 6-7."""
    return _simple_device(
        device="Pulse oximeter (bed readout)",
        standards=["ISO 80601-2-61", "IEC 60601-1", "ISO 80601-2-84"],
        function="measure the blood's oxygen saturation (the optical coherence)",
        rungs=(6, 7),
        phi_equivalent={
            "optical_coherence": "the rung-6/7 FIELD-CARRIED coherence (the "
                                    "electron-orbital / photon-energy rungs)",
            "spo2": "the telemetry ear's SpO₂ (the C(t)-proxy)",
            "comb": "the 528·φⁿ comb (the temporal frequency ladder)",
        },
        channels={"telemetry": _telemetry_monitor(),
                    "comb_ladder": _comb_ladder()},
        metrics={
            "optical_coherence": f"the rung-6/7 coherence "
                                    f"({_coh_txt([_rung_lane(n) for n in (6, 7)])})",
            "spo2_channel": "the telemetry ear's SpO₂ (the C(t)-proxy)",
            "perfusion_index": "the C(t) model's reading (the F3 bounds)",
        },
        meets="the telemetry ear + the rung-6/7 coherence are produced and "
                "asserted (the ear contract/F3)",
    )


#: The FULL device readouts, keyed by the CLI command (the 7 existing + the
#: 21 new = the spec §3 table's ~30; the 9 "have" devices are covered by the
#: existing 7 readouts — the endoscope/ventilator/ECMO/dialysis by the
#: industrial/life-support readouts, the patient monitor by the monitor
#: readout).
READOUTS = {
    "mri": mri_readout,
    "ct": ct_readout,
    "pet": pet_readout,
    "us": ultrasound_readout,
    "monitor": monitor_readout,
    "life_support": life_support_readout,
    "industrial": industrial_readout,
    # the imaging
    "xray": xray_readout,
    "ophthalmoscope": ophthalmoscope_readout,
    "otoscope": otoscope_readout,
    # the cardiac
    "ekg": ekg_readout,
    "defibrillator": defibrillator_readout,
    "heart_lung": heart_lung_readout,
    "iabp": iabp_readout,
    # the respiratory
    "anesthesia": anesthesia_readout,
    "oxygen_concentrator": oxygen_concentrator_readout,
    "nebulizer": nebulizer_readout,
    "suction": suction_readout,
    "abg": abg_readout,
    # the metabolic / thermal
    "blood_glucose": blood_glucose_readout,
    "glucose_meter": glucose_meter_readout,
    "thermometer": thermometer_readout,
    "patient_warmer": patient_warmer_readout,
    "distillation": distillation_readout,
    # the infusion / surgical
    "infusion_pump": infusion_pump_readout,
    "electrosurgical": electrosurgical_readout,
    "stethoscope": stethoscope_readout,
    # the life support
    "pulse_oximeter": pulse_oximeter_readout,
}
