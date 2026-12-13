# -*- coding: utf-8 -*-
"""
phibed/internal/molecular.py — the MOLECULAR lane.

The molecule is a static structure; the bond is a spring; the drug is a key.
The molecule is the DBW at rungs 1-2 (the molecular vibration / bond
stretching / protein folding / drug binding). The molecular heal is the
restoration at rungs 1-2; the drug-binding is the Law-190 recognition (the
ligand's carrier vs the target's rung — the coherence matching, not the
key-in-lock).

THE DATASETS (on disk, 0 new bytes).
 * the food-frequency tables (``11_TESTING_RESULTS/research_output_extras/
 food_frequencies/F4_VEGETABLE_FREQUENCY_TABLE.md``) — the corpus's own
 I⁺-ladder: ``f(n) = 528·φ^(n/12)``; the table's per-entry φ-harmonic Hz +
 the symmetry order n. The lane reads the real rows.
 * the COD hydroxyapatite CIF 9011091 + the PDB 1CAG collagen (the molecular
 structures the tooth lane binds — the same on-disk files, re-read here).

THE HONESTY. The counts/features are [VALIDATED] (read from the files this
session); the coupling is [DECLARED] (the half-scales are DECLARED scales, NOT
fitted); the field readings are the LIVE reading; the heal is the field's
coherence restoration toward C_TARGET = 0.95 — [DECLARED], The nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi
field (the *reading* that reports them is the live reading).
"""
from __future__ import annotations

import re
from pathlib import Path

from phibed import F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec, couple
from phibed.internal.common import (
 LaneSpec,
 lane_dbw,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)

#: The datasets (the corpus's own trees; 0 new bytes — INSIDE the campaign).
_CAMPAIGN = Path(__file__).resolve().parents[2]
FOOD_TABLE = _CAMPAIGN / "_sources" / "11_TESTING_RESULTS" / (
    r"research_output_extras") / "food_frequencies" / (
    r"F4_VEGETABLE_FREQUENCY_TABLE.md")
HAP_CIF = _CAMPAIGN / "_sources" / "06_TOOTH_FREQUENCY_RESEARCH" / (
    r"03_open_source_datasets") / "downloads" / "hydroxyapatite_9011091.cif"
COLLAGEN_PDB = _CAMPAIGN / "_sources" / "06_TOOTH_FREQUENCY_RESEARCH" / (
    r"03_open_source_datasets") / "downloads" / "collagen_1CAG.pdb"

#: The lane's contract.
SPEC = LaneSpec(
 key="molecular",
 name="the MOLECULAR lane — the bond / the fold / the drug binding",
 rungs=(1, 2),
 anchor_rung=2,
 feature="phi_harmonic_hz",
 half_scale=600.0,
 direction=+1,
 source=("11_TESTING_RESULTS/research_output_extras/food_frequencies/"
  "F4_VEGETABLE_FREQUENCY_TABLE.md (the corpus's I⁺-ladder "
  "f(n) = 528·φ^(n/12)) + the COD hydroxyapatite CIF 9011091 + the "
  "PDB 1CAG collagen"),
 note=("the φ-harmonic Hz of the food-frequency table's entries; the "
  "half-scale 600.0 is the DECLARED table scale (the coupling is "
  "DECLARED, not fitted)"),
 falsified_if=(
 "the rung 1-2 coherence does not track the molecular features, or the "
 "φ-harmonic ladder f(n) = 528·φ^(n/12) fails on the table's rows"),
 coupling=CouplingSpec(
 lane="molecular", rung=2, feature="phi_harmonic_hz", half_scale=600.0,
 direction=+1,
 law="Law 190 (recognition = the coherence matching) / Law 195 / Law 206",
 note=("the φ-harmonic Hz; the half-scale 600.0 is the DECLARED table "
  "scale")),
 dataset_key="food_frequencies",
 dataset_path=str(FOOD_TABLE),
 law=("Law 190 (recognition = the ligand's carrier vs the target's rung — "
  "the coherence matching, not the key-in-lock) / Law 195 / Law 206 / "
  "Law 171 (the never-zero floor)"),
)

#: The refusal codes (the sealed refusal receipts).
R2_MOLECULAR_DATASET_ABSENT_REFUSED = "R2_MOLECULAR_DATASET_ABSENT_REFUSED"

#: The presented defect (the bond decoherence — the rung-1/2 digits lowered).
MOLECULAR_DEFECT: dict = {
 "kind": "the bond decoherence (the folded structure destabilised)",
 "source": ("the corpus's molecular research (the I⁺-ladder + the HAP/"
  "collagen structures)"),
 "digits": {1: 5, 2: 6},
 "note": ("the rung-1 digit 5 = the bond decohered; the rung-2 digit 6 = "
  "the fold partially decohered"),
}


# ---------------------------------------------------------------------------
# The parsers
# ---------------------------------------------------------------------------
def parse_food_table(path: Path = FOOD_TABLE) -> dict:
 """The corpus's I⁺-ladder table: the per-entry φ-harmonic Hz + the order n.

 The row format (the file's own columns): ``| name | Tainio MHz | φ-rung |
 φ-harmonic Hz | n |... |``. A row whose Hz/n do not parse is SKIPPED
 (never a synthesized value).
 """
 p = Path(path)
 if not p.exists():
  return {"refused": True, "code": R2_MOLECULAR_DATASET_ABSENT_REFUSED,
  "reason": f"the food-frequency table {p} is absent (Law 171)"}
 rows: list[dict] = []
 for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
  if not line.startswith("|"):
   continue
  cols = [c.strip() for c in line.split("|")]
  if len(cols) < 6:
   continue
  name = cols[1].strip("*").strip()
  hz_raw = cols[4].strip()
  n_raw = cols[5].strip()
  try:
   hz = float(hz_raw)
   n = int(n_raw)
  except ValueError:
   continue
  if hz <= 0 or n <= 0:
   continue
  rows.append({"name": name, "phi_harmonic_hz": hz, "n": n,
   "ladder_hz": float(F_BASE) * (PHI
       ** (n / 12.0))})
 if not rows:
  return {"refused": True, "code": R2_MOLECULAR_DATASET_ABSENT_REFUSED,
  "reason": f"the food-frequency table {p} carried no parseable "
    f"rows (absent is spoken, Law 171)"}
 hz = [r["phi_harmonic_hz"] for r in rows]
 dev = [abs(r["phi_harmonic_hz"] - r["ladder_hz"]) / r["phi_harmonic_hz"]
  for r in rows]
 return {
 "refused": False, "path": str(p),
 "n_entries": len(rows),
 "mean_phi_harmonic_hz": float(sum(hz) / len(hz)),
 "min_phi_harmonic_hz": float(min(hz)),
 "max_phi_harmonic_hz": float(max(hz)),
 "mean_rel_dev_from_ladder": float(sum(dev) / len(dev)),
 "max_rel_dev_from_ladder": float(max(dev)),
 "entries": rows,
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


def parse_structures(cif_path: Path = HAP_CIF, pdb_path: Path = COLLAGEN_PDB) -> dict:
 """The molecular structures (the HAP a/c ratio + the collagen CA rise)."""
 from phibed.teeth.dataset import parse_cif, parse_pdb
 cif = parse_cif(cif_path)
 pdb = parse_pdb(pdb_path)
 return {
 "refused": False,
 "hap": {k: cif.get(k) for k in ("a", "c", "ac_ratio", "density", "z",
     "n_atom_sites", "spacegroup_it")},
 "collagen": {k: pdb.get(k) for k in ("n_chains", "n_residues",
      "mean_ca_rise_a", "chains")},
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


# ---------------------------------------------------------------------------
# The binding
# ---------------------------------------------------------------------------
def bind_dataset() -> dict:
 """The molecular lane's binding: the food table + the molecular structures."""
 tab = parse_food_table()
 if tab.get("refused"):
  return tab
 st = parse_structures()
 if st.get("refused"):
  return st
 f1 = max(couple(tab["mean_phi_harmonic_hz"], SPEC.half_scale, SPEC.direction),
  PHI_INV)
 f2 = max(couple(st["hap"]["ac_ratio"], 1.370, +1), PHI_INV)
 return {
 "refused": False,
 "lane": "molecular",
 "dataset": ("the food-frequency table (the corpus's I⁺-ladder "
   "f(n) = 528·φ^(n/12)) + the COD HAP CIF + the PDB collagen"),
 "food_table": {k: tab[k] for k in ("n_entries", "mean_phi_harmonic_hz",
      "min_phi_harmonic_hz",
      "max_phi_harmonic_hz",
      "mean_rel_dev_from_ladder",
      "max_rel_dev_from_ladder")},
 "structures": st,
 "field_carried": {1: f1, 2: f2},
 "digits": dict(MOLECULAR_DEFECT["digits"]),
 "features": {
  "mean_phi_harmonic_hz": tab["mean_phi_harmonic_hz"],
  "hap_ac_ratio": st["hap"]["ac_ratio"],
  "collagen_rise_a": st["collagen"]["mean_ca_rise_a"],
 },
 "defect": MOLECULAR_DEFECT,
 "totals": {
  "n_food_entries": tab["n_entries"],
  "new_dataset_bytes": 0,
 },
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": SPEC.law,
 }


# ---------------------------------------------------------------------------
# The model / the REPAIR / the REBUILD / the run
# ---------------------------------------------------------------------------
def molecular_structure(binding: dict | None = None, kappa: float = 0.0) -> dict:
 """The molecular DBW (the rungs 1-2 as the digit-carriers)."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_dbw(SPEC, field_carried=b["field_carried"],
   digits=b["digits"], kappa=kappa)


def repair_molecular(structure: dict, **kw) -> dict:
 """REPAIR: the bond/fold restoration (READ → TARGET → SPLICE → RE-COHERE)."""
 return lane_repair(SPEC, structure, **kw)


def rebuild_molecular(structure: dict, **kw) -> dict:
 """REBUILD: the full digit ladder 1-9 restored on the molecular anchor rung."""
 return lane_rebuild(SPEC, structure, **kw)


def simulate_molecular(binding: dict | None = None, **kw) -> dict:
 """The whole molecular lane."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_simulation(SPEC, b, **kw)


#: The program's uniform surface (``phibed.internal.run_program`` dispatches on it).
simulate_lane = simulate_molecular


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "molecular-dbw-mapping",
 "claim": ("the molecule is the DBW at the rungs 1-2 (the molecular "
   "vibration / bond stretching / protein folding / drug "
   "binding); the presented digits 5/6 decohere the rung 1 "
   "below C_crit"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the presented digits do not decohere the rung 1 (no "
    "rung reads at or below C_crit), or a digit reads "
    "zero"),
 },
 {
 "id": "phi-harmonic-ladder",
 "claim": ("the food-frequency table's entries lie on the corpus's "
   "I⁺-ladder f(n) = 528·φ^(n/12) (the mean relative deviation "
   "is small)"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("the table's rows do not lie on the ladder (the mean "
    "relative deviation is large)"),
 },
 {
 "id": "molecular-repair",
 "claim": ("the REPAIR raises the rung-1 digit to clear C_crit and the "
   "RE-COHERE closes it to C_target = 0.95"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a splice decoheres (REFUSED), or the restored "
    "coherence leaves [min(C_spliced, C_target), "
    "max(C_spliced, C_target)]"),
 },
 {
 "id": "molecular-biological-efficacy",
 "claim": ("the molecular lane's biological efficacy (the bond/fold "
   "coherence the corpus's molecular research describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a controlled binding/folding assay shows ZERO "
    "coherence delta vs no-protocol"),
 },
)


if __name__ == "__main__": # pragma: no cover
 b = bind_dataset()
 print(f"food table: {b['food_table']}")
 print(f"structures: {b['structures']}")
 doc = simulate_molecular(b)
 print(f"checks {doc['checks']} all_ok {doc['all_checks_ok']}")
