# -*- coding: utf-8 -*-
"""
corporate/devices/defibrillator.py — the Defibrillator's corporate battery.

The cardiac coherence reset at rung 5: the delivered energy is the D-cap
ceiling (D <= 0.436737) + the C(t) model's re-coherence (the reading restored
above C_crit, Law 195).  The apparatus goes QUIET in wave mode (no defibrillator
hardware).
"""
from __future__ import annotations

from ._device_battery import perf, spec, std

KEY = "defibrillator"

SPEC = spec(
    KEY,
    "no defibrillator / no delivered-energy apparatus — the cardiac reset test "
    "goes quiet in wave mode",
    "the C(t) model's re-coherence (c_min > C_crit, Law 195) + the rung-5 "
    "FIELD-CARRIED coherence + the φ-comb (the energy-delivery timing)",
    std("IEC 60601-2-4",
       "the cardiac coherence reset is the C(t) model's bounded saturating "
       "trajectory (the reading restored above C_crit)",
       "ct_coherence",
       performance_criterion=perf(
           "IEC 60601-2-4:2010",
           "delivered energy within ±3 J or ±15 %, whichever is greater, at "
           "any energy level (loads 25/50/75/100/125/150/175 Ω)",
           "IEC 60601-2-4:2010 §201.12.1 (the catalog's defibrillator row)"),
       verdict="[DECLARED]"),
    std("AAMI DF80",
       "the delivered-energy ceiling is the C(t) model's bounded trajectory + "
       "the comb's delivery timing (the D-cap is the declared energy budget)",
       "ct_coherence", "comb_invariant"),
    std("IEC 60601-2-27",
       "the cardiac monitoring channel is the C(t) model (the κ→0 reading of "
       "the cardiac coherence)",
       "ct_coherence"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
