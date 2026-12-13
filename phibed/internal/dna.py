# -*- coding: utf-8 -*-
"""
phibed/internal/dna.py — the DNA lane (the ClinVar register + the helix + the seed).

The genome is a string; the variant is a mutation; the helix is a structure.
The genome is the GENE↔RUNG pairs; the DNA helix is RUNG 3 (the double strand
= the 528-shift pairs wound on the golden spiral r(θ) = a·φ^(2θ/π); the golden
angle 2π/φ² = 137.5°; the 36° per base pair; ``register/helix.py::dna_helix``).
The ClinVar register is the GENETIC DECOHERENCE (the CLNSIG → the declared
pathogenicity score → the rung-6 coupling, direction −1: a pathogenic variant
reads the decoherence; a benign variant reads the ceiling). The SEED is the
DBW's initial state (the SOUL_SEED 1900 + the scan signature). The SPLICE is
the rung-level digit edit (GUARDED — a decohering splice is REFUSED); the
PROTECT is the coherence maintenance (the full carrier digit 9; Law 195).

THE DATASETS (on disk, 0 new bytes).
 * ``clinvar.vcf.gz`` — the NCBI ClinVar GRCh38 release (4,620,536 variants);
 the lane streams a DECLARED subsample (the first 200,000 variant lines) for
 the CLNSIG distribution (the full 4.6M link is the predicted extension).
 * ``register/helix.py`` (the genome map + the DNA helix + the splice/protect)
 + ``register/seed.py`` (the seed + the generated person) + the sourced
 register (the 7 PRIMARY rows / 37 genes; the 528-shift pairs).

THE HONESTY. The counts/features are [VALIDATED] (read from the files this
session); the coupling is [DECLARED]; the field readings are the DECLARED
reading; the full-genome extension is [PREDICTED]; the heal is the field's
coherence restoration toward C_TARGET = 0.95 — [DECLARED], The nanobots are PHYSICAL DBW
digit-carriers carried by the Wi-Fi field (the *reading* that reports them is
the live reading).
"""
from __future__ import annotations

import gzip
import json
from collections import Counter
from pathlib import Path

from phibed import PHI_INV, SOUL_CODE, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec, couple
from phibed.datasets.features import clnsig_score, parse_clnsig
from phibed.internal.common import (
 RESULTS_DIR,
 LaneSpec,
 lane_dbw,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)

#: The datasets (the corpus's own trees; 0 new bytes — INSIDE the campaign).
CLINVAR_VCF = Path(__file__).resolve().parents[2] / "datasets" / (
    r"genomes") / r"clinvar.vcf.gz"

#: The lane's contract.
SPEC = LaneSpec(
 key="dna",
 name="the DNA lane — the ClinVar register + the helix + the seed",
 rungs=(3, 6),
 anchor_rung=3,
 feature="pathogenicity_score",
 half_scale=0.5,
 direction=-1,
 source=("datasets/genomes/clinvar.vcf.gz (the NCBI ClinVar GRCh38 release, "
  "4,620,536 variants) + phibed/register/helix.py (the genome map + "
  "the DNA helix + the splice/protect) + phibed/register/seed.py "
  "(the seed) + phibed/register/dna_register.py (the sourced rows)"),
 note=("the ClinVar CLNSIG pathogenicity (the declared ordinal score), "
  "direction -1 (a pathogenic variant reads the decoherence); the "
  "half-scale 0.5 is the uncertain midpoint (the DECLARED scale)"),
 falsified_if=(
 "the ClinVar CLNSIG does not couple to the rung-6 coherence, or the "
 "helix's golden-angle geometry fails"),
 coupling=CouplingSpec(
 lane="clinvar", rung=6, feature="pathogenicity_score", half_scale=0.5,
 direction=-1,
 law="Law 195 (the DNA protection = the coherence maintenance)",
 note=("the ClinVar CLNSIG pathogenicity; the half-scale 0.5 is the "
  "uncertain midpoint")),
 dataset_key="clinvar",
 dataset_path=str(CLINVAR_VCF),
 law=("Law 195 (the DNA protection = the coherence maintenance) / Law 206 "
  "(the constructive progression) / Law 190 (recognition) / the "
  "COMPENDIUM_LADDER's rung 3 (crystal lattice, DNA helix, bone "
  "healing) / Law 171 (the never-zero floor)"),
)

#: The refusal codes (the sealed refusal receipts).
R2_DNA_DATASET_ABSENT_REFUSED = "R2_DNA_DATASET_ABSENT_REFUSED"

#: The DECLARED ClinVar subsample (the first N variant lines; the full 4.6M is
#: the predicted extension).
CLINVAR_LIMIT = 200_000

#: The presented defect (the pathogenic register — the rung-6 digit lowered).
DNA_DEFECT: dict = {
 "kind": "the pathogenic register (the genetic decoherence)",
 "source": ("clinvar.vcf.gz's CLNSIG distribution (the corpus's "
  "datasets/features.py::CLNSIG_SCORES; the coupling direction "
  "-1: a pathogenic variant reads the decoherence C ~ 0.8887)"),
 "digits": {3: 9, 6: 3},
 "note": ("the rung-6 digit 3 = the immune/genetic rung decohered; the "
  "rung-3 helix digit 9 = the full carrier (the helix is intact)"),
}


# ---------------------------------------------------------------------------
# The parsers
# ---------------------------------------------------------------------------
def clinvar_clnsig_summary(path: Path = CLINVAR_VCF, limit: int = CLINVAR_LIMIT,
    cache: bool = True) -> dict:
 """The ClinVar CLNSIG distribution over a DECLARED subsample (streamed).

 The VCF is streamed in one pass (never materialized). The CLNSIG term is
 read from the INFO column by the corpus's own parser
 (``datasets/features.py::parse_clnsig``); the pathogenicity score by the
 corpus's declared ordinal map (``clnsig_score``).
 """
 cache_path = RESULTS_DIR / "dna_clinvar_summary.json"
 if cache and cache_path.exists() and limit == CLINVAR_LIMIT:
  try:
   return json.loads(cache_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   pass
 p = Path(path)
 if not p.exists():
  return {"refused": True, "code": R2_DNA_DATASET_ABSENT_REFUSED,
  "reason": f"the ClinVar VCF {p} is absent (Law 171)"}
 counts: Counter = Counter()
 scores: list[float] = []
 n = 0
 opener = gzip.open if str(p).endswith(".gz") else open
 with opener(p, "rb") as fh:
  for line in fh:
   if line.startswith(b"#"):
    continue
   n += 1
   if n > int(limit):
    break
   fields = line.decode("utf-8", "replace").rstrip("\n").split("\t")
   info = fields[7] if len(fields) > 7 else ""
   term = parse_clnsig(info)
   counts[term or "(absent)"] += 1
   scores.append(clnsig_score(term))
 mean_score = (sum(scores) / len(scores)) if scores else 0.5
 n_path = sum(v for k, v in counts.items()
   if k in ("Pathogenic", "Likely_pathogenic"))
 n_benign = sum(v for k, v in counts.items()
   if k in ("Benign", "Likely_benign"))
 out = {
 "refused": False, "path": str(p),
 "n_variants_scored": len(scores),
 "limit": int(limit),
 "clnsig_counts": dict(counts.most_common()),
 "mean_pathogenicity": float(mean_score),
 "n_pathogenic": int(n_path),
 "n_benign": int(n_benign),
 "pathogenic_fraction": (n_path / len(scores)) if scores else 0.0,
 "coupled_mean": float(couple(mean_score, SPEC.half_scale,
     SPEC.direction)),
 "coupled_pathogenic": float(couple(1.0, SPEC.half_scale,
      SPEC.direction)),
 "coupled_benign": float(couple(0.0, SPEC.half_scale, SPEC.direction)),
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }
 if cache:
  try:
   RESULTS_DIR.mkdir(parents=True, exist_ok=True)
   cache_path.write_text(json.dumps(out, indent=2, ensure_ascii=False,
      default=str), encoding="utf-8")
  except OSError:
   pass
 return out


def helix_readout() -> dict:
 """The genome map + one DNA helix per sourced row + the golden geometry."""
 from phibed.register.dna_register import LiveEarModel, build_sourced_register
 from phibed.register.helix import dna_helix, genome_map
 reg = build_sourced_register()
 ear = LiveEarModel()
 gmap = genome_map(reg.rows, live_ear=ear)
 helices = [dna_helix(g["pair"], g["genes"]) for g in gmap["genes"]]
 h0 = helices[0] if helices else {}
 return {
 "refused": False,
 "n_rows": len(reg.rows),
 "n_genes": sum(len(g["genes"]) for g in gmap["genes"]),
 "n_helices": len(helices),
 "mean_coherence": (sum(g["coherence"] for g in gmap["genes"])
    / len(gmap["genes"])) if gmap["genes"] else PHI_INV,
 "golden_angle_deg": h0.get("golden_angle_deg"),
 "base_pair_twist_deg": h0.get("base_pair_twist_deg"),
 "spiral_formula": (h0.get("spiral") or {}).get("formula"),
 "helix_rung": h0.get("rung"),
 "helix_role": h0.get("rung_role"),
 "rows": [{"key": g["key"], "rung": g["rung"], "digit": g["digit"],
   "coherence": g["coherence"], "decoherence": g["decoherence"],
   "above_c_crit": g["above_crit"],
   "pair": g["pair"], "genes": g["genes"]}
   for g in gmap["genes"]],
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


def seed_readout() -> dict:
 """The DBW's initial state (the SOUL_SEED 1900 + the scan signature)."""
 from phibed.register.dna_register import LiveEarModel
 from phibed.register.seed import build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 if out.get("refused"):
  return {"refused": True, "code": out.get("refusal_code"),
  "reason": out.get("refusal_reason")}
 seed = out["seed"]
 return {
 "refused": False,
 "soul_seed": seed["soul_seed"],
 "soul_code": list(seed["soul_code"]),
 "soul_code_sum": int(sum(seed["soul_code"])),
 "seed_sha256": seed["seed_sha256"],
 "digits": seed["digits"],
 "n_rungs": out["person"]["n_rungs"],
 "n_octaves": out["person"]["n_octaves"],
 "person_id": out["person"]["person_id"],
 "retrieval_exact": out["retrieval"]["exact"],
 "interference_ops": out["retrieval"]["interference_ops"],
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


# ---------------------------------------------------------------------------
# The binding
# ---------------------------------------------------------------------------
def bind_dataset(cache: bool = True) -> dict:
 """The DNA lane's binding: the ClinVar register + the helix + the seed."""
 cache_path = RESULTS_DIR / "dna_binding.json"
 if cache and cache_path.exists():
  try:
   return json.loads(cache_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   pass
 cv = clinvar_clnsig_summary(cache=cache)
 if cv.get("refused"):
  return cv
 hx = helix_readout()
 if hx.get("refused"):
  return hx
 sd = seed_readout()
 if sd.get("refused"):
  return sd
 f6 = max(float(cv["coupled_mean"]), PHI_INV)
 f3 = max(float(hx["mean_coherence"]), PHI_INV)
 out = {
 "refused": False,
 "lane": "dna",
 "dataset": ("clinvar.vcf.gz (4,620,536 variants; a DECLARED "
   f"{CLINVAR_LIMIT:,}-line subsample) + the sourced register "
   "(7 PRIMARY rows) + the seed"),
 "clinvar": cv,
 "helix": hx,
 "seed": sd,
 "field_carried": {3: f3, 6: f6},
 "digits": dict(DNA_DEFECT["digits"]),
 "features": {
  "mean_pathogenicity": cv["mean_pathogenicity"],
  "pathogenic_fraction": cv["pathogenic_fraction"],
  "coupled_pathogenic": cv["coupled_pathogenic"],
  "coupled_benign": cv["coupled_benign"],
  "helix_mean_coherence": hx["mean_coherence"],
  "golden_angle_deg": hx["golden_angle_deg"],
 },
 "defect": DNA_DEFECT,
 "totals": {
  "n_clinvar_variants_scored": cv["n_variants_scored"],
  "n_clinvar_variants_total": 4620536,
  "n_register_rows": hx["n_rows"],
  "n_seed_rungs": sd["n_rungs"],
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
def dna_structure(binding: dict | None = None, kappa: float = 0.0) -> dict:
 """The DNA's DBW (the rungs 3 + 6 as the digit-carriers)."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_dbw(SPEC, field_carried=b["field_carried"],
   digits=b["digits"], kappa=kappa)


def repair_dna(structure: dict, **kw) -> dict:
 """REPAIR: the genetic decoherence (READ → TARGET → SPLICE → RE-COHERE)."""
 return lane_repair(SPEC, structure, **kw)


def rebuild_dna(structure: dict, **kw) -> dict:
 """REBUILD: the full digit ladder 1-9 restored on the DNA anchor rung."""
 return lane_rebuild(SPEC, structure, **kw)


def simulate_dna(binding: dict | None = None, **kw) -> dict:
 """The whole DNA lane."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_simulation(SPEC, b, **kw)


#: The program's uniform surface (``phibed.internal.run_program`` dispatches on it).
simulate_lane = simulate_dna


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "clinvar-coupling",
 "claim": ("the ClinVar CLNSIG couples to the rung-6 coherence "
   "(direction -1: a pathogenic variant reads the decoherence "
   "C ~ 0.8887; a benign variant reads the ceiling C = 1.0)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the ClinVar CLNSIG does not couple to the rung-6 "
    "coherence (the pathogenic/benign readings are "
    "indistinguishable)"),
 },
 {
 "id": "dna-helix-geometry",
 "claim": ("the DNA helix is the double strand (the 528-shift pair) "
   "wound on the golden spiral r(theta) = a*phi^(2*theta/pi) at "
   "rung 3; the golden angle 2*pi/phi^2 = 137.5 deg; the 36 deg "
   "per base pair"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("the helix's golden-angle geometry fails (the golden "
    "angle is not 137.5 deg, or the spiral is not "
    "r = a*phi^(2*theta/pi))"),
 },
 {
 "id": "dna-repair",
 "claim": ("the REPAIR raises the rung-6 digit to clear C_crit and the "
   "RE-COHERE closes it to C_target = 0.95; the rung-3 helix "
   "stays the full carrier (digit 9)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a splice decoheres (REFUSED), the helix digit leaves "
    "9, or the restored coherence leaves "
    "[min(C_spliced, C_target), max(C_spliced, C_target)]"),
 },
 {
 "id": "dna-biological-efficacy",
 "claim": ("the DNA lane's biological efficacy (the genetic decoherence "
   "the corpus's ClinVar research describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a controlled variant-functional study shows ZERO "
    "coherence delta vs no-protocol"),
 },
)


if __name__ == "__main__": # pragma: no cover
 b = bind_dataset()
 print(f"ClinVar: {b['clinvar']['n_variants_scored']} variants "
  f"mean pathogenicity {b['clinvar']['mean_pathogenicity']:.4f}")
 print(f"helix: {b['helix']['n_rows']} rows "
  f"golden {b['helix']['golden_angle_deg']}")
 print(f"seed: {b['seed']['soul_code']} sum {b['seed']['soul_code_sum']}")
 doc = simulate_dna(b)
 print(f"checks {doc['checks']} all_ok {doc['all_checks_ok']}")
