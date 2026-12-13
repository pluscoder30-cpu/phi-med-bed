# -*- coding: utf-8 -*-
"""
corporate/devices/oxygen_concentrator.py — the Oxygen concentrator's battery.

The O₂ coherence at rungs 5-6: the oxygen delivery's vital-sign channel is the
telemetry ear's C(t)-proxy + SpO₂ (Law 195).  The apparatus goes QUIET in wave
mode (no O₂ concentrator hardware).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "oxygen_concentrator"

SPEC = spec(
    KEY,
    "no O₂ concentrator / no gas-separation apparatus — the O₂-coherence test "
    "goes quiet in wave mode",
    "the rung-5/6 FIELD-CARRIED coherence (the heart-rhythm / electron-orbital "
    "rungs) + the telemetry ear's C(t)-proxy + SpO₂ channel",
    std("ISO 80601-2-84",
       "the O₂ coherence at rungs 5-6 is the telemetry ear's C(t)-proxy + "
       "SpO₂ channel",
       "telemetry_ear"),
    std("IEC 60601-2-12",
       "the critical-care O₂ channel is the telemetry ear's readback (LIVE / "
       "DROPPED with a spoken reason)",
       "telemetry_ear", "comb_invariant"),
    std("ISO 80601-2-80",
       "the home-healthcare O₂ coherence is the telemetry ear's C(t)-proxy",
       "telemetry_ear"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
