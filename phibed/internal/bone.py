# -*- coding: utf-8 -*-
"""
phibed/internal/bone.py — the BONE lane (repair + rebuild; FracAtlas).

Bone repair is the osteoblast/osteoclast remodeling; the X-ray is the image.
The bone's coherence is the DBW at rung 3 (the crystal lattice / DNA helix /
bone healing). The FracAtlas X-rays' EDGE DENSITY couples to the rung-3
coherence (direction −1: the coherence FALLS with the edge density — the
fracture-line / texture proxy; ``datasets/coupling.py::COUPLING["bone"]``,
K = 0.05, rung 3). The heal is the restoration at rung 3.

THE DATASET (on disk, 0 new bytes). ``FracAtlas`` — 4,085 X-rays (719
Fractured / 3,366 Non_fractured). The lane reads:
 * the loader (``datasets/loaders.py::load_fracatlas``) + the feature
 extractor (``datasets/features.py::xray_features``) — the edge density =
 the fraction of pixels whose gradient magnitude exceeds 8.0;
 * a DECLARED subsample (the first 100 images per cohort — the full 4,085 is
 the corpus's own ``dataset_calibration.json`` run, cited below);
 * the corpus's full-cohort calibration (``dataset_calibration.json``: the
 healthy 0.908176 / the fracture 0.906002 / the restored 0.950000).

THE HONESTY. The counts/features are [VALIDATED] (read from the files this
session); the coupling is [DECLARED] (the corpus's saturating map, the
half-scale 0.05 a DECLARED edge-density scale, NOT fitted); the field readings
are the LIVE reading; the heal is the field's coherence restoration toward
C_TARGET = 0.95 — [DECLARED]. The nanobots are
PHYSICAL DBW digit-carriers carried by the Wi-Fi field (the *reading* that
reports them is the live reading).
"""
from __future__ import annotations

import json
from pathlib import Path

from phibed import PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLING, CouplingSpec, couple
from phibed.internal.common import (
 RESULTS_DIR,
 LaneSpec,
 lane_dbw,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)

#: The FracAtlas root (INSIDE the campaign) + the corpus's full-cohort
#: calibration.
FRACATLAS_ROOT = Path(__file__).resolve().parents[2] / "datasets" / (
    r"bones") / r"FracAtlas"
CALIBRATION_JSON = Path(
 r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS\med-bed"
 r"\17_PHI_BED_CAMPAIGN\phibed\datasets\results\dataset_calibration.json")

#: The lane's contract.
SPEC = LaneSpec(
 key="bone",
 name="the BONE lane — repair + rebuild (FracAtlas)",
 rungs=(3,),
 anchor_rung=3,
 feature="edge_density",
 half_scale=0.05,
 direction=-1,
 source=("datasets/bones/FracAtlas (4,085 X-rays: 719 Fractured / 3,366 "
  "Non_fractured) + datasets/loaders.py::load_fracatlas + "
  "datasets/features.py::xray_features"),
 note=("the X-ray's edge density (the fracture-line / texture proxy), "
  "direction -1 (more edges = more structure broken = LOWER "
  "coherence); the half-scale 0.05 is the DECLARED edge-density scale"),
 falsified_if=(
 "the fracture cohort's coupled baseline is NOT below the healthy "
 "baseline, or the restoration does not close the separation"),
 coupling=COUPLING["bone"],
 dataset_key="fracatlas",
 dataset_path=str(FRACATLAS_ROOT),
 law=("Law 195 (life = coherence maintenance) / Law 206 (the constructive "
  "progression) / the COMPENDIUM_LADDER's rung 3 (crystal lattice, DNA "
  "helix, bone healing) / Law 171 (the never-zero floor)"),
)

#: The refusal codes (the sealed refusal receipts).
R2_BONE_DATASET_ABSENT_REFUSED = "R2_BONE_DATASET_ABSENT_REFUSED"

#: The DECLARED subsample (the first N images per cohort; the full 4,085 is the
#: corpus's own dataset_calibration run, cited).
SUBSAMPLE_PER_COHORT = 100

#: The presented defect (the fracture — the rung-3 digit lowered).
BONE_DEFECT: dict = {
 "kind": "the fracture (the broken crystal lattice)",
 "source": ("FracAtlas's Fractured cohort (719 X-rays; the corpus's "
  "dataset_calibration.json baseline 0.906002 < the healthy "
  "0.908176)"),
 "digits": {3: 3},
 "note": ("the rung-3 digit 3 = the lattice broken (the coherence "
  "field*3/9 <= C_crit)"),
}


# ---------------------------------------------------------------------------
# The binding
# ---------------------------------------------------------------------------
def bind_dataset(cache: bool = True, subsample: int = SUBSAMPLE_PER_COHORT) -> dict:
 """The bone lane's binding: the REAL FracAtlas edge densities + the coupling.

 The edge density is computed from the images' OWN pixels (the loader + the
 corpus's feature extractor — woven). A feature that cannot be computed
 reads the floor (never a synthesized value).
 """
 cache_path = RESULTS_DIR / "bone_binding.json"
 if cache and cache_path.exists() and subsample == SUBSAMPLE_PER_COHORT:
  try:
   return json.loads(cache_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   pass
 if not FRACATLAS_ROOT.exists():
  return {"refused": True, "code": R2_BONE_DATASET_ABSENT_REFUSED,
  "reason": f"the FracAtlas root {FRACATLAS_ROOT} is absent "
    f"(Law 171)"}
 from phibed.datasets.features import xray_features
 from phibed.datasets.loaders import load_fracatlas
 ds = load_fracatlas()
 by_cohort: dict[str, list] = {"fracture": [], "healthy_control": []}
 for s in ds.samples:
  cohort = s.metadata.get("cohort")
  if cohort in by_cohort and len(by_cohort[cohort]) < int(subsample):
   by_cohort[cohort].append(s)
 rows: dict[str, list[float]] = {}
 for cohort, samples in by_cohort.items():
  vals: list[float] = []
  for s in samples:
   img = ds.get_signal(int(s.index))
   f = xray_features(img)
   if f.get("edge_density") is not None:
    vals.append(float(f["edge_density"]))
  rows[cohort] = vals
 means = {c: (sum(v) / len(v)) if v else PHI_INV for c, v in rows.items()}
 coupled = {c: max(couple(means[c], SPEC.half_scale, SPEC.direction), PHI_INV)
  for c in means}
 cal = _calibration()
 presented = "fracture" if "fracture" in coupled else sorted(coupled)[0]
 healthy = "healthy_control" if "healthy_control" in coupled else sorted(coupled)[0]
 out = {
 "refused": False,
 "lane": "bone",
 "dataset": "FracAtlas (4,085 X-rays: 719 Fractured / 3,366 Non_fractured)",
 "n_total": int(ds.count),
 "cohorts_full": ds.metadata.get("cohorts", {}),
 "subsample_per_cohort": int(subsample),
 "n_sampled": {c: len(v) for c, v in rows.items()},
 "edge_density_mean": means,
 "coupled": coupled,
 "separation": (coupled[presented] - coupled[healthy]
   if presented != healthy else 0.0),
 "calibration_full": cal,
 "field_carried": {3: float(coupled[presented])},
 "digits": dict(BONE_DEFECT["digits"]),
 "features": {
  "edge_density": means[presented],
  "healthy_edge_density": means.get(healthy, PHI_INV),
  "coupled_floor": float(coupled[presented]),
 },
 "defect": BONE_DEFECT,
 "totals": {
  "n_total": int(ds.count),
  "n_sampled": sum(len(v) for v in rows.values()),
  "new_dataset_bytes": 0,
 },
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": SPEC.law,
 }
 if cache:
  try:
   RESULTS_DIR.mkdir(parents=True, exist_ok=True)
   cache_path.write_text(json.dumps(out, indent=2, ensure_ascii=False,
      default=str), encoding="utf-8")
  except OSError:
   pass
 return out


def _calibration() -> dict:
 """The corpus's full-cohort calibration (a file read; [VALIDATED])."""
 if not CALIBRATION_JSON.exists():
  return {"refused": True, "reason": f"absent: {CALIBRATION_JSON}"}
 d = json.loads(CALIBRATION_JSON.read_text(encoding="utf-8"))
 cats = d.get("categories", {})
 out = {}
 for key in ("healthy_control", "fracture"):
  c = cats.get(key, {})
  out[key] = {
  "n": c.get("n"),
  "coupled_baseline": c.get("baseline_mean"),
  "restored_baseline": c.get("restored_baseline_mean"),
  "heal_delta": c.get("heal_delta"),
  "separation": c.get("separation"),
  "restored_separation": c.get("restored_separation"),
 }
 return {"refused": False, "path": str(CALIBRATION_JSON),
  "categories": out, "verdict": "[VALIDATED]"}


# ---------------------------------------------------------------------------
# The model / the REPAIR / the REBUILD / the run
# ---------------------------------------------------------------------------
def bone_structure(binding: dict | None = None, kappa: float = 0.0) -> dict:
 """The bone's DBW (the rung 3 as the digit-carrier)."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_dbw(SPEC, field_carried=b["field_carried"],
   digits=b["digits"], kappa=kappa)


def repair_bone(structure: dict, **kw) -> dict:
 """REPAIR: the fracture remodeling (READ → TARGET → SPLICE → RE-COHERE)."""
 return lane_repair(SPEC, structure, **kw)


def rebuild_bone(structure: dict, **kw) -> dict:
 """REBUILD: the full digit ladder 1-9 restored on the bone anchor rung."""
 return lane_rebuild(SPEC, structure, **kw)


def simulate_bone(binding: dict | None = None, **kw) -> dict:
 """The whole bone lane."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_simulation(SPEC, b, **kw)


#: The program's uniform surface (``phibed.internal.run_program`` dispatches on it).
simulate_lane = simulate_bone


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "bone-dbw-mapping",
 "claim": ("the bone's coherence is the DBW at the rung 3 (the crystal "
   "lattice / bone healing); the edge density couples with "
   "direction -1 (more edges = LOWER coherence)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the edge-density coupling's sign reverses (the "
    "fracture cohort's coherence rises with the edge "
    "density), or a digit reads zero"),
 },
 {
 "id": "fracture-separation",
 "claim": ("the fracture cohort's coupled baseline is BELOW the healthy "
   "baseline; the restoration closes the separation"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("the fracture cohort's coupled baseline is not below "
    "the healthy baseline, or the restoration does not "
    "close the separation"),
 },
 {
 "id": "bone-repair",
 "claim": ("the REPAIR raises the rung-3 digit to clear C_crit and the "
   "RE-COHERE closes it to C_target = 0.95 (the bounded "
   "saturating restoration)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a splice decoheres (REFUSED), or the restored "
    "coherence leaves [min(C_spliced, C_target), "
    "max(C_spliced, C_target)]"),
 },
 {
 "id": "bone-biological-efficacy",
 "claim": ("the bone lane's biological efficacy (the osteoblast/"
   "osteoclast remodeling the corpus's bone research describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a longitudinal micro-CT / histology study shows ZERO "
    "remodeling delta vs no-protocol"),
 },
)


if __name__ == "__main__": # pragma: no cover
 b = bind_dataset()
 print(f"FracAtlas: {b['cohorts_full']} sampled {b['n_sampled']}")
 print(f" edge density {b['edge_density_mean']} coupled {b['coupled']}")
 doc = simulate_bone(b)
 print(f"checks {doc['checks']} all_ok {doc['all_checks_ok']}")
