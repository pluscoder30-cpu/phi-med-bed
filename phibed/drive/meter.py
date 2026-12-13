# -*- coding: utf-8 -*-
"""phibed/drive/meter.py — Law 7's integer dose ledger (the D7 deferral).

THE LAW (the field-OS substrate's meter, ``field-os/.../power/field_meter.py``:
"every draw is metered — the integer ledger, served + owed == granted, bit for
bit"). The campaign's dose is the COHERENCE DOSE ``Ω_C = ∫(C(t) − C_crit)⁺ dt``
(01_TECH_TO_PHI_CONVERSION: the Arrhenius dose -> the coherence dose), carried
as a float; the law's ledger is INTEGER. This module is that ledger, bound to
the session's drive cycles.

 granted the prescription's metered draw, in integer dose units
 served what the drive has actually drawn, in integer dose units
 owed  granted - served, in integer dose units
 served + owed == granted, at EVERY step, bit for bit (no float money)

THE FLOAT IS THE COHERENCE DOSE: ``Ω_C = ∫(C(t) − C_crit)⁺ dt`` (the corpus's
Arrhenius-dose -> coherence-dose conversion). The session carries both and
CROSS-CHECKS the float against its closed form; the integer ledger is the law
(the metered draw), the float is the coherence the draw delivered.
"""
from __future__ import annotations

#: The metered unit: ONE integer dose unit per drive cycle.
DOSE_UNITS_PER_CYCLE = 1
#: The coherence dose's comparison tolerance (the float vs its closed form; the
#: integer ledger is exact). 1e-12 is the campaign's standing tolerance.
FLOAT_TOL = 1e-12
#: The law, spelled out (carried on every snapshot).
LEDGER_LAW = "served + owed == granted"


class DoseMeter:
 """The metered draw: ``served + owed == granted``, integer, every step."""

 def __init__(self, units_per_cycle: int = DOSE_UNITS_PER_CYCLE):
  if int(units_per_cycle) < 1:
   raise ValueError("the metered unit must be a positive integer "
        "(a draw of zero is not a draw)")
  self.units_per_cycle = int(units_per_cycle)
  self.granted = 0
  self.served = 0
  self.owed = 0
  self.cycles = 0
  self.history: list[dict] = []

 # -- the three ledger quantities ----------------------------------------
 @property
 def balanced(self) -> bool:
  """The Law-7 invariant, evaluated now.

  ``owed`` is a STORED integer (not ``granted - served`` re-derived), so
  this is a real check: a tampered ``served`` or ``owed`` breaks it.
  """
  return self.served + self.owed == self.granted

 # -- the metered draw ----------------------------------------------------
 def grant(self, cycles: int) -> int:
  """Grant ``cycles`` drive cycles of dose (the prescription's draw)."""
  n = int(cycles)
  if n < 0:
   raise ValueError("a grant cannot be negative")
  self.granted += n * self.units_per_cycle
  self.owed += n * self.units_per_cycle
  self.history.append({"op": "grant", "cycles": n,
        "granted": self.granted, "served": self.served,
        "owed": self.owed})
  return self.granted

 def draw(self, cycles: int = 1) -> int:
  """The drive draws ``cycles`` times; each cycle serves ONE dose unit.

  The last serving takes the exact remainder (the meter's exact burn):
  a draw can never serve more than is owed. Returns the units served.
  """
  n = int(cycles)
  if n < 0:
   raise ValueError("a draw cannot be negative")
  take = min(n * self.units_per_cycle, self.owed)
  self.served += take
  self.owed -= take
  self.cycles += n
  self.history.append({"op": "draw", "cycles": n, "take": take,
        "granted": self.granted, "served": self.served,
        "owed": self.owed})
  return take

 # -- the checks ----------------------------------------------------------
 def verify(self) -> dict:
  """The Law-7 verification: the ledger balances at every step.

  A tampered ledger (a served count raised without a grant, a non-integer
  quantity, a negative owed) is DETECTED — ``ok`` is False.
  """
  checks = {
   "integer": all(isinstance(v, int) for v in
       (self.granted, self.served, self.owed)),
   "non_negative": self.granted >= 0 and self.served >= 0
   and self.owed >= 0,
   "served_le_granted": self.served <= self.granted,
   "balance": self.balanced,
   "history_balanced": all(
    h["served"] + h["owed"] == h["granted"] for h in self.history),
  }
  return {"ok": all(checks.values()), "checks": checks,
    "granted": self.granted, "served": self.served,
    "owed": self.owed, "cycles": self.cycles,
    "law": LEDGER_LAW}

 def cross_check_float(self, omega_C: float, expected: float) -> dict:
  """Cross-check the float Ω_C (the coherence dose).

  ``Ω_C == Σ_n max(C_n − C_crit, 0)`` — the corpus's coherence dose
  (``∫(C(t) − C_crit)⁺ dt``, 01_TECH_TO_PHI_CONVERSION). ``expected`` is
  the session's closed-form sum for its trajectory; the accumulator must
  match it. The tolerance is relative (the dose grows with the cycles).
  """
  exp = float(expected)
  delta = abs(float(omega_C) - exp)
  tol = FLOAT_TOL * max(1.0, abs(exp))
  return {"ok": delta <= tol, "omega_C": float(omega_C),
    "expected": exp, "delta": delta, "tolerance": tol,
    "relationship": "omega_C = sum_n max(C_n - C_crit, 0) "
        "(the coherence dose: the corpus's integral of "
        "the coherence above the emergence threshold)"}

 # -- persistence ---------------------------------------------------------
 def snapshot(self) -> dict:
  """The ledger's state (the anchor's ``dose_ledger`` block)."""
  return {"units_per_cycle": self.units_per_cycle,
    "granted": self.granted, "served": self.served,
    "owed": self.owed, "cycles": self.cycles,
    # the per-step history is carried so a REBUILT meter's
    # history_balanced check is real, not vacuous.
    "history": list(self.history),
    "balanced": self.balanced, "law": LEDGER_LAW}

 @classmethod
 def from_snapshot(cls, snap: dict) -> "DoseMeter":
  """Rebuild the ledger from a snapshot (the rebuild path)."""
  m = cls(units_per_cycle=snap.get("units_per_cycle",
           DOSE_UNITS_PER_CYCLE))
  m.granted = int(snap["granted"])
  m.served = int(snap["served"])
  m.owed = int(snap["owed"])
  m.cycles = int(snap.get("cycles", 0))
  m.history = [dict(h) for h in snap.get("history", [])]
  return m

 def reset(self) -> None:
  """A fresh ledger (a reboot's floor — the state never reads empty)."""
  self.granted = 0
  self.served = 0
  self.owed = 0
  self.cycles = 0
  self.history = []

 def __repr__(self) -> str: # pragma: no cover - diagnostic
  return (f"<DoseMeter granted={self.granted} served={self.served} "
    f"owed={self.owed} balanced={self.balanced}>")
