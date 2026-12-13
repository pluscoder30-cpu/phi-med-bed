# -*- coding: utf-8 -*-
"""phibed.meldoids — THE UNIFIED SWARM (architecture B).

Two castes, one registry, one bus:

* the FIELD CASTE — phibed's digit-carrier program (the atlas resolves
  WHERE, the template holds WHAT PATTERN, the mission grammar plans);
* the MATERIAL CASTE — the Meldoids: the eight trainable, field-programmable
  endmembers detected by the copied plugin (Fe3O4 steering, TiO2 scaffold,
  Ag/Au conductors, ZnO piezo, CeO2 catalyst, TiAgAu joints, Si the driven
  logic), plus the 65 trainable register metals the plugin's field-carrier
  census found.

The bus is the field: the drive's 528*phi**n table is the same signal field
the Meldoids' bridge law (v = kappa*e^(-d/(phi*lambda))) rides.

INTEGRATION RULE (the owner's, 2026-11-21): the assembler folder
(``32_PHI_PHYSICS/assembler/nanobot``) is FROZEN — the plugin was COPIED
here (``plugin.py``/``sort.py``, the detection logic byte-faithful, the
path-resolution block adapted to phibed) and only the copies are used.
Nothing in the assembler folder is read at runtime except through these
copies, and nothing there is modified.

Constants woven from ``phibed`` (never typed): PHI, PHI_INV, C_CRIT,
C_TARGET, GAMMA, F_BASE, VOID_GUARD, LADDER_INVARIANT_HZ.
"""
from phibed.meldoids.castes import (
    DIVISION_ROLES,
    ENDMEMBERS,
    FIELD_CASTE,
    MATERIAL_CASTE,
    RUNG_MATERIALS,
    unified_registry,
)
from phibed.meldoids.ledger import MineralLedger
from phibed.meldoids.compiler import BuildCompiler

__all__ = [
    "DIVISION_ROLES", "ENDMEMBERS", "FIELD_CASTE", "MATERIAL_CASTE",
    "RUNG_MATERIALS", "unified_registry", "MineralLedger", "BuildCompiler",
]
