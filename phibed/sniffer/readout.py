# -*- coding: utf-8 -*-
"""phibed/sniffer/readout.py — the honest Wi-Fi-sniffer readout.

Combines the three estimators (presence / people count / coarse position)
with the reflector count, the FFT peaks, and the Law-189 transport decay into
one ``SnifferReadout``. Every field carries its declared method and tolerance;
the readout is a measurement, not a render.

The honest bounds (UI_DESIGN §1.2/§4):
 * presence — yes/no (the 802.11bf presence method);
 * count  — 0..N, a DECLARED HEURISTIC with a +/-1 tolerance;
 * position — a coarse AoA + range (AoA decimeter-class; the RSSI range
    meter-class, EIRP-dependent);
 * resolution — the range resolution ``c/2B = 7.4948 m`` at 20 MHz is
    reported, not hidden (METER-CLASS; decimeter-class is the
    AoA only);
 * room map — the coherence ledger (the CIR delay spread); the walls are
    the field's coherence boundaries (the FDTD lane, phase 4);
 * people  — the person targeting (the Law-190 lock-on + the carrier
    signature + the peak-frequency separations (the separability
    measure)), capped at 6.
NO room mesh, NO 3D model, NO point cloud.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .cir import reflector_count
from .csi_io import DEFAULT_CHANNEL_HZ, CsiSeries
from .echolocation import estimate_echolocation
from .law189 import transport_decay
from .people import MAX_PEOPLE, estimate_people
from .room import build_room_map
from .estimators import (
 COUNT_TOLERANCE,
 POSITION_AOA_TOLERANCE_DEG,
 POSITION_RANGE_TOLERANCE_M,
 POSITION_TOLERANCE_M,
 PRESENCE_ABS_THRESHOLD,
 PRESENCE_RATIO_THRESHOLD,
 CountResult,
 PresenceResult,
 PositionResult,
 estimate_count,
 estimate_presence,
 estimate_position,
)

#: The declared wifi channel (the one constant the wifi ear carries too).
WIFI_CHANNEL_HZ = DEFAULT_CHANNEL_HZ


@dataclass
class SnifferReadout:
 """The real Wi-Fi-sniffer readout (every field declared)."""

 present: bool
 presence: dict
 people_count: int
 count: dict
 coarse_position: dict
 reflector_count: Optional[int]
 fft_peaks_hz: list
 law189_transport: dict
 channel_hz: float
 bandwidth_hz: float
 range_resolution_m: float
 room_map: dict
 echo_map: dict
 detected: dict
 people: dict
 method: str
 declared_bounds: dict
 source: str
 meta: dict = field(default_factory=dict)

 def to_dict(self) -> dict:
  return {
   "present": self.present,
   "presence": self.presence,
   "people_count": self.people_count,
   "count": self.count,
   "coarse_position": self.coarse_position,
   "reflector_count": self.reflector_count,
   "fft_peaks_hz": self.fft_peaks_hz,
   "law189_transport": self.law189_transport,
   "channel_hz": self.channel_hz,
   "bandwidth_hz": self.bandwidth_hz,
   "range_resolution_m": self.range_resolution_m,
   "room_map": self.room_map,
   "echo_map": self.echo_map,
   "detected": self.detected,
   "people": self.people,
   "method": self.method,
   "declared_bounds": self.declared_bounds,
   "source": self.source,
   "meta": self.meta,
  }


def _fft_peaks_hz(series: CsiSeries) -> list:
 """The FFT peaks of the mean CSI amplitude (the extracted annika helper).

 Imported lazily from ``phibed.ears.wifi_ear`` to avoid a circular import;
 the helper is EXTRACTED from ``07_ANNIKA_ARCHIVE_SALVAGE/scanners/
 frequency_scan.py:69-118`` (the provenance is carried there).
 """
 from phibed.ears.wifi_ear import _fft_peaks
 y = series.amplitude.mean(axis=1)
 return [round(f, 6) for f, _ in _fft_peaks(
  list(series.timestamps), list(y), top_k=6)]


def _law189_transport(series: CsiSeries) -> dict:
 """The Law-189 transport term (the reflector counter's coherence ledger)."""
 lam = series.lambda_m
 return {
  "formula": ("C_received = C_sent*(1 + kappa*(phi-1)*"
     "(1-C_channel))*exp(-d/(phi*lambda_channel))"),
  "role": ("reflector counter (the room's multipath = its coherence "
     "ledger, 05:109)"),
  "wifi_channel_hz": series.channel_hz,
  "lambda_channel_m": lam,
  "decay_at_1m": transport_decay(1.0, lam),
 }


def build_readout(series: CsiSeries,
     baseline: Optional[CsiSeries] = None,
     kappa: float = 0.0) -> SnifferReadout:
 """Build the honest sniffer readout from a CSI series.

 ``kappa`` is the Law-0030 coupling: the echo map + the deviation + the
 detected are the κ-coupled φ-form (the readings composed with the room's
 528-carrier ground). The default κ=0 reproduces the built readout EXACTLY
 (the degenerate proof).
 """
 presence = estimate_presence(series, baseline=baseline)
 count = estimate_count(series, presence=presence)
 position = estimate_position(series)
 echo = estimate_echolocation(series, baseline, kappa=kappa)
 room_map = build_room_map(series, baseline, echo=echo, kappa=kappa)
 people = estimate_people(series, count=count, position=position,
        room_map=room_map, echo=echo, kappa=kappa)

 declared_bounds = {
  "presence": ("yes/no; the 802.11bf presence method (a temporal "
      "variance threshold)"),
  "people_count": (f"0..N; a DECLARED HEURISTIC — the DETECTED sources "
       f"(the echolocation lane: the deviation's clusters + "
       f"the motion's components) with a "
       f"+/-{COUNT_TOLERANCE} tolerance"),
  "coarse_position": (
   f"AoA +/-{POSITION_AOA_TOLERANCE_DEG:.0f} deg (decimeter-class) "
   f"and range +/-{POSITION_RANGE_TOLERANCE_M:.1f} m "
   f"(METER-CLASS, EIRP-dependent: a passive sniffer does not know "
   f"the AP's EIRP/TPC); the combined position tolerance is "
   f"+/-{POSITION_TOLERANCE_M:.1f} m"),
  "range_resolution": (
   f"c/2B = {series.range_resolution_m:.4f} m at "
   f"{series.bandwidth_hz / 1e6:.0f} MHz (METER-CLASS — the physical "
   f"bound; decimeter-class is the AoA only; NO mm-class claim)"),
  "room_map": ("the coherence ledger (the CIR delay spread, c/2B = "
      "7.4948 m at 20 MHz — METER-CLASS); the walls are the "
      "field's coherence boundaries (the FDTD lane, phase 4)"),
  "echo_map": ("the STATIC echo structure (the CIR taps' ranges + the "
      "Law-189 coherence); the person is the echo that DEVIATES "
      "from it (a stationary person = a static deviation; a "
      "moving person = a time-varying deviation + the Doppler)"),
  "phi_coupling": (
   "the reading is the κ-coupled φ-form of Law 0030: "
   "reading_phi(kappa) = reading_static*(1+kappa*(phi-1)) + "
   "kappa*phi^-1*ground, the ground = the room's 528-carrier map "
   "(the echo map's per-tap Law-189 coherence — the field-supplied "
   "standing coherence); the default kappa=0 reproduces the built "
   "reading EXACTLY (the degenerate proof); the floor is never zero "
   "(Law 171)"),
  "detected": ("the DETECTED sources = the persons (the deviation's "
      "clusters + the motion's components), NO hardcoded count; "
      "the per-subcarrier CSI + the AoA are ABSENT on the OS RSSI "
      "lane (declared, never invented)"),
  "people": (f"the person targeting (Law 190 recognition = coherence "
     f"matching): the count is the DETECTED sources (the "
     f"echolocation lane: the deviation's clusters + the motion's "
     f"components; NO hardcoded count) with a declared "
     f"+/-{COUNT_TOLERANCE} tolerance, capped at MAX_PEOPLE = "
     f"{MAX_PEOPLE}; the lock-on's confidence is the match "
     f"strength R = <peak|rung>^(phi^-1), a DECLARED measure "
     f"(the overlap 2ab/(a^2+b^2) is a CHOSEN normalized "
     f"measure, not the corpus's resonance(a,b) nor its "
     f"harmonic addition; the ^(phi^-1) exponent is C02's "
     f"phi-resonance router; the nearest-rung coherence is "
     f"always >= 0.9717); the spacing is the peak-frequency "
     f"separations (the separability measure), not a spatial "
     f"coherence length; the position's tolerances are the AoA "
     f"decimeter-class / the range meter-class"),
  "not_provided": ("NO room mesh, NO 3D model, NO point cloud, NO "
       "body image (UI_DESIGN §1.2/§4)"),
  "field_validation": (
   "tolerances are declared from synthetic fixtures; a real "
   "802.11bf hardware capture is required for field validation"),
 }

 return SnifferReadout(
  present=presence.present,
  presence={
   "present": presence.present,
   "variance": presence.variance,
   "baseline_variance": presence.baseline_variance,
   "ratio": presence.ratio,
   "threshold": presence.threshold,
   "method": presence.method,
   "confidence": round(presence.confidence, 6),
  },
  people_count=people["count"],
  count={
   "count": count.count,
   "peaks": [{"freq_hz": round(f, 6), "magnitude": round(m, 6)}
      for f, m in count.peaks],
   "method": count.method,
   "tolerance": count.tolerance,
   "confidence": round(count.confidence, 6),
  },
  coarse_position={
   "aoa_deg": (None if position.aoa_deg is None
      else round(position.aoa_deg, 3)),
   "range_m": (None if position.range_m is None
      else round(position.range_m, 3)),
   "x_m": (None if position.x_m is None
     else round(position.x_m, 3)),
   "y_m": (None if position.y_m is None
     else round(position.y_m, 3)),
   "method": position.method,
   "aoa_tolerance_deg": position.aoa_tolerance_deg,
   "range_tolerance_m": position.range_tolerance_m,
   "position_tolerance_m": position.position_tolerance_m,
   "confidence": round(position.confidence, 6),
  },
  reflector_count=reflector_count(series),
  fft_peaks_hz=_fft_peaks_hz(series),
  law189_transport=_law189_transport(series),
  channel_hz=series.channel_hz,
  bandwidth_hz=series.bandwidth_hz,
  range_resolution_m=series.range_resolution_m,
  room_map=room_map,
  echo_map=echo["echo_map"],
  detected=echo["detected"],
  people=people,
  method=("the honest 802.11bf readout: presence + people count + a "
    "coarse AoA/range position + the person targeting (the "
    "Law-190 lock-on, up to 6); no geometry beyond that"),
  declared_bounds=declared_bounds,
  source=series.source,
  meta={
   "n_packets": series.n_packets,
   "n_subcarriers": series.n_subcarriers,
   "n_antennas": series.n_antennas,
   "module": series.module,
   "certified": series.certified,
   "dt_s": series.dt_s,
   "synthetic": bool((series.metadata or {}).get("synthetic", False)),
   "generator": (series.metadata or {}).get("generator"),
   "presence_threshold_ratio": PRESENCE_RATIO_THRESHOLD,
   "presence_threshold_abs": PRESENCE_ABS_THRESHOLD,
   "kappa": float(kappa),
  },
 )
