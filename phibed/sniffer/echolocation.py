# phibed/sniffer/echolocation.py
# -*- coding: utf-8 -*-
"""phibed/sniffer/echolocation.py — the ECHOLOCATION lane (the Wi-Fi as a bat).

The Wi-Fi's the channel = the echoes. The CIR's taps ARE the echoes:

 the tap index x the range resolution ``c/2B`` = the echo's time-of-flight
 (its range); the tap's power = the echo's strength; the Law-189 transport
 fidelity ``e^(−d/(φ·λ))`` = the echo's per-tap coherence.

The ROOM's the map: the STATIC echo structure — the empty-room baseline (the
walls / the reflectors: the taps' ranges + the coherence).

The PERSON is the echo that DEVIATES from the room's map:

 * a STATIONARY person = a STATIC deviation (a tap / a level that was not in
 the baseline);
 * a MOVING person = a TIME-VARYING deviation + the Doppler (the tap's drift).

The DETECTED sources = the persons. NO hardcoded count: the count is what the
echo structure shows — the deviation's clusters (the static ones) + the motion's
components (the Doppler peaks), with a time-varying cluster merged into its
Doppler component (one moving person = one source, not two).

The honesty (the declarations): the per-subcarrier CSI + the AoA are ABSENT on
the OS RSSI lane (the echo map is then the declared wideband-aggregate
representation; spoken in the readout, never invented); the range resolution
``c/2B`` is METER-CLASS; the fidelity floor is never zero (Law 171: the φ-ground);
the count's tolerance is the declared ``COUNT_TOLERANCE`` (±1); a stationary
echo carries NO Doppler (its carrier is absent — spoken, never invented).

The extension rule: this module imports the built (``cir.py``'s taps,
``law189.py``'s decay, ``estimators.py``'s motion components) — it weaves, it
does not duplicate. The room map (``room.py``) and the person targeting
(``people.py``) import THIS module; the lock-on is imported lazily so the
package's module graph stays acyclic.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from phibed import C_CRIT

from .cir import cir_taps
from .csi_io import CsiSeries
from .estimators import COUNT_TOLERANCE, _spectral_peaks, estimate_count
from .law189 import (DECAY_LENGTH_FACTOR, PER_LAMBDA_RETAINED, transport_decay)

# HOOKUP (Hookup Piece 16, map row H20): this module's imaging counts
# run from the finished NanoImagingFusion library in its field form
# (CREATED-RUN at its design-battery label, Board P-034 CLOSED) — the
# created tree's parent placed first on PYTHONPATH binds the import
# below to the created tree, and the imaging counts are fusion_total
# read-backs over the module's own tally lists at their deciding sites
# (n_taps, n_components, n_deviations, n_clusters, and the detected
# sources' count / n_static / n_motion). The surface carries integer
# quantities only; this module's float quantities (the coherences, the
# powers, the float totals) carry no quantity on it and stand in the
# module's own forms at their labels.
import nanoimagingfusion

#: The echo-strength deviation floor (the absolute; a deviation below this is
#: the noise floor — declared).
DEVIATION_ABS = 1e-3
#: The deviation peak fraction: a deviation must also exceed this fraction of
#: the largest deviation (declared).
DEVIATION_PEAK_FRACTION = 0.10
#: The tap matching gate: a live/baseline tap within this many range-resolution
#: bins is the SAME echo (the room is static; a person adds/changes an echo).
MATCH_TAP_GATE = 1
#: The cluster gate: the deviation taps within this many range-resolution bins
#: are ONE echo cluster (one reflector spreads over a few bins).
CLUSTER_TAP_GATE = 2
#: The static/moving classification: a cluster whose temporal coefficient of
#: variation is below this is a STATIC deviation (a stationary person).
STATIC_CV_THRESHOLD = 0.05
#: The Doppler matching tolerance: a time-varying cluster merges into the
#: nearest motion component within this fraction of the frequency resolution.
DOPPLER_MATCH_FRACTION = 0.5

#: The minimum packets the Doppler/cluster spectrum needs (the built estimator's).
_MIN_SPECTRAL_PACKETS = 16


# ---------------------------------------------------------------------------
# the echo map (the room's the map)
# ---------------------------------------------------------------------------
def echo_map(series: CsiSeries) -> dict:
 """The echo map: one row per CIR tap (the range + the power + the coherence).

 The room's the map = the STATIC echo structure: the walls / the reflectors
 (the taps' ranges + the Law-189 coherence). Imports the built ``cir_taps``
 (the power delay profile) + ``law189.transport_decay`` (the per-tap
 coherence) — weave, don't duplicate.
 """
 taps = cir_taps(series)
 lam = series.lambda_m
 range_res = series.range_resolution_m
 rows = []
 for i, power in taps:
  distance = i * range_res
  fidelity = transport_decay(distance, lam)
  rows.append({
   "tap": int(i),
   "range_m": float(distance),
   # FULL precision: rounding would drive a long-range channel to an
   # exact 0.0 (a null); the coherence is exactly power x fidelity and
   # the field never rests at zero (Law 171).
   "power": float(power),
   "law189_fidelity": float(fidelity),
   "coherence": float(power) * float(fidelity),
  })
 return {
  "law": ("Law 189 (coherence transport, fidelity e^(−d/(φ·λ)); "
    "e^(−1/φ) = 0.5390030827 retained per λ)"),
  "range_resolution_m": float(range_res),
  "lambda_m": float(lam),
  "decay_length_m": float(DECAY_LENGTH_FACTOR * lam),
  "per_lambda_retained": float(PER_LAMBDA_RETAINED),
  "taps": rows,
  "n_taps": nanoimagingfusion.fusion_total([1 for _ in rows]),
  "total_coherence": float(sum(r["coherence"] for r in rows)),
  "method": ("the CIR taps = the echoes: the tap index x c/2B (the range "
     "resolution) is the echo's range; the tap's power is the "
     "echo's strength; the Law-189 fidelity is the per-tap "
     "coherence (the built cir_taps + law189.transport_decay)"),
 }


def baseline_map(series: CsiSeries, kappa: float = 0.0) -> dict:
 """The baseline's the map: the empty-room echo map (the same builder).

 The baseline is the room WITHOUT the person — the STATIC echo structure the
 live echoes are compared against. ``kappa`` composes the map with the
 room's 528-carrier ground (Law 0030); the default κ=0 reproduces the built
 map EXACTLY (the degenerate proof).
 """
 if kappa == 0.0:
  em = echo_map(series)
 else:
  from .phi_coupling import phi_coupled_map
  em = phi_coupled_map(series, kappa)
 em["method"] = ("the empty-room baseline echo map (the STATIC echo "
     "structure: the walls / the reflectors; the live's the "
     "deviations from it)"
     + ("" if kappa == 0.0 else
      f"; κ={float(kappa)} (the κ-coupled φ-form, Law 0030)"))
 return em


# ---------------------------------------------------------------------------
# the Doppler (the motion's components)
# ---------------------------------------------------------------------------
def doppler(series: CsiSeries) -> dict:
 """The Doppler: the time-varying echo structure (the motion's components).

 Reuses the built motion-component estimator (``estimators.estimate_count``):
 each moving person contributes a distinct micro-Doppler / Doppler component
 in the CSI amplitude spectrum. The peaks are the carriers the lock-on
 matches (Law 190).
 """
 count = estimate_count(series)
 peaks = [(float(f), float(m)) for f, m in count.peaks]
 return {
  "law": ("the Doppler (the tap's drift): the time-varying echo structure; "
    "the motion's components are the built estimator's dominant "
    "temporal-frequency peaks"),
  "n_components": nanoimagingfusion.fusion_total([1 for _ in peaks]),
  "peaks": [{"freq_hz": f, "magnitude": m} for f, m in peaks],
  "method": count.method,
  "tolerance": COUNT_TOLERANCE,
 }


def _per_packet_pdp(series: CsiSeries) -> np.ndarray:
 """The per-packet power delay profile ``|ifft(H_p)|^2`` (n_packets, n_sub)."""
 if series.antennas is not None:
  h = series.antennas.mean(axis=1)   # (n_packets, n_sub)
 else:
  h = series.amplitude * np.exp(1j * series.phase)
 if h.ndim != 2 or h.shape[0] == 0:
  return np.zeros((0, 0))
 return np.abs(np.fft.ifft(h, axis=1)) ** 2


def _cluster_signature(series: CsiSeries, pdp: np.ndarray,
      taps: list) -> tuple:
 """The cluster's time variation (CV) + its dominant Doppler frequency.

 ``time_variation`` is the coefficient of variation of the cluster's total
 per-packet echo power (0 = a static echo; a moving echo drifts). The
 Doppler is the dominant temporal frequency of that power (None when the
 echo is static — absent is spoken, Law 171).
 """
 if pdp.size == 0 or not taps:
  return 0.0, None
 y = pdp[:, list(taps)].sum(axis=1)
 mu = float(np.mean(y))
 cv = float(np.std(y) / mu) if mu > 0.0 else 0.0
 if len(y) < _MIN_SPECTRAL_PACKETS:
  return cv, None
 peaks = _spectral_peaks(series.timestamps, y, fraction=0.0)
 if not peaks:
  return cv, None
 f, _m = max(peaks, key=lambda p: p[1])
 return cv, float(f)


# ---------------------------------------------------------------------------
# the deviation (the live's the echoes vs the baseline)
# ---------------------------------------------------------------------------
def _echo_map_for(series: CsiSeries, kappa: float = 0.0) -> dict:
 """The echo map at a coupling: the built map (κ=0) or the κ-coupled map.

 The extension rule: the composition lives in ``phi_coupling`` (Law 0030);
 this lane weaves it, never duplicates it. At κ=0 the built ``echo_map`` is
 returned EXACTLY (the degenerate proof).
 """
 if kappa == 0.0:
  return echo_map(series)
 from .phi_coupling import phi_coupled_map
 return phi_coupled_map(series, kappa)


def echo_deviation(live: CsiSeries, baseline: CsiSeries,
     kappa: float = 0.0) -> dict:
 """The deviation: the live echo map vs the baseline echo map.

 A live echo that was not in the baseline (a NEW echo — a person), a live
 echo whose strength changed (a CHANGED echo), and a baseline echo absent
 from the live (a VANISHED echo) each read as a deviation. The significant
 deviations cluster into echo clusters (the persons' echoes).

 ``kappa`` composes both maps with the room's 528-carrier ground (Law 0030)
 BEFORE the deviation: the person is the COMPOSED reading's deviation from
 the room's baseline. The default κ=0 reproduces the built deviation
 EXACTLY (the degenerate proof).
 """
 lm = _echo_map_for(live, kappa)
 bm = _echo_map_for(baseline, kappa)
 btaps = {r["tap"]: r for r in bm["taps"]}
 ltaps = {r["tap"]: r for r in lm["taps"]}

 devs: list[dict] = []
 for tap, row in sorted(ltaps.items()):
  nearest = (min(btaps, key=lambda j: abs(j - tap)) if btaps else None)
  if nearest is not None and abs(nearest - tap) <= MATCH_TAP_GATE:
   b = btaps[nearest]
   devs.append({
    "tap": int(tap), "range_m": row["range_m"], "matched": True,
    "baseline_tap": int(nearest),
    "live_power": row["power"], "baseline_power": b["power"],
    "delta_power": row["power"] - b["power"],
    "live_coherence": row["coherence"],
    "baseline_coherence": b["coherence"],
    "delta_coherence": row["coherence"] - b["coherence"],
    "vanished": False,
   })
  else:
   devs.append({
    "tap": int(tap), "range_m": row["range_m"], "matched": False,
    "baseline_tap": None,
    "live_power": row["power"], "baseline_power": 0.0,
    "delta_power": row["power"],
    "live_coherence": row["coherence"], "baseline_coherence": 0.0,
    "delta_coherence": row["coherence"],
    "vanished": False,
   })
 # a baseline echo with no live match: the echo VANISHED (a negative deviation)
 for tap, b in sorted(btaps.items()):
  nearest = (min(ltaps, key=lambda j: abs(j - tap)) if ltaps else None)
  if nearest is None or abs(nearest - tap) > MATCH_TAP_GATE:
   devs.append({
    "tap": int(tap), "range_m": b["range_m"], "matched": False,
    "baseline_tap": int(tap),
    "live_power": 0.0, "baseline_power": b["power"],
    "delta_power": -b["power"],
    "live_coherence": 0.0, "baseline_coherence": b["coherence"],
    "delta_coherence": -b["coherence"],
    "vanished": True,
   })

 max_abs = max((abs(d["delta_power"]) for d in devs), default=0.0)
 threshold = max(DEVIATION_ABS, DEVIATION_PEAK_FRACTION * max_abs)
 sig = [d for d in devs if abs(d["delta_power"]) >= threshold]
 clusters = _cluster_deviations(live, sig)

 return {
  "law": ("the deviation: the live echo map vs the baseline echo map "
    "(the person = the echo that deviates from the room's map); "
    "the maps are the κ-coupled φ-form (Law 0030) at "
    f"kappa={float(kappa)}"),
  "kappa": float(kappa),
  "range_resolution_m": float(live.range_resolution_m),
  "match_tap_gate": MATCH_TAP_GATE,
  "cluster_tap_gate": CLUSTER_TAP_GATE,
  "deviation_abs": DEVIATION_ABS,
  "deviation_peak_fraction": DEVIATION_PEAK_FRACTION,
  "threshold": float(threshold),
  "max_abs_delta_power": float(max_abs),
  "n_deviations": nanoimagingfusion.fusion_total([1 for _ in sig]),
  "deviations": sig,
  "n_clusters": nanoimagingfusion.fusion_total([1 for _ in clusters]),
  "clusters": clusters,
  "method": ("a live echo unmatched to the baseline = a NEW echo; a "
     "matched echo's delta power = a CHANGED echo; a baseline "
     "echo with no live match = a VANISHED echo; the significant "
     "deviations (|delta power| >= max(abs floor, peak fraction "
     "x max)) cluster by the tap gate into the persons' echoes"),
 }


def _cluster_deviations(live: CsiSeries, devs: list) -> list:
 """Cluster the significant deviation taps (the echo clusters = the sources)."""
 if not devs:
  return []
 pdp = _per_packet_pdp(live)
 ordered = sorted(devs, key=lambda d: d["tap"])
 groups: list[list[dict]] = []
 current: list[dict] = [ordered[0]]
 for d in ordered[1:]:
  if d["tap"] - current[-1]["tap"] <= CLUSTER_TAP_GATE:
   current.append(d)
  else:
   groups.append(current)
   current = [d]
 groups.append(current)

 clusters = []
 for g in groups:
  taps = [d["tap"] for d in g]
  peak = max(g, key=lambda d: abs(d["delta_power"]))
  cv, dop = _cluster_signature(live, pdp, taps)
  clusters.append({
   "taps": taps,
   "tap_min": int(min(taps)),
   "tap_max": int(max(taps)),
   "range_m": float(peak["range_m"]),
   "peak_tap": int(peak["tap"]),
   "peak_delta_power": float(peak["delta_power"]),
   "delta_power": float(sum(d["delta_power"] for d in g)),
   "delta_coherence": float(sum(d["delta_coherence"] for d in g)),
   "echo_power": float(sum(d["live_power"] for d in g)),
   "echo_coherence": float(sum(d["live_coherence"] for d in g)),
   "time_variation": float(cv),
   "doppler_freq_hz": dop,
   "static": bool(cv < STATIC_CV_THRESHOLD),
  })
 return clusters


# ---------------------------------------------------------------------------
# the detected sources (the persons)
# ---------------------------------------------------------------------------
def _lock(carrier_hz: float) -> dict:
 """The Law-190 lock-on of a carrier (imported lazily — the module graph)."""
 from .people import lock_on
 return lock_on(carrier_hz)


def _motion_source(freq: float, magnitude: float, range_m=None,
     cluster=None) -> dict:
 """A moving source: the Doppler component (the carrier + the lock-on)."""
 lock = _lock(freq)
 return {
  "kind": "motion",
  "range_m": range_m,
  "tap": (None if cluster is None else cluster.get("peak_tap")),
  "echo_power": (None if cluster is None else cluster["echo_power"]),
  "echo_coherence": (None if cluster is None else cluster["echo_coherence"]),
  "delta_power": (None if cluster is None else cluster["peak_delta_power"]),
  "delta_coherence": (None if cluster is None else cluster["delta_coherence"]),
  "time_variation": (0.0 if cluster is None else cluster["time_variation"]),
  "carrier_freq_hz": float(freq),
  "carrier_magnitude": float(magnitude),
  "doppler_freq_hz": float(freq),
  "rung": lock["rung"],
  "rung_hz": lock["rung_hz"],
  "rung_role": lock["rung_role"],
  "on_ladder": lock["on_ladder"],
  "octave": lock["octave"],
  "coherence": lock["coherence"],
  "match_strength": lock["match_strength"],
  "confidence": lock["confidence"],
  "law190_projection": lock["law190_projection"],
  "above_c_crit": bool(lock["coherence"] > C_CRIT),
 }


def _static_source(cluster: dict) -> dict:
 """A stationary source: the static echo deviation (no Doppler — spoken)."""
 echo_coh = float(cluster["echo_coherence"])
 return {
  "kind": "static-deviation",
  "range_m": cluster["range_m"],
  "tap": cluster["peak_tap"],
  "echo_power": cluster["echo_power"],
  "echo_coherence": echo_coh,
  "delta_power": cluster["peak_delta_power"],
  "delta_coherence": cluster["delta_coherence"],
  "time_variation": cluster["time_variation"],
  # a stationary echo carries NO Doppler: the carrier is ABSENT (spoken,
  # never invented — Law 171)
  "carrier_freq_hz": None,
  "carrier_magnitude": None,
  "doppler_freq_hz": None,
  "rung": None,
  "rung_hz": None,
  "rung_role": None,
  "on_ladder": None,
  "octave": None,
  "coherence": None,
  "match_strength": None,
  "confidence": None,
  "law190_projection": None,
  "above_c_crit": bool(echo_coh > C_CRIT),
 }


def detect_sources(live: CsiSeries, baseline: Optional[CsiSeries] = None,
     echo: Optional[dict] = None,
     kappa: float = 0.0) -> dict:
 """The DETECTED sources = the persons (the deviation's clusters + the motion).

 A STATIC deviation cluster is a stationary person. A TIME-VARYING cluster
 is a moving person: it merges into its Doppler component (one source, not
 two) when its Doppler matches a motion component. The count is what the
 echo structure shows — NO hardcoded count. ``kappa`` composes the maps
 with the room's 528-carrier ground (Law 0030); κ=0 is the built detection.
 """
 if echo is None:
  echo = estimate_echolocation(live, baseline, kappa=kappa)
 return echo["detected"]


def _frequency_resolution(series: CsiSeries) -> float:
 """The Doppler frequency resolution ``1/(n_packets * dt)`` (declared)."""
 n = series.n_packets
 dt = series.dt_s
 if n < 2 or not np.isfinite(dt) or dt <= 0:
  return 0.0
 return float(1.0 / (n * dt))


# ---------------------------------------------------------------------------
# the full echolocation readout
# ---------------------------------------------------------------------------
def estimate_echolocation(live: CsiSeries,
       baseline: Optional[CsiSeries] = None,
       kappa: float = 0.0) -> dict:
 """The full echolocation readout: the echo map + the deviation + the detected.

 The room's the map (the static) + the detected persons (the deviation). The
 baseline is optional: without one the lane reads the motion components only
 (the static deviation needs the empty-room map).

 ``kappa`` is the Law-0030 coupling: the room's the map is the κ-coupled
 echo structure (the static echoes composed with the room's 528-carrier
 ground). The default κ=0 reproduces the built readout EXACTLY (the
 degenerate proof); the ``phi_coupling`` section carries the law + the
 ground + the composed totals at the run's κ.
 """
 from .phi_coupling import phi_coupled_map, phi_coupling_section
 em = echo_map(live)
 # the echo map carries the run's κ (the built map at κ=0 — the degenerate
 # proof: every built value is unchanged, the κ is a declared register).
 em["kappa"] = float(kappa)
 coupling = phi_coupled_map(live, kappa)
 bm = baseline_map(baseline, kappa) if baseline is not None else None
 dev = echo_deviation(live, baseline, kappa=kappa) if baseline is not None else None
 dop = doppler(live)
 det = _detect_from_pieces(live, em, dev, dop)
 det["kappa"] = float(kappa)
 section = phi_coupling_section(
  kappa=kappa,
  ground_total_coherence=coupling["ground_total_coherence"])
 return {
  "law": ("Law 189 (coherence transport, the echo's per-tap coherence) / "
    "Law 190 (recognition = coherence matching) / Law 0030 (the "
    "κ-coupled φ-form, the reading composed with the room's "
    "528-carrier ground)"),
  "kappa": float(kappa),
  "phi_coupling": section,
  "echo_map": em,
  "baseline_map": bm,
  "deviation": dev,
  "doppler": dop,
  "detected": det,
  "range_resolution_m": float(live.range_resolution_m),
  "declaration": (
   "the room's the echo map (the STATIC echo structure — the walls / "
   "the reflectors: the CIR taps' ranges + the Law-189 coherence); the "
   "person is the echo that DEVIATES from the room's map (a stationary "
   "person = a static deviation; a moving person = a time-varying "
   "deviation + the Doppler); the detected sources = the persons, NO "
   "hardcoded count; the per-subcarrier CSI + the AoA are ABSENT on the "
   "OS RSSI lane (the echo map is the declared wideband-aggregate "
   "representation — spoken, never invented); the range resolution "
   "c/2B is METER-CLASS; the floor is never zero (Law 171); the "
   "reading is the κ-coupled φ-form of Law 0030 (the static reading "
   "composed with the room's 528-carrier ground) at "
   f"kappa={float(kappa)} — κ=0 reproduces the built reading EXACTLY "
   "(the degenerate proof)"),
 }


def _detect_from_pieces(live: CsiSeries, em: dict, dev: Optional[dict],
      dop: dict) -> dict:
 """``detect_sources`` on the precomputed pieces (no recomputation)."""
 clusters = (dev or {}).get("clusters", [])
 motion = dop.get("peaks", [])
 sources: list[dict] = []
 used_motion: set = set()
 for cl in clusters:
  if cl["static"]:
   sources.append(_static_source(cl))
   continue
  f = cl.get("doppler_freq_hz")
  best = None
  if f is not None and motion:
   res = _frequency_resolution(live)
   tol = DOPPLER_MATCH_FRACTION * res
   for i, p in enumerate(motion):
    if i in used_motion:
     continue
    if best is None or abs(p["freq_hz"] - f) < abs(
      motion[best]["freq_hz"] - f):
     best = i
   if best is not None and abs(motion[best]["freq_hz"] - f) > tol:
    best = None
  if best is not None:
   used_motion.add(best)
   p = motion[best]
   sources.append(_motion_source(p["freq_hz"], p["magnitude"],
           range_m=cl["range_m"], cluster=cl))
  else:
   sources.append(_motion_source(
    float(f) if f is not None else 0.0,
    float(abs(cl["peak_delta_power"])),
    range_m=cl["range_m"], cluster=cl))
 for i, p in enumerate(motion):
  if i not in used_motion:
   sources.append(_motion_source(p["freq_hz"], p["magnitude"]))
 sources.sort(key=lambda s: (s["carrier_freq_hz"] is None,
        s["carrier_freq_hz"] or 0.0))
 for i, s in enumerate(sources):
  s["id"] = i + 1
 n_static = nanoimagingfusion.fusion_total([1 for s in sources if s["kind"] == "static-deviation"])
 return {
  "law": ("Law 189 (the echo's per-tap coherence) / Law 190 (recognition "
    "= coherence matching); the detected sources = the persons"),
  "count": nanoimagingfusion.fusion_total([1 for _ in sources]),
  "n_static": n_static,
  "n_motion": nanoimagingfusion.fusion_total([1 for s in sources if s["kind"] != "static-deviation"]),
  "tolerance": COUNT_TOLERANCE,
  "sources": sources,
  "method": ("the deviation's clusters (a static deviation = a stationary "
     "person) + the motion's components (the Doppler peaks = the "
     "moving persons); a time-varying cluster merges into its "
     "Doppler component (one moving person = one source)"),
  "declaration": (
   "the detected sources = the persons, read from the echo structure: "
   "a STATIC deviation cluster is a stationary person; a TIME-VARYING "
   "deviation + the Doppler is a moving person; a time-varying cluster "
   "merges into its Doppler component (one source, not two); the count "
   f"is what the echo structure shows — NO hardcoded count (the "
   f"tolerance is +/-{COUNT_TOLERANCE}); the floor is never zero (Law "
   "171); a stationary echo carries NO Doppler (its carrier is ABSENT "
   "— spoken, never invented); the per-subcarrier CSI + the AoA are "
   "ABSENT on the OS RSSI lane; the range resolution c/2B is "
   f"METER-CLASS; the echo coherence is compared to C_crit = {C_CRIT}"),
 }
