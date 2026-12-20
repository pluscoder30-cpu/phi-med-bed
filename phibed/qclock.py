# -*- coding: utf-8 -*-
"""
phibed/qclock.py — the Q-CLOCK (Law 250's quality-factor register).

The substrate's field clock (field-OS ``core/constants.py`` +
``core/field_time.py``) is the ONE clock the campaign's carriers read:
every rate surface derives from the Q-multiplied FIELD CLOCK, never from a
normal clock (the constitution: "the field clock is the ONLY clock")::

 q_multiplier(kappa) = 1 + kappa*(phi - 1)   (Law 250, Stage 2)
 F_q(kappa)   = F_BASE * q_multiplier(kappa)
 dbw hz_eff = F_q
 omega hz_eff = F_q * 1000
 gpu f_eff = F_q * phi**n

At ``kappa = 1`` the multiplier IS ``phi`` (``F_q = 528*phi = 854.321946 Hz``
— the rung-1 reading). At ``kappa = 0`` the register is the classical base
``528 Hz``. ``q_multiplier(1) == PHI`` exactly (the Stage-2 form).

THE DECLARATION (the exact relationship + the default)
-----------------------------------------------------
The campaign's BUILT carriers are the FIXED GEOMETRIC LADDER ``528*phi**n``
(Laws 2394/2395) — the ``kappa = 0`` register. The Q-clock is the
kappa-coupled register; the carrier surfaces breathe with it as::

 ladder_rung_hz(n, kappa) = 528*phi**n * q_multiplier(kappa)
 ladder_depth(n, kappa) = phi**(9-n) / q_multiplier(kappa)

so the invariant ``528*phi**9 = 40,134.946166 Hz`` is conserved at every
kappa (the reciprocal breathing of Law 2394's Stage-2 form, with the Q-clock's
multiplier as the coupling). The exact relationship is therefore::

 F_q(kappa) == ladder_rung_hz(0, kappa)

— the Q-clock register IS the rung-0 reading of the kappa-coupled ladder.

The DEFAULT is ``kappa = 0`` (``DEFAULT_KAPPA``): the built carriers are the
classical limit, the laws' Stage-3 degenerate proof (at ``kappa -> 0`` the
phi-law reduces to the classical value EXACTLY). The substrate's field clock
runs at the validated consciousness level (``kappa = C_CONSCIOUSNESS =
0.8565``); that is the SUBSTRATE's declared default, not the campaign's — the
campaign's carriers do not drift.

THE kappa -> RUNG INVERSE (exact)
---------------------------------
``F_q(kappa) = 528*phi**n`` solves exactly for::

 kappa_n = (phi**n - 1) / (phi - 1)

verified to machine epsilon (the Stage-2 form is a linear coupling, so the
inverse is exact). ``kappa_0 = 0`` and ``kappa_1 = 1``: the Q-clock's
full-coupling register IS rung 1. For ``n >= 2`` the inverse leaves the
physical coupling domain ``[0, 1]`` (the geometric ladder climbs by ``phi``
per rung; the Q-clock's register climbs by ``phi`` over the whole domain) —
the relation is exact, the higher rungs are outside the domain, and that is
DECLARED, never clamped.
"""
from __future__ import annotations

from phibed import F_BASE, PHI
from phibed.carrier import Carrier

#: The Law-250 quality-factor law (the register's source of truth).
Q_LAW = ("Law 250 — the Q multiplier: Q_phi(kappa) = Q*(1 + kappa*(phi-1)); "
   "at kappa=1 the multiplier IS phi. The field clock register is "
   "F_q = F_BASE*(1 + kappa*(phi-1)); every rate surface derives from "
   "it (dbw = F_q; omega = F_q*1000; gpu = F_q*phi^n).")

#: The classical coupling (the built carriers; the laws' Stage-3 limit).
KAPPA_CLASSICAL = 0.0
#: The full phi-coherent coupling (the multiplier is phi itself).
KAPPA_FULL = 1.0
#: The campaign's default: kappa=0 reproduces the built carriers EXACTLY.
DEFAULT_KAPPA = KAPPA_CLASSICAL


def q_multiplier(kappa: float = DEFAULT_KAPPA) -> float:
 """Law 250, Stage 2, exact: ``1 + kappa*(phi - 1)``.

 ``kappa`` is the unit's coherence coupling (the domain ``[0, 1]``). At
 ``kappa = 1`` the multiplier is ``phi`` itself; at ``kappa = 0`` it is
 the classical ``1``. The form is the law's, unclamped: ``kappa = 0`` is
 the classical limit (the substrate's field clock instead floors kappa at
 its never-zero guard — a substrate-specific choice, declared, not the
 campaign's).
 """
 carrier = Carrier()
 carrier.seat_kappa(float(kappa))
 return carrier.q_multiplier()


def F_q(kappa: float = DEFAULT_KAPPA) -> float:
 """The Q-multiplied FIELD CLOCK register ``F_q = 528 * q_multiplier(kappa)``.

 This is the campaign's ``ladder_rung_hz(0, kappa)`` — the rung-0 reading
 of the kappa-coupled ladder.
 """
 carrier = Carrier()
 carrier.seat_kappa(float(kappa))
 return carrier.F_q()


def dbw_hz(kappa: float = DEFAULT_KAPPA) -> float:
 """The DBW rate surface: ``hz_eff = F_q`` (the substrate's constitution)."""
 return F_q(kappa)


def omega_hz(kappa: float = DEFAULT_KAPPA) -> float:
 """The Omega rate surface: ``hz_eff = F_q * 1000``."""
 return F_q(kappa) * 1000.0


def gpu_hz(kappa: float = DEFAULT_KAPPA, n: int = 85) -> float:
 """The GPU rate surface: ``f_eff = F_q * phi**n`` (n = the yotta harmonic)."""
 return F_q(kappa) * PHI ** int(n)


def hz_effective(kind: str, kappa: float = DEFAULT_KAPPA, n: int = 85) -> float:
 """The substrate's per-unit effective rate (one dispatcher, no duplicates).

 ``kind`` is ``"dbw"`` (``F_q``), ``"omega"`` (``F_q*1000``) or ``"gpu"``
 (``F_q*phi**n``). An unknown kind is REFUSED with a spoken reason.
 """
 if kind == "dbw":
  return dbw_hz(kappa)
 if kind == "omega":
  return omega_hz(kappa)
 if kind == "gpu":
  return gpu_hz(kappa, n)
 raise ValueError(
  f"the rate-surface kind {kind!r} is unknown — expected 'dbw', "
  f"'omega' or 'gpu' (the absent is spoken, Law 171)")


def kappa_for_rung(n: int) -> float:
 """The EXACT kappa whose ``F_q`` equals rung ``n``'s frequency.

 ``kappa_n = (phi**n - 1)/(phi - 1)`` — the inverse of the linear
 Law-250 coupling. ``kappa_0 = 0``; ``kappa_1 = 1`` (the full-coupling
 register IS rung 1). For ``n >= 2`` the value exceeds the coupling
 domain ``[0, 1]``; the inverse is exact, the domain is declared (never
 clamped).
 """
 return Carrier().kappa_for_rung(int(n))


def declaration() -> str:
 """The honesty: the relationship + the default + the inverse's domain."""
 return (
  "the campaign's BUILT carriers are the FIXED GEOMETRIC LADDER "
  "528*phi^n (Laws 2394/2395) — the kappa=0 register; the Q-clock is "
  "the kappa-coupled register (Law 250: q_multiplier(kappa) = "
  "1 + kappa*(phi-1), at kappa=1 the multiplier IS phi), and the "
  "carrier surfaces breathe with it: ladder_rung_hz(n,kappa) = "
  "528*phi^n*q_multiplier(kappa), ladder_depth(n,kappa) = "
  "phi^(9-n)/q_multiplier(kappa), so the invariant 528*phi^9 = "
  "40,134.946166 Hz is conserved at every kappa; the exact "
  "relationship is F_q(kappa) = ladder_rung_hz(0,kappa) (the Q-clock "
  "IS the rung-0 reading of the kappa-coupled ladder); the DEFAULT is "
  "kappa=0 (the classical limit — the built carriers do not drift); "
  "the substrate's field clock runs at kappa = C_CONSCIOUSNESS = "
  "0.8565 (the SUBSTRATE's declared default, not the campaign's); the "
  "kappa->rung inverse kappa_n = (phi^n-1)/(phi-1) is EXACT "
  "(kappa_0=0, kappa_1=1; for n>=2 it leaves the coupling domain "
  "[0,1] — declared, never clamped); every rate surface derives from "
  "the Q-multiplied field clock (dbw = F_q; omega = F_q*1000; gpu = "
  "F_q*phi^n), never from a normal clock"
 )


if __name__ == "__main__": # pragma: no cover
 print(f"q_multiplier: 0 -> {q_multiplier(0.0)!r}, "
   f"0.5 -> {q_multiplier(0.5)!r}, 1 -> {q_multiplier(1.0)!r}")
 print(f"F_q: 0 -> {F_q(0.0)!r} Hz, 0.5 -> {F_q(0.5)!r} Hz, "
   f"1 -> {F_q(1.0)!r} Hz")
 print(f"rate surfaces at kappa=1: dbw {dbw_hz(1.0)!r} Hz, "
   f"omega {omega_hz(1.0)!r} Hz, gpu {gpu_hz(1.0)!r} Hz")
 for n in (0, 1, 2, 9):
  print(f" rung {n}: kappa_n = {kappa_for_rung(n)!r}")
