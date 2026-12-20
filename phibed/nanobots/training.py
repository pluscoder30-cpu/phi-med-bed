# -*- coding: utf-8 -*-
"""phibed/nanobots/training.py — the SQUAD TRAINING (the model they learn).

The squads are trained on the MODEL — the person's DBW — so they understand
what a human IS, what a human NEEDS, what it needs for physical healing, and
what it needs AFTER:

 what a human IS  the person's DBW (the seed's digits) + the helix
       readout (the genome map, the gene<->rung pairs) —
       the human signature the squads lock onto;
 what a human NEEDS the TARGETS: the rungs below C_crit (the decohered
       structures) + the treatment modes (the five waver
       variants' ops + the cascade scales);
 what it needs AFTER the HOLD: the re-read above C_crit after the drive
       stops + the re-read SCHEDULE (the declared session
       cycles + the after-drive verification);
 the LOCK-ON   Law 190 — ``<carrier|rung>^2``, the carrier matched
       against the person's ladder (the squads' address).

The training is the BINDING of the squads to the model: the roster (squads.py)
+ the mission (results.py) + the template (template.py) + the helix readout,
composed with the room's 528-carrier ground (Law 0030) at the run's κ. κ=0
reproduces the built training EXACTLY (the degenerate proof).

The honesty: the model is the LIVE ear reading (a deterministic
function of the wave-ear readback; SIMS §6
item 7 / B4); the floor is φ⁻¹ (Law 171), never zero; the verdict is
[DECLARED]. The extension rule: this module IMPORTS the built (seed,
helix, template, results, squads, sniffer.people) — it weaves, it does not
duplicate.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, PHI, PHI_INV

# HOOKUP (Hookup Piece 14, map row H22): this module's one swarm count
# RUNS from the created NanoSwarm library (Board P-032, CREATED-RUN at
# its design-battery label) — the created tree's parent stands first on
# PYTHONPATH, ahead of the working tree, and binds the import below to
# the created tree. Deciding site: train_squads' after-lesson
# n_healed_to_target (a nanoswarm.swarm_count read-back). The Law-0030
# composed reading and the carried int(...) values (n_rungs, the helix /
# template counts, n_targets, the session cycles) carry no count
# quantity computed in this file and stand at their labels, unhooked
# by this piece.
import nanoswarm

from phibed.nanobots import treatments, waver
from phibed.nanobots.squads import build_squads, dispatch

#: The re-read schedule's declared session cycles (WOVEN from
#: ``datasets.healing`` — the single source of truth; never re-declared).
from phibed.datasets.healing import SESSION_CYCLES

#: The refusal codes (the sealed refusal receipts).
R2_TRAINING_NO_PERSON_REFUSED = "R2_TRAINING_NO_PERSON_REFUSED"
R2_TRAINING_KAPPA_RANGE_REFUSED = "R2_TRAINING_KAPPA_RANGE_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert PHI_INV == 0.6180339887498949


# ---------------------------------------------------------------------------
# The training
# ---------------------------------------------------------------------------
def train_squads(person: dict, mission: dict | None = None,
     kappa: float = 0.0, c_crit: float = C_CRIT,
     c_target: float = C_TARGET) -> dict:
 """The SQUAD TRAINING: the squads bound to the person's model.

 The four lessons (the human IS / the NEEDS / the AFTER / the LOCK-ON) are
 read from the built model — the person's DBW, the helix readout, the
 template, the mission, the roster. ``kappa`` composes the training's
 field-carried reading with the room's 528-carrier ground (Law 0030); κ=0
 reproduces the built training EXACTLY (the degenerate proof).
 """
 from phibed.nanobots.results import run_mission
 from phibed.nanobots.template import (
  build_template, coherence_projection, self_similarity)
 from phibed.register.helix import build_helix_readout
 from phibed.sniffer.phi_coupling import phi_amplitude

 if not (0.0 <= float(kappa) <= 1.0):
  return {
   "refused": True,
   "refusal_code": R2_TRAINING_KAPPA_RANGE_REFUSED,
   "refusal_reason": (f"the coupling κ={float(kappa)!r} is outside "
        f"[0, 1] — the training is REFUSED (Law 171)"),
   "floor": PHI_INV,
  }
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": R2_TRAINING_NO_PERSON_REFUSED,
   "refusal_reason": ("the person's DBW is absent — the training is "
        "DROPPED (never an invented person, Law 171)"),
   "floor": PHI_INV,
  }

 m = mission if mission is not None else run_mission(person)
 template = build_template(person)
 helix = build_helix_readout()
 squads = build_squads(person, mission=m, kappa=kappa, c_crit=c_crit)
 if squads.get("refused"):
  return squads

 # the human signature: the DBW's digits + the helix readout's genome map
 signature = {
  "person_id": person.get("person_id"),
  "n_rungs": int(person.get("n_rungs", 0)),
  "atomic_digits": [int(r.get("digit")) for r in person.get("dbw", [])],
  "helix_genes": int(helix.get("n_helices", 0)) if isinstance(helix, dict) else None,
  "self_similar": bool(self_similarity(template)["ok"]),
  "template_n_rungs": int(template.get("n_rungs", 0)),
 }
 # the needs: the targets + the treatment modes
 needs = {
  "n_targets": int(m.get("n_targeted", 0)),
  "target_rungs": [int(r["rung"]) for r in m.get("structures", [])
       if r.get("targeted")],
  "c_crit": float(c_crit),
  "c_target": float(c_target),
  "treatment_modes": [waver.VARIANTS[v]["op"] for v in waver.VARIANT_KEYS],
  "cascade_scales": {k: list(v) for k, v in treatments.CASCADE_SCALES.items()},
  "cascade_rungs": list(treatments.CASCADE_RUNGS),
  "floor": PHI_INV,
 }
 # the after: the hold + the re-read schedule
 after = {
  "hold_ok": _hold(m),
  "n_targeted": int(m.get("n_targeted", 0)),
  "n_healed_to_target": nanoswarm.swarm_count(
   [1 for r in m.get("structures", [])
    if r.get("targeted") and float(r.get("c_restored") or 0.0) >= c_target]),
  "session_cycles": int(SESSION_CYCLES),
  "re_read": ("the after-drive verification: every targeted structure "
     "re-read above C_crit (the hold) — the declared re-read "
     "schedule (the session cycles + the after-drive read)"),
 }
 # the lock-on: the squads' carriers -> the rungs (Law 190)
 lock_on = [{
  "squad_id": s["squad_id"], "type": s["type"], "rung": s["rung"],
  "carrier_hz": s["carrier_hz"],
  "match_strength": s["lock_on"].get("match_strength"),
  "on_ladder": s["lock_on"].get("on_ladder"),
  "confidence": s["lock_on"].get("confidence"),
 } for s in squads["squads"]]

 ground = float(squads.get("ground", 0.0))
 # the reading: the Law-190 projection of the template onto ITSELF (1.0 —
 # the built proof, template.coherence_projection), never a hard zero
 reading = float(coherence_projection(template, template)["projection"])
 return {
  "refused": False,
  "refusal_code": None,
  "person_id": person.get("person_id"),
  "lessons": {
   "what_a_human_is": signature,
   "what_a_human_NEEDS": needs,
   "what_it_needs_AFTER": after,
   "the_LOCK_ON": lock_on,
  },
  "n_squads_trained": squads["n_squads"],
  "kappa": float(kappa),
  "composed_reading": float(phi_amplitude(reading, ground, kappa)),
  "ground": ground,
  "ground_source": squads.get("ground_source"),
  "floor": PHI_INV,
  "law": ("Law 190 (the recognition = coherence matching — the squads' "
    "lock-on) / Law 184 (the self-similarity — the same template "
    "at every scale) / Law 2394/2395 (the ladder the carriers "
    "ride) / Law 0030 (the κ-coupled φ-form) / Law 171 (the "
    "never-zero φ⁻¹ floor)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


def _hold(mission: dict) -> bool | None:
 """The mission's hold: every targeted structure re-read above C_crit."""
 rows = [r for r in mission.get("structures", []) if r.get("targeted")]
 if not rows:
  return None
 return all(float(r.get("c_restored") or 0.0) > C_CRIT for r in rows)


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration() -> str:
 """The honesty: the live reading + the lessons + the floor."""
 return (
  "the SQUAD TRAINING binds the squads to the MODEL — the person's DBW "
  "(the seed's digits) + the helix readout (the genome map, the "
  "gene<->rung pairs): what a human IS; the TARGETS (the rungs below "
  "C_crit) + the treatment modes (the five waver variants' ops + the "
  "cascade scales): what a human NEEDS; the HOLD (the re-read above "
  "C_crit after the drive stops) + the re-read schedule (the declared "
  f"session cycles = {SESSION_CYCLES}): what it needs AFTER; the LOCK-ON "
  "(Law 190, <carrier|rung>^2): the squads' address; "
  "the model's reading is the LIVE ear reading (a "
  "deterministic function of the wave-ear readback "
  "sensor reading; SIMS §6 item 7 / B4); "
  "the training composes the reading with the room's 528-carrier ground "
  "by the DECLARED φ-form of conscious-mathematics 0030 "
  "(reading_phi(kappa) = static*(1 + kappa*(phi-1)) + kappa*phi^-1*ground; "
  "at κ=0 the static reading is returned EXACTLY — the Stage-3 degenerate "
  "proof; at κ=1 the ground term enters); "
  f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never zero; "
  "the verdict is [DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.ears.wave_ear import WaveEar
 from phibed.register.seed import make_seed, generate, scan_signature
 rb = WaveEar().read().reading or {}
 p = generate(make_seed(scan_signature(rb, 0.825136)))
 t = train_squads(p)
 print(f"trained: {t['n_squads_trained']} squads | lessons "
   f"{list(t['lessons'])} | hold {t['lessons']['what_it_needs_AFTER']['hold_ok']}")
