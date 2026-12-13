# -*- coding: utf-8 -*-
"""
corporate/devices/iabp.py — the Intra-aortic balloon pump's corporate battery.

The cardiac assist coherence at rung 5: the counterpulsation is the C(t) model's
beat (the bounded saturating trajectory, Law 206).  The apparatus goes QUIET in
wave mode (no intra-aortic balloon hardware).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "iabp"

SPEC = spec(
    KEY,
    "no intra-aortic balloon / no counterpulsation apparatus — the cardiac "
    "assist test goes quiet in wave mode",
    "the C(t) model's bounded saturating trajectory (the counterpulsation "
    "beat, Law 206) + the rung-5 FIELD-CARRIED coherence",
    std("ISO 80601-2-84",
       "the cardiac assist coherence is the C(t) model's bounded trajectory "
       "(c_min > C_crit)",
       "ct_coherence"),
    std("IEC 60601-2-12",
       "the critical-care counterpulsation is the C(t) model's beat + the "
       "comb's delivery timing",
       "ct_coherence", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
