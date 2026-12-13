# -*- coding: utf-8 -*-
"""
corporate/devices/ekg.py — the EKG/ECG's corporate battery.

The cardiac coherence at rung 5 (the heart-rhythm rung): the heart's electrical
activity is the telemetry ear's C(t)-proxy (Law 195) + the session's bounded
saturating C(t) model (Law 206).  The apparatus goes QUIET in wave mode (no ECG
front end).
"""
from __future__ import annotations

from ._device_battery import perf, spec, std

KEY = "ekg"

SPEC = spec(
    KEY,
    "no ECG front end / no electrode array — the cardiac electrical test goes "
    "quiet in wave mode",
    "the rung-5 FIELD-CARRIED coherence (the heart-rhythm rung) + the "
    "telemetry ear's C(t)-proxy (Law 195) + the bounded C(t) model (Law 206)",
    std("IEC 60601-2-25",
       "the cardiac coherence is the C(t) model's bounded saturating "
       "trajectory (c_min > C_crit) + the telemetry C(t)-proxy",
       "ct_coherence", "telemetry_ear"),
    std("IEC 60601-2-27",
       "the ECG monitoring channel is the telemetry ear's C(t)-proxy + the "
       "HRV coherence band",
       "telemetry_ear",
       performance_criterion=perf(
           "IEC 60601-2-27 / AAMI EC13",
           "heart-rate accuracy ±10 % or ±5 bpm, whichever is greater "
           "(AAMI EC13:2002 §5.2.7; IEC 60601-2-27:2011 requires the "
           "heart-rate-meter accuracy to be determined and disclosed)",
           "AAMI EC13:2002 §5.2.7; ANSI/AAMI/IEC 60601-2-27:2011"),
       verdict="[DECLARED]"),
    std("AAMI EC13",
       "the ECG signal acquisition is the telemetry ear's readback (LIVE / "
       "DROPPED with a spoken reason, never an invented reading)",
       "telemetry_ear", "comb_invariant",
       performance_criterion=perf(
           "AAMI EC13:2002",
           "heart-rate accuracy ±10 % or ±5 bpm, whichever is greater "
           "(§5.2.7); the QRS detection performance over the MIT-BIH "
           "arrhythmia records",
           "AAMI EC13:2002 §5.2.7 (the catalog's ECG-algorithm row)"),
       verdict="[DECLARED]"),
    std("ISO 81060-2",
       "the vital-sign coherence channel is the telemetry ear's C(t)-proxy "
       "(the NIBP quantity is the κ→0 reading of the C(t) coherence)",
       "telemetry_ear",
       performance_criterion=perf(
           "ISO 81060-2",
           "mean difference test-vs-reference ≤ 5 mmHg and SD ≤ 8 mmHg "
           "(systolic + diastolic)",
           "ISO 81060-2:2018 (18_CORPORATE_PARITY/CORPORATE_BATTERIES.md "
           "§6.4)"),
       verdict="[DECLARED]"),
    std("IEC 60601-2-34",
       "the invasive blood-pressure channel is the telemetry ear's C(t)-proxy "
       "(the IBP quantity is the κ→0 reading of the C(t) coherence)",
       "telemetry_ear", "ct_coherence",
       performance_criterion=perf(
           "IEC 60601-2-34",
           "±4 mmHg @ 0; ±6 @ 150; ±9.6 @ 240; ±12 @ 300; sensor interface "
           "5 µV/V/mmHg; frequency response 10 Hz",
           "IEC 60601-2-34 accuracy table "
           "(18_CORPORATE_PARITY/CORPORATE_BATTERIES.md §6.3)"),
       verdict="[DECLARED]"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
