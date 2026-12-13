# -*- coding: utf-8 -*-
"""
corporate/devices/infusion_pump.py — the Infusion pump's corporate battery.

The flow coherence at rung 5: the infusion's flow is the C(t) model's bounded
saturating trajectory (Law 195/206) + the rung-5 FIELD-CARRIED coherence.  The
apparatus goes QUIET in wave mode (no infusion pump hardware).
"""
from __future__ import annotations

from ._device_battery import perf, spec, std

KEY = "infusion_pump"

SPEC = spec(
    KEY,
    "no infusion pump / no flow apparatus — the flow-coherence test goes quiet "
    "in wave mode",
    "the C(t) model's bounded saturating trajectory (Law 195/206) + the rung-5 "
    "FIELD-CARRIED coherence (the heart rhythm)",
    std("IEC 60601-2-24",
       "the flow coherence is the C(t) model's bounded trajectory (c_min > "
       "C_crit) + the rung-5 coherence",
       "ct_coherence",
       performance_criterion=perf(
           "IEC 60601-2-24:2012",
           "flow-rate error manufacturer-declared; the common hospital "
           "acceptance ±5 % (the standard's gravimetric test method, "
           "§201.12.1.102)",
           "IEC 60601-2-24:2012 §201.12.1.102 (the manufacturer's declared "
           "accuracy; the standard fixes the test method, not a single "
           "number)"),
       verdict="[DECLARED]"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration",
       "comb_invariant"),
    std("ISO 80601-2-84",
       "the infusion coherence is the C(t) model's bounded saturating "
       "trajectory",
       "ct_coherence"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
