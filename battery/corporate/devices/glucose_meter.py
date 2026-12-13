# -*- coding: utf-8 -*-
"""
corporate/devices/glucose_meter.py — the Glucose meter's corporate battery.

The BGL at rung 1: the blood glucose level is the DNA register's metabolic
contrast (the three-stage display).  The apparatus goes QUIET in wave mode (no
glucose meter hardware).
"""
from __future__ import annotations

from ._device_battery import perf, spec, std

KEY = "glucose_meter"

SPEC = spec(
    KEY,
    "no glucose meter / no test strip — the BGL test goes quiet in wave mode",
    "the register's gene/frequency coherence (the metabolic state) + the "
    "rung-1 FIELD-CARRIED coherence (the molecular vibration)",
    std("ISO 15197",
       "the BGL is the register's metabolic contrast (the three-stage "
       "display: QUANTIZED / FIELD-CARRIED / DEGENERATE)",
       "register_contrast",
       performance_criterion=perf(
           "ISO 15197:2013",
           "95 % of results within ±15 mg/dL (<100 mg/dL) or ±15 % "
           "(≥100 mg/dL); 99 % within the Consensus Error Grid zones A+B",
           "ISO 15197:2013 §6.3.1/§6.3.7 (the catalog's glucose row)"),
       verdict="[DECLARED]"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration",
       "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
