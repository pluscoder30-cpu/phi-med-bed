# -*- coding: utf-8 -*-
"""phibed/families/organ_vital.py — the LIVER + KIDNEY family (the metabolic / filter pair).

THE PAIR. The owner's mission (``docs/2026-11-19-F-liver-kidney.md`` §1): the
nanobots are the **ferry crew** and the **construction crew** for the body's two
great processors.

  LIVER (the metabolic processor; the anchor rung 5 = the reaction rate)
   L1  fatty liver reversal   rungs 5/2/6   the FERRY arm — the stored fat out, load by load
   L2  cirrhosis              rungs 7/2/1   the SCAFFOLD arm — dismantle the scar, hold the pattern, rebuild
   L3  load-sharing           rungs 5/6     the ASSIST arm — pre-ferry the worst toxins while the filter is down

  KIDNEY (the filter; the anchor rung 5 = the filtration rate)
   K1  filtration assist      rungs 5/1/6   the ASSIST arm — ride the blood, tag-and-ferry the waste (no machine)
   K2  stones                 rungs 3/2/5   the FERRY arm — dismantle the crystal, ferry the grit
   K3  filter-unit repair     rungs 1/5/2   the SCAFFOLD arm — scaffold the nephrons, stand the crew down

EVERY MODULE IS THE SAME OBJECT — a ``LaneSpec`` node (the build's own lane
contract, ``phibed/internal/common.py:118``) plus a ``NanobotProgram`` (the
build's own declarative record, ``phibed/nanobots/program.py:234``) — at its
own ``(rung, digit, variant)`` address. Nothing is reimplemented:

  the lane DBW / REPAIR / REBUILD / the κ-sweep / the degenerate limit / the
    κ=1 floor / the invariant / the dose ledger / the CARRY
      — ``phibed/internal/common.py`` (the shared engine)
  the CHARGE / ZAP / CLEAN (the discharge across C_crit; the decoherence to
    the φ-ground; the Law-583 clearance)
      — ``phibed/internal/electro.py:179-347`` (REUSED, never re-declared)
  the digit clearing ``d*``, the Law-190 lock-on, the variant assignment
      — ``phibed/nanobots/mission.py:161-168`` · ``program.py`` · ``squads.py:62-76``
  the Law-190 scaffold projection
      — ``phibed/nanobots/template.py:95-136``

THE FIELD READINGS. The per-rung ``field_carried`` readings are the DESIGN's
§5.2 worked ledger, every one of them REPRODUCED from the build's own coupling
(``phibed/datasets/coupling.py:109-131``) or read from a REAL results file:

  the liver's rung-5 field  = ``couple(30·φ, 30, +1)``        = 0.936281  (the φ-``CL_H``)
  the pair's rung-2 field   = ``couple(624.7476, 600, +1)``   = 0.918276  (the I⁺-ladder mean)
  the pair's rung-6 field   = the ClinVar coupled mean        = 0.923135  (dna_clinvar_summary.json)
  the pair's rung-1 field   = the coupled floor               = 0.833181  (coupling.py:49)
  the liver's rung-7 field  = the arrhythmia baseline         = 0.899051  (organ_binding.json)
  the kidney's rung-5 field = ``couple(120/φ, 120, +1)``      = 0.896900  (the φ-``GFR``)
  the kidney's rung-3 field = the fracture coupled baseline   = 0.906002  (dataset_calibration.json)

The readings are the DECLARED dataset-coupled reading (``[DECLARED]``); the
nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field (the
*reading* that reports them is the live reading). The floor is never zero
(φ⁻¹ = 0.6180339887, Law 171; the deep floor φ⁻³ = 0.2360679775); the digits are
1-9, NO ZERO; the invariant 528·φ⁹ = 40,134.946166 Hz is conserved on every
rung. The verdict is ``[DECLARED]``.

THE TWO CLOCKS (declared separately, never merged; the design's §6):
  the ACTIVITY clock — the session (the zap = the SESSION'S 3600 cycles;
    the escort's transit ~hours) — the fast end; the ASSIST crew (L3, K1) sits here
  the TISSUE clock — the φ-scaled remodeling (the fat load's fall / the scar's
    remodeling / the grit's passage / the nephron's regrowth) — the slow end;
    the REPAIR (L2, K3) sits here
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from phibed import (
 C_CRIT,
 C_TARGET,
 F_BASE,
 GAMMA,
 PHI,
 PHI_INV,
 VOID_GUARD,
)
from phibed.datasets.coupling import COUPLED_FLOOR, CouplingSpec, couple
from phibed.datasets.healing import SESSION_CYCLES
from phibed.internal import electro
from phibed.internal.common import LaneSpec, document_sha256, lane_simulation
from phibed.nanobots.mission import digit_clearing_crit
from phibed.nanobots.program import TECHNIQUES, build_program, validate_program
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.nanobots.squads import assign_type
from phibed.nanobots.template import coherence_projection
from phibed.register.helix import ladder_depth, ladder_rung_hz

#: The family's schema tag (the record's format).
# HOOKUP (Hookup Piece 16, map row H20): this module's patient counts
# run from the finished NanoPatientModel library in its field form
# (CREATED-RUN at its design-battery label, Board P-034 CLOSED) — the
# created tree's parent placed first on PYTHONPATH binds the import
# below to the created tree, and the patient counts are patient_total
# read-backs over the module's own tally lists at their deciding sites
# (each module binding's n_rungs / n_targeted totals, and run_pair's
# n_modules / n_refused). The surface carries integer quantities only;
# this module's float quantities (the field-carried values, the
# projections, the ledgers' float totals) carry no quantity on it and
# stand in the module's own forms at their labels.
import nanopatientmodel

SCHEMA = "phibed/organ-vital-v1"

#: The refusal codes (the sealed refusal receipts).
R2_ORGAN_VITAL_UNKNOWN_MODULE_REFUSED = "R2_ORGAN_VITAL_UNKNOWN_MODULE_REFUSED"
R2_ORGAN_VITAL_WRONG_ORGAN_REFUSED = "R2_ORGAN_VITAL_WRONG_ORGAN_REFUSED"
R2_ORGAN_VITAL_NO_SPEC_REFUSED = "R2_ORGAN_VITAL_NO_SPEC_REFUSED"
R2_ORGAN_VITAL_KAPPA_RANGE_REFUSED = "R2_ORGAN_VITAL_KAPPA_RANGE_REFUSED"
R2_ORGAN_VITAL_CYCLES_REFUSED = "R2_ORGAN_VITAL_CYCLES_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9
assert COUPLED_FLOOR == C_CRIT + (1.0 - C_CRIT) * PHI_INV

#: The φ-split of the Law-583 clearance (the eaten fraction φ⁻¹; the escorted
#: fraction φ⁻² = 1 − φ⁻¹; the two sum to 1, never zero).
FERRY_EATEN = PHI_INV
FERRY_ESCORTED = 1.0 - PHI_INV


# ---------------------------------------------------------------------------
# The refusal envelope
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, **extra) -> dict:
 """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
 d = {
  "ok": False,
  "refused": True,
  "refusal_code": code,
  "refusal_reason": reason,
  "floor": PHI_INV,
 }
 d.update(extra)
 return d


# ---------------------------------------------------------------------------
# The declared field readings (the design's §5.2 ledger, reproduced)
# ---------------------------------------------------------------------------
#: The liver's φ-modified hepatic clearance ``CL_H = 30·φ`` (L/h).
CL_H_PHI = 30.0 * PHI
#: The kidney's φ-modified glomerular filtration ``GFR = 120/φ`` (mL/min).
GFR_PHI = 120.0 / PHI
#: The food-frequency I⁺-ladder mean (Hz; 70 entries).
I_PLUS_MEAN_HZ = 624.7476
#: The ClinVar coupled mean (the real VCF's 200,000-line subsample).
CLINVAR_COUPLED_MEAN = 0.923135254277763
#: The arrhythmia cohort's coupled baseline (the organ flow).
ARRHYTHMIA_BASELINE = 0.8990509967408417
#: The fracture cohort's coupled baseline (the bone lane).
FRACTURE_BASELINE = 0.9060022618062767

#: The per-module per-rung field declarations. ``coupling`` entries are the
#: build's own saturating map (``couple``); ``declared`` entries are the real
#: results-file readings (the source is carried verbatim).
_FIELD_DECLS: dict[str, dict[int, dict]] = {
 "fatty_liver": {
  5: {"kind": "coupling", "value": CL_H_PHI, "half_scale": 30.0,
   "direction": +1, "feature": "cl_h_phi",
   "source": ("01_phi_medicine_theory.md:116-126 + 02_phi_medicine_tables.md:47 "
    "(the φ-CL_H = 30·φ = 48.5410196620 L/h; K = 30)")},
  2: {"kind": "coupling", "value": I_PLUS_MEAN_HZ, "half_scale": 600.0,
   "direction": +1, "feature": "i_plus_ladder_hz",
   "source": ("phibed/teeth/rebuild.py:954-955 (the food-frequency I⁺-ladder, "
    "70 entries, mean 624.7476 Hz; K = 600)")},
  6: {"kind": "declared", "value": CLINVAR_COUPLED_MEAN,
   "feature": "clinvar_coupled_mean",
   "source": ("phibed/internal/results/dna_clinvar_summary.json (the coupled "
    "mean 0.923135 of the 200,000-line ClinVar subsample)")},
 },
 "cirrhosis": {
  7: {"kind": "declared", "value": ARRHYTHMIA_BASELINE,
   "feature": "organ_flow_baseline",
   "source": ("phibed/internal/results/organ_binding.json (the arrhythmia "
    "cohort's coupled baseline 0.899051 — the organ flow)")},
  2: {"kind": "coupling", "value": I_PLUS_MEAN_HZ, "half_scale": 600.0,
   "direction": +1, "feature": "i_plus_ladder_hz",
   "source": ("phibed/teeth/rebuild.py:954-955 (the I⁺-ladder mean 624.7476 Hz; "
    "K = 600)")},
  1: {"kind": "declared", "value": COUPLED_FLOOR, "feature": "coupled_floor",
   "source": ("phibed/datasets/coupling.py:49 (C_crit + (1−C_crit)·φ⁻¹ = "
    "0.8331813101 — the coupled floor)")},
 },
 "load_sharing": {
  5: {"kind": "coupling", "value": CL_H_PHI, "half_scale": 30.0,
   "direction": +1, "feature": "cl_h_phi",
   "source": ("01_phi_medicine_theory.md:116-126 + 02_phi_medicine_tables.md:47 "
    "(the φ-CL_H = 30·φ; K = 30)")},
  6: {"kind": "declared", "value": CLINVAR_COUPLED_MEAN,
   "feature": "clinvar_coupled_mean",
   "source": ("phibed/internal/results/dna_clinvar_summary.json (the coupled "
    "mean 0.923135)")},
 },
 "filtration_assist": {
  5: {"kind": "coupling", "value": GFR_PHI, "half_scale": 120.0,
   "direction": +1, "feature": "gfr_phi",
   "source": ("01_phi_medicine_theory.md:138-148 + 02_phi_medicine_tables.md:53 "
    "(the φ-GFR = 120/φ = 74.1640786500 mL/min; K = 120)")},
  1: {"kind": "declared", "value": COUPLED_FLOOR, "feature": "coupled_floor",
   "source": ("phibed/datasets/coupling.py:49 (the coupled floor 0.8331813101)")},
  6: {"kind": "declared", "value": CLINVAR_COUPLED_MEAN,
   "feature": "clinvar_coupled_mean",
   "source": ("phibed/internal/results/dna_clinvar_summary.json (the coupled "
    "mean 0.923135)")},
 },
 "stones": {
  3: {"kind": "declared", "value": FRACTURE_BASELINE,
   "feature": "fracture_coupled_baseline",
   "source": ("phibed/datasets/results/dataset_calibration.json:142-175 (the "
    "fracture cohort's coupled baseline 0.906002)")},
  2: {"kind": "coupling", "value": I_PLUS_MEAN_HZ, "half_scale": 600.0,
   "direction": +1, "feature": "i_plus_ladder_hz",
   "source": ("phibed/teeth/rebuild.py:954-955 (the I⁺-ladder mean 624.7476 Hz; "
    "K = 600)")},
  5: {"kind": "coupling", "value": GFR_PHI, "half_scale": 120.0,
   "direction": +1, "feature": "gfr_phi",
   "source": ("02_phi_medicine_tables.md:53 (the φ-GFR = 120/φ; K = 120)")},
 },
 "filter_unit_repair": {
  1: {"kind": "declared", "value": COUPLED_FLOOR, "feature": "coupled_floor",
   "source": ("phibed/datasets/coupling.py:49 (the coupled floor 0.8331813101)")},
  5: {"kind": "coupling", "value": GFR_PHI, "half_scale": 120.0,
   "direction": +1, "feature": "gfr_phi",
   "source": ("02_phi_medicine_tables.md:53 (the φ-GFR = 120/φ; K = 120)")},
  2: {"kind": "coupling", "value": I_PLUS_MEAN_HZ, "half_scale": 600.0,
   "direction": +1, "feature": "i_plus_ladder_hz",
   "source": ("phibed/teeth/rebuild.py:954-955 (the I⁺-ladder mean 624.7476 Hz; "
    "K = 600)")},
 },
}

#: The per-module presented defect digits (the design's §5.2 ledger).
_DIGIT_DECLS: dict[str, dict[int, int]] = {
 "fatty_liver": {5: 4, 2: 5, 6: 3},
 "cirrhosis": {7: 3, 2: 5, 1: 6},
 "load_sharing": {5: 4, 6: 3},
 "filtration_assist": {5: 4, 1: 5, 6: 3},
 "stones": {3: 3, 2: 5, 5: 4},
 "filter_unit_repair": {1: 5, 5: 4, 2: 5},
}

#: The per-module real-dataset features (the honest ``[VALIDATED]`` numbers).
_FEATURES: dict[str, dict] = {
 "fatty_liver": {
  "cl_h_phi_l_h": CL_H_PHI,
  "i_plus_ladder_mean_hz": I_PLUS_MEAN_HZ,
  "clinvar_coupled_mean": CLINVAR_COUPLED_MEAN,
  "clinvar_mean_pathogenicity": 0.427245,
  "clinvar_pathogenic_fraction": 0.054085,
 },
 "cirrhosis": {
  "collagen_ca_rise_a": 3.7998,
  "i_plus_ladder_mean_hz": I_PLUS_MEAN_HZ,
  "organ_flow_baseline": ARRHYTHMIA_BASELINE,
  "coupled_floor": COUPLED_FLOOR,
 },
 "load_sharing": {
  "cl_h_phi_l_h": CL_H_PHI,
  "clinvar_coupled_mean": CLINVAR_COUPLED_MEAN,
  "homd_n_sequences": 6600,
  "homd_n_species": 802,
  "homd_n_bases": 10053039,
 },
 "filtration_assist": {
  "gfr_phi_ml_min": GFR_PHI,
  "clinvar_coupled_mean": CLINVAR_COUPLED_MEAN,
  "ecg_n_records": 513,
  "coupled_floor": COUPLED_FLOOR,
 },
 "stones": {
  "hap_a_angstrom": 9.424,
  "hap_c_angstrom": 6.879,
  "fracatlas_n": 4085,
  "fracatlas_n_fracture": 719,
  "fracatlas_n_non_fracture": 3366,
  "fracture_coupled_baseline": FRACTURE_BASELINE,
 },
 "filter_unit_repair": {
  "collagen_ca_rise_a": 3.7998,
  "gfr_phi_ml_min": GFR_PHI,
  "i_plus_ladder_mean_hz": I_PLUS_MEAN_HZ,
  "coupled_floor": COUPLED_FLOOR,
 },
}


# ---------------------------------------------------------------------------
# The module descriptor
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class OrganVitalModule:
 """One LIVER/KIDNEY module: the LaneSpec node + its live reading + its
  classical statement / hidden zero / φ-form / instrument / dataset / clocks /
  the FALSIFIED-IF (the design's §1-§6, one row of the pair)."""

 key: str
 organ: str
 spec: LaneSpec
 technique: str
 classical: str
 hidden_zero: str
 phi_form: str
 instrument: tuple[dict, ...]
 dataset: dict
 clocks: dict
 crew: str
 clock_end: str
 exit_route: str
 success_criterion: str


# ---------------------------------------------------------------------------
# The six modules (the design's §2-§3, the flag)
# ---------------------------------------------------------------------------
def _inst(name: str, source: str, reads: str) -> dict:
 return {"name": name, "source": source, "reads": reads}


_MODULES_TUPLE: tuple[OrganVitalModule, ...] = (
 OrganVitalModule(
  key="fatty_liver",
  organ="liver",
  spec=LaneSpec(
   key="fatty_liver",
   name="the FATTY LIVER lane — the steatosis load ferried out, load by load",
   rungs=(5, 2, 6),
   anchor_rung=5,
   feature="cl_h_phi",
   half_scale=30.0,
   direction=+1,
   source=("docs/2026-11-19-F-liver-kidney.md §2.1 (the φ-CL_H coupling, K=30) "
    "+ 01_phi_medicine_theory.md:116-126 + 02_phi_medicine_tables.md:47"),
   note=("the liver's metabolic rung 5 (the β-oxidation burn) + the bond rung 2 "
    "(the triglyceride's ester bond) + the routing rung 6 (the Kupffer / the "
    "phase-II conjugation); the ferry is the Law-583 split (the eaten fraction "
    "+ the escorted fraction)"),
   falsified_if=(
    "a controlled longitudinal liver-fat imaging / enzyme (ALT/AST) study "
    "shows ZERO delta vs no-protocol, or the φ-modified hepatic clearance "
    "CL_H = 30·φ does not couple to the rung-5 coherence"),
   coupling=CouplingSpec(
    lane="liver", rung=5, feature="cl_h_phi", half_scale=30.0, direction=+1,
    law=("Law 195 (coherence maintenance) / Law 206 (saturating) / Law 583 "
     "(the clearance handoff)"),
    note=("the hepatic clearance's coherence rises with the φ-modified "
     "CL_H = 30·φ = 48.5410196620 L/h; the half-scale 30 L/h is the DECLARED "
     "standard clearance")),
   dataset_key="clinvar.vcf.gz+food_frequency_i_plus+xrf_75_metal",
   dataset_path="datasets/genomes/clinvar.vcf.gz",
   law=("Law 2394/2395 (the ladder; the invariant 528·φ⁹ = 40,134.946166 Hz) "
    "/ Law 171 (the never-zero φ⁻¹ floor) / Law 183 (C_crit = 0.563263) / "
    "Law 195 (coherence maintenance) / Law 206 (γ = 0.0118, C_target = 0.95) "
    "/ Law 583 (the clearance handoff) / Law 190 (the tag = the lock-on)")),
  technique="tag_ferry",
  classical=("The fatty liver is a steatosis: the hepatocyte stores "
   "triglyceride droplets; the reversal is the metabolic correction (the "
   "weight loss / the insulin sensitivity); the fat is a static deposit that "
   "mobilises slowly."),
  hidden_zero=("The hepatocyte is a passive sack; the fat is a static load; "
   "the reversal is a slow external diet. (The zero: the fat is a stock, not "
   "a flow — it has no exit address.)"),
  phi_form=("The fat load is a decoherence source at rung 2 (the lipid "
   "droplet's bond) and rung 5 (the burn rate). The charge is d* at rung 5; "
   "the zap is C_crit; the clean is φ⁻¹; the ferry is the Law-583 split — "
   "eaten (the β-oxidation → the body's pools; the phase-II conjugation) vs "
   "escorted (the VLDL export → the peripheral adipose, then the "
   "biliary-enteric route → the gut). The load-by-load is the per-session zap: "
   "each session's discharge clears min(D, ΔC_zap) of the load; the ferry "
   "repeats session by session."),
  instrument=(
   _inst("the field view (the VoxelGrid)", "phibed/readouts.py:103-142",
    "the spatial coherence extent of the liver's rung"),
   _inst("the φ-comb", "phibed/readouts.py:145-169",
    "the 528·φⁿ temporal ladder the ferry rides"),
   _inst("the XRF ear (the plugin)", "phibed/ears/xrf_ear.py:24-78",
    "the hepatic metal load (the Fe/Cu/Zn the fatty liver accumulates)"),
   _inst("the rung lane", "phibed/readouts.py:265-306",
    "the per-rung FIELD-CARRIED coherence (the LiveEarModel reading)"),
  ),
  dataset={
   "key": "clinvar.vcf.gz+food_frequency_i_plus+xrf_75_metal",
   "primary": "datasets/genomes/clinvar.vcf.gz",
   "n": 4620536,
   "scored": 200000,
   "features": _FEATURES["fatty_liver"],
   "companions": ("the food-frequency I⁺-ladder (70 entries, mean 624.7476 Hz "
    "— phibed/teeth/rebuild.py:954-955) + the XRF 75-metal register "
    "(XRF/engine/metals.py:185) + the HOMD 16S (the gut microbiome)"),
   "source": ("phibed/internal/results/dna_clinvar_summary.json:39-45 + "
    "phibed/teeth/rebuild.py:954-955 + phibed/ears/xrf_ear.py:24-78"),
   "new_dataset_bytes": 0,
  },
  clocks={
   "activity_clock": {"name": "the session (the zap = the session's cycles)",
    "cycles": SESSION_CYCLES, "scale": "immediate"},
   "tissue_clock": {"name": "weeks — the steatosis reversal",
    "days": 84, "scale": "middle"},
  },
  crew="repair",
  clock_end="middle",
  exit_route=("the biliary-enteric route (the escorted fraction → the gut) + "
   "the β-oxidation (the eaten fraction → the body's pools); nothing is "
   "destroyed (Law 583)"),
  success_criterion=("the fat load's coherence rises above C_crit; the liver's "
   "rung-5 field reading clears; the escorted fraction exits (the bile / the "
   "stool)"),
 ),
 OrganVitalModule(
  key="cirrhosis",
  organ="liver",
  spec=LaneSpec(
   key="cirrhosis",
   name="the CIRRHOSIS lane — dismantle the scar, scaffold the regrowth",
   rungs=(7, 2, 1),
   anchor_rung=2,
   feature="i_plus_ladder_hz",
   half_scale=600.0,
   direction=+1,
   source=("docs/2026-11-19-F-liver-kidney.md §2.2 (the collagen PDB 1CAG + "
    "the φ-vascular tree, Law 2629) + phibed/teeth/dataset.py:212-220"),
   note=("the dismantle at rung 7 (the wound-healing rung — the disorganized "
    "tissue); the rebuild at rung 2 (the collagen matrix); the regrowth at "
    "rung 1 (the cell membrane / the tissue repair); the scaffold is the "
    "template's digit (the Law-190 projection → 1.0)"),
   falsified_if=(
    "the rebuilt site does not match the template (the Law-190 projection "
    "< 1.0); the coherence stays <= C_crit; a splice decoheres (REFUSED); or "
    "a controlled scar/liver study shows ZERO pattern delta vs no-protocol"),
   coupling=CouplingSpec(
    lane="collagen", rung=2, feature="i_plus_ladder_hz", half_scale=600.0,
    direction=+1,
    law=("Law 195 (coherence maintenance) / Law 206 (saturating) / Law 184 "
     "(the self-similarity — the same pattern at every scale)"),
    note=("the collagen matrix's coherence rises with the I⁺-ladder mean "
     "(the food-frequency substrate coupling); the half-scale 600 Hz is the "
     "DECLARED ladder scale")),
   dataset_key="collagen_pdb_1cag+hap_cif_9011091",
   dataset_path="datasets/collagen/pdb_1cag",
   law=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 190 (the "
    "recognition — the pattern is the template) / Law 184 (the "
    "self-similarity) / Law 176 (the carrier recursion — the build)")),
  technique="scaffold_build",
  classical=("The cirrhosis is the scar tissue (the disorganized collagen) "
   "strangling a working organ; the response is the transplant (the organ is "
   "replaced); the liver's own regrowth is messy (it rebuilds nodules, not "
   "lobules)."),
  hidden_zero=("The liver is a static organ; the scar is a fixed weave; the "
   "exit is the transplant (the organ is replaced from outside). (The zero: "
   "the pattern is not restored — the patch and the repair are the same.)"),
  phi_form=("HOLD THE PATTERN — the scaffold is the template's digit (the "
   "liver's original φ-lobule pattern, Law 2629); the Law-190 projection of "
   "the reading onto the template reads 1.0. DISMANTLE — the scar's "
   "disorganized collagen is the decoherence source at rung 7; the digit "
   "splice clears it to φ⁻¹. BUILD — the collagen matrix (the PDB 1CAG) is "
   "deposited in the template's pattern (the Law-176 carrier recursion + the "
   "Law-206 constructive progression). SET — the Law-206 restoration; the "
   "site is rebuilt in the original pattern — the difference between a patch "
   "and a repair."),
  instrument=(
   _inst("the XRF ear (the plugin)", "phibed/ears/xrf_ear.py:24-78",
    "the mineral tracking where the scar is mineralized"),
   _inst("the field view (the VoxelGrid)", "phibed/readouts.py:103-142",
    "the spatial coherence extent of the scar"),
   _inst("the register contrast (the DNA register)", "phibed/readouts.py:172-188",
    "the tissue/gene coherence"),
   _inst("the rung lane", "phibed/readouts.py:265-306",
    "the per-rung FIELD-CARRIED coherence"),
  ),
  dataset={
   "key": "collagen_pdb_1cag+hap_cif_9011091",
   "primary": "datasets/collagen/pdb_1cag",
   "n": 674,
   "features": _FEATURES["cirrhosis"],
   "companions": ("the HAP CIF 9011091 (the mineral where the scar calcifies "
    "— phibed/teeth/dataset.py:202-211) + ClinVar (the genetic decoherence "
    "— phibed/internal/dna.py:110-173)"),
   "source": ("phibed/teeth/dataset.py:212-220 (674 atoms · 3 chains · 88 "
    "residues; the CA rise 3.7998 Å) + phibed/teeth/dataset.py:202-211"),
   "new_dataset_bytes": 0,
  },
  clocks={
   "activity_clock": {"name": "the session (the dismantle = the zap)",
    "cycles": SESSION_CYCLES, "scale": "immediate"},
   "tissue_clock": {"name": "months — the scar's remodeling",
    "days": 180, "scale": "slow"},
  },
  crew="repair",
  clock_end="slow",
  exit_route=("the dismantled scar's clearance (Law 583 — the eaten fraction "
   "+ the escorted fraction; the escort → the lymphatic / the renal route)"),
  success_criterion=("the rebuilt site's coherence > C_crit; the pattern "
   "matches the template (the Law-190 projection → 1.0); the digit 9; the "
   "invariant conserved"),
 ),
 OrganVitalModule(
  key="load_sharing",
  organ="liver",
  spec=LaneSpec(
   key="load_sharing",
   name="the LOAD-SHARING lane — the filter gets a crew while it's down",
   rungs=(5, 6),
   anchor_rung=5,
   feature="cl_h_phi",
   half_scale=30.0,
   direction=+1,
   source=("docs/2026-11-19-F-liver-kidney.md §2.3 (the portal patrol; the "
    "φ-vascular tree, Law 2629) + 01_phi_medicine_theory.md:116-126"),
   note=("the flow at rung 5 (the portal flow) + the routing at rung 6 (the "
    "phase-II conjugation); the crew pre-ferries the worst toxins before they "
    "reach the liver — the assist arm"),
   falsified_if=(
    "a controlled blood / urine toxicology panel shows ZERO delta vs "
    "no-protocol, or the XRF elemental reading does not couple to the rung-6 "
    "coherence"),
   coupling=CouplingSpec(
    lane="liver", rung=5, feature="cl_h_phi", half_scale=30.0, direction=+1,
    law=("Law 195 (coherence maintenance) / Law 206 (saturating) / Law 583 "
     "(the clearance handoff)"),
    note=("the portal flow's coherence rises with the φ-modified CL_H = 30·φ; "
     "the half-scale 30 L/h is the DECLARED standard clearance")),
   dataset_key="homd_16s+clinvar+xrf_75_metal",
   dataset_path="datasets/homd/homd_16s",
   law=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 583 / Law 189 "
    "(the coherence transport — the escort's fidelity e^(−d/(φ·λ))) / Law "
    "196 (the φ-branching transport lattice)")),
  technique="tag_ferry",
  classical=("The liver is the body's filter: the portal blood arrives "
   "pre-processed; when the liver fails, the toxins (the ammonia, the "
   "gut-derived load) reach the brain (the hepatic encephalopathy); the "
   "machine is the MARS / the transplant."),
  hidden_zero=("The liver is a passive filter; the toxin is a static solute; "
   "the 'filter down' is a zero (the toxins accumulate; there is no crew). "
   "(The zero: the filter's downtime is unstaffed.)"),
  phi_form=("The portal blood is patrolled at rung 5 (the flow); the agents "
   "pre-ferry the worst toxins before they reach the liver — the ammonia, the "
   "gut-derived load, the endotoxins. The charge is d* at rung 5 (the flow) "
   "or rung 6 (the routing); the zap is C_crit; the clean is φ⁻¹; the ferry "
   "is the Law-583 split — eaten (the agent's enzymatic conjugation → the "
   "body's pools) vs escorted (the renal route → the urine; the biliary route "
   "→ the gut). The load-sharing is the crew's roster: the assist crew runs "
   "while the liver is down; the repair arm (L1/L2) stands up behind it."),
  instrument=(
   _inst("the ECG lanes", "phibed/readouts.py:866-895",
    "the rung-5 flow context (the portal perfusion)"),
   _inst("the ECG lane summary", "phibed/internal/organ.py:101-172",
    "the RR/HRV/QRS organ summary"),
   _inst("the XRF ear (the plugin)", "phibed/ears/xrf_ear.py:24-78",
    "the elemental signature of the portal load"),
   _inst("the telemetry (the two lanes)", "phibed/nanobots/telemetry.py:107-144, 150-239",
    "the mic's auscultation + the Wi-Fi physiology (the vital context)"),
  ),
  dataset={
   "key": "homd_16s+clinvar+xrf_75_metal",
   "primary": "datasets/homd/homd_16s",
   "n": 6600,
   "features": _FEATURES["load_sharing"],
   "companions": ("ClinVar + the XRF 75-metal register + the food-frequency "
    "I⁺-ladder"),
   "source": ("phibed/teeth/dataset.py:193-201 (6,600 sequences / 802 species "
    "/ 10,053,039 bases — the gut microbiome = the portal load's source) + "
    "phibed/internal/results/dna_clinvar_summary.json:39-45"),
   "new_dataset_bytes": 0,
  },
  clocks={
   "activity_clock": {"name": "the session (the portal transit ~minutes)",
    "cycles": SESSION_CYCLES, "scale": "immediate"},
   "tissue_clock": {"name": "weeks — the liver's recovery",
    "days": 42, "scale": "fast"},
  },
  crew="assist",
  clock_end="fast",
  exit_route=("the renal route (the urine) + the biliary-enteric route (the "
   "gut); the circulation is patrolled at the rung-5 flow while the liver "
   "recovers"),
  success_criterion=("the portal toxin load's coherence rises above C_crit; "
   "the escorted fraction exits; the liver's own rung-5 reading clears"),
 ),
 OrganVitalModule(
  key="filtration_assist",
  organ="kidney",
  spec=LaneSpec(
   key="filtration_assist",
   name="the FILTRATION ASSIST lane — dialysis with no machine, no tubes, no chair",
   rungs=(5, 1, 6),
   anchor_rung=5,
   feature="gfr_phi",
   half_scale=120.0,
   direction=+1,
   source=("docs/2026-11-19-F-liver-kidney.md §3.1 (the φ-GFR coupling, K=120) "
    "+ 01_phi_medicine_theory.md:138-148 + 02_phi_medicine_tables.md:53"),
   note=("the filtration rate at rung 5 (the GFR) + the membrane at rung 1 "
    "(the glomerular basement membrane) + the routing at rung 6 (the "
    "mesangial / the waste routing); the assist arm — the crew rides the "
    "blood and does the filter's job internally"),
   falsified_if=(
    "a controlled blood / urine metabolic panel (the urea / the creatinine / "
    "the eGFR) shows ZERO delta vs no-protocol, or the φ-modified GFR 120/φ "
    "does not couple to the rung-5 coherence"),
   coupling=CouplingSpec(
    lane="kidney", rung=5, feature="gfr_phi", half_scale=120.0, direction=+1,
    law=("Law 195 (coherence maintenance) / Law 206 (saturating) / Law 2124 "
     "(the renal clearance's hidden zero)"),
    note=("the filtration's coherence rises with the φ-modified GFR = 120/φ "
     "= 74.1640786500 mL/min; the half-scale 120 mL/min is the DECLARED "
     "standard GFR")),
   dataset_key="clinvar.vcf.gz+ecg_lanes+xrf_75_metal",
   dataset_path="datasets/genomes/clinvar.vcf.gz",
   law=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 583 / Law 189 "
    "(the coherence transport) / Law 2124 (the renal clearance's hidden "
    "zero) / Law 2125 (the countercurrent multiplication)")),
  technique="tag_ferry",
  classical=("A failing kidney means a machine outside the body — hours a day, "
   "several days a week, forever; the machine does the filter's job across a "
   "membrane the body no longer can."),
  hidden_zero=("Dialysis is a machine outside the body. The kidney is a "
   "passive filter; the machine is swapped in from outside; the exit is a "
   "sink. (The zero: the filter is a membrane outside the body; there is no "
   "internal crew.)"),
  phi_form=("The agents ride the blood (rung 5 — the flow) and do the filter's "
   "job internally: tag-and-ferry the waste the kidney is missing (the urea, "
   "the creatinine, the uremic toxins). The charge is d* at rung 5 (the "
   "filtration rate) or rung 6 (the routing); the zap is C_crit; the clean is "
   "φ⁻¹; the ferry is the Law-583 split — eaten (the metabolic reuse → the "
   "body's pools) vs escorted (the renal route → the urine). Dialysis with no "
   "machine, no tubes, no chair: the filter is the field-carried crew, not a "
   "membrane outside the body."),
  instrument=(
   _inst("the ECG lanes", "phibed/readouts.py:866-895",
    "the rung-5 flow / the renal perfusion context"),
   _inst("the ECG lane summary", "phibed/internal/organ.py:101-172",
    "the RR/HRV/QRS organ summary"),
   _inst("the XRF ear (the plugin)", "phibed/ears/xrf_ear.py:24-78",
    "the tissue-channel coherence (the kidney among the measured organs)"),
   _inst("the field view (the VoxelGrid)", "phibed/readouts.py:103-142",
    "the spatial coherence extent of the filter"),
  ),
  dataset={
   "key": "clinvar.vcf.gz+ecg_lanes+xrf_75_metal",
   "primary": "datasets/genomes/clinvar.vcf.gz",
   "n": 4620536,
   "scored": 200000,
   "features": _FEATURES["filtration_assist"],
   "companions": ("the ECG lanes (513 records — phibed/internal/results/"
    "organ_ecg_summary.json:186-195) + the XRF 75-metal register + the HOMD "
    "16S + the food-frequency I⁺-ladder"),
   "source": ("phibed/internal/results/dna_clinvar_summary.json:43 (the "
    "coupled mean 0.923135) + phibed/internal/results/organ_ecg_summary.json:"
    "186-195"),
   "new_dataset_bytes": 0,
  },
  clocks={
   "activity_clock": {"name": "the session (the zap = the session's cycles)",
    "cycles": SESSION_CYCLES, "scale": "immediate"},
   "tissue_clock": {"name": "weeks — the kidney's recovery",
    "days": 21, "scale": "fast"},
  },
  crew="assist",
  clock_end="fast",
  exit_route=("the renal route (the urine); the 'no machine' = the escort is "
   "the field's coherence transport (Law 189), not a dialysate circuit"),
  success_criterion=("the blood's waste-load coherence rises above C_crit; "
   "the escorted fraction exits (the urine); the kidney's rung-5 reading "
   "clears"),
 ),
 OrganVitalModule(
  key="stones",
  organ="kidney",
  spec=LaneSpec(
   key="stones",
   name="the STONES lane — dismantle where they sit, ferry the grit out",
   rungs=(3, 2, 5),
   anchor_rung=3,
   feature="fracture_edge_density",
   half_scale=0.05,
   direction=-1,
   source=("docs/2026-11-19-F-liver-kidney.md §3.2 (the HAP CIF 9011091 + the "
    "FracAtlas edge-density texture) + phibed/teeth/dataset.py:202-211"),
   note=("the crystal lattice at rung 3 + the crystal bond at rung 2 + the "
    "flow at rung 5 (the ureteral peristalsis / the urine flow); the dismantle "
    "is layer by layer (each layer = a session's zap)"),
   falsified_if=(
    "a controlled imaging study (the stone's size / the fragment load) shows "
    "ZERO delta vs no-protocol, or a fragment lodges downstream"),
   coupling=CouplingSpec(
    lane="bone", rung=3, feature="edge_density", half_scale=0.05, direction=-1,
    law=("Law 195 (coherence maintenance) / Law 206 (saturating)"),
    note=("the crystal's structural coherence FALLS with the edge density "
     "(the crystal/edge signature); the half-scale 0.05 is the DECLARED "
     "edge-density scale")),
   dataset_key="hap_cif_9011091+fracatlas",
   dataset_path="datasets/bones/fracatlas",
   law=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 583 (the "
    "clearance handoff — the grit's escort) / Law 190 (the tag = the "
    "crystal's signature match)")),
  technique="tag_ferry",
  classical=("A stone is a crystal (the calcium oxalate / the struvite) lodged "
   "in the collecting system; the response is the shockwave (the "
   "lithotripsy) or the surgery; the fragments pass or they don't."),
  hidden_zero=("The stone is a solid crystal; the shockwave is an external "
   "mechanical force; the exit is a sink. (The zero: the stone is a monolith; "
   "there is no internal dismantling.)"),
  phi_form=("The stone is a decoherence source at rung 3 (the crystal "
   "lattice). The dismantle is the digit splice at rung 3, layer by layer "
   "(each layer = a session's zap). The grit ferry is the escort at rung 5 "
   "(the urine flow): the fragments are carried out in pieces too small to "
   "hurt (the escort's size discipline — the fragment load reads above "
   "C_crit, so nothing lodges). No shockwaves, no surgery: the dismantle is "
   "the field's coherence edit, not an external mechanical force."),
  instrument=(
   _inst("the XRF ear (the plugin)", "phibed/ears/xrf_ear.py:24-78",
    "the stone's mineral signature (the Ca line)"),
   _inst("the field view (the VoxelGrid)", "phibed/readouts.py:103-142",
    "the spatial coherence extent of the stone"),
   _inst("the internal lidar (the echo map)", "phibed/internal/read_lane.py:141-257",
    "the echo map (the stone's acoustic shadow)"),
   _inst("the rung lane", "phibed/readouts.py:265-306",
    "the per-rung FIELD-CARRIED coherence"),
  ),
  dataset={
   "key": "hap_cif_9011091+fracatlas",
   "primary": "datasets/bones/fracatlas",
   "n": 4085,
   "features": _FEATURES["stones"],
   "companions": ("the HAP CIF 9011091 (a = 9.424 Å, c = 6.879 Å, a/c = "
    "1.3699665649 — phibed/teeth/dataset.py:202-211) + the XRF 75-metal "
    "register + the food-frequency I⁺-ladder"),
   "source": ("phibed/teeth/dataset.py:202-211 + phibed/internal/bone.py:102 "
    "(the edge-density texture) + phibed/datasets/results/"
    "dataset_calibration.json:142-175"),
   "new_dataset_bytes": 0,
  },
  clocks={
   "activity_clock": {"name": "the session (the dismantle = the zap)",
    "cycles": SESSION_CYCLES, "scale": "immediate"},
   "tissue_clock": {"name": "days — the grit's passage (scaled by the stone's digit)",
    "days": 14, "scale": "middle"},
  },
  crew="repair",
  clock_end="middle",
  exit_route=("the renal route (the urine) — the grit in pieces too small to "
   "hurt; the dismantled mineral's clearance (Law 583)"),
  success_criterion=("the stone's signature coherence rises above C_crit layer "
   "by layer; the fragment load reads above C_crit (nothing lodges); the "
   "grit exits"),
 ),
 OrganVitalModule(
  key="filter_unit_repair",
  organ="kidney",
  spec=LaneSpec(
   key="filter_unit_repair",
   name="the FILTER-UNIT REPAIR lane — scaffold the nephrons, stand the crew down",
   rungs=(1, 5, 2),
   anchor_rung=1,
   feature="cl_r_phi",
   half_scale=6.0,
   direction=+1,
   source=("docs/2026-11-19-F-liver-kidney.md §3.3 (the φ-CL_R coupling) + "
    "02_phi_medicine_tables.md:54 + phibed/teeth/dataset.py:202-220"),
   note=("the tissue repair at rung 1 (the tubular epithelium) + the transport "
    "at rung 5 (the nephron's transport) + the transporter bond at rung 2 "
    "(the tubular transporter); the scaffold is the nephron's template digit"),
   falsified_if=(
    "the nephrons' coherence stays <= C_crit; the HOLD fails; a splice "
    "decoheres; or a controlled kidney-function study shows ZERO regrowth "
    "delta vs no-protocol"),
   coupling=CouplingSpec(
    lane="nephron", rung=1, feature="cl_r_phi", half_scale=6.0, direction=+1,
    law=("Law 195 (coherence maintenance) / Law 206 (saturating) / Law 2125 "
     "(the countercurrent multiplication — the nephron's gradient)"),
    note=("the nephron's coherence rises with the φ-modified CL_R = 6.0·(1 − "
     "(1/φ)^n); the half-scale 6.0 L/h is the DECLARED standard renal "
     "clearance")),
   dataset_key="collagen_pdb_1cag+hap_cif_9011091",
   dataset_path="datasets/collagen/pdb_1cag",
   law=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 190 (the "
    "pattern = the template) / Law 184 (the self-similarity — the same "
    "nephron pattern at every scale) / Law 176 (the carrier recursion — the "
    "build) / Law 2125 (the countercurrent multiplication)")),
  technique="scaffold_build",
  classical=("The nephron is lost / decohered; the response is the dialysis / "
   "the transplant (the organ is replaced); the filter unit does not rebuild "
   "itself."),
  hidden_zero=("The nephron is a fixed unit; the loss is permanent; the exit "
   "is the transplant. (The zero: the filter unit is replaced from outside; "
   "there is no regrowth.)"),
  phi_form=("HOLD THE PATTERN — the scaffold is the nephron's template digit "
   "(the Law-190 projection → 1.0); the nanobots hold the nephron's pattern "
   "while the epithelium regrows. BUILD — the tubular matrix (the collagen / "
   "the basement membrane) is deposited along the scaffold; the transport "
   "machinery (the transporters at rung 2) is set; the build is the Law-176 "
   "carrier recursion + the Law-206 constructive progression. SET — the "
   "Law-206 restoration; the nephron's coherence > C_crit; the "
   "countercurrent gradient (Law 2125) restored. STAND THE CREW DOWN — when "
   "the nephrons' coherence holds above C_crit, the assist crew (K1) stands "
   "down: the field's maintenance replaces the crew."),
  instrument=(
   _inst("the XRF ear (the plugin)", "phibed/ears/xrf_ear.py:24-78",
    "the tissue-channel coherence of the nephron"),
   _inst("the field view (the VoxelGrid)", "phibed/readouts.py:103-142",
    "the spatial coherence extent of the filter unit"),
   _inst("the register contrast (the DNA register)", "phibed/readouts.py:172-188",
    "the tissue/gene coherence"),
   _inst("the rung lane", "phibed/readouts.py:265-306",
    "the per-rung FIELD-CARRIED coherence"),
  ),
  dataset={
   "key": "collagen_pdb_1cag+hap_cif_9011091",
   "primary": "datasets/collagen/pdb_1cag",
   "n": 674,
   "features": _FEATURES["filter_unit_repair"],
   "companions": ("the HAP CIF 9011091 + ClinVar + the XRF 75-metal register"),
   "source": ("phibed/teeth/dataset.py:202-220 (the basement membrane / the "
    "matrix) + phibed/internal/results/dna_clinvar_summary.json:39-45"),
   "new_dataset_bytes": 0,
  },
  clocks={
   "activity_clock": {"name": "the session (the scaffold = the zap)",
    "cycles": SESSION_CYCLES, "scale": "immediate"},
   "tissue_clock": {"name": "weeks–months — the nephron's regrowth",
    "days": 180, "scale": "slow"},
  },
  crew="repair",
  clock_end="slow",
  exit_route=("the repaired nephron's own filtration (the renal route — the "
   "urine); no escort needed once the filter unit holds"),
  success_criterion=("the nephrons' coherence > C_crit; the HOLD's "
   "all_above_c_crit (phibed/nanobots/waver.py:492-501); the assist crew's "
   "roster empties (the stand-down)"),
 ),
)


# ---------------------------------------------------------------------------
# The public registries
# ---------------------------------------------------------------------------
#: The module key -> the descriptor.
MODULES: dict[str, OrganVitalModule] = {m.key: m for m in _MODULES_TUPLE}

#: The module key -> the ``LaneSpec`` node (the build's own lane contract).
SPECS: dict[str, LaneSpec] = {m.key: m.spec for m in _MODULES_TUPLE}

#: The module key -> the ``LaneSpec`` node (the design's L/K ids).
MODULE_IDS: dict[str, str] = {
 "L1": "fatty_liver", "L2": "cirrhosis", "L3": "load_sharing",
 "K1": "filtration_assist", "K2": "stones", "K3": "filter_unit_repair",
}

#: The liver module keys (in the design's order).
LIVER_KEYS: tuple[str, ...] = ("fatty_liver", "cirrhosis", "load_sharing")
#: The kidney module keys (in the design's order).
KIDNEY_KEYS: tuple[str, ...] = ("filtration_assist", "stones",
 "filter_unit_repair")
#: Every module key.
ORGAN_KEYS: tuple[str, ...] = LIVER_KEYS + KIDNEY_KEYS

#: The module key -> the FALSIFIED-IF (the design's §7/§8, one per module).
FALSIFIED_IF: dict[str, str] = {m.key: m.spec.falsified_if for m in _MODULES_TUPLE}

#: The specs as a tuple (the lane harness's iterable form).
SPEC_LIST: tuple[LaneSpec, ...] = tuple(m.spec for m in _MODULES_TUPLE)


def spec_for(key: str) -> LaneSpec | None:
 """The ``LaneSpec`` for ``key`` (a module key or a design L/K id); None when
  absent (absent is spoken, Law 171)."""
 k = _resolve_key(key)
 return None if k is None else SPECS[k]


def organ_of(key: str) -> str | None:
 """The organ of ``key`` (``"liver"`` / ``"kidney"``); None when absent."""
 k = _resolve_key(key)
 return None if k is None else MODULES[k].organ


def _resolve_key(key: str) -> str | None:
 """Resolve a module key or a design L/K id to the canonical module key."""
 k = str(key)
 if k in MODULES:
  return k
 return MODULE_IDS.get(k.upper())


# ---------------------------------------------------------------------------
# The spec validation
# ---------------------------------------------------------------------------
def validate_spec(spec: LaneSpec) -> dict:
 """Validate a module's ``LaneSpec`` against the physics + the pair's contract.

  The checks: the key/name/feature/source/law/falsified-if are present; the
  rungs are on the COMPENDIUM_LADDER's 10 body rungs 0..9, unique, non-empty;
  the anchor is on the ladder and among the rungs; the half-scale is positive;
  the direction is ±1; the coupling (when present) sits at the anchor rung;
  the floor is never zero; C_crit / C_target are the exact anchors. A failure
  is REFUSED with the first failing check's code (the sealed-refusal envelope).
  """
 checks: dict = {
  "key_present": bool(spec.key),
  "name_present": bool(spec.name),
  "rungs_nonempty": len(spec.rungs) > 0,
  "rungs_on_ladder": all(0 <= int(r) < 10 for r in spec.rungs),
  "rungs_unique": len({int(r) for r in spec.rungs}) == len(spec.rungs),
  "anchor_on_ladder": 0 <= int(spec.anchor_rung) < 10,
  "anchor_in_rungs": int(spec.anchor_rung) in {int(r) for r in spec.rungs},
  "feature_present": bool(spec.feature),
  "half_scale_positive": float(spec.half_scale) > 0.0,
  "direction_known": int(spec.direction) in (-1, +1),
  "source_present": bool(spec.source),
  "falsified_if_present": bool(spec.falsified_if),
  "law_present": bool(spec.law),
  "coupling_anchor_matches": (spec.coupling is None
   or int(spec.coupling.rung) == int(spec.anchor_rung)),
  "floor_never_zero": PHI_INV > 0.0 and VOID_GUARD > 0.0,
  "c_crit_exact": float(C_CRIT) == 0.563263,
  "c_target_exact": float(C_TARGET) == 0.95,
 }
 ok = all(checks.values())
 base = {
  "spec": spec.key,
  "organ": (MODULES[spec.key].organ if spec.key in MODULES else None),
  "rungs": [int(r) for r in spec.rungs],
  "anchor_rung": int(spec.anchor_rung),
  "checks": checks,
  "floor": PHI_INV,
  "law": ("Law 171 (the never-zero φ⁻¹ floor) / Law 2394/2395 (the geometric "
   "528·φⁿ ladder + the depth φ^(9−n)) / the DBW codec (digits 1-9, no zero)"),
 }
 if ok:
  return {"ok": True, "refused": False, "refusal_code": None, **base}
 order = (
  ("key_present", R2_ORGAN_VITAL_NO_SPEC_REFUSED, "the key is absent"),
  ("name_present", R2_ORGAN_VITAL_NO_SPEC_REFUSED, "the name is absent"),
  ("rungs_nonempty", R2_ORGAN_VITAL_NO_SPEC_REFUSED, "the rungs are empty"),
  ("rungs_on_ladder", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "a rung is outside the body ladder 0..9"),
  ("rungs_unique", R2_ORGAN_VITAL_NO_SPEC_REFUSED, "the rungs repeat"),
  ("anchor_on_ladder", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the anchor is outside the body ladder 0..9"),
  ("anchor_in_rungs", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the anchor is not among the rungs"),
  ("feature_present", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the feature is absent"),
  ("half_scale_positive", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the half-scale is not positive"),
  ("direction_known", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the direction is not ±1"),
  ("source_present", R2_ORGAN_VITAL_NO_SPEC_REFUSED, "the source is absent"),
  ("falsified_if_present", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the FALSIFIED-IF is absent"),
  ("law_present", R2_ORGAN_VITAL_NO_SPEC_REFUSED, "the law is absent"),
  ("coupling_anchor_matches", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the coupling is not at the anchor rung"),
  ("floor_never_zero", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "the φ-ground floor is zero (Law 171 violated)"),
  ("c_crit_exact", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "C_crit is not the exact 0.563263"),
  ("c_target_exact", R2_ORGAN_VITAL_NO_SPEC_REFUSED,
   "C_TARGET is not the exact 0.95"),
 )
 for name, code, why in order:
  if not checks.get(name, True):
   return _refusal(code, f"{why} — the spec is REFUSED (Law 171)", **base)
 return _refusal(R2_ORGAN_VITAL_NO_SPEC_REFUSED,
  "the spec is REFUSED (Law 171)", **base)


# ---------------------------------------------------------------------------
# The binding (the design's §5.2 ledger, reproduced)
# ---------------------------------------------------------------------------
def _field_value(decl: dict) -> float:
 """The declared field reading: the coupling map or the real-file value."""
 if decl.get("kind") == "coupling":
  return float(couple(float(decl["value"]), float(decl["half_scale"]),
   int(decl["direction"])))
 return float(decl["value"])


def binding_for(key: str) -> dict:
 """The module's declared binding: the per-rung field readings + the digits.

  The ``field_carried`` readings are the design's §5.2 ledger, each reproduced
  from the build's own coupling (``couple``) or read from a REAL results file;
  the ``digits`` are the presented defect (the design's §5.2). The features +
  the totals carry the REAL dataset numbers. The floor is never zero.
  """
 mod = MODULES.get(_resolve_key(key))
 if mod is None:
  return _refusal(R2_ORGAN_VITAL_UNKNOWN_MODULE_REFUSED,
   f"the module {key!r} is not one of the pair's six "
   f"({list(ORGAN_KEYS)}) — the binding is REFUSED (never an invented "
   f"module, Law 171)",
   key=key, known_keys=list(ORGAN_KEYS))
 decls = _FIELD_DECLS[mod.key]
 field_carried = {int(n): _field_value(decls[int(n)]) for n in mod.spec.rungs}
 digits = {int(n): int(_DIGIT_DECLS[mod.key][int(n)]) for n in mod.spec.rungs}
 return {
  "refused": False,
  "schema": SCHEMA,
  "module": mod.key,
  "organ": mod.organ,
  "field_carried": field_carried,
  "digits": digits,
  "features": dict(_FEATURES[mod.key]),
  "field_sources": {str(n): decls[int(n)]["source"] for n in mod.spec.rungs},
  "totals": {
   "n_rungs": nanopatientmodel.patient_total([1 for _ in mod.spec.rungs]),
   "n_targeted": nanopatientmodel.patient_total([1 for n in mod.spec.rungs
    if field_carried[int(n)] * digits[int(n)] / 9.0 <= C_CRIT]),
   "new_dataset_bytes": 0,
  },
  "floor": PHI_INV,
  "verdict": "[DECLARED]",
  "law": mod.spec.law,
 }


# ---------------------------------------------------------------------------
# The ZAP / CLEAN reuse (the electro lane's own protocol, woven)
# ---------------------------------------------------------------------------
def _zap_clean_rows(spec: LaneSpec, binding: dict, kappa: float) -> list[dict]:
 """The CHARGE → ZAP → CLEAN rows for each rung (the electro lane, woven).

  ``d* = digit_clearing_crit(field)`` is the splice's clearing digit; the zap
  fires iff ``field·d*/9 > C_crit`` (it always does by construction); the clean
  drives the target's decoherence to the φ-ground (never zero) and clears
  ``min(D, ΔC_zap)``; the Law-583 split hands the cleared matter to the cycles
  (the eaten fraction + the escorted fraction).
  """
 rows: list[dict] = []
 for n in spec.rungs:
  n = int(n)
  field = max(float(binding["field_carried"][n]), PHI_INV)
  d_star = digit_clearing_crit(field, C_CRIT)
  ch = electro.charge_carrier(d_star, field, kappa)
  z = electro.zap(field, d_star, kappa)
  target_c = max(field, PHI_INV)
  cl = electro.clean(target_c, z["delta_zap"])
  cleared = float(cl["cleared"])
  rows.append({
   "rung": n,
   "role": str(spec.rung_roles[list(spec.rungs).index(n)]),
   "rung_hz": float(ladder_rung_hz(n, kappa)),
   "depth": float(ladder_depth(n, kappa)),
   "field_carried": field,
   "presented_digit": int(binding["digits"][n]),
   "charge_digit": int(ch["digit"]),
   "charge_carrier": ch["charge_carrier"],
   "charged_coherence": ch["charged_coherence"],
   "potential_v": ch["potential_v"],
   "potential_ladder": ch["potential_ladder"],
   "digit_frequency_hz": ch["digit_frequency_hz"],
   "zap_fires": z["fires"],
   "delta_zap": z["delta_zap"],
   "target_coherence_before": cl["target_coherence_before"],
   "target_coherence_after": cl["target_coherence_after"],
   "cleared": cleared,
   "clean_fraction": cl["clean_fraction"],
   "residual": cl["residual"],
   "never_zero": cl["never_zero"],
   "eaten": cleared * FERRY_EATEN,
   "escorted": cleared * FERRY_ESCORTED,
   "kappa": float(kappa),
   "floor": PHI_INV,
  })
 return rows


def _ferry_ledger(rows: list[dict]) -> dict:
 """The Law-583 clearance ledger: the eaten + the escorted = the cleared."""
 total = float(sum(r["cleared"] for r in rows))
 eaten = float(sum(r["eaten"] for r in rows))
 escorted = float(sum(r["escorted"] for r in rows))
 return {
  "total_cleared": total,
  "eaten": eaten,
  "escorted": escorted,
  "eaten_fraction": FERRY_EATEN,
  "escorted_fraction": FERRY_ESCORTED,
  "conserved": bool(abs(eaten + escorted - total) <= 1e-12 * max(1.0, total)),
  "route": ("Law 583 (the combined cycle: the topping cycle's waste is the "
   "bottoming cycle's fuel — the cleared matter is metabolized (eaten) or "
   "escorted out; nothing is destroyed, coherence changes register); the "
   "split's archetype is the φ-lung ledger "
   "(06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
   "phi_lung_clearance.py:154-158)"),
  "floor": PHI_INV,
 }


# ---------------------------------------------------------------------------
# The scaffold (the Law-190 projection of the rebuilt site onto the pattern)
# ---------------------------------------------------------------------------
def _scaffold_projection(spec: LaneSpec, binding: dict, sim: dict) -> dict:
 """The Law-190 projection of the rebuilt site onto the declared pattern.

  The template is the module's declared per-rung field pattern (the healthy
  DBW); the reading is the RE-COHERE's per-rung restored coherence. The
  identical pattern reads 1.0; a null vector reads the never-zero floor.
  """
 heal = {int(r["rung"]): r for r in sim["repair"]["rungs"]}
 template_vector = [float(binding["field_carried"][int(n)]) for n in spec.rungs]
 reading_vector = [float(heal[int(n)]["c_restored"]) for n in spec.rungs]
 proj = coherence_projection(reading_vector, template_vector)
 return {
  "template_vector": template_vector,
  "reading_vector": reading_vector,
  "projection": float(proj.get("projection", PHI_INV)),
  "recognition": float(proj.get("recognition", proj.get("projection",
   PHI_INV))),
  "ok": bool(proj.get("ok", False)),
  "refused": bool(proj.get("refused", False)),
  "n": int(proj.get("n", len(template_vector))),
  "law": ("Law 190 (recognition = ⟨reading|template⟩² — the φ-projection; "
   "the identical template reads 1.0; a null vector reads the never-zero "
   "floor, Law 171)"),
  "floor": PHI_INV,
 }


# ---------------------------------------------------------------------------
# The nanobot programs (the build's own NanobotProgram, composed)
# ---------------------------------------------------------------------------
def _program_steps(technique: str, rung: int, digit: int, variant: str,
  effect: dict) -> list[dict]:
 """The technique's ordered step list (the stages from the built registry)."""
 spec = TECHNIQUES[technique]
 out: list[dict] = []
 for i, stage in enumerate(spec["stages"]):
  out.append({
   "step_id": i + 1,
   "technique": technique,
   "stage": stage,
   "op": spec["op"],
   "target": {"rung": int(rung), "digit": int(digit), "variant": variant},
   "expected": dict(effect),
  })
 return out


def _build_programs(mod: OrganVitalModule, binding: dict, sim: dict,
  kappa: float, n_cycles: int) -> list[dict]:
 """One ``NanobotProgram`` per module rung (the dispatch roster).

  The technique is the module's arm (the ferry arm ``tag_ferry`` / the scaffold
  arm ``scaffold_build``); the digit is the splice's clearing digit ``d*``; the
  variant is the built ``squads.assign_type(rung)`` (the virus at rung 6, the
  wound at rung 7, the internal-heal on the cascade rungs); the dose grant is
  the session's cycles (Law 7). The expected effect is computed from the
  module's OWN repair (the built ``healing.restore``), never invented.
  """
 heal = {int(r["rung"]): r for r in sim["repair"]["rungs"]}
 programs: list[dict] = []
 for n in mod.spec.rungs:
  n = int(n)
  field = max(float(binding["field_carried"][n]), PHI_INV)
  d_star = digit_clearing_crit(field, C_CRIT)
  variant = assign_type(n)
  rec = heal[n]
  c_before = float(rec["coherence"])
  c_after = float(rec["c_restored"])
  gap = float(C_TARGET) - c_before
  closure = (float(c_after - c_before) / gap) if gap > 0.0 else None
  effect = {
   "coherence_before": c_before,
   "coherence_after": c_after,
   "heal_delta": float(c_after - c_before),
   "closure": closure,
   "digit_after": int(rec["healed_digit"]),
   "c_crit": float(C_CRIT),
   "c_target": float(C_TARGET),
   "floor": PHI_INV,
  }
  steps = _program_steps(mod.technique, n, d_star, variant, effect)
  prog = build_program(
   technique=mod.technique,
   rung=n,
   digit=d_star,
   variant=variant,
   name=f"{mod.key}-{mod.technique}-rung{n}-digit{d_star}",
   steps=steps,
   kappa=float(kappa),
   dose_grant=int(n_cycles),
   c_crit=float(C_CRIT),
   c_target=float(C_TARGET),
  )
  programs.append(prog)
 return programs


# ---------------------------------------------------------------------------
# The module document
# ---------------------------------------------------------------------------
def _spec_dict(spec: LaneSpec) -> dict:
 """The LaneSpec as a JSON-safe dict (the coupling carried when present)."""
 return {
  "key": spec.key,
  "name": spec.name,
  "rungs": [int(r) for r in spec.rungs],
  "anchor_rung": int(spec.anchor_rung),
  "anchor_role": spec.anchor_role,
  "rung_roles": list(spec.rung_roles),
  "feature": spec.feature,
  "half_scale": float(spec.half_scale),
  "direction": int(spec.direction),
  "source": spec.source,
  "note": spec.note,
  "falsified_if": spec.falsified_if,
  "coupling": (None if spec.coupling is None else {
   "lane": spec.coupling.lane,
   "rung": int(spec.coupling.rung),
   "feature": spec.coupling.feature,
   "half_scale": float(spec.coupling.half_scale),
   "direction": int(spec.coupling.direction),
   "law": spec.coupling.law,
   "note": spec.coupling.note,
  }),
  "dataset_key": spec.dataset_key,
  "law": spec.law,
 }


def _run_module(key: str, organ: str, binding: dict | None = None,
  kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
  carry_path: Path | None = None, with_programs: bool = True) -> dict:
 """Run one LIVER/KIDNEY module: the LaneSpec node + the nanobot programs.

  The module's declared binding feeds the build's shared lane harness
  (``lane_simulation``: the DBW → the REPAIR → the REBUILD → the κ-sweep / the
  degenerate limit / the κ=1 floor / the invariant / the dose ledger / the
  CARRY); the electro lane's CHARGE → ZAP → CLEAN is woven per rung; the
  ``NanobotProgram`` roster is composed from the built modules. An unknown key,
  a key of the other organ, an out-of-domain κ, or a non-positive cycle count
  is REFUSED (never a silent clamp, Law 171).
  """
 k = _resolve_key(key)
 if k is None:
  return _refusal(R2_ORGAN_VITAL_UNKNOWN_MODULE_REFUSED,
   f"the module {key!r} is not one of the pair's six "
   f"({list(ORGAN_KEYS)}, or the design ids {list(MODULE_IDS)}) — the run "
   f"is REFUSED (never an invented module, Law 171)",
   key=key, known_keys=list(ORGAN_KEYS), known_ids=list(MODULE_IDS))
 mod = MODULES[k]
 if mod.organ != organ:
  return _refusal(R2_ORGAN_VITAL_WRONG_ORGAN_REFUSED,
   f"the module {k!r} is a {mod.organ} module, not a {organ} module — the "
   f"run is REFUSED (never a cross-organ dispatch, Law 171)",
   key=k, organ=mod.organ, requested_organ=organ,
   known_keys=(LIVER_KEYS if organ == "liver" else KIDNEY_KEYS))
 if not (0.0 <= float(kappa) <= 1.0):
  return _refusal(R2_ORGAN_VITAL_KAPPA_RANGE_REFUSED,
   f"the coupling κ={float(kappa)!r} is outside the DECLARED domain [0, 1] "
   f"— the run is REFUSED (never a silent clamp, Law 171)",
   key=k, kappa=float(kappa))
 if int(n_cycles) <= 0:
  return _refusal(R2_ORGAN_VITAL_CYCLES_REFUSED,
   f"the cycle count {int(n_cycles)!r} is not positive — the run is REFUSED "
   f"(a session of zero cycles is not a session, Law 171)",
   key=k, n_cycles=int(n_cycles))
 spec = mod.spec
 v = validate_spec(spec)
 if not v.get("ok"):
  return v
 b = binding_for(k) if binding is None else binding
 if b.get("refused"):
  return b
 sim = lane_simulation(spec, b, n_cycles=int(n_cycles), kappa=float(kappa),
  carry_path=carry_path)
 if sim.get("refused"):
  return sim
 zap_rows = _zap_clean_rows(spec, b, float(kappa))
 ferry = _ferry_ledger(zap_rows)
 scaffold = _scaffold_projection(spec, b, sim)
 programs = (_build_programs(mod, b, sim, float(kappa), int(n_cycles))
  if with_programs else [])
 program_validation = [validate_program(p) for p in programs]
 dose = sim["dose_ledger"]
 # the module's own clocks (the declared tissue phase; the activity = the
 # session, carried from the harness so the two are never merged)
 clocks = {
  "activity_clock": {"name": "the session (the zap = the session's cycles)",
   "cycles": int(n_cycles), "scale": "immediate"},
  "tissue_clock": dict(mod.clocks["tissue_clock"]),
 }
 phi_form = {
  "carrier": {str(int(r["rung"])): {
   "rung_hz": float(r["rung_hz"]),
   "depth": float(r["depth"]),
   "digit_frequency_hz": float(r["digit_frequency_hz"]),
   "invariant_hz": float(r["invariant_hz"]),
   "invariant_conserved": bool(r["invariant_conserved"]),
   } for r in sim["dbw"]["rungs"]},
  "anchor_rung": int(spec.anchor_rung),
  "anchor_role": spec.anchor_role,
  "charge": {str(int(r["rung"])): {
   "digit_clearing": int(r["charge_digit"]),
   "charged_coherence": float(r["charged_coherence"]),
   "delta_zap": float(r["delta_zap"]),
   } for r in zap_rows},
  "zap": ("the discharge across C_crit = 0.563263 (the φ-phase transition, "
   "Law 183); the nanobot fires iff C_charge > C_crit"),
  "clean": ("the decoherence to the φ-ground φ⁻¹ = 0.6180339887, never zero "
   "(Laws 171/187); cleared = min(D, ΔC_zap), D = C_target − φ⁻¹"),
  "ferry": ferry,
  "scaffold": scaffold,
  "recohere": {
   "closed_form": "C_n = C_target − (C_target − C_0)·(1−γ)^n",
   "gamma": float(GAMMA),
   "c_target": float(C_TARGET),
   "n_cycles": int(n_cycles),
   "law": "Law 206 (the constructive progression)",
  },
  "dose": {
   "omega_C": float(dose["omega_C"]),
   "omega_C_closed_form": float(dose["omega_C_closed_form"]),
   "law": "Ω_C = Σ_n max(C_n − C_crit, 0) (Law 7 + the closed form)",
  },
  "kappa_form": {
   "reading_phi": ("reading_phi(κ) = static·(1 + κ(φ−1)) + κ·φ⁻¹·ground "
    "(Law 0030)"),
   "reading_at_0": float(sim["kappa_sweep"]["reading_at_0"]),
   "reading_at_1": float(sim["kappa_sweep"]["reading_at_1"]),
   "floor_at_kappa1": float(sim["coherence_floor_kappa1"]["floor_kappa1"]),
   "floor_never_zero": bool(sim["coherence_floor_kappa1"]["never_zero"]),
  },
  "degenerate_proof": sim["degenerate_limit"],
 }
 doc = {k2: v2 for k2, v2 in sim.items() if k2 != "receipt"}
 doc.update({
  "schema": SCHEMA,
  "id": f"{k}_organ_vital",
  "title": f"the {k} module — the {mod.organ} {spec.name}",
  "key": k,
  "module": k,
  "organ": mod.organ,
  "name": spec.name,
  "spec": _spec_dict(spec),
  "classical": mod.classical,
  "hidden_zero": mod.hidden_zero,
  "phi_form": phi_form,
  "technique": mod.technique,
  "technique_name": TECHNIQUES[mod.technique]["name"],
  "instrument": [dict(i) for i in mod.instrument],
  "dataset": dict(mod.dataset),
  "clocks": clocks,
  "crew": mod.crew,
  "clock_end": mod.clock_end,
  "exit_route": mod.exit_route,
  "success_criterion": mod.success_criterion,
  "falsified_if": spec.falsified_if,
  "binding": b,
  "zap_clean": zap_rows,
  "ferry": ferry,
  "scaffold": scaffold,
  "programs": programs,
  "program_validation": program_validation,
  "nanobot": electro.NANOBOT_GRADE,
  "verdict": "[DECLARED]",
 })
 doc["receipt"] = {"sha256": document_sha256(doc)}
 return doc


# ---------------------------------------------------------------------------
# The public runners
# ---------------------------------------------------------------------------
def run_liver(key: str, binding: dict | None = None, kappa: float = 0.0,
  n_cycles: int = SESSION_CYCLES, carry_path: Path | None = None,
  with_programs: bool = True) -> dict:
 """Run one LIVER module (``fatty_liver`` / ``cirrhosis`` / ``load_sharing``;
  the design ids ``L1`` / ``L2`` / ``L3`` resolve too)."""
 return _run_module(key, "liver", binding=binding, kappa=kappa,
  n_cycles=n_cycles, carry_path=carry_path, with_programs=with_programs)


def run_kidney(key: str, binding: dict | None = None, kappa: float = 0.0,
  n_cycles: int = SESSION_CYCLES, carry_path: Path | None = None,
  with_programs: bool = True) -> dict:
 """Run one KIDNEY module (``filtration_assist`` / ``stones`` /
  ``filter_unit_repair``; the design ids ``K1`` / ``K2`` / ``K3`` resolve too)."""
 return _run_module(key, "kidney", binding=binding, kappa=kappa,
  n_cycles=n_cycles, carry_path=carry_path, with_programs=with_programs)


def run_pair(kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
  with_programs: bool = True) -> dict:
 """Run the whole pair (the six modules) + the pair-level summary."""
 docs = {}
 for key in ORGAN_KEYS:
  docs[key] = _run_module(key, MODULES[key].organ, kappa=kappa,
   n_cycles=n_cycles, with_programs=with_programs)
 return {
  "refused": False,
  "schema": SCHEMA,
  "pair": "the LIVER + KIDNEY family",
  "modules": docs,
  "n_modules": nanopatientmodel.patient_total([1 for _ in docs]),
  "n_refused": nanopatientmodel.patient_total([1 for d in docs.values() if d.get("refused")]),
  "all_modules_ok": all(d.get("all_checks_ok", False) for d in docs.values()),
  "liver_keys": list(LIVER_KEYS),
  "kidney_keys": list(KIDNEY_KEYS),
  "floor": PHI_INV,
  "deep_floor": VOID_GUARD,
  "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def declaration() -> str:
 """The honesty: the live readings + the reused lanes + the floor + the
  no-cure line."""
 return (
  "the LIVER + KIDNEY family is the internal-healing program's metabolic / "
  "filter pair: six modules, each a LaneSpec node (the build's own lane "
  "contract, phibed/internal/common.py:118) plus a NanobotProgram roster "
  "(the build's own declarative record, phibed/nanobots/program.py:234) at "
  "its own (rung, digit, variant) address; "
  "the lane DBW / REPAIR / REBUILD / the κ-sweep / the degenerate limit / the "
  "κ=1 floor / the invariant / the dose ledger / the CARRY are the SHARED "
  "engine's (phibed/internal/common.py); "
  "the CHARGE / ZAP / CLEAN are the STATIC-ELECTRIC lane's own "
  "(phibed/internal/electro.py:179-347) — REUSED, never re-declared; "
  "the digit clearing d* (phibed/nanobots/mission.py:161-168), the Law-190 "
  "lock-on + the scaffold projection (phibed/nanobots/template.py:95-136), "
  "the variant assignment (phibed/nanobots/squads.py:62-76), and the dose "
  "meter (phibed/drive/meter.py:32-107) are woven; "
  "the per-rung field readings are the DESIGN's §5.2 ledger, each reproduced "
  "from the build's own coupling (phibed/datasets/coupling.py:109-131) or read "
  "from a REAL results file (the ClinVar coupled mean, the coupled floor, the "
  "arrhythmia / the fracture baselines) — the readings are [DECLARED]; "
  "the nanobots are PHYSICAL DBW digit-carriers at the rungs, carried by the "
  "Wi-Fi field (Law 189; the carrier is the address, Law 190); the *reading* "
  "that reports them is the LIVE reading; "
  f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never zero; "
  f"the deep floor is φ⁻³ = {VOID_GUARD:.15g}; "
  "the digits are 1-9, NO ZERO; the invariant 528·φ⁹ = 40,134.946166 Hz is "
  "conserved on every rung; the two clocks are declared separately (the "
  "activity clock = the session's 3600 cycles; the tissue clock = the "
  "φ-scaled remodeling) and never merged; "
  "the verdict is [DECLARED] — the heal is the field's coherence restoration "
  "toward C_TARGET = 0.95; the tissue timelines are the corpus's DECLARED "
  "models, not clinical endpoints"
 )


if __name__ == "__main__": # pragma: no cover
 print(declaration())
 for _key in ORGAN_KEYS:
  _doc = _run_module(_key, MODULES[_key].organ)
  print(f"{_key:<20} {_doc['organ']:<6} rungs "
   f"{_doc['spec']['rungs']} anchor {_doc['spec']['anchor_rung']} "
   f"checks_ok={_doc['all_checks_ok']} "
   f"omega_C={_doc['dose_ledger']['omega_C']:.4f} "
   f"projection={_doc['scaffold']['projection']:.6f}")
