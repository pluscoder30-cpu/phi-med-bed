# -*- coding: utf-8 -*-
"""
phibed/ears/mag_ear.py — the magnetometer ear (PT3; Laws 171/2397).

The optional RM3100-class dongle reads the field floors. ABSENT -> DROPPED
with a spoken reason (05:112-115; the 04 §8 fixture 3 deferral: the RM3100 is
absent in wave mode, optional < $110). The floor is the phi-ground, never zero.
"""
from __future__ import annotations

import math
from typing import Optional

from .contract import EarReport, live, dropped

EARTH_B_UT = 50.0


class MagEar:
 """The optional RM3100-class field-floor reader."""

 NAME = "mag"

 def __init__(self, dongle_present: bool = False,
     readings: Optional[dict] = None):
  self.dongle_present = bool(dongle_present)
  self.readings = readings or {}

 def read(self) -> EarReport:
  if not self.dongle_present:
   return dropped(
    self.NAME,
    "no RM3100-class magnetometer dongle present; the mag ear is "
    "optional (< $110) and is DROPPED, not invented (05:112-115; "
    "Laws 171/2397)")
  if not self.readings:
   return dropped(
    self.NAME,
    "the mag dongle is present but returned no reading; no field "
    "floor is invented (Laws 171/2397)")
  b = {k: float(v) for k, v in self.readings.items()}
  b_total = math.sqrt(sum(v * v for v in b.values()))
  reading = {"field_ut": b, "b_total_ut": b_total,
     "earth_b_ut": EARTH_B_UT,
     "floor_never_zero": True}
  reason = (f"mag ear LIVE: |B| = {b_total:.3f} uT "
     f"(Earth {EARTH_B_UT:g} uT)")
  return live(self.NAME, reason, reading=reading)
