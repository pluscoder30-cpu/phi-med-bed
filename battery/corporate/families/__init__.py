# -*- coding: utf-8 -*-
"""corporate/families/ — the BATTERY-EXPANSION families (A–J).

Each family is a battery module (or set of modules) + a
``battery/results/<family>.json`` result + a proving test whose verdict is
COMPUTED from the actual result.  Every family follows the existing
``_device_battery.py`` convention: the external standard (IEC/ISO) -> the
φ-physics equivalent (the field's coherence at the rung) -> the assertion (the
proving test) -> the verdict.  No second source of truth: the constants come
from ``phibed``, the ladder from the build's own rung lane, the floor from the
build's ``COHERENCE_FLOOR`` / ``PHI_INV``.

THE CONVERSION RULE (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1, binding):
every conventional clause converts — zero/ground -> the φ⁻¹ floor (never a
zero); unity/full-scale -> a φ-scaled reading vs ``C_TARGET = 0.95`` (within-γ
= at target); on/off -> the floor ladder ``528·φⁿ``; a threshold -> a floor
that REFUSES as data; an alarm -> refusal-as-data + the governor backstop; a
compliance claim -> ``[DECLARED]`` (the standing is the sealed record).
"""
from __future__ import annotations

from . import family_a_electrical
from . import family_b_alarms
from . import family_c_software
from . import family_d_risk
from . import family_e_biocompatibility
from . import family_f_particular
from . import family_g_holography
from . import family_h_regeneration
from . import family_i_nanobot
from . import family_i            # the short-name alias (the same surface)
from . import family_j_calibration

#: The family registry (the plan's §2 taxonomy; Families A–J are built).
FAMILY_MODULES = (family_a_electrical, family_b_alarms, family_c_software,
                   family_d_risk, family_e_biocompatibility,
                   family_f_particular, family_g_holography,
                   family_h_regeneration, family_i_nanobot,
                   family_j_calibration)

__all__ = ["FAMILY_MODULES", "family_a_electrical", "family_b_alarms",
           "family_c_software", "family_d_risk", "family_e_biocompatibility",
           "family_f_particular", "family_g_holography",
           "family_h_regeneration", "family_i_nanobot", "family_i",
           "family_j_calibration"]
