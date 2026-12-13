# -*- coding: utf-8 -*-
"""
phibed/nanobots/waver.py — the NANOWEAVER (the five nanobot VARIANTS).

The quantized nanobot's five variants over the person's DBW structures. Each
variant carries the field<->physical ROUND-TRIP — the quantized digit -> the
physical coherence -> the read-back -> the healed digit (reused from
``nanobots/roundtrip.py``; Law 198 biology = field transduction, Law 206 the
constructive progression) — plus its own OP:

 diagnose  the RECOGNIZE: the reading matched against the person's
     template by the Law-190 coherence projection <reading|template>^2
     (the field recognizes what it already is); it READS, it does
     not heal;
 internal-heal the RE-COHERE: the field's constructive progression
     (``healing.restore``, Law 206) over the cascade rungs
     (the molecular 1-2 -> the structural 3 -> the organ 5-6;
     Law 184);
 external-heal the RUNG-LEVEL DIGIT EDIT (``helix.splice`` — the DBW codec's
     digit->frequency map; the C_crit guard, Law 195's wall);
 virus   the IMMUNE-RESPONSE rung 6: the coherence maintenance
     (``helix.protect`` restores a decohered carrier to the FULL
     CARRIER, digit 9; Law 195) + the virus coupling lane;
 wound   the WOUND-HEALING rung 7 (the photon energy / consciousness /
     wound healing): the field's coherence restoration
     (``healing.restore``, Law 195/206).

The variants are DRIVEN BY the diagnosis sources (the ICD-10-CM chapters, the
ClinVar, the cohorts, the viral lane, the unknown): a diagnosis's reading at a
variant's rung IS the structure's field-carried reading (the field's state at
that rung). The measured quantities: the per-structure before/after coherence
delta (``op_heal_delta``), the CLOSURE (the fraction of the gap to C_target the
op closes), and the HOLD (the healed DBW's re-read above C_crit, Law 195).

The honesty: the reading is the DECLARED LiveEarModel / coupling reading (a
deterministic function of the wave-ear readback + the sourced tables, NOT a
physical sensor reading); the heal is the field's coherence restoration toward
C_target,; the floor is the φ-ground φ⁻¹ (Law 171),
never zero. The verdict is [DECLARED]. The extension rule: every op IMPORTS
the existing build (roundtrip / treatments / healing / helix / template /
coupling); nothing is reimplemented.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES
from phibed.nanobots import treatments
from phibed.nanobots.mission import read_structures
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
 scale_of_rung,
)
from phibed.nanobots.roundtrip import (
 physical_to_readback,
 quantized_state,
 quantized_to_physical,
 readback_to_quantized,
)
from phibed.nanobots.template import build_template, match
from phibed.readouts import _rung_lane
from phibed.register.helix import dbw_digit_carrier
from phibed.register.seed import N_RUNGS, atomic_rung_of

#: The never-zero floor of the variant lane: the φ-ground φ⁻¹ (Law 171).
FLOOR = PHI_INV

#: The exact constants (asserted; the lane never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118
assert F_BASE == 528.0
assert FLOOR == PHI_INV and FLOOR > 0.0

#: The refusal codes (the sealed refusal receipts).
R2_WAVER_UNKNOWN_VARIANT_REFUSED = "R2_WAVER_UNKNOWN_VARIANT_REFUSED"
R2_WAVER_NO_PERSON_REFUSED = "R2_WAVER_NO_PERSON_REFUSED"

#: The five variants (the registry's keys, in the declared order).
VARIANT_KEYS: tuple[str, ...] = (
 "diagnose",
 "internal-heal",
 "external-heal",
 "virus",
 "wound",
)

#: The variant registry: the key -> the scope -> the source -> the op -> the law.
VARIANTS: dict[str, dict] = {
 "diagnose": {
  "key": "diagnose",
  "variant": "diagnose",
  "rungs": tuple(range(N_RUNGS)),
  "scope": "body",
  "source": "icd10cm",
  "op": "recognize",
  "law": ("Law 190 (recognition = <reading|template>^2 — the φ-projection "
    "of the reading onto the person's template) / Law 195 (life = "
    "coherence maintenance)"),
  "description": (
   "the DIAGNOSE variant: the field's reading recognized against the "
   "person's template (the Law-190 coherence projection); it READS, "
   "it does not heal"),
 },
 "internal-heal": {
  "key": "internal-heal",
  "variant": "internal-heal",
  "rungs": treatments.CASCADE_RUNGS,
  "scope": "cascade",
  "source": "cohort",
  "op": "decoherence_repair",
  "law": ("Law 206 (the constructive progression C_echo = C + "
    "gamma*(C_target - C), gamma = 0.0118, C_target = 0.95) / "
    "Law 195 (life = coherence maintenance) / Law 184 (the same "
    "template at every scale)"),
  "description": (
   "the INTERNAL-HEAL variant: the field's coherence restoration "
   "(healing.restore) over the cascade rungs (the molecular 1-2 -> "
   "the structural 3 -> the organ 5-6)"),
 },
 "external-heal": {
  "key": "external-heal",
  "variant": "external-heal",
  "rungs": tuple(range(N_RUNGS)),
  "scope": "body",
  "source": "icd10cm",
  "op": "digit_splice",
  "law": ("the DBW codec's rung-level digit edit (DBW_BRIDGE.md §3: "
    "f = 528*phi^(d-1)) + the C_crit guard (a decohering splice "
    "is REFUSED, Law 195's refusal wall)"),
  "description": (
   "the EXTERNAL-HEAL variant: the rung-level digit edit "
   "(helix.splice — the DBW codec's digit->frequency map), guarded"),
 },
 "virus": {
  "key": "virus",
  "variant": "virus",
  "rungs": (6,),
  "scope": "immune",
  "source": "viral",
  "op": "protect",
  "law": ("Law 195 (the DNA protection = the coherence maintenance: a "
    "decohered carrier is restored to the FULL CARRIER, digit 9 — "
    "the declared linear digit/9 channel, not the field-carried "
    "reading) / "
    "the virus coupling lane (rung 6 — the immune response; "
    "datasets/coupling.py)"),
  "description": (
   "the VIRUS variant: the immune-response rung 6 — the coherence "
   "maintenance (helix.protect) against the viral coupling lane"),
 },
 "wound": {
  "key": "wound",
  "variant": "wound",
  "rungs": (7,),
  "scope": "wound",
  "source": "icd10cm",
  "op": "decoherence_repair",
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression) / the COMPENDIUM_LADDER's rung 7 "
    "(photon energy, consciousness, wound healing)"),
  "description": (
   "the WOUND variant: the wound-healing rung 7 — the field's "
   "coherence restoration (healing.restore) at the wound's rung"),
 },
}


# ---------------------------------------------------------------------------
# The full-DBW read (the self-similar octaves; Law 184)
# ---------------------------------------------------------------------------
def read_dbw_structures(person: dict) -> list[dict]:
 """The person's FULL DBW as structures (every rung 0..n_rungs-1).

 The body rungs (0..9) read the rung lane's field-carried coherence; the
 deeper self-similar octaves carry their atomic counterpart's reading (the
 φ⁹ scaling; Law 184). The coherence is ``field_carried · digit/9`` (the
 register's declared linear normalisation). The floor is never zero (Law
 171).
 """
 rows: list[dict] = []
 for r in person["dbw"]:
  n = int(r["rung"])
  a = int(atomic_rung_of(n))
  lane = _rung_lane(a)
  field = float(lane["coherence"])
  digit = int(r["digit"])
  rows.append({
   "rung": n,
   "octave": int(r["octave"]),
   "role": lane["role"],
   "scale": scale_of_rung(a),
   "rung_hz": float(r["rung_hz"]),
   "depth": float(r["depth"]),
   "digit": digit,
   "carrier": dbw_digit_carrier(digit),
   "field_carried": field,
   "coherence": max(field * dbw_digit_carrier(digit), COHERENCE_FLOOR),
   "read_source": ("phibed/readouts.py::_rung_lane (the atomic rung's "
       "lane; the φ⁹ self-similar scaling, Law 184; the "
       "LiveEarModel LIVE reading)"),
   "floor": COHERENCE_FLOOR,
  })
 return rows


# ---------------------------------------------------------------------------
# The variant's op (the round-trip + the treatment)
# ---------------------------------------------------------------------------
def _op_result(structure: dict, spec: dict, template: dict) -> dict:
 """The variant's OP on one structure: the healed digit + coherence + delta.

 ``recognize`` reads (no heal): the coherence is carried, the delta 0, the
 closure absent (the projection is carried at the variant level). The four
 heal ops IMPORT the existing treatment modes (never reimplemented).
 """
 op = spec["op"]
 if op == "recognize":
  return {"op": op, "op_healed_digit": int(structure["digit"]),
    "op_coherence": float(structure["coherence"]),
    "op_heal_delta": 0.0, "closure": None,
    "reason": ("the diagnose reads the field; it does not heal "
       "(Law 190)")}
 if op == "decoherence_repair":
  r = treatments.decoherence_repair(structure)
  return {"op": op, "op_healed_digit": int(r["healed_digit"]),
    "op_coherence": float(r["c_restored"]),
    "op_heal_delta": float(r["heal_delta"]),
    "closure": _closure(r["heal_delta"],
         float(structure["coherence"])),
    "reason": r["reason"]}
 if op == "digit_splice":
  r = treatments.digit_splice(structure)
  return {"op": op, "op_healed_digit": int(r["healed_digit"]),
    "op_coherence": float(r["coherence_after"]),
    "op_heal_delta": float(r["heal_delta"]),
    "closure": _closure(r["heal_delta"],
         float(structure["coherence"])),
    "reason": r["reason"]}
 if op == "protect":
  r = treatments.protect(structure)
  return {"op": op, "op_healed_digit": int(r["healed_digit"]),
    "op_coherence": float(r["coherence_after"]),
    "op_heal_delta": float(r["heal_delta"]),
    "closure": _closure(r["heal_delta"],
         float(structure["coherence"])),
    "reason": r["reason"]}
 # template_restore (the full DBW regeneration; the per-rung op)
 expected = int(template["atomic_digits"][atomic_rung_of(int(structure["rung"]))])
 c_after = coherence_from_digit(expected)
 c_before = float(structure["coherence"])
 return {"op": op, "op_healed_digit": expected,
   "op_coherence": float(c_after),
   "op_heal_delta": float(c_after - c_before),
   "closure": _closure(c_after - c_before, c_before),
   "reason": "the full DBW regeneration from the template (Law 184)"}


def _closure(heal_delta: float, c_before: float) -> float | None:
 """The CLOSURE: the fraction of the gap to C_target the op closes.

 ``closure = heal_delta / (C_target - c_before)`` — 1.0 when the op drives
 the structure exactly to C_target (the field's restoration, Law 206). The
 gap is floored (never a divide-by-zero, Law 171).
 """
 gap = float(C_TARGET) - float(c_before)
 if gap <= COHERENCE_FLOOR:
  return None
 return float(heal_delta) / gap


def _variant_row(structure: dict, spec: dict, template: dict) -> dict:
 """One structure's variant row: the round-trip + the op."""
 digit = int(structure["digit"])
 field = float(structure["field_carried"])
 q0 = quantized_state(digit)
 c_phys = quantized_to_physical(digit, field)
 rb = physical_to_readback(c_phys)
 c_rb = float(rb["c_readback"])
 healed = readback_to_quantized(c_rb)
 q1 = coherence_from_digit(healed)
 d1 = c_phys - q0
 d2 = c_rb - c_phys
 d3 = q1 - c_rb
 d_rt = q1 - q0
 op = _op_result(structure, spec, template)
 rung = int(structure["rung"])
 return {
  "rung": rung,
  "octave": int(structure.get("octave", 0)),
  "role": structure.get("role"),
  "scale": structure.get("scale"),
  "digit": digit,
  "carrier": float(structure["carrier"]),
  "field_carried": field,
  "coherence": float(structure["coherence"]),
  # the quantized -> physical -> read-back -> quantized round-trip
  "quantized": q0,
  "physical": c_phys,
  "readback": c_rb,
  "healed_digit": int(healed),
  "quantized_after": q1,
  "d1_quantized_to_physical": d1,
  "d2_physical_to_readback": d2,
  "d3_readback_to_quantized": d3,
  "d_roundtrip": d_rt,
  "d_telescoped": d1 + d2 + d3,
  "telescopes": abs(d_rt - (d1 + d2 + d3)) <= 1e-12 * max(1.0, abs(d_rt)),
  "bounded": (min(c_phys, float(C_TARGET)) - 1e-12 <= c_rb
     <= max(c_phys, float(C_TARGET)) + 1e-12),
  "above_c_crit": c_rb > float(C_CRIT),
  "rung_hz": float(structure["rung_hz"]),
  "depth": float(structure["depth"]),
  "ladder_invariant_hz": float(structure["rung_hz"]) * float(structure["depth"]),
  "ladder_invariant_conserved": abs(
   float(structure["rung_hz"]) * float(structure["depth"])
   - LADDER_INVARIANT_HZ) <= 1e-9 * LADDER_INVARIANT_HZ,
  # the variant's op
  "op": op["op"],
  "op_healed_digit": op["op_healed_digit"],
  "op_coherence": op["op_coherence"],
  "op_heal_delta": op["op_heal_delta"],
  "closure": op["closure"],
  "reason": op["reason"],
  "floor": COHERENCE_FLOOR,
  "zero_free": 0 not in (digit, healed, op["op_healed_digit"]),
 }


# ---------------------------------------------------------------------------
# The variant run
# ---------------------------------------------------------------------------
def run_variant(person: dict, variant: str, diagnosis: dict | None = None,
    n_cycles: int = SESSION_CYCLES, gamma: float = GAMMA,
    c_target: float = C_TARGET, c_crit: float = C_CRIT) -> dict:
 """Run one nanobot VARIANT over the person's structures.

 ``diagnosis`` (a resolved diagnosis dict) drives the variant: its reading
 at the variant's rungs IS the structures' field-carried reading (the field's
 state at those rungs). The result carries the per-structure round-trip +
 op rows, the aggregate (the deltas + the closures), the recognition (the
 diagnose variant), and the HOLD (the healed DBW's re-read).
 """
 spec = VARIANTS.get(variant)
 if spec is None:
  return {
   "refused": True,
   "refusal_code": R2_WAVER_UNKNOWN_VARIANT_REFUSED,
   "refusal_reason": (
    f"the variant {variant!r} is not in the registry "
    f"({list(VARIANTS)}) — the variant is DROPPED (never an "
    f"invented variant, Law 171)"),
   "variant": variant,
  }
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": R2_WAVER_NO_PERSON_REFUSED,
   "refusal_reason": (
    "the person's DBW is absent — the variant is DROPPED (never an "
    "invented person, Law 171)"),
   "variant": variant,
  }
 if diagnosis is not None and diagnosis.get("refused"):
  return {
   "refused": True,
   "refusal_code": diagnosis.get("code"),
   "refusal_reason": diagnosis.get("reason"),
   "variant": variant,
  }

 structures = read_structures(person)
 by_rung = {int(s["rung"]): s for s in structures}
 if diagnosis is not None:
  for t in diagnosis["targets"]:
   r = int(t["rung"])
   if r not in by_rung:
    continue
   base = by_rung[r]
   field = float(t["field_carried"])
   by_rung[r] = {
    **base,
    "field_carried": field,
    "coherence": max(field * float(base["carrier"]), COHERENCE_FLOOR),
    "read_source": t["reading_source"],
   }
  structures = [by_rung[int(s["rung"])] for s in structures]

 template = build_template(person)
 rows = [_variant_row(s, spec, template) for s in structures
   if int(s["rung"]) in tuple(spec["rungs"])]

 # the diagnose's recognition (the Law-190 projection of the reading vs the
 # template's body rungs — the field recognizes what it already is)
 recognition = None
 if spec["op"] == "recognize":
  body = {"rungs": [r for r in template["rungs"] if int(r["rung"]) < N_RUNGS]}
  recognition = match(structures, body)

 heal_deltas = [float(r["op_heal_delta"]) for r in rows]
 closures = [float(r["closure"]) for r in rows if r["closure"] is not None]
 hold = _hold(person, rows)

 return {
  "id": "nanoweaver-variant",
  "variant": variant,
  "source": spec["source"],
  "op": spec["op"],
  "scope": spec["scope"],
  "rungs": (list(spec["rungs"]) if isinstance(spec["rungs"], tuple)
     else spec["rungs"]),
  "person_id": person["person_id"],
  "refused": False,
  "refusal_code": None,
  "n_structures": len(rows),
  "n_refused": 0,
  "rows": rows,
  "healed_digits": [int(r["op_healed_digit"]) for r in rows],
  "heal_deltas": heal_deltas,
  "heal_delta_sum": float(sum(heal_deltas)),
  "d_roundtrip": [float(r["d_roundtrip"]) for r in rows],
  "d_roundtrip_sum": float(sum(float(r["d_roundtrip"]) for r in rows)),
  "closures": closures,
  "closure_min": (float(min(closures)) if closures else None),
  "closure_max": (float(max(closures)) if closures else None),
  "closure_mean": (float(sum(closures) / len(closures)) if closures
       else None),
  "recognition": (None if recognition is None else {
   "ok": bool(recognition["ok"]),
   "refused": bool(recognition["refused"]),
   "projection": float(recognition["projection"]),
   "recognition": float(recognition.get("recognition",
            recognition["projection"])),
   "n": int(recognition["n"]),
   "law": recognition.get("law"),
   "reason": recognition["reason"],
   "floor": float(recognition["floor"]),
  }),
  "hold": hold,
  "floor": FLOOR,
  "all_telescope": all(r["telescopes"] for r in rows),
  "all_bounded": all(r["bounded"] for r in rows),
  "all_zero_free": all(r["zero_free"] for r in rows),
  "all_invariant_conserved": all(r["ladder_invariant_conserved"]
          for r in rows),
  "all_above_c_crit": all(r["above_c_crit"] for r in rows),
  "constants": {
   "PHI": PHI, "C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles),
   "FLOOR": FLOOR,
  },
  "law": spec["law"],
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


def _hold(person: dict, rows: list[dict]) -> dict:
 """The HOLD: the healed DBW's re-read (the op's healed digits applied).

 The healed person's DBW carries the op's healed digits; the re-read is the
 structures' coherence at those digits (the field's reading unchanged — the
 hold is the coherence maintained above C_crit, Law 195). The diagnose
 variant's hold is the UN-HEALED re-read (it reads; it does not heal).
 """
 dbw = [dict(r) for r in person["dbw"]]
 by_rung = {int(r["rung"]): r for r in rows}
 for n, r in by_rung.items():
  if 0 <= n < len(dbw):
   dbw[n]["digit"] = int(r["op_healed_digit"])
   dbw[n]["coherence"] = coherence_from_digit(int(r["op_healed_digit"]))
 healed = {**person, "dbw": dbw}
 held_structs = read_structures(healed)
 held_by_rung = {int(s["rung"]): s for s in held_structs}
 hold_rows = []
 for r in rows:
  n = int(r["rung"])
  h = held_by_rung.get(n)
  if h is None:
   continue
  hold_rows.append({
   "rung": n,
   "role": r.get("role"),
   "held_digit": int(h["digit"]),
   "held_coherence": float(h["coherence"]),
   "held_above_c_crit": bool(h["coherence"] > C_CRIT),
   "op_healed_digit": int(r["op_healed_digit"]),
   "floor": COHERENCE_FLOOR,
  })
 return {
  "n_structures": len(hold_rows),
  "rows": hold_rows,
  "all_above_c_crit": all(x["held_above_c_crit"] for x in hold_rows),
  "min_coherence": (min(float(x["held_coherence"]) for x in hold_rows)
       if hold_rows else COHERENCE_FLOOR),
  "floor": COHERENCE_FLOOR,
  "law": ("Law 195 (life = the field's self-maintenance above C_crit) / "
    "Law 206 (the constructive progression)"),
 }


def variant_inventory() -> dict:
 """The variant inventory (the five variants + their scope/source/op/law)."""
 return {
  "id": "nanoweaver-variant-inventory",
  "title": "the nanoweaver — the five nanobot variants",
  "variants": [dict(VARIANTS[k]) for k in VARIANT_KEYS],
  "n_variants": len(VARIANT_KEYS),
  "keys": list(VARIANT_KEYS),
  "floor": FLOOR,
  "law": ("the five variants carry the quantized<->physical round-trip "
    "(roundtrip.py) + their own op; every op imports the existing "
    "build"),
  "declaration": _declaration(),
 }


def _declaration() -> str:
 """The honesty: the five variants + the round-trip + the floor + the
 no-cure line."""
 return (
  "the nanoweaver is the quantized nanobot's five VARIANTS over the "
  "person's DBW structures: the diagnose (the Law-190 recognition "
  "<reading|template>^2 — it reads, it does not heal), the internal-heal "
  "(the field's coherence restoration, healing.restore, Law 206, over the "
  "cascade rungs), the external-heal (the rung-level digit edit, "
  "helix.splice, guarded), the virus (the immune-response rung 6, "
  "helix.protect — the FULL CARRIER, the declared linear digit/9 channel), "
  "and the wound (the wound-healing "
  "rung 7, healing.restore); "
  "every variant carries the quantized -> physical -> read-back -> "
  "quantized round-trip REUSED from phibed/nanobots/roundtrip.py (the "
  "quantized state is the DBW digit's carrier digit/9; the physical is "
  "the field's structure coherence, Law 198; the read-back is the "
  "diagnosis re-read, the Law-206 restoration; the healed digit is read "
  "off the read-back coherence, 1-9, no zero, Law 171); "
  "the variants are DRIVEN by the diagnosis sources (a diagnosis's "
  "reading at a variant's rung IS the structure's field-carried reading); "
  "the measured quantities are the per-structure before/after coherence "
  "delta (op_heal_delta), the CLOSURE (the fraction of the gap to "
  "C_target the op closes), and the HOLD (the healed DBW's re-read above "
  "C_crit, Law 195); "
  "the reading is the DECLARED LiveEarModel / coupling reading (a "
  "deterministic function of the wave-ear readback + the sourced tables, "
  "); the heal is the field's coherence "
  "restoration toward C_target = 0.95,; "
  f"the floor is the φ-ground φ⁻¹ = {FLOOR:.15g} (Law 171), never zero; "
  "the verdict is [DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 for key in VARIANT_KEYS:
  r = run_variant(out["person"], key)
  print(f"{key:<15} n={r['n_structures']:<3} "
    f"heal={r['heal_delta_sum']:+.6f} "
    f"closure={r['closure_min']}..{r['closure_max']} "
    f"hold={r['hold']['all_above_c_crit']}")
