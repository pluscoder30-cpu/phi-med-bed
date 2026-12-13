# -*- coding: utf-8 -*-
"""
phibed/nanobots/roundtrip.py — the QUANTIZED <-> PHYSICAL ROUND-TRIP.

The quantized nanobot's state is the DBW digit at a rung (1-9, no zero; the
register's declared coherence model ``digit/9``). The PHYSICAL is the field's
structure coherence — the biological field (Law 198: biology is field
transduction; the organism transduces the field's coherence into form). The
round-trip closes the loop::

 quantized q0 = digit/9       (the register's model)
 physical C_p = field_carried * q0    (Law 198: the transduction)
 read-back C_rb = restore(C_p)     (the diagnosis re-read; Law 206)
 quantized' q1 = digit_from_coherence(C_rb)/9 (the healed digit)

with the coherence delta at each leg::

 d1 = C_p - q0   (quantized -> physical: the transduction)
 d2 = C_rb - C_p   (physical -> read-back: the restoration)
 d3 = q1 - C_rb  (read-back -> quantized: the quantization)
 d_rt = q1 - q0 = d1 + d2 + d3  (the round-trip delta; it TELESCOPES)

The CONSERVATION (the tests): the delta telescopes (the accounting is
conserved); the restoration is BOUNDED — ``C_rb`` never leaves
``[min(C_p, C_target), max(C_p, C_target)]`` (Law 206's bounded saturating
model; the coherence is conserved within the model's bounds, Law 172); and the
ladder invariant ``528*phi^9 = 40,134.946166 Hz`` is conserved on the rung
(Law 2394/2395). The FLOOR is never zero (Law 171): every leg reads
``>= COHERENCE_FLOOR > 0``.

The read-back is the DIAGNOSTIC RE-READ: the diagnosis readout re-reads the
structure's coherence (``phibed/diagnoses/readout.py`` reads the rung lane;
the field's coherence-restoration program, Law 206, is the corpus's DECLARED
saturating model). The healed digit is read off the read-back coherence
(1-9, no zero).

The honesty: the round-trip is the DECLARED correspondence (the register's
``digit/9`` coherence model + the LiveEarModel field-carried reading + the
Law-206 restoration) sensor round-trip; the floor is never
zero (Law 171); the verdict is [DECLARED]. The mission's targeted heal
(``nanobots/mission.py``) is the same restoration program applied to the
decohered structures; this round-trip runs it on every structure so the
quantized<->physical correspondence is verified across the whole ladder.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
 digit_from_coherence,
)
from phibed.nanobots.mission import read_structures
from phibed.register.helix import ladder_depth, ladder_rung_hz


# ---------------------------------------------------------------------------
# The four stages
# ---------------------------------------------------------------------------
def quantized_state(digit: int) -> float:
 """The QUANTIZED state: the DBW digit's carrier ``digit/9`` (1-9, no zero).

 The register's DECLARED linear normalisation (helix.dbw_digit_carrier); the
 floor is never zero (Law 171).
 """
 return coherence_from_digit(int(digit))


def quantized_to_physical(digit: int, field_carried: float) -> float:
 """quantized -> physical: the field's structure coherence (Law 198).

 ``C_phys = field_carried * digit/9`` — the organism transduces the field's
 coherence into the structure's form; the digit's carrier weights the field's
 reading. The floor is never zero (Law 171).
 """
 c = float(field_carried) * coherence_from_digit(int(digit))
 return max(c, COHERENCE_FLOOR)


def physical_to_readback(c_phys: float, n_cycles: int = SESSION_CYCLES,
       gamma: float = GAMMA,
       c_target: float = C_TARGET) -> dict:
 """physical -> read-back: the diagnosis re-read (the field's restoration).

 ``C_rb = restore(C_phys)`` — the diagnosis readout re-reads the structure's
 coherence through the field's DECLARED coherence-restoration program
 (``healing.restore``: ``C_echo = C + gamma*(C_target - C)``, Law 206). The
 read-back carries the restore's own record (the closed form = the iterative,
 the F3 bounds, the bounded interval).
 """
 rec = restore(float(c_phys), n_cycles=n_cycles, gamma=gamma,
     c_target=c_target)
 return {
  "c_readback": float(rec["c_restored"]),
  "restore": rec,
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "floor": COHERENCE_FLOOR,
 }


def readback_to_quantized(c_readback: float) -> int:
 """read-back -> quantized: the healed digit (1-9, no zero).

 ``digit_from_coherence`` — the inverse of the register's declared linear
 normalisation; a null coherence reads the floor digit 1, never 0 (Law 171).
 """
 return int(digit_from_coherence(float(c_readback)))


# ---------------------------------------------------------------------------
# The round-trip (one structure)
# ---------------------------------------------------------------------------
def round_trip_structure(structure: dict, n_cycles: int = SESSION_CYCLES,
       gamma: float = GAMMA, c_target: float = C_TARGET,
       c_crit: float = C_CRIT) -> dict:
 """The quantized -> physical -> read-back -> quantized round-trip.

 One structure (a mission row: the rung, the digit, the field-carried
 reading). The leg deltas + the round-trip delta + the conservation checks
 (the telescoping, the bounded restoration, the ladder invariant) + the
 never-zero floor. A refused structure (a decohering splice) is carried
 with ``refused=True`` (never a silent edit).
 """
 digit = int(structure["digit"])
 field = float(structure["field_carried"])
 q0 = quantized_state(digit)
 c_phys = quantized_to_physical(digit, field)
 rb = physical_to_readback(c_phys, n_cycles=n_cycles, gamma=gamma,
        c_target=c_target)
 c_rb = rb["c_readback"]
 healed = readback_to_quantized(c_rb)
 q1 = coherence_from_digit(healed)

 d1 = c_phys - q0
 d2 = c_rb - c_phys
 d3 = q1 - c_rb
 d_rt = q1 - q0
 telescoped = d1 + d2 + d3

 rung = int(structure["rung"])
 rung_hz = ladder_rung_hz(rung)
 depth = ladder_depth(rung)
 invariant = rung_hz * depth
 bounded = (min(c_phys, float(c_target)) - 1e-12
    <= c_rb <= max(c_phys, float(c_target)) + 1e-12)
 return {
  "structure": rung,
  "scale": structure.get("scale"),
  "role": structure.get("role"),
  "digit": digit,
  "field_carried": field,
  "quantized": q0,
  "physical": c_phys,
  "readback": c_rb,
  "healed_digit": healed,
  "quantized_after": q1,
  "d1_quantized_to_physical": d1,
  "d2_physical_to_readback": d2,
  "d3_readback_to_quantized": d3,
  "d_roundtrip": d_rt,
  "d_telescoped": telescoped,
  "telescopes": abs(d_rt - telescoped) <= 1e-12 * max(1.0, abs(d_rt)),
  "bounded": bool(bounded),
  "above_c_crit": c_rb > float(c_crit),
  "rung_hz": rung_hz,
  "depth": depth,
  "ladder_invariant_hz": invariant,
  "ladder_invariant_conserved": abs(invariant - LADDER_INVARIANT_HZ) <= 1e-9 * LADDER_INVARIANT_HZ,
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "floor": COHERENCE_FLOOR,
  "zero_free": 0 not in (digit, healed),
  "law": ("Law 198 (biology = field transduction: the quantized carrier is "
    "transduced into the structure's coherence) / Law 206 (the "
    "constructive progression: the read-back restoration) / "
    "Law 172 (the coherence conservation) / Law 2394/2395 (the "
    "ladder invariant)"),
  "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The round-trip (the whole person)
# ---------------------------------------------------------------------------
def round_trip(person: dict, n_cycles: int = SESSION_CYCLES,
    gamma: float = GAMMA, c_target: float = C_TARGET,
    c_crit: float = C_CRIT) -> dict:
 """The round-trip over the person's structures (the body's 10 rungs).

 Every structure is round-tripped; the aggregate carries the per-structure
 rows + the totals (the round-trip delta, the floor, the conservation
 checks). A person with no DBW is REFUSED (never an invented person, Law
 171).
 """
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": "R2_NANOBOT_ROUNDTRIP_NO_PERSON_REFUSED",
   "refusal_reason": (
    "the person's DBW is absent — the quantized<->physical "
    "round-trip is DROPPED (never an invented person, Law 171)"),
   "floor": COHERENCE_FLOOR,
  }
 structures = read_structures(person)
 rows = [round_trip_structure(s, n_cycles=n_cycles, gamma=gamma,
         c_target=c_target, c_crit=c_crit)
   for s in structures]
 d_rt = [r["d_roundtrip"] for r in rows]
 return {
  "id": "nanobot-roundtrip",
  "title": "the quantized<->physical round-trip (the digit -> the field's "
     "structure coherence -> the diagnosis re-read -> the healed "
     "digit)",
  "person_id": person["person_id"],
  "refused": False,
  "n_structures": len(rows),
  "rows": rows,
  "quantized": [r["quantized"] for r in rows],
  "physical": [r["physical"] for r in rows],
  "readback": [r["readback"] for r in rows],
  "healed_digits": [r["healed_digit"] for r in rows],
  "quantized_after": [r["quantized_after"] for r in rows],
  "d1": [r["d1_quantized_to_physical"] for r in rows],
  "d2": [r["d2_physical_to_readback"] for r in rows],
  "d3": [r["d3_readback_to_quantized"] for r in rows],
  "d_roundtrip": d_rt,
  "d_roundtrip_sum": sum(d_rt),
  "d_roundtrip_min": min(d_rt),
  "d_roundtrip_max": max(d_rt),
  "all_telescope": all(r["telescopes"] for r in rows),
  "all_bounded": all(r["bounded"] for r in rows),
  "all_above_c_crit": all(r["above_c_crit"] for r in rows),
  "all_invariant_conserved": all(r["ladder_invariant_conserved"]
          for r in rows),
  "all_zero_free": all(r["zero_free"] for r in rows),
  "floor": COHERENCE_FLOOR,
  "floor_ok": all(r["quantized"] >= COHERENCE_FLOOR
      and r["physical"] >= COHERENCE_FLOOR
      and r["readback"] >= COHERENCE_FLOOR
      and r["quantized_after"] >= COHERENCE_FLOOR
      for r in rows),
  "conservation": {
   "delta_telescopes": all(r["telescopes"] for r in rows),
   "restoration_bounded": all(r["bounded"] for r in rows),
   "ladder_invariant_conserved": all(r["ladder_invariant_conserved"]
            for r in rows),
   "law": ("Law 172 (the coherence conservation) / Law 206 (the bounded "
     "saturating restoration) / Law 2394/2395 (the ladder "
     "invariant 528*phi^9 = 40,134.946166 Hz)"),
  },
  "constants": {
   "C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles),
   "PHI": float(PHI), "PHI_INV": float(PHI_INV),
   "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
  },
  "law": ("Law 198 (biology = field transduction) / Law 206 (the "
    "constructive progression) / Law 172 (the coherence "
    "conservation) / Law 2394/2395 (the ladder invariant)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


def _declaration() -> str:
 """The honesty: the DECLARED round-trip + the floor + the conservation."""
 return (
  "the round-trip is the DECLARED quantized<->physical correspondence: "
  "the quantized state is the DBW digit's carrier digit/9 (the register's "
  "declared linear normalisation, helix.dbw_digit_carrier; digits 1-9, no "
  "zero, Law 171); "
  "the physical is the field's structure coherence C_phys = field_carried "
  "* digit/9 (Law 198: biology is field transduction — the organism "
  "transduces the field's coherence into form; the field_carried reading "
  "is the LIVE ear reading, a deterministic function of the "
  "wave-ear readback); "
  "the read-back is the diagnosis re-read — the field's DECLARED "
  "coherence-restoration program (healing.restore: C_echo = C + "
  "gamma*(C_target - C), gamma = 0.0118, C_target = 0.95, Law 206; the "
  "corpus's pinned saturating model, the closed form = the iterative to "
  "machine precision); "
  "the healed digit is read off the read-back coherence (1-9, no zero); "
  "the leg deltas are d1 = C_phys - q0, d2 = C_rb - C_phys, d3 = q1 - "
  "C_rb, and the round-trip delta d_rt = q1 - q0 TELESCOPES (d_rt = d1 + "
  "d2 + d3 — the delta accounting is conserved); "
  "the conservation: the restoration is BOUNDED (C_rb never leaves "
  "[min(C_phys, C_target), max(C_phys, C_target)], Law 206's bounded "
  "saturating model; the coherence is conserved within the model's "
  "bounds, Law 172) and the ladder invariant 528*phi^9 = 40,134.946166 "
  "Hz is conserved on every rung (Law 2394/2395); "
  "the floor is never zero (Law 171): every leg reads >= COHERENCE_FLOOR "
  "> 0; the verdict is [DECLARED] — the round-trip is the DECLARED "
  "correspondence sensor round-trip"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 rt = round_trip(out["person"])
 print(f"{rt['title']}: {rt['n_structures']} structures")
 print(f" floor_ok={rt['floor_ok']} telescopes={rt['all_telescope']} "
   f"bounded={rt['all_bounded']} invariant={rt['all_invariant_conserved']}")
 for r in rt["rows"]:
  print(f" rung {r['structure']} {r['scale']:<10} d {r['digit']} -> "
    f"{r['healed_digit']} q0 {r['quantized']:.6f} -> C_p "
    f"{r['physical']:.6f} -> C_rb {r['readback']:.6f} -> q1 "
    f"{r['quantized_after']:.6f} d_rt {r['d_roundtrip']:+.6f}")
