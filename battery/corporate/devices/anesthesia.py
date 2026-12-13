# -*- coding: utf-8 -*-
"""
corporate/devices/anesthesia.py — the Anesthesia machine's corporate battery.

The anesthetic coherence (the consciousness) at rungs 7-8: the consciousness
level is the C(t) model's C_target = 0.95 (Law 206) + the rung-7/8
FIELD-CARRIED coherence.  The apparatus goes QUIET in wave mode (no anesthetic
gas delivery).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "anesthesia"

SPEC = spec(
    KEY,
    "no anesthetic gas delivery / no vaporiser — the consciousness-coherence "
    "test goes quiet in wave mode",
    "the C(t) model's C_target = 0.95 (Law 206; the consciousness level) + "
    "the rung-7/8 FIELD-CARRIED coherence + the φ-comb",
    std("ISO 80601-2-84",
       "the anesthetic coherence at rungs 7-8 is the C(t) model's bounded "
       "trajectory + the rung coherence",
       "ct_coherence"),
    std("IEC 60601-2-13",
       "the consciousness level is the C(t) model's C_target = 0.95 (Law 206)",
       "ct_coherence", "comb_invariant"),
    std("ISO 80601-2-80",
       "the home-healthcare life-support coherence is the C(t) model's "
       "bounded saturating trajectory",
       "ct_coherence"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
