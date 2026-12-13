# -*- coding: utf-8 -*-
"""
corporate/devices/blood_glucose.py — the Blood glucose's corporate battery.

The glucose coherence at rung 1: the metabolic state is the DNA register's
three-stage display.  The apparatus goes QUIET in wave mode (no glucose assay).
"""
from __future__ import annotations

from ._device_battery import perf, spec, std

KEY = "blood_glucose"

SPEC = spec(
    KEY,
    "no glucose assay / no blood sample — the glucose-coherence test goes "
    "quiet in wave mode",
    "the register's gene/frequency coherence (the metabolic state) + the "
    "rung-1 FIELD-CARRIED coherence (the molecular vibration)",
    std("ISO 15197",
       "the glucose coherence is the register's metabolic contrast (the "
       "three-stage display)",
       "register_contrast",
       performance_criterion=perf(
           "ISO 15197:2013",
           "95 % of results within ±15 mg/dL (<100 mg/dL) or ±15 % "
           "(≥100 mg/dL); 99 % within the Consensus Error Grid zones A+B",
           "ISO 15197:2013 §6.3.1/§6.3.7 (the catalog's glucose row)"),
       verdict="[DECLARED]"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration"),
    std("CLSI C46",
       "the metabolic-analysis quantity is the κ→0 reading of the register's "
       "gene/frequency coherence",
       "register_contrast", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
