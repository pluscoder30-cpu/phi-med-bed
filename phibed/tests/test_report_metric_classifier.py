# phibed/tests/test_report_metric_classifier.py
# -*- coding: utf-8 -*-
"""The report's metric classifier: every metric key's (stage, law) is DECLARED.

The audit's hole: the classifier matched first-substring-wins, so a short needle
hid a longer, more specific key — CT ``high_contrast_resolution`` read the
register's Law 195 instead of the comb ladder (Law 2394/2395); MRI
``slice_thickness_position`` read 3D-008 via the ``ti`` in ``position``; the
nebulizer / IABP read 3D-008; ``suv_equivalent`` fell through to the default;
the generic ``coherence`` needle hid the specific coherence laws. The
classifier now matches EXACT keys first, then substrings by DESCENDING needle
length. This test pins the INTENDED table and asserts NO key falls through to
the default (a metric is never printed bare).
"""
from __future__ import annotations

import functools

from phibed.readouts import READOUTS
from phibed.report import (
 PHI_GROUND_STAGE, _DEFAULT_STAGE_LAW, _metric_stage_law)

#: The INTENDED (stage, law) for EVERY metric key the readouts carry. This is
#: the spec: the implementation must equal it, key for key.
INTENDED: dict[str, tuple[str, str]] = {
 # -- the MRI -------------------------------------------------------------
 "snr_equivalent": ("QUANTIZED", "Law 2394/2395 (the comb invariant, F1)"),
 "uniformity_equivalent": ("QUANTIZED", "F4 (the floor purity)"),
 "resolution_equivalent": ("QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
 "geometric_accuracy_equivalent": ("FIELD-CARRIED", "05 §4 (the wave-ear readback, S11)"),
 "slice_thickness_position": ("QUANTIZED", "the field's spatial resolution (no z-axis claimed)"),
 "low_contrast_detectability": (PHI_GROUND_STAGE, "Law 171 (a floor, never zero)"),
 # -- the CT --------------------------------------------------------------
 "dose_check": ("QUANTIZED", "3D-008 (D <= 1 - C_crit)"),
 "ct_number_equivalent": ("QUANTIZED", "the field's coherence value per voxel"),
 "uniformity": ("QUANTIZED", "F4 (the floor purity)"),
 "high_contrast_resolution": ("QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
 # -- the PET/SPECT -------------------------------------------------------
 "suv_equivalent": ("FIELD-CARRIED", "Law 195 (the register's three-stage values)"),
 "sensitivity_equivalent": (PHI_GROUND_STAGE, "F2 (the floor-read sensitivity)"),
 "resolution": ("QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
 # -- the ultrasound ------------------------------------------------------
 "ti_equivalent": ("QUANTIZED", "3D-008 (the time-averaged intensity ceiling)"),
 "mi_equivalent": ("QUANTIZED", "3D-008 (the duty-gated burst)"),
 "acoustic_power": ("QUANTIZED", "the wave file's amplitude (the F1/F4 assertions)"),
 # -- the patient monitor -------------------------------------------------
 "accuracy_equivalent": ("FIELD-CARRIED", "Law 206 (the C(t)-proxy within (C_crit, 1.0])"),
 "alarm_response": ("FIELD-CARRIED", "the refusal walls (the sealed refusal receipts)"),
 # -- the life support ----------------------------------------------------
 "coherence_maintenance": ("FIELD-CARRIED", "Law 195 (life = coherence maintenance above C_crit)"),
 "the_floor": (PHI_GROUND_STAGE, "Law 171 (the phi-ground, never zero)"),
 # -- the industrial machines ---------------------------------------------
 "flatness_symmetry": ("QUANTIZED", "Law 2394/2395 (the comb invariant, F1)"),
 "motion_safety": ("FIELD-CARRIED", "Law 242 (q < phi^-1)"),
 "internal_resolution": ("QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
 # -- the X-ray -----------------------------------------------------------
 "emission_absorption_coherence": ("FIELD-CARRIED", "Laws 2396/2397/2398 (the emission/absorption)"),
 "dose_ceiling": ("QUANTIZED", "3D-008 (D <= 1 - C_crit)"),
 # -- the Ophthalmoscope --------------------------------------------------
 "ocular_coherence": ("FIELD-CARRIED", "Law 2394/2395 (the ocular coherence)"),
 "geometric_accuracy": ("FIELD-CARRIED", "05 §4 (the wave-ear readback, S11)"),
 # -- the Otoscope --------------------------------------------------------
 "aural_coherence": ("FIELD-CARRIED", "Law 2394/2395 (the aural coherence)"),
 # -- the EKG/ECG ---------------------------------------------------------
 "cardiac_coherence": ("FIELD-CARRIED", "Law 195 (the cardiac coherence)"),
 "hrv_coherence_band_hz": ("FIELD-CARRIED", "Law 206 (the HRV band)"),
 "alarm_integrity": ("FIELD-CARRIED", "the refusal walls (the sealed refusal receipts)"),
 # -- the Defibrillator ---------------------------------------------------
 "re_coherence": ("FIELD-CARRIED", "Law 195 (the reading restored above C_crit)"),
 "energy_ceiling": ("QUANTIZED", "3D-008 (the energy-deposition budget)"),
 # -- the Heart-lung machine ----------------------------------------------
 "cardiopulmonary_coherence": ("FIELD-CARRIED", "Law 195 (the cardiopulmonary coherence)"),
 "c_min": ("FIELD-CARRIED", "Law 206 (the bounded saturating C(t) model)"),
 # -- the Intra-aortic balloon pump ---------------------------------------
 "cardiac_assist_coherence": ("FIELD-CARRIED", "Law 195 (the cardiac assist coherence)"),
 "counterpulsation": ("FIELD-CARRIED", "Law 206 (the C(t) beat; the F3 bounds)"),
 # -- the Anesthesia machine ----------------------------------------------
 "anesthetic_coherence": ("FIELD-CARRIED", "Law 206 (the consciousness level)"),
 "consciousness_target": ("FIELD-CARRIED", "Law 206 (the consciousness level)"),
 "c_max": ("FIELD-CARRIED", "Law 206 (the bounded saturating C(t) model)"),
 # -- the Oxygen concentrator ---------------------------------------------
 "o2_coherence": ("FIELD-CARRIED", "Law 195 (the O2 coherence)"),
 "spo2_channel": ("FIELD-CARRIED", "Law 195 (the C(t)-proxy)"),
 "flow": ("FIELD-CARRIED", "Law 206 (the C(t) reading)"),
 # -- the Nebulizer -------------------------------------------------------
 "aerosol_coherence": ("FIELD-CARRIED", "Law 2394/2395 (the aerosol coherence)"),
 "particle_size": ("QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
 # -- the Suction pump ----------------------------------------------------
 "aspiration_coherence": ("FIELD-CARRIED", "Law 2394/2395 (the aspiration coherence)"),
 # -- the Blood gas (ABG) -------------------------------------------------
 "blood_gas_coherence": ("FIELD-CARRIED", "Law 195 (the blood-gas coherence)"),
 "metabolic_contrast": ("FIELD-CARRIED", "Law 195 (the register's three-stage values)"),
 "sensitivity": (PHI_GROUND_STAGE, "F2 (the floor-read sensitivity)"),
 # -- the Blood glucose ---------------------------------------------------
 "glucose_coherence": ("FIELD-CARRIED", "Law 195 (the glucose coherence)"),
 # -- the Glucose meter ----------------------------------------------------
 "bgl_coherence": ("FIELD-CARRIED", "Law 195 (the BGL coherence)"),
 # -- the Thermometer / the Patient warmer --------------------------------
 "thermal_coherence": ("FIELD-CARRIED", "Law 206 (the thermal coherence)"),
 # -- the Distillation machine --------------------------------------------
 "water_coherence": ("FIELD-CARRIED", "Law 2394/2395 (the water/carrier-anchor rung)"),
 "carrier_anchor": ("QUANTIZED", "Law 2394 (rung 0, the 528 Hz base)"),
 # -- the Infusion pump ---------------------------------------------------
 "flow_coherence": ("FIELD-CARRIED", "Law 195 (the flow coherence)"),
 "occlusion_guard": ("FIELD-CARRIED", "the refusal walls (the sealed refusal receipts)"),
 # -- the Electrosurgical unit --------------------------------------------
 "electrocautery_coherence": ("FIELD-CARRIED", "Law 2394/2395 (the electrocautery coherence)"),
 # -- the Stethoscope -----------------------------------------------------
 "acoustic_coherence": ("FIELD-CARRIED", "Law 249 (the beat in the air/body)"),
 "transducer": ("QUANTIZED", "the owner's speakers / the piezo contact lane"),
 # -- the Pulse oximeter --------------------------------------------------
 "optical_coherence": ("FIELD-CARRIED", "Law 2394/2395 (the optical coherence)"),
 "perfusion_index": ("FIELD-CARRIED", "Law 206 (the C(t) reading)"),
}


@functools.lru_cache(maxsize=None)
def _metric_keys() -> frozenset:
 """Every metric key the readouts carry (computed ONCE — the MRI/CT run the
 2000-step FDTD)."""
 keys: set = set()
 for fn in READOUTS.values():
  keys |= set(fn()["metrics"])
 return frozenset(keys)


def test_every_metric_key_matches_the_intended_table():
 """Every metric key's (stage, law) equals the intended table; NO key falls
 through to the default (a metric is never printed bare)."""
 keys = _metric_keys()
 assert keys, "no metric keys found"
 missing = sorted(keys - set(INTENDED))
 assert not missing, f"metric keys missing from the intended table: {missing}"
 for key in sorted(keys):
  assert _metric_stage_law(key) == INTENDED[key], key
  assert _metric_stage_law(key) != _DEFAULT_STAGE_LAW, key


def test_the_intended_table_declares_no_orphan_keys():
 """The intended table is exactly the readouts' metric keys — no dead rows."""
 assert set(INTENDED) == set(_metric_keys())


def test_the_floor_reads_the_phi_ground_never_the_degenerate_limit():
 """The floor is the φ-ground (Law 171, never zero) — the OPPOSITE of the
 classic degenerate limit (the zero is the misread)."""
 assert PHI_GROUND_STAGE != "THE CLASSIC DEGENERATE LIMIT"
 for key in ("the_floor", "low_contrast_detectability", "sensitivity",
    "sensitivity_equivalent"):
  assert _metric_stage_law(key)[0] == PHI_GROUND_STAGE, key


def test_the_previously_shadowed_keys_read_their_own_law():
 """The exact keys the audit named read their OWN (stage, law), never a
 shorter needle's."""
 assert _metric_stage_law("high_contrast_resolution") == (
  "QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)")
 assert _metric_stage_law("slice_thickness_position") == (
  "QUANTIZED", "the field's spatial resolution (no z-axis claimed)")
 assert _metric_stage_law("suv_equivalent") == INTENDED["suv_equivalent"]
 assert _metric_stage_law("counterpulsation") == INTENDED["counterpulsation"]
 assert _metric_stage_law("cardiac_coherence") == (
  "FIELD-CARRIED", "Law 195 (the cardiac coherence)")
 assert _metric_stage_law("ocular_coherence") == (
  "FIELD-CARRIED", "Law 2394/2395 (the ocular coherence)")
 assert _metric_stage_law("emission_absorption_coherence") == (
  "FIELD-CARRIED", "Laws 2396/2397/2398 (the emission/absorption)")
