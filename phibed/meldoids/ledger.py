# -*- coding: utf-8 -*-
"""THE MINERAL LEDGER — Law 7's mass twin.

The dose ledger meters COHERENCE (served + owed == granted, in cycles).
The mineral ledger meters MASS: every build stage's element register is an
account; the build is legal only while the accounts balance. The same
honesty spine, in grams:

    per account:  served (placed at the lattice) + owed (committed, not yet
                  placed) == granted (captured from the field)

Floors: a never-zero mass floor at VOID_GUARD grams (phi^-3 — zero does not
exist; a dust-too-small-to-place is spoken, not vanished). Append-only:
every mutation writes an entry; the history replays to the balances.
Overdraft is REFUSED (never clamped): granting beyond the captured stock
or placing beyond the grant raises the spoken refusal.
"""
from __future__ import annotations

from phibed import PHI, PHI_INV, VOID_GUARD

assert abs(PHI - 1.618033988749895) < 1e-15
assert abs(PHI_INV - 0.6180339887498949) < 1e-15
assert abs(VOID_GUARD - PHI_INV ** 3) < 1e-15

R2_MINERAL_GRANT_EXCEEDS_STOCK = "R2_MINERAL_GRANT_EXCEEDS_STOCK_REFUSED"
R2_MINERAL_PLACE_BEYOND_GRANT = "R2_MINERAL_PLACE_BEYOND_GRANT_REFUSED"
R2_MINIMAL_UNKNOWN_REGISTER = "R2_MINERAL_UNKNOWN_REGISTER_REFUSED"


class MineralLedger:
    """The append-only element-account book (grams; Law 7's mass twin)."""

    def __init__(self, stock: dict[str, float]):
        # the captured field stock: element -> grams available to grant
        self._stock: dict[str, float] = {str(k): float(v)
                                         for k, v in dict(stock).items()}
        self.accounts: dict[str, dict[str, float]] = {}
        self.history: list[dict] = []

    # -- the never-zero mass floor ------------------------------------------
    @staticmethod
    def floor() -> float:
        """The floor a placed amount may not cross (VOID_GUARD grams)."""
        return VOID_GUARD

    # -- grants --------------------------------------------------------------
    def grant(self, register: str, grams: float) -> dict:
        """Grant grams of ``register`` to the stage's account (from stock)."""
        register = str(register)
        grams = float(grams)
        if grams < 0.0:
            raise ValueError("a negative grant is not a grant")
        if register not in self._stock:
            return {"ok": False,
                    "refusal_code": R2_MINIMAL_UNKNOWN_REGISTER,
                    "reason": f"the register {register!r} is not in the "
                              "captured stock (absent is spoken)"}
        available = self._stock[register]
        if grams > available + 1e-15:
            return {"ok": False,
                    "refusal_code": R2_MINERAL_GRANT_EXCEEDS_STOCK,
                    "reason": (f"the grant {grams:.9f} g exceeds the "
                               f"captured stock {available:.9f} g of "
                               f"{register} — the build never grants what "
                               "the field did not capture")}
        self._stock[register] = available - grams
        acc = self.accounts.setdefault(
            register, {"granted": 0.0, "served": 0.0, "owed": 0.0})
        acc["granted"] += grams
        self.history.append({"op": "grant", "register": register,
                             "grams": grams})
        return {"ok": True, "register": register, "granted": grams,
                "stock_remaining": self._stock[register]}

    # -- commitments + placements --------------------------------------------
    def owe(self, register: str, grams: float) -> dict:
        """Commit grams for placement (owed rises; the stage's promise)."""
        register = str(register)
        grams = float(grams)
        acc = self.accounts.get(register)
        if acc is None or grams > acc["granted"] - acc["owed"] + 1e-15:
            return {"ok": False,
                    "refusal_code": R2_MINERAL_PLACE_BEYOND_GRANT,
                    "reason": (f"the commitment {grams:.9f} g of "
                               f"{register} exceeds the unspent grant "
                               "(never place what was not granted)")}
        acc["owed"] += grams
        self.history.append({"op": "owe", "register": register,
                             "grams": grams})
        return {"ok": True, "register": register, "owed": acc["owed"]}

    def serve(self, register: str, grams: float) -> dict:
        """Place grams at the lattice (owed converts to served)."""
        register = str(register)
        grams = float(grams)
        acc = self.accounts.get(register)
        if acc is None or grams > acc["owed"] + 1e-15:
            return {"ok": False,
                    "refusal_code": R2_MINERAL_PLACE_BEYOND_GRANT,
                    "reason": (f"the placement {grams:.9f} g of "
                               f"{register} exceeds the commitment")}
        if grams < self.floor() and grams > 0.0:
            # dust below the floor is spoken, not placed
            return {"ok": False,
                    "refusal_code": R2_MINERAL_PLACE_BEYOND_GRANT,
                    "reason": (f"the placement {grams:.12f} g is below the "
                               f"never-zero floor {self.floor():.12f} g "
                               "(Law 171; a finer dust is re-committed, "
                               "never vanished)")}
        acc["owed"] -= grams
        acc["served"] += grams
        self.history.append({"op": "serve", "register": register,
                             "grams": grams})
        return {"ok": True, "register": register, "served": acc["served"]}

    # -- the honesty snapshot --------------------------------------------------
    def snapshot(self) -> dict:
        """Balances + the Law-7 identity per account (the gate's input)."""
        rows = {}
        balanced = True   # no account is ever over-committed
        settled = True    # every grant is fully consumed
        for register, acc in sorted(self.accounts.items()):
            identity = (acc["served"] + acc["owed"]) - acc["granted"]
            # work-in-progress: served + owed may trail the grant
            # (an outstanding grant) but NEVER exceed it
            ok = identity <= 1e-9
            settled = settled and abs(identity) <= 1e-9
            balanced = balanced and ok
            rows[register] = {**acc, "identity_delta": identity,
                              "balanced": ok}
        return {"accounts": rows, "balanced": balanced,
                "settled": settled,
                "stock": dict(self._stock), "n_entries": len(self.history),
                "floor_g": self.floor(),
                "verdict": "[DECLARED]",
                "law": ("Law 7 (the metered op: served + owed == granted) "
                        "carried in grams; Law 171 (the never-zero floor "
                        f"= VOID_GUARD = {VOID_GUARD:.13f} g)")}
