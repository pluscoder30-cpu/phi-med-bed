# -*- coding: utf-8 -*-
"""
corporate/devices/pulse_oximeter.py — the Pulse oximeter's corporate battery.

The optical coherence (SpO₂) at rungs 6-7: the blood's oxygen saturation is
the telemetry ear's C(t)-proxy + SpO₂ channel (Law 195).  The apparatus goes
QUIET in wave mode (no pulse-oximeter hardware).
"""
from __future__ import annotations

from ._device_battery import perf, spec, std

KEY = "pulse_oximeter"

SPEC = spec(
    KEY,
    "no pulse oximeter / no optical SpO₂ sensor — the optical-coherence test "
    "goes quiet in wave mode",
    "the rung-6/7 FIELD-CARRIED coherence (the electron-orbital / photon-energy "
    "rungs) + the telemetry ear's C(t)-proxy + SpO₂ channel",
    std("ISO 80601-2-61",
       "the optical coherence (SpO₂) at rungs 6-7 is the telemetry ear's "
       "C(t)-proxy + SpO₂ channel",
       "telemetry_ear",
       performance_criterion=perf(
           "ISO 80601-2-61",
           "SpO₂ accuracy (ARMS) ≤ 4.0 % over 70–100 % SaO₂ (2017); "
           "≤ 3.0 % with 95 % confidence (2026); pulse-rate accuracy "
           "cl. 201.12.1.104",
           "ISO 80601-2-61:2017 cl. 201.12.1.101; ISO 80601-2-61:2026 "
           "(the catalog's SpO₂ row — the 2026 edition tightens 4.0 % → "
           "3.0 %)"),
       verdict="[DECLARED]"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration",
       "comb_invariant"),
    std("ISO 80601-2-84",
       "the life-support optical coherence is the telemetry ear's readback "
       "(LIVE / DROPPED with a spoken reason)",
       "telemetry_ear"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
