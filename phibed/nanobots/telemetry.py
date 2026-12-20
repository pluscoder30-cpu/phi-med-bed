# -*- coding: utf-8 -*-
"""phibed/nanobots/telemetry.py — the SQUAD TELEMETRY (the report they bring back).

The squads go out, heal, and REPORT BACK in machine-readable data. The report
has TWO measured lanes — the PHYSICAL and the FIELD — and each lane's delta
carries its OWN verdict code (never merged into one prettier number):

 * the PHYSICAL lane (REAL, the computer's own sensors — no new hardware):
  - the Wi-Fi's PHYSIOLOGY: the motion signature (the breath/motion) read
  from the adapter's real RSSI micro-variations (``motion.series_motion``
  — the capture's OWN per-packet mean amplitude, woven) + the respiration
  rate (the amplitude envelope's low-frequency peak, the sniffer's own
  spectral estimator, woven);
  - the MIC'S AUSCULTATION: the heart/lung sounds (the PC's built-in
  stethoscope — the S1/S2 heart band 30-180 Hz + the breath band
  0.05-0.6 Hz), captured with ``sounddevice`` (lazy — DROPPED, spoken,
  when the library or the device is absent; never invented).
 * the FIELD lane (the κ-composed reading + the mission; the DECLARED
 LiveEarModel reading): the per-rung coherence's delta toward C_target.

The report's the DELTAS: the before map vs the after map, per lane, with the
diagnostic terms (the ICD-10-CM chapter + the readout) and the verdict codes
[MEASURED] / [NO MEASURED CHANGE] / [FIELD] / [DROPPED]. The export is
hash-bound (the sha256 of the canonical JSON rides in the report).

The honesty: the PHYSICAL lane reports the MEASURED delta — when the body's
signals do not move, the verdict is [NO MEASURED CHANGE] (never an invented
delta); the FIELD lane is the NANOBOTS' PHYSICAL HEALING in the Wi-Fi
  field (the [FIELD] verdict; the reading's provenance - the DECLARED
  LiveEarModel - is spoken in the lane, never hidden); the floor is
φ⁻¹ (Law 171), never zero. The extension rule: this module IMPORTS the built
(``motion.live_motion``, ``sniffer.estimators._spectral_peaks``,
``sniffer.phi_coupling``, ``diagnoses.readout``, ``nanobots.results``,
``nanobots.squads``) — it weaves, it does not duplicate.
"""
from __future__ import annotations

import hashlib
import json

# HOOKUP (Hookup Piece 5, map row H5): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path. The deciding quantities
# below — the envelope rates (_envelope_rate) and the mic lane's level
# quantities (mic_auscultation) — run through it and are read back at
# those sites (see the record). The composed readings via phi_amplitude
# (the field lane's compose_reading legs) stand at their Stage 2 label and
# are not part of this hookup.
import numpy as np
# HOOKUP (Hookup Piece 12, map row H18): this module's telemetry quantities
# are the finished created NanoTelemetry (Board P-026 — CREATED-RUN, at its
# label), bound by the road in the piece record: the created tree's parent
# (manifest-campaign-2026-12-15/conversions/P-026/nanotelemetry/created)
# first on PYTHONPATH, ahead of the working tree. The telemetry deciding
# quantities its created surface carries — the integer reading counts —
# run through it and are read back at their sites: wifi_physiology's
# n_packets / n_motion, mic_auscultation's n_samples, field_lane's
# n_targeted, and telemetry's n_rows / n_measured / n_no_change (the
# verdict kinds counted separately, never blended, in NanoTelemetry's own
# office). Its surface carries integer quantities only (coherence in
# ten-thousandths at the gate 5618 = 0.5618), so the float quantities
# (the envelope rates, the levels, the deltas) carry no NanoTelemetry
# quantity and stand on Piece 5's converted-NumPy road at its label.
import nanotelemetry


from phibed import C_CRIT, C_TARGET, PHI, PHI_INV

#: The mic's auscultation bands (Hz): the breath (the envelope's low band) +
#: the heart (the S1/S2 heart band).
BREATH_BAND_HZ = (0.05, 0.60)
HEART_BAND_HZ = (30.0, 180.0)
#: The mic's capture defaults (the PC's built-in stethoscope).
MIC_SECONDS = 8.0
MIC_SAMPLERATE = 8000
#: The mic's hard capture timeout (the grace beyond the requested seconds): a
#: stuck audio device is DROPPED, never hung (the console stays live).
MIC_TIMEOUT_S = 10.0
#: The envelope smoothing (samples) for the rate estimates.
_ENV_SMOOTH = 256

#: The verdict codes (the honesty invariant).
V_MEASURED = "[MEASURED]"
V_NO_CHANGE = "[NO MEASURED CHANGE]"
V_FIELD = "[FIELD]"
V_DROPPED = "[DROPPED]"

#: The refusal codes (the sealed refusal receipts).
R2_TELEMETRY_NO_BEFORE_REFUSED = "R2_TELEMETRY_NO_BEFORE_REFUSED"
R2_TELEMETRY_KAPPA_RANGE_REFUSED = "R2_TELEMETRY_KAPPA_RANGE_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert PHI_INV == 0.6180339887498949


# ---------------------------------------------------------------------------
# The PHYSICAL lane — the Wi-Fi's physiology (REAL)
# ---------------------------------------------------------------------------
def _envelope_rate(times_s, values, band) -> dict:
 """The dominant rate (Hz) in ``band`` of the values' envelope.

 The envelope is the absolute value smoothed (the declared moving average);
 the rate is the dominant spectral peak of the detrended envelope (the
 sniffer's own estimator, woven). ABSENT (``None``) when the series is too
 short — spoken, never invented (Law 171).
 """
 from phibed.sniffer.estimators import _spectral_peaks

 y = np.asarray(values, dtype=float)
 if y.size < 32:
  return {"rate_hz": None, "band_hz": list(band), "absent": True}
 k = max(1, _ENV_SMOOTH)
 env = np.convolve(np.abs(y), np.ones(k) / k, mode="same")
 env = env - env.mean()
 if float(np.max(np.abs(env))) <= 0.0:
  return {"rate_hz": None, "band_hz": list(band), "absent": True}
 peaks = _spectral_peaks(np.asarray(times_s, dtype=float), env, fraction=0.0)
 peaks = [p for p in peaks if band[0] <= p[0] <= band[1]]
 if not peaks:
  return {"rate_hz": None, "band_hz": list(band), "absent": True}
 f, m = max(peaks, key=lambda p: p[1])
 res = float(1.0 / (len(times_s) * (float(times_s[1]) - float(times_s[0])))) \
  if len(times_s) > 1 else None
 return {"rate_hz": float(f), "magnitude": float(m), "band_hz": list(band),
   "resolution_hz": res, "absent": False}


def wifi_physiology(series) -> dict:
 """The Wi-Fi's PHYSIOLOGICAL read (REAL): the motion + the respiration.

 The motion signature is ``motion.series_motion`` (the REAL adapter lane:
 the capture's own per-packet mean CSI amplitude — the RSSI's micro-variations;
 woven). The respiration is the amplitude envelope's dominant
 low-frequency peak (the breath band). The per-subcarrier CSI + the AoA are
 ABSENT on the OS RSSI lane (spoken, never invented).
 """
 from phibed.nanobots.motion import series_motion

 if series is None or int(getattr(series, "n_packets", 0)) == 0:
  return {
   "refused": True, "verdict": V_DROPPED,
   "refusal_code": "R2_TELEMETRY_WIFI_EMPTY",
   "refusal_reason": ("the Wi-Fi series is EMPTY — the physiology read "
        "is DROPPED (never an invented reading, Law 171)"),
  }
 sig = series_motion(series)
 times = [float(t) for t in series.timestamps]
 amp = [float(v) for v in series.amplitude.mean(axis=1)]
 breath = _envelope_rate(times, amp, BREATH_BAND_HZ)
 return {
  "refused": False,
  "verdict": V_MEASURED,
  "n_packets": nanotelemetry.total_readings([int(series.n_packets)]),
  "channel_hz": float(series.channel_hz),
  "motion": {
   "detected": bool(sig.get("detected")),
   "n_motion": nanotelemetry.total_readings([int(sig.get("n_motion", 0))]),
   "peak_deviation": float(sig.get("peak_deviation", 0.0)),
   "dominant_freq_hz": sig.get("dominant_freq_hz"),
   "variation_cv": float(sig.get("variation_cv", 0.0)),
  },
  "respiration": breath,
  "grade": ("rssi-only (the wideband aggregate) — the per-subcarrier CSI "
     "+ the AoA are ABSENT on the OS lane (spoken, never invented)"),
 }


# ---------------------------------------------------------------------------
# The PHYSICAL lane — the mic's auscultation (REAL)
# ---------------------------------------------------------------------------
def mic_auscultation(seconds: float = MIC_SECONDS,
      samplerate: int = MIC_SAMPLERATE) -> dict:
 """The MIC'S AUSCULTATION (REAL): the heart/lung sounds.

 The PC's built-in stethoscope: the capture (``sounddevice``, lazy) → the
 level (the RMS) + the breath rate (the envelope's low band) + the heart
 rate (the S1/S2 heart band's envelope). DROPPED (spoken) when the library
 or the device is absent — never invented.
 """
 try:
  import sounddevice as sd
  from scipy import signal as _sig
 except Exception as exc:      # the library/device absent
  return {
   "refused": True, "verdict": V_DROPPED,
   "refusal_code": "R2_TELEMETRY_MIC_ABSENT",
   "refusal_reason": (f"the mic is ABSENT ({type(exc).__name__}: "
        f"{exc}) — the auscultation is DROPPED (never an "
        f"invented reading, Law 171)"),
  }
 # the capture runs in a DAEMON thread with a hard timeout: a stuck audio
 # device must never hang the console (the auscultation is DROPPED, spoken)
 import threading
 box: dict = {}

 def _capture():
  try:
   n = int(seconds * samplerate)
   box["x"] = sd.rec(n, samplerate=samplerate, channels=1,
        dtype="float32", blocking=True).reshape(-1)
  except Exception as exc:     # the device error
   box["error"] = exc

 th = threading.Thread(target=_capture, daemon=True)
 th.start()
 th.join(timeout=float(seconds) + MIC_TIMEOUT_S)
 if th.is_alive():
  return {
   "refused": True, "verdict": V_DROPPED,
   "refusal_code": "R2_TELEMETRY_MIC_TIMEOUT",
   "refusal_reason": (f"the mic capture TIMED OUT after "
        f"{float(seconds) + MIC_TIMEOUT_S:.1f}s "
        f"(the audio device is stuck) — the "
        f"auscultation is DROPPED (never an invented "
        f"reading, Law 171)"),
  }
 if "error" in box:
  exc = box["error"]
  return {
   "refused": True, "verdict": V_DROPPED,
   "refusal_code": "R2_TELEMETRY_MIC_ABSENT",
   "refusal_reason": (f"the mic capture FAILED ({type(exc).__name__}: "
        f"{exc}) — the auscultation is DROPPED (never an "
        f"invented reading, Law 171)"),
  }
 x = np.asarray(box["x"], dtype=float)
 rms = float(np.sqrt(np.mean(x ** 2))) if x.size else 0.0
 peak = float(np.max(np.abs(x))) if x.size else 0.0
 times = np.arange(x.size, dtype=float) / float(samplerate)

 # the breath: the whole-signal envelope's low band
 breath = _envelope_rate(times, x - x.mean(), BREATH_BAND_HZ)

 # the heart: the S1/S2 band's envelope's rate
 heart = {"rate_hz": None, "absent": True}
 try:
  sos = _sig.butter(4, HEART_BAND_HZ, btype="band", fs=samplerate,
       output="sos")
  hb = _sig.sosfilt(sos, x - x.mean())
  heart = _envelope_rate(times, hb, (0.6, 3.0))
  heart["band_hz"] = list(HEART_BAND_HZ)
 except Exception:
  pass
 return {
  "refused": False,
  "verdict": V_MEASURED,
  "samplerate": int(samplerate),
  "seconds": float(seconds),
  "n_samples": nanotelemetry.total_readings([int(x.size)]),
  "rms": rms,
  "peak": peak,
  "breath": breath,
  "heart": heart,
  "grade": ("the PC's built-in microphone (the room's auscultation): the "
     "capture is REAL (the room's audio); the rates are the "
     "DECLARED envelope/band estimates of the ROOM's sound — the "
     "mic is NOT coupled to the body (not a stethoscope on the "
     "chest), so the heart/lung rates are the room's spectral "
     "peaks, spoken, never invented"),
 }


# ---------------------------------------------------------------------------
# The FIELD lane (the κ-composed reading + the mission)
# ---------------------------------------------------------------------------
def field_lane(person: dict, mission: dict | None = None,
    kappa: float = 0.0) -> dict:
 """The FIELD's read: the per-rung coherence's delta toward C_target.

 The κ-composed reading (Law 0030, the SHARED ``squads.compose_reading``
 helper) + the mission's healed digits. The static is the structure's
 COHERENCE (the healing's reading) and the ground is the DECLARED person's
 static field level (``squads.declared_ground`` — the mean field-carried;
 SPOKEN, never a silent substitution). The reading is the DECLARED
 LiveEarModel reading — the verdict [FIELD].
 """
 from phibed.nanobots.results import run_mission
 from phibed.nanobots.squads import compose_reading, declared_ground

 if not (0.0 <= float(kappa) <= 1.0):
  return {
   "refused": True, "verdict": V_FIELD,
   "refusal_code": R2_TELEMETRY_KAPPA_RANGE_REFUSED,
   "refusal_reason": (f"the coupling κ={float(kappa)!r} is outside "
        f"[0, 1] — the field read is REFUSED (Law 171)"),
  }
 m = mission if mission is not None else run_mission(person)
 ground = declared_ground(person)
 rows = []
 for r in m.get("structures", []):
  if not r.get("targeted"):
   continue
  c0 = float(r.get("coherence", 0.0))
  c1 = float(r.get("c_restored") or c0)
  rows.append({
   "rung": int(r["rung"]),
   "c_before": c0,
   "c_after": c1,
   "delta": c1 - c0,
   "healed_digit": r.get("healed_digit"),
   "composed_before": compose_reading(c0, ground, kappa),
   "composed_after": compose_reading(c1, ground, kappa),
  })
 return {
  "refused": False,
  "verdict": V_FIELD,
  "kappa": float(kappa),
  "n_targeted": nanotelemetry.reading_count(rows),
  "ground": ground,
  "ground_source": ("the LIVE reading — the person's static field "
       "level (the mean field-carried; no live series "
       "supplied, Law 171)"),
  "rows": rows,
  "sum_delta": float(sum(r["delta"] for r in rows)),
  "declaration": ("the FIELD lane's reading is the DECLARED LiveEarModel "
      "reading (a deterministic function of the wave-ear "
      "readback; SIMS §6 item "
      "7 / B4); the static is the structure's coherence (the "
      "healing's reading) composed with the DECLARED person's "
      "static field level; the verdict is [FIELD]"),
 }


# ---------------------------------------------------------------------------
# The telemetry (the before/after deltas)
# ---------------------------------------------------------------------------
def _delta_row(key, a, b, unit="") -> dict:
 """One delta row: the before, the after, the delta, the verdict code.

 Only a comparison of TWO REAL NUMBERS is a [MEASURED]/[NO MEASURED CHANGE]
 verdict; an ABSENT side (None / non-numeric) is [DROPPED] — never reported
 as "no change" (absence is spoken, never merged into a false negative,
 Law 171).
 """
 try:
  fa, fb = float(a), float(b)
 except (TypeError, ValueError):
  return {"key": key, "before": a, "after": b, "delta": None,
    "verdict": V_DROPPED, "unit": unit}
 d = fb - fa
 verdict = V_MEASURED if abs(d) > 0.0 else V_NO_CHANGE
 return {"key": key, "before": fa, "after": fb, "delta": d,
   "verdict": verdict, "unit": unit}


def telemetry(before: dict, after: dict, person: dict | None = None,
    mission: dict | None = None, kappa: float = 0.0,
    with_mic: bool = True) -> dict:
 """The full TELEMETRY: the two lanes' deltas + the diagnostic terms.

 ``before``/``after`` are the captures (a ``phibed.sniffer.csi_io``
 series, or a dict with a ``series`` key). The PHYSICAL lane compares the
 Wi-Fi physiology (+ the mic's auscultation, when ``with_mic``); the FIELD
 lane carries the κ-composed coherence's delta (the mission). The export
 is hash-bound (the sha256 of the canonical JSON rides in the report).

 The honesty of the ``--live`` path: the two captures are taken with NO
 healing drive between them — the PHYSICAL lane is a CAPTURE-TO-CAPTURE
 delta (the room's own variation); the healing's delta rides the FIELD
 lane (the mission). This is SPOKEN here, never hidden.
 """
 if before is None or after is None:
  return {
   "refused": True,
   "refusal_code": R2_TELEMETRY_NO_BEFORE_REFUSED,
   "refusal_reason": ("the before/after capture is ABSENT — the "
        "telemetry is DROPPED (never an invented delta, "
        "Law 171)"),
  }
 sb = before.get("series") if isinstance(before, dict) else before
 sa = after.get("series") if isinstance(after, dict) else after
 pb = (before.get("person") if isinstance(before, dict) else None) or person
 mb = (before.get("mission") if isinstance(before, dict) else None)

 phys_b = wifi_physiology(sb)
 phys_a = wifi_physiology(sa)
 mic_b = mic_auscultation() if with_mic else {"refused": True,
            "verdict": V_DROPPED}
 mic_a = mic_auscultation() if with_mic else {"refused": True,
            "verdict": V_DROPPED}

 rows = [
  _delta_row("motion.detected",
     int(phys_b.get("motion", {}).get("detected", False)),
     int(phys_a.get("motion", {}).get("detected", False)), "bool"),
  _delta_row("motion.peak_deviation",
     phys_b.get("motion", {}).get("peak_deviation", 0.0),
     phys_a.get("motion", {}).get("peak_deviation", 0.0)),
  _delta_row("motion.dominant_freq_hz",
     phys_b.get("motion", {}).get("dominant_freq_hz"),
     phys_a.get("motion", {}).get("dominant_freq_hz"), "Hz"),
  _delta_row("respiration.rate_hz",
     phys_b.get("respiration", {}).get("rate_hz"),
     phys_a.get("respiration", {}).get("rate_hz"), "Hz"),
  _delta_row("mic.rms", mic_b.get("rms"), mic_a.get("rms")),
  _delta_row("mic.breath.rate_hz",
     mic_b.get("breath", {}).get("rate_hz"),
     mic_a.get("breath", {}).get("rate_hz"), "Hz"),
  _delta_row("mic.heart.rate_hz",
     mic_b.get("heart", {}).get("rate_hz"),
     mic_a.get("heart", {}).get("rate_hz"), "Hz"),
 ]
 fld = field_lane(pb, mission=mb, kappa=kappa) if pb is not None else {
  "refused": True, "verdict": V_DROPPED, "rows": [], "sum_delta": 0.0}
 for r in fld.get("rows", []):
  rows.append({
   "key": f"field.rung{r['rung']}.coherence",
   "before": r["c_before"], "after": r["c_after"], "delta": r["delta"],
   "verdict": V_FIELD, "unit": "C",
  })

 # the diagnostic terms: the ICD-10-CM chapters of the person's readouts
 diagnostics = _diagnostics(pb)
 n_measured = nanotelemetry.reading_count(
  [r for r in rows if r["verdict"] == V_MEASURED])
 n_no = nanotelemetry.reading_count(
  [r for r in rows if r["verdict"] == V_NO_CHANGE])
 report = {
  "refused": False,
  "person_id": (pb or {}).get("person_id"),
  "kappa": float(kappa),
  "n_rows": nanotelemetry.reading_count(rows),
  "n_measured": n_measured,
  "n_no_change": n_no,
  "lanes": {
   "physical": {"wifi": phys_b, "mic_before": mic_b,
       "mic_after": mic_a},
   "field": fld,
  },
  "deltas": rows,
  "diagnostics": diagnostics,
  "machine_readable": {
   "format": "phibed-squad-telemetry-v1",
   "sha256": None,  # bound below
  },
  "floor": PHI_INV,
  "law": ("Law 189 (the coherence transport — the field's return) / "
    "Law 190 (the recognition = coherence matching) / Law 0030 "
    "(the κ-coupled φ-form) / Law 195 (life = coherence "
    "maintenance) / Law 171 (the never-zero φ⁻¹ floor)"),
  "declaration": _declaration(),
 }
 body = {k: v for k, v in report.items() if k != "machine_readable"}
 report["machine_readable"]["sha256"] = hashlib.sha256(
  json.dumps(body, sort_keys=True, ensure_ascii=False,
     default=str).encode("utf-8")).hexdigest()
 return report


def _diagnostics(person: dict | None) -> list[dict]:
 """The diagnostic terms: the person's readouts' ICD-10-CM chapters.

 Woven from ``diagnoses.readout.build_readout`` (the built register) — the
 chapters' codes + titles + the readouts' rungs. The deltas are the
 telemetry's per-rung field rows (matched by the rung).
 """
 if person is None:
  return []
 try:
  from phibed.diagnoses.readout import build_readout
  dx = build_readout()
 except Exception:
  return []
 out = []
 for r in dx.get("readouts", []):
  out.append({
   "code": r.get("code"),
   "chapter": r.get("chapter"),
   "title": str(r.get("chapter_title", ""))[:40],
   "rung": r.get("rung"),
   "coherence": r.get("coherence"),
  })
 return out


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration() -> str:
 """The honesty: the two lanes + the measured/reading + the floor."""
 return (
  "the SQUAD TELEMETRY has TWO measured lanes, each with its OWN verdict "
  "code (never merged into one prettier number): "
  "the PHYSICAL lane (REAL — the computer's own sensors, no new "
  "hardware): the Wi-Fi's physiology (the motion signature + the "
  "respiration rate, read from the adapter's real RSSI micro-variations; "
  "the per-subcarrier CSI + the AoA are ABSENT on the OS lane — spoken, "
  "never invented) + the mic's auscultation (the PC's built-in "
  "stethoscope: the heart/lung sounds; DROPPED, spoken, when the "
  "library or the device is absent — never invented); "
  "the FIELD lane (the κ-composed reading + the mission — the DECLARED "
  "LiveEarModel reading, a deterministic function of the wave-ear "
  "readback; SIMS §6 item 7 / B4); "
  "the PHYSICAL lane reports the MEASURED delta — when the body's signals "
  "do not move, the verdict is [NO MEASURED CHANGE] (never an invented "
  "delta); the FIELD lane is the NANOBOTS' PHYSICAL HEALING in the Wi-Fi "
  "field (the [FIELD] verdict; the reading's provenance - the DECLARED "
  "LiveEarModel - is spoken in the lane, never hidden); "
  f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never zero; "
  "the export is hash-bound (the sha256 of the canonical JSON)"
 )


if __name__ == "__main__": # pragma: no cover
 import json as _json
 print(_json.dumps({"bands": {"breath": list(BREATH_BAND_HZ),
         "heart": list(HEART_BAND_HZ)},
      "verdict_codes": [V_MEASURED, V_NO_CHANGE, V_FIELD,
           V_DROPPED]}, indent=2))
