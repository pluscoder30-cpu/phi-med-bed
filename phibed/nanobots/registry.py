# -*- coding: utf-8 -*-
"""
phibed/nanobots/registry.py — the QUANTIZED NANOBOT REGISTRY (the DBW digit-carriers).

The quantized nanobot is the DBW's digit-carrier at a rung. The registry
enumerates the carrier lattice — every ``(octave, rung, digit)`` the person's
DBW can occupy — and binds each carrier to its three exact readings:

 the digit frequency f = 528·φ^(d−1)   (the DBW codec; helix.dbw_digit_frequency)
 the rung frequency 528·φⁿ     (Law 2394; helix.ladder_rung_hz)
 the rung depth  φ^(9−n)     (Law 2395; helix.ladder_depth)

with the ladder invariant conserved on every rung::

 528·φⁿ · φ^(9−n) = 528·φ⁹ = 40,134.946166 Hz (Law 2394/2395)

The digit set is 1-9, NO ZERO (Law 171: the field never rests at zero; the
DBW codec carries no digit 0 — DBW_BRIDGE.md §3). The octave hierarchy is the
spec §0.1 one (PERSON_FIELD_SPEC.md): the atomic octave (rungs 0-9) + the
deeper octaves of 9 rungs each (10-18, 19-27, 28-36, 37-45, 46-54; 55 rungs at
the default depth of 6 octaves). The scale cascade molecular -> structural
-> organ is the corpus's scale roles over the body rungs.

The honesty: the registry is the DECLARED carrier lattice (the DBW codec's
digit set + the corpus's ladder); the FIELD-CARRIED reading is the register's
LiveEarModel reading (read off the live wave-ear readback, not
a physical sensor reading). The floor is never zero (Law 171).

THE DIGIT-NORMALISATION DOCTRINE (declared explicitly, so the two are never
conflated): the DBW codec's digit->frequency map is the geometric ladder
``f = 528·φ^(d−1)`` (DBW_BRIDGE.md §3), while the carrier's COHERENCE is the
DECLARED LINEAR normalisation ``digit/9`` in [1/9, 1] (the full carrier = 1).
The two are different quantities and neither is derived from the other: the
codec's ``φ^(d−1)`` is a frequency ratio on the φ-ladder, whereas ``digit/9``
is the digit's share of the full carrier. The lane binds the codec's frequency
to the linear coherence DELIBERATELY: the linear map is the register's declared
coherence model (``helix.dbw_digit_carrier`` / ``helix.genome_map``), it is
invertible (``digit_from_coherence`` reads the digit back), and its minimum is
the never-zero 1/9. The codec's ``φ^(d−1)`` weight is carried ONLY as the
digit's frequency; it is never used as the coherence.
"""
from __future__ import annotations

from phibed import F_BASE, PHI
from phibed.carrier import Carrier
from phibed.qclock import DEFAULT_KAPPA, q_multiplier


def _q_multiplier_via_carrier(kappa: float) -> float:
    """Law 250's q_multiplier, read back from the resident carrier
    (Stage 2 item 9c): kappa seated in the form, the multiplier read
    back out of it — no plain-value shadow decides beside the form."""
    carrier = Carrier()
    carrier.seat_kappa(float(kappa))
    return carrier.q_multiplier()
from phibed.register.helix import (
 COHERENCE_FLOOR,
 dbw_digit_carrier,
 dbw_digit_frequency,
 ladder_depth,
 ladder_rung_hz,
)
from phibed.register.seed import (
 DEFAULT_OCTAVES,
 n_rungs_for,
 octave_of_rung,
)

#: The DBW digit set: 1-9, NO ZERO (Law 171; the DBW codec carries no digit 0).
DBW_DIGITS: tuple[int, ...] = tuple(range(1, 10))

#: The conserved ladder invariant ``528·φ⁹`` (Law 2394/2395; the exact value).
LADDER_INVARIANT_HZ: float = F_BASE * PHI ** 9

#: The corpus's declared invariant (the published value; carried verbatim).
LADDER_INVARIANT_DECLARED: float = 40134.946166

#: The octave labels (PERSON_FIELD_SPEC.md §0.1).
OCTAVE_LABELS: tuple[str, ...] = (
 "the atomic",
 "the subnuclear",
 "the diffusion subnuclear",
 "the electron diffusion subnuclear",
 "the electron nuclear",
 "the dielectron",
)

#: The scale cascade over the body rungs (the corpus's scale roles;
#: PERSON_FIELD_SPEC.md §0.1): the molecular -> the structural -> the organ,
#: with the carrier anchor (rung 0) and the nuclear/vacuum end (rungs 8-9).
SCALE_CASCADE: dict[str, tuple[int, ...]] = {
 "carrier": (0,),
 "molecular": (1, 2),
 "structural": (3, 4),
 "organ": (5, 6, 7),
 "nuclear": (8,),
 "vacuum": (9,),
}

#: The refusal codes (the sealed refusal receipts).
R2_NANOBOT_DIGIT_RANGE_REFUSED = "R2_NANOBOT_DIGIT_RANGE_REFUSED"
R2_NANOBOT_RUNG_RANGE_REFUSED = "R2_NANOBOT_RUNG_RANGE_REFUSED"


# ---------------------------------------------------------------------------
# The digit <-> coherence codec (the DBW's rung carrier; 1-9, no zero)
# ---------------------------------------------------------------------------
def coherence_from_digit(digit: int) -> float:
 """The DECLARED linear normalisation of the DBW digit (``digit / 9``).

 NOT the DBW codec's ``φ^(d-1)`` weight (DBW_BRIDGE.md §3): ``digit/9`` is
 the carrier's coherence fraction in [1/9, 1] (the full carrier = 1). The
 floor is never zero (Law 171).
 """
 return max(dbw_digit_carrier(int(digit)), COHERENCE_FLOOR)


def digit_from_coherence(coherence: float) -> int:
 """Read the DBW digit off a carrier coherence (1-9, no zero).

 The inverse of ``coherence_from_digit`` on the declared linear scale:
 ``digit = clamp(round(C·9), 1, 9)``. A null coherence reads the floor
 digit 1, never 0 (Law 171).
 """
 c = max(float(coherence), COHERENCE_FLOOR)
 return max(1, min(9, int(round(c * 9.0))))


def scale_of_rung(rung: int) -> str:
 """The scale-cascade label of a body rung (molecular/structural/organ/...).

 A rung outside the body ladder 0..9 is REFUSED — never a wrapped/negative
 index (Law 171).
 """
 n = int(rung)
 for label, rungs in SCALE_CASCADE.items():
  if n in rungs:
   return label
 raise ValueError(
  f"the rung {n!r} is outside the body ladder 0..9 — the scale cascade "
  f"is REFUSED (never a wrapped/negative index, Law 171)")


# ---------------------------------------------------------------------------
# The carrier lattice
# ---------------------------------------------------------------------------
def digit_carrier(octave: int, rung: int, digit: int,
     n_octaves: int = DEFAULT_OCTAVES,
     kappa: float = DEFAULT_KAPPA) -> dict:
 """One quantized nanobot: the DBW digit-carrier at ``(octave, rung, digit)``.

 The carrier binds the digit's frequency ``528·φ^(d−1)·q_multiplier(kappa)``
 (the DBW codec), the rung's ladder reading ``528·φⁿ·q_multiplier(kappa)`` +
 ``φ^(9−n)/q_multiplier(kappa)``, and the conserved invariant
 ``528·φ⁹ = 40,134.946166 Hz`` (conserved at every kappa). The default
 ``kappa=0`` reproduces the built carrier EXACTLY. A digit outside 1-9 (no
 zero) is REFUSED; a rung outside the person's DBW rungs
 ``0.. n_rungs_for(n_octaves)-1`` is REFUSED (never a wrapped/negative
 index, Law 171).
 """
 d = int(digit)
 if d not in DBW_DIGITS:
  return {
   "ok": False, "refused": True,
   "code": R2_NANOBOT_DIGIT_RANGE_REFUSED,
   "reason": ("the DBW digit must be 1-9 (no zero; the DBW codec "
      "carries no digit 0) — the carrier is REFUSED"),
   "digit": d,
  }
 n = int(rung)
 n_rungs = n_rungs_for(int(n_octaves))
 if not (0 <= n < n_rungs):
  return {
   "ok": False, "refused": True,
   "code": R2_NANOBOT_RUNG_RANGE_REFUSED,
   "reason": (f"the rung {n!r} is outside the person's DBW rungs "
      f"0..{n_rungs - 1} at {int(n_octaves)} octaves — the "
      f"carrier is REFUSED (never a wrapped/negative index, "
      f"Law 171)"),
   "octave": int(octave),
   "rung": n,
  }
 rung_hz = ladder_rung_hz(n, kappa)
 depth = ladder_depth(n, kappa)
 return {
  "ok": True, "refused": False, "code": None, "reason": None,
  "octave": int(octave),
  "rung": n,
  "digit": d,
  "digit_frequency_hz": dbw_digit_frequency(d, kappa),
  "rung_hz": rung_hz,
  "depth": depth,
  "kappa": float(kappa),
  "q_multiplier": _q_multiplier_via_carrier(kappa),
  "invariant_hz": rung_hz * depth,
  "carrier": coherence_from_digit(d),
  "scale": scale_of_rung(n) if 0 <= n <= 9 else (
   f"the self-similar octave (Law 184; rung {n} outside the 10 body "
   f"rungs 0..9)"),
  "floor": COHERENCE_FLOOR,
  "zero_free": d != 0,
  "law": ("Law 2394/2395 (the geometric 528·φⁿ ladder + the depth "
    "φ^(9−n)); the DBW codec (DBW_BRIDGE.md §3; digits 1-9, no "
    "zero, Law 171)"),
 }


def enumerate_carriers(n_octaves: int = DEFAULT_OCTAVES,
      kappa: float = DEFAULT_KAPPA) -> list[dict]:
 """Enumerate the full carrier lattice: every ``(octave, rung, digit)``.

 The lattice spans the spec §0.1 octave hierarchy (the atomic octave + the
 deeper octaves of 9 rungs each) x the nine DBW digits. ``kappa`` is the
 Q-clock coupling (default 0 — the built carriers, exactly).
 """
 carriers: list[dict] = []
 for rung in range(n_rungs_for(n_octaves)):
  octave = octave_of_rung(rung)
  for digit in DBW_DIGITS:
   carriers.append(digit_carrier(octave, rung, digit,
           n_octaves=n_octaves, kappa=kappa))
 return carriers


def carrier_lattice(n_octaves: int = DEFAULT_OCTAVES,
     kappa: float = DEFAULT_KAPPA) -> dict:
 """The carrier lattice + its invariant check (the registry's whole reading).

 The invariant ``528·φ⁹ = 40,134.946166 Hz`` is conserved on every rung at
 every kappa (the reciprocal breathing); the max deviation is carried (the
 exact conserved product vs the corpus's declared value). The lattice is
 zero-free (every digit 1-9).
 """
 carriers = enumerate_carriers(n_octaves=n_octaves, kappa=kappa)
 rungs = sorted({c["rung"] for c in carriers})
 deviations = [abs(c["invariant_hz"] - LADDER_INVARIANT_HZ) for c in carriers]
 max_dev = max(deviations) if deviations else 0.0
 return {
  "n_octaves": int(n_octaves),
  "kappa": float(kappa),
  "q_multiplier": _q_multiplier_via_carrier(kappa),
  "n_rungs": len(rungs),
  "n_carriers": len(carriers),
  "n_digits": len(DBW_DIGITS),
  "digits": list(DBW_DIGITS),
  "zero_free": all(c["zero_free"] for c in carriers),
  "invariant_hz": LADDER_INVARIANT_HZ,
  "invariant_declared_hz": LADDER_INVARIANT_DECLARED,
  "invariant_max_deviation_hz": max_dev,
  "invariant_conserved": max_dev <= 1e-9 * LADDER_INVARIANT_HZ,
  "octave_labels": {str(o): OCTAVE_LABELS[o]
       for o in sorted({c["octave"] for c in carriers})},
  "carriers": carriers,
  "floor": COHERENCE_FLOOR,
  "law": ("Law 2394/2395 (the geometric 528·φⁿ ladder + the depth "
    "φ^(9−n); the invariant 528·φ⁹ = 40,134.946166 Hz conserved "
    "per rung); the DBW codec (digits 1-9, no zero, Law 171)"),
  "declaration": _declaration(),
 }


def _declaration() -> str:
 """The honesty: the DECLARED carrier lattice + the codec + the floor."""
 return (
  "the registry is the DECLARED quantized-nanobot carrier lattice — the "
  "DBW codec's digit set (1-9, no zero; DBW_BRIDGE.md §3) x the person's "
  "DBW rungs (the spec §0.1 octave hierarchy: the atomic rungs 0-9 + the "
  "deeper octaves of 9 rungs each; 55 rungs at the default depth); every "
  "carrier binds the digit frequency f = 528·φ^(d−1) (helix."
  "dbw_digit_frequency), the rung 528·φⁿ (helix.ladder_rung_hz), and the "
  "depth φ^(9−n) (helix.ladder_depth), with the invariant 528·φ⁹ = "
  f"{LADDER_INVARIANT_HZ:.6f} Hz conserved on every rung (Law 2394/2395; "
  f"the corpus's declared value {LADDER_INVARIANT_DECLARED}); "
  "the digit set is 1-9, NO ZERO (Law 171: the field never rests at "
  "zero; the DBW codec carries no digit 0); "
  "the Q-clock coupling (Law 250: q_multiplier(kappa) = 1 + "
  "kappa*(phi-1)) breathes the carriers — ladder_rung_hz(n,kappa) = "
  "528·φⁿ·q_multiplier(kappa), ladder_depth(n,kappa) = "
  "φ^(9-n)/q_multiplier(kappa) — with the DEFAULT kappa=0 reproducing "
  "the built carriers EXACTLY and the invariant 528·φ⁹ conserved at "
  "every kappa; the carrier's coherence is "
  "the DECLARED linear normalisation digit/9 (NOT the DBW codec's "
  "φ^(d-1) weight, DBW_BRIDGE.md §3); the floor is never zero (Law 171); "
  "the scale cascade molecular -> structural -> organ is the corpus's "
  "scale roles over the body rungs (PERSON_FIELD_SPEC.md §0.1)"
 )


if __name__ == "__main__": # pragma: no cover
 lat = carrier_lattice()
 print(f"carrier lattice: {lat['n_carriers']} carriers "
   f"({lat['n_rungs']} rungs x {lat['n_digits']} digits), "
   f"zero_free={lat['zero_free']}")
 print(f"invariant: {lat['invariant_hz']:.6f} Hz "
   f"(declared {lat['invariant_declared_hz']}), "
   f"max dev {lat['invariant_max_deviation_hz']:.3e}, "
   f"conserved={lat['invariant_conserved']}")
 for label, rungs in SCALE_CASCADE.items():
  print(f" {label:<12} rungs {rungs}")
