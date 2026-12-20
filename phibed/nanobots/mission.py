# -*- coding: utf-8 -*-
"""
phibed/nanobots/mission.py — the MISSION (READ -> TARGET -> SPLICE -> RE-COHERE).

The quantized nanobot's mission on the person's DBW, over the body's structures
(the 10 rungs of the COMPENDIUM_LADDER — the scale cascade molecular ->
structural -> organ; PERSON_FIELD_SPEC.md §0.1):

 READ  the per-structure coherence: the field's rung-lane reading
    (``phibed/readouts.py::_rung_lane`` — the reading
    ``phibed/diagnoses/readout.py`` reads; the LiveEarModel
    LIVE reading) weighted by the person's DBW digit's
    carrier (``digit/9``) — the register's coherence model
    (``helix.genome_map`` / ``helix.splice``);
 RECOGNIZE the reading matched against the person's template by the
    Law-190 coherence projection ``⟨reading|template⟩²`` (the
    resonance strength in (0, 1]; the identical template reads
    1.0) — the field recognizes what it already is;
 TARGET  the structures whose coherence is <= C_crit = 0.563263 (the
    decohered structures — Law 195: life = coherence maintenance;
    death is decoherence below C_crit);
 SPLICE  the rung-level digit edit (``helix.splice``): the nanobot
    raises the digit to the minimal DBW digit whose field-carried
    coherence clears C_crit, GUARDED (a decohering splice is
    REFUSED, never a silent edit);
 RE-COHERE the field's coherence-restoration program (``healing.restore``:
    C_echo = C + gamma·(C_target − C), gamma = 0.0118,
    C_target = 0.95, the SESSION'S CYCLES) -> the healed coherence
    + the heal delta (C_restored − C_spliced); the healed digit is
    read off the healed coherence (1-9, no zero).

The mission returns the per-structure healed digits + the heal deltas + the
never-zero floor. The verdict is [DECLARED] — the heal is the field's
coherence restoration toward C_target.

The honesty: the reading is the LIVE ear reading (a deterministic
function of the wave-ear readback); the splice
is the DECLARED rung-level digit edit (the DBW codec's digit->frequency map);
the re-coherence is the corpus's DECLARED saturating model (Law 206; the full
Law-176 Eq 1 is carried by the seed generation's carrier-recursion mode); the
floor is never zero (Law 171).

THE DIGIT-NORMALISATION DOCTRINE (declared explicitly, so the two are never
conflated): the DBW codec's digit->frequency map is the geometric ladder
``f = 528·φ^(d−1)`` (DBW_BRIDGE.md §3; digits 1-9, no zero), while this lane's
COHERENCE channel is the DECLARED LINEAR normalisation ``digit/9`` in
[1/9, 1] (the full carrier digit 9 reads 1.0). The two are DIFFERENT quantities
and neither is derived from the other: the codec's ``φ^(d−1)`` is a frequency
ratio on the φ-ladder (digit 1 -> 1, digit 9 -> φ⁸ ≈ 46.98), whereas ``digit/9``
is the digit's share of the full carrier. The lane binds the codec's frequency
to the linear coherence DELIBERATELY (not by accident): the linear map is the
register's declared coherence model (``helix.dbw_digit_carrier`` /
``helix.genome_map``), it is invertible (``digit_from_coherence`` reads the
digit back), and its minimum is the never-zero 1/9. The codec's ``φ^(d−1)``
weight is carried ONLY as the digit's frequency; it is never used as the
coherence.
"""
from __future__ import annotations

import math

from phibed import C_CRIT, C_TARGET, GAMMA
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 digit_from_coherence,
 scale_of_rung,
)
from phibed.nanobots.template import build_template, match, self_similarity
from phibed.readouts import _rung_lane
from phibed.register.helix import dbw_digit_carrier, splice
from phibed.register.seed import N_RUNGS

# HOOKUP (Piece 15, map row H24): the mission's structure counts run from
# the created NanoAssemblyGraph (Board P-031, CREATED-RUN at its label) —
# the created tree's parent is placed first on PYTHONPATH, ahead of the
# working tree, so this import binds the created tree; n_structures /
# n_targeted / n_refused in run_mission are graph_count read-backs over
# the mission's structure rows / target rows / refused rows, read back at
# their deciding sites. The mission's float quantities (the per-structure
# coherences, the Law-190 projection, the heal deltas, the restore legs)
# carry no quantity on NanoAssemblyGraph's integer surface and stand in
# this file's own forms at their labels (the restore(...) and coupling
# legs standing per map row H13); the carried int(...) values (the
# recognition's n, the template's counts) are pass-throughs of values
# decided in their own modules and stand at their labels.
import nanoassemblygraph

#: The body's structures (the 10 rungs of the COMPENDIUM_LADDER; the scale
#: cascade molecular -> structural -> organ).
STRUCTURE_RUNGS: tuple[int, ...] = tuple(range(N_RUNGS))

#: The refusal codes (the sealed refusal receipts).
R2_NANOBOT_NO_TEMPLATE_REFUSED = "R2_NANOBOT_NO_TEMPLATE_REFUSED"


# ---------------------------------------------------------------------------
# The READ (the per-structure coherence)
# ---------------------------------------------------------------------------
def read_structures(person: dict) -> list[dict]:
 """READ: the per-structure coherence over the body's 10 rungs.

 Each structure carries the rung's role + exact ladder reading, the person's
 DBW digit, the field's rung-lane reading (the DECLARED LiveEarModel
 reading), and the structure's coherence ``field_carried · digit/9`` (the
 register's model). The floor is never zero (Law 171).
 """
 structures: list[dict] = []
 for rung in STRUCTURE_RUNGS:
  lane = _rung_lane(rung)
  dbw = person["dbw"][rung]
  digit = int(dbw["digit"])
  field = float(lane["coherence"])
  coherence = max(field * dbw_digit_carrier(digit), COHERENCE_FLOOR)
  structures.append({
   "rung": rung,
   "role": lane["role"],
   "scale": scale_of_rung(rung),
   "rung_hz": float(lane["rung_hz"]),
   "depth": float(lane["depth"]),
   "digit": digit,
   "carrier": dbw_digit_carrier(digit),
   "field_carried": field,
   "coherence": coherence,
   "read_source": ("phibed/readouts.py::_rung_lane (the per-structure "
       "coherence phibed/diagnoses/readout.py reads; the "
       "LiveEarModel LIVE reading)"),
   "floor": COHERENCE_FLOOR,
  })
 return structures


# ---------------------------------------------------------------------------
# THE RECOGNITION (the reading matched against the template, Law 190)
# ---------------------------------------------------------------------------
def _template_body(template: dict) -> dict:
 """The template's body rungs (the 10 COMPENDIUM_LADDER rungs 0..9).

 The person's DBW spans the deeper octaves too; the mission's READ covers the
 body's 10 rungs, so the Law-190 projection is taken against the template's
 body rungs (an equal-length vector — never a misaligned projection).
 """
 return {"rungs": [r for r in template["rungs"] if int(r["rung"]) < N_RUNGS]}


def recognize_reading(structures: list[dict], template: dict) -> dict:
 """RECOGNIZE: the mission's reading matched against the template (Law 190).

 The per-structure reading (the 10 body rungs' coherences) is projected
 against the template's body rungs by the Law-190 coherence projection
 ``⟨reading|template⟩²`` — the normalised inner product of the two
 per-rung coherence vectors, squared: the resonance strength in (0, 1].
 The identical template reads 1.0; a null vector reads the never-zero floor
 (Law 171). This is the nanogene's core: the field recognizes what it
 already is before it targets/splices/re-coheres.
 """
 return match(structures, _template_body(template))


# ---------------------------------------------------------------------------
# THE TARGET (the decohered structures)
# ---------------------------------------------------------------------------
def target_structures(structures: list[dict],
      c_crit: float = C_CRIT) -> list[dict]:
 """TARGET: the structures whose coherence is <= C_crit (the decohered ones).

 Law 195: life is the field's self-maintenance above C_crit; a structure at
 or below the threshold is the nanobot's target.
 """
 return [s for s in structures if s["coherence"] <= float(c_crit)]


# ---------------------------------------------------------------------------
# THE SPLICE (the rung-level digit edit, guarded)
# ---------------------------------------------------------------------------
def digit_clearing_crit(field_carried: float, c_crit: float = C_CRIT) -> int:
 """The minimal DBW digit whose field-carried coherence clears C_crit.

 ``digit = floor(C_crit·9 / field_carried) + 1`` — the least edit that keeps
 the coherence above the emergence threshold (the guard's threshold).
 """
 need = float(c_crit) * 9.0 / max(float(field_carried), COHERENCE_FLOOR)
 return max(1, min(9, int(math.floor(need)) + 1))


def splice_structure(structure: dict, new_digit: int | None = None,
      c_crit: float = C_CRIT) -> dict:
 """SPLICE: the rung-level digit edit (``helix.splice``), guarded.

 The digit is raised to ``new_digit`` (default: the minimal digit clearing
 C_crit). The guard refuses a splice whose coherence <= C_crit (the
 refusal wall) — a decohering edit is never applied.
 """
 field = float(structure["field_carried"])
 digit = (digit_clearing_crit(field, c_crit) if new_digit is None
    else int(new_digit))
 gene = {
  "key": f"rung-{int(structure['rung'])}",
  "field_carried": field,
  "digit": int(structure["digit"]),
 }
 sp = splice(gene, digit)
 return {
  "structure": int(structure["rung"]),
  "digit": digit,
  "splice": sp,
  "refused": bool(sp["refused"]),
  "coherence_after_splice": float(sp["coherence"]),
  "reason": sp["reason"],
 }


# ---------------------------------------------------------------------------
# THE RE-COHERE (the field's coherence-restoration program)
# ---------------------------------------------------------------------------
def recohere_structure(structure: dict, splice_result: dict,
      n_cycles: int = SESSION_CYCLES,
      gamma: float = GAMMA,
      c_target: float = C_TARGET) -> dict:
 """RE-COHERE: ``healing.restore`` on the spliced coherence.

 The constructive progression ``C_echo = C + gamma·(C_target − C)`` run for
 the SESSION'S CYCLES -> the healed coherence + the heal delta. The healed
 digit is read off the healed coherence (1-9, no zero). A refused splice is
 carried, never healed.
 """
 if splice_result["refused"]:
  return {
   "structure": int(structure["rung"]),
   "refused": True,
   "code": splice_result["splice"]["code"],
   "reason": splice_result["reason"],
   "healed_digit": int(structure["digit"]),
   "c_restored": float(structure["coherence"]),
   "heal_delta": 0.0,
   "floor": COHERENCE_FLOOR,
  }
 c0 = float(splice_result["coherence_after_splice"])
 rec = restore(c0, n_cycles=n_cycles, gamma=gamma, c_target=c_target)
 return {
  "structure": int(structure["rung"]),
  "refused": False,
  "code": None,
  "reason": rec["verdict"],
  "healed_digit": digit_from_coherence(rec["c_restored"]),
  "c_restored": float(rec["c_restored"]),
  "heal_delta": float(rec["heal_delta"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "floor": COHERENCE_FLOOR,
 }


# ---------------------------------------------------------------------------
# The mission
# ---------------------------------------------------------------------------
def run_mission(person: dict, n_cycles: int = SESSION_CYCLES,
    gamma: float = GAMMA, c_target: float = C_TARGET,
    c_crit: float = C_CRIT) -> dict:
 """The mission: READ -> RECOGNIZE -> TARGET -> SPLICE -> RE-COHERE.

 Every structure is read; the reading is recognized against the person's
 template (the Law-190 projection); the decohered structures (coherence <=
 C_crit) are targeted, spliced (guarded) and re-cohered; the coherent
 structures are carried unchanged (heal delta 0 — no edit, no restoration).
 The result carries the per-structure healed digits + the heal deltas + the
 recognition + the floor.
 """
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": R2_NANOBOT_NO_TEMPLATE_REFUSED,
   "refusal_reason": (
    "the person's DBW is absent — the nanobot mission is DROPPED "
    "(never an invented person, Law 171)"),
  }
 template = build_template(person)
 ss = self_similarity(template)
 structures = read_structures(person)
 recognition = recognize_reading(structures, template)
 targets = target_structures(structures, c_crit=c_crit)
 target_rungs = {s["rung"] for s in targets}

 rows: list[dict] = []
 for s in structures:
  if s["rung"] in target_rungs:
   sp = splice_structure(s, c_crit=c_crit)
   rc = recohere_structure(s, sp, n_cycles=n_cycles, gamma=gamma,
         c_target=c_target)
   rows.append({
    **s,
    "targeted": True,
    "splice_digit": sp["digit"],
    "coherence_after_splice": sp["coherence_after_splice"],
    "healed_digit": rc["healed_digit"],
    "c_restored": rc["c_restored"],
    "heal_delta": rc["heal_delta"],
    "refused": rc["refused"],
    "refusal_code": rc["code"],
    "reason": rc["reason"],
    "verdict": "[DECLARED]",
   })
  else:
   rows.append({
    **s,
    "targeted": False,
    "splice_digit": s["digit"],
    "coherence_after_splice": s["coherence"],
    "healed_digit": s["digit"],
    "c_restored": s["coherence"],
    "heal_delta": 0.0,
    "refused": False,
    "refusal_code": None,
    "reason": (f"the structure is coherent "
       f"({s['coherence']:.6f} > C_crit = {c_crit}); "
       f"no edit, no restoration (Law 195)"),
    "verdict": "[DECLARED]",
   })

 return {
  "person_id": person["person_id"],
  "n_structures": nanoassemblygraph.graph_count(rows),
  "n_targeted": nanoassemblygraph.graph_count(targets),
  "n_refused": nanoassemblygraph.graph_count(
   [1 for r in rows if r["refused"]]),
  "structures": rows,
  "healed_digits": [int(r["healed_digit"]) for r in rows],
  "heal_deltas": [float(r["heal_delta"]) for r in rows],
  "floor": COHERENCE_FLOOR,
  "recognition": {
   "projection": float(recognition["projection"]),
   "recognition": float(recognition.get("recognition",
            recognition["projection"])),
   "ok": bool(recognition["ok"]),
   "refused": bool(recognition["refused"]),
   "n": int(recognition["n"]),
   "law": recognition.get("law"),
   "reason": recognition["reason"],
   "floor": float(recognition["floor"]),
  },
  "template": {
   "person_id": template["person_id"],
   "n_rungs": template["n_rungs"],
   "self_similar": ss["ok"],
   "self_similarity_violations": ss["n_violations"],
  },
  "constants": {
   "C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles),
  },
  "law": ("Law 190 (recognition = the reading matched against the "
    "template, <reading|template>^2) / Law 195 (life = coherence "
    "maintenance above C_crit) / Law 206 (the constructive "
    "progression); the rung-level splice is the DBW codec's digit "
    "edit (DBW_BRIDGE.md §3)"),
  "declaration": _declaration(),
 }


def _declaration() -> str:
 """The honesty: the READ/RECOGNIZE/TARGET/SPLICE/RE-COHERE + the floor."""
 return (
  "the mission is the quantized nanobot's READ -> RECOGNIZE -> TARGET -> "
  "SPLICE -> RE-COHERE on the person's DBW over the body's 10 structures "
  "(the COMPENDIUM_LADDER rungs; the scale cascade molecular -> structural "
  "-> organ); "
  "the READ is the per-structure coherence = the field's rung-lane "
  "reading (phibed/readouts.py::_rung_lane — the reading "
  "phibed/diagnoses/readout.py reads; the LiveEarModel LIVE reading, "
  "read off the live wave-ear readback "
  "sensor reading) weighted by the person's DBW digit's carrier digit/9 "
  "(the register's coherence model, helix.genome_map/helix.splice); "
  "the RECOGNIZE is the reading matched against the person's template by "
  "the DECLARED Law-190 coherence projection <reading|template>^2 (the "
  "normalised inner product of the per-rung coherence vectors, squared — "
  "the resonance strength in (0, 1]; the identical template reads 1.0, a "
  "null vector reads the never-zero floor, Law 171) — the field recognizes "
  "what it already is; "
  f"the TARGET is the structures whose coherence <= C_crit = {C_CRIT} "
  "(the decohered structures — Law 195: life = coherence maintenance; "
  "death is decoherence below C_crit); "
  "the SPLICE is the rung-level digit edit (helix.splice — the DBW "
  "codec's digit->frequency map f = 528·φ^(d−1)); the digit is raised to "
  "the minimal digit clearing C_crit, GUARDED (a splice whose coherence "
  "<= C_crit is REFUSED — the refusal wall); "
  "the RE-COHERE is the field's DECLARED coherence-restoration program "
  "(healing.restore: C_echo = C + gamma·(C_target − C), gamma = 0.0118, "
  f"C_target = {C_TARGET}, run for the SESSION'S {SESSION_CYCLES} "
  "cycles; the restore is the corpus's DECLARED saturating model, Law 206 "
  "(the full Law-176 Eq 1 is carried by the seed generation's "
  "carrier-recursion mode)) -> the healed coherence + the heal delta "
  "(C_restored − C_spliced); the healed digit is read off the healed "
  "coherence (1-9, no zero); "
  "the floor is never zero (Law 171); the verdict is [DECLARED] — the "
  "heal is the field's coherence restoration toward C_target"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.seed import LiveEarModel, build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 m = run_mission(out["person"])
 print(f"mission: {m['n_structures']} structures, "
   f"{m['n_targeted']} targeted, {m['n_refused']} refused")
 print(f" self-similar template: {m['template']['self_similar']}")
 for r in m["structures"]:
  print(f" rung {r['rung']} {r['scale']:<10} digit {r['digit']} "
    f"-> splice {r['splice_digit']} -> healed {r['healed_digit']} "
    f"C {r['coherence']:.6f} -> {r['c_restored']:.6f} "
    f"heal {r['heal_delta']:+.6f}")
