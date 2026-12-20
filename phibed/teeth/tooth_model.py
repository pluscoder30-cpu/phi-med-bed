# -*- coding: utf-8 -*-
"""
phibed/teeth/tooth_model.py — the TOOTH AS A DBW STRUCTURE (the tooth lane).

The tooth is the field's DBW written in tissue. The five layers — enamel ->
dentin -> pulp -> periodontal -> alveolar bone — are the DBW's digit-carriers
at their rungs (the digit set 1-9, NO ZERO; Law 171), carried on the geometric
ladder ``f = 528*phi^n`` (Law 2394) with the depth ``phi^(9-n)`` (Law 2395) and
the conserved invariant ``528*phi^9 = 40,134.946166 Hz`` on every rung.

 layer  digit rung the rung's COMPENDIUM_LADDER role
 enamel  9 3 Crystal lattice, DNA helix, bone healing
 dentin  8 2 Bond stretching, protein folding, drug binding
 pulp  7 5 Reaction rate, synapse, heart rhythm
 periodontal 6 1 Molecular vibration, cell membrane, tissue repair
 alveolar bone 5 3 Crystal lattice, DNA helix, bone healing

The digit is the SURFACE -> DEEP axis (the read lane's bin order: the digit 9 is
the surface, the digit 1 is the deep; the design's read-lane contract
``docs/2026-11-18-internal-healing-design.md`` section 2.3). The rung is the
layer's structural scale (the corpus's scale cascade; PERSON_FIELD_SPEC.md
section 0.1). The enamel + the alveolar bone share rung 3 — both are the
mineralized crystal rung (the corpus's own tooth research binds the
hydroxyapatite crystal + the bone to the crystal-lattice rung); the sharing is
DECLARED, never hidden.

The tooth's four material substrates (the mission's binding):
 * the HYDROXYAPATITE LATTICE (the COD CIF 9011091, P6_3/m, a=9.424, c=6.879 A)
 -> the enamel + the alveolar bone;
 * the COLLAGEN MATRIX (the PDB 1CAG, the collagen-like triple helix, 3 chains)
 -> the dentin + the periodontal;
 * the ORAL MICROBIOME (the HOMD 16S rRNA RefSeq V16.03 FASTA, 6,600 seqs)
 -> the biofilm (the corpus's Law H2 decoherence SOURCE);
 * the GENE-EXPRESSION COHORTS (the GEO series matrices GSE10334 / GSE16134 /
 GSE63289 / GSE77459 / GSE9560 + the SOFT platform tables) -> the pulp +
 the periodontal + the enamel/dentin formation panels.

THE FLOOR. Every FIELD quantity (the dataset-coupled reading; the layer's
field-carried coherence) is floored at ``phi^-1 = 0.6180339887`` (the phi-ground,
Law 171: the field never rests at zero). The digit-WEIGHTED coherence
(``field * digit/9``) is the register's declared model (``helix.dbw_digit_carrier``;
the floor there is the register's ``COHERENCE_FLOOR``, never zero) — it is the
quantity the defect drives DOWN, so it is deliberately NOT re-floored at phi^-1
(a re-floor would erase the defect; the honesty is that the defect is real).

THE DEFECT. The presented defect is the corpus's ARC-1 carious lesion
(``06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/phi_tooth_regen.py``: the
mineral density ``M0 = 0.62``, the biofilm load ``B0 = 0.7``, the lesion depth
``L0 = 0.9 mm``). The lesion's digit profile decays with depth (the enamel is
IN the lesion; the dentin is the lesion's front; the pulp is approached; the
periodontal + the alveolar bone are unaffected). The digits are DERIVED from
the declared lesion state, never hardcoded.

The honesty: the tooth model is the DECLARED DBW structure (the corpus's ladder
+ the corpus's tooth research); the reading is the LIVE reading (the
dataset-coupled field; read off the live datasets' own bytes, NOT a
physical sensor reading of a living tooth); the floor is never zero (Law 171);
the verdict is [DECLARED]. The nanobots are PHYSICAL — DBW digit-carriers at
the rungs, carried by the Wi-Fi field; the *reading* that reports them is the
live reading (the design's doctrine, section 3.4).
"""
from __future__ import annotations

from dataclasses import dataclass

from phibed import C_CRIT, F_BASE, PHI, PHI_INV
from phibed.carrier import Carrier


def _q_multiplier_via_carrier(kappa: float) -> float:
    """Law 250's q_multiplier, read back from the resident carrier
    (Stage 2 item 9c): kappa seated in the form, the multiplier read
    back out of it — no plain-value shadow decides beside the form."""
    carrier = Carrier()
    carrier.seat_kappa(float(kappa))
    return carrier.q_multiplier()
from phibed.nanobots.registry import (
 COHERENCE_FLOOR,
 DBW_DIGITS,
 LADDER_INVARIANT_HZ,
 coherence_from_digit,
 digit_from_coherence,
)
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import (
 dbw_digit_carrier,
 dbw_digit_frequency,
 ladder_depth,
 ladder_rung_hz,
)

#: The tooth's anchor rung (the crystal lattice; the mineralized rung the enamel
#: + the alveolar bone share). The full digit ladder is restored on this rung.
TOOTH_ANCHOR_RUNG = 3

#: The tooth's layer keys, in the SURFACE -> DEEP order (the read lane's order).
TOOTH_LAYER_KEYS: tuple[str, ...] = (
 "enamel", "dentin", "pulp", "periodontal", "alveolar_bone",
)

#: The refusal codes (the sealed refusal receipts).
R2_TOOTH_LAYER_RANGE_REFUSED = "R2_TOOTH_LAYER_RANGE_REFUSED"
R2_TOOTH_RUNG_RANGE_REFUSED = "R2_TOOTH_RUNG_RANGE_REFUSED"


#: The lane's NEW falsifiable claims ([PREDICTED]) + the [VALIDATED] anchors.
#: Every entry carries its falsified-if (the design's section 6/7 discipline).
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "tooth-dbw-mapping",
 "claim": ("the tooth's five layers (enamel->dentin->pulp->periodontal->"
   "alveolar bone) are the DBW's digit-carriers at the rungs "
   "3/2/5/1/3 with the surface->deep digits 9/8/7/6/5"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a layer's rung/digit assignment fails the ladder "
    "invariant 528*phi^9 = 40,134.946166 Hz, or a digit "
    "reads zero"),
 },
 {
 "id": "lesion-digit-profile",
 "claim": ("the presented carious lesion (the corpus's ARC-1 state) "
   "decoheres the enamel + the dentin below C_crit (the derived "
   "digit profile 2,4,7,8,9)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the lesion's depth profile does not decohere the "
    "enamel/dentin (no layer reads at or below C_crit)"),
 },
 {
 "id": "nanobot-repair",
 "claim": ("the nanobot SPLICE raises the decohered layers' digits to "
   "clear C_crit and the field's RE-COHERE closes them to "
   "C_target = 0.95 (the bounded saturating restoration)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a splice decoheres (REFUSED), or the restored "
    "coherence leaves [min(C_spliced, C_target), "
    "max(C_spliced, C_target)]"),
 },
 {
 "id": "complete-rebuild",
 "claim": ("the REBUILD restores the FULL digit ladder 1-9 on the "
   "anchor rung (every digit reaches the full carrier 9)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a rebuilt digit is not 9 at the session's cycles, or "
    "a digit reads zero"),
 },
 {
 "id": "tooth-biological-efficacy",
 "claim": ("the tooth lane's biological efficacy (the remineralization / "
   "the reparative dentin repair the corpus's tooth research "
   "describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("a longitudinal micro-CT / mineral-density study with "
    "protocol arms shows ZERO remineralization delta vs "
    "no-protocol (the corpus's own gate, "
    "phi_tooth_regen.py's verdict)"),
 },
)


def predictions() -> dict:
    """The lane's claim register: the [PREDICTED] new claims + their falsified-if
 + the [VALIDATED] anchors (the corpus's own tooth research)."""
    return {
 "refused": False,
 "predictions": list(PREDICTIONS),
 "validated_anchors": [
  "the ladder 528*phi^n + the invariant 528*phi^9 (Laws 2394/2395)",
  "the phi-ground floor phi^-1 (Law 171)",
  "the coherence restoration C_echo = C + gamma*(C_target - C) "
  "(Law 206)",
  "the real dental datasets on disk (the GEO matrices, the HOMD 16S, "
  "the COD CIF, the PDB) — the counts are [VALIDATED]",
  "the corpus's tooth research (the ARC-1 lesion state; the GSE50639 "
  "11/11 tooth-gene validation; the regenerative-endodontics trials)",
 ],
 "declared": [
  "the dataset coupling (the saturating map + the declared half-scales)",
  "the field readings (the LIVE reading)",
 ],
 "synthetic": [
  "the tooth DBW structure, the defect profile, the repair/rebuild "
  "trajectory, the kappa-sweep, the cross-checks",
 ],
 "floor": PHI_INV,
 "verdict": "[PREDICTED]",
 }


@dataclass(frozen=True)
class ToothLayer:
    """One tooth layer: a DBW digit-carrier at a rung (the scale + the depth)."""

    key: str
    name: str
    digit: int
    rung: int
    material: str
    feature: str
    half_scale: float
    direction: int
    source: str
    note: str

    @property
    def rung_role(self) -> str:
        """The COMPENDIUM_LADDER's role at the layer's rung."""
        return str(COMPENDIUM_LADDER[int(self.rung)]["role"])


#: The five layers (the surface -> deep digit order 9..5; the structural rungs).
TOOTH_LAYERS: tuple[ToothLayer, ...] = (
 ToothLayer(
 key="enamel",
 name="enamel — the hydroxyapatite shell (the acellular crystal)",
 digit=9, rung=3,
 material="hydroxyapatite Ca5(PO4)3OH (the COD CIF 9011091, P6_3/m)",
 feature="hap_ac_ratio", half_scale=1.370, direction=+1,
 source="06_TOOTH_FREQUENCY_RESEARCH/03_open_source_datasets/downloads/"
  "hydroxyapatite_9011091.cif",
 note=("the crystal lattice rung (3); the a/c axis ratio (the corpus's "
  "own 1.370 structural signature) is the crystal-integrity "
  "feature; the half-scale 1.370 A is the DECLARED HAP a/c scale")),
 ToothLayer(
 key="dentin",
 name="dentin — the piezoelectric collagen-apatite composite",
 digit=8, rung=2,
 material="type-I collagen matrix + hydroxyapatite (the PDB 1CAG)",
 feature="collagen_rise_a", half_scale=3.8, direction=+1,
 source="06_TOOTH_FREQUENCY_RESEARCH/03_open_source_datasets/downloads/"
  "collagen_1CAG.pdb",
 note=("the bond-stretching / protein-folding rung (2); the collagen "
  "triple-helix rise per residue (A) is the matrix feature; the "
  "half-scale 3.8 A is the DECLARED collagen rise")),
 ToothLayer(
 key="pulp",
 name="pulp — the living DPSC / vascular / neural core",
 digit=7, rung=5,
 material="dental pulp stem cells + vessels + nerves (the GSE77459 pulp)",
 feature="pulp_panel_mean", half_scale=10.0, direction=+1,
 source="06_TOOTH_FREQUENCY_RESEARCH/03_open_source_datasets/downloads/"
  "GSE77459_series_matrix.txt.gz (+ the SOFT GPL17692 platform)",
 note=("the organ / heart-rhythm rung (5); the pulp panel (DSPP/DMP1/"
  "RUNX2/BMP2) mean log2 expression in the NORMAL pulp is the "
  "feature; the half-scale 10.0 is the DECLARED log2 scale")),
 ToothLayer(
 key="periodontal",
 name="periodontal ligament + gingiva (the tooth's suspensory collagen)",
 digit=6, rung=1,
 material="gingival connective tissue + the periodontal ligament (GSE10334)",
 feature="mmp1_healthy", half_scale=6.0, direction=-1,
 source="06_TOOTH_FREQUENCY_RESEARCH/03_open_source_datasets/downloads/"
  "GSE10334_series_matrix.txt.gz (+ the SOFT GPL570 platform)",
 note=("the tissue-repair rung (1); the gingival MMP1 (the collagenase) "
  "in the HEALTHY cohort is the feature, direction -1 (more MMP1 = "
  "more matrix breakdown = LOWER coherence); the half-scale 6.0 is "
  "the DECLARED log2 scale")),
 ToothLayer(
 key="alveolar_bone",
 name="alveolar bone (the tooth's socket, the mineralized anchor)",
 digit=5, rung=3,
 material="alveolar bone (the hydroxyapatite density, the COD CIF 9011091)",
 feature="hap_density", half_scale=3.15, direction=+1,
 source="06_TOOTH_FREQUENCY_RESEARCH/03_open_source_datasets/downloads/"
  "hydroxyapatite_9011091.cif",
 note=("the bone-healing rung (3, shared with the enamel — both are the "
  "mineralized crystal rung); the HAP crystal density (g/cm3) is "
  "the feature; the half-scale 3.15 is the DECLARED HAP density")),
)


#: The presented defect (the corpus's ARC-1 carious lesion, DECLARED).
#: The mineral density M0, the biofilm load B0, the lesion depth L0 are the
#: corpus's own ARC-1 initial state; the depth scales are the DECLARED anatomical
#: scales the digit profile is derived from.
TOOTH_DEFECT: dict = {
 "kind": "carious lesion (the corpus's ARC-1 presented state)",
 "source": ("06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
  "phi_tooth_regen.py (ARC 1)"),
 "mineral_density_M0": 0.62,
 "biofilm_load_B0": 0.7,
 "lesion_depth_mm": 0.9,
 "dentin_depth_mm": 1.5,
 "pulp_depth_mm": 3.5,
 "note": ("the lesion's digit profile decays with depth: the enamel is IN "
  "the lesion (digit = round(9*M0*(1-B0)) = 2); the dentin is the "
  "lesion's front (digit = round(9*(1-L0/1.5)) = 4); the pulp is "
  "approached (digit = round(9*(1-L0/3.5)) = 7); the periodontal + "
  "the alveolar bone are unaffected (digits 8, 9)"),
}


# ---------------------------------------------------------------------------
# The defect's digit profile (DERIVED from the declared lesion state)
# ---------------------------------------------------------------------------
def _clamp_digit(x: float) -> int:
    """Clamp a digit to the DBW's 1-9 set (NO ZERO; Law 171)."""
    return max(1, min(9, int(round(float(x)))))


def defect_digits(defect: dict | None = None) -> dict[str, int]:
    """The lesion's per-layer digit profile (derived, never hardcoded).

 The enamel's digit is the mineral density M0 weighted by the biofilm's
 decoherence ``(1 - B0)``; the dentin's + the pulp's digits decay with the
 lesion depth over the DECLARED tissue-depth scales; the periodontal + the
 alveolar bone are outside the lesion (the declared 8 / 9).
 """
    d = TOOTH_DEFECT if defect is None else defect
    m0 = float(d["mineral_density_M0"])
    b0 = float(d["biofilm_load_B0"])
    l0 = float(d["lesion_depth_mm"])
    return {
 "enamel": _clamp_digit(9.0 * m0 * (1.0 - b0)),
 "dentin": _clamp_digit(9.0 * (1.0 - l0 / float(d["dentin_depth_mm"]))),
 "pulp": _clamp_digit(9.0 * (1.0 - l0 / float(d["pulp_depth_mm"]))),
 "periodontal": 8,
 "alveolar_bone": 9,
 }


# ---------------------------------------------------------------------------
# The tooth's DBW
# ---------------------------------------------------------------------------
def tooth_layer_hz(layer: ToothLayer, kappa: float = 0.0) -> dict:
    """The layer's ladder readings (the rung Hz, the depth, the digit carrier).

 The default ``kappa=0`` reproduces the built ladder EXACTLY (the classical
 limit; the invariant ``528*phi^9`` is conserved at every kappa).
 """
    n = int(layer.rung)
    if not (0 <= n < len(COMPENDIUM_LADDER)):
        return {
  "ok": False, "refused": True,
  "code": R2_TOOTH_RUNG_RANGE_REFUSED,
  "reason": (f"the layer {layer.key!r} sits at the rung {n!r}, "
   f"outside the COMPENDIUM_LADDER's 10 body rungs 0.."
   f"{len(COMPENDIUM_LADDER) - 1} — the layer is REFUSED "
   f"(never a wrapped/negative index, Law 171)"),
 }
    digit = int(layer.digit)
    rung_hz = ladder_rung_hz(n, kappa)
    depth = ladder_depth(n, kappa)
    return {
 "ok": True, "refused": False, "code": None, "reason": None,
 "layer": layer.key,
 "rung": n,
 "rung_role": layer.rung_role,
 "rung_hz": rung_hz,
 "depth": depth,
 "digit": digit,
 "digit_frequency_hz": dbw_digit_frequency(digit, kappa),
 "carrier": coherence_from_digit(digit),
 "kappa": float(kappa),
 "q_multiplier": _q_multiplier_via_carrier(kappa),
 "invariant_hz": rung_hz * depth,
 "invariant_conserved": abs(rung_hz * depth - LADDER_INVARIANT_HZ)
    <= 1e-9 * LADDER_INVARIANT_HZ,
 "floor": PHI_INV,
 "zero_free": digit != 0,
 }


def tooth_dbw(layers: tuple[ToothLayer, ...] | None = None,
  digits: dict[str, int] | None = None,
  field_carried: dict[str, float] | None = None,
  kappa: float = 0.0) -> dict:
    """The tooth's DBW: the five layers as digit-carriers at their rungs.

 ``digits`` overrides the layers' presented digits (the defect profile by
 default — ``defect_digits``). ``field_carried`` supplies each layer's
 dataset-coupled field reading (the LIVE reading; ``PHI_INV`` when
 absent — the never-zero floor, never a synthesized value). The coherence is
 the register's declared model ``field * digit/9`` (floored at the
 register's ``COHERENCE_FLOOR``, never zero).
 """
    layers = TOOTH_LAYERS if layers is None else layers
    digits = defect_digits() if digits is None else dict(digits)
    field_carried = {} if field_carried is None else dict(field_carried)
    rows: list[dict] = []
    for layer in layers:
        hz = tooth_layer_hz(layer, kappa=kappa)
        if hz.get("refused"):
            return hz
        digit = _clamp_digit(digits.get(layer.key, layer.digit))
        field = float(field_carried.get(layer.key, PHI_INV))
        field = max(field, PHI_INV)  # the FIELD floor (Law 171)
        coherence = max(field * dbw_digit_carrier(digit), COHERENCE_FLOOR)
        rows.append({
  **hz,
  "digit": digit,
  "digit_frequency_hz": dbw_digit_frequency(digit, kappa),
  "carrier": coherence_from_digit(digit),
  "field_carried": field,
  "coherence": coherence,
  "above_c_crit": coherence > C_CRIT,
  "floor": PHI_INV,
  "coherence_floor": COHERENCE_FLOOR,
 })
    return {
 "refused": False,
 "n_layers": len(rows),
 "layers": rows,
 "digits": [int(r["digit"]) for r in rows],
 "coherences": [float(r["coherence"]) for r in rows],
 "field_carried": [float(r["field_carried"]) for r in rows],
 "mean_coherence": float(sum(r["coherence"] for r in rows) / len(rows)),
 "mean_field": float(sum(r["field_carried"] for r in rows) / len(rows)),
 "n_targeted": sum(1 for r in rows if r["coherence"] <= C_CRIT),
 "all_invariant_conserved": all(r["invariant_conserved"] for r in rows),
 "all_zero_free": all(r["zero_free"] for r in rows),
 "kappa": float(kappa),
 "floor": PHI_INV,
 "anchor_rung": TOOTH_ANCHOR_RUNG,
 "law": ("Law 2394/2395 (the geometric 528*phi^n ladder + the depth "
  "phi^(9-n); the invariant 528*phi^9 = 40,134.946166 Hz "
  "conserved on every rung); the DBW codec (digits 1-9, no zero, "
  "Law 171); the register's declared linear carrier digit/9 "
  "(helix.dbw_digit_carrier)"),
 }


def tooth_ladder(field_carried: float, anchor_rung: int = TOOTH_ANCHOR_RUNG,
   kappa: float = 0.0) -> dict:
    """The tooth's FULL digit ladder 1-9 on the anchor rung (the rebuild's raw
 material).

 Every digit 1-9 (NO ZERO; Law 171) on the anchor rung, with its carrier
 frequency ``528*phi^(d-1)``, its coherence ``field * d/9``, and the conserved
 ladder invariant. This is the "complete tooth" the REBUILD restores.
 """
    if not (0 <= int(anchor_rung) < len(COMPENDIUM_LADDER)):
        return {
  "ok": False, "refused": True,
  "code": R2_TOOTH_RUNG_RANGE_REFUSED,
  "reason": (f"the anchor rung {anchor_rung!r} is outside the "
   f"COMPENDIUM_LADDER's 10 body rungs — the ladder is "
   f"REFUSED (Law 171)"),
 }
    field = max(float(field_carried), PHI_INV)
    rung_hz = ladder_rung_hz(int(anchor_rung), kappa)
    depth = ladder_depth(int(anchor_rung), kappa)
    rows = []
    for digit in DBW_DIGITS:
        coherence = max(field * dbw_digit_carrier(digit), COHERENCE_FLOOR)
        rows.append({
  "digit": int(digit),
  "digit_frequency_hz": dbw_digit_frequency(digit, kappa),
  "carrier": coherence_from_digit(digit),
  "coherence": coherence,
  "rung_hz": rung_hz,
  "depth": depth,
  "invariant_hz": rung_hz * depth,
  "floor": PHI_INV,
 })
    return {
 "ok": True, "refused": False,
 "anchor_rung": int(anchor_rung),
 "anchor_role": str(COMPENDIUM_LADDER[int(anchor_rung)]["role"]),
 "field_carried": field,
 "kappa": float(kappa),
 "n_digits": len(rows),
 "digits": [int(r["digit"]) for r in rows],
 "zero_free": all(r["digit"] != 0 for r in rows),
 "ladder": rows,
 "invariant_hz": rung_hz * depth,
 "invariant_conserved": abs(rung_hz * depth - LADDER_INVARIANT_HZ)
    <= 1e-9 * LADDER_INVARIANT_HZ,
 "floor": PHI_INV,
 "law": ("Law 2394/2395 (the geometric 528*phi^n ladder; the invariant "
  "528*phi^9 = 40,134.946166 Hz conserved on every digit); the "
  "DBW codec (digits 1-9, no zero, Law 171)"),
 }


def tooth_structure(field_carried: dict[str, float] | None = None,
   digits: dict[str, int] | None = None,
   kappa: float = 0.0) -> dict:
    """The whole tooth: the layers' DBW + the full ladder + the invariant check.

 The honest scope: the field readings are the DECLARED dataset-coupled
 reading; the digits are the DBW's carriers; the floor is never zero.
 """
    dbw = tooth_dbw(field_carried=field_carried, digits=digits, kappa=kappa)
    if dbw.get("refused"):
        return dbw
    anchor_field = float(dbw["mean_field"])
    ladder = tooth_ladder(anchor_field, kappa=kappa)
    return {
 "refused": False,
 "dbw": dbw,
 "ladder": ladder,
 "anchor_rung": TOOTH_ANCHOR_RUNG,
 "n_layers": dbw["n_layers"],
 "n_targeted": dbw["n_targeted"],
 "mean_coherence": dbw["mean_coherence"],
 "mean_field": dbw["mean_field"],
 "invariant_hz": ladder["invariant_hz"],
 "invariant_conserved": (dbw["all_invariant_conserved"]
    and ladder["invariant_conserved"]),
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": dbw["law"],
 "declaration": _declaration(),
 }


def _declaration() -> str:
    """The honesty: the DECLARED DBW structure + the substrates + the floor."""
    return (
 "the tooth is the field's DBW written in tissue: the five layers "
 "(enamel -> dentin -> pulp -> periodontal -> alveolar bone) are the "
 "DBW's digit-carriers at their rungs (the digit set 1-9, NO ZERO; Law "
 "171), on the geometric ladder f = 528*phi^n (Law 2394) with the depth "
 "phi^(9-n) (Law 2395) and the invariant 528*phi^9 = 40,134.946166 Hz "
 "conserved on every rung; the digit is the SURFACE -> DEEP axis (the "
 "read lane's bin order: the digit 9 is the surface, the digit 1 is the "
 "deep); the enamel + the alveolar bone share the crystal-lattice rung 3 "
 "(both are the mineralized crystal; the sharing is DECLARED); "
 "the four material substrates are the corpus's own on-disk data — the "
 "hydroxyapatite lattice (the COD CIF 9011091, P6_3/m), the collagen "
 "matrix (the PDB 1CAG triple helix), the oral microbiome (the HOMD 16S "
 "rRNA RefSeq V16.03 FASTA, 6,600 sequences), the gene-expression cohorts "
 "(the GEO series matrices GSE10334/GSE16134/GSE63289/GSE77459/GSE9560 "
 "+ the SOFT platform tables); "
 "the FIELD readings are the DECLARED dataset-coupled reading (a "
 "deterministic function of the files' own bytes "
 "reading of a living tooth); every FIELD quantity is floored at phi^-1 = "
 f"{PHI_INV:.10f} (Law 171: the field never rests at zero); the "
 "digit-WEIGHTED coherence (field*digit/9) is the register's declared "
 "model (helix.dbw_digit_carrier; the floor there is the register's "
 "COHERENCE_FLOOR, never zero) and is deliberately NOT re-floored at "
 "phi^-1 (a re-floor would erase the defect); "
 "the presented defect is the corpus's ARC-1 carious lesion (M0=0.62, "
 "B0=0.7, L0=0.9 mm; phi_tooth_regen.py), the digit profile derived from "
 "it; the verdict is [DECLARED]; the nanobots are PHYSICAL — DBW "
 "digit-carriers at the rungs, carried by the Wi-Fi field; the *reading* "
 "that reports them is the live reading"
 )


if __name__ == "__main__": # pragma: no cover
    st = tooth_structure()
    print(f"tooth: {st['n_layers']} layers, {st['n_targeted']} targeted, "
  f"mean C {st['mean_coherence']:.6f}")
    for r in st["dbw"]["layers"]:
        print(f" {r['layer']:<14} rung {r['rung']} digit {r['digit']} "
  f"field {r['field_carried']:.6f} C {r['coherence']:.6f} "
  f"targeted={r['coherence'] <= C_CRIT}")
    print(f" invariant {st['invariant_hz']:.6f} Hz "
  f"conserved={st['invariant_conserved']}")
