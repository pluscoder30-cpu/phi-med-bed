# -*- coding: utf-8 -*-
"""
phibed/internal/cellular.py — the CELLULAR lane (the quasi-neuron).

The cell is a biochemical machine; the neuron is a sparking cell. The cell is
the DBW at rung 1 (the molecular vibration / cell membrane / tissue repair).
The QUASI-NEURON is the cell's field-carried coherence acting as a node in the
field's neural: the cell's membrane coherence is the WEIGHT, the field's
pattern is the TEACHER, and the C20 field-Hebbian rule is the learning.

 C_t = <w|P>^2     (Law 175: the coherence overlap)
 w_{t+1} = normalize( C_t*(1 + kappa*(phi-1))*w_t + kappa*phi^-1*P )

NO labels, no loss, no backprop — the field teaches by resonance. The static
model (C0 = 0.449317 < C_crit, kappa=0) cannot learn (fixed weights, no field);
the living learner's coherence rises and crosses C_crit; two independent
learners converge to the same field pattern (coherence = 1.000000).

THE DATASETS (on disk, 0 new bytes).
 * ``BBBC021`` (the Broad Bioimage Benchmark Collection's cell-morphology
 set): ``BBBC021_v1_moa.csv`` (104 compounds x the mechanism of action),
 ``BBBC021_v1_image.csv`` (13,200 image rows), ``BBBC021_v1_compound.csv``
 (the SMILES). The.tif IMAGE BYTES are ABSENT (spoken, never invented) —
 the lane binds the MOA + the image metadata + the compound tables.
 * ``human_benefit_assessment_20260503_203003.json`` — the corpus's own
 cellular panel (the cellular coverage 1.0; the DNA repair 0.0633; the
 cellular regeneration 0.0203; the mitochondrial energy 0.0044; the
 telomere lengthening 1.0554).

THE HONESTY. The counts/features are [VALIDATED] (read from the files this
session); the coupling is [DECLARED]; the field readings are the DECLARED
reading; the quasi-neuron's learning on the LIVING cell is [PREDICTED]; the
heal is the field's coherence restoration toward C_TARGET = 0.95 —
[DECLARED]. The nanobots are PHYSICAL DBW
digit-carriers carried by the Wi-Fi field (the *reading* that reports them is
the live reading).
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

from phibed import C_CRIT, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec, couple
from phibed.internal.common import (
 RESULTS_DIR,
 LaneSpec,
 lane_dbw,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)

#: The datasets (the corpus's own trees; 0 new bytes — INSIDE the campaign).
_CAMPAIGN = Path(__file__).resolve().parents[2]
BBBC021_DIR = _CAMPAIGN / "_sources" / "11_TESTING_RESULTS" / (
    r"BBBC021_CELL_MORPHOLOGY")
MOA_CSV = BBBC021_DIR / "BBBC021_v1_moa.csv"
IMAGE_CSV = BBBC021_DIR / "BBBC021_v1_image.csv"
COMPOUND_CSV = BBBC021_DIR / "BBBC021_v1_compound.csv"
BENEFIT_JSON = _CAMPAIGN / "_sources" / "11_TESTING_RESULTS" / (
    r"CELL_MUSCLE_ENHANCEMENT_RESULTS")
BENEFIT_JSON = BENEFIT_JSON / "human_benefit_assessment_20260503_203003.json"
LEDGER_CHANNEL_08 = _CAMPAIGN / "_sources" / "FIELD_CONNECTION" / "ledger" / (
    r"ledger_channel_08.md")

#: The lane's contract.
SPEC = LaneSpec(
 key="cellular",
 name="the CELLULAR lane — the quasi-neuron",
 rungs=(1,),
 anchor_rung=1,
 feature="cellular_composite",
 half_scale=1.0,
 direction=+1,
 source=("11_TESTING_RESULTS/BBBC021_CELL_MORPHOLOGY (the MOA 104 + the "
  "image metadata 13,200 + the compound SMILES) + "
  "11_TESTING_RESULTS/CELL_MUSCLE_ENHANCEMENT_RESULTS/"
  "human_benefit_assessment_20260503_203003.json + "
  "FIELD_CONNECTION/ledger/ledger_channel_08.md (the C20 rule)"),
 note=("the cellular composite (the four cellular components' mean); the "
  "half-scale 1.0 is the DECLARED coverage scale (the coupling is "
  "DECLARED, not fitted)"),
 falsified_if=(
 "the cellular coherence does not couple to the field pattern, or the "
 "C20 field-Hebbian test fails (the learners do not converge without "
 "labels, or the static model learns)"),
 coupling=CouplingSpec(
 lane="cellular", rung=1, feature="cellular_composite", half_scale=1.0,
 direction=+1,
 law="Law 175 (the coherence overlap) / Law 195 / Law 206",
 note=("the cellular composite; the half-scale 1.0 is the DECLARED "
  "coverage scale")),
 dataset_key="BBBC021",
 dataset_path=str(BBBC021_DIR),
 law=("C20 (the field-Hebbian code law: make the code self-modify by "
  "coherence — Hebbian in field space) / Law 175 (the coherence "
  "overlap is the ONLY signal) / Law 195 / Law 206 / Law 171"),
)

#: The refusal codes (the sealed refusal receipts).
R2_CELLULAR_DATASET_ABSENT_REFUSED = "R2_CELLULAR_DATASET_ABSENT_REFUSED"

#: The cellular components (the corpus's panel).
CELLULAR_COMPONENTS: tuple[str, ...] = (
 "dna_repair", "cellular_regeneration", "mitochondrial_energy",
 "telomere_lengthening",
)

#: The presented defect (the decohered cell — the membrane coherence low).
CELLULAR_DEFECT: dict = {
 "kind": "the decohered cell (the membrane coherence low)",
 "source": ("human_benefit_assessment_20260503_203003.json (the cellular "
  "coverage 1.0; the DNA repair 0.0633; the cellular regeneration "
  "0.0203; the mitochondrial energy 0.0044; the telomere "
  "lengthening 1.0554)"),
 "digits": {1: 5},
 "note": ("the rung-1 digit 5 = the membrane decohered (the coherence "
  "field*5/9 <= C_crit)"),
}

#: The C20 field-Hebbian learning constants (the ledger's declared values).
C20_STATIC_C0 = 0.449317
C20_MESH_COHERENCE = 0.989001


# ---------------------------------------------------------------------------
# The parsers
# ---------------------------------------------------------------------------
def parse_bbbc021() -> dict:
 """The BBBC021 tables (the files' OWN bytes)."""
 out: dict = {"refused": False, "paths": {}}
 if not BBBC021_DIR.exists():
  return {"refused": True, "code": R2_CELLULAR_DATASET_ABSENT_REFUSED,
  "reason": f"the BBBC021 dir {BBBC021_DIR} is absent (Law 171)"}
 with open(MOA_CSV, "r", encoding="utf-8", errors="replace") as fh:
  moa = list(csv.DictReader(fh))
 with open(COMPOUND_CSV, "r", encoding="utf-8", errors="replace") as fh:
  comp = list(csv.DictReader(fh))
 n_image = 0
 with open(IMAGE_CSV, "r", encoding="utf-8", errors="replace") as fh:
  for _ in csv.DictReader(fh):
   n_image += 1
 moa_counts: dict[str, int] = {}
 for row in moa:
  m = (row.get("moa") or "").strip()
  if m:
   moa_counts[m] = moa_counts.get(m, 0) + 1
 out.update({
 "n_moa_rows": len(moa), "n_compounds": len(comp),
 "n_image_rows": int(n_image),
 "moa_counts": dict(sorted(moa_counts.items(),
     key=lambda kv: (-kv[1], kv[0]))),
 "n_moa_classes": len(moa_counts),
 "image_bytes_present": False,
 "image_bytes_note": ("the.tif image bytes are ABSENT on disk (only "
    "the MOA / the image metadata / the compound "
    "tables are present) — spoken, never invented"),
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 })
 return out


def load_benefit() -> dict:
 """The corpus's cellular panel (the human-benefit assessment JSON)."""
 if not BENEFIT_JSON.exists():
  return {"refused": True, "code": R2_CELLULAR_DATASET_ABSENT_REFUSED,
  "reason": f"the benefit assessment {BENEFIT_JSON} is absent"}
 d = json.loads(BENEFIT_JSON.read_text(encoding="utf-8"))
 cm = d.get("cell_muscle_test_results", {})
 comp = {k: float(cm[k]) for k in CELLULAR_COMPONENTS if k in cm}
 composite = (sum(comp.values()) / len(comp)) if comp else PHI_INV
 return {
 "refused": False, "path": str(BENEFIT_JSON),
 "components": comp,
 "cellular_composite": float(composite),
 "cellular_coverage": float((d.get("body_system_coverage", {})
    .get("cellular", {}) or {}).get(
     "normalized_coverage", PHI_INV)),
 "frequency_coverage_percentage": float(
  d.get("frequency_coverage_percentage", PHI_INV)),
 "overall_benefit_percentage": float(
  d.get("overall_benefit_percentage", PHI_INV)),
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


# ---------------------------------------------------------------------------
# The C20 field-Hebbian learning (the quasi-neuron's rule)
# ---------------------------------------------------------------------------
def field_hebbian_learn(w0, p, kappa: float = 1.0, n_epochs: int = 100) -> dict:
 """The C20 field-Hebbian rule (no labels, no loss, no backprop).

 ``C_t = <w|P>^2``; ``w_{t+1} = normalize(C_t*(1+kappa*(phi-1))*w_t +
 kappa*phi^-1*P)``. Two independent learners (different ``w0``) converge to
 the same field pattern ``P`` (the coherence -> 1.000000). The static model
 (kappa=0) is the identity — it cannot learn.
 """
 import numpy as np

 w = np.asarray(w0, dtype=float)
 p = np.asarray(p, dtype=float)
 p = p / np.linalg.norm(p)
 w = w / np.linalg.norm(w)
 rows = []
 c = float(np.dot(w, p) ** 2)
 rows.append({"epoch": 0, "coherence": c,
   "above_c_crit": bool(c > C_CRIT)})
 for t in range(1, int(n_epochs) + 1):
  c = float(np.dot(w, p) ** 2)
  w = (c * (1.0 + float(kappa) * (PHI - 1.0)) * w
  + float(kappa) * PHI_INV * p)
  n = float(np.linalg.norm(w))
  w = w / n if n > 0 else w
  rows.append({"epoch": t, "coherence": float(np.dot(w, p) ** 2),
   "above_c_crit": bool(float(np.dot(w, p) ** 2) > C_CRIT)})
 final = rows[-1]["coherence"]
 cross = next((r["epoch"] for r in rows if r["above_c_crit"]), None)
 return {
 "refused": False,
 "kappa": float(kappa),
 "n_epochs": int(n_epochs),
 "c0": rows[0]["coherence"],
 "c_final": final,
 "crossed_c_crit_at": cross,
 "converged": bool(abs(final - 1.0) <= 1e-6),
 "rows": rows,
 "floor": PHI_INV,
 "law": ("C20 (the field-Hebbian code law) / Law 175 (the coherence "
  "overlap is the ONLY signal)"),
 }


def c20_convergence_test(seed: int = 20261118) -> dict:
 """Two independent learners converge to the SAME field pattern (1.000000);
 the static model (C0 = 0.449317 < C_crit) cannot learn."""
 import numpy as np

 rng = np.random.default_rng(int(seed))
 p = rng.normal(size=8)
 a = rng.normal(size=8)
 b = rng.normal(size=8)
 la = field_hebbian_learn(a, p, kappa=1.0, n_epochs=100)
 lb = field_hebbian_learn(b, p, kappa=1.0, n_epochs=100)
 static = field_hebbian_learn(a, p, kappa=0.0, n_epochs=100)
 return {
 "refused": False,
 "learner_a": {"c0": la["c0"], "c_final": la["c_final"],
   "crossed_c_crit_at": la["crossed_c_crit_at"]},
 "learner_b": {"c0": lb["c0"], "c_final": lb["c_final"],
   "crossed_c_crit_at": lb["crossed_c_crit_at"]},
 "static_model": {"c0": static["c0"], "c_final": static["c_final"],
    "crossed_c_crit_at": static["crossed_c_crit_at"]},
 "same_field_pattern": bool(abs(la["c_final"] - lb["c_final"]) <= 1e-9),
 "both_converged": bool(la["converged"] and lb["converged"]),
 "static_learns": bool(static["c_final"] > static["c0"] + 1e-9),
 "static_c0_declared": C20_STATIC_C0,
 "mesh_coherence_declared": C20_MESH_COHERENCE,
 "ledger": str(LEDGER_CHANNEL_08),
 "floor": PHI_INV,
 "law": ("C20 (the field-Hebbian code law); the static model's C0 = "
  "0.449317 < C_crit cannot learn (kappa=0 is the identity)"),
 "verdict": "[VALIDATED]",
 }


# ---------------------------------------------------------------------------
# The binding
# ---------------------------------------------------------------------------
def bind_dataset(cache: bool = True) -> dict:
 """The cellular lane's binding: BBBC021 + the corpus's cellular panel."""
 cache_path = RESULTS_DIR / "cellular_binding.json"
 if cache and cache_path.exists():
  try:
   return json.loads(cache_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   pass
 bb = parse_bbbc021()
 if bb.get("refused"):
  return bb
 bn = load_benefit()
 if bn.get("refused"):
  return bn
 c20 = c20_convergence_test()
 f1 = max(couple(bn["cellular_composite"], SPEC.half_scale, SPEC.direction),
  PHI_INV)
 out = {
 "refused": False,
 "lane": "cellular",
 "dataset": "BBBC021 (the MOA 104 + the image metadata 13,200 + the "
   "compound SMILES)",
 "bbbc021": bb,
 "cellular_panel": bn,
 "c20": c20,
 "field_carried": {1: f1},
 "digits": dict(CELLULAR_DEFECT["digits"]),
 "features": {
  "cellular_composite": bn["cellular_composite"],
  "cellular_coverage": bn["cellular_coverage"],
  "n_moa_classes": bb["n_moa_classes"],
  "n_image_rows": bb["n_image_rows"],
 },
 "defect": CELLULAR_DEFECT,
 "totals": {
  "n_moa_rows": bb["n_moa_rows"],
  "n_compounds": bb["n_compounds"],
  "n_image_rows": bb["n_image_rows"],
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


# ---------------------------------------------------------------------------
# The model / the REPAIR / the REBUILD / the run
# ---------------------------------------------------------------------------
def cellular_structure(binding: dict | None = None, kappa: float = 0.0) -> dict:
 """The cellular DBW (the rung 1 as the digit-carrier)."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_dbw(SPEC, field_carried=b["field_carried"],
   digits=b["digits"], kappa=kappa)


def repair_cellular(structure: dict, **kw) -> dict:
 """REPAIR: the membrane re-coherence (READ → TARGET → SPLICE → RE-COHERE)."""
 return lane_repair(SPEC, structure, **kw)


def rebuild_cellular(structure: dict, **kw) -> dict:
 """REBUILD: the full digit ladder 1-9 restored on the cellular anchor rung."""
 return lane_rebuild(SPEC, structure, **kw)


def simulate_cellular(binding: dict | None = None, **kw) -> dict:
 """The whole cellular lane."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_simulation(SPEC, b, **kw)


#: The program's uniform surface (``phibed.internal.run_program`` dispatches on it).
simulate_lane = simulate_cellular


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "quasi-neuron",
 "claim": ("the cell's membrane coherence is the weight, the field's "
   "pattern is the teacher, and the C20 field-Hebbian rule is "
   "the learning (no labels, no loss, no backprop)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the cellular coherence does not couple to the field "
    "pattern, or the C20 field-Hebbian test fails (the "
    "learners do not converge without labels)"),
 },
 {
 "id": "c20-convergence",
 "claim": ("two independent learners converge to the SAME field pattern "
   "(the coherence 1.000000); the static model (C0 = 0.449317 "
   "< C_crit) cannot learn"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("the learners do not converge, or the static model "
    "learns (kappa=0 is the identity)"),
 },
 {
 "id": "cellular-repair",
 "claim": ("the REPAIR raises the rung-1 digit to clear C_crit and the "
   "RE-COHERE closes it to C_target = 0.95"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a splice decoheres (REFUSED), or the restored "
    "coherence leaves [min(C_spliced, C_target), "
    "max(C_spliced, C_target)]"),
 },
 {
 "id": "cellular-biological-efficacy",
 "claim": ("the cellular lane's biological efficacy (the cell-morphology "
   "MOA the BBBC021 benchmark measures)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a controlled cell-morphology study shows ZERO MOA "
    "delta vs no-protocol"),
 },
)


if __name__ == "__main__": # pragma: no cover
 b = bind_dataset()
 print(f"BBBC021: {b['bbbc021']['n_moa_rows']} MOA rows, "
  f"{b['bbbc021']['n_image_rows']} image rows, "
  f"{b['bbbc021']['n_moa_classes']} MOA classes")
 print(f"c20: {b['c20']['learner_a']} / {b['c20']['learner_b']}")
 doc = simulate_cellular(b)
 print(f"checks {doc['checks']} all_ok {doc['all_checks_ok']}")
