# -*- coding: utf-8 -*-
"""
corporate/devices/thermometer.py — the Thermometer's corporate battery.

The thermal coherence at rung 1: the body's temperature is the C(t) model's
bounded saturating trajectory (Law 206) + the rung-1 FIELD-CARRIED coherence.
The apparatus goes QUIET in wave mode (no thermometer hardware).
"""
from __future__ import annotations

from ._device_battery import perf, spec, std

KEY = "thermometer"

SPEC = spec(
    KEY,
    "no thermometer / no temperature probe — the thermal-coherence test goes "
    "quiet in wave mode",
    "the C(t) model's bounded saturating trajectory (Law 206) + the rung-1 "
    "FIELD-CARRIED coherence (the molecular vibration)",
    std("ISO 80601-2-56",
       "the thermal coherence is the C(t) model's bounded trajectory (c_min > "
       "C_crit) + the rung-1 coherence",
       "ct_coherence",
       performance_criterion=perf(
           "ISO 80601-2-56:2017",
           "±0.3 °C within the rated output range (34.0–43.0 °C); "
           "±0.4 °C within the rated extended range",
           "ISO 80601-2-56:2017 §201.12.1.101 (the catalog's thermometer "
           "row)"),
       verdict="[DECLARED]"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration"),
    std("ASTM E1112",
       "the clinical thermometer's reading is the C(t) model's κ→0 reading "
       "(the bounded saturating trajectory)",
       "ct_coherence", "comb_invariant",
       performance_criterion=perf(
           "ASTM E1112",
           "±0.1 °C (37.0–39.0 °C); ±0.2 °C (35.8–37.0 / 39.0–41.0 °C); "
           "±0.3 °C (below 35.8 / above 41.0 °C)",
           "ASTM E1112 (the catalog's thermometer row; the banded maximum "
           "permissible error)"),
       verdict="[DECLARED]"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
