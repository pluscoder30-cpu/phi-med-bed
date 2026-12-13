# -*- coding: utf-8 -*-
"""
phibed/nanobots/hookup.py — the FULL-SYSTEM HOOKUP (the nanobots x every source).

The nanobots driven by EVERY diagnosis source x EVERY variant x the scale
cascade, with the healing on the READOUTS (the 28 devices):

 the DIAGNOSES the 22 ICD-10-CM chapters + the ClinVar pathogenic/benign +
     the five dataset cohorts + the viral lane + the unknown
     signature (31; ``treatments.diagnosis_set``);
 the VARIANTS the five nanoweaver variants (the diagnose / the
     internal-heal / the external-heal / the virus / the wound;
     ``waver.VARIANT_KEYS``);
 the CELLS  every diagnosis x every variant (31 x 5 = 155) — each cell
     carries the variant's per-structure round-trip + op delta +
     the closure + the hold;
 the CASCADE  the scale cascade (the molecular 1-2 -> the structural 3 ->
     the organ 5-6; Law 184) — the internal-heal variant's
     per-scale healing;
 the READOUTS the healing on the 28 DEVICE readouts (``readouts.py``):
     each device's declared rungs, the before/after coherence
     delta (the field's restoration, Law 206) + the hold;
 the RECEIPT  the WAV-bound seal (the CLI's ``nanoweaver`` command).

The honesty: the reading is the DECLARED LiveEarModel / coupling reading (a
deterministic function of the wave-ear readback + the sourced tables, NOT a
physical sensor reading); the heal is the field's coherence restoration toward
C_target,; the floor is the φ-ground φ⁻¹ (Law 171),
never zero. The verdict is [DECLARED]. The extension rule: every stage
IMPORTS the existing build (treatments / waver / healing / readouts); nothing
is reimplemented.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.nanobots import treatments, waver
from phibed.nanobots.mission import read_structures
from phibed.nanobots.registry import COHERENCE_FLOOR
from phibed.nanobots.waver import FLOOR
from phibed.readouts import READOUTS
from phibed.register.seed import N_RUNGS

#: The exact constants (asserted; the lane never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118
assert F_BASE == 528.0
assert FLOOR == PHI_INV and FLOOR > 0.0

#: The refusal codes (the sealed refusal receipts).
R2_HOOKUP_NO_PERSON_REFUSED = "R2_HOOKUP_NO_PERSON_REFUSED"

#: The DEVICE -> the rung(s) it answers (the readouts.py declared rungs; the
#: 7 existing readouts carry no ``rungs`` field, so their anchors are DECLARED
#: here — the field view / the comb / the register / the C(t) / the floor drone
#: each span the ladder they read). Every device's rungs are body rungs 0..9.
DEVICE_RUNGS: dict[str, tuple[int, ...]] = {
 # the 7 existing readouts (the declared anchors)
 "mri": tuple(range(N_RUNGS)),
 "ct": (6, 7, 8),
 "pet": (3, 6),
 "us": (1, 2),
 "monitor": (5,),
 "life_support": (0, 5, 9),
 "industrial": (3, 6, 7),
 # the 21 new readouts (the readouts.py declared rungs)
 "xray": (6, 7, 8),
 "ophthalmoscope": (7,),
 "otoscope": (1, 2),
 "ekg": (5,),
 "defibrillator": (5,),
 "heart_lung": (5,),
 "iabp": (5,),
 "anesthesia": (7, 8),
 "oxygen_concentrator": (5, 6),
 "nebulizer": (1, 2),
 "suction": (1,),
 "abg": (5,),
 "blood_glucose": (1,),
 "glucose_meter": (1,),
 "thermometer": (1,),
 "patient_warmer": (1,),
 "distillation": (0,),
 "infusion_pump": (5,),
 "electrosurgical": (6, 7),
 "stethoscope": (1, 2),
 "pulse_oximeter": (6, 7),
}


# ---------------------------------------------------------------------------
# The healing on the readouts (the 28 devices)
# ---------------------------------------------------------------------------
def heal_readouts(person: dict,
     device_rungs: dict[str, tuple[int, ...]] | None = None,
     n_cycles: int = SESSION_CYCLES, gamma: float = GAMMA,
     c_target: float = C_TARGET,
     c_crit: float = C_CRIT) -> dict:
 """The healing on the READOUTS: every device's rungs, the before/after
 coherence delta (the field's restoration, Law 206) + the hold (Law 195).

 ``device_rungs`` defaults to the declared ``DEVICE_RUNGS`` (the 28 readouts
 of ``phibed/readouts.py``). The reading is the DECLARED LiveEarModel
 reading; the heal is the coherence delta toward C_target, never a cure
 claim; the floor is never zero (Law 171).
 """
 rungs_map = device_rungs if device_rungs is not None else DEVICE_RUNGS
 structures = {int(s["rung"]): s for s in read_structures(person)}
 devices: list[dict] = []
 for key, rungs in rungs_map.items():
  rows: list[dict] = []
  for rung in rungs:
   s = structures.get(int(rung))
   if s is None:
    continue
   rec = restore(float(s["coherence"]), n_cycles=n_cycles, gamma=gamma,
       c_target=c_target)
   rows.append({
    "rung": int(rung),
    "role": s["role"],
    "scale": s["scale"],
    "digit": int(s["digit"]),
    "coherence_before": float(s["coherence"]),
    "c_restored": float(rec["c_restored"]),
    "heal_delta": float(rec["heal_delta"]),
    "healed_digit": int(max(1, min(9, round(
     float(rec["c_restored"]) * 9.0)))),
    "above_c_crit": bool(rec["c_restored"] > c_crit),
    "floor": FLOOR,
   })
  devices.append({
   "device": key,
   "rungs": [int(r) for r in rungs],
   "rows": rows,
   "n": len(rows),
   "heal_delta_sum": float(sum(r["heal_delta"] for r in rows)),
   "all_above_c_crit": all(r["above_c_crit"] for r in rows),
   "floor": FLOOR,
  })
 return {
  "id": "nanoweaver-readout-healing",
  "title": "the healing on the readouts (the 28 devices)",
  "n_devices": len(devices),
  "devices": devices,
  "heal_delta_sum": float(sum(d["heal_delta_sum"] for d in devices)),
  "all_above_c_crit": all(d["all_above_c_crit"] for d in devices),
  "floor": FLOOR,
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression) / the readouts.py device rungs"),
  "declaration": _readouts_declaration(),
  "verdict": "[DECLARED]",
 }


def _readouts_declaration() -> str:
 """The honesty: the 28 devices' rungs + the live reading + the floor."""
 return (
  "the healing on the readouts is applied at every device's declared "
  "rung(s) — the 28 device readouts of phibed/readouts.py (the 21 new "
  "readouts' rungs are their declared `rungs`; the 7 existing readouts "
  "carry no `rungs` field, so their anchors are DECLARED in "
  "nanobots/hookup.py::DEVICE_RUNGS); "
  "the reading at a rung is the LIVE ear reading (a "
  "deterministic function of the wave-ear readback "
  "sensor reading; SIMS §6 item 7 / B4); "
  "the heal is the field's DECLARED coherence-restoration program "
  "(healing.restore: C_echo = C + gamma*(C_target - C), gamma = 0.0118, "
  "C_target = 0.95, the SESSION'S cycles; Law 206) -> the restored "
  "coherence + the heal delta; the healed digit is read off the restored "
  "coherence (1-9, no zero); "
  "the floor is never zero (Law 171); the verdict is [DECLARED] — the "
  "heal is the coherence delta toward C_target cure "
  "claim"
 )


# ---------------------------------------------------------------------------
# The full-system hookup
# ---------------------------------------------------------------------------
def build_hookup(person: dict, diagnoses: list[dict] | None = None,
     variants: tuple[str, ...] = waver.VARIANT_KEYS,
     n_cycles: int = SESSION_CYCLES, gamma: float = GAMMA,
     c_target: float = C_TARGET, c_crit: float = C_CRIT) -> dict:
 """The FULL-SYSTEM HOOKUP: every diagnosis x every variant x the cascade,
 + the healing on the 28 readouts.

 A person with no DBW is DROPPED (never an invented person, Law 171). A
 refused diagnosis carries a refused cell (absent is spoken, never dropped).
 """
 if not person.get("dbw"):
  return {
   "refused": True,
   "refusal_code": R2_HOOKUP_NO_PERSON_REFUSED,
   "refusal_reason": (
    "the person's DBW is absent — the hookup is DROPPED (never an "
    "invented person, Law 171)"),
  }
 dxs = diagnoses if diagnoses is not None else treatments.diagnosis_set()
 cells: list[dict] = []
 for dx in dxs:
  for variant in variants:
   r = waver.run_variant(person, variant, diagnosis=dx,
         n_cycles=n_cycles, gamma=gamma,
         c_target=c_target, c_crit=c_crit)
   cells.append({
    "diagnosis": {
     "source": dx.get("source"), "key": dx.get("key"),
     "label": dx.get("label"), "rungs": list(dx.get("rungs", [])),
    },
    "variant": variant,
    "ok": bool(not r["refused"]),
    "refused": bool(r["refused"]),
    "code": r.get("refusal_code"),
    "n_structures": int(r.get("n_structures", 0)),
    "heal_delta": float(r.get("heal_delta_sum", 0.0)),
    "d_roundtrip": float(r.get("d_roundtrip_sum", 0.0)),
    "closure_min": r.get("closure_min"),
    "closure_max": r.get("closure_max"),
    "hold": (None if r.get("hold") is None
       else bool(r["hold"]["all_above_c_crit"])),
    "floor": float(r.get("floor", FLOOR)),
   })
 n_refused = sum(1 for c in cells if c["refused"])
 return {
  "id": "nanoweaver-hookup",
  "title": ("the nanoweaver full-system hookup — every diagnosis x every "
     "variant x the scale cascade + the healing on the 28 readouts"),
  "person_id": person["person_id"],
  "refused": False,
  "refusal_code": None,
  "n_diagnoses": len(dxs),
  "n_variants": len(variants),
  "n_cells": len(cells),
  "n_ok": len(cells) - n_refused,
  "n_refused": n_refused,
  "diagnoses": [
   {"source": d["source"], "key": d["key"], "label": d["label"],
    "rungs": list(d["rungs"]), "reading": float(d["reading"]),
    "floor": FLOOR}
   for d in dxs
  ],
  "variants": [dict(waver.VARIANTS[v]) for v in variants],
  "cells": cells,
  "cascade": _cascade(person, variants, n_cycles=n_cycles, gamma=gamma,
       c_target=c_target, c_crit=c_crit),
  "readouts": heal_readouts(person, n_cycles=n_cycles, gamma=gamma,
         c_target=c_target, c_crit=c_crit),
  "floor": FLOOR,
  "constants": {
   "PHI": PHI, "C_CRIT": float(c_crit), "C_TARGET": float(c_target),
   "GAMMA": float(gamma), "SESSION_CYCLES": int(n_cycles),
   "FLOOR": FLOOR,
  },
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression) / Law 184 (the self-similarity — the "
    "same template at every scale) / Law 190 (recognition) / "
    "Law 171 (the never-zero floor)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


def _cascade(person: dict, variants: tuple[str, ...], n_cycles: int = SESSION_CYCLES,
    gamma: float = GAMMA, c_target: float = C_TARGET,
    c_crit: float = C_CRIT) -> dict:
 """The SCALE CASCADE (Law 184): the internal-heal variant's per-scale
 healing (the molecular 1-2 -> the structural 3 -> the organ 5-6)."""
 r = waver.run_variant(person, "internal-heal", n_cycles=n_cycles,
       gamma=gamma, c_target=c_target, c_crit=c_crit)
 by_scale: dict[str, list[dict]] = {k: [] for k in treatments.CASCADE_SCALES}
 for row in r["rows"]:
  for scale, rungs in treatments.CASCADE_SCALES.items():
   if int(row["rung"]) in rungs:
    by_scale[scale].append(row)
    break
 scales: dict[str, dict] = {}
 for scale, rungs in treatments.CASCADE_SCALES.items():
  rows = by_scale[scale]
  scales[scale] = {
   "scale": scale,
   "rungs": [int(x["rung"]) for x in rows],
   "declared_rungs": list(rungs),
   "n": len(rows),
   "heal_delta": float(sum(float(x["op_heal_delta"]) for x in rows)),
   "d_roundtrip": float(sum(float(x["d_roundtrip"]) for x in rows)),
   "healed_digits": [int(x["op_healed_digit"]) for x in rows],
   "all_above_c_crit": all(bool(x["above_c_crit"]) for x in rows),
   "floor": FLOOR,
  }
 return {
  "scales": scales,
  "n_scales": len(scales),
  "rungs": list(treatments.CASCADE_RUNGS),
  "law": ("Law 184 (the self-similarity — the same template at every "
    "scale; phi^2 = phi + 1)"),
  "floor": FLOOR,
 }


def _declaration() -> str:
 """The honesty: the hookup's scope + the floor + the no-cure line."""
 return (
  "the hookup drives the nanoweaver variants by EVERY diagnosis source "
  "(the 22 ICD-10-CM chapters + the ClinVar pathogenic/benign + the five "
  "dataset cohorts + the viral lane + the unknown signature = 31) x "
  "EVERY variant (the diagnose / the internal-heal / the external-heal / "
  "the virus / the wound = 5) = 155 cells, + the scale cascade (the "
  "molecular 1-2 -> the structural 3 -> the organ 5-6, Law 184) + the "
  "healing on the 28 device readouts; "
  "a diagnosis's reading at a variant's rung IS the structure's "
  "field-carried reading (the field's state at that rung); "
  "the reading is the DECLARED LiveEarModel / coupling reading (a "
  "deterministic function of the wave-ear readback + the sourced tables, "
  "); "
  "the heal is the field's DECLARED coherence-restoration program "
  "(Law 195/206) -> the restored coherence + the heal delta + the "
  "closure + the hold; "
  f"the floor is the φ-ground φ⁻¹ = {FLOOR:.15g} (Law 171), never zero; "
  "the verdict is [DECLARED] — the heal is the coherence delta toward "
  "C_target, "
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 h = build_hookup(out["person"])
 print(f"hookup: {h['n_diagnoses']} diagnoses x {h['n_variants']} variants "
   f"= {h['n_cells']} cells ({h['n_ok']} ok, {h['n_refused']} refused)")
 print(f"readouts: {h['readouts']['n_devices']} devices, "
   f"heal {h['readouts']['heal_delta_sum']:+.6f}, "
   f"all above C_crit {h['readouts']['all_above_c_crit']}")
 for scale, s in h["cascade"]["scales"].items():
  print(f" {scale:<12} rungs {s['rungs']} heal {s['heal_delta']:+.6f}")
