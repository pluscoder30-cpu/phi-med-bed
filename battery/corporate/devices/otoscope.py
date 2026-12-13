# -*- coding: utf-8 -*-
"""
corporate/devices/otoscope.py — the Otoscope's corporate battery.

The aural coherence at rungs 1-2 (the molecular-vibration / bond-stretching
rungs): the ear canal's acoustic field is the wave file's carriers + the
playback-gain envelope; the output-power cap is the gain envelope + the duty
gate.  The apparatus goes QUIET in wave mode (no otoscope hardware).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "otoscope"

SPEC = spec(
    KEY,
    "no otoscope / no aural apparatus — the aural imaging test goes quiet in "
    "wave mode",
    "the rung-1/2 FIELD-CARRIED coherence (the molecular / bond-stretching "
    "rungs) + the wave file's acoustic field + the playback-gain envelope",
    std("ISO 10940",
       "the aural coherence at rungs 1-2 + the acoustic field's carriers "
       "(the wave file's acoustic lane)",
       "acoustic_field"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration"),
    std("ISO 15004",
       "the acoustic output is the playback-gain envelope + the drive/read "
       "duty gate (<= 10 %)",
       "gain_envelope", "duty_gate", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
