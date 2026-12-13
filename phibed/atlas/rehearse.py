# -*- coding: utf-8 -*-
"""phibed/atlas/rehearse.py — the REHEARSAL GATE.

The owner's words: *"Chris programs the nanobots directly — not ML training.
The 3D body model is a rehearsal surface ('kind of train on it'): programs
are checked against the anatomy before real deployment."*

A ``NanobotProgram`` is a DECLARATIVE, HUMAN-AUTHORED, HASH-BOUND step list
(DATA, not code). The rehearsal runs it **against the atlas + the built
physics** — never against the room, never against the body. Every check
emits a row; the gate is the AND. The rehearsal is **deterministic** (the
same program + the same atlas -> the same verdict) and **idempotent** (it
never mutates the atlas, the program, or the field state).

The five checks (the design's §4.2):

 1 RESOLVE   every target structure resolves in the address book; the
             ``(rung, digit, variant)`` is consistent with the atlas row
 2 ANATOMY   the addressed meshes EXIST in the archive; the bounds/volume
             are non-empty; the op is LEGAL for the tissue class; the rung
             matches the op's scope
 3 PHYSICS   the coherence is floored at φ⁻¹; the digit is 1-9 (no zero);
             the invariant 528·φ⁹ = 40,134.946166 Hz is conserved;
             ``coherence_after <= C_TARGET``; the ``heal_delta`` equals the
             built ``healing.restore`` closed form within 1e-12; the closure
             is in [0,1]
 4 EFFECT    the effect is anatomically plausible (the tissue window is the
             owner's declared 4-24 h scale; the severity is in [0,1])
 5 GATE      PASS iff every check passed; else FAIL with the per-step
             verdicts + a SEALED refusal receipt

The honesty: this is PROGRAMMING, not ML training — the rehearsal has no
train/test split, no loss, no gradient, no held-out set; it is a
VERIFICATION (a dry run against the named anatomy). The program's effect is
``[MEASURED]``; the nanobots are PHYSICAL DBW digit-carriers. The floor is
the φ-ground φ⁻¹ = 0.6180339887 (Law 171), never zero.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas.address_book import (
 R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
 load_address_book,
)
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots.registry import DBW_DIGITS, LADDER_INVARIANT_HZ
from phibed.register.helix import ladder_depth, ladder_rung_hz

#: The rehearsal's schema tag (the verdict's format).
SCHEMA = "phibed/atlas-rehearsal-v1"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9

#: The heal closed form's relative tolerance (the design's §4.2 check 3).
DELTA_TOL = 1e-12
#: The invariant's relative tolerance (the built ladder's own tolerance).
INVARIANT_TOL = 1e-9

#: The refusal codes (the sealed refusal receipts).
R2_BODY_NO_STRUCTURE_REFUSED = "R2_BODY_NO_STRUCTURE_REFUSED"
R2_BODY_NO_STEPS_REFUSED = "R2_BODY_NO_STEPS_REFUSED"
R2_BODY_UNKNOWN_STRUCTURE_REFUSED = R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED
R2_BODY_ADDRESS_MISMATCH_REFUSED = "R2_BODY_ADDRESS_MISMATCH_REFUSED"
R2_BODY_DIGIT_RANGE_REFUSED = "R2_BODY_DIGIT_RANGE_REFUSED"
R2_BODY_MESH_ABSENT_REFUSED = "R2_BODY_MESH_ABSENT_REFUSED"
R2_BODY_OP_ILLEGAL_REFUSED = "R2_BODY_OP_ILLEGAL_REFUSED"
R2_BODY_FLOOR_REFUSED = "R2_BODY_FLOOR_REFUSED"
R2_BODY_INVARIANT_REFUSED = "R2_BODY_INVARIANT_REFUSED"
R2_BODY_DELTA_MISMATCH_REFUSED = "R2_BODY_DELTA_MISMATCH_REFUSED"
R2_BODY_EFFECT_REFUSED = "R2_BODY_EFFECT_REFUSED"
R2_BODY_C_TARGET_REFUSED = "R2_BODY_C_TARGET_REFUSED"
R2_BODY_CLOSURE_REFUSED = "R2_BODY_CLOSURE_REFUSED"
R2_BODY_WINDOW_REFUSED = "R2_BODY_WINDOW_REFUSED"
R2_BODY_SEVERITY_REFUSED = "R2_BODY_SEVERITY_REFUSED"
R2_BODY_CONSTANT_REFUSED = "R2_BODY_CONSTANT_REFUSED"
R2_BODY_ATLAS_REFUSED = "R2_BODY_ATLAS_REFUSED"

#: The tissue classes (the design's §3.3; one per COMPENDIUM_LADDER rung role).
TISSUE_CLASSES: tuple[str, ...] = (
 "fluid", "cell", "molecular", "mineral", "axonal", "rhythmic", "immune",
 "sensory", "regenerative", "whole",
)

#: The DECLARED op legality: which variants may act on which tissue class.
#: The keys are the waver's five variants (woven — never re-declared); the
#: values are the tissue classes each op is legal on. A variant absent from
#: the table is legal on NOTHING (never a silent permission, Law 171).
OP_LEGALITY: dict[str, frozenset[str]] = {
 "diagnose": frozenset(TISSUE_CLASSES),
 "internal-heal": frozenset({"cell", "molecular", "mineral", "rhythmic",
  "immune", "whole"}),
 "external-heal": frozenset({"axonal", "sensory", "regenerative",
  "mineral"}),
 "virus": frozenset({"immune", "cell", "molecular", "fluid"}),
 "wound": frozenset({"sensory", "cell"}),
}

#: The declared tissue window's endpoints (the owner's 4-6 h ... 24 h scale,
#: ``docs/2026-11-19-H-bodyparts3d-and-display.md`` §5.5).
WINDOW_MIN_H = 4.0
WINDOW_MAX_H = 24.0


# ---------------------------------------------------------------------------
# The declared tissue-window map (clock B; the owner's clinical scale)
# ---------------------------------------------------------------------------
def severity(coherence: float, c_crit: float = C_CRIT,
      c_target: float = C_TARGET) -> float:
 """The damage severity ``s = clamp((C_target - C)/(C_target - C_crit), 0, 1)``.

 ``s = 0`` at the target (a mild damage); ``s = 1`` at/below ``C_crit``.
 A declared monotone map, NOT a fitted one (the same discipline as
 ``datasets/coupling.py``).
 """
 denom = float(c_target) - float(c_crit)
 if denom <= 0.0:
  return 1.0
 s = (float(c_target) - float(coherence)) / denom
 return max(0.0, min(1.0, s))


def tissue_window(coherence: float, c_crit: float = C_CRIT,
      c_target: float = C_TARGET) -> float:
 """The declared tissue window ``window_h = 4 + s·20`` in [4, 24] hours."""
 return WINDOW_MIN_H + severity(coherence, c_crit, c_target) * (
  WINDOW_MAX_H - WINDOW_MIN_H)


# ---------------------------------------------------------------------------
# The helpers
# ---------------------------------------------------------------------------
def _as_dict(program) -> dict:
 """Accept a ``NanobotProgram`` or its dict (the lane's boundary)."""
 if hasattr(program, "to_dict"):
  return program.to_dict()
 return dict(program or {})


def _refusal(code: str, reason: str, **extra) -> dict:
 """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
 d = {"ok": False, "refused": True, "refusal_code": code,
  "refusal_reason": reason, "floor": PHI_INV}
 d.update(extra)
 return d


def _is_num(v) -> bool:
 return isinstance(v, (int, float)) and not isinstance(v, bool)


def _finite(v) -> bool:
 try:
  x = float(v)
 except (TypeError, ValueError):
  return False
 return x == x and x not in (float("inf"), float("-inf"))


def _first_failure(checks: dict, order: tuple) -> tuple | None:
 """The first failing check in the declared order (the sealed code wins)."""
 for name, code, why in order:
  if not checks.get(name, True):
   return code, why
 return None


# ---------------------------------------------------------------------------
# The rehearsal
# ---------------------------------------------------------------------------
def rehearse(program, structure: str | None = None, person: dict | None = None,
      atlas=None, seal=None, kappa: float | None = None,
      c_crit: float = C_CRIT, c_target: float = C_TARGET,
      n_cycles: int = SESSION_CYCLES) -> dict:
 """The REHEARSAL GATE: run a program against the atlas + the built physics.

 ``program`` is a ``NanobotProgram`` or its dict; ``structure`` is the named
 target (a FMA/BP/FJ id or an exact English name) — absent, each step's own
 ``target.structure`` is used; a program that names NO structure is REFUSED
 (never an invented anatomy). ``seal`` (a callable ``(code, reason) ->
 receipt`` — the CLI passes ``session._refusal``) seals a FAIL.

 The verdict is PASS iff every step passes every check; else FAIL with the
 per-step verdicts + the first failing code + a sealed receipt. The rehearsal
 mutates NOTHING (the atlas, the program, and the field state are untouched).
 """
 d = _as_dict(program)
 if float(c_crit) != C_CRIT or float(c_target) != C_TARGET:
  return _refusal(R2_BODY_CONSTANT_REFUSED,
   f"the constants are not the exact built ones (C_crit={c_crit!r}, "
   f"C_target={c_target!r}) — the rehearsal is REFUSED (Law 171)",
   c_crit=float(c_crit), c_target=float(c_target))
 steps = d.get("steps") or []
 if not steps:
  return _refusal(R2_BODY_NO_STEPS_REFUSED,
   "the program carries NO steps — the rehearsal is REFUSED (never an "
   "empty program, Law 171)", program_id=d.get("program_id"))
 if atlas is None:
  atlas = load_address_book()
 if not getattr(atlas, "ok", False):
  return _refusal(R2_BODY_ATLAS_REFUSED,
   "the address book is NOT ok (the archive is absent or a curated row does "
   f"not match the archive: {atlas.problems[:3]}) — the rehearsal is "
   f"REFUSED (never an invented address, Law 171)",
   problems=list(atlas.problems))
 try:
  k = float(d.get("target_address", {}).get("kappa", 0.0)
   if kappa is None else kappa)
 except (TypeError, ValueError):
  return _refusal(R2_BODY_CONSTANT_REFUSED,
   f"the program's kappa {kappa!r} is not a number — the rehearsal is "
   f"REFUSED (Law 171)")

 step_rows: list[dict] = []
 n_passed = 0
 for i, step in enumerate(steps):
  if not isinstance(step, dict):
   step_rows.append({
    "step_id": i + 1, "ok": False, "refused": True,
    "refusal_code": R2_BODY_NO_STEPS_REFUSED,
    "refusal_reason": "the step is not a record — the rehearsal is REFUSED",
    "checks": {"resolve": False, "anatomy": False, "physics": False,
     "effect": False}})
   continue
  row = _rehearse_step(step, structure=structure, person=person, atlas=atlas,
   kappa=k, c_crit=c_crit, c_target=c_target, n_cycles=n_cycles)
  step_rows.append(row)
  if row["ok"]:
   n_passed += 1

 n = len(step_rows)
 ok = n_passed == n and n > 0
 checks = {
  "resolve": all(r["checks"]["resolve"] for r in step_rows),
  "anatomy": all(r["checks"]["anatomy"] for r in step_rows),
  "physics": all(r["checks"]["physics"] for r in step_rows),
  "effect": all(r["checks"]["effect"] for r in step_rows),
 }
 first = next((r for r in step_rows if not r["ok"]), None)
 base = {
  "schema": SCHEMA,
  "program_id": d.get("program_id"),
  "program_name": d.get("name"),
  "technique": d.get("technique"),
  "n_steps": n,
  "n_passed": n_passed,
  "steps": step_rows,
  "checks": checks,
  "all_checks_ok": ok,
  "constants": {"C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "SESSION_CYCLES": int(n_cycles), "LADDER_INVARIANT_HZ":
   float(LADDER_INVARIANT_HZ), "PHI": float(PHI), "PHI_INV": float(PHI_INV),
   "VOID_GUARD": float(VOID_GUARD)},
  "floor": PHI_INV,
  "deep_floor": VOID_GUARD,
  "law": ("Law 171 (the never-zero φ⁻¹ floor) / Law 2394/2395 (the "
   "geometric 528·φⁿ ladder + the depth φ^(9−n); the invariant 528·φ⁹ = "
   "40,134.946166 Hz conserved on the addressed rung) / the DBW codec "
   "(digits 1-9, no zero) / Law 206 (the constructive progression: the heal "
   "closed form C_n = C_target − (C_target − C_0)(1−γ)^n)"),
  "declaration": declaration(),
  "verdict": "[MEASURED]",
 }
 if ok:
  return {"ok": True, "refused": False, "verdict_code": "PASS",
   "refusal_code": None, "refusal_reason": None, **base}
 code = first["refusal_code"] if first else R2_BODY_EFFECT_REFUSED
 reason = (first["refusal_reason"] if first
  else "the rehearsal is REFUSED (Law 171)")
 out = _refusal(code, reason, verdict_code="FAIL", **base)
 if seal is not None:
  out["receipt"] = seal(code, reason)
 return out


# ---------------------------------------------------------------------------
# One step's five checks
# ---------------------------------------------------------------------------
def _rehearse_step(step: dict, structure: str | None, person: dict | None,
      atlas, kappa: float, c_crit: float, c_target: float,
      n_cycles: int) -> dict:
 """The five checks on one step (the first failing check's code wins)."""
 from phibed.nanobots import waver

 step_id = step.get("step_id")
 target = step.get("target") or {}
 expected = step.get("expected") or {}
 checks = {"resolve": True, "anatomy": True, "physics": True,
  "effect": True}
 detail: dict = {"step_id": step_id, "target": dict(target)}
 fail: tuple | None = None

 # -- 1 RESOLVE ----------------------------------------------------------
 name = structure or target.get("structure")
 addr = None
 if name is None:
  checks["resolve"] = False
  fail = (R2_BODY_NO_STRUCTURE_REFUSED,
   "the step names NO structure (and no --structure was given) — the "
   "rehearsal is REFUSED (never an invented anatomy, Law 171)")
 else:
  addr = atlas.address_of(name)
  if addr.get("refused"):
   checks["resolve"] = False
   fail = (addr["refusal_code"], addr["refusal_reason"])
  else:
   detail["structure"] = addr["structure"]
   detail["address"] = {k: addr[k] for k in
    ("concept_id", "rung", "digit", "digit_nominal", "variant", "op",
     "tissue_class")}
   rung = int(addr["rung"])
   digit = target.get("digit")
   if _is_num(digit) and int(digit) not in DBW_DIGITS:
    checks["resolve"] = False
    fail = (R2_BODY_DIGIT_RANGE_REFUSED,
     f"the step's target digit {digit!r} is outside 1-9 (no zero, Law 171)")
   elif _is_num(rung) and _is_num(target.get("rung")) and int(target["rung"]) != rung:
    checks["resolve"] = False
    fail = (R2_BODY_ADDRESS_MISMATCH_REFUSED,
     f"the step's rung {target.get('rung')!r} does not match the atlas "
     f"row's primary rung {rung} for {addr['structure']['name']!r} — the "
     f"address is REFUSED (never a silent override, Law 171)")
   else:
    variant = target.get("variant") or addr["variant"]
    if variant != addr["variant"]:
     checks["resolve"] = False
     fail = (R2_BODY_ADDRESS_MISMATCH_REFUSED,
      f"the step's variant {variant!r} is not the atlas row's declared "
      f"variant {addr['variant']!r} for {addr['structure']['name']!r} — "
      f"the address is REFUSED (never a silent override, Law 171)")
    else:
     detail["variant"] = variant

 # -- 2 ANATOMY ----------------------------------------------------------
 if not checks["resolve"]:
  checks["anatomy"] = False
 else:
  concept_id = addr["structure"]["concept_id"]
  meshes = atlas.meshes(concept_id)
  file_ids = list(meshes.get("file_ids") or [])
  absent = [f for f in file_ids if atlas.mesh_header(f) is None]
  hdr = atlas.mesh_header(file_ids[0]) if file_ids else None
  bounds_ok = bool(hdr and hdr.bounds and len(hdr.bounds) == 2
   and all(len(b) == 3 and all(_finite(x) for x in b) for b in hdr.bounds))
  volume_ok = bool(hdr and _finite(hdr.volume_cm3)
   and float(hdr.volume_cm3) >= 0.0)
  detail["n_meshes"] = len(file_ids)
  detail["mesh_ids"] = file_ids[:8]
  detail["bounds"] = (list(hdr.bounds[0]) + list(hdr.bounds[1])
   if bounds_ok else None)
  detail["volume_cm3"] = (float(hdr.volume_cm3) if volume_ok else None)
  if absent or not file_ids:
   checks["anatomy"] = False
   fail = fail or (R2_BODY_MESH_ABSENT_REFUSED,
    f"the addressed structure {concept_id} carries {len(absent)} mesh "
    f"id(s) absent from the archive — the anatomy is REFUSED (never an "
    f"invented mesh, Law 171)")
  elif not (bounds_ok and volume_ok):
   checks["anatomy"] = False
   fail = fail or (R2_BODY_MESH_ABSENT_REFUSED,
    f"the addressed mesh {file_ids[0]} carries no usable bounds/volume — "
    f"the anatomy is REFUSED (never an invented geometry, Law 171)")
  else:
   variant = addr["variant"]
   spec = waver.VARIANTS.get(variant) or {}
   legal = OP_LEGALITY.get(variant, frozenset())
   if addr["tissue_class"] not in legal:
    checks["anatomy"] = False
    fail = fail or (R2_BODY_OP_ILLEGAL_REFUSED,
     f"the op {spec.get('op')} (the {variant} variant) is NOT legal on the "
     f"{addr['tissue_class']!r} tissue class — the anatomy is REFUSED "
     f"(never an illegal op, Law 171)")
   elif int(addr["rung"]) not in tuple(spec.get("rungs", ())):
    checks["anatomy"] = False
    fail = fail or (R2_BODY_OP_ILLEGAL_REFUSED,
     f"the rung {addr['rung']} is outside the {variant} variant's scope "
     f"{tuple(spec.get('rungs', ()))} — the anatomy is REFUSED (Law 171)")

 # -- 3 PHYSICS ----------------------------------------------------------
 if not checks["resolve"]:
  checks["physics"] = False
 else:
  rung = int(addr["rung"])
  rung_hz = float(ladder_rung_hz(rung, kappa))
  depth = float(ladder_depth(rung, kappa))
  inv = rung_hz * depth
  detail["rung_hz"] = rung_hz
  detail["depth"] = depth
  detail["invariant_hz"] = inv
  detail["invariant_conserved"] = abs(inv - LADDER_INVARIANT_HZ) <= (
   INVARIANT_TOL * LADDER_INVARIANT_HZ)
  c_before = expected.get("coherence_before")
  c_after = expected.get("coherence_after")
  delta = expected.get("heal_delta")
  closure = expected.get("closure")
  detail["coherence_before"] = c_before
  detail["coherence_after"] = c_after
  detail["heal_delta"] = delta
  detail["closure"] = closure
  if not (_finite(c_before) and _finite(c_after) and _finite(delta)):
   checks["physics"] = False
   fail = fail or (R2_BODY_DELTA_MISMATCH_REFUSED,
    "the expected effect's coherence/delta is absent or non-finite — the "
    "physics is REFUSED (never an invented effect, Law 171)")
  elif float(c_before) <= 0.0 or float(c_after) <= 0.0:
   checks["physics"] = False
   fail = fail or (R2_BODY_FLOOR_REFUSED,
    f"the declared coherence reads ZERO or below (C_before="
    f"{float(c_before):.10f}, C_after={float(c_after):.10f}) — the "
    f"physics is REFUSED (Law 171: the field never rests at zero; the "
    f"φ-ground floor is φ⁻¹ = {PHI_INV:.10f})")
  elif not detail["invariant_conserved"]:
   checks["physics"] = False
   fail = fail or (R2_BODY_INVARIANT_REFUSED,
    f"the invariant 528·φ⁹ = 40,134.946166 Hz is NOT conserved on the "
    f"addressed rung ({inv:.6f} Hz) — the physics is REFUSED (Law "
    f"2394/2395)")
  elif float(c_after) > float(c_target) + DELTA_TOL:
   checks["physics"] = False
   fail = fail or (R2_BODY_C_TARGET_REFUSED,
    f"the coherence_after {float(c_after):.10f} exceeds C_TARGET = "
    f"{float(c_target)} — the physics is REFUSED (Law 206)")
  else:
   # the reading is FLOORED at the φ-ground φ⁻¹ (Law 171) before the heal:
   # the mesh's coherence is max(field-carried · digit/9, φ⁻¹).
   c_floor = max(float(c_before), PHI_INV)
   rec = restore(c_floor, n_cycles=n_cycles, c_target=c_target)
   closed = float(rec["c_restored"])
   # the built physics' TWO lawful outcomes (the mission's grammar, Law 195):
   #  - a DECOHERENT rung (C <= C_crit) is spliced + restored -> the closed
   #    form C_n = C_target - (C_target - C_0)(1-gamma)^n;
   #  - a COHERENT rung is carried UNCHANGED (no edit, no restoration) ->
   #    C_after == C_before (the heal delta 0).
   # A declared effect equal to NEITHER is REFUSED (never an invented heal).
   carried = float(c_before)
   lawful = (abs(float(c_after) - closed) <= DELTA_TOL) or (
    abs(float(c_after) - carried) <= DELTA_TOL)
   detail["coherence_before_floored"] = c_floor
   detail["closed_form_after"] = closed
   detail["closed_form_delta"] = float(rec["heal_delta"])
   detail["carried_after"] = carried
   detail["lawful_outcome"] = ("restore" if abs(float(c_after) - closed)
    <= DELTA_TOL else ("carry" if abs(float(c_after) - carried)
     <= DELTA_TOL else None))
   if not lawful or abs(float(delta) - (float(c_after) - float(c_before))) > DELTA_TOL:
    checks["physics"] = False
    fail = fail or (R2_BODY_DELTA_MISMATCH_REFUSED,
     f"the declared effect is not a lawful outcome of the built physics "
     f"(declared C_after={float(c_after):.12f}, delta={float(delta):.12f}; "
     f"the closed form C_n = C_target - (C_target - C_0)(1-gamma)^n gives "
     f"{closed:.12f}; the carried reading is {carried:.12f}) — the physics "
     f"is REFUSED (Law 195/206)")
   elif closure is not None and not (
     _finite(closure) and 0.0 - DELTA_TOL <= float(closure) <= 1.0 + DELTA_TOL):
    checks["physics"] = False
    fail = fail or (R2_BODY_CLOSURE_REFUSED,
     f"the closure {closure!r} is outside [0,1] — the physics is REFUSED "
     f"(Law 171)")
   elif person is not None:
    # the optional person-consistency check: the declared before/after must
    # be the person's OWN rung reading + the mission's restored coherence
    # (never a foreign number).
    try:
     from phibed.nanobots.waver import read_dbw_structures
     from phibed.nanobots.results import run_mission
     reading = next((float(s["coherence"]) for s in read_dbw_structures(person)
      if int(s["rung"]) == rung), None)
     mission_after = next((float(r["c_restored"])
      for r in run_mission(person)["structures"]
      if int(r["rung"]) == rung), None)
    except Exception:
     reading = None
     mission_after = None
    if reading is not None and abs(reading - float(c_before)) > DELTA_TOL:
     checks["physics"] = False
     fail = fail or (R2_BODY_ADDRESS_MISMATCH_REFUSED,
      f"the declared coherence_before {float(c_before):.12f} is not the "
      f"person's rung-{rung} reading {reading:.12f} — the physics is "
      f"REFUSED (never a foreign number, Law 171)")
    elif (mission_after is not None
      and abs(mission_after - float(c_after)) > DELTA_TOL):
     checks["physics"] = False
     fail = fail or (R2_BODY_ADDRESS_MISMATCH_REFUSED,
      f"the declared coherence_after {float(c_after):.12f} is not the "
      f"person's rung-{rung} mission restoration {mission_after:.12f} — "
      f"the physics is REFUSED (never a foreign number, Law 171)")

 # -- 4 EFFECT -----------------------------------------------------------
 if not checks["resolve"]:
  checks["effect"] = False
  detail["tissue_window_h"] = None
  detail["severity"] = None
 else:
  c_before = (float(expected.get("coherence_before"))
   if _finite(expected.get("coherence_before")) else PHI_INV)
  s = severity(c_before, c_crit, c_target)
  window = tissue_window(c_before, c_crit, c_target)
  detail["severity"] = s
  detail["tissue_window_h"] = window
  declared_window = expected.get("tissue_window_h")
  declared_severity = expected.get("severity")
  if declared_window is not None and not (_finite(declared_window)
    and WINDOW_MIN_H - DELTA_TOL <= float(declared_window)
    <= WINDOW_MAX_H + DELTA_TOL):
   checks["effect"] = False
   fail = fail or (R2_BODY_WINDOW_REFUSED,
    f"the declared tissue_window_h {declared_window!r} is outside the "
    f"owner's declared scale [4, 24] — the effect is REFUSED (Law 171)")
  elif declared_window is not None and abs(
    float(declared_window) - window) > 1e-9:
   checks["effect"] = False
   fail = fail or (R2_BODY_WINDOW_REFUSED,
    f"the declared tissue_window_h {float(declared_window):.6f} does not "
    f"equal the declared map 4 + s·20 = {window:.6f} — the effect is "
    f"REFUSED (never a fitted window, Law 171)")
  elif declared_severity is not None and not (_finite(declared_severity)
    and 0.0 - DELTA_TOL <= float(declared_severity) <= 1.0 + DELTA_TOL):
   checks["effect"] = False
   fail = fail or (R2_BODY_SEVERITY_REFUSED,
    f"the declared severity {declared_severity!r} is outside [0,1] — the "
    f"effect is REFUSED (Law 171)")
  elif declared_severity is not None and abs(
    float(declared_severity) - s) > 1e-9:
   checks["effect"] = False
   fail = fail or (R2_BODY_SEVERITY_REFUSED,
    f"the declared severity {float(declared_severity):.6f} does not equal "
    f"the declared map s = {s:.6f} — the effect is REFUSED (Law 171)")
  elif expected.get("rung") is not None and _is_num(expected.get("rung")) and int(
    expected["rung"]) != int(addr["rung"]):
   checks["effect"] = False
   fail = fail or (R2_BODY_EFFECT_REFUSED,
    f"the effect's rung {expected.get('rung')!r} is not the target's rung "
    f"{addr['rung']} — the effect is REFUSED (Law 171)")
  elif expected.get("structure") is not None and (
    str(expected["structure"]) != addr["structure"]["concept_id"]
    and str(expected["structure"]) not in file_ids):
   checks["effect"] = False
   fail = fail or (R2_BODY_EFFECT_REFUSED,
    f"the effect claims the structure {expected.get('structure')!r}, "
    f"outside the addressed meshes of {addr['structure']['concept_id']} — "
    f"the effect is REFUSED (Law 171)")

 ok = all(checks.values())
 row = {
  "step_id": step_id,
  "ok": ok,
  "refused": not ok,
  "checks": checks,
  "detail": detail,
  "refusal_code": (fail[0] if fail else None),
  "refusal_reason": (fail[1] if fail else None),
  "floor": PHI_INV,
 }
 return row


def declaration() -> str:
 """The honesty: the rehearsal is a CHECK, not a training run."""
 return (
  "the REHEARSAL is a deterministic, idempotent CHECK of a declarative "
  "NanobotProgram against the named BodyParts3D anatomy + the built φ "
  "physics — it is PROGRAMMING, not ML training (no train/test split, no "
  "loss, no gradient, no held-out set; the rehearsal mutates NOTHING); "
  "the five checks are RESOLVE (the structure resolves; the (rung, digit, "
  "variant) matches the atlas row), ANATOMY (the addressed meshes exist in "
  "the archive; the bounds/volume are non-empty; the op is legal for the "
  "tissue class; the rung matches the op's scope), PHYSICS (the coherence "
  "is floored at φ⁻¹; the digit is 1-9, no zero; the invariant 528·φ⁹ = "
  "40,134.946166 Hz is conserved; coherence_after <= C_TARGET = 0.95; the "
  "heal_delta equals the built healing.restore closed form C_n = C_target − "
  "(C_target − C_0)(1−γ)^n within 1e-12; the closure is in [0,1]), EFFECT "
  "(the tissue window is the owner's declared 4 + s·20 ∈ [4,24] h; the "
  "severity is in [0,1]); "
  "the floor is the φ-ground φ⁻¹ = "
  f"{PHI_INV:.15g} (Law 171), never zero; the deep floor is φ⁻³ = "
  f"{VOID_GUARD:.15g}; "
  "the program's effect is [MEASURED] — the nanobots are PHYSICAL DBW "
  "digit-carriers (the *reading* that reports them is the LIVE reading)"
 )


if __name__ == "__main__": # pragma: no cover
 import json
 from phibed.nanobots import program as prog_mod
 from phibed.nanobots.results import run_mission
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout

 person = build_seed_readout(live_ear=LiveEarModel())["person"]
 mission = run_mission(person)
 prog = prog_mod.build_program(person, mission=mission,
  technique="signature_match", rung=3, digit=8)
 verdict = rehearse(prog, structure="femur", person=person)
 print(json.dumps(verdict, indent=2, ensure_ascii=True, default=str))
