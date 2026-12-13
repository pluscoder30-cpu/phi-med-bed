# phibed/regen/dispatch.py
# -*- coding: utf-8 -*-
"""phibed/regen/dispatch.py — THE DISPATCH LANE (capability closure).

The bridge from the FOUNDRY's cast to the ESTATE's hands: converts a
painted register into gram-lot BUILD ORDERS on the φ-ladder, gated by
the meldoids' viability grammar (node doubling, Law 206) and debited
against the mineral ledger's balances — REFUSED, never silently
shorted, when the ledger cannot fund the fold.

HOUSE GRAMMAR: R2_-prefixed refusals, sealed dicts, no silent clamps.
Every number [MEASURED] until a live drive runs it.
"""
from __future__ import annotations

import math

from phibed import PHI_INV

from .foundry import REGISTER_ALPHABET
from .timing import PULSES

#: The refusal codes (house style).
R2_DISPATCH_LEDGER_SHORTFALL_REFUSED = \
    "R2_DISPATCH_LEDGER_SHORTFALL_REFUSED"
R2_DISPATCH_EMPTY_CAST_REFUSED = "R2_DISPATCH_EMPTY_CAST_REFUSED"
R2_DISPATCH_WRAPS_OFF_LATTICE_REFUSED = \
    "R2_DISPATCH_WRAPS_OFF_LATTICE_REFUSED"

#: The canonical wrap ladder for lot mass (renormalized to the void).
WRAP_LADDER_LEN = 8


def cast_histogram(seats) -> list[float]:
    """The seat populations of a cast (shares; sum to 1 — the mass)."""
    flat = list(seats.ravel())
    n = len(flat)
    return [flat.count(k) / n for k in range(len(REGISTER_ALPHABET))]


def fold_lots(void_mass_g: float, n_wraps: int = WRAP_LADDER_LEN
              ) -> list[dict]:
    """The φ-ladder gram lots: wrap k owns mass × φ⁻ᵏ, renormalized.

    Conservation asserted at build time (the audit's rule: the lots
    MUST sum to the void mass — a phantom factor is a fiction).
    """
    if n_wraps <= 0 or n_wraps > 64:
        raise ValueError(R2_DISPATCH_WRAPS_OFF_LATTICE_REFUSED)
    raw = [PHI_INV ** k for k in range(n_wraps)]
    z = sum(raw)
    lots = []
    for k, w in enumerate(raw):
        lots.append({"wrap": k,
                     "mass_g": round(void_mass_g * w / z, 6),
                     "nodes": 8 * (2 ** min(k, 6))})
    return lots


def compile_dispatch(spec: dict, ledger_balance_g: float,
                     remnant_r: float | None = None,
                     n_wraps: int = WRAP_LADDER_LEN) -> dict:
    """Organ cast -> BUILD orders -> ledger-gated dispatch packet.

    Returns the sealed packet: the lots, the seat histogram, the
    viability view (node doubling vs the compiler's ceiling class),
    and the ledger verdict. Shortfalls REFUSE with the R2 code —
    the estate's grammar, no silent clamps.
    """
    from .timing import holo_clock
    cells = int(spec["grid"][0]) * int(spec["grid"][1])
    r_nominal = min(1.0, max(0.02, 1.0 - spec["regen_fraction"]))
    r = r_nominal if remnant_r is None else float(remnant_r)
    hc = holo_clock(cells, r)
    void_share = 1.0 - hc["remnant_r"]
    void_mass = round(spec["mass_g"] * void_share, 6)
    if void_mass <= 0.0:
        return {"refused": True,
                "code": R2_DISPATCH_EMPTY_CAST_REFUSED,
                "reason": "no void to cast (r=1.0): the organ stands — "
                          "nothing to dispatch (not zero: nothing TO "
                          "BE)"}
    lots = fold_lots(void_mass, n_wraps)
    total = round(sum(l["mass_g"] for l in lots), 6)
    # conservation (the audit's law)
    if abs(total - void_mass) > 1e-3:
        raise AssertionError(
            f"lot conservation broken: {total} != {void_mass}")
    # the foundry's seat mix informs the ledger's register demand
    levels, rr, aa = __import__(
        "phibed.regen.foundry", fromlist=["canon_register"]) \
        .canon_register(radius_nodes=spec["grid"][0],
                        angle_nodes=spec["grid"][1],
                        twist=spec["twist"], seed=13)
    hist = cast_histogram(levels)
    need = total
    funded = ledger_balance_g >= need
    packet = {
        "refused": False,
        "organ": spec["key"], "sex": spec["sex"],
        "remnant_r": hc["remnant_r"], "void_mass_g": void_mass,
        "seat_histogram": [round(h, 4) for h in hist],
        "seat_labels": ["fold_point_phi3", "shallow_phi2",
                        "body_phi1", "unity"],
        "lots": lots,
        "lots_sum_g": total,
        "viability": {
            "max_wrap_nodes": max(l["nodes"] for l in lots),
            "node_growth": "doubling per wrap (Law 206 class)",
            "front_star": hc["n_front_star"],
        },
        "cascade_hours": hc["hours"],
        "ledger": {
            "balance_g": round(ledger_balance_g, 3),
            "demand_g": need,
            "remaining_g": round(ledger_balance_g - need, 3),
            "funded": funded,
            "code": (None if funded
                     else R2_DISPATCH_LEDGER_SHORTFALL_REFUSED),
            "reason": (None if funded else
                       f"the mineral ledger holds {ledger_balance_g} g; "
                       f"the fold demands {need} g — REFUSED (no "
                       f"silent shorting; fund the ledger or split "
                       f"the dispatch)"),
        },
        "stage_pulses": dict(PULSES),
        "declaration": ("[MEASURED] dispatch plan; the loads are the "
                        "field's to stage — the ledger guards the "
                        "budget, the gates pace the bonds"),
    }
    if not funded:
        packet["refused"] = True
        packet["code"] = R2_DISPATCH_LEDGER_SHORTFALL_REFUSED
    return packet
