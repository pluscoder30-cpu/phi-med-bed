# -*- coding: utf-8 -*-
"""phibed/atlas/ — the BODYPARTS3D ADDRESS BOOK + the REHEARSAL GATE.

The atlas is the named geometry the nanobots are programmed against: the
BodyParts3D structures are the **address book** (a structure = a
``(rung, digit, variant)`` dispatch address) and the **rehearsal surface** a
``NanobotProgram`` is checked against before it is ever deployed.

Two modules:

 ``address_book``  the loader + the DECLARED, CURATED mapping (a named
                  structure -> ``(rung, digit, variant, law)``) + the real
                  archive counts + the ``declared`` table artefact
 ``rehearse``     the REHEARSAL GATE (the five checks: RESOLVE / ANATOMY /
                  PHYSICS / EFFECT / GATE) -> PASS/FAIL + a sealed receipt

The honesty: the archive's bytes are ``[VALIDATED]`` (read this session); the
structure -> rung mapping is ``[DECLARED]`` (a curated table, the rule is
``docs/2026-11-19-H-bodyparts3d-and-display.md`` §3.2); the rehearsal is a
deterministic, idempotent CHECK (it mutates nothing) — it is NOT ML training.
The floor is the φ-ground φ⁻¹ = 0.6180339887 (Law 171), never zero.
"""
from __future__ import annotations

#: The atlas package version (the schema stamp).
__version__ = "0.1.0"

__all__ = ["__version__"]
