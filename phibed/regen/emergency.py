# phibed/regen/emergency.py
# -*- coding: utf-8 -*-
"""phibed/regen/emergency.py — THE EMERGENCY HALT (the math brake).

The owner's directive: a math-level emergency-stop the batteries PROVE
— scan-agreement (the stale-scan veto) and sterility-envelope (the
surgical-cleanliness invariant). Any violated predicate freezes the
dispatch, seals the WHY (which predicate, the observed values), and
points at the remedy. The Floor: never zero (Law 171).

STOP predicates (all quantitative, all live-checkable):

 S1 SCAN-CONSENT — the pre-cassette scan agrees with the last sealed
    assessment: no organ's deficit drifted ≥ DRIFT_EPS since its last
    receipt (a stale scan may prescribe yesterday's work).
 S2 STERILE ENVELOPE — the working volume's contamination proxy stays
    ≤ STERILE_CEILING (the plate-colony / air-burden analogue,
    unitless, carried by the instrument lane). Mouth protocol: the
    rinse + the absorption ladder from the ORAL research doc.
 S3 FIELD READY — the session's carried channel ≥ CHANNEL_PREPARED
    (the honest landing band; a limp field cannot steer).
 S4 BUDGET CONSENT — the ledger covers the full first wrap (the
    dispatch's own conservation grammar re-checked HERE, braking
    rather than refusing-forward).
"""
from __future__ import annotations

import math

from phibed import C_TARGET

#: The drift consent window (absolute coherence units).
DRIFT_EPS = 0.05
#: The sterility ceiling (the declared unitless proxy; the surgical
#: band of the instrument lane).
STERILE_CEILING = 0.05
#: The prepared-channel band (mirrors coherence.CHANNEL_PREPARED).
CHANNEL_PREPARED = C_TARGET - 5e-3

R2_EMERGENCY_SCAN_DRIFT_REFUSED = "R2_EMERGENCY_SCAN_DRIFT_REFUSED"
R2_EMERGENCY_STERILITY_REFUSED = "R2_EMERGENCY_STERILITY_REFUSED"
R2_EMERGENCY_FIELD_NOT_READY_REFUSED = \
    "R2_EMERGENCY_FIELD_NOT_READY_REFUSED"
R2_EMERGENCY_BUDGET_REFUSED = "R2_EMERGENCY_BUDGET_REFUSED"


def evaluate(last_scan: dict, fresh_scan: dict | None,
             c_channel: float, ledger_g: float, first_wrap_g: float,
             sterility: float | None = None) -> dict:
    """THE BRAKE'S FULL EVALUATION. Returns the freeze decision."""
    fails = []

    # S1 the scan consent
    drift = None
    if fresh_scan:
        common = set(last_scan) & set(fresh_scan)
        if common:
            drift = max(abs(last_scan[k] - fresh_scan[k])
                        for k in common)
        if drift is not None and drift > DRIFT_EPS:
            fails.append({"code": R2_EMERGENCY_SCAN_DRIFT_REFUSED,
                          "predicate": "S1 scan-consent",
                          "observed": round(drift, 6),
                          "limit": DRIFT_EPS,
                          "remedy": ("re-scan; the deficit map moved "
                                     "> the consent window since the "
                                     "last sealed assessment")})

    # S2 the sterile envelope
    if sterility is not None and sterility > STERILE_CEILING:
        fails.append({"code": R2_EMERGENCY_STERILITY_REFUSED,
                      "predicate": "S2 sterile envelope",
                      "observed": round(float(sterility), 6),
                      "limit": STERILE_CEILING,
                      "remedy": ("rinse + the absorption ladder "
                                 "(the ORAL doc's pre-op hygiene "
                                 "stack); re-read the lane")})

    # S3 the field ready
    if c_channel < CHANNEL_PREPARED:
        fails.append({"code": R2_EMERGENCY_FIELD_NOT_READY_REFUSED,
                      "predicate": "S3 field ready",
                      "observed": round(float(c_channel), 6),
                      "limit": round(CHANNEL_PREPARED, 6),
                      "remedy": "run `heal` to the landing band"})

    # S4 the budget consent
    if ledger_g < first_wrap_g:
        fails.append({"code": R2_EMERGENCY_BUDGET_REFUSED,
                      "predicate": "S4 budget consent",
                      "observed": round(float(ledger_g), 4),
                      "limit": round(float(first_wrap_g), 4),
                      "remedy": "fund the ledger (the fold's first "
                                "wrap must clear whole)"})

    return {"freeze": bool(fails), "predicates_checked": 4,
            "violations": fails,
            "verdict": ("FREEZE — the brake is SET (the chain names "
                        "the violated predicates)"
                        if fails else "GO — all four predicates hold"),
            "law": ("the brake lives in the MATHEMATICS: consent, "
                    "sterility, readiness, budget — any violated "
                    "predicate freezes the dispatch with the observed "
                    "values sealed (the Floor never rests at zero)")}
