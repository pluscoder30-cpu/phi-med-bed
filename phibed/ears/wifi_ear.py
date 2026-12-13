# -*- coding: utf-8 -*-
"""
phibed/ears/wifi_ear.py — the wifi ear (PT3; Law 189; IEEE 802.11bf-2025).

The host Wi-Fi CSI / 802.11bf ambient link map: multipath, occupancy/rate
proxy, reflector count (05_WAVE_CLI_DEVICE.md:109; 03_EMITTER_ARCHITECTURE
.md:80-82). The ear is OPTIONAL: absent -> DROPPED with a spoken reason
(Laws 171/2397: absent is spoken, never invented).

L7 DECLARATION: the ear's primary role is a REFLECTOR COUNTER (the room's
multipath = its coherence ledger, 05:109). The Law-189 transport term
``C_received = C_sent·(1+κ(φ−1)(1−C_channel))·e^(−d/(φ·λ_channel))`` is
carried as the pure function ``transport_decay`` (imported from the shared
``phibed.sniffer.law189`` module) and recorded in the reading (the distance
decay is computed, not merely cited).

The CSI-series helpers (``_infer_dt`` / ``_fft_peaks``) are EXTRACTED from
``07_ANNIKA_ARCHIVE_SALVAGE/scanners/frequency_scan.py:58-118``. The annika
scanners are NOT imported: they print at import, duplicate files, and pollute
``np.random`` global state (MAP.md R1/R12/R13). Only the two pure functions
are carried, with their provenance.

The Law-189 transport decay ``transport_decay`` is IMPORTED from the shared
``phibed.sniffer.law189`` module (the extension rule: weave, don't duplicate)
— the room map and the readout carry the same function and the same floor.

THE HONEST SNIFFER LANE (IEEE 802.11bf-2025). When a CSI feed is configured
(``csi_source`` — a file path, a recorded document, or a ``CsiFeed``), the ear
ingests it through ``phibed.sniffer`` and adds the real readout to the link
map: presence (yes/no), people count (0..N, a declared heuristic, +/-1), a
coarse AoA/range position (AoA decimeter-class; RSSI range meter-class,
EIRP-dependent), the CSI reflector count, the FFT peaks, and the Law-189
transport. NO room mesh, NO 3D model. A malformed or
uncertified feed is DROPPED with the reason spoken, never a partial reading
(05:112-115; Laws 171/2397). The default (no feed) stays DROPPED.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from phibed.sniffer import (CsiFormatError, DEFAULT_CHANNEL_HZ, C_LIGHT,
       build_readout, load_csi)
from phibed.sniffer.law189 import transport_decay

from .contract import EarReport, live, dropped

#: The factory-certified radio modules the bed may sense on (doc 02 A20).
CERTIFIED_MODULES = {"wifi6e-ap", "uwb-anchor"}
#: The bed adds zero transmitters of its own (A20).
BED_OWN_TRANSMITTERS: list[str] = []
Z0_OHM = 377.0   # the plane-wave impedance of free space


def _infer_dt(t: list[float]) -> tuple[float, float, float]:
 """EXTRACTED from frequency_scan.py:58-67 (annika); the CSI timestamp dt."""
 if len(t) < 3:
  return float("nan"), float("nan"), float("nan")
 dts = [t[i + 1] - t[i] for i in range(len(t) - 1)]
 dts_sorted = sorted(dts)
 med = dts_sorted[len(dts_sorted) // 2]
 mean = sum(dts) / len(dts)
 spread = max(dts_sorted) - min(dts_sorted)
 return mean, med, spread


def _fft_peaks(t: list[float], y: list[float],
    top_k: int = 6) -> list[tuple[float, float]]:
 """EXTRACTED from frequency_scan.py:69-118 (annika); numpy path only.

 Returns ``[(freq_hz, magnitude)...]`` excluding DC, Hann-windowed.
 """
 n = min(len(t), len(y))
 if n < 8:
  return []
 t = list(t[:n])
 y = list(y[:n])
 dt = (t[-1] - t[0]) / (n - 1)
 if dt <= 0:
  return []
 mu = sum(y) / n
 y0 = [v - mu for v in y]
 arr = np.asarray(y0, dtype=float)
 w = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / (n - 1))
 big_y = np.fft.rfft(arr * w)
 freqs = np.fft.rfftfreq(n, d=dt)
 mags = np.abs(big_y)
 idx = list(range(1, len(freqs)))
 idx.sort(key=lambda i: mags[i], reverse=True)
 return [(float(freqs[i]), float(mags[i])) for i in idx[:top_k]]


class WifiEar:
 """The host Wi-Fi CSI / 802.11bf ambient link map (Law 189)."""

 NAME = "wifi"

 def __init__(self, csi_frames: Optional[list[dict]] = None,
     csi_series: Optional[dict] = None,
     rf_v_m: float = 0.0,
     csi_source=None,
     csi_baseline_source=None):
  self.csi_frames = list(csi_frames or [])
  self.csi_series = csi_series or {}
  self.rf_v_m = float(rf_v_m)
  #: the CSI feed (a path, a recorded document, or a CsiFeed); the honest
  #: 802.11bf lane (presence / count / coarse position)
  self.csi_source = csi_source
  self.csi_baseline_source = csi_baseline_source

 # -- the allowlist (doc 02 A4/A20) --------------------------------------
 def allowlist(self, frames: list[dict]) -> dict:
  allowed = [f for f in frames
     if f.get("module") in CERTIFIED_MODULES and f.get("certified")]
  refused = [f for f in frames if f not in allowed]
  return {"allowed": allowed, "refused": refused,
    "n_refused": len(refused)}

 def inject_rf(self, frames: list[dict], rf_v_m: float) -> dict:
  """A 3 V/m RF injection into the CSI lane: the bitmask guard must hold
  and the session state must not change. The injected field's plane-wave
  power density (E^2/Z0) is computed, not merely labelled (A4)."""
  guard = self.allowlist(frames)
  bitmask = 0
  for fr in guard["allowed"]:
   bitmask |= int(fr.get("bit", 0))
  state_change = False
  for fr in guard["refused"]:
   if int(fr.get("bit", 0)) & bitmask:
    state_change = True
  return {"rf_v_m": float(rf_v_m),
    "rf_power_density_w_m2": float(rf_v_m) ** 2 / Z0_OHM,
    "bitmask": bitmask, "state_change": state_change,
    "guard": guard}

 def read(self) -> EarReport:
  if not self.csi_frames and not self.csi_series and not self.csi_source:
   return dropped(
    self.NAME,
    "no host Wi-Fi CSI / 802.11bf feed present; the wifi ear is "
    "optional and is DROPPED, not invented (05:112-115; Laws "
    "171/2397)")
  guard = self.allowlist(self.csi_frames)
  if not guard["allowed"] and not self.csi_source:
   return dropped(
    self.NAME,
    "no factory-certified Wi-Fi CSI frames; foreign frames are "
    "refused by the allowlist and no ambient link map is invented "
    "(doc 02 A4/A20)")
  link_map = {
   "n_certified_frames": len(guard["allowed"]),
   "n_refused_frames": guard["n_refused"],
   "n_reflectors": len(guard["allowed"]),
   "bitmask": 0,
   "occupancy_proxy": None,
   "rate_proxy": None,
   "certified_modules": sorted({f.get("module") for f in guard["allowed"]}),
   "bed_own_transmitters": list(BED_OWN_TRANSMITTERS),
  }
  for fr in guard["allowed"]:
   link_map["bitmask"] |= int(fr.get("bit", 0))
  # Law 189 transport (declared): the reflector counter's coherence
  # ledger carries the distance decay e^(-d/(phi*lambda_channel)).
  wifi_channel_hz = DEFAULT_CHANNEL_HZ
  lambda_channel_m = C_LIGHT / wifi_channel_hz
  link_map["law189_transport"] = {
   "formula": ("C_received = C_sent*(1 + kappa*(phi-1)*"
      "(1-C_channel))*exp(-d/(phi*lambda_channel))"),
   "role": ("reflector counter (the room's multipath = its "
      "coherence ledger, 05:109)"),
   "wifi_channel_hz": wifi_channel_hz,
   "lambda_channel_m": lambda_channel_m,
   "decay_at_1m": transport_decay(1.0, lambda_channel_m),
  }
  # the CSI series -> the ambient/occupancy band peaks (if present)
  if self.csi_series:
   t = self.csi_series.get("t", [])
   y = self.csi_series.get("y", [])
   if len(t) == len(y) and len(t) >= 8:
    mean_dt, med_dt, spread = _infer_dt(t)
    peaks = _fft_peaks(t, y)
    link_map["dt_mean_s"] = mean_dt
    link_map["dt_median_s"] = med_dt
    link_map["dt_spread_s"] = spread
    link_map["fft_peaks_hz"] = [round(f, 6) for f, _ in peaks]
  # THE HONEST SNIFFER LANE: a configured CSI feed -> the real readout
  # (presence / count / coarse position / reflector count / FFT peaks /
  # Law-189 transport). A malformed or uncertified feed is DROPPED.
  if self.csi_source:
   try:
    series = load_csi(self.csi_source)
    baseline = (load_csi(self.csi_baseline_source)
       if self.csi_baseline_source else None)
   except CsiFormatError as exc:
    return dropped(
     self.NAME,
     f"the configured CSI feed is malformed: {exc}; no ambient "
     f"link map is invented (05:112-115; Laws 171/2397)")
   if series.module not in CERTIFIED_MODULES or not series.certified:
    return dropped(
     self.NAME,
     f"the CSI feed's module {series.module!r} is not "
     f"factory-certified; foreign feeds are refused by the "
     f"allowlist and no ambient link map is invented "
     f"(doc 02 A4/A20)")
   readout = build_readout(series, baseline=baseline)
   link_map["sniffer"] = readout.to_dict()
   link_map["occupancy_proxy"] = readout.present
   link_map["n_csi_reflectors"] = readout.reflector_count
  # the RF injection is inert: the bitmask guard holds
  if self.rf_v_m:
   inj = self.inject_rf(self.csi_frames, self.rf_v_m)
   link_map["rf_injection"] = {
    "rf_v_m": inj["rf_v_m"],
    "rf_power_density_w_m2": inj["rf_power_density_w_m2"],
    "state_change": inj["state_change"],
   }
  if self.csi_source:
   sn = link_map["sniffer"]
   reason = (f"wifi ear LIVE: {link_map['n_certified_frames']} "
      f"certified frames, {link_map['n_refused_frames']} "
      f"refused; CSI feed -> presence={sn['present']}, "
      f"count={sn['people_count']}+/-1, "
      f"aoa={sn['coarse_position']['aoa_deg']}")
  else:
   reason = (f"wifi ear LIVE: {link_map['n_certified_frames']} "
      f"certified frames, {link_map['n_refused_frames']} "
      f"refused; bitmask {link_map['bitmask']}")
  return live(self.NAME, reason, reading=link_map)
