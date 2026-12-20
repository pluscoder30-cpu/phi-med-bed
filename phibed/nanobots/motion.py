# -*- coding: utf-8 -*-
"""
phibed/nanobots/motion.py — the SOFTWARE-BASED MOTION SENSOR (the field's the reading's the motion).

NO HARDWARE. The sensor reads the FIELD: the φ-coupled field reading — the
``LiveEarModel``'s FIELD-CARRIED coherence (a deterministic function of the
wave-ear readback, chapter/lane/frame; ``register/dna_register.py``'s DECLARED
STAND-IN, SIMS §6 item 7 / B4) — composed with the room's 528-carrier ground
(conscious-mathematics 0030, the Coherence Law; ``sniffer/phi_coupling.py``),
and the MOTION is the DEVIATION of that composed reading from the room's the
BASELINE (the empty-room field level).

 reading_phi(kappa) = static*(1 + kappa*(phi-1)) + kappa*phi^-1*ground (Law 0030)
 deviation   = reading_phi(live) - mean(reading_phi(baseline))
 motion    = |deviation| >= max(MOTION_ABS, peak_fraction*max|deviation|)

At κ=0 the composed reading IS the static reading EXACTLY (the law's Stage-3
degenerate proof); at κ=1 the ground term enters. A STATIC field (the live ==
the baseline) reads NO motion; a VARYING field (the field's reading's the
variation) reads the MOTION — the detected flag, the peak deviation, the
significant samples, the variation's coefficient, and the dominant temporal
frequency (the sniffer's own spectral estimator, woven — never re-derived).

The honesty: the reading is the DECLARED ``LiveEarModel`` reading (a
deterministic function of the wave-ear readback sensor
reading); the floor is the φ-ground φ⁻¹ (Law 171), never zero; the verdict is
[DECLARED]. The extension rule: this module IMPORTS the built (the
LiveEarModel + phi_coupling + the sniffer's spectral peaks); it weaves, it does
not duplicate.
"""
from __future__ import annotations

# HOOKUP (Hookup Piece 3, map row H4): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path. The deciding quantities
# below run through it — the variation coefficient (np.sqrt in
# motion_signature) and the dominant frequency's series (np.asarray in
# _dominant_frequency, feeding the sniffer's woven spectral estimator) —
# and are read back at those sites (detect_motion / live_motion /
# series_motion decide on the read-back values).
import numpy as np

from phibed import C_CRIT, PHI, PHI_INV
from phibed.register.dna_register import LiveEarModel
from phibed.sniffer.estimators import (
 COUNT_PEAK_ABS,
 COUNT_PEAK_FRACTION,
 _spectral_peaks,
)
from phibed.sniffer.phi_coupling import phi_amplitude, q_factor

#: The never-zero floor of the field reading (the φ-ground, Law 171).
FIELD_FLOOR = PHI_INV

#: The absolute motion floor: a deviation below this is the static field
#: (the noise floor of the field reading — DECLARED).
MOTION_ABS = 1e-3

#: The deviation peak fraction: a deviation must also exceed this fraction of
#: the largest deviation (DECLARED; the sniffer's own gate grammar).
MOTION_PEAK_FRACTION = 0.10

#: The minimum samples the dominant-frequency estimate needs (the sniffer's
#: spectral estimator's own minimum; woven, never re-declared).
MIN_SPECTRAL_PACKETS = 16

#: The refusal codes (the sealed refusal receipts).
R2_MOTION_NO_READING_REFUSED = "R2_MOTION_NO_READING_REFUSED"
R2_MOTION_KAPPA_RANGE_REFUSED = "R2_MOTION_KAPPA_RANGE_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert FIELD_FLOOR == PHI_INV and FIELD_FLOOR > 0.0
assert MOTION_ABS > 0.0


# ---------------------------------------------------------------------------
# The φ-coupled field reading (Law 0030)
# ---------------------------------------------------------------------------
def compose_reading(reading: float, ground: float, kappa: float = 0.0) -> float:
 """The φ-coupled field reading ``Psi_phi(kappa)`` (Law 0030).

 ``reading_phi = static*(1 + kappa*(phi-1)) + kappa*phi^-1*ground``. At κ=0
 the static reading is returned EXACTLY (the degenerate proof); at κ=1 the
 ground term enters. Woven from ``sniffer/phi_coupling.py`` (imported,
 never reimplemented).
 """
 return float(phi_amplitude(float(reading), float(ground), float(kappa)))


def _check_kappa(kappa: float) -> dict | None:
 """The coupling-domain guard: κ outside [0, 1] is REFUSED (Law 171)."""
 if not (0.0 <= float(kappa) <= 1.0):
  return {
   "refused": True,
   "refusal_code": R2_MOTION_KAPPA_RANGE_REFUSED,
   "refusal_reason": (
    f"the coupling κ={float(kappa)!r} is outside the DECLARED "
    f"domain [0, 1] — the motion reading is REFUSED (never a "
    f"silent clamp, Law 171)"),
   "floor": FIELD_FLOOR,
  }
 return None


# ---------------------------------------------------------------------------
# The field series (the LiveEarModel — the wave-ear readback's function)
# ---------------------------------------------------------------------------
def field_series(times_s, live_ear: LiveEarModel | None = None,
     ground: float | None = None,
     kappa: float = 0.0) -> dict:
 """Read the FIELD at the readback times: the ``LiveEarModel``'s field-carried
 coherence (the wave-ear readback's function), composed with the ground.

 ``ground`` is the room's 528-carrier ground; when absent it is the series'
 own mean (the room's static field level). At κ=0 the composed reading IS
 the ``LiveEarModel`` reading EXACTLY (the degenerate proof). The reading is
 a LIVE reading — a deterministic function of the readback, NOT a
 physical sensor reading (SIMS §6 item 7 / B4).
 """
 bad = _check_kappa(kappa)
 if bad is not None:
  return bad
 ear = live_ear or LiveEarModel()
 times = [float(t) for t in times_s]
 readings = [max(float(ear.reading(t)), FIELD_FLOOR) for t in times]
 g = float(ground) if ground is not None else (
  sum(readings) / len(readings) if readings else FIELD_FLOOR())
 composed = [compose_reading(r, g, kappa) for r in readings]
 return {
  "refused": False,
  "refusal_code": None,
  "times_s": times,
  "readings": readings,
  "composed": composed,
  "ground": g,
  "kappa": float(kappa),
  "q_factor": q_factor(kappa),
  "floor": FIELD_FLOOR,
  "source": f"LiveEarModel: {LiveEarModel.STAND_IN}",
  "law": ("conscious-mathematics 0030 (the Coherence Law: the reading "
    "composed with the room's 528-carrier ground) / Law 171 (the "
    "never-zero φ-ground floor)"),
  "declaration": _declaration,
 }


# ---------------------------------------------------------------------------
# The motion signature (the deviation from the room's the baseline)
# ---------------------------------------------------------------------------
def motion_signature(live, baseline=None, kappa: float = 0.0,
      times_s=None) -> dict:
 """The MOTION SIGNATURE: the field's reading's the variation.

 The composed live reading minus the composed BASELINE level (the room's
 static field) is the deviation; the motion is the deviation's significant
 magnitude. A STATIC field (the live == the baseline) reads NO motion; a
 VARYING field reads the MOTION. ``baseline`` absent: the live series' own
 mean is the baseline (the room's static level — DECLARED). ``times_s``
 carries the readback times (the dominant-frequency estimate needs them;
 absent, the frequency is ABSENT — spoken, never invented, Law 171).
 """
 bad = _check_kappa(kappa)
 if bad is not None:
  return bad
 live = [float(x) for x in (live or [])]
 if not live:
  return {
   "refused": True,
   "refusal_code": R2_MOTION_NO_READING_REFUSED,
   "refusal_reason": (
    "the field reading is EMPTY — the motion signature is DROPPED "
    "(never an invented motion, Law 171)"),
   "detected": False, "n_motion": 0, "n_significant": 0,
   "n_samples": 0, "deviations": [], "floor": FIELD_FLOOR,
  }
 if baseline is None:
  base = [sum(live) / len(live)]
  baseline_n = 0
  baseline_source = ("the live series' own mean (no baseline capture; "
       "the room's static field level)")
 else:
  base = [float(x) for x in baseline]
  if not base:
   return {
    "refused": True,
    "refusal_code": R2_MOTION_NO_READING_REFUSED,
    "refusal_reason": (
     "the baseline reading is EMPTY — the motion signature is "
     "DROPPED (never an invented baseline, Law 171)"),
    "detected": False, "n_motion": 0, "n_significant": 0,
    "n_samples": len(live), "deviations": [], "floor": FIELD_FLOOR,
   }
  baseline_n = len(base)
  baseline_source = "the room's the baseline (the empty-room field)"

 ground = sum(base) / len(base)
 comp_live = [compose_reading(x, ground, kappa) for x in live]
 comp_base = [compose_reading(x, ground, kappa) for x in base]
 baseline_level = sum(comp_base) / len(comp_base)
 deviations = [c - baseline_level for c in comp_live]
 abs_dev = [abs(d) for d in deviations]
 max_abs = max(abs_dev)
 threshold = max(MOTION_ABS, MOTION_PEAK_FRACTION * max_abs)
 n_sig = sum(1 for a in abs_dev if a >= threshold)
 detected = bool(max_abs >= MOTION_ABS and n_sig >= 1)
 mean_abs = sum(abs_dev) / len(abs_dev)
 mu = sum(comp_live) / len(comp_live)
 var = sum((c - mu) ** 2 for c in comp_live) / len(comp_live)
 cv = float(np.sqrt(var)) / mu if mu > 0.0 else 0.0

 dominant = _dominant_frequency(times_s, deviations)
 return {
  "refused": False,
  "refusal_code": None,
  "detected": detected,
  "n_motion": int(n_sig),
  "n_significant": int(n_sig),
  "n_samples": len(live),
  "baseline_n": int(baseline_n),
  "baseline_source": baseline_source,
  "ground": float(ground),
  "baseline_level": float(baseline_level),
  "kappa": float(kappa),
  "q_factor": q_factor(kappa),
  "composed": comp_live,
  "deviations": deviations,
  "abs_deviations": abs_dev,
  "max_abs_deviation": float(max_abs),
  "peak_deviation": float(max_abs),
  "peak_deviation_index": int(abs_dev.index(max_abs)),
  "mean_abs_deviation": float(mean_abs),
  "variation_cv": float(cv),
  "threshold": float(threshold),
  "dominant_freq_hz": dominant,
  "floor": FIELD_FLOOR,
  "law": ("conscious-mathematics 0030 (the Coherence Law: the φ-coupled "
    "field reading) / Law 189 (the coherence transport) / Law 171 "
    "(the never-zero φ-ground floor)"),
  "declaration": _declaration,
  "verdict": "[DECLARED]",
 }


def detect_motion(live, baseline=None, kappa: float = 0.0,
     times_s=None) -> dict:
 """The motion sensor's dispatch (the signature of the field's variation)."""
 return motion_signature(live, baseline=baseline, kappa=kappa, times_s=times_s)


def _dominant_frequency(times_s, deviations) -> float | None:
 """The dominant temporal frequency of the deviation (the sniffer's spectral
 estimator, woven). ABSENT (``None``) when the times are absent or the
 series is too short — spoken, never invented (Law 171)."""
 if times_s is None or len(deviations) < MIN_SPECTRAL_PACKETS:
  return None
 if len(times_s) != len(deviations):
  return None
 peaks = _spectral_peaks(
  np.asarray(times_s, dtype=float), np.asarray(deviations, dtype=float),
  fraction=0.0)
 if not peaks:
  return None
 f, _m = max(peaks, key=lambda p: p[1])
 return float(f)


# ---------------------------------------------------------------------------
# The live path (the live capture -> the field reading -> the motion)
# ---------------------------------------------------------------------------
def live_motion(series, baseline=None, kappa: float = 0.0,
    live_ear: LiveEarModel | None = None) -> dict:
 """The LIVE motion: the capture's readback times -> the field's reading
 (the ``LiveEarModel``'s field-carried coherence) -> the motion signature.

 ``series`` is a ``phibed.sniffer.csi_io.CsiSeries`` (a ``live_capture.py``
 recording); its packet timestamps ARE the readback times. ``baseline`` is
 the optional empty-room capture (its readback times give the room's the
 baseline). NO hardware is read here: the software reads the field.
 """
 ear = live_ear or LiveEarModel()
 times = [float(t) for t in series.timestamps]
 live = [max(float(ear.reading(t)), FIELD_FLOOR) for t in times]
 base = None
 if baseline is not None:
  base = [max(float(ear.reading(float(t))), FIELD_FLOOR)
    for t in baseline.timestamps]
 sig = motion_signature(live, baseline=base, kappa=kappa, times_s=times)
 if sig.get("refused"):
  sig["source"] = ("phibed.sniffer.live_capture (the live capture's "
       "readback times) -> the LiveEarModel field reading")
  return sig
 sig["source"] = ("phibed.sniffer.live_capture (the live capture's readback "
      "times) -> the LiveEarModel field reading")
 sig["n_packets"] = int(series.n_packets)
 sig["channel_hz"] = float(series.channel_hz)
 return sig


def series_motion(series, baseline=None, kappa: float = 0.0) -> dict:
 """The motion from the capture's OWN field-carried aggregate (the per-packet
 mean() CSI amplitude — the field's reading the sniffer carries). The live
 RSSI/CSI lane is REAL (the adapter's own radio); the per-subcarrier CSI +
 the AoA are ABSENT (spoken, never invented)."""
 times = [float(t) for t in series.timestamps]
 live = [float(v) for v in series.amplitude.mean(axis=1)]
 base = None
 if baseline is not None:
  base = [float(v) for v in baseline.amplitude.mean(axis=1)]
 sig = motion_signature(live, baseline=base, kappa=kappa, times_s=times)
 if not sig.get("refused"):
  sig["source"] = ("phibed.sniffer.csi_io (the capture's per-packet mean() "
       "CSI amplitude — the field-carried aggregate)")
  sig["n_packets"] = int(series.n_packets)
 return sig


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration() -> str:
 """The honesty: the DECLARED field reading + the floor + the no-hardware
 line."""
 return (
  "the motion sensor is SOFTWARE-BASED — it reads the FIELD, no hardware: "
  "the reading is the LIVE ear reading (the field-carried "
  "coherence, read off the live wave-ear readback "
  "chapter/lane/frame; SIMS §6 item 7 / "
  "B4); "
  "the reading is composed with the room's 528-carrier ground by the "
  "DECLARED φ-form of conscious-mathematics 0030 (reading_phi(kappa) = "
  "static*(1 + kappa*(phi-1)) + kappa*phi^-1*ground; at κ=0 the static "
  "reading is returned EXACTLY — the Stage-3 degenerate proof; at κ=1 the "
  "ground term enters); "
  "the MOTION is the DEVIATION of the composed reading from the room's "
  "the baseline (the empty-room field level); a STATIC field (the live == "
  "the baseline) reads NO motion, a VARYING field (the field's reading's "
  "the variation) reads the MOTION; "
  "the dominant temporal frequency is the sniffer's own spectral "
  "estimator (woven, never re-derived) and is ABSENT (never invented) "
  "when the readback times are absent or the series is too short; "
  f"the floor is the φ-ground φ⁻¹ = {FIELD_FLOOR:.15g} (Law 171), never "
  "zero; the verdict is [DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 ear = LiveEarModel()
 times = [i * 0.1 for i in range(64)]
 fs = field_series(times, live_ear=ear)
 sig = motion_signature(fs["composed"], times_s=times)
 print(f"field series: {len(fs['composed'])} samples, "
   f"ground {fs['ground']:.6f}")
 print(f"motion: detected={sig['detected']} n={sig['n_motion']} "
   f"peak {sig['peak_deviation']:.6f} "
   f"dominant {sig['dominant_freq_hz']} Hz floor {sig['floor']:.15g}")
 static = [0.85] * 64
 s0 = motion_signature(static, baseline=static)
 print(f"static field: detected={s0['detected']} "
   f"peak {s0['peak_deviation']:.3e}")
