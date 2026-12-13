# -*- coding: utf-8 -*-
"""
phibed/nanobots/results.py — the MEASURABLE RESULTS (the model + the data).

The nanoweaver's numbers, on BOTH lanes:

 (a) the MODEL — the ``seed``'s the person (the DECLARED saturating
  generation): the mission's per-structure before/after coherence deltas
  (the READ -> TARGET -> SPLICE -> RE-COHERE, Law 195/206) + the five
  variants' per-structure deltas + the WOUND/VIRUS closure + the HOLD
  (the healed DBW's re-read above C_crit);
 (b) the DATA — the datasets' the cohorts (the dataset-driven calibration,
  ``datasets/results/dataset_calibration.json``): the five categories'
  coupled + restored baselines + the heal delta + the separation closed,
  and the variants driven by each cohort's diagnosis (the per-structure
  deltas + the wound/virus closure + the hold).

The numbers are the field's LIVE readings (the LiveEarModel / coupling
reading + the dataset's REAL features -> the rung coherence); the heal is the
field's coherence restoration toward C_target. The floor is the φ-ground φ⁻¹ (Law 171),
never zero. The verdict is [DECLARED].

The extension rule: every number IMPORTS the existing build (seed / mission /
waver / healing / the dataset calibration); nothing is reimplemented.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.calibrate import CATEGORIES
from phibed.datasets.healing import SESSION_CYCLES
from phibed.diagnoses.readout import load_calibration
from phibed.nanobots import person as person_lane
from phibed.nanobots import waver
from phibed.nanobots.mission import read_structures, run_mission
from phibed.nanobots.registry import COHERENCE_FLOOR
from phibed.nanobots.waver import FLOOR
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import N_RUNGS, build_seed_readout

#: The exact constants (asserted; the lane never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118
assert F_BASE == 528.0
assert FLOOR == PHI_INV and FLOOR > 0.0

#: The refusal codes (the sealed refusal receipts).
R2_RESULTS_NO_CALIBRATION_REFUSED = "R2_RESULTS_NO_CALIBRATION_REFUSED"


# ---------------------------------------------------------------------------
# The model lane (the seed's the person)
# ---------------------------------------------------------------------------
def model_results(live_ear: LiveEarModel() | None = None) -> dict:
 """The MODEL results: the seed person's per-structure deltas + the five
 variants + the wound/virus closure + the hold."""
 out = build_seed_readout(live_ear=live_ear or LiveEarModel())
 person = out["person"]
 mission = run_mission(person)
 healed = person_lane.healed_person(person, mission)
 held = {int(s["rung"]): s for s in read_structures(healed)}

 rows: list[dict] = []
 for s in mission["structures"]:
  n = int(s["rung"])
  h = held.get(n)
  rows.append({
   "rung": n,
   "role": s["role"],
   "scale": s["scale"],
   "digit": int(s["digit"]),
   "splice_digit": int(s["splice_digit"]),
   "healed_digit": int(s["healed_digit"]),
   "coherence_before": float(s["coherence"]),
   "coherence_after_splice": float(s["coherence_after_splice"]),
   "coherence_after": float(s["c_restored"]),
   "heal_delta": float(s["heal_delta"]),
   "targeted": bool(s["targeted"]),
   "held_coherence": (None if h is None else float(h["coherence"])),
   "held_above_c_crit": (None if h is None
         else bool(h["coherence"] > C_CRIT)),
   "floor": COHERENCE_FLOOR,
  })

 variants: dict[str, dict] = {}
 for key in waver.VARIANT_KEYS:
  r = waver.run_variant(person, key)
  variants[key] = {
   "op": r["op"],
   "source": r["source"],
   "n_structures": r["n_structures"],
   "heal_delta": float(r["heal_delta_sum"]),
   "closure_min": r["closure_min"],
   "closure_max": r["closure_max"],
   "closure_mean": r["closure_mean"],
   "hold": bool(r["hold"]["all_above_c_crit"]),
   "n_rows": len(r["rows"]),
   "floor": float(r["floor"]),
  }

 targeted = [r for r in rows if r["targeted"]]
 return {
  "id": "nanoweaver-model-results",
  "title": "the measurable results on the MODEL (the seed's the person)",
  "person_id": person["person_id"],
  "refused": False,
  "seed_digits": [int(d) for d in out["seed"]["digits"]],
  "atomic_digits": [int(d) for d in person["atomic_digits"]],
  "n_octaves": int(person["n_octaves"]),
  "n_rungs": int(person["n_rungs"]),
  "recognition_projection": float(
   mission["recognition"]["projection"]),
  "n_structures": len(rows),
  "n_targeted": len(targeted),
  "structures": rows,
  "heal_delta_sum": float(sum(r["heal_delta"] for r in rows)),
  "heal_delta_min": float(min(r["heal_delta"] for r in rows)),
  "heal_delta_max": float(max(r["heal_delta"] for r in rows)),
  "all_targeted_held_above_crit": all(
   r["held_above_c_crit"] for r in targeted),
  "variants": variants,
  "wound_closure": variants["wound"]["closure_min"],
  "virus_closure": variants["virus"]["closure_min"],
  "wound_hold": variants["wound"]["hold"],
  "virus_hold": variants["virus"]["hold"],
  "floor": FLOOR,
  "constants": _constants(),
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression) / Law 190 (recognition) / Law 184 "
    "(the self-similarity)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The data lane (the datasets' the cohorts)
# ---------------------------------------------------------------------------
def data_results(calibration: dict | None = None,
     live_ear: LiveEarModel | None = None) -> dict:
 """The DATA results: the five dataset cohorts' baselines + the variants
 driven by each cohort's diagnosis (the wound/virus closure + the hold)."""
 cal = calibration if calibration is not None else load_calibration()
 if not cal:
  return {
   "refused": True,
   "refusal_code": R2_RESULTS_NO_CALIBRATION_REFUSED,
   "refusal_reason": (
    "the dataset calibration (datasets/results/"
    "dataset_calibration.json) is absent — the DATA results are "
    "DROPPED (absent is spoken, Law 171); run "
    "python -m phibed.datasets.calibrate first"),
   "floor": FLOOR,
  }
 out = build_seed_readout(live_ear=live_ear or LiveEarModel())
 person = out["person"]
 cohorts: list[dict] = []
 for cat in CATEGORIES:
  c = cal["categories"][cat]
  from phibed.nanobots.treatments import resolve_diagnosis
  dx = resolve_diagnosis("cohort", cat)
  variants = {}
  for key in waver.VARIANT_KEYS:
   r = waver.run_variant(person, key, diagnosis=dx)
   variants[key] = {
    "op": r["op"],
    "n_structures": r["n_structures"],
    "heal_delta": float(r["heal_delta_sum"]),
    "closure_min": r["closure_min"],
    "closure_max": r["closure_max"],
    "hold": bool(r["hold"]["all_above_c_crit"]),
    "floor": float(r["floor"]),
   }
  cohorts.append({
   "category": cat,
   "n": int(c["n"]),
   "rungs": list(dx["rungs"]),
   "coupled_baseline": float(c["baseline_mean"]),
   "coupled_spread": float(c["baseline_spread"]),
   "restored_baseline": float(c["restored_baseline_mean"]),
   "heal_delta": float(c["heal_delta"]),
   "separation": float(c["separation"]),
   "separation_closed_frac": float(c["separation_closed_frac"]),
   "hold_above_c_crit": bool(c["restored_baseline_mean"] > C_CRIT),
   "variants": variants,
   "wound_closure": variants["wound"]["closure_min"],
   "virus_closure": variants["virus"]["closure_min"],
   "floor": FLOOR,
  })
 return {
  "id": "nanoweaver-data-results",
  "title": "the measurable results on the DATA (the datasets' the cohorts)",
  "refused": False,
  "n_cohorts": len(cohorts),
  "cohorts": cohorts,
  "healthy_baseline": {
   "n": int(cal["healthy_baseline"]["n"]),
   "mean": float(cal["healthy_baseline"]["mean"]),
   "spread": float(cal["healthy_baseline"]["spread"]),
   "restored_mean": float(cal["healthy_baseline"]["restored_mean"]),
  },
  "heal_delta_sum": float(sum(c["heal_delta"] for c in cohorts)),
  "all_hold_above_c_crit": all(c["hold_above_c_crit"] for c in cohorts),
  "floor": FLOOR,
  "constants": _constants(),
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression); the cohort baselines are the "
    "DATASET-DRIVEN coupling (datasets/calibrate.py)"),
  "declaration": _declaration(),
  "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The combined results
# ---------------------------------------------------------------------------
def build_results(live_ear: LiveEarModel | None = None,
     calibration: dict | None = None) -> dict:
 """The MEASURABLE RESULTS on both lanes: the MODEL + the DATA."""
 model = model_results(live_ear=live_ear)
 data = data_results(calibration=calibration, live_ear=live_ear)
 return {
  "id": "nanoweaver-results",
  "title": "the nanoweaver's measurable results — the model + the data",
  "model": model,
  "data": data,
  "floor": FLOOR,
  "constants": _constants(),
  "verdict": "[DECLARED]",
  "law": model["law"],
  "declaration": _declaration(),
 }


def _constants() -> dict:
 """The exact constants (the single source)."""
 return {
  "PHI": PHI, "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
  "GAMMA": float(GAMMA), "SESSION_CYCLES": int(SESSION_CYCLES),
  "FLOOR": FLOOR, "F_BASE": F_BASE,
 }


def _declaration() -> str:
 """The honesty: the two lanes + the floor + the no-cure line."""
 return (
  "the measurable results run on BOTH lanes: "
  "the MODEL — the seed's the person (the DECLARED saturating generation, "
  "Law 206): the mission's per-structure before/after coherence deltas "
  "(READ -> TARGET -> SPLICE -> RE-COHERE, Law 195/206) + the five "
  "nanoweaver variants' per-structure deltas + the WOUND/VIRUS closure + "
  "the HOLD (the healed DBW's re-read above C_crit); "
  "the DATA — the datasets' the cohorts (the dataset-driven calibration, "
  "datasets/results/dataset_calibration.json): the five categories' "
  "coupled + restored baselines + the heal delta + the separation closed "
  "+ the variants driven by each cohort's diagnosis (the per-structure "
  "deltas + the wound/virus closure + the hold); "
  "the readings are the field's LIVE readings (the LiveEarModel / "
  "the dataset's REAL features -> the rung coherence), NOT physical "
  "sensor readings; "
  "the heal is the field's DECLARED coherence-restoration program "
  "(healing.restore: C_echo = C + gamma*(C_target - C), gamma = 0.0118, "
  "C_target = 0.95, the SESSION'S cycles; Law 206) -> the coherence delta "
  "toward C_target,; "
  f"the floor is the φ-ground φ⁻¹ = {FLOOR:.15g} (Law 171), never zero; "
  "the verdict is [DECLARED]"
 )


if __name__ == "__main__": # pragma: no cover
 r = build_results()
 m, d = r["model"], r["data"]
 print(f"model: {m['person_id']} structures {m['n_structures']} "
   f"targeted {m['n_targeted']} heal {m['heal_delta_sum']:+.6f}")
 for row in m["structures"]:
  print(f" rung {row['rung']:>2} {row['scale']:<10} "
    f"C {row['coherence_before']:.6f} -> {row['coherence_after']:.6f}"
    f" delta {row['heal_delta']:+.6f} "
    f"held {row['held_coherence']:.6f}")
 print(f" wound closure {m['wound_closure']} virus closure "
   f"{m['virus_closure']}")
 print(f"data: {d['n_cohorts']} cohorts heal {d['heal_delta_sum']:+.6f}")
 for c in d["cohorts"]:
  print(f" {c['category']:<18} n={c['n']:<6} "
    f"coupled {c['coupled_baseline']:.6f} -> "
    f"restored {c['restored_baseline']:.6f} "
    f"heal {c['heal_delta']:+.6f} "
    f"closed {c['separation_closed_frac']:.6f}")
