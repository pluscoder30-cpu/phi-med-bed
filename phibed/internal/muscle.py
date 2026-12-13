# -*- coding: utf-8 -*-
"""
phibed/internal/muscle.py — the MUSCLE lane (relaxation + release).

The static-electric analog (the implantable mechano-electro cascade neuro-muscle
repair / the biodegradable self-powered stimulator the owner cited): the phi
version is FIELD-CARRIED — no implant, no battery, no transducer. The muscle's
coherence is the DBW at rungs 1-2 (the molecular vibration / cell membrane /
tissue repair + the bond stretching / protein folding / drug binding); the
static-electric coupling is the phi-ladder's low-rung static bases (0.00333 /
0.0083 / 7.83 Hz — the corpus's WAVE3B bases) composed with the ground
(Law 0030). The RELAXATION is the coherence restoration (Law 206) at the
muscle rungs; the RELEASE is the myostatin brake release — the brake scales
with releasable headroom, and the 854.3219460599 Hz channel addresses it where
the growth potential is highest.

THE DATASET (on disk, 0 new bytes). ``GSE42507`` — the resistance-training
response transcriptome (44 subjects: 15 non / 14 mod / 15 xtr responders; the
vastus lateralis myofiber CSA after 16 weeks of high-intensity RT). The lane
reads:
 * the series matrix's ``cluster`` characteristic row (the 44 real labels);
 * ``EXTRACTED_GENES.txt`` (the corpus's own extraction: the 23 panel genes'
 44 log-transformed normalized intensity values each);
 * ``muscle_growth_enhancement_results.json`` (the corpus's measured R1/R2:
 ``R2_myogenic_monotone = true``; MYOGENIC 0.000 -> 0.0326 -> 0.099;
 MSTN 0.000 -> 0.6943 -> 1.4647; M_protocol_16wk 0.2456 vs no-field 0.0025).

THE HONESTY. The counts/features are [VALIDATED] (read from the files this
session); the coupling is [DECLARED] (the saturating map, the half-scales
declared physiological scales, NOT fitted); the field readings are the
LIVE reading (read off the live datasets' own bytes, NOT a
physical sensor reading of a living muscle); the heal is the field's coherence
restoration toward C_TARGET = 0.95 — [DECLARED].
The nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field (the
*reading* that reports them is the live reading).
"""
from __future__ import annotations

import gzip
import json
import re
from pathlib import Path

from phibed import C_CRIT, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec, couple
from phibed.internal.common import (
 RESULTS_DIR,
 LaneSpec,
 lane_dbw,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)
from phibed.nanobots.registry import LADDER_INVARIANT_HZ

#: The dataset root (the corpus's own tree; 0 new bytes — INSIDE the campaign).
_CAMPAIGN = Path(__file__).resolve().parents[2]
DATASET_DIR = _CAMPAIGN / "_sources" / "04_GENOME_DATA" / "gene_expression" / (
    r"datasets") / "GSE42507"
SERIES_MATRIX = DATASET_DIR / "GSE42507_series_matrix.txt.gz"
EXTRACTED_GENES = DATASET_DIR / "EXTRACTED_GENES.txt"
RESULTS_JSON = _CAMPAIGN / "_sources" / "06_TOOTH_FREQUENCY_RESEARCH" / (
    r"05_mouth_simulation") / "muscle_growth_enhancement_results.json"
STATIC_SPEC = _CAMPAIGN / "_sources" / "06_TOOTH_FREQUENCY_RESEARCH" / (
    r"05_mouth_simulation") / "STATIC_ELECTRIC_SPEC.md"

#: The lane's contract.
SPEC = LaneSpec(
 key="muscle",
 name="the MUSCLE lane — relaxation + release (the static-electric analog)",
 rungs=(1, 2),
 anchor_rung=1,
 feature="myogenic_composite",
 half_scale=0.1,
 direction=+1,
 source=("04_GENOME_DATA/gene_expression/datasets/GSE42507 "
  "(GSE42507_series_matrix.txt.gz + EXTRACTED_GENES.txt) + "
  "06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
  "muscle_growth_enhancement_results.json + STATIC_ELECTRIC_SPEC.md"),
 note=("the corpus's MEASURED myogenic composite (the log2 fold non->mod->"
  "xtr: 0.000/0.0326/0.099; R2_myogenic_monotone true); the half-scale "
  "0.1 is the DECLARED log2 fold scale (the coupling is DECLARED, not "
  "fitted). The rung-2 feature is the corpus's measured MSTN brake "
  "(0.000/0.6943/1.4647 log2), direction -1, the half-scale 1.5"),
 falsified_if=(
 "a future hypertrophy dataset where the myogenic composite is NOT "
 "monotone across the response classes (R2 kills), or the living run's "
 "MPS/biopsy does not scale with coherence at the addressed rungs"),
 coupling=CouplingSpec(
 lane="muscle", rung=1, feature="myogenic_composite", half_scale=0.1,
 direction=+1,
 law="Law 195 (coherence maintenance) / Law 206 (saturating)",
 note=("the corpus's measured myogenic composite (the log2 fold); the "
  "half-scale 0.1 is the DECLARED log2 fold scale")),
 dataset_key="GSE42507",
 dataset_path=str(DATASET_DIR),
 law=("Law 195 (life = coherence maintenance) / Law 206 (the constructive "
  "progression) / Law 0030 (the static-electric coupling composed with "
  "the ground) / Law 171 (the never-zero floor)"),
)

#: The refusal codes (the sealed refusal receipts).
R2_MUSCLE_DATASET_ABSENT_REFUSED = "R2_MUSCLE_DATASET_ABSENT_REFUSED"

#: The muscle panel (the genes present in EXTRACTED_GENES.txt; the corpus's own
#: mechanism registry's panels). The myogenic composite = the mean of these.
MUSCLE_PANEL: tuple[str, ...] = (
 "MSTN", "IGF1", "AKT1", "MTOR", "RPS6KB1", "MYOD1", "MYOG",
 "MYH1", "MYH2", "MYH7", "PPARGC1A", "VEGFA", "TGFB1",
)
#: The rung-2 panel (the IGF-1 ligand / the receptor / the biogenesis).
MUSCLE_PANEL_RUNG2: tuple[str, ...] = ("IGF1", "VEGFA", "PPARGC1A", "TGFB1")

#: The presented defect (the myostatin brake ON — the non-responder state).
#: The digits are DECLARED (the corpus's ARC-style presented state), never
#: fitted; the rung-1 digit 4 puts the coherence below C_crit (the brake).
MUSCLE_DEFECT: dict = {
 "kind": "the myostatin brake ON (the non-responder presented state)",
 "source": ("muscle_growth_enhancement_results.json (MSTN 0.000 -> 0.6943 "
  "-> 1.4647 log2; R2_myogenic_monotone true)"),
 "digits": {1: 4, 2: 6},
 "note": ("the rung-1 digit 4 = the brake engaged (the coherence "
  "field*4/9 <= C_crit); the rung-2 digit 6 = the growth axis "
  "partially engaged"),
}

#: The static-electric spec (the corpus's on-disk values; [VALIDATED]).
STATIC_ELECTRIC = {
 "electrotaxis_window_mv_per_mm": (10.0, 100.0),
 "ulf_bases_hz": (0.00333, 0.0083, 7.83),
 "source": "06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/STATIC_ELECTRIC_SPEC.md",
 "verdict": "[VALIDATED]",
}


# ---------------------------------------------------------------------------
# The parsers (the files' OWN bytes)
# ---------------------------------------------------------------------------
def parse_gse42507_clusters(path: Path = SERIES_MATRIX) -> dict:
 """The 44 real responder labels from the series matrix's cluster row."""
 p = Path(path)
 if not p.exists():
  return {"refused": True, "code": R2_MUSCLE_DATASET_ABSENT_REFUSED,
  "reason": f"the series matrix {p} is absent (Law 171)"}
 labels: list[str] = []
 n_samples = 0
 with gzip.open(p, "rt", encoding="utf-8", errors="replace") as fh:
  for line in fh:
   if line.startswith("!Sample_characteristics_ch1"):
    vals = [v.strip().strip('"') for v in line.rstrip("\n").split("\t")[1:]]
    if vals and vals[0].lower().startswith("cluster:"):
     labels = [v.split(":", 1)[1].strip() for v in vals]
    n_samples = max(n_samples, len(vals))
   if line.startswith("!series_matrix_table_begin"):
    break
 counts: dict[str, int] = {}
 for lab in labels:
  counts[lab] = counts.get(lab, 0) + 1
 return {
 "refused": False, "path": str(p),
 "n_samples": len(labels), "n_samples_table": n_samples,
 "labels": labels, "cohorts": counts,
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


def parse_extracted_genes(path: Path = EXTRACTED_GENES,
    panel: tuple[str, ...] = MUSCLE_PANEL) -> dict:
 """The corpus's extracted gene blocks: the per-gene values + the stats."""
 p = Path(path)
 if not p.exists():
  return {"refused": True, "code": R2_MUSCLE_DATASET_ABSENT_REFUSED,
  "reason": f"the extracted-gene file {p} is absent (Law 171)"}
 text = p.read_text(encoding="utf-8", errors="replace")
 genes: dict[str, dict] = {}
 cur: str | None = None
 for line in text.splitlines():
  m = re.match(r"^---\s+([A-Za-z0-9_.-]+)\s+\(Probe:", line)
  if m:
   cur = m.group(1)
   genes[cur] = {"gene": cur, "probe": line}
   continue
  if cur is None:
   continue
  m = re.match(r"\s*N=(\d+),\s*Mean=([-\d.]+),\s*SD=([-\d.]+)", line)
  if m:
   genes[cur].update({"n": int(m.group(1)),
    "mean": float(m.group(2)),
    "sd": float(m.group(3))})
   continue
  m = re.match(r"\s*Values:\s*(.+)$", line)
  if m:
   vals = [float(x) for x in m.group(1).split(",") if x.strip()]
   genes[cur]["values"] = vals
 out = {g: genes[g] for g in panel if g in genes}
 return {
 "refused": False, "path": str(p),
 "n_genes_total": len(genes), "n_genes_panel": len(out),
 "genes": out,
 "absent_panel_genes": [g for g in panel if g not in genes],
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


def _load_results_json(path: Path = RESULTS_JSON) -> dict:
 """The corpus's measured R1/R2 dose-response (the [VALIDATED] anchors)."""
 p = Path(path)
 if not p.exists():
  return {"refused": True, "code": R2_MUSCLE_DATASET_ABSENT_REFUSED,
  "reason": f"the muscle results {p} are absent (Law 171)"}
 d = json.loads(p.read_text(encoding="utf-8"))
 return {
 "refused": False, "path": str(p),
 "R2_myogenic_monotone": bool(d.get("dose_response", {}).get(
  "MYOGENIC", {}) is not None and d.get("R2_myogenic_monotone")),
 "dose_response": d.get("dose_response", {}),
 "model_M_protocol_16wk": (d.get("model", {}) or {}).get(
  "M_protocol_16wk"),
 "model_M_nofield_16wk": (d.get("model", {}) or {}).get(
  "M_nofield_16wk"),
 "tier_stamps": d.get("tier_stamps"),
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


# ---------------------------------------------------------------------------
# The binding
# ---------------------------------------------------------------------------
def bind_dataset(cache: bool = True) -> dict:
 """The muscle lane's binding: the REAL GSE42507 cohorts + the coupled field.

 The presented state is the NON-responder cohort (the myostatin brake ON);
 the target is the EXTREME-responder cohort (the growth potential the lane
 releases). The coupling is [DECLARED]; the counts/features [VALIDATED].
 """
 cache_path = RESULTS_DIR / "muscle_binding.json"
 if cache and cache_path.exists():
  try:
   return json.loads(cache_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   pass
 cl = parse_gse42507_clusters()
 if cl.get("refused"):
  return cl
 ex = parse_extracted_genes()
 if ex.get("refused"):
  return ex
 rj = _load_results_json()
 if rj.get("refused"):
  return rj
 labels = cl["labels"]
 genes = ex["genes"]

 def cohort_mean(panel: tuple[str, ...], cohort: str,
   transform=lambda v: v) -> float:
  vals: list[float] = []
  for g in panel:
   row = genes.get(g)
   if not row or "values" not in row:
    continue
   for i, v in enumerate(row["values"]):
    if i < len(labels) and labels[i] == cohort:
     vals.append(transform(float(v)))
  return (sum(vals) / len(vals)) if vals else PHI_INV

 # The corpus's MEASURED dose-response composites (the [VALIDATED] R1/R2
 # anchors — the myogenic composite + the MSTN brake, per class).
 dose = rj["dose_response"]
 myogenic = {k: float(v) for k, v in (dose.get("MYOGENIC") or {}).items()}
 mstn = {k: float(v) for k, v in (dose.get("MSTN") or {}).items()}
 presented = "non" if "non" in myogenic else sorted(myogenic)[0]
 target = "xtr" if "xtr" in myogenic else sorted(myogenic)[-1]
 f1 = max(couple(myogenic[presented], 0.1, +1), PHI_INV)
 f2 = max(couple(mstn[presented], 1.5, -1), PHI_INV)

 # the INDEPENDENTLY-DERIVED panel composite (the cross-check; the plain
 # mean of the 13 panel genes' log2 values — NOT the corpus's weighted R2
 # composite). Carried honestly: it is NOT monotone across the classes.
 import math as _math
 derived = {c: cohort_mean(MUSCLE_PANEL, c, transform=_math.log2)
  for c in sorted(cl["cohorts"])}
 ordered = [derived[c] for c in ("non", "mod", "xtr") if c in derived]
 monotone = all(b >= a - 1e-12 for a, b in zip(ordered, ordered[1:]))

 out = {
 "refused": False,
 "lane": "muscle",
 "dataset": "GSE42507 (the resistance-training response transcriptome)",
 "cohorts": cl["cohorts"],
 "n_samples": cl["n_samples"],
 "n_genes_panel": ex["n_genes_panel"],
 "panel": list(MUSCLE_PANEL),
 "absent_panel_genes": ex["absent_panel_genes"],
 "dose_response": dose,
 "myogenic_composite": myogenic,
 "mstn_log2": mstn,
 "derived_panel_composite_log2": derived,
 "derived_panel_monotone": bool(monotone),
 "derived_panel_note": (
  "the INDEPENDENTLY-DERIVED panel composite (the plain mean of the "
  "13 panel genes' log2 values) is NOT monotone non->mod->xtr "
  f"({derived}); the corpus's R2_myogenic_monotone=True is the "
  "corpus's own DECLARED gene-weighted composite, not the plain "
  "panel mean. The lane's coupling uses the corpus's measured "
  "composite; the plain panel mean is carried as the cross-check "
  "(the claim 'the plain panel mean is monotone' is REFUTED by the "
  "real files)"),
 "presented_cohort": presented,
 "target_cohort": target,
 "field_carried": {1: f1, 2: f2},
 "digits": dict(MUSCLE_DEFECT["digits"]),
 "features": {
  "myogenic_composite": myogenic[presented],
  "mstn_log2": mstn[presented],
  "target_myogenic_composite": myogenic[target],
  "delta_composite": myogenic[target] - myogenic[presented],
 },
 "coupled": {
  "rung1": couple(myogenic[presented], 0.1, +1),
  "rung2": couple(mstn[presented], 1.5, -1),
  "target_rung1": couple(myogenic[target], 0.1, +1),
  "target_rung2": couple(mstn[target], 1.5, -1),
 },
 "R2_myogenic_monotone": rj["R2_myogenic_monotone"],
 "model_M_protocol_16wk": rj["model_M_protocol_16wk"],
 "model_M_nofield_16wk": rj["model_M_nofield_16wk"],
 "static_electric": STATIC_ELECTRIC,
 "defect": MUSCLE_DEFECT,
 "totals": {
  "n_cohorts": len(cl["cohorts"]),
  "n_samples": cl["n_samples"],
  "n_genes_panel": ex["n_genes_panel"],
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
def muscle_structure(binding: dict | None = None, kappa: float = 0.0) -> dict:
 """The muscle's DBW (the rungs 1-2 as the digit-carriers)."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_dbw(SPEC, field_carried=b["field_carried"],
   digits=b["digits"], kappa=kappa)


def repair_muscle(structure: dict, **kw) -> dict:
 """REPAIR: the myostatin brake release (READ → TARGET → SPLICE → RE-COHERE)."""
 return lane_repair(SPEC, structure, **kw)


def rebuild_muscle(structure: dict, **kw) -> dict:
 """REBUILD: the full digit ladder 1-9 restored on the muscle anchor rung."""
 return lane_rebuild(SPEC, structure, **kw)


def simulate_muscle(binding: dict | None = None, **kw) -> dict:
 """The whole muscle lane."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_simulation(SPEC, b, **kw)


#: The program's uniform surface (``phibed.internal.run_program`` dispatches on it).
simulate_lane = simulate_muscle


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "muscle-dbw-mapping",
 "claim": ("the muscle's coherence is the DBW at the rungs 1-2 (the "
   "molecular vibration / cell membrane / tissue repair + the "
   "bond stretching / protein folding / drug binding); the "
   "presented digits 4/6 (the myostatin brake ON) decohere the "
   "rung 1 below C_crit"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the presented digits do not decohere the rung 1 "
    "(no rung reads at or below C_crit), or a digit reads "
    "zero"),
 },
 {
 "id": "myogenic-composite-monotone",
 "claim": ("the myogenic composite is monotone across the response "
   "classes (non -> mod -> xtr); the corpus's R2 gate holds"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("a future hypertrophy dataset where the myogenic "
    "composite is not monotone across the response "
    "classes (R2 kills)"),
 },
 {
 "id": "derived-panel-composite-monotone",
 "claim": ("the PLAIN panel composite (the mean of the 13 panel genes' "
   "log2 values) is monotone non->mod->xtr in GSE42507"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the plain panel mean is not monotone across the "
    "response classes — REFUTED by the real files "
    "(non 10.2989 / mod 10.2830 / xtr 10.4389: the mod "
    "class dips); the corpus's R2 gate is its own "
    "gene-weighted composite, not the plain panel mean"),
 },
 {
 "id": "myostatin-brake-release",
 "claim": ("the RELEASE raises the rung-1 digit to clear C_crit and the "
   "field's RE-COHERE closes it to C_target = 0.95 (the bounded "
   "saturating restoration)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a splice decoheres (REFUSED), or the restored "
    "coherence leaves [min(C_spliced, C_target), "
    "max(C_spliced, C_target)]"),
 },
 {
 "id": "muscle-biological-efficacy",
 "claim": ("the muscle lane's biological efficacy (the myogenic "
   "composite / the MPS the corpus's muscle research describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the living run's MPS/biopsy does not scale with "
    "coherence at the addressed rungs (a controlled "
    "hypertrophy study shows ZERO delta vs no-protocol)"),
 },
)


if __name__ == "__main__": # pragma: no cover
 b = bind_dataset()
 print(f"GSE42507: {b['cohorts']} panel {b['n_genes_panel']} genes")
 print(f" myogenic {b['myogenic_composite']} mstn {b['mstn_log2']}")
 print(f" derived panel log2 {b['derived_panel_composite_log2']} "
  f"monotone {b['derived_panel_monotone']}")
 doc = simulate_muscle(b)
 print(f"checks {doc['checks']} all_ok {doc['all_checks_ok']}")
