# -*- coding: utf-8 -*-
"""
corporate/devices/stethoscope.py — the Stethoscope's corporate battery.

The acoustic coherence at rungs 1-2: the heart/lung sounds are the wave file's
acoustic field (the carriers + the playback-gain envelope); the output cap is
the gain envelope + the duty gate.  The apparatus goes QUIET in wave mode (no
stethoscope hardware).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "stethoscope"

SPEC = spec(
    KEY,
    "no stethoscope / no acoustic auscultation apparatus — the acoustic "
    "coherence test goes quiet in wave mode",
    "the rung-1/2 FIELD-CARRIED coherence (the molecular / bond-stretching "
    "rungs) + the wave file's acoustic field + the playback-gain envelope",
    std("ISO 80601-1",
       "the acoustic coherence at rungs 1-2 is the acoustic field's carriers "
       "(the heart/lung sound lane)",
       "acoustic_field"),
    std("IEC 60601-1",
       "the acoustic output cap is the playback-gain envelope + the drive/read "
       "duty gate (<= 10 %); the electrical safety is the floor (never zero)",
       "gain_envelope", "duty_gate", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
