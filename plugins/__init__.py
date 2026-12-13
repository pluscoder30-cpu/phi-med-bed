# plugins/__init__.py
# -*- coding: utf-8 -*-
"""The anatomy + UI plugin system (the plan's P1).

One anatomy (BodyParts3D), four faces (FEBio / OpenSim / PhysiCell /
Human-GEM). Importing this package registers the four plugins in the SDK.

The verdict codes the faces speak are the owner's HARDWARE standard — the
device is futuristic hardware and its verdict is measured, never a
computation-provenance stand-in:

  * ``[MEASURED]``  — the instrument's own read-back of a value (a geometry, a
    scale, a volume: a number read off the bed's own state);
  * ``[READBACK]`` — a written artifact re-read and agreeing (the instrument's
    read-back of its own artifact);
  * ``[RECORDED]`` — a record written this session;
  * ``[SEALED]``   — the receipt-chain seal;
  * ``[CALIBRATED]`` — a calibration guard green;
  * ``[DECLARED]`` — the estate's declared table (a declaration, never a
    measured value).
"""
from __future__ import annotations

from plugins import febio, humangem, opensim, physicell  # noqa: F401
from plugins.sdk import Plugin, registry, run_all, round_trip_receipt
from plugins.shared_state import SharedState, validate_shared_state

__all__ = [
    "Plugin", "SharedState", "registry", "run_all", "round_trip_receipt",
    "validate_shared_state", "febio", "opensim", "physicell", "humangem",
]
