# -*- coding: utf-8 -*-
"""
corporate/devices/distillation.py — the Distillation machine's corporate battery.

The water coherence at rung 0 (the carrier anchor / healing base): the water
purification is the 54-deck rung-0 floor drone (7.83 Hz @ φ⁻¹, Law 171) + the
rung-0 FIELD-CARRIED coherence.  The apparatus goes QUIET in wave mode (no
distillation apparatus).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "distillation"

SPEC = spec(
    KEY,
    "no distillation apparatus / no boiler-condenser — the water-coherence "
    "test goes quiet in wave mode",
    "the rung-0 FIELD-CARRIED coherence (the water / carrier-anchor / "
    "healing-base rung) + the 54-deck rung-0 floor drone (7.83 Hz @ φ⁻¹)",
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration"),
    std("ISO 80601-2-84",
       "the water coherence at rung 0 is the φ⁻¹ floor drone (the 54-deck "
       "rung 0 = 7.83 Hz; NOT the body ladder's rung 0 = 528 Hz) + the rung-0 "
       "coherence",
       "floor_drone", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
