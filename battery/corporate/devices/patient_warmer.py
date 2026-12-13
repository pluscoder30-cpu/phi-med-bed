# -*- coding: utf-8 -*-
"""
corporate/devices/patient_warmer.py — the Patient warmer's corporate battery.

The thermal coherence at rung 1: the warming is the 54-deck rung-0 floor drone
(7.83 Hz @ φ⁻¹, Law 171) + the rung-1 FIELD-CARRIED coherence.  The apparatus
goes QUIET in wave mode (no patient-warmer hardware).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "patient_warmer"

SPEC = spec(
    KEY,
    "no patient warmer / no heating element — the thermal-coherence test goes "
    "quiet in wave mode",
    "the rung-1 FIELD-CARRIED coherence (the molecular vibration) + the "
    "54-deck rung-0 floor drone (7.83 Hz @ φ⁻¹, the standby continues the "
    "respiration of the field)",
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration"),
    std("ISO 80601-2-84",
       "the thermal coherence is the φ⁻¹ floor drone (the 54-deck rung 0 = "
       "7.83 Hz; never a rest state) + the rung-1 coherence",
       "floor_drone", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
