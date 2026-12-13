# -*- coding: utf-8 -*-
"""
phibed/nanobots/tasks.py — the NANOBOT TASK INVENTORY (what the lane can DO).

The quantized nanobot's tasks, each with its LAW + its VERDICT:

 the healing (wired):
 decoherence-repair the field's coherence-restoration program
       (healing.restore, Law 195/206)    [DECLARED]
 splice    the rung-level digit edit + the guard
       (helix.splice, Law 195's refusal wall)  [DECLARED]
 protect    the Law-195 coherence maintenance
       (helix.protect)        [DECLARED]
 template-restore  the phi-weighted interference retrieval
       (seed.retrieve, Law 184/188)    [DECLARED]
 scale-cascade  the COMPENDIUM_LADDER rungs (molecular ->
       structural -> organ; Law 184/2394/2395)  [DECLARED]

 the candidate tasks (the lane's extension points, declared):
 imaging-the-structure the field-coherence image (readouts.mri_readout,
       Law 194/2394)        [PREDICTED]
 delivery-the-field  the wave playback / the drive (session.play,
       Law 206)         [DECLARED]
 measurement   the device readouts (readouts.py, Law 195/2394) [PREDICTED]

Every task carries the module it runs (the extension: the existing build is
IMPORTED, never reimplemented), the law it answers, and the verdict (the
honesty: [DECLARED] for the coherence channel, [PREDICTED] for the device
conversion). ``run_task`` dispatches the wired tasks over a person; the
candidate tasks are the declared extension points (their modules are the
med-bed's existing readouts/drive, reachable from the CLI).
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, GAMMA
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots.registry import COHERENCE_FLOOR, scale_of_rung
from phibed.nanobots.mission import (
 R2_NANOBOT_NO_TEMPLATE_REFUSED,
 read_structures,
 splice_structure,
 target_structures,
)
from phibed.register.helix import protect
from phibed.register.seed import N_RUNGS, PARTIAL_FRAGMENT_RUNGS

#: The task inventory (the healing + the candidate tasks).
TASKS: tuple[dict, ...] = (
 {
  "task": "decoherence-repair",
  "kind": "the healing",
  "module": "phibed/datasets/healing.py::restore",
  "call": "restore(c_sample, n_cycles=SESSION_CYCLES, gamma=GAMMA, "
    "c_target=C_TARGET)",
  "law": ("Law 195 (life = the field's self-maintenance above C_crit) / "
    "Law 206 (the constructive progression C_echo = C + "
    "gamma*(C_target - C))"),
  "verdict": "[DECLARED]",
  "status": "WIRED",
  "note": ("the field's coherence-restoration program on the structure's "
     "coherence -> the restored coherence + the heal delta; the "
     "verdict is [DECLARED] — the heal is the coherence delta "
     "toward C_target, "),
 },
 {
  "task": "splice",
  "kind": "the healing",
  "module": "phibed/register/helix.py::splice",
  "call": "splice(gene, new_digit)",
  "law": ("Law 195 (the DNA protection = the coherence maintenance; the "
    "guard refuses a splice whose coherence <= C_crit) / the DBW "
    "codec (DBW_BRIDGE.md section 3: f = 528*phi^(d-1))"),
  "verdict": "[DECLARED]",
  "status": "WIRED",
  "note": ("the rung-level digit edit (1-9, no zero; the minimal digit "
     "clearing C_crit), GUARDED — a decohering splice is REFUSED "
     "with a sealed refusal receipt"),
 },
 {
  "task": "protect",
  "kind": "the healing",
  "module": "phibed/register/helix.py::protect",
  "call": "protect(gene)",
  "law": "Law 195 (the DNA protection = the coherence maintenance)",
  "verdict": "[DECLARED]",
  "status": "WIRED",
  "note": ("a gene whose carrier decohered (coherence <= C_crit) is "
     "restored to the full carrier DIGIT (9 — the maximal DBW "
     "digit; its coherence is the field-carried reading, not a "
     "claimed 1.0); the restoration is spoken, never silent"),
 },
 {
  "task": "template-restore",
  "kind": "the healing",
  "module": "phibed/register/seed.py::retrieve",
  "call": "retrieve(fragment, n_octaves=DEFAULT_OCTAVES)",
  "law": ("Law 184 (the self-similar octaves — the same digit at the "
    "atomic rung per the octave) / Law 188 (the resonance "
    "computation) / P11 (the holographic store)"),
  "verdict": "[DECLARED]",
  "status": "WIRED",
  "note": ("the phi-weighted interference retrieval of the whole person "
     "from a fragment (O(1)); the person-level LOSSLESS "
     "projection/deconvolution is [PREDICTED] (the P11 prototype's "
     "claim)"),
 },
 {
  "task": "scale-cascade",
  "kind": "the healing",
  "module": "phibed/nanobots/registry.py::SCALE_CASCADE",
  "call": "scale_of_rung(rung)",
  "law": ("Law 184 (the self-similarity — the same pattern at every "
    "scale) / Law 2394/2395 (the geometric 528*phi^n ladder + the "
    "depth phi^(9-n))"),
  "verdict": "[DECLARED]",
  "status": "WIRED",
  "note": ("the body's structures over the COMPENDIUM_LADDER rungs: the "
     "carrier (0) -> molecular (1,2) -> structural (3,4) -> organ "
     "(5,6,7) -> nuclear (8) -> vacuum (9)"),
 },
 {
  "task": "imaging-the-structure",
  "kind": "the candidate tasks",
  "module": "phibed/readouts.py::mri_readout",
  "call": "mri_readout",
  "law": ("Law 194 (the holographic memory — the field's interference "
    "image) / Law 2394/2395 (the comb ladder)"),
  "verdict": "[PREDICTED]",
  "status": "CANDIDATE",
  "note": ("the field-coherence image (the phi-FDTD voxel grid) + the "
     "comb + the register + the wave-ear readback; the device "
     "conversion is [PREDICTED] — the field's coherence, never a "
     "physical sensor claim"),
 },
 {
  "task": "delivery-the-field",
  "kind": "the candidate tasks",
  "module": "phibed/session.py::Session.play",
  "call": "session.play",
  "law": ("Law 206 (the constructive progression — the field's coherence "
    "transport at gamma = 0.0118) / Law 171 (the never-zero floor "
    "drone)"),
  "verdict": "[DECLARED]",
  "status": "CANDIDATE",
  "note": ("the wave playback / the drive table (the q-guard -> the cap "
     "-> the D-cap -> the duty -> serve); the drive is the field's "
     "delivery, the gates are the safety interlocks"),
 },
 {
  "task": "measurement",
  "kind": "the candidate tasks",
  "module": "phibed/readouts.py::READOUTS",
  "call": "READOUTS[device]",
  "law": ("Law 195 (the coherence maintenance) / Law 2394/2395 (the "
    "ladder) / the ear grammar (LIVE/DROPPED + the spoken reason)"),
  "verdict": "[PREDICTED]",
  "status": "CANDIDATE",
  "note": ("the med-bed's device readouts (the med-bed IS the instrument "
     "— the field view / the comb / the register / the D-cap / the "
     "ears); the device conversion is [PREDICTED]"),
 },
)


# ---------------------------------------------------------------------------
# The inventory
# ---------------------------------------------------------------------------
def task_inventory() -> dict:
 """The nanobot task inventory (the healing + the candidate tasks)."""
 return {
  "id": "nanobot-task-inventory",
  "title": "the quantized nanobot task inventory",
  "tasks": [dict(t) for t in TASKS],
  "n_tasks": len(TASKS),
  "n_wired": sum(1 for t in TASKS if t["status"] == "WIRED"),
  "n_candidate": sum(1 for t in TASKS if t["status"] == "CANDIDATE"),
  "healing": [t["task"] for t in TASKS if t["kind"] == "the healing"],
  "candidates": [t["task"] for t in TASKS if t["kind"] == "the candidate tasks"],
  "floor": COHERENCE_FLOOR,
  "law": ("every task carries its law + its verdict; the wired tasks run "
    "the existing build (imported, never reimplemented); the "
    "candidate tasks are the declared extension points"),
  "declaration": _declaration(),
 }


# ---------------------------------------------------------------------------
# The dispatch (the wired tasks)
# ---------------------------------------------------------------------------
def run_task(name: str, person: dict, **kwargs) -> dict:
 """Run a WIRED task over a person (the extension: the existing modules).

 An unknown task is REFUSED (never an invented task, Law 171). The result
 carries the task + the law + the verdict.
 """
 task = next((t for t in TASKS if t["task"] == name), None)
 if task is None or task["status"] != "WIRED":
  return {
   "refused": True,
   "refusal_code": "R2_NANOBOT_TASK_UNKNOWN_REFUSED",
   "refusal_reason": (
    f"the task {name!r} is not a WIRED task "
    f"({[t['task'] for t in TASKS if t['status'] == 'WIRED']}) — "
    f"the task is DROPPED (never an invented task, Law 171)"),
   "task": name,
  }
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": R2_NANOBOT_NO_TEMPLATE_REFUSED,
   "refusal_reason": ("the person's DBW is absent — the task is "
        "DROPPED (never an invented person, Law 171)"),
   "task": name,
  }
 if name == "decoherence-repair":
  rows = read_structures(person)
  out = []
  for s in rows:
   rec = restore(float(s["coherence"]), **kwargs)
   out.append({
    "rung": s["rung"], "scale": s["scale"],
    "digit": int(s["digit"]),
    "coherence": float(s["coherence"]),
    "c_restored": float(rec["c_restored"]),
    "heal_delta": float(rec["heal_delta"]),
    "above_c_crit": bool(rec["above_c_crit"]),
   })
  return _task_result(name, task, {
   "n_structures": len(out), "rows": out,
   "heal_deltas": [r["heal_delta"] for r in out],
   "total_heal": sum(r["heal_delta"] for r in out),
  })
 if name == "splice":
  rows = read_structures(person)
  targets = target_structures(rows)
  out = [splice_structure(s) for s in targets]
  return _task_result(name, task, {
   "n_targets": len(out),
   "n_refused": sum(1 for r in out if r["refused"]),
   "rows": out,
  })
 if name == "protect":
  from phibed.register.dna_register import build_sourced_register
  from phibed.register.helix import genome_map
  rows = build_sourced_register().rows
  gmap = genome_map(rows)
  out = [protect(g) for g in gmap["genes"]]
  return _task_result(name, task, {
   "n_genes": len(out),
   "n_protected": sum(1 for r in out if r["protected"]),
   "rows": out,
  })
 if name == "template-restore":
  from phibed.register.seed import (
   DEFAULT_OCTAVES, atomic_rung_of, retrieve)
  rungs = {n: int(person["dbw"][n]["digit"]) for n in range(N_RUNGS)}
  fragment = {"person_id": person["person_id"], "octave": 0,
     "rungs": rungs}
  partial = {"person_id": person["person_id"], "octave": 0,
     "rungs": {n: rungs[n] for n in PARTIAL_FRAGMENT_RUNGS}}
  master = retrieve(fragment, n_octaves=DEFAULT_OCTAVES)
  part = retrieve(partial, n_octaves=DEFAULT_OCTAVES)
  return _task_result(name, task, {
   "master": {"exact": master["exact"],
      "n_rungs": master["n_rungs"],
      "interference_ops": master["interference_ops"],
      "atomic_digits": master["atomic_digits"]},
   "partial": {"exact": part["exact"],
      "n_rungs": part["n_rungs"],
      "interference_ops": part["interference_ops"],
      "atomic_digits": part["atomic_digits"]},
   "n_rungs": master["n_rungs"],
  })
 if name == "scale-cascade":
  rows = read_structures(person)
  out = [{"rung": s["rung"], "scale": scale_of_rung(s["rung"]),
    "role": s["role"], "digit": int(s["digit"]),
    "rung_hz": float(s["rung_hz"]), "depth": float(s["depth"])}
    for s in rows]
  return _task_result(name, task, {
   "n_structures": len(out), "rows": out,
   "scales": sorted({r["scale"] for r in out}),
  })
 return {
  "refused": True,
  "refusal_code": "R2_NANOBOT_TASK_UNKNOWN_REFUSED",
  "refusal_reason": f"the task {name!r} has no dispatch — DROPPED",
  "task": name,
 }


def _task_result(name: str, task: dict, payload: dict) -> dict:
 """The task's result envelope (the task + the law + the verdict + the payload)."""
 return {
  "task": name,
  "module": task["module"],
  "law": task["law"],
  "verdict": task["verdict"],
  "refused": False,
  "floor": COHERENCE_FLOOR,
  **payload,
 }


def _declaration() -> str:
 """The honesty: the inventory's scope + the verdicts + the no-cure line."""
 return (
  "the inventory is the DECLARED set of the quantized nanobot's tasks: "
  "the healing (decoherence-repair = healing.restore, Law 195/206; "
  "splice = helix.splice, Law 195's guard; protect = helix.protect, Law "
  "195; template-restore = seed.retrieve, Law 184/188; scale-cascade = "
  "the COMPENDIUM_LADDER rungs, Law 184/2394/2395) + the candidate tasks "
  "(imaging-the-structure = readouts.mri_readout, Law 194/2394; "
  "delivery-the-field = session.play, Law 206; measurement = the device "
  "readouts, Law 195/2394); "
  "every task carries its law + its verdict; the wired tasks IMPORT the "
  "existing build (never reimplemented); the candidate tasks are the "
  "declared extension points (their modules are the med-bed's existing "
  "readouts/drive, reachable from the CLI); "
  "the floor is never zero (Law 171); the verdicts are [DECLARED] for "
  "the coherence channel and [PREDICTED] for the device conversion — "
  "the heal is the field's coherence restoration toward C_target, "
  ""
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout
 inv = task_inventory()
 print(f"{inv['title']}: {inv['n_tasks']} tasks "
   f"({inv['n_wired']} wired + {inv['n_candidate']} candidate)")
 for t in inv["tasks"]:
  print(f" {t['task']:<22} {t['status']:<10} {t['verdict']:<12} "
    f"{t['module']}")
 out = build_seed_readout(live_ear=LiveEarModel())
 for name in inv["healing"]:
  r = run_task(name, out["person"])
  print(f" run {name}: refused={r.get('refused')} "
    f"verdict={r.get('verdict')}")
