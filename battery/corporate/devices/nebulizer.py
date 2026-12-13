# -*- coding: utf-8 -*-
"""
corporate/devices/nebulizer.py — the Nebulizer's corporate battery.

The aerosol coherence at rungs 1-2: the aerosolised medication's particle
distribution is the wave file's acoustic field (the carriers + the
playback-gain envelope); the output cap is the gain envelope + the duty gate.
The apparatus goes QUIET in wave mode (no nebuliser hardware).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "nebulizer"

SPEC = spec(
    KEY,
    "no nebuliser / no aerosol generator — the aerosol-coherence test goes "
    "quiet in wave mode",
    "the rung-1/2 FIELD-CARRIED coherence (the molecular / bond-stretching "
    "rungs) + the wave file's acoustic field + the playback-gain envelope",
    std("ISO 80601-2-84",
       "the aerosol coherence at rungs 1-2 is the acoustic field's carriers "
       "(the wave file's acoustic lane)",
       "acoustic_field"),
    std("IEC 60601-2-12",
       "the aerosol output cap is the playback-gain envelope + the drive/read "
       "duty gate (<= 10 %)",
       "gain_envelope", "duty_gate", "comb_invariant"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
