# -*- coding: utf-8 -*-
"""corporate/families/family_i.py — the FAMILY I compatibility alias.

Family I (Nanobot & Meldoid) is implemented in ``family_i_nanobot.py`` (the
``family_<letter>_<topic>.py`` convention the families A–H follow).  This
alias re-exports that module's full public surface under the family's short
name (``family_i``), so the battery runner, the family registry and the
proving tests may import either spelling — ``family_i_nanobot`` (the module)
or ``family_i`` (the alias) — with the SAME ``run`` / ``build_rows`` /
``N_TESTS`` objects (never a second source of truth).

The result id is ``family_i``; the result JSON is
``battery/results/family_i.json``.
"""
from __future__ import annotations

from .family_i_nanobot import *  # noqa: F401,F403 — the module's __all__
from .family_i_nanobot import (  # noqa: F401 — the proving tests' surface
    A,
    CITED_CLAUSES,
    DEFINITIONS_CLAUSES,
    DEVIATION_KEYS,
    DISCRETE_COUNT_KEYS,
    PHI_ANCHORS,
    REFUSAL_CODES,
    _cited_subclauses,
    _clause,
    _family_i_probe,
    _is_definitions_clause,
    _isolated_lanes,
    _mk,
    _row,
    _validate_rows,
    build_rows,
    phi_floor,
    run,
    within_gamma,
)

__all__ = ["run", "build_rows"]
