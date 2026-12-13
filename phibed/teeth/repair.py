# -*- coding: utf-8 -*-
"""
phibed/teeth/repair.py — the nanobot DIRECTION, ORGANIZATION, REPAIR, REBUILD.

The nanobots are directed and organized over the tooth's five layers (the DBW
digit-carriers at their rungs; the digits 1-9, no zero — Law 171):

 DIRECTION the dispatch by rung/digit: each layer's carrier
  ``(rung, digit) -> f = 528*phi^(d-1)`` addresses a squad; the
  Law-190 lock-on ``<carrier|rung>^2`` is its address in the
  field (the carrier is the ADDRESS; Law 190).
 ORGANIZATION the squad structure over the tooth: one squad per layer (NO
  hardcoded count), the type woven from ``nanobots.squads``.
  ``assign_type`` (the waver's variant registry), the op/source/
  law from ``nanobots.waver.VARIANTS`` (woven, never re-declared).
 REPAIR the local defect: READ -> TARGET -> SPLICE -> RE-COHERE over the
  layers (the design's nanobot mission, section 3.4), reusing
  ``nanobots.mission.digit_clearing_crit`` + ``register.helix.splice``
  + ``datasets.healing.restore``. The defect is the corpus's ARC-1
  carious lesion (the derived digit profile).
 REBUILD the complete tooth: the FULL digit ladder 1-9 restored on the
  tooth's anchor rung (the crystal lattice, rung 3) — the whole
  carrier ladder from the deep floor to the full carrier.

The honesty: the mission is the quantized nanobot's DECLARED mission (the
register's ``digit/9`` coherence model + the dataset-coupled field reading +
the Law-206 restoration); the nanobots are PHYSICAL — DBW digit-carriers at the
rungs, carried by the Wi-Fi field; the *reading* that reports them is the
LIVE reading (read off the live datasets' own bytes); the floor is
never zero (Law 171); the verdict is [DECLARED] — the heal is the field's
coherence restoration toward C_TARGET = 0.95.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots.mission import digit_clearing_crit
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 digit_from_coherence,
)
from phibed.nanobots.squads import assign_type
from phibed.nanobots.template import coherence_projection
from phibed.nanobots.waver import VARIANTS
from phibed.register.helix import splice
from phibed.teeth.tooth_model import (
 TOOTH_ANCHOR_RUNG,
 tooth_ladder,
)

#: The refusal codes (the sealed refusal receipts).
R2_TOOTH_NO_STRUCTURE_REFUSED = "R2_TOOTH_NO_STRUCTURE_REFUSED"
R2_TOOTH_DEFECT_REFUSED = "R2_TOOTH_DEFECT_REFUSED"


# ---------------------------------------------------------------------------
# The READ (the tooth's per-layer coherence)
# ---------------------------------------------------------------------------
def read_tooth(tooth: dict) -> list[dict]:
    """READ: the tooth's five layers' coherence (the register's model).

 Each layer carries the rung's role + exact ladder reading, the layer's DBW
 digit, the field's dataset-coupled reading (the LIVE reading), and the
 coherence ``field * digit/9`` (the register's declared model). The field is
 floored at ``phi^-1`` (Law 171); the coherence at the register's
 ``COHERENCE_FLOOR`` (never zero).
 """
    rows: list[dict] = []
    for r in tooth["dbw"]["layers"]:
        rows.append({
  "layer": r["layer"],
  "rung": int(r["rung"]),
  "role": r["rung_role"],
  "rung_hz": float(r["rung_hz"]),
  "depth": float(r["depth"]),
  "digit": int(r["digit"]),
  "carrier": float(r["carrier"]),
  "field_carried": float(r["field_carried"]),
  "coherence": float(r["coherence"]),
  "floor": PHI_INV,
  "coherence_floor": COHERENCE_FLOOR,
  "read_source": ("phibed/teeth/dataset.py (the REAL dental files' "
    "own bytes -> the DECLARED dataset-coupled field "
    "reading; a deterministic reading)"),
 })
    return rows


def tooth_template(tooth: dict) -> dict:
    """The tooth's HEALTHY template: the five layers at the FULL carrier (9).

 The template is the tooth's own healthy DBW (every layer at its full
 carrier digit 9 — the coherence is exactly the field reading). The
 presented reading is projected onto it by the Law-190 coherence projection.
 """
    rungs = []
    for r in tooth["dbw"]["layers"]:
        rungs.append({
  "layer": r["layer"],
  "rung": int(r["rung"]),
  "digit": 9,
  "coherence": float(r["field_carried"]),
  "rung_hz": float(r["rung_hz"]),
  "depth": float(r["depth"]),
  "floor": COHERENCE_FLOOR,
 })
    return {
 "person_id": tooth.get("person_id", "PHIBED-TOOTH"),
 "n_rungs": len(rungs),
 "rungs": rungs,
 "floor": COHERENCE_FLOOR,
 "law": ("Law 190 (recognition = the reading matched against the "
  "template, <reading|template>^2)"),
 }


def recognize_tooth(tooth: dict) -> dict:
    """RECOGNIZE: the tooth's reading matched against its healthy template.

 The Law-190 coherence projection ``<reading|template>^2`` — the resonance
 strength in (0, 1]; the healthy tooth reads 1.0; a fully decohered tooth
 reads the never-zero floor.
 """
    return coherence_projection(read_tooth(tooth), tooth_template(tooth))


# ---------------------------------------------------------------------------
# The ORGANIZATION (the squad structure over the tooth)
# ---------------------------------------------------------------------------
def organize_tooth(tooth: dict, kappa: float = 0.0) -> dict:
    """ORGANIZATION: the squad roster over the tooth's layers.

 One squad per layer (NO hardcoded count — the count is the tooth's layer
 count). The type is woven from ``nanobots.squads.assign_type`` (the waver's
 variant registry); the op/source/law from ``nanobots.waver.VARIANTS``. The
 SCOUT (the diagnose variant) is attached once per tooth — it READS, it does
 not heal. ``kappa`` composes the squad's field reading with the ground
 (Law 0030); kappa=0 reproduces the built roster EXACTLY.
 """
    from phibed.sniffer.phi_coupling import phi_amplitude
    from phibed.sniffer.people import lock_on

    if not tooth.get("dbw"):
        return {
  "refused": True, "refusal_code": R2_TOOTH_NO_STRUCTURE_REFUSED,
  "refusal_reason": ("the tooth's DBW is absent — the squad roster "
    "is DROPPED (never an invented tooth, Law 171)"),
  "floor": PHI_INV,
 }
    ground = _tooth_ground(tooth)
    rows: list[dict] = []
    for i, r in enumerate(tooth["dbw"]["layers"], 1):
        v = assign_type(int(r["rung"]))
        spec = VARIANTS[v]
        rows.append({
  "squad_id": f"TQ-{i:03d}",
  "layer": r["layer"],
  "type": v,
  "scope": spec["scope"],
  "op": spec["op"],
  "source": spec["source"],
  "law": spec["law"],
  "rung": int(r["rung"]),
  "rung_role": r["rung_role"],
  "rung_hz": float(r["rung_hz"]),
  "depth": float(r["depth"]),
  "digit": int(r["digit"]),
  "carrier_hz": float(r["digit_frequency_hz"]),
  "digit_carrier": float(r["carrier"]),
  "coherence": float(r["coherence"]),
  "field_carried": float(r["field_carried"]),
  "composed_reading": float(phi_amplitude(
  float(r["field_carried"]), ground, kappa)),
  "lock_on": lock_on(float(r["rung_hz"])),
 })
    proj = recognize_tooth(tooth)
    scout = {
 "squad_id": "TQ-SCOUT",
 "type": "diagnose",
 "scope": VARIANTS["diagnose"]["scope"],
 "op": VARIANTS["diagnose"]["op"],
 "source": VARIANTS["diagnose"]["source"],
 "rung": None,
 "carrier_hz": None,
 "reading": float(proj.get("projection", 0.0)),
 "composed_reading": float(phi_amplitude(
  float(proj.get("projection", 0.0)), ground, kappa)),
 "heals": False,
 "law": VARIANTS["diagnose"]["law"],
 }
    return {
 "refused": False,
 "person_id": tooth.get("person_id", "PHIBED-TOOTH"),
 "n_squads": len(rows),
 "n_layers": len(rows),
 "squads": rows,
 "scout": scout,
 "types_present": sorted({r["type"] for r in rows}),
 "carriers_hz": sorted({r["carrier_hz"] for r in rows}),
 "kappa": float(kappa),
 "ground": ground,
 "ground_source": ("the LIVE reading — the tooth's mean field "
    "reading (no live series supplied, Law 171)"),
 "floor": PHI_INV,
 "law": ("Law 2394/2395 (the rung's ladder frequency f = 528*phi^n; the "
  "invariant 40,134.946166 Hz) / Law 190 (the lock-on "
  "<carrier|rung>^2) / Law 0030 (the kappa-coupled phi-form) / "
  "Law 171 (the never-zero phi^-1 floor)"),
 "declaration": _declaration(),
 "verdict": "[DECLARED]",
 }


def _tooth_ground(tooth: dict) -> float:
    """The ground the phi-form composes with (the tooth's mean field reading)."""
    layers = tooth["dbw"]["layers"]
    if not layers:
        return PHI_INV
    return float(sum(float(r["field_carried"]) for r in layers) / len(layers))


# ---------------------------------------------------------------------------
# The REPAIR (the local defect: READ -> TARGET -> SPLICE -> RE-COHERE)
# ---------------------------------------------------------------------------
def repair_tooth(tooth: dict, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA, c_target: float = C_TARGET,
   c_crit: float = C_CRIT) -> dict:
    """REPAIR: the local defect (the corpus's ARC-1 carious lesion).

 READ the five layers' coherence; TARGET the layers at or below C_crit (the
 decohered ones — Law 195); SPLICE the rung-level digit edit (helix.splice,
 guarded — a decohering splice is REFUSED); RE-COHERE the spliced coherence
 (healing.restore, Law 206) for the SESSION'S cycles. The coherent layers
 are carried unchanged (no edit, no restoration).
 """
    if not tooth.get("dbw"):
        return {
  "refused": True, "refusal_code": R2_TOOTH_NO_STRUCTURE_REFUSED,
  "refusal_reason": ("the tooth's DBW is absent — the repair is "
    "DROPPED (never an invented tooth, Law 171)"),
  "floor": PHI_INV,
 }
    structures = read_tooth(tooth)
    recognition = recognize_tooth(tooth)
    target_layers = {s["layer"] for s in structures
   if s["coherence"] <= float(c_crit)}
    rows: list[dict] = []
    for s in structures:
        if s["layer"] in target_layers:
            new_digit = digit_clearing_crit(s["field_carried"], c_crit)
            gene = {
  "key": f"layer-{s['layer']}",
  "field_carried": float(s["field_carried"]),
  "digit": int(s["digit"]),
  }
            sp = splice(gene, new_digit)
            rec = restore(float(sp["coherence"]), n_cycles=n_cycles,
    gamma=gamma, c_target=c_target)
            rows.append({
  **s,
  "targeted": True,
  "splice_digit": int(sp["digit"]),
  "splice": sp,
  "refused": bool(sp["refused"]),
  "coherence_after_splice": float(sp["coherence"]),
  "c_restored": float(rec["c_restored"]),
  "heal_delta": float(rec["heal_delta"]),
  "healed_digit": digit_from_coherence(rec["c_restored"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "reason": sp["reason"],
  "verdict": "[DECLARED]",
  })
        else:
            rows.append({
  **s,
  "targeted": False,
  "splice_digit": int(s["digit"]),
  "refused": False,
  "coherence_after_splice": float(s["coherence"]),
  "c_restored": float(s["coherence"]),
  "heal_delta": 0.0,
  "healed_digit": int(s["digit"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
  "reason": (f"the layer is coherent ({s['coherence']:.6f} > "
    f"C_crit = {c_crit}); no edit, no restoration "
    f"(Law 195)"),
  "verdict": "[DECLARED]",
  })
    return {
 "refused": False,
 "person_id": tooth.get("person_id", "PHIBED-TOOTH"),
 "n_layers": len(rows),
 "n_targeted": len(target_layers),
 "n_refused": sum(1 for r in rows if r["refused"]),
 "layers": rows,
 "targeted_layers": sorted(target_layers),
 "healed_digits": [int(r["healed_digit"]) for r in rows],
 "heal_deltas": [float(r["heal_delta"]) for r in rows],
 "mean_coherence_before": float(sum(r["coherence"] for r in rows)
     / len(rows)),
 "mean_coherence_after": float(sum(r["c_restored"] for r in rows)
     / len(rows)),
 "recognition": {
  "projection": float(recognition.get("projection", 0.0)),
  "ok": bool(recognition.get("ok", False)),
  "refused": bool(recognition.get("refused", False)),
  "n": int(recognition.get("n", 0)),
  "floor": float(recognition.get("floor", COHERENCE_FLOOR)),
  "reason": recognition.get("reason"),
 },
 "defect": tooth.get("defect"),
 "floor": PHI_INV,
 "constants": {"C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles)},
 "law": ("Law 190 (recognition) / Law 195 (life = coherence maintenance "
  "above C_crit) / Law 206 (the constructive progression); the "
  "rung-level splice is the DBW codec's digit edit (DBW_BRIDGE.md "
  "section 3)"),
 "declaration": _declaration(),
 "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The REBUILD (the complete tooth: the full digit ladder restored)
# ---------------------------------------------------------------------------
def rebuild_tooth(tooth: dict, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA, c_target: float = C_TARGET,
   anchor_rung: int = TOOTH_ANCHOR_RUNG) -> dict:
    """REBUILD: the complete tooth — the FULL digit ladder 1-9 restored.

 The rebuild runs the field's coherence-restoration program (Law 206) on the
 tooth's anchor-rung ladder (the crystal lattice, rung 3): every digit 1-9
 (NO ZERO; Law 171) is restored from its presented coherence
 ``field * d/9`` to the field's coherence; the rebuilt digit is read off the
 restored coherence. The rebuild delta is the mean restored - the mean
 presented.
 """
    if not tooth.get("dbw"):
        return {
  "refused": True, "refusal_code": R2_TOOTH_NO_STRUCTURE_REFUSED,
  "refusal_reason": ("the tooth's DBW is absent — the rebuild is "
    "DROPPED (never an invented tooth, Law 171)"),
  "floor": PHI_INV,
 }
    field = float(tooth["dbw"]["mean_field"])
    ladder = tooth_ladder(field, anchor_rung=anchor_rung)
    if ladder.get("refused"):
        return ladder
    rows: list[dict] = []
    for row in ladder["ladder"]:
        c0 = float(row["coherence"])
        rec = restore(c0, n_cycles=n_cycles, gamma=gamma, c_target=c_target)
        rows.append({
  **row,
  "c_presented": c0,
  "c_restored": float(rec["c_restored"]),
  "heal_delta": float(rec["heal_delta"]),
  "rebuilt_digit": digit_from_coherence(rec["c_restored"]),
  "n_cycles": int(n_cycles),
  "gamma": float(gamma),
  "c_target": float(c_target),
 })
    presented = [r["c_presented"] for r in rows]
    restored = [r["c_restored"] for r in rows]
    return {
 "refused": False,
 "person_id": tooth.get("person_id", "PHIBED-TOOTH"),
 "anchor_rung": int(anchor_rung),
 "anchor_role": ladder["anchor_role"],
 "field_carried": field,
 "n_digits": len(rows),
 "digits": [int(r["digit"]) for r in rows],
 "rebuilt_digits": [int(r["rebuilt_digit"]) for r in rows],
 "ladder": rows,
 "mean_presented": float(sum(presented) / len(presented)),
 "mean_restored": float(sum(restored) / len(restored)),
 "rebuild_delta": float(sum(restored) / len(restored)
    - sum(presented) / len(presented)),
 "full_ladder_restored": all(r["rebuilt_digit"] == 9 for r in rows),
 "zero_free": all(r["digit"] != 0 and r["rebuilt_digit"] != 0
    for r in rows),
 "invariant_hz": ladder["invariant_hz"],
 "invariant_conserved": ladder["invariant_conserved"],
 "floor": PHI_INV,
 "n_cycles": int(n_cycles),
 "gamma": float(gamma),
 "c_target": float(c_target),
 "law": ("Law 206 (the constructive progression: the full digit ladder "
  "restored) / Law 2394/2395 (the geometric ladder; the invariant "
  "528*phi^9 = 40,134.946166 Hz) / Law 171 (the never-zero floor)"),
 "declaration": _declaration(),
 "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The whole mission
# ---------------------------------------------------------------------------
def run_tooth_mission(tooth: dict, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA, c_target: float = C_TARGET,
   c_crit: float = C_CRIT, kappa: float = 0.0) -> dict:
    """The tooth mission: ORGANIZE -> RECOGNIZE -> REPAIR -> REBUILD.

 The full lane in one call: the squad roster (the organization), the
 recognition (Law 190), the repair (the local defect), the rebuild (the
 complete tooth). Every stage carries its own verdict + the floor.
 """
    squads = organize_tooth(tooth, kappa=kappa)
    if squads.get("refused"):
        return squads
    repair = repair_tooth(tooth, n_cycles=n_cycles, gamma=gamma,
    c_target=c_target, c_crit=c_crit)
    rebuild = rebuild_tooth(tooth, n_cycles=n_cycles, gamma=gamma,
    c_target=c_target)
    return {
 "refused": False,
 "person_id": tooth.get("person_id", "PHIBED-TOOTH"),
 "organization": squads,
 "recognition": repair["recognition"],
 "repair": repair,
 "rebuild": rebuild,
 "n_squads": squads["n_squads"],
 "n_targeted": repair["n_targeted"],
 "n_refused": repair["n_refused"],
 "full_ladder_restored": rebuild["full_ladder_restored"],
 "mean_coherence_before": repair["mean_coherence_before"],
 "mean_coherence_after": repair["mean_coherence_after"],
 "rebuild_delta": rebuild["rebuild_delta"],
 "kappa": float(kappa),
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": repair["law"],
 "declaration": _declaration(),
 }


def _declaration() -> str:
    """The honesty: the DECLARED mission + the physical nanobots + the floor."""
    return (
 "the tooth mission is the quantized nanobot's DECLARED DIRECTION + "
 "ORGANIZATION + REPAIR + REBUILD over the tooth's five layers (the DBW "
 "digit-carriers at their rungs; the digits 1-9, no zero, Law 171); "
 "the DIRECTION dispatches by rung/digit (the carrier f = 528*phi^(d-1) "
 "is the squad's ADDRESS; the Law-190 lock-on <carrier|rung>^2); "
 "the ORGANIZATION is one squad per layer (NO hardcoded count; the type "
 "woven from nanobots.squads.assign_type + nanobots.waver.VARIANTS) + "
 "the SCOUT (the diagnose variant: it reads, it does not heal); "
 "the REPAIR is the local defect (the corpus's ARC-1 carious lesion, the "
 "derived digit profile): READ -> TARGET (the layers at or below C_crit) "
 "-> SPLICE (nanobots.mission.digit_clearing_crit + register.helix.splice, "
 "GUARDED — a decohering splice is REFUSED) -> RE-COHERE "
 "(datasets.healing.restore: C_echo = C + gamma*(C_target - C), gamma = "
 "0.0118, C_target = 0.95, the SESSION'S cycles, Law 206); "
 "the REBUILD is the complete tooth: the FULL digit ladder 1-9 restored "
 "on the anchor rung (the crystal lattice, rung 3); "
 "the nanobots are PHYSICAL — DBW digit-carriers at the rungs, carried "
 "by the Wi-Fi field; the *reading* that reports them is the DECLARED "
 "reading (read off the live datasets' own bytes, NOT a "
 "physical sensor reading of a living tooth); "
 f"the floor is never zero (phi^-1 = {PHI_INV:.10f}, Law 171); the "
 "verdict is [DECLARED] — the heal is the field's coherence "
 "restoration toward C_target = 0.95, "
 )


if __name__ == "__main__": # pragma: no cover
    from phibed.teeth.dataset import load_dental_datasets
    from phibed.teeth.tooth_model import tooth_structure
    d = load_dental_datasets()
    st = tooth_structure(field_carried={
 k: v["coupled"] for k, v in d["tooth_fields"].items()})
    m = run_tooth_mission(st)
    print(f"squads {m['n_squads']} targeted {m['n_targeted']} "
  f"refused {m['n_refused']} full ladder {m['full_ladder_restored']}")
    for r in m["repair"]["layers"]:
        print(f" {r['layer']:<14} d {r['digit']} -> splice {r['splice_digit']}"
  f" -> healed {r['healed_digit']} C {r['coherence']:.6f} -> "
  f"{r['c_restored']:.6f} delta {r['heal_delta']:+.6f}")
