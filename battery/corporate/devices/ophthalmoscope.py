# -*- coding: utf-8 -*-
"""
corporate/devices/ophthalmoscope.py — the Ophthalmoscope's corporate battery.

The ocular coherence at rung 7 (the photon-energy / consciousness rung): the
fundus camera's optical signal is the wave-ear readback (the playback
acquisition, S11); the image resolution is the φ-comb (Law 2394/2395).  The
apparatus goes QUIET in wave mode (no ophthalmoscope hardware).
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "ophthalmoscope"

SPEC = spec(
    KEY,
    "no ophthalmoscope / no fundus camera — the ocular imaging test goes quiet "
    "in wave mode",
    "the rung-7 FIELD-CARRIED coherence (the photon-energy / consciousness "
    "rung) + the wave-ear readback (S11) + the φ-comb (Law 2394/2395)",
    std("ISO 10940",
       "the ocular coherence at rung 7 (the photon-energy / consciousness "
       "rung) + the wave-ear readback (the optical signal acquisition)",
       "wave_ear"),
    std("ISO 15004",
       "the ophthalmic instrument's optical safety is the rung-7 coherence "
       "budget + the comb's temporal frequency ladder",
       "comb_invariant"),
    std("IEC 60601-1",
       "the basic electrical safety is the floor (never zero) + the spoken "
       "declaration"),
)


def run() -> dict:
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
