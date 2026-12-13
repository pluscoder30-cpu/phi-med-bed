# -*- coding: utf-8 -*-
"""
phibed/ears/telemetry_ear.py — the telemetry ear (PT3; Law 195).

BLE HRV / SpO2 / CGM feeds -> the C(t)-proxy array (05_WAVE_CLI_DEVICE.md:110;
RESEARCH.md §1 PT3; the HRV coherence band is ~0.1 Hz, 04_DEVICE_DESIGN.md:102).
OPTIONAL: absent -> DROPPED with a spoken reason (Laws 171/2397).

The C(t)-proxy is a DECLARED PROXY: a deterministic function of the RR-interval
series. It is never zero (Law 171: the phi-ground)
and never below C_crit = 0.563263 (Law 183/195 — the proxy's lower bound,
NOT the phi-ground; the L4 reattribution).
"""
from __future__ import annotations

import math
from typing import Optional

from .contract import EarReport, live, dropped

from phibed import C_CRIT  # Law 183/195 (single source; the proxy's lower bound)

HRV_COHERENCE_BAND_HZ = 0.1


class TelemetryEar:
 """The BLE HRV/SpO2/CGM C(t)-proxy array (Law 195)."""

 NAME = "telemetry"

 def __init__(self, feed: Optional[dict] = None):
  self.feed = feed or {}

 def _c_proxy(self, rr_intervals: list[float]) -> list[float]:
  """The C(t)-proxy array from the RR-interval series (Law 195).

  A deterministic proxy in (C_crit, 1]: the RR-interval regularity (the
  inverse coefficient of variation) mapped onto the coherence range.
  DECLARED PROXY — the reading's standing is the sealed register.
  """
  if not rr_intervals:
   return []
  n = len(rr_intervals)
  mean = sum(rr_intervals) / n
  var = sum((x - mean) ** 2 for x in rr_intervals) / n
  sd = math.sqrt(var)
  cv = sd / mean if mean else 1.0
  c = 1.0 / (1.0 + cv)
  c = min(max(c, C_CRIT + 1e-6), 1.0)
  return [c] * n

 def read(self) -> EarReport:
  if not self.feed:
   return dropped(
    self.NAME,
    "no BLE HRV/SpO2/CGM feed present; the telemetry ear is "
    "optional and is DROPPED, not invented (05:112-115; Laws "
    "171/2397)")
  rr = self.feed.get("hrv_rr_intervals") or []
  spo2 = self.feed.get("spo2")
  cgm = self.feed.get("cgm")
  c_proxy = self._c_proxy(rr)
  reading = {
   "hrv_rr_intervals": len(rr),
   "spo2": spo2,
   "cgm": cgm,
   "hrv_coherence_band_hz": HRV_COHERENCE_BAND_HZ,
   "C_proxy": c_proxy,
   "C_proxy_mean": (sum(c_proxy) / len(c_proxy)) if c_proxy else None,
   "declared": "a deterministic proxy whose standing is the sealed register",
  }
  reason = (f"telemetry ear LIVE: {len(rr)} RR intervals, "
     f"SpO2={spo2}, CGM={cgm}; C(t)-proxy mean "
     f"{reading['C_proxy_mean']}")
  return live(self.NAME, reason, reading=reading)
