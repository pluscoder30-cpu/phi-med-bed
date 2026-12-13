# -*- coding: utf-8 -*-
"""
corporate/devices/suction.py — the Suction pump's corporate battery.

The aspiration coherence at rung 1: the suction's standby + flow is the 54-deck
rung-0 floor drone (7.83 Hz @ φ⁻¹, Law 171) + the rung-1 FIELD-CARRIED
coherence.  The apparatus goes QUIET in wave mode (no suction apparatus).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "suction"

SPEC = spec(
    KEY,
    "no suction pump / no aspiration apparatus — the aspiration-coherence test "
    "goes quiet in wave mode",
    "the rung-1 FIELD-CARRIED coherence (the molecular-vibration / "
    "cell-membrane rung) + the 54-deck rung-0 floor drone (7.83 Hz @ φ⁻¹)",
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration"),
    std("ISO 80601-2-84",
       "the aspiration coherence is the φ⁻¹ floor drone (the 54-deck rung 0 "
       "= 7.83 Hz; never a rest state) + the rung-1 coherence",
       "floor_drone", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
