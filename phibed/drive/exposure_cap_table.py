# -*- coding: utf-8 -*-
"""
phibed/drive/exposure_cap_table.py — the ONE canonical EXPOSURE_CAP table.

PT5 (BUILD_PLAN Task 5; MAP.md §6 R11): the 04_DEVICE_DESIGN.md §3 compiler
asserts ``amps <= EXPOSURE_CAP[op_mode][(envelope)]``. This module is the
single implementation; the P4 ``battery/corporate/exposure_cap_table.py`` is
a provenance copy only (the wave-mode playback-gain envelope), never the
compiler's source of truth.

Anchors (corrected arithmetic only, RESEARCH §0):
 * default 190 µT (04:79-81,157; 02:23)
 * supervised 250 µT (5x Earth; 04:79-81; super_field.py:22-23)
 * 190/250 = 76 % (the 04-doc 72 % is a declared error)
 * the 50 Hz ripple row: IEC 62233 consumer EMF, 100 µT @ 50 Hz @ 30 cm
 (02:37; RESEARCH §2)

The cap is a magnetic-field DENSITY limit (like the D-cap), independent of the
rung's in-file ladder weight: the ladder weight is an encoding, not a dose
scale. The rung key selects the envelope row (the 04 §3 parameter table is
per-voxel per-rung), so the compiler's assertion ``amp <= EXPOSURE_CAP[mode]
[rung]`` is uniform across rungs.
"""
from __future__ import annotations

from phibed import PHI_INV # noqa: F401 (carried for the ladder-weight note)

#: The ladder rungs the table is indexed by (the 10-rung 528·φᵏ comb).
N_RUNGS = 10

#: The mode caps (the headline anchors: 190 µT default / 250 µT supervised).
EXPOSURE_CAP_MODE_U_T = {
 "default": 190.0,
 "supervised": 250.0,
}

#: The Earth field (the 250 µT crown is 5x Earth; super_field.py).
EARTH_B_U_T = 50.0

#: The IEC 62233 consumer-EMF 50 Hz ripple row (100 µT @ 30 cm).
RIPPLE_50HZ_U_T = 100.0


def _build_table() -> dict:
 table: dict = {}
 for mode, cap in EXPOSURE_CAP_MODE_U_T.items():
  row = {k: float(cap) for k in range(N_RUNGS)}
  row["ripple_50hz"] = float(RIPPLE_50HZ_U_T)
  table[mode] = row
 return table


#: The ONE canonical table: ``EXPOSURE_CAP[mode][rung]`` (µT).
EXPOSURE_CAP = _build_table()

#: The modes the table carries.
MODES = tuple(EXPOSURE_CAP_MODE_U_T)


def cap_for(mode: str, rung: int) -> float:
 """The exposure cap for a mode + rung (µT)."""
 return float(EXPOSURE_CAP[mode][int(rung)])


def ripple_50hz(mode: str = "default") -> float:
 """The 50 Hz ripple row (µT)."""
 return float(EXPOSURE_CAP[mode]["ripple_50hz"])


def check_amplitude(amplitude_ut: float, mode: str, rung: int) -> bool:
 """The compiler's cap assertion: ``amplitude_ut <= EXPOSURE_CAP[mode][rung]``."""
 return float(amplitude_ut) <= cap_for(mode, rung)


def summary() -> dict:
 return {
  "table": EXPOSURE_CAP,
  "modes": list(MODES),
  "n_rungs": N_RUNGS,
  "earth_b_ut": EARTH_B_U_T,
  "ripple_50hz_ut": RIPPLE_50HZ_U_T,
  "ratio_190_250_pct": round(
   100.0 * EXPOSURE_CAP_MODE_U_T["default"]
   / EXPOSURE_CAP_MODE_U_T["supervised"], 1),
 }
