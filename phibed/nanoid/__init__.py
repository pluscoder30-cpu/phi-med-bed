# -*- coding: utf-8 -*-
"""phibed/nanoid/ — the nanoid accountability estate (LC-07).

Every nanoid the bed sends gets a row and a fate (Law 7: served + owed ==
granted). The roster (:mod:`phibed.nanoid.roster`) is the ledger; the
later lanes (air T08, recall T11) bolt onto the same rows.

Exports the estate's owned vocabulary (``R2_NANOID_*``) at package level
so the plan-verbatim tests can import either shallow or deep.
"""
from phibed.nanoid.roster import (
    CensusUnbalancedRefused,
    DEFAULT_STORE,
    IN_FLIGHT,
    ISSUED,
    RETURNED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_NANOID_TRANSITION_REFUSED,
    R2_NANOID_ZERO_REFUSED,
    Roster,
    RosterStoreError,
    STATE_ORDER,
    STATES,
    TransitionRefused,
    WORKING,
    ZeroDigitRefused,
    store_dir,
)

__all__ = [
    "CensusUnbalancedRefused", "DEFAULT_STORE", "IN_FLIGHT", "ISSUED",
    "RETURNED", "R2_NANOID_CENSUS_UNBALANCED_REFUSED",
    "R2_NANOID_TRANSITION_REFUSED", "R2_NANOID_ZERO_REFUSED", "Roster",
    "RosterStoreError", "STATE_ORDER", "STATES", "TransitionRefused",
    "WORKING", "ZeroDigitRefused", "store_dir",
]
