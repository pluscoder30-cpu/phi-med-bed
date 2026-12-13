# -*- coding: utf-8 -*-
"""
corporate/devices/electrosurgical.py — the Electrosurgical unit's battery.

The electrocautery coherence at rungs 6-7: the cut/coagulate energy is the
D-cap ceiling (D <= 0.436737) + the rung-6/7 FIELD-CARRIED coherence.  The
apparatus goes QUIET in wave mode (no electrosurgical generator).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "electrosurgical"

SPEC = spec(
    KEY,
    "no electrosurgical generator / no RF cutter — the electrocautery-coherence "
    "test goes quiet in wave mode",
    "the D-cap ceiling (D <= 0.436737 = 1 - C_crit) + the rung-6/7 "
    "FIELD-CARRIED coherence + the φ-comb",
    std("IEC 60601-2-2",
       "the electrocautery coherence is the D-cap ceiling (the delivered "
       "energy budget) + the rung-6/7 coherence",
       "dcap_ceiling"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration",
       "comb_invariant"),
    std("ISO 80601-2-77",
       "the robotically-assisted motion coherence is the D-cap ceiling + the "
       "comb's delivery timing",
       "dcap_ceiling", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
