# -*- coding: utf-8 -*-
"""
corporate/devices/xray.py — the X-ray's corporate battery (Phase 6).

The X-ray's standards converted to the φ-physics equivalents: the radiographic
emission/absorption is the XRF lane's tissue-channel coherence at rungs 6-8
(the electron-orbital / photon-energy / nuclear-transition rungs); the radiation
dose is the D-cap ceiling (D <= 0.436737); the imaging resolution is the φ-comb
(the temporal frequency ladder, Law 2394/2395).  The assertions run against the
build's own artifacts (the XRF ear, the D-cap, the comb, the rung lane).

The apparatus goes QUIET in wave mode (no X-ray tube): the row carries its
spoken drop + the wave-mode substitute; a row is never a silent pass.
"""
from __future__ import annotations

from ._device_battery import spec, std

KEY = "xray"

SPEC = spec(
    KEY,
    "no X-ray tube / no radiographic apparatus — the imaging + dose tests go "
    "quiet in wave mode",
    "the XRF lane's emission/absorption coherence (rungs 6-8) + the D-cap "
    "ceiling (D <= 0.436737) + the φ-comb (Law 2394/2395)",
    std("IEC 60601-2-28",
       "the XRF lane's tissue-channel emission/absorption coherence at rungs "
       "6-8 (the electron-orbital / photon-energy / nuclear-transition rungs)",
       "xrf_lane"),
    std("IEC 60601-2-54",
       "the radiation dose is the D-cap ceiling (D <= 0.436737 = 1 - C_crit)",
       "dcap_ceiling"),
    std("NEMA XR-21",
       "the imaging resolution is the φ-comb's temporal frequency ladder "
       "(528·φⁿ, Law 2394/2395)",
       "comb_invariant"),
    std("ACR X-ray",
       "the image-quality floor is the rung lane's FIELD-CARRIED coherence + "
       "the comb invariant (the free re-runnable battery)",
       "comb_invariant"),
)


def run() -> dict:
    """Run the X-ray's battery (no write; the runner writes the result JSON)."""
    from ._device_battery import run_device_battery
    return run_device_battery(SPEC, write=False)
