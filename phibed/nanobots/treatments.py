# -*- coding: utf-8 -*-
"""
phibed/nanobots/treatments.py — the NANOBOT TREATMENT REGISTRY (the five modes).

The quantized nanobot's treatment lane: the five treatment modes over the
person's DBW structures, driven by EVERY diagnosis source.

The five modes
--------------
 decoherence_repair the RE-COHERE: the field's constructive progression
      ``C_echo = C + gamma*(C_target - C)`` (Law 206;
      ``healing.restore`` — imported, never reimplemented);
 digit_splice  the RUNG-LEVEL DIGIT EDIT (``helix.splice`` — the DBW
      codec's digit->frequency map; the C_crit guard);
 protect    the COHERENCE MAINTENANCE (Law 195 — hold the carrier
      above C_crit; ``helix.protect`` restores a decohered
      carrier to the FULL CARRIER, digit 9);
 scale_cascade  the MOLECULAR rungs 1-2 -> the STRUCTURAL rung 3 ->
      the ORGAN rungs 5-6 — the SAME template at every scale
      (Law 184; the corpus's scale roles);
 template_restore the FULL DBW REGENERATION from the template (every rung
      reset to its atomic counterpart's digit; the Law-184
      self-similarity proof guards the reset).

Each mode carries: the INPUTS (the structure + the reading), the OP, the OUTPUT
(the healed digits + the delta), and the GUARD (the never-zero floor + the
C_crit wall). A mode whose result would leave the coherence <= C_crit (or
whose template is not a coherent reference) is REFUSED with a spoken reason —
never a silent edit (Law 171).

The diagnosis sources
---------------------
Every diagnosis channel resolves to its TARGETED RUNGS + its READING:

 icd10cm the 22 ICD-10-CM chapters (the code -> the chapter -> the rungs;
    ``icd10cm.py``'s DECLARED map; the reading is the rung lane)
 clinvar the ClinVar variants (the pathogenic / the benign; the CLNSIG
    ordinal score -> the ``clinvar`` coupling lane, rung 6)
 cohort the five dataset cohorts (the healthy_control / the brugada /
    the arrhythmia / the fracture / the viral; the calibration's
    dataset-driven baselines)
 viral  the viral genomes (the ``virus`` coupling lane, rung 6 — the
    immune response)
 unknown the unknown signature (the ``unknown`` scanner's field reading;
    the unmatched carrier is THE UNKNOWN, never invented)

The honesty: the reading is the DECLARED LiveEarModel / coupling reading (a
deterministic function of the wave-ear readback + the sourced tables, NOT a
physical sensor reading); the heal is the field's coherence restoration toward
C_target,; the floor is the phi-ground phi^-1
(Law 171), never zero. The verdict is [DECLARED].

The extension (never a reimplementation): every op imports the existing build
(``healing.restore`` / ``helix.splice`` / ``helix.protect`` /
``nanobots.mission.read_structures`` / ``nanobots.template.build_template`` /
``readouts._rung_lane`` / ``diagnoses.icd10cm`` / ``diagnoses.links`` /
``datasets.coupling``).
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.coupling import COUPLED_FLOOR, COUPLING, coupled_coherence
from phibed.datasets.features import clnsig_score
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.diagnoses.icd10cm import lookup
from phibed.diagnoses.links import gene_index
from phibed.diagnoses.readout import (
 CLINVAR_SAMPLE, _chapter_representatives, load_calibration)
from phibed.nanobots.mission import digit_clearing_crit, read_structures
from phibed.nanobots.registry import (
 COHERENCE_FLOOR, coherence_from_digit, digit_from_coherence)
from phibed.nanobots.template import build_template, self_similarity
from phibed.readouts import _rung_lane
from phibed.register.helix import protect as helix_protect
from phibed.register.helix import splice
from phibed.register.seed import N_RUNGS, atomic_rung_of

# HOOKUP (Piece 15, map row H24): the treatment lane's structure counts
# run from the created NanoAssemblyGraph (Board P-031, CREATED-RUN at
# its label) — the created tree's parent is placed first on PYTHONPATH,
# ahead of the working tree, so this import binds the created tree; the
# counts decided in this file (scale_cascade's per-scale n / n_refused
# and its whole n / n_refused, template_restore's n_rungs / n / n_changed,
# _aggregate's n / n_refused, run_treatment_mission's n_structures /
# n_targets / n_refused) are graph_count read-backs at their deciding
# sites. The lane's float quantities (the coherences, the heal deltas and
# their float sums, template_restore's mean carrier coherence incl. its
# len(rows) divisor) carry no quantity on NanoAssemblyGraph's integer
# surface and stand in this file's own forms at their labels (the
# restore(...) and coupled_coherence legs standing per map row H13);
# healing remains labelled [INDETERMINATE] wherever it stands. The carried int(...) values are pass-throughs of
# values decided in their own modules and stand at their labels.
import nanoassemblygraph

#: The never-zero floor of the treatment lane: the phi-ground phi^-1 (Law 171).
#: Every ground state is phi^-1, never zero; the treatment's coherence channel
#: is floored here (the build's computational clamp ``COHERENCE_FLOOR`` is
#: carried alongside, never conflated).
FLOOR = PHI_INV

#: The exact constants (asserted; the lane never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118
assert F_BASE == 528.0
assert FLOOR == PHI_INV and FLOOR > 0.0

#: The refusal codes (the sealed refusal receipts).
R2_TREATMENT_DECOHERENCE_BELOW_CRIT = \
 "R2_TREATMENT_DECOHERENCE_BELOW_CRIT_REFUSED"
R2_TREATMENT_PROTECT_DECOHERED = "R2_TREATMENT_PROTECT_DECOHERED_REFUSED"
R2_TREATMENT_TEMPLATE_NOT_SELF_SIMILAR = \
 "R2_TREATMENT_TEMPLATE_NOT_SELF_SIMILAR_REFUSED"
R2_TREATMENT_TEMPLATE_DECOHERED = "R2_TREATMENT_TEMPLATE_DECOHERED_REFUSED"
R2_TREATMENT_UNKNOWN_KEY = "R2_TREATMENT_UNKNOWN_KEY_REFUSED"
R2_TREATMENT_UNKNOWN_SOURCE = "R2_TREATMENT_UNKNOWN_SOURCE_REFUSED"
R2_TREATMENT_UNKNOWN_CODE = "R2_DIAGNOSIS_UNKNOWN_CODE_REFUSED"
R2_TREATMENT_UNKNOWN_COHORT = "R2_TREATMENT_UNKNOWN_COHORT_REFUSED"
R2_TREATMENT_NO_PERSON = "R2_TREATMENT_NO_PERSON_REFUSED"

#: The five treatment modes (the registry's keys, in the declared order).
TREATMENT_KEYS: tuple[str, ...] = (
 "decoherence_repair",
 "digit_splice",
 "protect",
 "scale_cascade",
 "template_restore",
)

#: The scale cascade (Law 184; the corpus's scale roles over the body rungs):
#: the molecular rungs 1-2 -> the structural rung 3 -> the organ rungs 5-6.
CASCADE_SCALES: dict[str, tuple[int, ...]] = {
 "molecular": (1, 2),
 "structural": (3,),
 "organ": (5, 6),
}
CASCADE_RUNGS: tuple[int, ...] = (1, 2, 3, 5, 6)

#: The five diagnosis sources.
DIAGNOSIS_SOURCES: tuple[str, ...] = (
 "icd10cm", "clinvar", "cohort", "viral", "unknown")

#: The dataset cohort -> the coupling rungs (the lane's declared feature ->
#: the rung; the healthy control spans the ECG + the bone control cohorts).
COHORT_RUNGS: dict[str, tuple[int, ...]] = {
 "healthy_control": (5, 3),
 "brugada": (5,),
 "arrhythmia": (5,),
 "fracture": (3,),
 "viral": (6,),
}

#: The ClinVar CLNSIG terms the lane resolves (the pathogenic / the benign).
CLINVAR_TERMS: tuple[str, ...] = ("Pathogenic", "Benign")

#: The treatment registry: the key -> the mode -> the rungs -> the guard.
TREATMENTS: dict[str, dict] = {
 "decoherence_repair": {
  "key": "decoherence_repair",
  "mode": "decoherence_repair",
  "rungs": tuple(range(N_RUNGS)),
  "scope": "targeted",
  "guard": "C_crit",
  "inputs": ("the structure (the rung + the DBW digit) + the reading "
     "(the structure's coherence)"),
  "op": ("healing.restore: C_echo = C + gamma*(C_target - C), gamma = "
    "0.0118, C_target = 0.95, the SESSION'S 3600 cycles"),
  "output": ("the healed digit (read off the restored coherence, 1-9, "
     "no zero) + the heal delta (C_restored - C_before)"),
  "law": ("Law 206 (the constructive progression, gamma = 0.0118) / "
    "Law 195 (life = coherence maintenance above C_crit)"),
  "description": ("the RE-COHERE: the field's gamma progression on the "
      "structure's coherence"),
 },
 "digit_splice": {
  "key": "digit_splice",
  "mode": "digit_splice",
  "rungs": tuple(range(N_RUNGS)),
  "scope": "targeted",
  "guard": "C_crit",
  "inputs": ("the structure (the rung + the field-carried reading) + "
     "the new DBW digit (default: the minimal digit clearing "
     "C_crit)"),
  "op": ("helix.splice: the rung-level digit edit (the DBW codec's "
    "digit->frequency map f = 528*phi^(d-1))"),
  "output": ("the spliced digit + the coherence after the splice + the "
     "delta (C_after - C_before)"),
  "law": ("the DBW codec's rung-level digit edit (DBW_BRIDGE.md §3) + "
    "the C_crit guard (a decohering splice is REFUSED, Law 171)"),
  "description": ("the RUNG-LEVEL DIGIT EDIT (guarded; a decohering "
      "edit is never applied)"),
 },
 "protect": {
  "key": "protect",
  "mode": "protect",
  "rungs": tuple(range(N_RUNGS)),
  "scope": "body",
  "guard": "C_crit",
  "inputs": ("the structure (the rung + the field-carried reading + "
     "the DBW digit)"),
  "op": ("helix.protect: a decohered carrier (coherence <= C_crit) is "
    "restored to the FULL CARRIER (digit 9 — the declared linear "
    "digit/9 channel, not the field-carried reading)"),
  "output": ("the protected digit (9 when restored, the original when "
     "already coherent) + the delta"),
  "law": "Law 195 (life = coherence maintenance; the DNA protection)",
  "description": ("the COHERENCE MAINTENANCE: hold the carrier above "
      "C_crit (Law 195)"),
 },
 "scale_cascade": {
  "key": "scale_cascade",
  "mode": "scale_cascade",
  "rungs": CASCADE_RUNGS,
  "scope": "cascade",
  "guard": "C_crit",
  "inputs": ("the structures over the cascade rungs (the molecular 1-2 / "
     "the structural 3 / the organ 5-6) + the treatment "
     "template (the mode applied at every scale)"),
  "op": ("the SAME treatment template applied at every scale (the "
    "molecular -> the structural -> the organ; Law 184)"),
  "output": ("the per-scale healed digits + the per-scale deltas + the "
     "flat healed digits"),
  "law": ("Law 184 (the self-similarity — the same template at every "
    "scale; phi^2 = phi + 1)"),
  "description": ("the SCALE CASCADE: the same template from the "
      "molecular rungs to the organ rungs (Law 184)"),
 },
 "template_restore": {
  "key": "template_restore",
  "mode": "template_restore",
  "rungs": "dbw",
  "scope": "dbw",
  "guard": "C_crit",
  "inputs": ("the person's DBW (the current digits) + the template (the "
     "person's DBW reference; the atomic digits)"),
  "op": ("the full DBW regeneration: every rung's digit is reset to its "
    "atomic counterpart's digit (the self-similar scaling, Law "
    "184; the self-similarity proof guards the reset)"),
  "output": ("the per-rung restored digit + the delta (C_restored - "
     "C_before) + the n changed"),
  "law": ("Law 184 (the self-similarity — the same digit at the atomic "
    "rung per the octave; the phi^9 scaling)"),
  "description": ("the FULL DBW REGENERATION from the template (the "
      "Law-184 self-similarity proof guards the reset)"),
 },
}


# ---------------------------------------------------------------------------
# The five treatment modes
# ---------------------------------------------------------------------------
def decoherence_repair(structure: dict, n_cycles: int = SESSION_CYCLES,
      gamma: float = GAMMA, c_target: float = C_TARGET,
      c_crit: float = C_CRIT) -> dict:
 """The RE-COHERE: ``healing.restore`` on the structure's coherence.

 The constructive progression ``C_echo = C + gamma*(C_target - C)`` run for
 the SESSION'S CYCLES (Law 206) -> the healed coherence + the heal delta;
 the healed digit is read off the healed coherence (1-9, no zero). The
 GUARD: a repair whose restored coherence is <= C_crit is REFUSED (the
 decoherence wall, Law 195); the floor is never zero (Law 171).
 """
 c0 = float(structure["coherence"])
 rec = restore(c0, n_cycles=n_cycles, gamma=gamma, c_target=c_target)
 c_restored = float(rec["c_restored"])
 base = {
  "treatment": "decoherence_repair",
  "rung": int(structure["rung"]),
  "role": structure.get("role"),
  "digit_before": int(structure["digit"]),
  "field_carried": float(structure["field_carried"]),
  "coherence_before": c0,
  "healed_digit": digit_from_coherence(c_restored),
  "c_restored": c_restored,
  "heal_delta": float(rec["heal_delta"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "c_crit": float(c_crit),
  "floor": FLOOR,
 }
 if c_restored <= float(c_crit):
  return {
   **base, "ok": False, "refused": True,
   "code": R2_TREATMENT_DECOHERENCE_BELOW_CRIT,
   "reason": (f"the decoherence-repair leaves the coherence at "
      f"{c_restored:.6f} <= C_crit = {c_crit} — the treatment "
      f"is REFUSED (the decoherence wall, Law 195)"),
   "law": ("Law 206 (the constructive progression) / Law 195 (life = "
     "coherence maintenance)"),
  }
 return {
  **base, "ok": True, "refused": False, "code": None,
  "reason": rec["verdict"],
  "law": ("Law 206 (the constructive progression) / Law 195 (life = "
    "coherence maintenance)"),
 }


def digit_splice(structure: dict, new_digit: int | None = None,
     c_crit: float = C_CRIT) -> dict:
 """The RUNG-LEVEL DIGIT EDIT (``helix.splice``), guarded.

 The digit is raised to ``new_digit`` (default: the minimal digit clearing
 C_crit). The GUARD is ``helix.splice``'s own wall: a splice whose
 coherence is <= C_crit is REFUSED (never a silent edit, Law 171).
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
 c_after = float(sp["coherence"])
 c_before = float(structure["coherence"])
 base = {
  "treatment": "digit_splice",
  "rung": int(structure["rung"]),
  "role": structure.get("role"),
  "digit_before": int(structure["digit"]),
  "field_carried": float(structure["field_carried"]),
  "healed_digit": int(sp["digit"]),
  "digit_after": int(sp["digit"]),
  "digit_frequency_hz": float(sp["digit_frequency_hz"]),
  "coherence_before": c_before,
  "coherence_after": c_after,
  "heal_delta": c_after - c_before,
  "c_crit": float(c_crit),
  "floor": FLOOR,
 }
 if sp["refused"]:
  return {
   **base, "ok": False, "refused": True,
   "code": sp["code"], "reason": sp["reason"],
   "law": ("the DBW codec's rung-level digit edit (DBW_BRIDGE.md §3) "
     "+ the C_crit guard"),
  }
 return {
  **base, "ok": True, "refused": False, "code": None,
  "reason": sp["reason"],
  "law": ("the DBW codec's rung-level digit edit (DBW_BRIDGE.md §3) + "
    "the C_crit guard"),
 }


def protect(structure: dict, c_crit: float = C_CRIT) -> dict:
 """The COHERENCE MAINTENANCE (Law 195): hold the carrier above C_crit.

 ``helix.protect`` restores a decohered carrier (coherence <= C_crit) to the
 full carrier DIGIT (9 — the maximal DBW digit; its coherence is the
 field-carried reading, not a claimed 1.0); a coherent carrier is carried
 unchanged. The GUARD: a reading whose full carrier digit is still <=
 C_crit is REFUSED (the maintenance cannot hold the carrier above the
 threshold).
 """
 gene = {
  "key": f"rung-{int(structure['rung'])}",
  "field_carried": float(structure["field_carried"]),
  "digit": int(structure["digit"]),
 }
 pr = helix_protect(gene)
 c_after = float(pr["coherence"])
 c_before = float(structure["coherence"])
 base = {
  "treatment": "protect",
  "rung": int(structure["rung"]),
  "role": structure.get("role"),
  "digit_before": int(structure["digit"]),
  "field_carried": float(structure["field_carried"]),
  "healed_digit": int(pr["digit"]),
  "protected": bool(pr["protected"]),
  "coherence_before": c_before,
  "coherence_after": c_after,
  "heal_delta": c_after - c_before,
  "c_crit": float(c_crit),
  "floor": FLOOR,
 }
 if c_after <= float(c_crit):
  return {
   **base, "ok": False, "refused": True,
   "code": R2_TREATMENT_PROTECT_DECOHERED,
   "reason": (f"the protect cannot hold the carrier above C_crit = "
      f"{c_crit}: even the full carrier DIGIT (9) reads "
      f"{c_after:.6f} <= C_crit — the maintenance is REFUSED "
      f"(Law 195)"),
   "law": "Law 195 (life = coherence maintenance)",
  }
 return {
  **base, "ok": True, "refused": False, "code": None,
  "reason": pr["reason"],
  "law": "Law 195 (life = coherence maintenance)",
 }


def scale_cascade(structures: list[dict], treatment_key: str = "decoherence_repair",
     **kwargs) -> dict:
 """The SCALE CASCADE (Law 184): the SAME template at every scale.

 The molecular rungs 1-2 -> the structural rung 3 -> the organ rungs 5-6:
 the ``treatment_key`` mode is applied to every structure at the cascade
 rungs, grouped by scale. The GUARD propagates: a scale whose template
 refuses carries the refusal (never a silent skip).
 """
 if treatment_key not in ("decoherence_repair", "digit_splice", "protect"):
  return {
   "treatment": "scale_cascade", "ok": False, "refused": True,
   "code": R2_TREATMENT_UNKNOWN_KEY,
   "reason": (f"the cascade template {treatment_key!r} is not a "
      f"per-structure mode — the cascade is REFUSED "
      f"(never a silent no-op, Law 171)"),
   "rows": [], "scales": {}, "healed_digits": [], "heal_delta": 0.0,
   "n": 0, "n_refused": 0, "rungs": list(CASCADE_RUNGS),
   "floor": FLOOR,
   "law": ("Law 184 (the self-similarity — the same template at "
     "every scale)"),
  }
 # the cascade is the DECLARED rung set (the molecular 1-2 / the structural
 # 3 / the organ 5-6) — selected by the RUNG, not by the body scale label
 # (the body ladder's structural scale also carries rung 4; the cascade's
 # declared structural rung is 3)
 by_scale: dict[str, list[dict]] = {k: [] for k in CASCADE_SCALES}
 for s in structures:
  for scale, rungs in CASCADE_SCALES.items():
   if int(s["rung"]) in rungs:
    by_scale[scale].append(s)
    break
 scales: dict[str, dict] = {}
 flat: list[int] = []
 total_delta = 0.0
 n_refused = 0
 for scale, rungs in CASCADE_SCALES.items():
  rows = [apply_treatment(treatment_key, s, **kwargs)
    for s in by_scale[scale]]
  healed = [int(r["healed_digit"]) for r in rows]
  delta = sum(float(r["heal_delta"]) for r in rows)
  n_ref = nanoassemblygraph.graph_count(
   [1 for r in rows if r["refused"]])
  scales[scale] = {
   "scale": scale,
   "rungs": [int(s["rung"]) for s in by_scale[scale]],
   "declared_rungs": list(rungs),
   "results": rows,
   "healed_digits": healed,
   "heal_delta": delta,
   "n": nanoassemblygraph.graph_count(rows),
   "n_refused": n_ref,
   "floor": FLOOR,
  }
  flat.extend(healed)
  total_delta += delta
  n_refused += n_ref
 return {
  "treatment": "scale_cascade",
  "ok": n_refused == 0,
  "refused": n_refused > 0,
  "code": next((r["code"] for scale in scales.values()
      for r in scale["results"] if r["refused"]), None),
  "reason": (f"the cascade applied the {treatment_key!r} template at the "
     f"molecular/structural/organ scales "
     f"({n_refused} refusal(s), Law 184)"),
  "template": treatment_key,
  "rows": [r for scale in scales.values() for r in scale["results"]],
  "scales": scales,
  "healed_digits": flat,
  "heal_delta": total_delta,
  "n": nanoassemblygraph.graph_count(flat),
  "n_refused": nanoassemblygraph.graph_count(
   [1 for scale in scales.values()
    for r in scale["results"] if r["refused"]]),
  "rungs": list(CASCADE_RUNGS),
  "floor": FLOOR,
  "law": ("Law 184 (the self-similarity — the same template at every "
    "scale; phi^2 = phi + 1)"),
 }


def template_restore(person: dict, template: dict,
      c_crit: float = C_CRIT) -> dict:
 """The FULL DBW REGENERATION from the template.

 Every rung's digit is reset to its atomic counterpart's digit (the
 self-similar scaling; Law 184). The GUARD: the template must pass the
 Law-184 self-similarity proof (a tampered template is REFUSED — never a bad
 reset) and its MEAN carrier coherence must be > C_crit (a decohered
 template is not a coherent reference).
 """
 ss = self_similarity(template)
 if not ss["ok"]:
  return {
   "treatment": "template_restore", "ok": False, "refused": True,
   "code": R2_TREATMENT_TEMPLATE_NOT_SELF_SIMILAR,
   "reason": (f"the template fails the Law-184 self-similarity proof "
      f"({ss['n_violations']} violation(s)) — the DBW "
      f"regeneration is REFUSED (never a bad reset, Law 171)"),
   "rows": [], "healed_digits": [], "heal_delta": 0.0, "n": 0,
   "n_refused": 0, "n_changed": 0, "template_self_similar": False,
   "mean_coherence_after": FLOOR, "c_crit": float(c_crit),
   "floor": FLOOR,
   "law": ("Law 184 (the self-similarity — the same digit at the "
     "atomic rung per the octave; the phi^9 scaling)"),
  }
 atomic = [int(d) for d in template["atomic_digits"]]
 rows: list[dict] = []
 for r in person["dbw"]:
  n = int(r["rung"])
  expected = int(atomic[atomic_rung_of(n)])
  c_before = float(r["coherence"])
  c_after = coherence_from_digit(expected)
  rows.append({
   "rung": n,
   "octave": int(r["octave"]),
   "digit_before": int(r["digit"]),
   "healed_digit": expected,
   "coherence_before": c_before,
   "coherence_after": c_after,
   "heal_delta": c_after - c_before,
   "floor": FLOOR,
  })
 mean_after = (sum(r["coherence_after"] for r in rows) / len(rows)
     if rows else FLOOR)
 base = {
  "treatment": "template_restore",
  "n_rungs": nanoassemblygraph.graph_count(rows),
  "rows": rows,
  "healed_digits": [int(r["healed_digit"]) for r in rows],
  "heal_delta": sum(float(r["heal_delta"]) for r in rows),
  "n_changed": nanoassemblygraph.graph_count(
   [1 for r in rows
    if r["healed_digit"] != r["digit_before"]]),
  "n": nanoassemblygraph.graph_count(rows),
  "n_refused": 0,
  "template_self_similar": True,
  "template_violations": ss["n_violations"],
  "mean_coherence_after": mean_after,
  "c_crit": float(c_crit),
  "floor": FLOOR,
 }
 if mean_after <= float(c_crit):
  return {
   **base, "ok": False, "refused": True,
   "code": R2_TREATMENT_TEMPLATE_DECOHERED,
   "reason": (f"the template's mean carrier coherence "
      f"{mean_after:.6f} <= C_crit = {c_crit} — the template "
      f"is not a coherent reference; the DBW regeneration is "
      f"REFUSED (Law 195)"),
   "law": ("Law 184 (the self-similarity) / Law 195 (life = "
     "coherence maintenance)"),
  }
 return {
  **base, "ok": True, "refused": False, "code": None,
  "reason": (f"the full DBW is regenerated from the template: every "
     f"rung reset to its atomic counterpart's digit "
     f"({base['n_changed']} changed, Law 184)"),
  "law": ("Law 184 (the self-similarity — the same digit at the atomic "
    "rung per the octave; the phi^9 scaling)"),
 }


def apply_treatment(key: str, structure: dict, **kwargs) -> dict:
 """Dispatch one per-structure treatment mode by key (the registry's op)."""
 if key == "decoherence_repair":
  return decoherence_repair(structure, **kwargs)
 if key == "digit_splice":
  return digit_splice(structure, **kwargs)
 if key == "protect":
  return protect(structure, **kwargs)
 return {
  "treatment": key, "ok": False, "refused": True,
  "code": R2_TREATMENT_UNKNOWN_KEY,
  "reason": (f"the treatment key {key!r} is not in the registry "
     f"({list(TREATMENTS)}) — the treatment is REFUSED (never a "
     f"silent no-op, Law 171)"),
  "floor": FLOOR,
 }


# ---------------------------------------------------------------------------
# The diagnosis sources
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, source: str, key) -> dict:
 """A sealed diagnosis refusal (absent is spoken, Law 171)."""
 return {
  "ok": False, "refused": True, "code": code, "reason": reason,
  "source": source, "key": key, "label": None, "rungs": [],
  "targets": [], "reading": FLOOR, "reading_source": None,
  "floor": FLOOR,
 }


def _targets_for(rungs: list[int], field=None,
     reading_source: str | None = None) -> list[dict]:
 """The targeted structures' descriptors (the rung + the role + the reading).

 ``field`` is the diagnosis's LIVE reading at the rung: a per-rung mapping
 (the ICD-10-CM chapter's own lane per rung), a scalar (the ClinVar / the
 cohort / the viral / the unknown lane's reading, applied to every targeted
 rung), or ``None`` (the rung lane). The target's ``field_carried`` is the
 diagnosis's reading — the field's state at the diagnosis's rung.
 """
 out: list[dict] = []
 for r in rungs:
  lane = _rung_lane(int(r))
  if isinstance(field, dict):
   carried = float(field[int(r)])
  elif field is not None:
   carried = float(field)
  else:
   carried = float(lane["coherence"])
  out.append({
   "rung": int(r),
   "role": lane["role"],
   "field_carried": carried,
   "rung_hz": float(lane["rung_hz"]),
   "depth": float(lane["depth"]),
   "reading_source": (reading_source or
        "phibed/readouts.py::_rung_lane (the "
        "LiveEarModel LIVE reading)"),
  })
 return out


def _cohort_reading(cat: str, calibration: dict | None) -> tuple[float, str]:
 """The cohort's dataset-driven baseline (the calibration); the coupled
 floor when the calibration is absent (absent is spoken, Law 171)."""
 cal = calibration if calibration is not None else load_calibration()
 if cal and cat in cal.get("categories", {}):
  return float(cal["categories"][cat]["baseline_mean"]), \
   f"dataset_cohort:{cat}"
 return float(COUPLED_FLOOR), "coupled_floor"


def resolve_diagnosis(source: str, key=None,
      calibration: dict | None = None) -> dict:
 """Resolve a diagnosis source -> its targeted rungs + its reading.

 Every source resolves to ``rungs`` (the targeted body rungs) + ``reading``
 (the field's LIVE reading at those rungs) + ``targets`` (the per-rung
 descriptors). An unknown source / code / cohort is REFUSED (absent is
 spoken, Law 171).
 """
 source = str(source)
 if source == "icd10cm":
  row = lookup(key)
  if row is None:
   return _refusal(
    R2_TREATMENT_UNKNOWN_CODE,
    (f"the code {key!r} is not in the ICD-10-CM register — the "
    f"diagnosis is DROPPED (never an invented diagnosis, Law 171)"),
    source, key)
  rungs = [int(r) for r in row["rungs"]]
  fields = {r: float(_rung_lane(r)["coherence"]) for r in rungs}
  reading = sum(fields.values()) / len(fields)
  return {
   "ok": True, "refused": False, "code": None, "reason": None,
   "source": source, "key": row["code"], "label": (
    f"{row['code']} {row['description']} "
    f"(ch{row['chapter']} {row['system']})"),
   "chapter": row["chapter"], "chapter_title": row["chapter_title"],
   "system": row["system"], "rung_role": row["rung_role"],
   "rungs": rungs, "targets": _targets_for(
    rungs, fields,
    "phibed/readouts.py::_rung_lane (the chapter's rungs' lanes; "
    "the LiveEarModel LIVE reading)"),
   "reading": reading,
   "reading_source": ("phibed/readouts.py::_rung_lane (the mean of "
        "the chapter's rungs' lanes; the LiveEarModel "
        "LIVE reading)"),
   "floor": FLOOR,
   "law": ("the ICD-10-CM chapter -> the physiological system -> the "
     "rung map (DECLARED; icd10cm.py)"),
  }
 if source == "clinvar":
  term = str(key) if key is not None else CLINVAR_TERMS[0]
  score = float(clnsig_score(term))
  reading = float(coupled_coherence(
   "clinvar", {"pathogenicity_score": score}))
  rungs = [int(COUPLING["clinvar"].rung)]
  for rows in gene_index().values():
   for e in rows:
    r = int(e["rung"])
    if 0 <= r < N_RUNGS and r not in rungs:
     rungs.append(r)
  rungs = sorted(rungs)
  return {
   "ok": True, "refused": False, "code": None, "reason": None,
   "source": source, "key": term,
   "label": f"the ClinVar {term} variant (the immune response)",
   "clnsig": term, "pathogenicity_score": score,
   "rungs": rungs, "targets": _targets_for(
    rungs, reading,
    "datasets/coupling.py's clinvar lane (rung 6 — the immune "
    "response; the DECLARED saturating map)"),
   "reading": reading,
   "reading_source": ("datasets/coupling.py's clinvar lane "
        "(rung 6 — the immune response; the DECLARED "
        "saturating map)"),
   "floor": FLOOR,
   "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
     "saturating coupling); the ClinVar CLNSIG ordinal map "
     "(features.py)"),
  }
 if source == "cohort":
  cat = str(key) if key is not None else "arrhythmia"
  if cat not in COHORT_RUNGS:
   return _refusal(
    R2_TREATMENT_UNKNOWN_COHORT,
    (f"the cohort {cat!r} is not in the calibration categories "
    f"({sorted(COHORT_RUNGS)}) — the diagnosis is DROPPED "
    f"(absent is spoken, Law 171)"),
    source, key)
  reading, reading_source = _cohort_reading(cat, calibration)
  rungs = list(COHORT_RUNGS[cat])
  return {
   "ok": True, "refused": False, "code": None, "reason": None,
   "source": source, "key": cat,
   "label": f"the {cat} dataset cohort",
   "rungs": rungs, "targets": _targets_for(rungs, reading,
             reading_source),
   "reading": reading, "reading_source": reading_source,
   "floor": FLOOR,
   "law": ("the dataset cohort -> the coupling lane's rung "
     "(datasets/coupling.py); the dataset-driven baseline "
     "(datasets/calibrate.py)"),
  }
 if source == "viral":
  reading, reading_source = _cohort_reading("viral", calibration)
  rungs = [int(COUPLING["virus"].rung)]
  return {
   "ok": True, "refused": False, "code": None, "reason": None,
   "source": source, "key": "viral_genomes",
   "label": "the viral genomes (the immune response, rung 6)",
   "rungs": rungs, "targets": _targets_for(rungs, reading,
             reading_source),
   "reading": reading, "reading_source": reading_source,
   "floor": FLOOR,
   "law": ("the virus coupling lane (rung 6 — the immune response; "
     "datasets/coupling.py); the dataset-driven baseline "
     "(datasets/calibrate.py)"),
  }
 if source == "unknown":
  from phibed.unknown.scanner import field_reading, scan
  try:
   carriers = None if key is None else [float(key)]
  except (TypeError, ValueError):
   return _refusal(
    R2_TREATMENT_UNKNOWN_SOURCE,
    (f"the unknown carrier {key!r} is not a number (Hz) — the "
    f"diagnosis is DROPPED (absent is spoken, Law 171)"),
    source, key)
  reading = field_reading(carriers=carriers)
  sig = scan(reading)["signature"]
  rungs = sorted({int(r) for r in sig["rungs"] if 0 <= int(r) < N_RUNGS})
  if not rungs:
   rungs = [0]
  return {
   "ok": True, "refused": False, "code": None, "reason": None,
   "source": source,
   "key": "the field reading" if key is None else f"{float(key):g} Hz",
   "label": ("the unknown signature (the field reading)"
      if key is None else
      f"the unknown signature at {float(key):g} Hz"),
   "rungs": rungs, "targets": _targets_for(
    rungs, float(sig["coherence"]),
    "phibed/unknown/scanner.py (the field reading — the "
    "LiveEarModel LIVE reading)"),
   "reading": float(sig["coherence"]),
   "reading_source": ("phibed/unknown/scanner.py (the field reading "
        "— the LiveEarModel LIVE reading)"),
   "signature_verdict": sig.get("verdict"),
   "floor": FLOOR,
   "law": ("Law 184 (the self-similarity — the unknown's signature "
     "is the same shape at every scale) / Law 190 (recognition "
     "= coherence matching) / Law 171 (absent is spoken)"),
  }
 return _refusal(
  R2_TREATMENT_UNKNOWN_SOURCE,
  (f"the diagnosis source {source!r} is not in the registry "
  f"({list(DIAGNOSIS_SOURCES)}) — the diagnosis is DROPPED (absent is "
  f"spoken, Law 171)"),
  source, key)


def diagnosis_set(calibration: dict | None = None) -> list[dict]:
 """The full diagnosis set: the 22 ICD-10-CM chapter representatives + the
 ClinVar pathogenic/benign + the five dataset cohorts + the viral lane +
 the unknown signature (31 diagnoses)."""
 out: list[dict] = []
 for code in _chapter_representatives():
  out.append(resolve_diagnosis("icd10cm", code,
          calibration=calibration))
 for term in CLINVAR_TERMS:
  out.append(resolve_diagnosis("clinvar", term,
          calibration=calibration))
 for cat in COHORT_RUNGS:
  out.append(resolve_diagnosis("cohort", cat, calibration=calibration))
 out.append(resolve_diagnosis("viral", calibration=calibration))
 out.append(resolve_diagnosis("unknown", calibration=calibration))
 return out


# ---------------------------------------------------------------------------
# The diagnosis-driven mission
# ---------------------------------------------------------------------------
def _aggregate(key: str, rows: list[dict], law: str) -> dict:
 """The per-treatment aggregate over its rows (the mission's reading)."""
 healed = [int(r["healed_digit"]) for r in rows]
 delta = sum(float(r["heal_delta"]) for r in rows)
 n_refused = nanoassemblygraph.graph_count(
  [1 for r in rows if r["refused"]])
 return {
  "treatment": key,
  "ok": n_refused == 0,
  "refused": n_refused > 0,
  "code": next((r["code"] for r in rows if r["refused"]), None),
  "n": nanoassemblygraph.graph_count(rows),
  "n_refused": n_refused,
  "healed_digits": healed,
  "heal_delta": delta,
  "rows": rows,
  "floor": FLOOR,
  "law": law,
 }


def run_treatment_mission(person: dict, diagnosis: dict,
       treatments: tuple[str, ...] = TREATMENT_KEYS,
       n_cycles: int = SESSION_CYCLES, gamma: float = GAMMA,
       c_target: float = C_TARGET, c_crit: float = C_CRIT,
       cascade_treatment: str = "decoherence_repair") -> dict:
 """The DIAGNOSIS-DRIVEN mission: a diagnosis -> the targeted structures ->
 the five treatment modes.

 ``decoherence_repair`` / ``digit_splice`` act on the diagnosis's TARGETED
 structures; ``protect`` maintains the whole body (Law 195);
 ``scale_cascade`` applies the cascade template at the molecular ->
 structural -> organ rungs (Law 184); ``template_restore`` regenerates the
 full DBW from the template. A person with no DBW (or a refused diagnosis)
 is DROPPED — never an invented mission (Law 171).
 """
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": R2_TREATMENT_NO_PERSON,
   "refusal_reason": (
    "the person's DBW is absent — the treatment mission is DROPPED "
    "(never an invented person, Law 171)"),
  }
 if diagnosis.get("refused"):
  return {
   "refused": True,
   "refusal_code": diagnosis.get("code"),
   "refusal_reason": diagnosis.get("reason"),
  }
 structures = read_structures(person)
 by_rung = {int(s["rung"]): s for s in structures}
 # the TARGETED structures: the person's DBW digit at the diagnosis's rung,
 # read by the DIAGNOSIS's reading (the field's state at that rung)
 targets: list[dict] = []
 for t in diagnosis["targets"]:
  r = int(t["rung"])
  if r not in by_rung:
   continue
  base = by_rung[r]
  field = float(t["field_carried"])
  targets.append({
   **base,
   "field_carried": field,
   "coherence": max(field * float(base["carrier"]), COHERENCE_FLOOR),
   "read_source": t["reading_source"],
  })
 template = build_template(person)

 results: dict[str, dict] = {}
 for key in treatments:
  spec = TREATMENTS[key]
  if key in ("decoherence_repair", "digit_splice"):
   rows = [apply_treatment(key, s, n_cycles=n_cycles, gamma=gamma,
         c_target=c_target, c_crit=c_crit)
     if key == "decoherence_repair" else
     apply_treatment(key, s, c_crit=c_crit)
     for s in targets]
   results[key] = _aggregate(key, rows, spec["law"])
  elif key == "protect":
   rows = [protect(s, c_crit=c_crit) for s in structures]
   results[key] = _aggregate(key, rows, spec["law"])
  elif key == "scale_cascade":
   results[key] = scale_cascade(
    structures, treatment_key=cascade_treatment,
    n_cycles=n_cycles, gamma=gamma, c_target=c_target,
    c_crit=c_crit)
  elif key == "template_restore":
   results[key] = template_restore(person, template, c_crit=c_crit)
  else:
   results[key] = {
    "treatment": key, "ok": False, "refused": True,
    "code": R2_TREATMENT_UNKNOWN_KEY, "n": 0, "n_refused": 0,
    "healed_digits": [], "heal_delta": 0.0, "rows": [],
    "floor": FLOOR, "law": spec["law"],
   }

 return {
  "id": "nanobot-treatment-mission",
  "person_id": person["person_id"],
  "refused": False,
  "refusal_code": None,
  "diagnosis": {
   "source": diagnosis["source"],
   "key": diagnosis["key"],
   "label": diagnosis["label"],
   "rungs": list(diagnosis["rungs"]),
   "reading": float(diagnosis["reading"]),
   "reading_source": diagnosis["reading_source"],
   "floor": FLOOR,
  },
  "n_structures": nanoassemblygraph.graph_count(structures),
  "n_targets": nanoassemblygraph.graph_count(targets),
  "treatments": results,
  "n_refused": nanoassemblygraph.graph_count(
   [1 for r in results.values() if r["refused"]]),
  "floor": FLOOR,
  "constants": {
   "PHI": PHI, "C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles),
   "FLOOR": FLOOR,
  },
  "verdict": "[DECLARED]",
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression) / Law 184 (the self-similarity) / "
    "Law 171 (the never-zero floor)"),
  "declaration": declaration(),
 }


def declaration() -> str:
 """The honesty: the five modes + the five sources + the floor + the
 no-cure line."""
 return (
  "the treatment lane is the quantized nanobot's five modes over the "
  "person's DBW structures, driven by every diagnosis source; "
  "the decoherence_repair is the field's DECLARED coherence-restoration "
  "program (healing.restore: C_echo = C + gamma*(C_target - C), gamma = "
  "0.0118, C_target = 0.95, the SESSION'S 3600 cycles; Law 206); "
  "the digit_splice is the rung-level digit edit (helix.splice — the DBW "
  "codec's digit->frequency map f = 528*phi^(d-1)) with the C_crit guard "
  "(a decohering splice is REFUSED); "
  "the protect is the coherence maintenance (helix.protect — a decohered "
  "carrier is restored to the FULL CARRIER digit 9; Law 195); "
  "the scale_cascade applies the SAME template at the molecular rungs "
  "1-2 -> the structural rung 3 -> the organ rungs 5-6 (Law 184); "
  "the template_restore regenerates the full DBW from the template's "
  "atomic digits (the Law-184 self-similarity proof guards the reset); "
  "every mode's GUARD is the never-zero floor + the C_crit wall (a "
  "result <= C_crit is REFUSED, never a silent edit); "
  "the diagnosis sources are the 22 ICD-10-CM chapters (the DECLARED "
  "chapter -> system -> rung map), the ClinVar pathogenic/benign (the "
  "CLNSIG ordinal score -> the clinvar coupling lane, rung 6), the five "
  "dataset cohorts (the dataset-driven calibration baselines), the viral "
  "genomes (the virus coupling lane, rung 6), and the unknown signature "
  "(the unknown scanner's field reading — the unmatched carrier is THE "
  "UNKNOWN, never invented); "
  "the reading is the DECLARED LiveEarModel / coupling reading (a "
  "deterministic function of the wave-ear readback + the sourced tables, "
  "); "
  f"the floor is the phi-ground phi^-1 = {FLOOR:.15g} (Law 171), never "
  "zero; the verdict is [DECLARED] — the heal is the field's coherence "
  "restoration toward C_target, "
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.seed import LiveEarModel, build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 dx = resolve_diagnosis("icd10cm", "I00")
 m = run_treatment_mission(out["person"], dx)
 print(f"treatment mission: {m['n_targets']} targets, "
   f"{m['n_refused']} refused")
 for key, res in m["treatments"].items():
  print(f" {key:<20} n={res['n']:<3} refused={res['n_refused']:<3} "
    f"delta={res['heal_delta']:+.6f} digits={res['healed_digits']}")
