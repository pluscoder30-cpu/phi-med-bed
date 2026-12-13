# -*- coding: utf-8 -*-
"""
phibed/report.py — the readouts' HUMAN + MACHINE readability (the P0 fix B/C).

``phibed report <device>`` renders a console panel: the device's function, its
standards, its verdict, the THREE-STAGE DISPLAY (the register's grammar:
QUANTIZED / FIELD-CARRIED / THE CLASSIC DEGENERATE LIMIT) for the rung lanes +
the register rows, and every metric labelled with its stage + its law + the
verdict. Every number carries its stage + its law + its verdict — a metric is
never printed bare.

``phibed export <device> [--out]`` writes the canonical machine/AI document
``phibed/readout-export-v1``: the schema, the device, the standards, the
readout, the metrics, the declaration, the verdict, the ``readout_sha256``,
the manifest's ``pcm_payload_sha256`` / ``file_sha256``, and the device-battery
row verdicts (PASS/FAIL). Stable + hash-bound, so an AI consumes every
readout the same way.

The device conversion is [PREDICTED] — the rung's coherence, never a physical
sensor claim; the floor is φ⁻¹, never zero (Law 171). The floor-reading
metrics carry their OWN stage label ``THE φ-GROUND (NEVER ZERO)`` — the
OPPOSITE of the classic degenerate limit (the zero is the misread).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

#: The campaign root (phibed/report.py -> 17_PHI_BED_CAMPAIGN); the battery
#: package + the manifest are importable from there.
_CAMPAIGN = Path(__file__).resolve().parents[1]
if str(_CAMPAIGN) not in sys.path:
 sys.path.insert(0, str(_CAMPAIGN))

from phibed.readouts import MANIFEST_PATH, READOUTS, _manifest # noqa: E402

#: The export document's schema (the machine/AI contract).
EXPORT_SCHEMA = "phibed/readout-export-v1"

#: The verdict codes a declaration may carry (the honesty invariant), defined
#: in hardware terms — the bed is the instrument, the model calibrates the
#: field, it never simulates the device:
#:  [VERIFIED]   the loader / the proving test read the file this session.
#:  [PREDICTED]  a falsifiable claim, not yet run.
#:  [DECLARED]   the declared law, map, or constant (the work's standing).
#:  [MEASURED]   the instrument's readback of the field: measured, and sealed
#:                in the receipt chain — the model calibrates the field, never
#:                the device. The verdict on a run.
#: The wider palette ([REAL]/[ABSENT] bare lane siblings; [RECORDED]/[SEALED]/
#: [READBACK]/[CALIBRATED] prose marks) is defined in phibed.campaign.
#: The nanobot mission's heal is the field's coherence restoration (Law 206),
#: so its declaration carries ``[DECLARED]`` — a code, never a bare ``None``.
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]", "[MEASURED]")

#: The register's three-stage columns (the grammar).
THREE_STAGE_COLUMNS = ("QUANTIZED", "FIELD-CARRIED",
      "THE CLASSIC DEGENERATE LIMIT")

#: The floor's OWN stage label (Law 171). The floor is the φ-ground — the
#: OPPOSITE of the classic degenerate limit: the zero is the misread (Law 171:
#: every ground state is φ⁻¹ = 0.6180…, never zero). The register's third
#: column stays the register's grammar; a floor-reading metric carries THIS
#: label, never ``THE CLASSIC DEGENERATE LIMIT``.
PHI_GROUND_STAGE = "THE φ-GROUND (NEVER ZERO)"

#: The report's DECLARED metric classifier.
#:
#: EXACT keys win first: a metric key declared here reads its OWN (stage, law).
#: This is what stops a short needle hiding a longer, more specific key —
#: ``high_contrast_resolution`` reads the comb ladder (Law 2394/2395), never the
#: ``contrast`` needle's Law 195; ``slice_thickness_position`` reads the field's
#: spatial resolution, never the ``ti`` needle's 3D-008; ``suv_equivalent`` /
#: ``counterpulsation`` are declared, never the fallback; the specific
#: ``*_coherence`` keys read their own law, never the generic ``coherence``.
#:
#: The floor-reading keys carry ``PHI_GROUND_STAGE`` (Law 171), never the
#: classic degenerate limit — the floor is the φ-ground, the OPPOSITE of the
#: degenerate limit.
_METRIC_STAGE_LAW_EXACT: dict[str, tuple[str, str]] = {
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

#: The substring fallback for a key NOT declared exactly, sorted by DESCENDING
#: needle length (the longest, most specific needle wins). A metric is never
#: printed bare: an unclassified key falls back to FIELD-CARRIED (the live
#: reading) + the build's computed parts.
_METRIC_STAGE_LAW_SUBSTR: tuple = tuple(sorted(
 (
  ("low_contrast", PHI_GROUND_STAGE, "Law 171 (a floor, never zero)"),
  ("sensitivity", PHI_GROUND_STAGE, "F2 (the floor-read sensitivity)"),
  ("floor", PHI_GROUND_STAGE, "Law 171 (the phi-ground, never zero)"),
  ("coherence", "FIELD-CARRIED", "Law 195 (life = coherence maintenance above C_crit)"),
  ("ct_model", "FIELD-CARRIED", "Law 206 (the bounded saturating C(t) model)"),
  ("cardiopulmonary", "FIELD-CARRIED", "Law 195 (the cardiopulmonary coherence)"),
  ("re_coherence", "FIELD-CARRIED", "Law 195 (the reading restored above C_crit)"),
  ("anesthetic", "FIELD-CARRIED", "Law 206 (the consciousness level)"),
  ("consciousness", "FIELD-CARRIED", "Law 206 (the consciousness level)"),
  ("perfusion", "FIELD-CARRIED", "Law 206 (the C(t) reading)"),
  ("telemetry", "FIELD-CARRIED", "Law 195 (the telemetry C(t)-proxy)"),
  ("wave_ear", "FIELD-CARRIED", "05 §4 (the wave-ear readback, S11)"),
  ("geometric", "FIELD-CARRIED", "05 §4 (the wave-ear readback, S11)"),
  ("signal", "FIELD-CARRIED", "05 §4 (the playback acquisition)"),
  ("register", "FIELD-CARRIED", "Law 195 (the register's gene/frequency coherence)"),
  ("contrast", "FIELD-CARRIED", "Law 195 (the register's three-stage values)"),
  ("metabolic", "FIELD-CARRIED", "Law 195 (the metabolic coherence)"),
  ("blood_gas", "FIELD-CARRIED", "Law 195 (the blood-gas coherence)"),
  ("glucose", "FIELD-CARRIED", "Law 195 (the glucose coherence)"),
  ("thermal", "FIELD-CARRIED", "Law 206 (the thermal coherence)"),
  ("aerosol", "FIELD-CARRIED", "Law 2394/2395 (the aerosol coherence)"),
  ("aspiration", "FIELD-CARRIED", "Law 2394/2395 (the aspiration coherence)"),
  ("cardiac", "FIELD-CARRIED", "Law 195 (the cardiac coherence)"),
  ("c_min", "FIELD-CARRIED", "Law 206 (the bounded saturating C(t) model)"),
  ("c_max", "FIELD-CARRIED", "Law 206 (the bounded saturating C(t) model)"),
  ("flow", "FIELD-CARRIED", "Law 206 (the C(t) reading)"),
  ("spo2", "FIELD-CARRIED", "Law 195 (the C(t)-proxy)"),
  ("hrv", "FIELD-CARRIED", "Law 206 (the HRV band)"),
  ("water", "FIELD-CARRIED", "Law 2394/2395 (the water/carrier-anchor rung)"),
  ("aural", "FIELD-CARRIED", "Law 2394/2395 (the aural coherence)"),
  ("ocular", "FIELD-CARRIED", "Law 2394/2395 (the ocular coherence)"),
  ("optical", "FIELD-CARRIED", "Law 2394/2395 (the optical coherence)"),
  ("xrf", "FIELD-CARRIED", "Laws 2396/2397/2398 (the emission/absorption)"),
  ("emission", "FIELD-CARRIED", "Laws 2396/2397/2398 (the emission/absorption)"),
  ("alarm", "FIELD-CARRIED", "the refusal walls (the sealed refusal receipts)"),
  ("occlusion", "FIELD-CARRIED", "the refusal walls (the sealed refusal receipts)"),
  ("motion", "FIELD-CARRIED", "Law 242 (q < phi^-1)"),
  ("uniformity", "QUANTIZED", "F4 (the floor purity)"),
  ("flatness", "QUANTIZED", "Law 2394/2395 (the comb invariant, F1)"),
  ("high_contrast", "QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
  ("ct_number", "QUANTIZED", "the field's coherence value per voxel"),
  ("envelope", "QUANTIZED", "3D-008 (the playback-gain envelope)"),
  ("resolution", "QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
  ("comb", "QUANTIZED", "Law 2394/2395 (the geometric 528·phi^n ladder)"),
  ("ladder", "QUANTIZED", "Law 2394/2395 (the geometric 528·phi^n ladder)"),
  ("snr", "QUANTIZED", "Law 2394/2395 (the comb invariant, F1)"),
  ("beam", "QUANTIZED", "Law 2394/2395 (the comb invariant)"),
  ("dcap", "QUANTIZED", "3D-008 (D <= 1 - C_crit)"),
  ("dose", "QUANTIZED", "3D-008 (D <= 1 - C_crit)"),
  ("energy", "QUANTIZED", "3D-008 (the energy-deposition budget)"),
  ("duty", "QUANTIZED", "05 §3 (the 100 ms drive + 900 ms read window)"),
  ("gain", "QUANTIZED", "3D-008 (the playback-gain envelope)"),
  ("power", "QUANTIZED", "the wave file's amplitude (the F1/F4 assertions)"),
  ("particle", "QUANTIZED", "Law 2394/2395 (the temporal frequency ladder)"),
  ("carrier", "QUANTIZED", "Law 2394 (rung 0, the 528 Hz base)"),
  ("transducer", "QUANTIZED", "the owner's speakers / the piezo contact lane"),
  ("image", "QUANTIZED", "the field-coherence map (the phi-FDTD voxel grid)"),
  ("spatial", "QUANTIZED", "the field's spatial resolution"),
  ("internal", "FIELD-CARRIED", "Law 2394/2395 (the register + the field view)"),
  ("slice", "QUANTIZED", "the field's spatial resolution (no z-axis claimed)"),
  ("accuracy", "FIELD-CARRIED", "Law 206 (the C(t)-proxy within (C_crit, 1.0])"),
  ("acoustic", "QUANTIZED", "Law 249 (the beat in the air/body)"),
  ("bgl", "FIELD-CARRIED", "Law 195 (the BGL coherence)"),
  ("o2", "FIELD-CARRIED", "Law 195 (the O2 coherence)"),
  ("mi", "QUANTIZED", "3D-008 (the duty-gated burst)"),
  ("ti", "QUANTIZED", "3D-008 (the time-averaged intensity ceiling)"),
 ),
 key=lambda item: len(item[0]),
 reverse=True,
))

#: The fallback stage/law for an unclassified metric (never a bare number).
_DEFAULT_STAGE_LAW = ("FIELD-CARRIED", "the build's computed parts")

#: The console transliteration (the campaign's cp1252 discipline — the panel is
#: readable on ANY console, never a mojibake/crash): the phi-mathematics
#: characters -> their ASCII spellings (``528·φⁿ`` -> ``528*phi^n``,
#: ``φ⁻¹`` -> ``phi^-1``).
_ASCII_MAP = str.maketrans({
 "φ": "phi", # φ
 "Φ": "Phi", # Φ
 "Ψ": "Psi", # Ψ
 "·": "*",  # ·
 "—": "--",  # —
 "–": "-",  # –
 "−": "-",  # − (the minus sign)
 "≥": ">=",  # ≥
 "≤": "<=",  # ≤
 "≠": "!=",  # ≠
 "→": "->",  # →
 "’": "'", # ’
 "‘": "'", # ‘
 "“": '"', # “
 "”": '"', # ”
 "⟨": "<",  # ⟨
 "⟩": ">",  # ⟩
 "ⁿ": "^n",  # ⁿ
 "ᵏ": "^k",  # ᵏ
 "⁻": "^-",  # ⁻
 "¹": "1",  # ¹
 "²": "2",  # ²
 "³": "3",  # ³
 "⁰": "0",  # ⁰
 "₂": "2",  # ₂
 "§": "Sec.", # §
 "×": "x",  # ×
 "µ": "u",  # µ
 "°": "deg",  # °
 "±": "+/-",  # ±
 "≈": "~",  # ≈
 "∞": "inf",  # ∞
})


def _ascii(text: str) -> str:
 """The console-safe (ASCII) spelling of a panel line.

 The explicit map carries the phi-mathematics characters' ASCII spellings
 (``528·φⁿ`` -> ``528*phi^n``); ``backslashreplace`` then guarantees that
 ANY remaining non-ASCII character degrades to a ``\\uXXXX`` escape rather
 than a ``UnicodeEncodeError`` — the panel prints on ANY console (cp1252
 included), never a mojibake/crash.
 """
 return (str(text).translate(_ASCII_MAP)
   .encode("ascii", "backslashreplace").decode("ascii"))


def _metric_stage_law(metric_key: str) -> tuple[str, str]:
 """The (stage, law) a metric's number is read at (the declared mapping).

 EXACT keys win first (a short needle can never hide a longer, more
 specific key); a key not declared exactly falls back to the substring
 needles sorted by DESCENDING needle length (the longest, most specific
 needle wins); an unclassified key falls back to FIELD-CARRIED + the build's
 computed parts — a metric is never printed bare.
 """
 k = str(metric_key).lower()
 exact = _METRIC_STAGE_LAW_EXACT.get(k)
 if exact is not None:
  return exact
 for needle, stage, law in _METRIC_STAGE_LAW_SUBSTR:
  if needle in k:
   return stage, law
 return _DEFAULT_STAGE_LAW


def _wrap(text: str, width: int = 76, indent: str = "  ") -> list[str]:
 """Wrap ``text`` to ``width`` columns (the panel's console width)."""
 words = str(text).split()
 if not words:
  return [""]
 lines, cur = [], ""
 for w in words:
  if cur and len(cur) + 1 + len(w) > width:
   lines.append(cur)
   cur = w
  else:
   cur = f"{cur} {w}".strip()
 if cur:
  lines.append(cur)
 return lines


def _fmt_number(value: float) -> str:
 """A float rendered without collapsing a sub-1e-6 magnitude to ``0.000000``.

 The floor is never zero (Law 171); a tiny magnitude (the lane's
 ``COHERENCE_FLOOR = 1e-300``) must read its true value, never the visually
 zero ``0.000000``. Magnitudes below 1e-6 read in scientific notation; a
 true zero reads ``0.000000``.
 """
 v = float(value)
 if v != 0.0 and abs(v) < 1e-6:
  return f"{v:.6g}"
 return f"{v:.6f}"


def _fmt(value) -> str:
 """A compact, console-safe rendering of a value (dicts/lists flattened)."""
 if isinstance(value, bool):
  return "true" if value else "false"
 if isinstance(value, float):
  return _fmt_number(value)
 if isinstance(value, (int, str)) or value is None:
  return str(value)
 if isinstance(value, dict):
  return json.dumps(value, ensure_ascii=True, default=str, sort_keys=True)
 if isinstance(value, (list, tuple)):
  return ", ".join(_fmt(v) for v in value)
 return str(value)


def _register_rows(readout: dict) -> list[dict]:
 """The register's three-stage rows carried by a readout (if any)."""
 for key in ("tissue_contrast", "metabolic", "internal", "register"):
  block = readout.get(key)
  if isinstance(block, dict) and isinstance(block.get("tissue_contrast"), list):
   return block["tissue_contrast"]
 return []


def _verdict(declaration: str) -> str | None:
 """The verdict code the declaration carries (the honesty invariant)."""
 for code in VERDICT_CODES:
  if code in declaration:
   return code
 return None


# ---------------------------------------------------------------------------
# B — the human-readable panel
# ---------------------------------------------------------------------------
def build_report(device_key: str) -> dict:
 """The device's human-readable panel (the three-stage display + the
 standards + the verdict; every metric carries its stage + its law)."""
 if device_key not in READOUTS:
  raise KeyError(
   f"the device {device_key!r} is unknown (choose one of: "
   f"{', '.join(sorted(READOUTS))})")
 r = READOUTS[device_key]()
 verdict = _verdict(r.get("declaration", "")) or "[PREDICTED]"
 lines: list[str] = []
 bar = "=" * 78
 sub = "-" * 78
 lines.append(bar)
 lines.append(f"PHI-BED DEVICE READOUT · {r['device']}")
 lines.append(bar)
 lines.append(f"FUNCTION : {r['function']}")
 lines.append(f"VERDICT : {verdict} — the device conversion is the field's "
     f"coherence at the rung, never a physical sensor claim")
 lines.append(f"STANDARDS : {' · '.join(r['standards'])}")
 if r.get("rungs"):
  lines.append(f"RUNGS  : {', '.join(str(n) for n in r['rungs'])}")
 lines.append(sub)

 # -- the three-stage display (the register's grammar) --------------------
 lines.append("THREE-STAGE DISPLAY (the register's grammar: QUANTIZED / "
     "FIELD-CARRIED /")
 lines.append("THE CLASSIC DEGENERATE LIMIT; every number carries its stage "
     "+ its law)")
 lanes = (r.get("readout") or {}).get("rung_lane") or []
 for lane in lanes:
  q = f"{float(lane['rung_hz']):.6f} Hz (lock)"
  fc = f"{float(lane['coherence']):.6f}"
  cl = f"{float(lane['rung_hz']):.6f}"
  lines.append(f" [rung {lane['rung']}] QUANTIZED {q} | FIELD-CARRIED "
      f"{fc} | CLASSIC {cl}")
  lines.append(f"  law: {lane.get('law')} · floor "
      f"{_fmt_number(lane['floor'])} (never zero, Law 171) · "
      f"{lane.get('stand_in')}")
 for row in _register_rows(r.get("readout") or {}):
  q = row.get("QUANTIZED", "")
  fc = row.get("FIELD-CARRIED", "")
  cl = row.get("THE CLASSIC DEGENERATE LIMIT", "")
  lines.append(f" [register {row.get('target_hz')} Hz] QUANTIZED {q} | "
      f"FIELD-CARRIED {fc} | CLASSIC {cl}")
  genes = ", ".join(row.get("genes", []))
  lines.append(f"  genes: {genes} · source: {row.get('source')}")
 if not lanes and not _register_rows(r.get("readout") or {}):
  lines.append(" (the readout carries no rung lane / register rows — "
      "the field channels are listed under METRICS)")
 lines.append(sub)

 # -- the metrics (stage · law · verdict) ----------------------------------
 lines.append("METRICS (stage · law · verdict)")
 for key, value in r["metrics"].items():
  stage, law = _metric_stage_law(key)
  lines.append(f" {key} [{stage}] {law} {verdict}")
  for ln in _wrap(_fmt(value)):
   lines.append(f"  {ln}")
 lines.append(sub)

 # -- the declaration ------------------------------------------------------
 lines.append("DECLARATION")
 for ln in _wrap(r.get("declaration", "")):
  lines.append(f" {ln}")
 lines.append(bar)
 return {
  "command": "report",
  "device_key": device_key,
  "device": r["device"],
  "verdict": verdict,
  "panel": "\n".join(lines),
 }


# ---------------------------------------------------------------------------
# C — the machine/AI export
# ---------------------------------------------------------------------------
def _device_battery_block(device_key: str) -> dict:
 """The device's corporate-battery row verdicts (PASS/FAIL), if it has one.

 The 21 NEW devices have a per-device battery (``battery.corporate.devices``);
 the 7 existing readouts carry the campaign's F1-F8 + the corporate battery
 instead — the block says so, never a silent pass.
 """
 try:
  from battery.corporate.devices import DEVICE_BATTERIES, run_device_battery
  from battery.corporate_battery import ROWS as CORPORATE_ROWS
 except Exception as exc: # the battery package is absent -> spoken, not invented
  return {"key": None, "pass": None, "row_verdicts": {},
    "error": f"the device batteries are unavailable: {exc}"}
 for key, module in DEVICE_BATTERIES:
  if key == device_key:
   data = run_device_battery(module.SPEC, write=False)
   return {
    "key": key,
    "pass": bool(data["pass"]),
    "n_rows": data["outputs"]["n_rows"],
    "n_pass_rows": data["outputs"]["n_pass_rows"],
    "row_verdicts": data["outputs"]["row_verdicts"],
   }
 return {
  "key": None,
  "pass": None,
  "row_verdicts": {},
  "note": ("the 7 existing readouts have no per-device corporate battery; "
     "they are answered by the campaign's F1-F8 + the corporate "
     f"battery ({CORPORATE_ROWS[0][0]}-{CORPORATE_ROWS[-1][0]})"),
 }


def export_readout(device_key: str, out: str | Path | None = None) -> dict:
 """The canonical ``phibed/readout-export-v1`` document for a device.

 The document is stable (the readout is the build's own computed parts) and
 hash-bound: ``readout_sha256`` is the SHA-256 of the canonical readout JSON
 (the full readout dict — the same value the CLI's WAV-bound device-readout
 receipt seals), and the manifest's ``pcm_payload_sha256`` / ``file_sha256``
 bind the readout to the master.
 """
 if device_key not in READOUTS:
  raise KeyError(
   f"the device {device_key!r} is unknown (choose one of: "
   f"{', '.join(sorted(READOUTS))})")
 r = READOUTS[device_key]()
 man = _manifest()
 readout_sha = hashlib.sha256(
  json.dumps(r, sort_keys=True, default=str).encode("utf-8")
 ).hexdigest()
 doc = {
  "schema": EXPORT_SCHEMA,
  "device_key": device_key,
  "device": r["device"],
  "standards": list(r["standards"]),
  "function": r["function"],
  "phi_equivalent": dict(r["phi_equivalent"]),
  "readout": r["readout"],
  "metrics": dict(r["metrics"]),
  "meets": r["meets"],
  "declaration": r["declaration"],
  "verdict": _verdict(r["declaration"]),
  "rungs": list(r.get("rungs", [])),
  "readout_sha256": readout_sha,
  "pcm_payload_sha256": man.get("pcm_payload_sha256"),
  "file_sha256": man.get("file_sha256"),
  "wave": man.get("file"),
  "device_battery": _device_battery_block(device_key),
 }
 if out is not None:
  path = Path(out)
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_text(json.dumps(doc, indent=2, ensure_ascii=True,
         default=str), encoding="utf-8")
 return doc


__all__ = ["EXPORT_SCHEMA", "THREE_STAGE_COLUMNS", "PHI_GROUND_STAGE",
   "VERDICT_CODES", "build_report", "export_readout"]
