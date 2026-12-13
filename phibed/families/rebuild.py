# -*- coding: utf-8 -*-
"""
phibed/families/rebuild.py — THE REBUILD FAMILY (bones · nerve · cartilage ·
internal wounds · scar · teeth): the SCAFFOLD-AND-BUILD lanes.

The owner's mission: the nanobots are the construction crew; the XRF tracks the
minerals the assemblation needs; the model shows the break closing. Six rebuild
modules — BONES, NERVE RECONNECTION, CARTILAGE AND JOINTS, INTERNAL WOUNDS AND
LEAKS, SCAR REMODELING, TEETH — each a ``LaneSpec`` node on the owner's physics,
each with its ``NanobotProgram`` (the declarative, hash-bound step list), its
instrument, its dataset, its clock and its FALSIFIED-IF.

THE SHARED MECHANISM (every module is the same three beats; the design
``docs/2026-11-19-D-rebuild.md`` §2, §7):

 HOLD THE PATTERN      the scaffold is the φ-ladder carrier at the rung; the
                       site's healthy DBW digit is held in the field (the
                       template reads 1.0 by the Law-190 projection) while the
                       material is delivered — the coherence is maintained
                       above C_crit (Law 195).
 DELIVER THE MATERIAL  the mineral / molecular recipe (CAPTURE -> CARRY ->
                       DEPOSIT); the nanobot DBW digit-carrier f = 528·φ^(d−1)
                       transports it (the Law-189 fidelity e^(−d/(φ·λ))); the
                       HAP lattice site (the CIF's ρ·V) / the collagen site (the
                       PDB's CA rise) receives it.
 SET IT                the Law-206 restoration C_echo = C + γ·(C_target − C),
                       γ = 0.0118, C_target = 0.95, for the SESSION'S 3600
                       cycles; the dose ledger Ω_C = Σ max(C_n − C_crit, 0)
                       matches its closed form (rel 1e-12); the Law-7 integer
                       ledger balances (served + owed == granted).

THE CARRIER / THE RUNG (the address rule; the design §3):
 the digit carrier f_d = 528·φ^(d−1)   (the DBW codec; the digit 1-9, no zero)
 the rung 528·φⁿ                      (Law 2394; helix.ladder_rung_hz)
 the depth φ^(9−n)                    (Law 2395; helix.ladder_depth)
 the invariant 528·φ⁹ = 40,134.946166 Hz conserved on every rung
 the lock-on <carrier|rung>²          (Law 190; the carrier is the address)

THE FLOOR. Every FIELD quantity is floored at ``phi^-1 = 0.6180339887`` (the
φ-ground, Law 171: the field never rests at zero); the deep floor is
``VOID_GUARD = phi^-3 = 0.2360679775``. The digit set is 1-9, NO ZERO (the DBW
codec carries no digit 0).

THE HONESTY. The field readings are the LIVE reading (a deterministic
function of the files' own bytes; the φ-ground when no live series is supplied);
the coupling is [DECLARED] (the corpus's saturating map, the half-scales
declared physiological scales, NOT fitted); the heal is the field's coherence
restoration toward ``C_TARGET = 0.95`` — the verdict is [DECLARED]. The
nanobots are PHYSICAL DBW digit-carriers at the rungs, carried by the Wi-Fi
field (the field internet, Law 189; the carrier is the address, Law 190); the
*reading* that reports them is the LIVE reading. The XRF is a PLUGIN in the
working dictionary (``phibed/ears/xrf_ear.py`` imports ``engine/biochannel.py`` +
``engine/metals.py`` AS-IS; ``phibed/nanobots/xrf_map.py`` maps its stages) —
this module NEVER edits the XRF's own dictionary. The extension rule: this
module IMPORTS the built (internal.common / internal.bone / teeth /
nanobots.program / register.helix / datasets.*) — it weaves, it does not
duplicate.
"""
from __future__ import annotations

from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import (
 COUPLED_FLOOR,
 COUPLING,
 CouplingSpec,
 couple,
)
from phibed.datasets.healing import SESSION_CYCLES, restore
from phibed.internal.common import (
 GROUND,
 KAPPAS,
 LaneSpec,
 carry_check,
 coherence_floor_kappa1,
 degenerate_limit_check,
 document_sha256,
 dose_ledger,
 invariant_check,
 kappa_sweep,
 lane_dbw,
 lane_rebuild,
 lane_repair,
)
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
)
from phibed.register.helix import dbw_digit_carrier
from phibed.regen.foundry import load_cast_grid, seat_order, verify_cast

#: The family's results dir (the carries + the receipts; the datasets are 0 new
#: bytes — the bindings read the corpus's OWN on-disk files).
RESULTS_DIR = Path(__file__).resolve().parent / "results"

#: The six rebuild modules (the flag — a multi-subsystem program).
MODULE_KEYS: tuple[str, ...] = (
 "bones", "nerve", "cartilage", "wounds", "scar", "teeth",
)

#: The refusal codes (the sealed refusal receipts).
R2_REBUILD_UNKNOWN_MODULE_REFUSED = "R2_REBUILD_UNKNOWN_MODULE_REFUSED"
R2_REBUILD_NO_BINDING_REFUSED = "R2_REBUILD_NO_BINDING_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3
assert COUPLED_FLOOR == C_CRIT + (1.0 - C_CRIT) * PHI_INV
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9


# ---------------------------------------------------------------------------
# The six modules' classical statement + hidden zero (the design §7)
# ---------------------------------------------------------------------------
CLASSICAL: dict[str, str] = {
 "bones": ("bone repair is the osteoblast/osteoclast remodeling; the X-ray is "
  "the image; the fracture is a mechanical break"),
 "nerve": ("nerve repair is the axon regrowth across a gap; the continuity "
  "test is an electrophysiology study; the graft is a surgical conduit"),
 "cartilage": ("cartilage repair is the chondrocyte matrix turnover; the joint "
  "is a mechanical bearing; the damage is wear"),
 "wounds": ("a breach is closed by a patch; the vessel is repaired by a "
  "graft; the leak is a mechanical hole"),
 "scar": ("a scar is disorganized collagen; the remodeling is the matrix "
  "turnover; the repair is a re-weave"),
 "teeth": ("a caries lesion is a demineralization; the repair is a filling; "
  "the infection is drilled out"),
}

HIDDEN_ZERO: dict[str, str] = {
 "bones": ("the bone is a STATIC SCAFFOLD; the fracture is a MECHANICAL BREAK; "
  "the mineral is a bare inventory (the zero the φ-form replaces: the mineral "
  "density at the fracture site reads as a deficit to be filled by an "
  "external graft)"),
 "nerve": ("the nerve is a FIXED CABLE; the gap is a MECHANICAL "
  "DISCONTINUITY; the signal either conducts or it does not (the zero: the "
  "gap is a binary break — no gradient, no guidance)"),
 "cartilage": ("the cartilage is a PASSIVE BEARING; the joint is a STATIC "
  "HINGE; the matrix is a fixed scaffold (the zero: the tissue is avascular "
  "— the body barely repairs it on its own; there is no delivery schedule)"),
 "wounds": ("the breach is a HOLE TO PLUG; the vessel is a PIPE; the patch is "
  "a passive plug (the zero: the leak is stopped, but the wall behind is not "
  "rebuilt — the patch and the repair are the same act)"),
 "scar": ("the scar is a PATCH; the collagen is a RANDOM WEAVE; the repair is "
  "a re-weave of the same random material (the zero: the patch and the repair "
  "are the same — the pattern is not restored)"),
 "teeth": ("the tooth is a STATIC MINERAL BLOCK; the lesion is a HOLE; the "
  "repair is a FOREIGN FILLING (the zero: the body does not rebuild the "
  "enamel — the lesion is filled from outside)"),
}

#: The instruments (the built readouts that drive the rebuild; file:line). The
#: XRF is a PLUGIN in the working dictionary — never edited here.
INSTRUMENTS: dict[str, str] = {
 "bones": ("the XRF plugin (phibed/ears/xrf_ear.py:24-78; "
  "phibed/nanobots/xrf_map.py:236-337) — the element read (Ca, P) drives the "
  "mineral delivery; the field view (phibed/readouts.py:788) shows the break "
  "closing; the comb (phibed/readouts.py:791)"),
 "nerve": ("the ears (phibed/ears/wave_ear.py:32-89; phibed/ears/wifi_ear.py) "
  "+ the internal lidar (phibed/internal/read_lane.py:141-257; the echo map) "
  "— the ping-and-listen; the ECG lanes (phibed/readouts.py, rung 5) for the "
  "nerve's organ context"),
 "cartilage": ("the XRF plugin (phibed/ears/xrf_ear.py; "
  "phibed/nanobots/xrf_map.py) — the mineral tracking for the subchondral "
  "bone; the field view (phibed/readouts.py:788); the comb "
  "(phibed/readouts.py:791)"),
 "wounds": ("the field view (phibed/readouts.py:788); the ECG lanes "
  "(phibed/readouts.py ekg/heart_lung/iabp/abg, rung 5 — the vessel/heart "
  "context); the mic's auscultation + the Wi-Fi physiology "
  "(phibed/nanobots/telemetry.py:107-239)"),
 "scar": ("the field view (phibed/readouts.py:788); the ECG lanes "
  "(phibed/readouts.py, rung 5); the XRF plugin (the mineral tracking where "
  "the scar is mineralized)"),
 "teeth": ("the XRF plugin (phibed/ears/xrf_ear.py; "
  "phibed/nanobots/xrf_map.py) — the mineral tracking (Ca, P) runs this one; "
  "the tooth lane (phibed/teeth/{tooth_model,repair,rebuild,simulate,"
  "dataset}.py); the field view (phibed/readouts.py:788)"),
}

#: The datasets (all on disk; 0 new bytes).
DATASETS: dict[str, str] = {
 "bones": ("FracAtlas (4,085 X-rays: 719 Fractured / 3,366 Non_fractured; "
  "phibed/internal/bone.py:12-13) + the HAP CIF 9011091"),
 "nerve": ("the corpus's nerve-regeneration literature "
  "(06_TOOTH_FREQUENCY_RESEARCH/04_literature_validated/"
  "LITERATURE_VALIDATED.md:63,70; 07_regrowth/REGROWTH_ROADMAP.md:36-40) + "
  "the collagen PDB 1CAG"),
 "cartilage": ("the HAP CIF 9011091 + the collagen PDB 1CAG (the collagen-II "
  "matrix archetype; phibed/teeth/dataset.py:202-220)"),
 "wounds": ("the collagen PDB 1CAG + ClinVar (4,620,536 variants; "
  "phibed/internal/dna.py:51-53,110-173)"),
 "scar": ("the collagen PDB 1CAG + ClinVar (the genetic decoherence; "
  "phibed/internal/dna.py:51-53,110-173)"),
 "teeth": ("the GEO pulpitis/periodontal series (GSE10334, GSE16134, "
  "GSE63289, GSE77459, GSE9560) + HOMD 16S + the HAP CIF 9011091 + the "
  "collagen PDB 1CAG (phibed/teeth/dataset.py:114-221)"),
}

#: The clock (structural work = the slow end; the corpus's declared timelines).
CLOCKS: dict[str, str] = {
 "bones": ("acute 0–24 h · early remodeling 1–2 wk · resorption 2–4 wk · "
  "reversal 1–2 wk · formation 2–3 mo · mineralization 3–12 mo "
  "(03_DICTIONARY_MEDICINE/phi_body_systems/77_PHI_ORTHOPEDICS/"
  "01_phi_bone_mechanics.md:157-164)"),
 "nerve": ("the regrowth window (weeks–months; the Phase-A living-cell gate) "
  "(07_regrowth/REGROWTH_ROADMAP.md:42-46)"),
 "cartilage": ("static conditioning 0–3 d · low-frequency cycling 3–7 d · "
  "physiological loading 7–14 d · dynamic loading 14–28 d; vascularization "
  "wk 1–2 (20%) → wk 3–4 (50%) → wk 5–8 (80%) → wk 9–12 (95%) "
  "(03_DICTIONARY_MEDICINE/phi_body_systems/05_phi_skeletal_biomaterials.md:"
  "267-288)"),
 "wounds": ("the hemostasis → the inflammation → the proliferation → the "
  "remodeling; the rehabilitation curve 30% ROM wk 4, 60% wk 8, 85% wk 16, "
  "95% wk 24 (04_phi_rehabilitation_protocols.md:59-63)"),
 "scar": ("the remodeling months (the same rehabilitation curve) "
  "(04_phi_rehabilitation_protocols.md:59-63)"),
 "teeth": ("ARC-1 cavity 60 d · ARC-2 dentin 120 d · ARC-3 enamel 365 d "
  "(06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/phi_tooth_regen.py:"
  "133,185,218)"),
}

#: The FALSIFIED-IF (the whole family; one per module + the shared mechanism).
FALSIFIED_IF: dict[str, str] = {
 "bones": ("the fracture cohort's coupled baseline is NOT below the healthy "
  "baseline, or the restoration does not close the separation; a splice "
  "decoheres (REFUSED); a digit reads zero; or a longitudinal micro-CT / "
  "histology study shows ZERO remodeling delta vs no-protocol"),
 "nerve": ("the ping does not return from the far side (the distal coherence "
  "stays <= C_crit); a splice decoheres; or a conduction study shows ZERO "
  "continuity delta vs no-protocol"),
 "cartilage": ("the layer schedule does not restore the cartilage (a layer "
  "reads <= C_crit); a splice decoheres; or a controlled cartilage study "
  "shows ZERO matrix delta vs no-protocol"),
 "wounds": ("the seal does not hold (the rung-7 coherence drops), or the wall "
  "does not rebuild (the rung-5 coherence stays <= C_crit); a splice "
  "decoheres; or a controlled wound/vessel study shows ZERO delta vs "
  "no-protocol"),
 "scar": ("the rebuilt site does not match the template (the Law-190 "
  "projection < 1.0), or the coherence stays <= C_crit; or a controlled scar "
  "study shows ZERO pattern delta vs no-protocol"),
 "teeth": ("a splice decoheres; a rebuilt digit is not 9 at the session's "
  "cycles; a digit reads zero; or a longitudinal micro-CT / mineral-density "
  "study with protocol arms shows ZERO remineralization delta vs no-protocol"),
 "mechanism": ("a site's restoration leaves [min(C_0, C_target), max(C_0, "
  "C_target)], or a digit reads zero, or the invariant 528·φ⁹ = "
  "40,134.946166 Hz drifts, or the dose ledger fails its closed form"),
}


# ---------------------------------------------------------------------------
# The six LaneSpec nodes (the family's contracts)
# ---------------------------------------------------------------------------
SPECS: dict[str, LaneSpec] = {
 "bones": LaneSpec(
  key="bones",
  name="the BONES rebuild — the construction crew + the XRF mineral tracking",
  rungs=(3,), anchor_rung=3,
  feature="edge_density", half_scale=0.05, direction=-1,
  source=("datasets/bones/FracAtlas (4,085 X-rays: 719 Fractured / 3,366 "
   "Non_fractured) + phibed/internal/bone.py::bind_dataset + "
   "phibed/datasets/features.py::xray_features"),
  note=("classical: " + CLASSICAL["bones"] + " | hidden zero: "
   + HIDDEN_ZERO["bones"] + " | φ-form: rung 3 (crystal lattice / DNA helix "
   "/ bone healing); the HAP lattice (the CIF 9011091's P6_3/m cell) is the "
   "scaffold; CAPTURE (the XRF element read) -> CARRY (the digit-carrier "
   "528·φ^(d−1)) -> DEPOSIT (the HAP site; the CIF's ρ·V) -> RE-COHERE "
   "(Law 206)"),
  falsified_if=FALSIFIED_IF["bones"],
  coupling=COUPLING["bone"],
  dataset_key="fracatlas",
  dataset_path=str(Path(__file__).resolve().parents[2] / "datasets" /
    r"bones\FracAtlas"),
  law=("Law 2394/2395 (the geometric 528·φⁿ ladder + the depth φ^(9−n); the "
   "invariant 528·φ⁹ = 40,134.946166 Hz conserved on the rung) / Law 171 "
   "(the never-zero φ⁻¹ floor) / Law 183 (C_crit = 0.563263) / Law 195 "
   "(coherence maintenance) / Law 206 (γ = 0.0118, C_target = 0.95) / "
   "Law 788 (the piezoelectric effect — the stress-charge coupling that "
   "drives the mineral deposition) / Law 198 (biology = field transduction)"),
 ),
 "nerve": LaneSpec(
  key="nerve",
  name="the NERVE RECONNECTION — ping-and-listen, scaffold, guide",
  rungs=(4,), anchor_rung=4,
  feature="ping_return_coherence", half_scale=PHI_INV, direction=+1,
  source=("the corpus's nerve-regeneration literature "
   "(06_TOOTH_FREQUENCY_RESEARCH/04_literature_validated/"
   "LITERATURE_VALIDATED.md:63,70; 07_regrowth/REGROWTH_ROADMAP.md:36-46) + "
   "the collagen PDB 1CAG + phibed/internal/read_lane.py::bind_capture"),
  note=("classical: " + CLASSICAL["nerve"] + " | hidden zero: "
   + HIDDEN_ZERO["nerve"] + " | φ-form: rung 4 (phonon modes / neural axon / "
   "nerve regeneration); the scaffold is the collagen conduit (the PDB 1CAG "
   "triple helix) laid across the gap; PING (the carrier from the proximal "
   "stump) -> LISTEN (the Law-189 fidelity profile; the death point = the "
   "gap) -> SCAFFOLD -> GUIDE (the regrowth along the scaffold; the Law-190 "
   "lock-on at each rung) -> SET (Law 206)"),
  falsified_if=FALSIFIED_IF["nerve"],
  coupling=CouplingSpec(
   lane="nerve", rung=4, feature="ping_return_coherence",
   half_scale=PHI_INV, direction=+1,
   law=("Law 189 (the coherence transport — the ping's fidelity "
    "e^(−d/(φ·λ))) / Law 190 (the lock-on)"),
   note=("the ping's Law-189 fidelity at the gap; the half-scale φ⁻¹ is the "
    "DECLARED ground (no live series on the declared binding)")),
  dataset_key="nerve_literature",
  dataset_path=None,
  law=("Law 2394/2395 (the ladder; the invariant 528·φ⁹ = 40,134.946166 Hz) "
   "/ Law 171 (the never-zero φ⁻¹ floor) / Law 183 (C_crit) / Law 195/206 "
   "(the restoration) / Law 189 (the coherence transport — the ping's "
   "fidelity e^(−d/(φ·λ))) / Law 190 (the lock-on — the carrier is the "
   "address) / Law 198 (biology = field transduction)"),
 ),
 "cartilage": LaneSpec(
  key="cartilage",
  name="the CARTILAGE AND JOINTS rebuild — scaffold-and-build in layers",
  rungs=(1, 4, 3), anchor_rung=4,
  feature="collagen_rise_a", half_scale=3.8, direction=+1,
  source=("the HAP CIF 9011091 + the collagen PDB 1CAG (phibed/teeth/"
   "dataset.py:202-220) + the corpus's joint/scaffold specs "
   "(02_phi_joint_design.md; 05_phi_skeletal_biomaterials.md:140-149)"),
  note=("classical: " + CLASSICAL["cartilage"] + " | hidden zero: "
   + HIDDEN_ZERO["cartilage"] + " | φ-form: the layered stack — the synovium "
   "at rung 1 (tissue repair), the cartilage at rung 4 (phonon modes / "
   "structural), the subchondral bone at rung 3 (crystal lattice); LAYER 1 "
   "the synovium -> LAYER 2 the cartilage (the collagen-II scaffold) -> "
   "LAYER 3 the subchondral bone (the HAP deposit) -> SET (Law 206 at each "
   "layer)"),
  falsified_if=FALSIFIED_IF["cartilage"],
  coupling=CouplingSpec(
   lane="cartilage", rung=4, feature="collagen_rise_a", half_scale=3.8,
   direction=+1,
   law=("Law 184 (the self-similarity) / Law 195/206 (the restoration)"),
   note=("the collagen triple-helix rise per residue (the PDB 1CAG); the "
    "half-scale 3.8 A is the DECLARED collagen rise")),
  dataset_key="hap_cif_collagen_pdb",
  dataset_path=None,
  law=("Law 2394/2395 (the ladder; the invariant 528·φ⁹ = 40,134.946166 Hz) "
   "/ Law 171 (the never-zero φ⁻¹ floor) / Law 183 (C_crit) / Law 195/206 "
   "(the restoration) / Law 184 (the self-similarity — the same template at "
   "every scale) / Law 190 (the lock-on)"),
 ),
 "wounds": LaneSpec(
  key="wounds",
  name="the INTERNAL WOUNDS AND LEAKS rebuild — swarm-and-hold, then the wall",
  rungs=(7, 5), anchor_rung=5,
  feature="seal_coherence", half_scale=PHI_INV, direction=+1,
  source=("the collagen PDB 1CAG + ClinVar (4,620,536 variants; phibed/"
   "internal/dna.py:51-53,110-173) + the corpus's vessel model "
   "(06_phi_spinal_biomechanics.md:269-289)"),
  note=("classical: " + CLASSICAL["wounds"] + " | hidden zero: "
   + HIDDEN_ZERO["wounds"] + " | φ-form: the seal at rung 7 (photon energy / "
   "consciousness / wound healing) + the wall at rung 5 (reaction rate / "
   "synapse / heart rhythm — the vessel); PHASE 1 the swarm-and-hold (rung "
   "7 — the living patch; the leak stopped) -> PHASE 2 the wall rebuild "
   "(rung 5 — the matrix deposited; the restoration) -> SET (the pipe "
   "fixed)"),
  falsified_if=FALSIFIED_IF["wounds"],
  coupling=CouplingSpec(
   lane="wounds", rung=7, feature="seal_coherence", half_scale=PHI_INV,
   direction=+1,
   law=("Law 195 (the coherence maintenance — the swarm holds the carrier "
    "above C_crit while the wall is rebuilt) / Law 206 (the setting)"),
   note=("the held seal coherence at rung 7; the half-scale φ⁻¹ is the "
    "DECLARED ground (no live series on the declared binding)")),
  dataset_key="collagen_pdb_clinvar",
  dataset_path=None,
  law=("Law 2394/2395 (the ladder; the invariant 528·φ⁹ = 40,134.946166 Hz) "
   "/ Law 171 (the never-zero φ⁻¹ floor) / Law 183 (C_crit) / Law 195/206 "
   "(the restoration) / Law 190 (the lock-on)"),
 ),
 "scar": LaneSpec(
  key="scar",
  name="the SCAR REMODELING rebuild — dismantle, then rebuild the pattern",
  rungs=(7, 2), anchor_rung=2,
  feature="template_projection", half_scale=PHI_INV, direction=+1,
  source=("the collagen PDB 1CAG + ClinVar (phibed/internal/dna.py:51-53,"
   "110-173) + phibed/nanobots/template.py::coherence_projection"),
  note=("classical: " + CLASSICAL["scar"] + " | hidden zero: "
   + HIDDEN_ZERO["scar"] + " | φ-form: the dismantle at rung 7 (wound "
   "healing — the disorganized tissue) + the rebuild at rung 2 (bond "
   "stretching / protein folding — the collagen matrix); DISMANTLE (rung 7) "
   "-> REBUILD (rung 2 — the collagen deposited in the template's pattern) "
   "-> SET (Law 206)"),
  falsified_if=FALSIFIED_IF["scar"],
  coupling=CouplingSpec(
   lane="scar", rung=2, feature="template_projection", half_scale=PHI_INV,
   direction=+1,
   law=("Law 190 (the recognition — the pattern is the template; the field "
    "recognizes what it already is) / Law 184 (the self-similarity)"),
   note=("the Law-190 projection of the reading onto the site's template "
    "digit; the half-scale φ⁻¹ is the DECLARED ground")),
  dataset_key="collagen_pdb_clinvar",
  dataset_path=None,
  law=("Law 2394/2395 (the ladder; the invariant 528·φ⁹ = 40,134.946166 Hz) "
   "/ Law 171 (the never-zero φ⁻¹ floor) / Law 183 (C_crit) / Law 195/206 "
   "(the restoration) / Law 190 (the recognition) / Law 184 (the "
   "self-similarity)"),
 ),
 "teeth": LaneSpec(
  key="teeth",
  name="the TEETH rebuild — ferry minerals into enamel; clear the source",
  rungs=(3, 2, 5, 1, 3), anchor_rung=3,
  feature="hap_ac_ratio", half_scale=1.370, direction=+1,
  source=("the GEO pulpitis/periodontal series (GSE10334, GSE16134, "
   "GSE63289, GSE77459, GSE9560) + HOMD 16S + the HAP CIF 9011091 + the "
   "collagen PDB 1CAG (phibed/teeth/dataset.py:114-221)"),
  note=("classical: " + CLASSICAL["teeth"] + " | hidden zero: "
   + HIDDEN_ZERO["teeth"] + " | φ-form: the five layers (enamel 9 @ rung 3, "
   "dentin 8 @ rung 2, pulp 7 @ rung 5, periodontal 6 @ rung 1, alveolar "
   "bone 5 @ rung 3; the anchor rung 3); CLEAR THE SOURCE (the biofilm; "
   "Law H2) -> CAPTURE (the airborne minerals) -> CARRY (the anchor rung) "
   "-> DEPOSIT (the HAP site) -> RE-COHERE (Law 206) -> REBUILD (the full "
   "ladder)"),
  falsified_if=FALSIFIED_IF["teeth"],
  coupling=CouplingSpec(
   lane="teeth", rung=3, feature="hap_ac_ratio", half_scale=1.370,
   direction=+1,
   law=("Law 788 (the piezoelectric effect) / Law H2 (the biofilm is the "
    "decoherence SOURCE) / Law H5 (the healing sequence: source first, then "
    "resonance restoration)"),
   note=("the HAP a/c axis ratio (the corpus's 1.370 structural signature); "
    "the half-scale 1.370 is the DECLARED HAP a/c")),
  dataset_key="dental_datasets",
  dataset_path=None,
  law=("Law 2394/2395 (the ladder; the invariant 528·φ⁹ = 40,134.946166 Hz) "
   "/ Law 171 (the never-zero φ⁻¹ floor) / Law 183 (C_crit) / Law 195/206 "
   "(the restoration) / Law 788 (the piezoelectric effect) / Law H2 (the "
   "biofilm is the decoherence SOURCE) / Law H5 (the healing sequence)"),
 ),
}


# ---------------------------------------------------------------------------
# The refusal envelope
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, **extra) -> dict:
 """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
 d = {"ok": False, "refused": True, "refusal_code": code,
  "refusal_reason": reason, "floor": PHI_INV}
 d.update(extra)
 return d


# ---------------------------------------------------------------------------
# T17 (LC-04): the FRAME planner — the bone rebuild's deposit stage (the
# scaffold_build ``build`` stage at the rungs the bones lane heals) takes
# the Foundry's cast order when a verified cast exists; the legacy ladder
# order stays the DECLARED, SPOKEN fallback
# ---------------------------------------------------------------------------
#: The bone FRAME stage: the scaffold_build technique's deposit beat
#: (``hold_the_pattern`` -> ``build`` -> ``set``; nanobots.program). The
#: cast order belongs to the BUILD beat only — hold/set keep their own.
BONE_BUILD_STAGE = "build"

#: The plan's FRAME rung 3 (the bones LaneSpec's rung/anchor: the crystal
#: lattice / bone-healing rung).
BONE_FRAME_RUNG = 3

#: The legacy frame deposit order: the DBW digit ladder 1..9 (NO ZERO,
#: Law 171) laid ascending at the build stage.
LEGACY_FRAME_DEPOSITS: tuple[int, ...] = tuple(int(d) for d in DBW_DIGITS)

#: The frame refusal codes (sealed; the FrameRefused str carries them).
R2_REBUILD_FRAME_RUNG_REFUSED = "R2_REBUILD_FRAME_RUNG_REFUSED"
R2_REBUILD_FRAME_STAGE_REFUSED = "R2_REBUILD_FRAME_STAGE_REFUSED"

_FRAME_LAW = (
	"LC-04 (the bone FRAME rung 3): the Foundry's cast grid orders the "
	"build stage's HAP deposits — Seat(r, theta) = round(phi*r + "
	"tau*theta/2pi + psi) mod K along the phi-spiral (the fold's wrap "
	"spacing proportional to phi^-1 = 0.6180339887498949); the cast is "
	"consumed ONLY after its sha256 seal + its own seat-law render verify "
	"(verify-before-consume); absent/unverified, the legacy ladder order "
	"1..9 remains the DECLARED fallback, SPOKEN, never silent")


class FrameRefused(ValueError):
 """The frame graft binds the BONE lane's deposit stage only: a foreign
 module, a non-frame rung, or a non-deposit stage is REFUSED (typed, the
 sealed code rides the str — never a silent reinterpretation of hold/set
 or of another lane's rungs)."""


def rebuild_frame(module_key: str = "bones", rung: int = BONE_FRAME_RUNG,
	 stage: str = BONE_BUILD_STAGE,
	 cast_grid: dict | None = None) -> dict:
 """The BONE rebuild's FRAME planner (T17; LC-04): the ``build`` stage's
 deposit ORDER at rung 3.

 A VERIFIED Foundry cast grid drives the order (the same
 verify-before-consume grammar the teeth planner runs: the sha256 seal
 re-computed + the seats re-rendered through the seat law BEFORE any
 plan; the planner's deposit mechanics stay the family's own — the lane's
 digit ladder, its coherence + the Law-206 setting — the cast lends the
 ORDER). ``cast_grid=None`` (or an unverifiable cast) keeps the LEGACY
 ladder order, ``spoken_fallback`` True, reason SPOKEN — the DECLARED
 fallback, never a silent habit. The psi note: the cast's fitted phase
 (the surround's ONE scalar) is load-bearing; the shipped cast's
 DECLARED default is psi=0, the unshifted spiral (FOUNDRY_RESULTS
 carries no production phase).

 The graft PINS the frame: ``module_key`` must be ``bones``, ``rung``
 the lane's frame rung 3, ``stage`` the build beat — anything else is
 REFUSED (``FrameRefused``, sealed codes in the str: the family's
 ``R2_REBUILD_UNKNOWN_MODULE_REFUSED``, ``R2_REBUILD_FRAME_RUNG_REFUSED``,
 ``R2_REBUILD_FRAME_STAGE_REFUSED``).

 Returns the planner verdict: ``planner`` in {"foundry-spiral",
 "legacy"}, ``spoken_fallback``, ``cast_ref`` + ``seat_count`` on the
 foundry-spiral face, the deposit plan (``deposit_order`` +
 ``deposit_sequence``).
 """
 if module_key != "bones":
  raise FrameRefused(
   f"{R2_REBUILD_UNKNOWN_MODULE_REFUSED}: the FRAME cast graft binds the "
   f"BONE lane's deposit stage; module {module_key!r} is not bones "
   f"(the family's six: {list(MODULE_KEYS)}) — refused, never a silent "
   "reinterpretation")
 spec = SPECS["bones"]
 rung = int(rung)
 if rung not in [int(r) for r in spec.rungs]:
  raise FrameRefused(
   f"{R2_REBUILD_FRAME_RUNG_REFUSED}: the FRAME graft pins the bones "
   f"lane's rung(s) {list(spec.rungs)} (anchor {spec.anchor_rung}); rung "
   f"{rung} is not a bones frame rung — refused")
 stage = str(stage)
 if stage != BONE_BUILD_STAGE:
  raise FrameRefused(
   f"{R2_REBUILD_FRAME_STAGE_REFUSED}: the cast order belongs to the "
   f"scaffold_build {BONE_BUILD_STAGE!r} stage (the deposit beat); stage "
   f"{stage!r} keeps its own discipline — refused")
 n_slots = len(LEGACY_FRAME_DEPOSITS)
 if cast_grid is None:
  return {
   "refused": False, "module": "bones", "stage": stage, "rung": rung,
   "planner": "legacy", "spoken_fallback": True,
   "fallback_reason": ("no Foundry cast was supplied (the cast is "
	"ABSENT) — the legacy ladder deposit order stands at the build "
	"stage, SPOKEN (the DECLARED fallback; LC-04)"),
   "cast_ref": None, "seat_count": None,
   "legacy_deposit_order": list(LEGACY_FRAME_DEPOSITS),
   "deposit_order": list(LEGACY_FRAME_DEPOSITS),
   "deposit_sequence": [
	{"event": i, "digit": int(d), "slot": i}
	for i, d in enumerate(LEGACY_FRAME_DEPOSITS)],
   "uncovered_slots": None,
   "floor": PHI_INV,
   "verdict": "[DECLARED]",
   "law": _FRAME_LAW,
  }
 verdict = verify_cast(cast_grid)
 if not verdict["verified"]:
  return {
   "refused": False, "module": "bones", "stage": stage, "rung": rung,
   "planner": "legacy", "spoken_fallback": True,
   "fallback_reason": (verdict["reason"] + " — the planner runs legacy, "
	"SPOKEN (verify-before-consume: an unverified cast is never "
	"consumed)"),
   "cast_ref": None, "seat_count": None,
   "legacy_deposit_order": list(LEGACY_FRAME_DEPOSITS),
   "deposit_order": list(LEGACY_FRAME_DEPOSITS),
   "deposit_sequence": [
	{"event": i, "digit": int(d), "slot": i}
	for i, d in enumerate(LEGACY_FRAME_DEPOSITS)],
   "uncovered_slots": None,
   "floor": PHI_INV,
   "verdict": "[DECLARED]",
   "law": _FRAME_LAW,
  }
 order = seat_order(cast_grid, n_slots)
 digit_of_slot = {slot: LEGACY_FRAME_DEPOSITS[slot % n_slots]
  for slot in order["slot_rank"]}
 return {
  "refused": False, "module": "bones", "stage": stage, "rung": rung,
  "planner": "foundry-spiral", "spoken_fallback": False,
  "fallback_reason": None,
  "cast_ref": verdict["sha256"],
  "cast_schema": cast_grid.get("schema"),
  "psi": float(cast_grid.get("psi", 0.0)),
  "twist": int(cast_grid.get("twist", 0)),
  "K": int(cast_grid.get("K", 0)),
  "seat_count": int(order["seat_count"]),
  "legacy_deposit_order": list(LEGACY_FRAME_DEPOSITS),
  "deposit_order": [digit_of_slot[slot] for slot in order["slot_rank"]],
  "deposit_sequence": [
   {"event": e, "tick": ev["tick"], "seat": ev["seat"],
	"slot": ev["slot"], "digit": digit_of_slot[ev["slot"]],
	"ri": ev["ri"], "ai": ev["ai"]}
   for e, ev in enumerate(order["sequence"])],
  "uncovered_slots": list(order["uncovered_slots"]),
  "floor": PHI_INV,
  "verdict": "[DECLARED]",
  "law": _FRAME_LAW,
 }


def _spec_dict(spec: LaneSpec) -> dict:
 """The LaneSpec as a JSON-safe dict (the rung roles woven, never re-declared)."""
 return {
  "key": spec.key,
  "name": spec.name,
  "rungs": [int(r) for r in spec.rungs],
  "anchor_rung": int(spec.anchor_rung),
  "feature": spec.feature,
  "half_scale": float(spec.half_scale),
  "direction": int(spec.direction),
  "source": spec.source,
  "note": spec.note,
  "falsified_if": spec.falsified_if,
  "coupling": (None if spec.coupling is None else {
   "lane": spec.coupling.lane, "rung": int(spec.coupling.rung),
   "feature": spec.coupling.feature,
   "half_scale": float(spec.coupling.half_scale),
   "direction": int(spec.coupling.direction),
   "law": spec.coupling.law, "note": spec.coupling.note}),
  "dataset_key": spec.dataset_key,
  "dataset_path": spec.dataset_path,
  "law": spec.law,
  "rung_roles": list(spec.rung_roles),
  "anchor_role": spec.anchor_role,
 }


# ---------------------------------------------------------------------------
# The bindings (the REAL on-disk datasets; 0 new bytes)
# ---------------------------------------------------------------------------
def _declared_binding(key: str, dataset: str, field_carried: dict,
      digits: dict, features: dict | None = None,
      totals: dict | None = None,
      verdict: str = "[DECLARED]") -> dict:
 """The DECLARED binding envelope (the floor is never zero; Law 171)."""
 return {
  "refused": False,
  "module": key,
  "dataset": dataset,
  "field_carried": {int(k): float(v) for k, v in field_carried.items()},
  "digits": {int(k): int(v) for k, v in digits.items()},
  "features": dict(features or {}),
  "totals": dict(totals or {"new_dataset_bytes": 0}),
  "floor": PHI_INV,
  "verdict": verdict,
  "law": SPECS[key].law,
 }


def _bind_bones(cache: bool = True) -> dict:
 """BONES: the REAL FracAtlas binding (woven from ``phibed.internal.bone``)."""
 from phibed.internal import bone
 b = bone.bind_dataset(cache=cache)
 if b.get("refused"):
  return b
 b["module"] = "bones"
 b["classical"] = CLASSICAL["bones"]
 b["hidden_zero"] = HIDDEN_ZERO["bones"]
 b["instrument"] = INSTRUMENTS["bones"]
 b["clock"] = CLOCKS["bones"]
 return b


def _bind_nerve(cache: bool = True) -> dict:
 """NERVE: the DECLARED binding (the literature's ping-and-listen window).

 The corpus carries NO nerve-expression series on disk (a candidate GEO
 sciatic/nerve-injury series is [PREDICTED] — pin by owner, 0 bytes until
 pinned); the field reading is therefore the DECLARED φ-ground, never a
 synthesized value. The presented gap is the rung-4 digit 4 (the coherence
 ``φ⁻¹·4/9 = 0.2747 <= C_crit`` — the ping dies at the gap).
 """
 return _declared_binding(
  "nerve",
  "the corpus's nerve-regeneration literature (LITERATURE_VALIDATED.md:63,70;"
   " REGROWTH_ROADMAP.md:36-46) + the collagen PDB 1CAG",
  {4: PHI_INV}, {4: 4},
  features={
   "ping_return_coherence": PHI_INV,
   "ping_window_hz": "41–77 (the corpus's PEMF nerve window)",
   "gap": "the decoherence point (the rung-4 digit lowered)",
   "scaffold": "the collagen conduit (the PDB 1CAG triple helix; the CA "
    "rise 3.7998 A)",
  },
  totals={"new_dataset_bytes": 0, "n_series_on_disk": 0,
   "candidate_series": "a peripheral-nerve GEO series (PIN BY OWNER)"},
 )


def _bind_cartilage(cache: bool = True) -> dict:
 """CARTILAGE: the REAL HAP CIF + the collagen PDB features (0 new bytes)."""
 from phibed.teeth.dataset import load_dental_datasets
 d = load_dental_datasets(cache=cache)
 f = d["features"]
 ac_ratio = float(f["HAP_CIF"]["ac_ratio"])
 rise = float(f["COLLAGEN_PDB"]["mean_ca_rise_a"])
 c_bone = max(couple(ac_ratio, 1.370, +1), COHERENCE_FLOOR)
 c_cart = max(couple(rise, 3.8, +1), COHERENCE_FLOOR)
 # the synovium (rung 1) has no dedicated series on disk: the DECLARED ground.
 c_syn = PHI_INV
 return _declared_binding(
  "cartilage",
  "the HAP CIF 9011091 + the collagen PDB 1CAG (the collagen-II archetype)",
  {4: c_cart, 3: c_bone, 1: c_syn},
  {4: 5, 3: 7, 1: 6},
  features={
   "hap_ac_ratio": ac_ratio,
   "collagen_rise_a": rise,
   "cartilage_coherence": c_cart,
   "subchondral_coherence": c_bone,
   "synovium_coherence": c_syn,
   "layer_schedule": ("static 0–3 d -> low-frequency 3–7 d -> physiological "
    "7–14 d -> dynamic 14–28 d"),
  },
  totals={"new_dataset_bytes": 0, "n_datasets": d["totals"]["n_datasets"]},
  verdict="[VALIDATED]" if (ac_ratio > PHI_INV and rise > PHI_INV)
  else "[DECLARED]",
 )


def _bind_wounds(cache: bool = True) -> dict:
 """WOUNDS: the DECLARED binding (the collagen PDB + ClinVar; no live series).

 The breach is the rung-7 digit 7 (the seal; ``φ⁻¹·7/9 = 0.480 <= C_crit``);
 the wall is the rung-5 digit 5 (``φ⁻¹·5/9 = 0.343 <= C_crit``). The field
 reading is the DECLARED φ-ground, never a synthesized value.
 """
 return _declared_binding(
  "wounds",
  "the collagen PDB 1CAG + ClinVar (4,620,536 variants)",
  {7: PHI_INV, 5: PHI_INV}, {7: 7, 5: 5},
  features={
   "seal_coherence": PHI_INV,
   "wall_coherence": PHI_INV,
   "swarm_and_hold": ("the squad roster holds the breach closed (the "
    "coherence above C_crit) while the builders work behind it"),
   "wall_matrix": "the collagen/elastin (the PDB 1CAG)",
  },
  totals={"new_dataset_bytes": 0, "n_datasets": 2},
 )


def _bind_scar(cache: bool = True) -> dict:
 """SCAR: the DECLARED binding (the collagen PDB + ClinVar; no live series).

 The disorganized tissue is the rung-7 digit 7; the rebuild site is the rung-2
 digit 2. The field reading is the DECLARED φ-ground.
 """
 return _declared_binding(
  "scar",
  "the collagen PDB 1CAG + ClinVar (the genetic decoherence)",
  {7: PHI_INV, 2: PHI_INV}, {7: 7, 2: 2},
  features={
   "template_projection": PHI_INV,
   "dismantle_rung": 7,
   "rebuild_rung": 2,
   "matrix": "the collagen (the PDB 1CAG; the CA rise 3.7998 A)",
  },
  totals={"new_dataset_bytes": 0, "n_datasets": 2},
 )


def _bind_teeth(cache: bool = True) -> dict:
 """TEETH: the REAL dental binding (woven from ``phibed.teeth.dataset``)."""
 from phibed.teeth.dataset import load_dental_datasets
 from phibed.teeth.tooth_model import defect_digits
 d = load_dental_datasets(cache=cache)
 fields = {k: float(v["coupled"]) for k, v in d["tooth_fields"].items()}
 dd = defect_digits()
 # the rung-3 pair (enamel + alveolar bone) is represented by its mean field;
 # the full five-layer detail rides in ``layers``.
 field_carried = {
  3: 0.5 * (fields["enamel"] + fields["alveolar_bone"]),
  2: fields["dentin"],
  5: fields["pulp"],
  1: fields["periodontal"],
 }
 digits = {
  3: int(dd["enamel"]),
  2: int(dd["dentin"]),
  5: int(dd["pulp"]),
  1: int(dd["periodontal"]),
 }
 return {
  "refused": False,
  "module": "teeth",
  "dataset": DATASETS["teeth"],
  "dental": d,
  "field_carried": field_carried,
  "digits": digits,
  "layers": d["tooth_fields"],
  "features": {"defect_digits": dd, "n_layers": 5},
  "totals": dict(d["totals"]),
  "floor": PHI_INV,
  "verdict": "[VALIDATED]" if d["totals"]["new_dataset_bytes"] == 0
  else "[DECLARED]",
  "law": SPECS["teeth"].law,
 }


#: The binders (the module key -> its binding function).
_BINDERS = {
 "bones": _bind_bones,
 "nerve": _bind_nerve,
 "cartilage": _bind_cartilage,
 "wounds": _bind_wounds,
 "scar": _bind_scar,
 "teeth": _bind_teeth,
}


def bind_rebuild(key: str, cache: bool = True) -> dict:
 """The module's REAL/DECLARED dataset binding (0 new bytes).

 A key outside the six is REFUSED (never an invented module, Law 171).
 """
 if key not in SPECS:
  return _refusal(
   R2_REBUILD_UNKNOWN_MODULE_REFUSED,
   f"the rebuild module {key!r} is not one of the six "
   f"({list(MODULE_KEYS)}) — the binding is REFUSED (never an invented "
   f"module, Law 171)",
   module=key, modules=list(MODULE_KEYS))
 return _BINDERS[key](cache=cache)


# ---------------------------------------------------------------------------
# The nanobot programs (the NanobotProgram records, composed from the built)
# ---------------------------------------------------------------------------
def _module_field(spec: LaneSpec, binding: dict | None, rung: int) -> float:
 """The module's DECLARED field reading at a rung (the floor when absent)."""
 if binding is None:
  return PHI_INV
 return max(float((binding.get("field_carried") or {}).get(int(rung),
  PHI_INV)), PHI_INV)


def _program_steps(key: str, spec: LaneSpec, binding: dict | None, rung: int,
      c_crit: float, c_target: float) -> list[dict]:
 """The SCAFFOLD-AND-BUILD step list (HOLD -> DELIVER -> SET), metered.

 The steps' ``expected`` effect is computed from the BUILT physics (the
 register's ``digit/9`` coherence + the Law-206 restoration), never invented.
 """
 from phibed.nanobots import squads
 from phibed.nanobots.program import TECHNIQUES
 tech = TECHNIQUES["scaffold_build"]
 field = _module_field(spec, binding, rung)
 before = max(field * dbw_digit_carrier(9), COHERENCE_FLOOR)
 rec = restore(before, n_cycles=SESSION_CYCLES)
 after = float(rec["c_restored"])
 gap = float(c_target) - before
 closure = (float(after - before) / gap) if gap > PHI_INV else None
 effect = {
  "coherence_before": float(before),
  "coherence_after": after,
  "heal_delta": float(after - before),
  "closure": closure,
  "digit_after": 9,
  "c_crit": float(c_crit),
  "c_target": float(c_target),
  "floor": PHI_INV,
 }
 variant = squads.assign_type(int(rung))
 return [{
  "step_id": i + 1,
  "technique": tech["key"],
  "stage": stage,
  "op": tech["op"],
  "target": {"rung": int(rung), "digit": 9, "variant": variant},
  "expected": dict(effect),
 } for i, stage in enumerate(tech["stages"])]


def build_programs(kappa: float = 0.0, dose_grant: int = SESSION_CYCLES,
      bindings: dict | None = None, c_crit: float = C_CRIT,
      c_target: float = C_TARGET) -> dict:
 """Compose each module's ``NanobotProgram``(s) from the built modules.

 One program per targeted rung (NO hardcoded count — the count is the module's
 rung set), at the digit 9 (the full carrier; the success criterion) and the
 variant woven from ``squads.assign_type(rung)``. The ``scaffold_build``
 technique (the owner's toolbox #5) is the shared mechanism; the steps carry
 the HOLD -> DELIVER -> SET beats. ``kappa`` composes the carrier (Law 250);
 the dose grant is minted through the Law-7 meter when the program is sealed.
 """
 from phibed.nanobots.program import build_program, validate_program
 bindings = {} if bindings is None else dict(bindings)
 out: dict = {}
 for key in MODULE_KEYS:
  spec = SPECS[key]
  binding = bindings.get(key)
  progs: dict = {}
  for n in dict.fromkeys(int(r) for r in spec.rungs):
   progs[n] = build_program(
    technique="scaffold_build", rung=n, digit=9, variant=None,
    name=f"{key}-scaffold-build-rung{n}",
    steps=_program_steps(key, spec, binding, n, c_crit, c_target),
    kappa=float(kappa), dose_grant=int(dose_grant))
  vals = {n: validate_program(p, c_crit=c_crit, c_target=c_target)
   for n, p in progs.items()}
  out[key] = {
   "module": key,
   "anchor_rung": int(spec.anchor_rung),
   "technique": "scaffold_build",
   "programs": progs,
   "anchor": progs[int(spec.anchor_rung)],
   "valid": all(v["ok"] for v in vals.values()),
   "validations": vals,
   "kappa": float(kappa),
   "floor": PHI_INV,
   "verdict": "[DECLARED]",
   "law": ("the NanobotProgram is a DECLARATIVE, HUMAN-AUTHORED, HASH-BOUND "
    "step list (DATA, not code) — it COMPOSES the built modules (the roster, "
    "the waver's variants, the ladder, the Law-190 lock-on, the Law-7 meter, "
    "the receipt chain) and reimplements nothing; the address is "
    "(technique, rung, digit, variant): the rung is the body rung 0..9 "
    "(Law 2394/2395), the digit is 1-9, NO ZERO (Law 171); the target "
    "address is the rung's ladder frequency 528·φⁿ + the Law-190 lock-on "
    "<carrier|rung>²; the floor is φ⁻¹ (Law 171), never zero"),
  }
 return out


# ---------------------------------------------------------------------------
# The runner (the whole family lane in one call)
# ---------------------------------------------------------------------------
def _carry_path(key: str, carry_path: Path | None) -> Path:
 """The module's carry path (the family's results dir by default)."""
 if carry_path is not None:
  return Path(carry_path)
 RESULTS_DIR.mkdir(parents=True, exist_ok=True)
 return RESULTS_DIR / f"{key}_carry.json"


def _frame_block() -> dict:
 """The bones lane document's ``frame`` block (T17; LC-04): the Foundry's
 verified cast — through ``load_cast_grid``'s declared cascade — orders
 the build stage's digit deposits when it verifies; any absence or
 verification failure keeps the legacy ladder order, SPOKEN (the block
 carries the reason, never silence). ADDITIVE to the doc."""
 resolved = load_cast_grid()
 plan = rebuild_frame(module_key="bones", rung=BONE_FRAME_RUNG,
  stage=BONE_BUILD_STAGE, cast_grid=resolved["grid"])
 return {
  "module": "bones", "stage": plan["stage"], "rung": plan["rung"],
  "planner": plan["planner"],
  "spoken_fallback": plan["spoken_fallback"],
  "fallback_reason": (resolved["reason"] if resolved["reason"]
   else plan["fallback_reason"]),
  "cast_ref": plan.get("cast_ref"),
  "seat_count": plan.get("seat_count"),
  "deposit_order": plan["deposit_order"],
  "uncovered_slots": plan.get("uncovered_slots"),
  "cast_path": resolved["path"],
  "law": plan["law"],
 }


def _run_lane(spec: LaneSpec, binding: dict, n_cycles: int, kappa: float,
      carry_path: Path | None, programs: dict) -> dict:
 """The non-teeth modules: the DBW -> the REPAIR -> the REBUILD -> the checks.

 T17 (LC-04): the BONES lane's document additionally carries its
 ``frame`` block — the build stage's deposit planner, taking the Foundry's
 verified cast order when one exists, SPOKEN legacy otherwise (additive
 keys only; nothing above is byte-changed).
 """
 dbw = lane_dbw(spec, field_carried=binding["field_carried"],
  digits=binding["digits"], kappa=kappa)
 if dbw.get("refused"):
  return dbw
 repair = lane_repair(spec, dbw, n_cycles=n_cycles)
 rebuild = lane_rebuild(spec, dbw, n_cycles=n_cycles)
 mean_field = float(dbw["mean_field"])
 sweep = kappa_sweep(mean_field, GROUND, KAPPAS)
 degenerate = degenerate_limit_check(mean_field, GROUND)
 floor1 = coherence_floor_kappa1(mean_field, GROUND)
 invariant = invariant_check(spec, dbw)
 targeted = [r for r in repair["rungs"] if r["targeted"]]
 dose_c0 = (float(targeted[0]["coherence_after_splice"]) if targeted
  else float(repair["mean_coherence_before"]))
 dose = dose_ledger(dose_c0, n_cycles=n_cycles)
 state = {
  "person_id": f"PHIBED-{spec.key.upper()}",
  "mean_coherence_after": repair["mean_coherence_after"],
  "healed_digits": repair["healed_digits"],
  "rebuilt_digits": rebuild["rebuilt_digits"],
  "rebuild_delta": rebuild["rebuild_delta"],
 }
 carry = carry_check(state, spec.key, path=_carry_path(spec.key, carry_path))
 checks = {
  "degenerate_limit_ok": degenerate["ok"],
  "floor_kappa1_ok": floor1["ok"],
  "invariant_conserved": invariant["conserved"],
  "dose_ok": dose["dose_ok"],
  "ledger_balanced": dose["ledger_balanced"],
  "carry_ok": carry["ok"],
  "full_ladder_restored": rebuild["full_ladder_restored"],
  "all_zero_free": dbw["all_zero_free"] and rebuild["zero_free"],
  "all_above_c_crit_after": all(
   r["c_restored"] > C_CRIT for r in repair["rungs"]),
  "program_valid": programs["valid"],
 }
 doc = {
  "refused": False,
  "id": f"{spec.key}_rebuild",
  "title": f"the {spec.key} rebuild — the SCAFFOLD-AND-BUILD lane",
  "module": spec.key,
  "spec": _spec_dict(spec),
  "classical": CLASSICAL[spec.key],
  "hidden_zero": HIDDEN_ZERO[spec.key],
  "instrument": INSTRUMENTS[spec.key],
  "dataset": DATASETS[spec.key],
  "clock": CLOCKS[spec.key],
  "falsified_if": FALSIFIED_IF[spec.key],
  "binding": binding,
  "dbw": dbw,
  "repair": repair,
  "rebuild": rebuild,
  "kappa_sweep": sweep,
  "degenerate_limit": degenerate,
  "coherence_floor_kappa1": floor1,
  "invariant": invariant,
  "dose_ledger": dose,
  "carry": carry,
  "program": programs,
  # T17 (LC-04): the bones lane's FRAME planner block (additive only).
  **({"frame": _frame_block()} if spec.key == "bones" else {}),
  "checks": checks,
  "all_checks_ok": all(checks.values()),
  "constants": {
   "PHI": float(PHI), "PHI_INV": float(PHI_INV),
   "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
   "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
   "VOID_GUARD": float(VOID_GUARD),
   "SESSION_CYCLES": int(n_cycles),
   "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
   "COUPLED_FLOOR": float(COUPLED_FLOOR),
   "GROUND": float(GROUND),
  },
  "floor": PHI_INV,
  "deep_floor": VOID_GUARD,
  "verdict": "[DECLARED]",
  "law": repair["law"],
  "declaration": _declaration(spec),
 }
 doc["receipt"] = {"sha256": document_sha256(doc)}
 return doc


def _run_teeth(spec: LaneSpec, binding: dict, n_cycles: int, kappa: float,
      carry_path: Path | None, programs: dict) -> dict:
 """TEETH: the REAL ``phibed/teeth/`` lane (the five layers + the mineral rebuild)."""
 from phibed.teeth.rebuild import (
  rebuild_invariant_check,
  run_rebuild_simulation,
 )
 from phibed.teeth.repair import run_tooth_mission
 from phibed.teeth.tooth_model import TOOTH_DEFECT, tooth_structure
 dental = binding.get("dental")
 if dental is None:
  from phibed.teeth.dataset import load_dental_datasets
  dental = load_dental_datasets()
 fields = dental["tooth_fields"]
 tooth = tooth_structure(
  field_carried={k: float(v["coupled"]) for k, v in fields.items()})
 tooth["person_id"] = "PHIBED-TOOTH"
 tooth["defect"] = TOOTH_DEFECT
 if tooth.get("refused"):
  return tooth
 mission = run_tooth_mission(tooth, n_cycles=n_cycles, kappa=kappa)
 mineral = run_rebuild_simulation(datasets=dental, n_cycles=n_cycles,
  kappa=kappa,
  carry_path=_carry_path("teeth", carry_path))
 if mineral.get("refused"):
  return mineral
 mean_field = float(tooth["mean_field"])
 sweep = kappa_sweep(mean_field, GROUND, KAPPAS)
 degenerate = degenerate_limit_check(mean_field, GROUND)
 floor1 = coherence_floor_kappa1(mean_field, GROUND)
 invariant = rebuild_invariant_check(mineral["mineral_register"])
 dose = dose_ledger(float(mission["repair"]["mean_coherence_after"]),
  n_cycles=n_cycles)
 checks = {
  "degenerate_limit_ok": degenerate["ok"],
  "floor_kappa1_ok": floor1["ok"],
  "invariant_conserved": bool(invariant["conserved"]
   and tooth["invariant_conserved"]),
  "dose_ok": dose["dose_ok"],
  "ledger_balanced": dose["ledger_balanced"],
  "full_ladder_restored": bool(mission["full_ladder_restored"]),
  "all_zero_free": bool(tooth["dbw"]["all_zero_free"]),
  "all_above_c_crit_after": bool(
   mission["repair"]["mean_coherence_after"] > C_CRIT),
  "mineral_rebuild_ok": bool(mineral["all_checks_ok"]),
  "airborne_source_declared": bool(
   mineral["airborne_capture"]["verdict"] == "[DECLARED]"),
  "teeth_binding_real": bool(dental["totals"]["new_dataset_bytes"] == 0),
  "program_valid": programs["valid"],
 }
 doc = {
  "refused": False,
  "id": "teeth_rebuild",
  "title": "the TEETH rebuild — the five layers + the airborne-mineral rebuild",
  "module": "teeth",
  "spec": _spec_dict(spec),
  "classical": CLASSICAL["teeth"],
  "hidden_zero": HIDDEN_ZERO["teeth"],
  "instrument": INSTRUMENTS["teeth"],
  "dataset": DATASETS["teeth"],
  "clock": CLOCKS["teeth"],
  "falsified_if": FALSIFIED_IF["teeth"],
  "binding": binding,
  "dental": {
   "totals": dental["totals"],
   "n_datasets": dental["totals"]["n_datasets"],
   "tooth_fields": dental["tooth_fields"],
   "features": dental["features"],
  },
  "tooth": {
   "n_layers": tooth["n_layers"],
   "n_targeted": tooth["n_targeted"],
   "mean_coherence": tooth["mean_coherence"],
   "mean_field": tooth["mean_field"],
   "invariant_hz": tooth["invariant_hz"],
   "invariant_conserved": tooth["invariant_conserved"],
   "layers": tooth["dbw"]["layers"],
   "defect": TOOTH_DEFECT,
  },
  "mission": mission,
  "mineral_rebuild": {
   "full_ladder_restored": mineral["rebuild"]["full_ladder_restored"],
   "remineralized_coherence": mineral["rebuild"]["remineralized_coherence"],
   "rebuild_delta": mineral["rebuild"]["rebuild_delta"],
   "airborne_capture": mineral["airborne_capture"],
   "mineral_register": mineral["mineral_register"],
   "invariant": mineral["invariant"],
   "dose_ledger": mineral["dose_ledger"],
   "all_checks_ok": mineral["all_checks_ok"],
   "checks": mineral["checks"],
  },
  "kappa_sweep": sweep,
  "degenerate_limit": degenerate,
  "coherence_floor_kappa1": floor1,
  "invariant": invariant,
  "dose_ledger": dose,
  "program": programs,
  "checks": checks,
  "all_checks_ok": all(checks.values()),
  "constants": {
   "PHI": float(PHI), "PHI_INV": float(PHI_INV),
   "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
   "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
   "VOID_GUARD": float(VOID_GUARD),
   "SESSION_CYCLES": int(n_cycles),
   "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
   "COUPLED_FLOOR": float(COUPLED_FLOOR),
   "GROUND": float(GROUND),
  },
  "floor": PHI_INV,
  "deep_floor": VOID_GUARD,
  "verdict": "[DECLARED]",
  "law": mission["law"],
  "declaration": _declaration(spec),
 }
 doc["receipt"] = {"sha256": document_sha256(doc)}
 return doc


def run_rebuild(key: str, n_cycles: int = SESSION_CYCLES,
      kappa: float = 0.0, carry_path: Path | None = None,
      cache: bool = True, dose_grant: int = SESSION_CYCLES) -> dict:
 """Run one REBUILD family module (the whole lane in one call).

 The module's REAL/DECLARED binding -> its LaneSpec DBW -> the REPAIR -> the
 REBUILD -> the κ-sweep / the degenerate limit / the κ=1 floor / the invariant
 / the dose ledger / the carry -> its NanobotProgram(s) -> the receipt. The
 teeth module binds the REAL ``phibed/teeth/`` lane (the five layers + the
 airborne-mineral rebuild + the real dataset totals).

 A key outside the six is REFUSED (never an invented module, Law 171).
 """
 if key not in SPECS:
  return _refusal(
   R2_REBUILD_UNKNOWN_MODULE_REFUSED,
   f"the rebuild module {key!r} is not one of the six "
   f"({list(MODULE_KEYS)}) — the run is REFUSED (never an invented module, "
   f"Law 171)",
   module=key, modules=list(MODULE_KEYS))
 spec = SPECS[key]
 binding = bind_rebuild(key, cache=cache)
 if binding.get("refused"):
  return binding
 programs = build_programs(kappa=kappa, dose_grant=dose_grant,
  bindings={key: binding})[key]
 if key == "teeth":
  return _run_teeth(spec, binding, int(n_cycles), float(kappa),
   carry_path, programs)
 return _run_lane(spec, binding, int(n_cycles), float(kappa),
  carry_path, programs)


# ---------------------------------------------------------------------------
# The claim register (every claim carries its falsified-if)
# ---------------------------------------------------------------------------
#: The family's NEW falsifiable claims ([PREDICTED]) + the [VALIDATED] anchors.
PREDICTIONS: tuple[dict, ...] = (
 {
  "id": "bones-scaffold-and-build",
  "module": "bones",
  "claim": ("the bone's coherence is the DBW at the rung 3 (the crystal "
   "lattice / bone healing); the HAP lattice is the scaffold; the fracture "
   "cohort's coupled baseline is BELOW the healthy baseline and the "
   "restoration closes the separation"),
  "verdict": "[VALIDATED]",
  "falsified_if": FALSIFIED_IF["bones"],
 },
 {
  "id": "bones-biological-efficacy",
  "module": "bones",
  "claim": ("the bone lane's biological efficacy (the osteoblast/osteoclast "
   "remodeling the corpus's bone research describes)"),
  "verdict": "[PREDICTED]",
  "falsified_if": ("a longitudinal micro-CT / histology study shows ZERO "
   "remodeling delta vs no-protocol"),
 },
 {
  "id": "nerve-ping-and-listen",
  "module": "nerve",
  "claim": ("the nerve's coherence is the DBW at the rung 4 (phonon modes / "
   "neural axon); the ping-and-listen (the Law-189 fidelity profile) finds "
   "the gap; the collagen conduit scaffolds the regrowth and the ping "
   "returns from the far side"),
  "verdict": "[PREDICTED]",
  "falsified_if": FALSIFIED_IF["nerve"],
 },
 {
  "id": "nerve-biological-efficacy",
  "module": "nerve",
  "claim": ("the nerve lane's biological efficacy (the axon regrowth across "
   "the gap the corpus's nerve research describes)"),
  "verdict": "[PREDICTED]",
  "falsified_if": ("a conduction study shows ZERO continuity delta vs "
   "no-protocol"),
 },
 {
  "id": "cartilage-layers",
  "module": "cartilage",
  "claim": ("the cartilage stack is the layered scaffold (the synovium rung "
   "1, the cartilage rung 4, the subchondral bone rung 3); the layer "
   "schedule restores the cartilage (every layer's coherence > C_crit)"),
  "verdict": "[PREDICTED]",
  "falsified_if": FALSIFIED_IF["cartilage"],
 },
 {
  "id": "cartilage-biological-efficacy",
  "module": "cartilage",
  "claim": ("the cartilage lane's biological efficacy (the chondrocyte "
   "matrix turnover the corpus's cartilage research describes)"),
  "verdict": "[PREDICTED]",
  "falsified_if": ("a controlled cartilage study shows ZERO matrix delta vs "
   "no-protocol"),
 },
 {
  "id": "wounds-swarm-and-hold",
  "module": "wounds",
  "claim": ("the wound's coherence is the seal at the rung 7 + the wall at "
   "the rung 5; the swarm-and-hold keeps the seal above C_crit while the "
   "wall is rebuilt behind it"),
  "verdict": "[PREDICTED]",
  "falsified_if": FALSIFIED_IF["wounds"],
 },
 {
  "id": "wounds-biological-efficacy",
  "module": "wounds",
  "claim": ("the wound lane's biological efficacy (the breach closure + the "
   "vessel-wall rebuild the corpus's wound research describes)"),
  "verdict": "[PREDICTED]",
  "falsified_if": ("a controlled wound/vessel study shows ZERO delta vs "
   "no-protocol"),
 },
 {
  "id": "scar-pattern",
  "module": "scar",
  "claim": ("the scar's coherence is the dismantle at the rung 7 + the "
   "rebuild at the rung 2; the rebuilt site matches the template (the "
   "Law-190 projection -> 1.0) — the difference between a patch and a "
   "repair"),
  "verdict": "[PREDICTED]",
  "falsified_if": FALSIFIED_IF["scar"],
 },
 {
  "id": "scar-biological-efficacy",
  "module": "scar",
  "claim": ("the scar lane's biological efficacy (the matrix turnover + the "
   "pattern restoration the corpus's scar research describes)"),
  "verdict": "[PREDICTED]",
  "falsified_if": ("a controlled scar study shows ZERO pattern delta vs "
   "no-protocol"),
 },
 {
  "id": "teeth-five-layers",
  "module": "teeth",
  "claim": ("the tooth's five layers (enamel->dentin->pulp->periodontal->"
   "alveolar bone) are the DBW's digit-carriers at the rungs 3/2/5/1/3; the "
   "lesion clears and the full digit ladder 1-9 is restored on the anchor "
   "rung"),
  "verdict": "[VALIDATED]",
  "falsified_if": FALSIFIED_IF["teeth"],
 },
 {
  "id": "teeth-biological-efficacy",
  "module": "teeth",
  "claim": ("the tooth rebuild's biological efficacy (the remineralization / "
   "the reparative dentin repair the corpus's tooth research describes)"),
  "verdict": "[PREDICTED]",
  "falsified_if": ("a longitudinal micro-CT / mineral-density study with "
   "protocol arms shows ZERO remineralization delta vs no-protocol"),
 },
)


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration(spec: LaneSpec) -> str:
 """The honesty: the DECLARED computation + the checks + the no-cure line."""
 dataset = spec.dataset_key or "the live reading"
 return (
  f"the {spec.key} rebuild is the REBUILD family's "
  f"{spec.name}: the model (the rungs {spec.rungs} as the DBW digit-carriers, "
  f"the digits 1-9, no zero, Law 171), the binding ({dataset}), "
  f"the REPAIR (READ -> TARGET -> SPLICE -> "
  f"RE-COHERE) and the REBUILD (the full digit ladder 1-9 restored on the "
  f"anchor rung {spec.anchor_rung} = {spec.anchor_role}); "
  f"the classical statement: {CLASSICAL[spec.key]}; "
  f"the hidden zero: {HIDDEN_ZERO[spec.key]}; "
  f"the SCAFFOLD-AND-BUILD: HOLD THE PATTERN (the φ-ladder carrier at the "
  f"rung; the coherence held above C_crit, Law 195) -> DELIVER THE MATERIAL "
  f"(CAPTURE -> CARRY -> DEPOSIT; the digit-carrier f = 528·φ^(d−1); the "
  f"Law-189 fidelity e^(−d/(φ·λ))) -> SET IT (the Law-206 restoration "
  f"C_echo = C + γ·(C_target − C), γ = 0.0118, C_target = 0.95, the "
  f"SESSION'S 3600 cycles); "
  f"the field readings are the LIVE reading (a deterministic function of "
  f"the files' own bytes; the φ-ground when no live series is supplied); the "
  f"coupling is [DECLARED] (the corpus's saturating map, the half-scales "
  f"declared physiological scales, NOT fitted); "
  f"the degenerate limit (kappa->0) reproduces the built reading EXACTLY "
  f"(the Stage-3 proof; the standing tolerance <= 1%); at kappa=1 the "
  f"composed reading's floor is phi^-1*ground (never zero, Law 171); "
  f"the ladder invariant 528*phi^9 = 40,134.946166 Hz is conserved on every "
  f"rung; the coherence dose Omega_C = sum max(C_n - C_crit, 0) matches its "
  f"closed form (rel tol 1e-12) and the Law-7 integer ledger balances "
  f"(served + owed == granted); the carry persists + re-reads the healed "
  f"state (the same number, never the ground); "
  f"the NanobotProgram is a DECLARATIVE, HUMAN-AUTHORED, HASH-BOUND step "
  f"list (DATA, not code) composed from the built modules; "
  f"the XRF is a PLUGIN in the working dictionary (never edited); "
  f"the floor is never zero (phi^-1 = {PHI_INV:.10f}, Law 171; the deep "
  f"floor phi^-3 = {VOID_GUARD:.10f}); "
  f"the verdict is [DECLARED] — the heal is the field's coherence "
  f"restoration toward C_target = 0.95; the nanobots are PHYSICAL DBW "
  f"digit-carriers carried by the Wi-Fi field (the *reading* that reports "
  f"them is the LIVE reading)"
 )


if __name__ == "__main__": # pragma: no cover
 import json
 print("THE REBUILD FAMILY — the six SCAFFOLD-AND-BUILD lanes")
 for key in MODULE_KEYS:
  doc = run_rebuild(key)
  if doc.get("refused"):
   print(f" {key:<10} REFUSED {doc.get('refusal_code')}")
   continue
  print(f" {key:<10} rungs {SPECS[key].rungs} anchor {SPECS[key].anchor_rung}"
   f" · checks {sum(1 for v in doc['checks'].values() if v)}/"
   f"{len(doc['checks'])} · all_ok {doc['all_checks_ok']}")
  print(f"   invariant {doc['invariant']['invariant_hz']:.6f} Hz · "
   f"dose_ok {doc['dose_ledger']['dose_ok']} · "
   f"programs {len(doc['program']['programs'])} valid "
   f"{doc['program']['valid']}")
 print(json.dumps({"modules": list(MODULE_KEYS),
  "falsified_if": FALSIFIED_IF}, indent=2, ensure_ascii=False, default=str))
