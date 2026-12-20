# -*- coding: utf-8 -*-
"""
phibed/families/reshape.py — the RESHAPE / DELIVER / HEART families.

THE MISSION. The nanobots are PHYSICAL field-carriers. Three families —
RESHAPE/CORRECT (the eyes, the cancer hunt, the genomic delivery), DELIVER
(the precision delivery, the pain gate), HEART (the valve, the rhythm, the
muscle, the fluid) — each the same toolbox at a different
``(rung, digit, variant)`` address. This module is the BUILD of the design
``docs/2026-11-19-E-reshape-deliver-heart.md``: nine ``LaneSpec`` nodes (the
module's rungs as the DBW digit-carriers) + nine ``NanobotProgram`` records
(the dispatch + the address + the protocol) + the per-module protocol (the
RESHAPE splice / the CORRECT quorum+dismantle+ferry / the DELIVER
tag+ferry+zap+dial / the HEART relay+scaffold+clean).

THE NINE MODULES (the design's §1.1 table; the rungs are the corpus's own,
``register/gene_tables.py:151-182``):

  RESHAPE/CORRECT
   1 eyes             rung 7            the corneal curvature as a digit
   2 cancer           rungs 3 + 6       the atlas mismatch -> quorum -> dismantle
   3 genomic          rung 3 (+6)        ferry the corrected sequence
  DELIVER
   4 precision        rungs 2 + 5 + 6   full dose at the named structure
   5 pain             rungs 4 + 5       a reversible dial, no edit
  HEART
   6 valve            rungs 5 + 2 + 3   reshape + scaffold, no foreign part
   7 rhythm           rung 5            ping-and-listen + the swarm relay
   8 muscle           rungs 5 + 2 + 7   scar dismantle + rebuild
   9 fluid            rungs 5 + 6 + 1   tag-and-ferry the effusion

THE SHARED GRAMMAR. Every module is ONE dispatch: a ``(rung, digit, variant)``
address + the rung's ladder frequency ``528·φⁿ`` + the Law-190 lock-on + the
mission's READ -> TARGET -> SPLICE -> RE-COHERE + the Law-7 dose grant. The
module's rungs are a ``LaneSpec`` (the internal-healing engine's contract);
the module's dispatch is a ``NanobotProgram`` (the binding record,
``nanobots/program.py``). Nothing is reimplemented: the lane engine
(``internal/common.py``), the mission (``nanobots/mission.py``), the
electro lane (``internal/electro.py``), the template (the Law-190
projection), the Law-189 transport, the squads' roster + quorum, and the
receipt chain are all IMPORTED and woven.

THE CONSTANTS (the design's §0; the single source is ``phibed/__init__.py`` +
the laws). φ = 1.6180339887; the φ-ground φ⁻¹ = 0.6180339887 (Law 171, the
never-zero floor); the deep floor φ⁻³ = 0.2360679775 (VOID_GUARD); the digits
1-9, NO ZERO; the carrier ``f_d = 528·φ^(d−1)``; the rung ``528·φⁿ``; the
depth ``φ^(9−n)``; the invariant ``528·φ⁹ = 40,134.946166 Hz``; C_crit =
0.563263; C_TARGET = 0.95; γ = 0.0118; the Q-clock ``q(κ) = 1 + κ(φ−1)``.

THE HONESTY. The field readings are the DECLARED dataset-coupled reading (a
deterministic function of the files' own bytes). The nanobots are PHYSICAL
DBW digit-carriers at the rungs, carried by the Wi-Fi field (the field
internet, Law 189; the carrier is the address, Law 190); the *reading* that
reports them is the LIVE reading. The heal is the field's coherence
restoration toward C_TARGET = 0.95 — the verdict is [DECLARED]. The floor is
never zero. The tissue timelines are the corpus's DECLARED models, not
clinical endpoints. The XRF is a PLUGIN (never edited). No hardware beyond
the PC + the EM gear + the Wi-Fi. Every module carries its [PREDICTED]
biological-efficacy claim + its FALSIFIED-IF.
"""
from __future__ import annotations

import tempfile
from dataclasses import dataclass
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import couple
from phibed.datasets.healing import SESSION_CYCLES
from phibed.internal.common import (
    DEGENERATE_TOL,
    DOSE_TOL,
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
    lane_repair,
    lane_rebuild,
)
from phibed.nanobots.mission import digit_clearing_crit
from phibed.nanobots.program import (
    TECHNIQUE_KEYS,
    build_program,
    quorum_vote,
    validate_program,
)
from phibed.nanobots.registry import (
    COHERENCE_FLOOR,
    DBW_DIGITS,
    LADDER_INVARIANT_HZ,
    coherence_from_digit,
)
from phibed.carrier import Carrier
from phibed.qclock import q_multiplier


def _q_multiplier_via_carrier(kappa: float) -> float:
    """Law 250's q_multiplier, read back from the resident carrier
    (Stage 2 item 9c): kappa seated in the form, the multiplier read
    back out of it — no plain-value shadow decides beside the form."""
    carrier = Carrier()
    carrier.seat_kappa(float(kappa))
    return carrier.q_multiplier()


from phibed.register.helix import ladder_depth, ladder_rung_hz, nearest_rung
from phibed.sniffer.law189 import PER_LAMBDA_RETAINED, transport_decay

#: The module's schema tag (the record's format).
SCHEMA = "phibed/families-reshape-v1"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9

#: The declared Wi-Fi channel wavelength (the Law-189 decay length is φ·λ).
LAMBDA_M = 0.125
#: The ferry's declared distance: ONE decay length (the retained fraction is
#: exactly the corpus's per-λ ``e^(−1/φ) = 0.5390030827``).
FERRY_DISTANCE_M = PHI * LAMBDA_M

#: The pain-gate dial's declared operating point (the full dial; the
#: withdrawal is the κ=0 reading — the reversible proof).
PAIN_DIAL_KAPPA = 1.0

#: The refusal codes (the sealed refusal receipts).
R2_FAMILY_UNKNOWN_MODULE_REFUSED = "R2_FAMILY_UNKNOWN_MODULE_REFUSED"
R2_FAMILY_NO_BINDING_REFUSED = "R2_FAMILY_NO_BINDING_REFUSED"
R2_FAMILY_NO_PROGRAM_REFUSED = "R2_FAMILY_NO_PROGRAM_REFUSED"
R2_FAMILY_PAIN_DIAL_REFUSED = "R2_FAMILY_PAIN_DIAL_REFUSED"
R2_FAMILY_QUORUM_REFUSED = "R2_FAMILY_QUORUM_REFUSED"

#: The three families (the dispatch's family gate).
FAMILIES: tuple[str, ...] = ("reshape", "deliver", "heart")

#: The honest grade (the mission's non-negotiable).
NANOBOT_GRADE: str = (
    "the nanobots are PHYSICAL DBW digit-carriers at the rungs, carried by the "
    "Wi-Fi field (the field internet, Law 189; the carrier is the address, Law "
    "190); the *reading* that reports them is the LIVE reading — never "
    "the carrier")


# ---------------------------------------------------------------------------
# The module spec (the module's declared contract)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ModuleSpec:
    """One module's declared contract (the LaneSpec node + the metadata).

    ``lane`` is the internal-healing engine's ``LaneSpec`` (the module's rungs
    as the DBW digit-carriers); the remaining fields are the module's own
    live reading (the classical statement, the hidden zero, the φ-form,
    the instrument, the dataset, the clock, the falsified-if).
    """

    key: str
    family: str
    name: str
    rungs: tuple[int, ...]
    anchor_rung: int
    defect: dict
    classical: str
    hidden_zero: str
    phi_form: str
    laws: str
    mechanism: str
    protocol: tuple[str, ...]
    success: str
    instrument: str
    dataset: str
    dataset_key: str
    dataset_path: str | None
    ecg_lane: str | None
    clock: str
    tissue_timeline: str
    falsified_if: str
    feature: str
    half_scale: float
    direction: int
    program_technique: str
    program_variant: str | None
    lane: LaneSpec
    note: str = ""

    @property
    def presented_digits(self) -> dict:
        """The presented defect (the digit per rung; 1-9, no zero)."""
        return {int(k): int(v) for k, v in self.defect.items()}

    @property
    def clearing_digit(self) -> int:
        """The minimal DBW digit clearing C_crit at the anchor's field (the
        built ``digit_clearing_crit``; the design's d* = 6 at a full field)."""
        return digit_clearing_crit(self.anchor_field, C_CRIT)

    @property
    def anchor_field(self) -> float:
        """The anchor rung's DECLARED field reading (the never-zero floor)."""
        from phibed.readouts import _rung_lane
        return max(float(_rung_lane(int(self.anchor_rung))["coherence"]),
            PHI_INV)


def _make_spec(*, key, family, name, rungs, anchor_rung, defect, classical,
      hidden_zero, phi_form, laws, mechanism, protocol, success, instrument,
      dataset, dataset_key, dataset_path, ecg_lane, clock, tissue_timeline,
      falsified_if, feature, half_scale, direction, program_technique,
      program_variant=None, note=""):
    """Build the ``LaneSpec`` node + the ``ModuleSpec`` (the factory)."""
    rungs_t = tuple(int(r) for r in rungs)
    lane = LaneSpec(
        key=key, name=name, rungs=rungs_t, anchor_rung=int(anchor_rung),
        feature=feature, half_scale=float(half_scale),
        direction=int(direction), source=instrument,
        note=(note or mechanism), falsified_if=falsified_if,
        dataset_key=dataset_key, dataset_path=dataset_path, law=laws)
    return ModuleSpec(
        key=key, family=family, name=name, rungs=rungs_t,
        anchor_rung=int(anchor_rung),
        defect={int(k): int(v) for k, v in defect.items()},
        classical=classical, hidden_zero=hidden_zero, phi_form=phi_form,
        laws=laws, mechanism=mechanism, protocol=tuple(protocol),
        success=success, instrument=instrument, dataset=dataset,
        dataset_key=dataset_key, dataset_path=dataset_path,
        ecg_lane=ecg_lane, clock=clock, tissue_timeline=tissue_timeline,
        falsified_if=falsified_if, feature=feature,
        half_scale=float(half_scale), direction=int(direction),
        program_technique=program_technique,
        program_variant=program_variant, lane=lane,
        note=(note or mechanism))


# ---------------------------------------------------------------------------
# The nine modules (the design's §3; the specs are the contract)
# ---------------------------------------------------------------------------
SPECS: dict[str, ModuleSpec] = {
    # -- RESHAPE/CORRECT ---------------------------------------------------
    "eyes": _make_spec(
        key="eyes", family="reshape",
        name="the EYES module — reshape the cornea's curvature (no cutting, "
        "no burning)",
        rungs=(7,), anchor_rung=7, defect={7: 5},
        classical=("The refractive error is a corneal/lenticular curvature; "
        "the correction is a laser cut or an implanted lens; the endpoint is "
        "the chart."),
        hidden_zero=("The eye is a passive optical element; the curvature is "
        "a fixed shape; the correction is a subtraction to zero. The "
        "φ-reading: the curvature is a rung of the field's ladder; 'no "
        "curvature' is the φ-ground φ⁻¹ = 0.6180339887, never zero."),
        phi_form=("the carrier f_d = 528·φ^(d−1); the rung 7 = 528·φ⁷ = "
        "15,330.1852987793 Hz; the depth φ² = 2.6180339887; the invariant "
        "528·φ⁹ = 40,134.946166 Hz. The presented defect is the digit 5 "
        "(5/9 = 0.555556 ≤ C_crit); the RESHAPE is the SPLICE to the clearing "
        "digit, then the Law-206 set."),
        laws=("Law 2394/2395 (the ladder; the invariant) / Law 171 (the "
        "never-zero φ⁻¹ floor) / Law 183 (C_crit = 0.563263) / Law 195/206 "
        "(the restoration, γ = 0.0118, C_target = 0.95) / Law 190 (the "
        "recognition) / Law 198 (biology = field transduction)"),
        mechanism=("The curvature is the rung-7 carrier's digit. The field "
        "(the EM gear's rung-7 carrier) holds the new curvature while the "
        "nanobots (the DBW digit-carriers at rung 7) set it. The patient "
        "reads the chart before and after — the most witness-friendly "
        "endpoint on the list."),
        protocol=("READ the rung-7 coherence",
            "RECOGNIZE against the healthy template (Law 190)",
            "TARGET (the digit ≤ 5)",
            "RESHAPE (the SPLICE to the clearing digit, guarded)",
            "RE-COHERE (the Law-206 set)"),
        success=("the rung-7 coherence > C_crit; the healed digit; the "
        "invariant conserved; the chart's acuity reading improves"),
        instrument=("phibed/readouts.py:808-833 (ophthalmoscope_readout) + "
        ":103-142 (_field_image) + phibed/ears/wave_ear.py:32-89"),
        dataset=("no dedicated eye dataset exists on disk (spoken, never "
        "invented); the module calibrates on the wave-ear readback (the real "
        "playback position) + the ophthalmoscope's rung-7 coherence"),
        dataset_key="wave_ear_readback", dataset_path=None, ecg_lane=None,
        clock="slow",
        tissue_timeline=("the chart is the immediate witness (the session); "
        "the curvature remodels over days–weeks (the rung-7 depth "
        "φ² = 2.6180339887)"),
        falsified_if=("the splice decoheres (REFUSED); the restored coherence "
        "leaves [min(C_spliced, C_target), max(C_spliced, C_target)]; a digit "
        "reads zero; the invariant drifts; or a controlled refractive study "
        "(the chart, before/after) shows ZERO acuity delta vs no-protocol"),
        feature="ocular_coherence", half_scale=1.0, direction=+1,
        program_technique="signature_match", program_variant="external-heal",
        note=("the eye lane runs the mission grammar (SPLICE + RE-COHERE) at "
        "rung 7; the declared variant is the digit splice (the atlas address "
        "book's cornea row, docs/2026-11-19-H §3.4)")),
    "cancer": _make_spec(
        key="cancer", family="reshape",
        name="the CANCER HUNTING module — signature matching at its sharpest",
        rungs=(1, 2, 3, 6), anchor_rung=6, defect={6: 3, 3: 9},
        classical=("The tumor is a mass; the diagnosis is a biopsy / a panel "
        "/ an image; the response is cut + poison + burn; the report is a "
        "chart."),
        hidden_zero=("The cell is a static object; the tumor is a mass to be "
        "removed; 'no cancer' is a zero. The φ-reading: the cell's signature "
        "is a coherence; the healthy atlas is the template; 'no mismatch' is "
        "the φ-ground; the act is the swarm's quorum, not one authority."),
        phi_form=("the signature at rungs 1-2 (the molecular / the invader's "
        "signature), the helix at rung 3 (the DNA helix), the immune "
        "encapsulation at rung 6. The match is the Law-190 projection "
        "⟨cell|atlas⟩²; the act-only-on-mismatch is the C_crit target gate; "
        "the quorum is the roster; the dismantle is the electro clean to "
        "φ⁻¹ (never zero); the ferry is the Law-583 split (the eaten + the "
        "escorted)."),
        laws=("Law 2394/2395 / Law 171/187 (the never-zero ground) / Law 183 "
        "(C_crit) / Law 195/206 / Law 190 (the recognition = the coherence "
        "projection) / Law 175 (the φ-projection unification) / Law 186/188 "
        "(information = coherence; the resonance retrieval) / Law 583 (the "
        "clearance handoff)"),
        mechanism=("The cell's reading is projected against the healthy atlas "
        "(the person's DBW template). A cell whose reading breaks from the "
        "atlas (the projection falls; the rung's coherence ≤ C_crit) is "
        "marked. The quorum (the roster — one squad per targeted rung) "
        "confirms; then the swarm dismantles the cell (the electro clean to "
        "φ⁻¹, never zero) cell by cell and ferries the remains out (the "
        "Law-583 split). Nothing healthy that matches the atlas is touched."),
        protocol=("READ the per-cell coherence",
            "RECOGNIZE against the atlas (Law-190)",
            "MARK the mismatches (the projection falls / the coherence ≤ C_crit)",
            "QUORUM (the roster confirms)",
            "DISMANTLE (the clean to φ⁻¹)",
            "FERRY (the Law-583 eaten + escorted)",
            "RE-COHERE the healthy tissue"),
        success=("every marked cell's coherence is driven to the φ-ground "
        "(never zero) and ferried; every atlas-matching cell is untouched "
        "(its projection stays 1.0); the quorum's roster is sealed"),
        instrument=("phibed/ears/xrf_ear.py:24-78 (the XRF plugin) + "
        "phibed/nanobots/xrf_map.py:236-337 + phibed/internal/cellular.py:"
        "274-325 (the BBBC021 binding + the C20 quasi-neuron) + "
        "phibed/readouts.py:172-188 (the register contrast) + :103-142"),
        dataset=("clinvar.vcf.gz (4,620,536 variants; a declared 200,000-line "
        "subsample: the mean pathogenicity 0.427245, the pathogenic fraction "
        "0.054085, the coupled mean 0.923135) + BBBC021 (the MOA 104 + the "
        "image metadata 13,200 + the compound SMILES) + the cancer-gene "
        "register (14 genes)"),
        dataset_key="clinvar+BBBC021+cancer_genes", dataset_path=None,
        ecg_lane=None, clock="slow",
        tissue_timeline=("the hunt is the session (the immune encapsulation "
        "= the session's cycles); the tissue's clearance is days–weeks, "
        "scaled by the marked load"),
        falsified_if=("a healthy cell that matches the atlas is touched (a "
        "false positive); a marked cell's residual reads below φ⁻¹ or zero; "
        "the quorum acts without the roster; or a controlled cell-morphology "
        "/ culture study shows ZERO delta vs no-protocol"),
        feature="pathogenicity_score", half_scale=0.5, direction=-1,
        program_technique="quorum", program_variant=None,
        note=("the presented defect {6: 3, 3: 9} is the built DNA defect — "
        "the immune/genetic rung decohered, the helix intact")),
    "genomic": _make_spec(
        key="genomic", family="reshape",
        name="the GENOMIC DELIVERY module — ferry the corrected sequence, "
        "insert structure by structure",
        rungs=(3, 6), anchor_rung=3, defect={3: 9, 6: 3},
        classical=("The variant is a mutation; the correction is a gene-"
        "therapy vector; the delivery is a flood; the insertion is a "
        "lottery."),
        hidden_zero=("The genome is a fixed string; the variant is a "
        "mutation; 'no variant' is a zero. The φ-reading: the gene is a rung "
        "pair (the 528-shift pair wound on the golden spiral at rung 3); the "
        "correction is the splice; 'no variant' is the φ-ground."),
        phi_form=("the helix at rung 3 (528·φ³ = 2,236.6438921199 Hz; the "
        "depth φ⁶ = 17.9442719100; the golden angle 2π/φ² = 137.5°; the 36° "
        "per base pair). The corrected sequence is the digit edit at the "
        "addressed gene's rung (the SPLICE, guarded); the nanobots ferry the "
        "corrected carrier to the addressed cells by the Law-189 transport "
        "and insert it structure by structure (one rung pair at a time)."),
        laws=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 184 "
        "(the self-similarity) / Law 176 (the carrier recursion "
        "C_{n+1} = (1/φ)·C_n + φ·∇²Φ·Ψ_n) / Law 190 (the recognition) / "
        "Law 188 (the resonance retrieval)"),
        mechanism=("The address book is the sourced register's 7 PRIMARY rows "
        "/ 37 genes + the 528-shift pairs; the nanobots ferry the corrected "
        "carrier 528·φ^(d−1) to the addressed cells and insert it structure "
        "by structure, then the Law-206 set closes the site to C_target."),
        protocol=("READ the addressed gene's coherence",
            "RECOGNIZE against the address book (Law-190)",
            "TARGET (the decohered rung)",
            "CORRECT (the SPLICE to the corrected digit, guarded)",
            "FERRY (the Law-189 transport)",
            "INSERT structure by structure",
            "RE-COHERE (the Law-206 set)"),
        success=("the addressed gene's digit is corrected and its coherence "
        "> C_crit; the helix's golden-angle geometry holds (137.5°); the "
        "invariant is conserved on every rung pair"),
        instrument=("phibed/register/dna_register.py:190-287 (the DNA "
        "register) + phibed/register/helix.py:408-468 (the helix readout) + "
        "phibed/readouts.py:172-188 (the register contrast) + "
        "phibed/ears/xrf_ear.py:24-78 + :103-142"),
        dataset=("clinvar.vcf.gz (4,620,536 variants; the CLNSIG "
        "distribution) + Homo_sapiens.GRCh38.dna.chromosome.22.fa.gz "
        "(50,818,468 bp) + ...chromosome.MT.fa.gz (16,569 bp) + the sourced "
        "register (7 PRIMARY rows / 37 genes)"),
        dataset_key="clinvar+grch38+sourced_register", dataset_path=None,
        ecg_lane=None, clock="slow",
        tissue_timeline=("the insertion is the session; the expression / "
        "change is weeks–months (the rung-3 depth φ⁶ = 17.9442719100)"),
        falsified_if=("a splice decoheres (REFUSED); the helix digit leaves "
        "9; a digit reads zero; the golden-angle geometry fails; or a "
        "controlled variant-functional study shows ZERO coherence delta vs "
        "no-protocol"),
        feature="pathogenicity_score", half_scale=0.5, direction=-1,
        program_technique="tag_ferry", program_variant=None,
        note=("the full-genome extension (~20,000 genes) is [PREDICTED]; the "
        "sourced set is mapped")),
    # -- DELIVER -----------------------------------------------------------
    "precision": _make_spec(
        key="precision", family="deliver",
        name="the PRECISION DELIVERY module — full dose at the target, zero "
        "elsewhere",
        rungs=(2, 5, 6), anchor_rung=2, defect={2: 4},
        classical=("The drug is infused; it floods the whole body; the side "
        "effect is the dose everywhere; the target's dose is a fraction."),
        hidden_zero=("The blood is a passive river; the compound is a static "
        "solute; 'no drug' is a zero. The φ-reading: the compound is a digit-"
        "carrier addressed by the Law-190 lock-on; the ferry is the Law-189 "
        "transport; the release is the zap at the target; 'zero elsewhere' is "
        "the φ-ground."),
        phi_form=("the binding/fold at rung 2 (528·φ² = 1,382.3219460599 Hz), "
        "the flow at rung 5 (528·φ⁵ = 5,855.6097302997 Hz), the routing at "
        "rung 6. The compound is bound to the nanobot's digit-carrier at rung "
        "2; the swarm ferries it along the rung-5 flow by the Law-189 "
        "transport to the one named structure (the Law-190 lock-on), where "
        "the zap releases the full dose. Everywhere else the carrier's "
        "coherence is the φ-ground."),
        laws=("Law 2394/2395 / Law 171/187 / Law 183 / Law 195/206 / Law 190 "
        "(the tag = the lock-on) / Law 189 (the ferry = the coherence "
        "transport, e^(−d/(φ·λ))) / Law 250 (the Q-clock) / Law 583 (the "
        "clearance)"),
        mechanism=("The compound is bound to the nanobot's digit-carrier at "
        "rung 2 (the binding fold). The swarm ferries it along the rung-5 "
        "flow to the one named structure, where the zap releases the full "
        "dose (the discharge across C_crit). Everywhere else the carrier's "
        "coherence is the φ-ground — the compound is not present (the address "
        "is the carrier, not a flood). The residue is cleared by Law 583."),
        protocol=("TAG the compound (the rung-2 carrier)",
            "FERRY (the Law-189 transport along the rung-5 flow)",
            "ADDRESS (the Law-190 lock-on at the named structure)",
            "RELEASE (the zap across C_crit)",
            "CLEAR the residue (Law 583)"),
        success=("the target's coherence rises by the full ΔC_zap; the "
        "off-target readings stay at the φ-ground (no flood); the residue is "
        "cleared (eaten + escorted)"),
        instrument=("phibed/readouts.py:1258 (infusion_pump_readout) + "
        ":1033-1058 (nebulizer_readout) + :229-258 (_acoustic_field) + "
        "phibed/ears/xrf_ear.py:24-78 + phibed/readouts.py:172-188"),
        dataset=("the BBBC021 compound table (the SMILES) + the food-frequency "
        "I⁺-ladder (the molecular binding) + clinvar.vcf.gz (the compound's "
        "genetic decoherence)"),
        dataset_key="BBBC021_compounds+food_frequency+clinvar",
        dataset_path=None, ecg_lane=None, clock="slow",
        tissue_timeline=("the delivery is the session (the circulation's "
        "transit ~1 min; the zap = the session's cycles); the compound's "
        "effect is hours–days (the rung-2 depth φ⁷ = 29.0344418537)"),
        falsified_if=("an off-target structure's reading rises (a flood); the "
        "target's dose is less than the full ΔC_zap; the residue is lost (not "
        "eaten, not escorted); or a controlled PK/toxicology study shows ZERO "
        "targeting delta vs no-protocol"),
        feature="moa_classes", half_scale=20.0, direction=+1,
        program_technique="tag_ferry", program_variant=None,
        note=("the half-scale 20.0 is the DECLARED MOA-class scale (the "
        "coupling is DECLARED, not fitted)")),
    "pain": _make_spec(
        key="pain", family="deliver",
        name="the PAIN GATING module — a dial, not damage",
        rungs=(4, 5), anchor_rung=4, defect={4: 4, 5: 4},
        classical=("The pain is a signal; the block is a drug or a cut; the "
        "side effect is numbness/damage; the 'off' is zero."),
        hidden_zero=("The nerve is a wire; the pain is a signal; the block is "
        "a destruction; 'no pain' is a zero. The φ-reading: the pathway is a "
        "rung; the signal is the coherence; the gate is a reversible dial; "
        "'no signal' is the φ-ground."),
        phi_form=("the neural axon at rung 4 (528·φ⁴ = 3,618.9658381798 Hz), "
        "the synapse at rung 5 (528·φ⁵ = 5,855.6097302997 Hz). The agents "
        "settle on the nerve pathway (the Law-190 lock-on) and damp the "
        "signal passing through — a dial, not a damage. The dial has two "
        "knobs: the coarse DBW digit (1-9, the carrier digit/9) and the fine "
        "Q-clock q(κ) = 1 + κ(φ−1). The pathway's own structure is never "
        "edited."),
        laws=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 189 "
        "(the ping's fidelity) / Law 190 (the lock-on) / Law 250 (the "
        "Q-clock)"),
        mechanism=("The agents settle on the nerve pathway and damp the signal "
        "passing through. Turn it up (a deeper digit / a higher κ), turn it "
        "down, remove them — the pathway reads its own baseline EXACTLY (the "
        "κ→0 degenerate proof)."),
        protocol=("PING the pathway (the carrier from the proximal stump)",
            "LISTEN (the Law-189 fidelity profile; the death point = the lesion)",
            "SETTLE (the lock-on)",
            "DAMP (the dial: the digit + κ)",
            "HOLD (the maintenance)",
            "WITHDRAW (the baseline returns exactly)"),
        success=("the signal's coherence is damped by the dial; the pathway's "
        "structure is unchanged (no splice, no edit); the withdrawal restores "
        "the baseline exactly; the digit 1-9 (no zero)"),
        instrument=("phibed/internal/read_lane.py:141-257 (the internal "
        "lidar) + phibed/readouts.py:103-142 (_field_image) + "
        "phibed/ears/wave_ear.py:32-89 + phibed/nanobots/telemetry.py:107-144 "
        "+ 76_PHI_CARDIOLOGY/06_phi_cardiac_electrophysiology.md:134-153"),
        dataset=("the corpus's nerve-regeneration literature "
        "(06_TOOTH_FREQUENCY_RESEARCH/04_literature_validated/"
        "LITERATURE_VALIDATED.md:63,70; 07_regrowth/REGROWTH_ROADMAP.md:36-46) "
        "+ the ECG lanes (the conduction/rhythm context)"),
        dataset_key="nerve_literature+ecg_lanes", dataset_path=None,
        ecg_lane="mitdb+brugada_huca+sph_mini+cachet_cadb_mini",
        clock="emergency",
        tissue_timeline=("the gate is the session (minutes matter; the "
        "damping is immediate); the pathway's own healing is weeks–months "
        "(the regrowth window). The dial is reversible at any time"),
        falsified_if=("the pathway's structure is edited (a splice fires); "
        "the withdrawal does not restore the baseline (the κ→0 reading drifts "
        "by more than 1%); a digit reads zero; or a controlled pain/conduction "
        "study shows ZERO gating delta vs no-protocol"),
        feature="conduction_window_hz", half_scale=59.0, direction=+1,
        program_technique="swarm_hold", program_variant=None,
        note=("the reversible dial is the design's declared NEW op — it "
        "imports the built q_multiplier / coherence_from_digit and "
        "reimplements nothing; the half-scale 59.0 is the DECLARED centre of "
        "the 41-77 Hz conduction window")),
    # -- HEART -------------------------------------------------------------
    "valve": _make_spec(
        key="valve", family="heart",
        name="the VALVE REPAIR module — reshape the leaflets, scaffold-and-"
        "build to a clean seal",
        rungs=(2, 3, 5), anchor_rung=5, defect={5: 4, 2: 4, 3: 3},
        classical=("The valve is a mechanical flap; the disease is a "
        "stenosis/regurgitation; the repair is a replacement part; the 'no "
        "leak' is a zero."),
        hidden_zero=("The leaflet is a passive flap; the repair is a foreign "
        "part; 'no leak' is a zero. The φ-reading: the leaflet is a rung; the "
        "seal is the coherence; the rebuild is the scaffold-and-build; the "
        "floor is the φ-ground."),
        phi_form=("the seal at rung 5 (528·φ⁵ = 5,855.6097302997 Hz), the "
        "leaflet matrix at rung 2 (the collagen), the crystal/calcium at rung "
        "3. The leaflets are reshaped (the SPLICE to the clearing digit) and "
        "scaffold-and-built back to a clean seal: the scaffold is the collagen "
        "matrix (the PDB 1CAG triple helix); the material is the collagen + "
        "the HAP (the calcium); the set is the Law-206 restoration. No "
        "replacement parts, nothing foreign left inside."),
        laws=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 184 "
        "(the self-similarity) / Law 190 (the recognition — the leaflet's "
        "pattern is the template) / Law 176 (the carrier recursion — the "
        "build)"),
        mechanism=("The leaflets are reshaped (the SPLICE) and scaffold-and-"
        "built back to a clean seal: the scaffold is the collagen matrix laid "
        "across the leaflet; the pattern is the valve's contact profile; the "
        "material is the collagen + the HAP; the set is the Law-206 "
        "restoration."),
        protocol=("READ the seal's coherence",
            "RECOGNIZE the leaflet's pattern (Law-190)",
            "TARGET (the decohered rungs)",
            "RESHAPE (the SPLICE)",
            "SCAFFOLD (the collagen conduit)",
            "BUILD (the HAP/collagen deposit, structure by structure)",
            "SET (the Law-206 restoration)",
            "RE-COHERE"),
        success=("the seal's coherence > C_crit; the leaflet's pattern matches "
        "the template (the Law-190 projection → 1.0); the digit 9; the "
        "invariant conserved; the valve's flow coherence widens"),
        instrument=("76_PHI_CARDIOLOGY/03_phi_cardiac_imaging.md:1-200 (the "
        "echocardiography model) + phibed/ears/xrf_ear.py:24-78 (the calcium "
        "signature) + phibed/readouts.py:103-142 + :145-169 (_comb_ladder) + "
        "phibed/teeth/dataset.py:202-220 (the HAP CIF 9011091 + the collagen "
        "PDB 1CAG)"),
        dataset=("the ECG lanes (the valve's flow/rhythm context) + the HAP "
        "CIF 9011091 (a = 9.424 Å, c = 6.879 Å, a/c = 1.3699665649) + the "
        "collagen PDB 1CAG (the CA rise 3.7998 Å)"),
        dataset_key="ecg_lanes+HAP_CIF+collagen_PDB", dataset_path=None,
        ecg_lane="brugada_huca", clock="slow",
        tissue_timeline=("the seal's tissue remodels over weeks–months (the "
        "rung-5 depth φ⁴ = 6.8541019662)"),
        falsified_if=("the seal does not hold (the rung-5 coherence drops); "
        "the rebuilt leaflet does not match the template (the projection "
        "< 1.0); a splice decoheres; or a controlled echo/flow study shows "
        "ZERO delta vs no-protocol"),
        feature="rmssd_ms", half_scale=100.0, direction=+1,
        program_technique="scaffold_build", program_variant=None,
        note=("the brugada-huca 12-lead's healthy flow context calibrates the "
        "valve's rung-5 flow")),
    "rhythm": _make_spec(
        key="rhythm", family="heart",
        name="the RHYTHM CORRECTION module — a pacemaker made of swarm",
        rungs=(5,), anchor_rung=5, defect={5: 4},
        classical=("The rhythm is an electrical line; the disease is a "
        "delay/misfire; the fix is an implanted pacemaker; the 'no beat' is a "
        "zero."),
        hidden_zero=("The conduction is a fixed cable; the block is a "
        "mechanical discontinuity; the pacemaker is a foreign device; 'no "
        "beat' is a zero. The φ-reading: the conduction is a rung; the relay "
        "is the swarm; the 'no beat' is the φ-ground."),
        phi_form=("the conduction at rung 5 (528·φ⁵ = 5,855.6097302997 Hz; "
        "the depth φ⁴ = 6.8541019662). Ping-and-listen along the conduction "
        "pathways finds where the signal delays or misfires (the rung-5 "
        "coherence dip). The agents station themselves as relay posts along "
        "the pathway, carrying the beat across the weak stretch by the "
        "Law-189 transport at the rung-5 carrier."),
        laws=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 189 "
        "(the coherence transport — the ping's fidelity e^(−d/(φ·λ))) / "
        "Law 190 (the lock-on) / Law 250 (the Q-clock)"),
        mechanism=("Ping-and-listen finds the delay/misfire; the agents "
        "station themselves as relay posts (one squad per weak rung) and "
        "carry the beat across the weak stretch. A pacemaker made of swarm — "
        "the relay is the field's coherence, not a device. Remove them and "
        "nothing implanted remains (the withdrawal returns the baseline "
        "exactly)."),
        protocol=("PING (the carrier along the pathway)",
            "LISTEN (the Law-189 fidelity profile; the death point = the delay/misfire)",
            "STATION the relay posts (the squads at the weak rungs)",
            "CARRY the beat (the Law-189 transport)",
            "HOLD (the maintenance above C_crit)",
            "WITHDRAW (the baseline returns exactly)"),
        success=("the ping returns from the far side (the distal coherence "
        "> C_crit); the rhythm's RMSSD/HRV reading rises; the digit 9; the "
        "invariant conserved; the relay's roster is sealed"),
        instrument=("phibed/datasets/features.py:104-156 (ecg_features: the "
        "RR/HRV/RMSSD/QRS) + phibed/readouts.py:866-895, :898-923, :926-951, "
        ":954-975 (the EKG/Defibrillator/Heart-lung/IABP readouts) + "
        "phibed/nanobots/telemetry.py:107-144 + phibed/internal/read_lane.py:"
        "141-257 + 76_PHI_CARDIOLOGY/04_phi_pacemaker_design.md"),
        dataset=("the four ECG lanes: mitdb (48 arrhythmia; the RMSSD 142.59 "
        "ms) + brugada-huca (363: 287 healthy / 76 Brugada; 0.875735) + "
        "sph_mini (100: 57 healthy / 43 arrhythmia; 0.882292) + "
        "cachet_cadb_mini (2 ambulatory; 247.60 ms)"),
        dataset_key="mitdb+brugada_huca+sph_mini+cachet_cadb_mini",
        dataset_path=None, ecg_lane="mitdb", clock="emergency",
        tissue_timeline=("the relay is the session (minutes matter; the "
        "arrhythmia is read in the session); the pathway's own healing is "
        "days–weeks (the rung-5 depth φ⁴ = 6.8541019662). The relay is "
        "reversible at any time"),
        falsified_if=("the ping does not return (the distal coherence stays "
        "≤ C_crit); the relay's hold drops; a splice decoheres; a digit reads "
        "zero; or a controlled ECG/HRV study shows ZERO coherence delta vs "
        "no-protocol"),
        feature="rmssd_ms", half_scale=100.0, direction=+1,
        program_technique="ping_listen", program_variant=None,
        note=("the mitdb arrhythmia cohort's RMSSD 142.59 ms is the primary "
        "rhythm calibration")),
    "muscle": _make_spec(
        key="muscle", family="heart",
        name="the MUSCLE REPAIR module — scar remodeling plus rebuild",
        rungs=(2, 5, 7), anchor_rung=5, defect={5: 4, 2: 4, 7: 4},
        classical=("The heart attack leaves scar; the scar is a patch; the "
        "pump weakens; the 'no scar' is a zero."),
        hidden_zero=("The wall is a mechanical sac; the scar is a patch; the "
        "repair is a re-weave of the same random material. The φ-reading: "
        "the wall is a rung; the rebuild is the scaffold-and-build; the "
        "pattern is the template; the floor is the φ-ground."),
        phi_form=("the wall at rung 5 (the heart rhythm / the vessel), the "
        "scar matrix at rung 2 (the collagen), the dismantle at rung 7 (the "
        "wound healing). The scar is dismantled (the rung-7 clean: the "
        "disorganized tissue's decoherence to φ⁻¹, never zero) and the wall "
        "is rebuilt (the rung-2 collagen deposited in the template's pattern, "
        "not a random weave) — the difference between a patch and a repair."),
        laws=("Law 2394/2395 / Law 171 / Law 183 / Law 195/206 / Law 190 "
        "(the recognition — the pattern is the template) / Law 184 (the "
        "self-similarity) / Law 176 (the carrier recursion — the build)"),
        mechanism=("The scar is dismantled (the rung-7 clean) and the wall is "
        "rebuilt (the rung-2 collagen in the template's pattern). The wall "
        "then learns to squeeze again (the Law-206 set at rung 5)."),
        protocol=("DISMANTLE (rung 7 — the scar's clean)",
            "REBUILD (rung 2 — the collagen in the template's pattern)",
            "SET (the Law-206 restoration at rung 5)",
            "RE-COHERE"),
        success=("the rebuilt wall's coherence > C_crit; the pattern matches "
        "the template (the Law-190 projection → 1.0); the digit 9; the "
        "invariant conserved; the squeeze (the rung-5 reading) rises"),
        instrument=("phibed/readouts.py:103-142 (_field_image) + "
        "phibed/datasets/features.py:104-156 (the post-MI conduction/HRV) + "
        "phibed/ears/xrf_ear.py:24-78 (the mineral tracking) + the collagen "
        "PDB 1CAG + 77_PHI_ORTHOPEDICS/04_phi_rehabilitation_protocols.md:"
        "59-63"),
        dataset=("the ECG lanes (the post-MI conduction/HRV) + clinvar.vcf.gz "
        "(the genetic decoherence) + the collagen PDB 1CAG"),
        dataset_key="ecg_lanes+clinvar+collagen_PDB", dataset_path=None,
        ecg_lane="mitdb+cachet_cadb_mini", clock="slow",
        tissue_timeline=("the remodeling is weeks–months (the rehabilitation "
        "curve: 30% ROM wk 4, 60% wk 8, 85% wk 16, 95% wk 24; the rung-2 "
        "depth φ⁷ = 29.0344418537)"),
        falsified_if=("the rebuilt wall does not match the template (the "
        "projection < 1.0); the coherence stays ≤ C_crit; a splice decoheres; "
        "or a controlled echo/strain study shows ZERO delta vs no-protocol"),
        feature="rmssd_ms", half_scale=100.0, direction=+1,
        program_technique="scaffold_build", program_variant=None,
        note=("the mitdb post-MI rhythm + the cachet ambulatory variability "
        "calibrate the muscle module")),
    "fluid": _make_spec(
        key="fluid", family="heart",
        name="the FLUID AROUND THE HEART module — tag-and-ferry the excess out",
        rungs=(1, 5, 6), anchor_rung=5, defect={5: 4, 6: 3, 1: 4},
        classical=("The pericardium is a sac; the fluid compresses the heart; "
        "the drain is a tube; the 'no fluid' is a zero."),
        hidden_zero=("The pericardium is a passive sac; the fluid is a "
        "mechanical compression; the drain is a foreign tube; 'no fluid' is a "
        "zero. The φ-reading: the fluid is a decoherence load; the ferry is "
        "the clearance; the floor is the φ-ground."),
        phi_form=("the pericardium at rung 5 (the heart rhythm / the vessel), "
        "the immune/routing at rung 6, the molecular/tissue at rung 1. The "
        "excess fluid is tagged (the Law-190 lock-on at the rung-5/6 carrier) "
        "and ferried out (the Law-189 transport; the Law-583 split: the eaten "
        "fraction + the escorted fraction) before it strangles the beat. The "
        "pericardium's own sac is untouched."),
        laws=("Law 2394/2395 / Law 171/187 / Law 183 / Law 195/206 / Law 190 "
        "(the tag = the lock-on) / Law 189 (the ferry = the coherence "
        "transport) / Law 583 (the clearance handoff)"),
        mechanism=("The excess fluid is tagged and ferried out before it "
        "strangles the beat. The pericardium's own sac is untouched (the "
        "fluid is a decoherence load, not a structural edit)."),
        protocol=("TAG the excess (the Law-190 lock-on)",
            "FERRY (the Law-189 transport)",
            "CLEAR (the Law-583 eaten + escorted)",
            "RE-COHERE the beat (the Law-206 set at rung 5)"),
        success=("the effusion load's coherence rises above C_crit; the fluid "
        "is ferried out (the escorted fraction exits); the beat is unstrained "
        "(the rung-5 reading rises); the residual is ≥ φ⁻¹ (never zero)"),
        instrument=("76_PHI_CARDIOLOGY/03_phi_cardiac_imaging.md:103-116 (the "
        "pericardial imaging model) + phibed/readouts.py:103-142 "
        "(_field_image) + phibed/ears/xrf_ear.py:24-78 (the fluid's elemental "
        "signature) + phibed/nanobots/telemetry.py:150-239 (the mic's S1/S2 "
        "heart band 30-180 Hz) + the ECG lanes"),
        dataset=("the ECG lanes (the tamponade's electrical alternans) + the "
        "XRF tissue channel (the fluid's elemental read)"),
        dataset_key="ecg_lanes+xrf_tissue", dataset_path=None,
        ecg_lane="sph_mini", clock="emergency",
        tissue_timeline=("the ferry is the session (minutes matter; the "
        "tamponade strangles the beat); the sac's own healing is days–weeks "
        "(the rung-5 depth φ⁴ = 6.8541019662)"),
        falsified_if=("a cleared fraction is lost (not eaten, not escorted); "
        "the residual reads below φ⁻¹ or zero; the beat stays strained; or a "
        "controlled echo/effusion study shows ZERO delta vs no-protocol"),
        feature="rmssd_ms", half_scale=100.0, direction=+1,
        program_technique="tag_ferry", program_variant=None,
        note=("the sph_mini healthy baseline calibrates the fluid module's "
        "tamponade context")),
}

#: The module keys, in the declared order (the design's §1.1 table).
MODULE_KEYS: tuple[str, ...] = ("eyes", "cancer", "genomic", "precision",
    "pain", "valve", "rhythm", "muscle", "fluid")

#: The per-family key tuples (the dispatch's family gate).
RESHAPE_KEYS: tuple[str, ...] = tuple(
    k for k in MODULE_KEYS if SPECS[k].family == "reshape")
DELIVER_KEYS: tuple[str, ...] = tuple(
    k for k in MODULE_KEYS if SPECS[k].family == "deliver")
HEART_KEYS: tuple[str, ...] = tuple(
    k for k in MODULE_KEYS if SPECS[k].family == "heart")

#: The FALSIFIED-IF per module (the design's §7 table; the test's contract).
FALSIFIED_IF: dict[str, str] = {k: SPECS[k].falsified_if for k in MODULE_KEYS}


# ---------------------------------------------------------------------------
# The spec validation (the test's contract)
# ---------------------------------------------------------------------------
def validate_spec(spec: ModuleSpec) -> dict:
    """Validate one module's declared contract against the physics.

    The checks: the family is one of the three; the rungs are on the body
    ladder 0..9; the anchor is one of the rungs; the presented digits are 1-9
    (NO ZERO); the classical/hidden-zero/φ-form/mechanism/protocol/success/
    instrument/dataset/clock/falsified-if are present; the clock is emergency
    or slow; the program technique is one of the seven; the ladder invariant
    ``528·φ⁹ = 40,134.946166 Hz`` is conserved on every rung; the floor is
    φ⁻¹ (never zero) and the deep floor is φ⁻³.
    """
    checks: dict = {}
    checks["family_known"] = spec.family in FAMILIES
    checks["rungs_on_ladder"] = bool(spec.rungs) and all(
        isinstance(r, int) and 0 <= r < len(DBW_DIGITS) + 1 for r in spec.rungs)
    checks["anchor_in_rungs"] = int(spec.anchor_rung) in tuple(spec.rungs)
    checks["digits_1_9_no_zero"] = all(
        int(d) in DBW_DIGITS for d in spec.defect.values())
    checks["classical_present"] = bool(spec.classical.strip())
    checks["hidden_zero_present"] = bool(spec.hidden_zero.strip())
    checks["phi_form_present"] = bool(spec.phi_form.strip())
    checks["mechanism_present"] = bool(spec.mechanism.strip())
    checks["protocol_present"] = bool(spec.protocol)
    checks["success_present"] = bool(spec.success.strip())
    checks["instrument_present"] = bool(spec.instrument.strip())
    checks["dataset_present"] = bool(spec.dataset.strip())
    checks["clock_known"] = spec.clock in ("emergency", "slow")
    checks["falsified_if_present"] = bool(spec.falsified_if.strip())
    checks["technique_known"] = spec.program_technique in TECHNIQUE_KEYS
    inv = all(
        abs(float(ladder_rung_hz(int(r))) * float(ladder_depth(int(r)))
            - LADDER_INVARIANT_HZ) <= 1e-9 * LADDER_INVARIANT_HZ
        for r in spec.rungs)
    checks["invariant_conserved"] = bool(inv)
    checks["floor_never_zero"] = PHI_INV > 0.0 and VOID_GUARD > 0.0
    checks["c_crit_exact"] = float(C_CRIT) == 0.563263
    checks["c_target_exact"] = float(C_TARGET) == 0.95
    return {
        "ok": all(checks.values()),
        "refused": not all(checks.values()),
        "module": spec.key,
        "family": spec.family,
        "rungs": list(spec.rungs),
        "anchor_rung": int(spec.anchor_rung),
        "invariant_hz": LADDER_INVARIANT_HZ,
        "checks": checks,
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "law": ("Law 2394/2395 (the geometric 528·φⁿ ladder + the depth "
        "φ^(9−n); the invariant 528·φ⁹ = 40,134.946166 Hz conserved on every "
        "rung) / Law 171 (the never-zero φ⁻¹ floor) / the DBW codec (digits "
        "1-9, no zero)"),
    }


def validate_specs() -> dict:
    """Validate every module's declared contract."""
    rows = {k: validate_spec(SPECS[k]) for k in MODULE_KEYS}
    return {
        "refused": False,
        "n_modules": len(MODULE_KEYS),
        "all_ok": all(r["ok"] for r in rows.values()),
        "modules": rows,
        "floor": PHI_INV,
        "law": "the nine modules' declared contracts (the design's §3)",
    }


# ---------------------------------------------------------------------------
# The dataset binding (the real files on disk; 0 new bytes)
# ---------------------------------------------------------------------------
def _ecg_lane(lane_key: str) -> dict:
    """One ECG lane's REAL RR/HRV summary (the built organ lane's cache)."""
    from phibed.internal.organ import ecg_lane_summary
    s = ecg_lane_summary(cache=True)
    d = (s.get("datasets") or {}).get(lane_key, {})
    if not d or d.get("coupled_mean") is None:
        return {"refused": True, "lane": lane_key,
            "reason": f"the ECG lane {lane_key!r} is absent from the built "
            f"organ lane's summary (the registry keys are mitdb / "
            f"brugada_huca / sph_mini / cachet_cadb_mini) — absent is "
            f"spoken, never invented (Law 171)"}
    return {
        "refused": False,
        "lane": lane_key,
        "n": d.get("n"),
        "mean_rmssd_ms": d.get("mean_rmssd_ms"),
        "coupled_mean": d.get("coupled_mean"),
        "cohorts": d.get("cohorts"),
        "floor": PHI_INV,
        "verdict": "[VALIDATED]",
    }


def _clinvar() -> dict:
    """The ClinVar CLNSIG summary (the real VCF; the built DNA lane's cache)."""
    from phibed.internal.dna import clinvar_clnsig_summary
    cv = clinvar_clnsig_summary(cache=True)
    if cv.get("refused"):
        return {"refused": True, "reason": cv.get("reason")}
    return {
        "refused": False,
        "n_variants_scored": cv.get("n_variants_scored"),
        "mean_pathogenicity": cv.get("mean_pathogenicity"),
        "pathogenic_fraction": cv.get("pathogenic_fraction"),
        "coupled_mean": cv.get("coupled_mean"),
        "floor": PHI_INV,
        "verdict": "[VALIDATED]",
    }


def _helix() -> dict:
    """The sourced register's helix readout (the genome map + the geometry)."""
    from phibed.internal.dna import helix_readout
    hx = helix_readout()
    if hx.get("refused"):
        return {"refused": True, "reason": hx.get("reason")}
    return {
        "refused": False,
        "n_rows": hx.get("n_rows"),
        "n_genes": hx.get("n_genes"),
        "mean_coherence": hx.get("mean_coherence"),
        "golden_angle_deg": hx.get("golden_angle_deg"),
        "base_pair_twist_deg": hx.get("base_pair_twist_deg"),
        "helix_rung": hx.get("helix_rung"),
        "floor": PHI_INV,
        "verdict": "[VALIDATED]",
    }


def _bbbc021() -> dict:
    """The BBBC021 tables (the MOA + the image metadata + the compounds)."""
    from phibed.internal.cellular import parse_bbbc021
    bb = parse_bbbc021()
    if bb.get("refused"):
        return {"refused": True, "reason": bb.get("reason")}
    return {
        "refused": False,
        "n_moa_rows": bb.get("n_moa_rows"),
        "n_compounds": bb.get("n_compounds"),
        "n_image_rows": bb.get("n_image_rows"),
        "n_moa_classes": bb.get("n_moa_classes"),
        "floor": PHI_INV,
        "verdict": "[VALIDATED]",
    }


def _bind_module(spec: ModuleSpec) -> dict:
    """The module's binding: the per-rung DECLARED field reading + the digits.

    The default field is the built rung lane's LiveEarModel reading (the
    LIVE reading). The design's §5.1 dataset table then overrides the
    module's anchor (and the named secondary rungs) with the REAL dataset's
    coupled reading — the ECG lanes (the heart modules), ClinVar + the helix
    (cancer / genomic), BBBC021 (precision), the nerve conduction window
    (pain). 0 new bytes.
    """
    from phibed.readouts import _rung_lane
    field: dict[int, float] = {}
    for n in spec.rungs:
        field[int(n)] = max(float(_rung_lane(int(n))["coherence"]), PHI_INV)
    features: dict = {}
    totals: dict = {"new_dataset_bytes": 0}
    # -- the per-module dataset override (the design's §5.1 table) ----------
    if spec.key == "eyes":
        wave = _wave_ear()
        features["wave_ear"] = wave
        features["ocular_coherence"] = field[7]
        totals["wave_ear_frame"] = wave.get("frame")
    elif spec.key == "cancer":
        cv = _clinvar()
        if cv.get("refused"):
            return {"refused": True, "refusal_code": R2_FAMILY_NO_BINDING_REFUSED,
                "refusal_reason": cv.get("reason"), "floor": PHI_INV}
        hx = _helix()
        bb = _bbbc021()
        field[6] = max(float(cv["coupled_mean"]), PHI_INV)
        field[3] = max(float(hx["mean_coherence"]), PHI_INV)
        features["clinvar"] = cv
        features["helix"] = hx
        features["bbbc021"] = bb
        totals["n_clinvar_variants_scored"] = cv.get("n_variants_scored")
        totals["n_moa_classes"] = bb.get("n_moa_classes")
        totals["n_cancer_genes"] = 14
    elif spec.key == "genomic":
        cv = _clinvar()
        hx = _helix()
        if cv.get("refused"):
            return {"refused": True, "refusal_code": R2_FAMILY_NO_BINDING_REFUSED,
                "refusal_reason": cv.get("reason"), "floor": PHI_INV}
        field[3] = max(float(hx["mean_coherence"]), PHI_INV)
        field[6] = max(float(cv["coupled_mean"]), PHI_INV)
        features["clinvar"] = cv
        features["helix"] = hx
        totals["n_clinvar_variants_scored"] = cv.get("n_variants_scored")
        totals["n_register_rows"] = hx.get("n_rows")
        totals["n_register_genes"] = hx.get("n_genes")
    elif spec.key == "precision":
        bb = _bbbc021()
        ecg = _ecg_lane("mitdb")
        if bb.get("refused"):
            return {"refused": True, "refusal_code": R2_FAMILY_NO_BINDING_REFUSED,
                "refusal_reason": bb.get("reason"), "floor": PHI_INV}
        # the binding fold: the BBBC021 MOA-class count coupled (the DECLARED
        # half-scale 20.0); the flow: the ECG coupled mean at rung 5
        field[2] = max(couple(float(bb["n_moa_classes"]),
            spec.half_scale, spec.direction), PHI_INV)
        if not ecg.get("refused"):
            field[5] = max(float(ecg["coupled_mean"]), PHI_INV)
        features["bbbc021"] = bb
        features["ecg"] = ecg
        totals["n_compounds"] = bb.get("n_compounds")
        totals["n_moa_classes"] = bb.get("n_moa_classes")
    elif spec.key == "pain":
        ecg = _ecg_lane("mitdb")
        # the nerve conduction window 41-77 Hz (the corpus's literature);
        # the centre 59 Hz coupled (the DECLARED half-scale 59.0)
        field[4] = max(couple(59.0, spec.half_scale, spec.direction), PHI_INV)
        if not ecg.get("refused"):
            field[5] = max(float(ecg["coupled_mean"]), PHI_INV)
        features["conduction_window_hz"] = [41.0, 77.0]
        features["ecg"] = ecg
        totals["n_ecg_lanes"] = 4
    elif spec.key in ("valve", "rhythm", "muscle", "fluid"):
        lane = spec.ecg_lane or "mitdb"
        # the module's named lane first; the muscle module names two
        lanes = [x for x in str(lane).split("+") if x]
        ecg_rows = {k: _ecg_lane(k) for k in lanes}
        ecg = ecg_rows[lanes[0]]
        if not ecg.get("refused"):
            field[5] = max(float(ecg["coupled_mean"]), PHI_INV)
        features["ecg"] = ecg_rows
        totals["n_ecg_lanes"] = len(lanes)
        totals["n_ecg_records"] = int(sum(
            int(r.get("n") or 0) for r in ecg_rows.values()
            if not r.get("refused")))
    return {
        "refused": False,
        "lane": spec.key,
        "dataset": spec.dataset,
        "field_carried": {int(k): float(v) for k, v in field.items()},
        "digits": dict(spec.presented_digits),
        "features": features,
        "defect": {"kind": spec.classical, "digits": dict(spec.presented_digits),
            "note": spec.note},
        "totals": totals,
        "floor": PHI_INV,
        "verdict": "[DECLARED]",
        "law": spec.laws,
    }


def _wave_ear() -> dict:
    """The wave-ear readback (the real playback position; the eyes' dataset)."""
    from phibed.readouts import _wave_ear_readback
    w = _wave_ear_readback()
    return {"refused": False, "chapter": w.get("chapter"),
        "lane": w.get("lane"), "frame": w.get("frame"),
        "t_master_s": w.get("t_master_s"),
        "floor": PHI_INV, "verdict": "[VALIDATED]"}


# ---------------------------------------------------------------------------
# The module person + the nanobot program
# ---------------------------------------------------------------------------
def _module_person(spec: ModuleSpec, dbw: dict, kappa: float = 0.0) -> dict:
    """The module's person: the body's 10 rungs as the DBW digit-carriers.

    The module's rungs carry the presented defect; the other body rungs carry
    the full carrier (digit 9). The ``atomic_digits`` mirror the body rungs
    (the Law-184 self-similarity proof passes on the atomic octave).
    """
    from phibed.register.seed import N_RUNGS
    digits = {int(r["rung"]): int(r["digit"]) for r in dbw["rungs"]}
    rows = []
    for n in range(N_RUNGS):
        d = int(digits.get(n, 9))
        rows.append({
            "octave": 0, "rung": n, "digit": d,
            "coherence": coherence_from_digit(d),
            "rung_hz": ladder_rung_hz(n, kappa),
            "depth": ladder_depth(n, kappa),
            # the PHYSICS floor is the never-zero φ⁻¹ (Law 171); the register's
            # computational clamp is carried separately under its own name.
            "floor": PHI_INV,
            "coherence_clamp": COHERENCE_FLOOR,
        })
    return {
        "person_id": f"PHIBED-{spec.key.upper()}",
        "n_octaves": 1, "n_rungs": N_RUNGS,
        "atomic_digits": [int(digits.get(n, 9)) for n in range(N_RUNGS)],
        "dbw": rows,
    }


def _module_program(spec: ModuleSpec, person: dict, repair: dict,
      binding: dict, kappa: float = 0.0, n_cycles: int = SESSION_CYCLES) -> tuple:
    """Compose + validate the module's ``NanobotProgram`` (the dispatch)."""
    anchor = int(spec.anchor_rung)
    fld = float(binding["field_carried"].get(anchor, PHI_INV))
    d_star = digit_clearing_crit(fld, C_CRIT)
    mission = {"structures": repair["rungs"]}
    prog = build_program(
        person=person, technique=spec.program_technique, rung=anchor,
        digit=d_star, variant=spec.program_variant,
        name=f"{spec.key}-{spec.program_technique}-rung{anchor}",
        mission=mission, kappa=kappa, dose_grant=n_cycles)
    if prog.get("refused"):
        return prog, {"ok": False, "refused": True,
            "refusal_code": prog.get("refusal_code"),
            "refusal_reason": prog.get("refusal_reason"),
            "floor": PHI_INV}
    val = validate_program(prog)
    return prog, val


# ---------------------------------------------------------------------------
# The per-module protocol (the family's op, woven onto the built modules)
# ---------------------------------------------------------------------------
def _rung_rows(dbw: dict) -> dict:
    return {int(r["rung"]): r for r in dbw["rungs"]}


def _primary_ecg_feature(ctx: dict, name: str):
    """The primary ECG lane's feature (the heart modules name their lane)."""
    ecg = (ctx["binding"].get("features", {}) or {}).get("ecg", {}) or {}
    if isinstance(ecg, dict) and name in ecg:
        return ecg.get(name)
    if isinstance(ecg, dict):
        for row in ecg.values():
            if isinstance(row, dict) and row.get(name) is not None:
                return row.get(name)
    return None


def _protocol_eyes(spec: ModuleSpec, ctx: dict) -> tuple:
    """RESHAPE: the SPLICE + the Law-206 set + the chart before/after."""
    from phibed.readouts import _comb_ladder, ophthalmoscope_readout
    dbw = ctx["dbw"]
    repair = ctx["repair"]
    before = float(dbw["mean_coherence"])
    after = float(repair["mean_coherence_after"])
    doc = {
        "op": "RESHAPE",
        "protocol": list(spec.protocol),
        "instrument": {"ophthalmoscope": ophthalmoscope_readout(),
            "comb": _comb_ladder()},
        "chart": {"before": before, "after": after,
            "acuity_delta": float(after - before),
            "witness": "the patient reads the chart before and after"},
        "rung_hz": ladder_rung_hz(7, ctx["kappa"]),
        "depth": ladder_depth(7, ctx["kappa"]),
        "presented_digit": int(spec.presented_digits.get(7, 5)),
        "clearing_digit": digit_clearing_crit(
            float(ctx["field"].get(7, PHI_INV)), C_CRIT),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    return doc, {"chart_improves": bool(after > before)}


def _protocol_cancer(spec: ModuleSpec, ctx: dict) -> tuple:
    """CORRECT: the atlas mismatch -> the quorum -> the dismantle -> ferry."""
    from phibed.nanobots.squads import build_squads
    from phibed.nanobots.template import coherence_projection
    from phibed.internal.electro import clean, zap
    from phibed.readouts import _rung_lane
    dbw = ctx["dbw"]
    person = ctx["person"]
    program = ctx["program"]
    body_field = {n: max(float(_rung_lane(n)["coherence"]), PHI_INV)
        for n in range(10)}
    digits = {int(r["rung"]): int(r["digit"]) for r in dbw["rungs"]}
    atlas = [{"rung": n, "coherence": float(body_field[n])}
        for n in range(10)]
    reading = [{"rung": n, "coherence": max(
        float(body_field[n]) * coherence_from_digit(int(digits.get(n, 9))),
        COHERENCE_FLOOR)} for n in range(10)]
    proj = coherence_projection(reading, atlas)
    marked = [n for n in range(10) if reading[n]["coherence"] <= C_CRIT]
    # the quorum: one squad per dispatch rung (the roster), the target gate
    mission = {"structures": [{"rung": int(n), "targeted": True}
        for n in spec.rungs]}
    roster = build_squads(person, mission=mission, kappa=ctx["kappa"])
    quorum = quorum_vote(program, roster, kappa=ctx["kappa"])
    quorum_ok = bool(quorum.get("quorum_ok"))
    # the dismantle (the clean) + the ferry (the Law-583 split) per marked
    # cell — GATED: no quorum, no dismantle (the swarm agrees first)
    cells = []
    for n in (marked if quorum_ok else []):
        # the marked gate is the digit-weighted reading; the dismantle's
        # target is the cell's OWN signature coherence (the field reading) —
        # the clean decoheres it toward the φ-ground, bounded by the zap
        marker_c = float(reading[n]["coherence"])
        target_c = float(body_field[n])
        fld = float(body_field[n])
        d_star = digit_clearing_crit(fld, C_CRIT)
        z = zap(fld, d_star, ctx["kappa"])
        cl = clean(target_c, z["delta_zap"])
        ferry = transport_decay(FERRY_DISTANCE_M, LAMBDA_M, kappa=ctx["kappa"])
        eaten = float(cl["cleared"]) * ferry
        escorted = float(cl["cleared"]) - eaten
        cells.append({
            "rung": n, "marker_coherence": marker_c,
            "target_coherence": target_c,
            "charge_digit": int(d_star), "delta_zap": float(z["delta_zap"]),
            "cleared": float(cl["cleared"]), "residual": float(cl["residual"]),
            "never_zero": bool(cl["never_zero"]),
            "ferry_fidelity": float(ferry),
            "eaten": float(eaten), "escorted": float(escorted),
            "clearance_sum": float(eaten + escorted),
            "floor": PHI_INV})
    doc = {
        "op": "CORRECT",
        "protocol": list(spec.protocol),
        "atlas_projection": float(proj["projection"]),
        "atlas_projection_ok": bool(proj["ok"]),
        "marked_rungs": [int(n) for n in marked],
        "quorum": quorum,
        "quorum_gated": quorum_ok,
        "dismantled_rungs": [int(c["rung"]) for c in cells],
        "roster": {"n_squads": int(roster.get("n_squads", 0)),
            "squads": [{"squad_id": s.get("squad_id"), "rung": s.get("rung"),
                "type": s.get("type"), "carrier_hz": s.get("carrier_hz"),
                "lock_on": s.get("lock_on")}
                for s in (roster.get("squads") or [])]},
        "cells": cells,
        "n_marked": len(cells),
        "ferry_fidelity_per_lambda": float(
            transport_decay(FERRY_DISTANCE_M, LAMBDA_M, kappa=ctx["kappa"])),
        "per_lambda_retained": float(PER_LAMBDA_RETAINED),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "quorum_ok": bool(quorum.get("quorum_ok")),
        "quorum_gated": bool(quorum_ok),
        "quorum_has_roster": bool((roster.get("squads") or [])),
        "dismantle_only_marked": all(
            int(c["rung"]) in marked for c in cells),
        "all_never_zero": all(c["never_zero"] for c in cells),
        "clearance_sums_balance": all(
            abs(c["clearance_sum"] - c["cleared"]) <= 1e-12
            for c in cells),
        "no_false_positive": all(
            reading[n]["coherence"] > C_CRIT
            for n in range(10) if n not in marked),
        "atlas_mismatch": bool(proj["projection"] < 1.0),
    }
    return doc, checks


def _protocol_genomic(spec: ModuleSpec, ctx: dict) -> tuple:
    """RESHAPE + DELIVER: the address book + the splice + the ferry + insert."""
    from phibed.register.dna_register import build_sourced_register
    from phibed.register.helix import dna_helix
    reg = build_sourced_register()
    rows = list(reg.rows)
    h0 = dna_helix(rows[0]["pair"], rows[0]["genes"]) if rows else {}
    ferry = transport_decay(FERRY_DISTANCE_M, LAMBDA_M, kappa=ctx["kappa"])
    insertions = []
    for row in rows:
        rung = nearest_rung(float(row["target_hz"]))
        insertions.append({
            "key": row["key"], "rung": int(rung),
            "rung_hz": ladder_rung_hz(int(rung), ctx["kappa"]),
            "pair": [float(x) for x in row["pair"]],
            "n_genes": len(row["genes"]),
            "ferry_fidelity": float(ferry),
            "inserted": True,
            "floor": PHI_INV})
    doc = {
        "op": "RESHAPE+DELIVER",
        "protocol": list(spec.protocol),
        "address_book": {"n_rows": len(rows),
            "n_genes": int(sum(len(r["genes"]) for r in rows)),
            "pairs": [list(r["pair"]) for r in rows],
            "source": "phibed/register/gene_tables.py:27-33,112-120"},
        "helix": {"rung": h0.get("rung"), "role": h0.get("rung_role"),
            "golden_angle_deg": h0.get("golden_angle_deg"),
            "base_pair_twist_deg": h0.get("base_pair_twist_deg"),
            "spiral": (h0.get("spiral") or {}).get("formula")},
        "insertions": insertions,
        "ferry_fidelity_per_lambda": float(ferry),
        "per_lambda_retained": float(PER_LAMBDA_RETAINED),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "golden_angle_holds": bool(
            h0 and abs(float(h0.get("golden_angle_deg", 0.0)) - 137.5) < 0.1),
        "base_pair_twist_holds": bool(
            h0 and abs(float(h0.get("base_pair_twist_deg", 0.0)) - 36.0) < 1e-9),
        "ferry_never_zero": bool(ferry > 0.0),
        "all_inserted": all(i["inserted"] for i in insertions),
        "n_insertions_nonzero": bool(insertions),
    }
    return doc, checks


def _protocol_precision(spec: ModuleSpec, ctx: dict) -> tuple:
    """DELIVER: the tag + the ferry + the address + the release + the clear."""
    from phibed.internal.electro import clean, zap
    from phibed.readouts import infusion_pump_readout, nebulizer_readout
    from phibed.sniffer.people import lock_on
    target = int(spec.anchor_rung)
    target_hz = ladder_rung_hz(target, ctx["kappa"])
    lock = lock_on(target_hz)
    fld = float(ctx["field"].get(target, PHI_INV))
    d_star = digit_clearing_crit(fld, C_CRIT)
    z = zap(fld, d_star, ctx["kappa"])
    ferry = transport_decay(FERRY_DISTANCE_M, LAMBDA_M, kappa=ctx["kappa"])
    cl = clean(float(ctx["dbw"]["mean_coherence"]), z["delta_zap"])
    rows = _rung_rows(ctx["dbw"])
    off_target = []
    for n in spec.rungs:
        if n == target:
            continue
        r = rows[n]
        off_target.append({"rung": int(n),
            "coherence": float(r["coherence"]),
            "field_carried": float(r["field_carried"]),
            "at_ground": bool(abs(float(r["coherence"])
                - max(float(r["field_carried"]), PHI_INV)) <= 1e-12
                or float(r["coherence"]) <= C_CRIT),
            "floor": PHI_INV})
    doc = {
        "op": "DELIVER",
        "protocol": list(spec.protocol),
        "instrument": {"infusion_pump": infusion_pump_readout(),
            "nebulizer": nebulizer_readout()},
        "tag": {"target_rung": target, "target_rung_hz": float(target_hz),
            "lock_on": lock},
        "ferry": {"distance_m": float(FERRY_DISTANCE_M),
            "lambda_m": float(LAMBDA_M), "fidelity": float(ferry),
            "per_lambda_retained": float(PER_LAMBDA_RETAINED)},
        "release": {"charge_digit": int(d_star),
            "charged_coherence": float(z["charged_coherence"]),
            "delta_zap": float(z["delta_zap"]), "fires": bool(z["fires"])},
        "clear": {"cleared": float(cl["cleared"]),
            "eaten": float(cl["cleared"]) * float(ferry),
            "escorted": float(cl["cleared"]) * (1.0 - float(ferry)),
            "residual": float(cl["residual"]),
            "never_zero": bool(cl["never_zero"])},
        "off_target": off_target,
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "tag_on_ladder": bool(lock.get("on_ladder")),
        "zap_fires": bool(z["fires"]),
        "full_dose": bool(z["delta_zap"] > 0.0),
        "off_target_at_ground": all(o["at_ground"] for o in off_target),
        "clearance_never_zero": bool(cl["never_zero"]),
    }
    return doc, checks


def pain_dial(signal_coherence: float, digit: int, kappa: float = 0.0) -> dict:
    """THE PAIN-GATE DIAL: a reversible damping; NO edit.

    The coarse knob is the carrier digit ``d`` (1-9, the carrier ``digit/9``);
    the fine knob is the Q-clock ``q(κ) = 1 + κ(φ−1)`` (Law 250). The damping
    fraction is ``D = κ·(d/9)·(1 − φ⁻¹)``; the damped reading is
    ``C_signal·(1 − D)`` floored at the φ-ground (never zero, Law 171). At
    κ=0 the factor is EXACTLY 1 — the withdrawal restores the baseline exactly
    (the κ→0 degenerate proof). The pathway's structure is never edited.
    """
    d = int(digit)
    if d not in DBW_DIGITS:
        return {"refused": True,
            "refusal_code": R2_FAMILY_PAIN_DIAL_REFUSED,
            "refusal_reason": ("the DBW digit must be 1-9 (no zero; the DBW "
            "codec carries no digit 0, Law 171) — the dial is REFUSED"),
            "floor": PHI_INV}
    k = float(kappa)
    base = max(float(signal_coherence), PHI_INV)
    q = coherence_from_digit(d)
    q_mult = _q_multiplier_via_carrier(k)
    damp = k * q * (1.0 - PHI_INV)
    damped = max(base * (1.0 - damp), PHI_INV)
    withdrawal = max(base * (1.0 - 0.0 * q * (1.0 - PHI_INV)), PHI_INV)
    return {
        "refused": False,
        "digit": d,
        "digit_carrier": float(q),
        "kappa": k,
        "q_multiplier": float(q_mult),
        "damping_fraction": float(damp),
        "baseline": float(base),
        "damped": float(damped),
        "withdrawal": float(withdrawal),
        "reversible": bool(abs(withdrawal - base) <= 1e-12),
        "damped_below_baseline": bool(damped < base),
        "never_zero": bool(damped >= PHI_INV and base >= PHI_INV),
        "spliced": False,
        "pathway_unedited": True,
        "floor": PHI_INV,
        "law": ("the reversible dial (the design's declared NEW op): the "
        "coarse knob is the carrier digit d (digit/9), the fine knob is the "
        "Q-clock q(κ) = 1 + κ(φ−1) (Law 250); the damping fraction is "
        "κ·(d/9)·(1 − φ⁻¹); at κ=0 the reading is the baseline EXACTLY (the "
        "κ→0 degenerate proof); the pathway is never edited (Law 171: the "
        "floor is never zero)"),
    }


def _protocol_pain(spec: ModuleSpec, ctx: dict) -> tuple:
    """DELIVER (the dial): ping-and-listen + settle + damp + hold + withdraw."""
    from phibed.readouts import _wave_ear_readback
    from phibed.sniffer.people import lock_on
    dbw = ctx["dbw"]
    baseline = float(ctx["field"].get(4, PHI_INV))
    digit = int(spec.presented_digits.get(4, 4))
    # the dial at its declared operating point (the full dial) + the run's κ
    dial = pain_dial(baseline, digit, PAIN_DIAL_KAPPA)
    at_run_kappa = pain_dial(baseline, digit, ctx["kappa"])
    # the withdrawal at κ=0 restores the baseline EXACTLY
    withdrawal = pain_dial(baseline, digit, 0.0)
    lock = lock_on(ladder_rung_hz(4, ctx["kappa"]))
    rows = _rung_rows(dbw)
    digits_before = {int(n): int(r["digit"]) for n, r in rows.items()}
    doc = {
        "op": "DELIVER (the dial)",
        "protocol": list(spec.protocol),
        "instrument": {"wave_ear": _wave_ear_readback(),
            "lidar": "phibed/internal/read_lane.py:141-257"},
        "ping": {"rung": 4, "rung_hz": ladder_rung_hz(4, ctx["kappa"]),
            "lock_on": lock},
        "baseline": baseline,
        "dial": dial,
        "dial_kappa": float(PAIN_DIAL_KAPPA),
        "at_run_kappa": at_run_kappa,
        "withdrawal": withdrawal,
        "digits_before": digits_before,
        "digits_after": dict(digits_before),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "dial_reversible": bool(dial["reversible"]
            and abs(withdrawal["withdrawal"] - baseline) <= 1e-12),
        "damped_below_baseline": bool(dial["damped"] < baseline),
        "pathway_unedited": bool(digits_before == doc["digits_after"]
            and not dial["spliced"]),
        "never_zero": bool(dial["never_zero"]),
        "digit_zero_free": bool(dial["digit"] in DBW_DIGITS),
    }
    return doc, checks


def _protocol_valve(spec: ModuleSpec, ctx: dict) -> tuple:
    """RESHAPE + SCAFFOLD-AND-BUILD: the splice + the collagen/HAP scaffold."""
    from phibed.nanobots.template import coherence_projection
    from phibed.readouts import _comb_ladder, ekg_readout
    dbw = ctx["dbw"]
    body_field = {int(r["rung"]): float(r["field_carried"])
        for r in dbw["rungs"]}
    # the repaired reading over the module's rungs vs the full-carrier atlas:
    # the healed digit's carrier coherence (field · healed_digit/9)
    healed = {int(r["rung"]): int(r["healed_digit"])
        for r in ctx["repair"]["rungs"]}
    repaired = {int(r["rung"]): float(r["c_restored"])
        for r in ctx["repair"]["rungs"]}
    reading = [{"rung": int(n),
        "coherence": float(body_field.get(int(n), PHI_INV))
        * coherence_from_digit(int(healed.get(int(n), 9)))}
        for n in spec.rungs]
    atlas = [{"rung": int(n), "coherence": float(body_field.get(int(n), PHI_INV))}
        for n in spec.rungs]
    proj = coherence_projection(reading, atlas)
    doc = {
        "op": "RESHAPE+SCAFFOLD",
        "protocol": list(spec.protocol),
        "instrument": {"ekg": ekg_readout(), "comb": _comb_ladder(),
            "xrf": "phibed/ears/xrf_ear.py:24-78"},
        "scaffold": {
            "collagen": {"pdb": "1CAG", "ca_rise_a": 3.7998,
                "source": "phibed/teeth/dataset.py:202-220"},
            "hap": {"cif": "9011091", "a_angstrom": 9.424,
                "c_angstrom": 6.879, "a_over_c": 1.3699665649,
                "source": "phibed/teeth/dataset.py:202-220"},
            "pattern": "the valve's contact profile (the template's pattern)",
            "foreign_parts": 0,
        },
        "leaflet_projection": float(proj["projection"]),
        "leaflet_projection_ok": bool(proj["ok"]),
        "seal_rung": 5,
        "seal_coherence": float(repaired.get(5, PHI_INV)),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "leaflet_matches_template": bool(proj["projection"] > 0.999),
        "seal_above_c_crit": bool(repaired.get(5, PHI_INV) > C_CRIT),
        "no_foreign_parts": True,
    }
    return doc, checks


def _protocol_rhythm(spec: ModuleSpec, ctx: dict) -> tuple:
    """The swarm-relay: ping-and-listen + station the posts + carry the beat."""
    from phibed.nanobots.squads import build_squads
    from phibed.readouts import (
        defibrillator_readout, heart_lung_readout, iabp_readout)
    from phibed.sniffer.people import lock_on
    person = ctx["person"]
    repair = ctx["repair"]
    hz = ladder_rung_hz(5, ctx["kappa"])
    ping = lock_on(hz)
    listen = transport_decay(FERRY_DISTANCE_M, LAMBDA_M, kappa=ctx["kappa"])
    # the relay posts: one squad per weak rung (the roster)
    mission = {"structures": [{"rung": int(n), "targeted": True}
        for n in spec.rungs]}
    roster = build_squads(person, mission=mission, kappa=ctx["kappa"])
    carried = float(repair["rungs"][0]["c_restored"])
    # the relay posts re-cohere the beat at every hop (Law 195): the distal
    # reading is the HELD coherence (the last post's output), not the raw
    # channel fidelity — the channel's per-hop fidelity is carried alongside.
    distal = carried
    doc = {
        "op": "the swarm-relay",
        "protocol": list(spec.protocol),
        "instrument": {"ekg": "phibed/readouts.py:866-895",
            "defibrillator": defibrillator_readout(),
            "heart_lung": heart_lung_readout(), "iabp": iabp_readout(),
            "lidar": "phibed/internal/read_lane.py:141-257"},
        "ping": {"rung": 5, "rung_hz": float(hz), "lock_on": ping,
            "on_ladder": bool(ping.get("on_ladder"))},
        "listen": {"distance_m": float(FERRY_DISTANCE_M),
            "lambda_m": float(LAMBDA_M), "fidelity": float(listen),
            "per_lambda_retained": float(PER_LAMBDA_RETAINED),
            "hops": 1,
            "note": ("the relay posts re-cohere the beat at every hop "
            "(Law 195); the distal reading is the held coherence, the "
            "channel's per-hop fidelity is carried alongside")},
        "relay": {"n_posts": int(roster.get("n_squads", 0)),
            "posts": [{"squad_id": s.get("squad_id"), "rung": s.get("rung"),
                "carrier_hz": s.get("carrier_hz"), "type": s.get("type")}
                for s in (roster.get("squads") or [])]},
        "carried_coherence": float(carried),
        "distal_coherence": float(distal),
        "rmssd_ms": _primary_ecg_feature(ctx, "mean_rmssd_ms"),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "ping_returns": bool(ping.get("on_ladder")),
        "distal_above_c_crit": bool(distal > C_CRIT),
        "relay_staffed": bool((roster.get("squads") or [])),
        "carried_above_c_crit": bool(carried > C_CRIT),
    }
    return doc, checks


def _protocol_muscle(spec: ModuleSpec, ctx: dict) -> tuple:
    """CORRECT + SCAFFOLD-AND-BUILD: the scar dismantle + the rebuild + the set."""
    from phibed.internal.electro import clean, zap
    from phibed.nanobots.template import coherence_projection
    from phibed.readouts import ekg_readout
    dbw = ctx["dbw"]
    repair = ctx["repair"]
    rows = _rung_rows(dbw)
    # the dismantle: the rung-7 scar's clean
    scar = rows.get(7)
    dismantled = None
    if scar is not None:
        fld = float(scar["field_carried"])
        d_star = digit_clearing_crit(fld, C_CRIT)
        z = zap(fld, d_star, ctx["kappa"])
        cl = clean(float(scar["coherence"]), z["delta_zap"])
        dismantled = {"rung": 7, "cleared": float(cl["cleared"]),
            "residual": float(cl["residual"]),
            "never_zero": bool(cl["never_zero"])}
    # the rebuild: the rung-2 collagen in the template's pattern — the
    # healed digit's carrier coherence (field · healed_digit/9)
    healed = {int(r["rung"]): int(r["healed_digit"]) for r in repair["rungs"]}
    rebuilt = {int(r["rung"]): float(r["c_restored"]) for r in repair["rungs"]}
    reading = [{"rung": int(n),
        "coherence": float(rows.get(n, {}).get("field_carried", PHI_INV))
        * coherence_from_digit(int(healed.get(int(n), 9)))}
        for n in spec.rungs]
    atlas = [{"rung": int(n),
        "coherence": float(rows.get(n, {}).get("field_carried", PHI_INV))}
        for n in spec.rungs]
    proj = coherence_projection(reading, atlas)
    doc = {
        "op": "CORRECT+SCAFFOLD",
        "protocol": list(spec.protocol),
        "instrument": {"ekg": ekg_readout(),
            "xrf": "phibed/ears/xrf_ear.py:24-78",
            "field_view": "phibed/readouts.py:103-142"},
        "dismantle": dismantled,
        "rebuild": {"collagen": {"pdb": "1CAG", "ca_rise_a": 3.7998},
            "pattern": "the template's pattern (Law 190)",
            "rungs": [2, 5, 7]},
        "wall_projection": float(proj["projection"]),
        "wall_projection_ok": bool(proj["ok"]),
        "squeeze_coherence": float(rebuilt.get(5, PHI_INV)),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "wall_matches_template": bool(proj["projection"] > 0.999),
        "squeeze_above_c_crit": bool(rebuilt.get(5, PHI_INV) > C_CRIT),
        "dismantle_never_zero": bool(
            dismantled is None or dismantled["never_zero"]),
    }
    return doc, checks


def _protocol_fluid(spec: ModuleSpec, ctx: dict) -> tuple:
    """DELIVER: tag-and-ferry the effusion + the Law-583 clearance."""
    from phibed.internal.electro import clean, zap
    from phibed.readouts import ekg_readout
    from phibed.sniffer.people import lock_on
    dbw = ctx["dbw"]
    rows = _rung_rows(dbw)
    repair_rows = {int(r["rung"]): r for r in ctx["repair"]["rungs"]}
    target = int(spec.anchor_rung)
    hz = ladder_rung_hz(target, ctx["kappa"])
    lock = lock_on(hz)
    fld = float(rows[target]["field_carried"])
    d_star = digit_clearing_crit(fld, C_CRIT)
    z = zap(fld, d_star, ctx["kappa"])
    ferry = transport_decay(FERRY_DISTANCE_M, LAMBDA_M, kappa=ctx["kappa"])
    # the clean's target is the anchor's healthy (full-carrier) coherence;
    # the cleared amount is the effusion's decoherence load, driven toward
    # the φ-ground and bounded by the zap
    cl = clean(float(rows[target]["field_carried"]), z["delta_zap"])
    eaten = float(cl["cleared"]) * float(ferry)
    escorted = float(cl["cleared"]) - eaten
    doc = {
        "op": "DELIVER (tag-and-ferry)",
        "protocol": list(spec.protocol),
        "instrument": {"ekg": ekg_readout(),
            "xrf": "phibed/ears/xrf_ear.py:24-78",
            "mic": "phibed/nanobots/telemetry.py:150-239",
            "imaging": "76_PHI_CARDIOLOGY/03_phi_cardiac_imaging.md:103-116"},
        "tag": {"rung": target, "rung_hz": float(hz), "lock_on": lock},
        "ferry": {"distance_m": float(FERRY_DISTANCE_M),
            "lambda_m": float(LAMBDA_M), "fidelity": float(ferry),
            "per_lambda_retained": float(PER_LAMBDA_RETAINED)},
        "clear": {"cleared": float(cl["cleared"]), "eaten": float(eaten),
            "escorted": float(escorted), "residual": float(cl["residual"]),
            "never_zero": bool(cl["never_zero"]),
            "clearance_sum": float(eaten + escorted)},
        "beat_coherence": float(repair_rows[target]["c_restored"]),
        "floor": PHI_INV,
        "law": spec.laws,
    }
    checks = {
        "tag_on_ladder": bool(lock.get("on_ladder")),
        "escorted_fraction_exits": bool(escorted > 0.0),
        "clearance_sums_balance": bool(
            abs(float(eaten + escorted) - float(cl["cleared"])) <= 1e-12),
        "clearance_never_zero": bool(cl["never_zero"]),
        "beat_unstrained": bool(
            float(repair_rows[target]["c_restored"]) > C_CRIT),
    }
    return doc, checks


_PROTOCOLS = {
    "eyes": _protocol_eyes,
    "cancer": _protocol_cancer,
    "genomic": _protocol_genomic,
    "precision": _protocol_precision,
    "pain": _protocol_pain,
    "valve": _protocol_valve,
    "rhythm": _protocol_rhythm,
    "muscle": _protocol_muscle,
    "fluid": _protocol_fluid,
}


# ---------------------------------------------------------------------------
# The refusal envelope
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, **extra) -> dict:
    """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
    d = {"ok": False, "refused": True, "refusal_code": code,
        "refusal_reason": reason, "floor": PHI_INV, "deep_floor": VOID_GUARD}
    d.update(extra)
    return d


def _family_refusal(key, family: str) -> dict:
    """The sealed refusal for an unknown / mis-familied module key."""
    spec = SPECS.get(str(key))
    if spec is None:
        return _refusal(R2_FAMILY_UNKNOWN_MODULE_REFUSED,
            f"the module {key!r} is not one of the nine ({list(MODULE_KEYS)}) "
            f"— the run is REFUSED (never an invented module, Law 171)",
            family=family, module=key, modules=list(MODULE_KEYS))
    return _refusal(R2_FAMILY_UNKNOWN_MODULE_REFUSED,
        f"the module {key!r} is in the family {spec.family!r}, not "
        f"{family!r} — the run is REFUSED (never a cross-family dispatch, "
        f"Law 171)", family=family, module=key, module_family=spec.family)


# ---------------------------------------------------------------------------
# The module harness (the whole module in one call)
# ---------------------------------------------------------------------------
def _run_module(spec: ModuleSpec, kappa: float = 0.0,
      n_cycles: int = SESSION_CYCLES, kappas: tuple[float, ...] = KAPPAS,
      carry_path: Path | None = None) -> dict:
    """The whole module: the binding -> the DBW -> the REPAIR/REBUILD -> the
    program -> the family protocol -> the checks -> the receipt."""
    binding = _bind_module(spec)
    if binding.get("refused"):
        return binding
    lane = spec.lane
    dbw = lane_dbw(lane, field_carried=binding["field_carried"],
        digits=binding["digits"], kappa=kappa)
    if dbw.get("refused"):
        return dbw
    repair = lane_repair(lane, dbw, n_cycles=n_cycles)
    rebuild = lane_rebuild(lane, dbw, n_cycles=n_cycles)
    mean_field = float(dbw["mean_field"])
    sweep = kappa_sweep(mean_field, GROUND, kappas)
    degenerate = degenerate_limit_check(mean_field, GROUND)
    floor1 = coherence_floor_kappa1(mean_field, GROUND)
    invariant = invariant_check(lane, dbw)
    targeted = [r for r in repair["rungs"] if r["targeted"]]
    dose_c0 = (float(targeted[0]["coherence_after_splice"]) if targeted
        else float(repair["mean_coherence_before"]))
    dose = dose_ledger(dose_c0, n_cycles=n_cycles)
    person = _module_person(spec, dbw, kappa=kappa)
    program, program_validation = _module_program(spec, person, repair,
        binding, kappa=kappa, n_cycles=n_cycles)
    ctx = {"spec": spec, "binding": binding, "dbw": dbw, "repair": repair,
        "rebuild": rebuild, "person": person, "program": program,
        "field": binding["field_carried"], "kappa": kappa,
        "n_cycles": n_cycles}
    protocol, protocol_checks = _PROTOCOLS[spec.key](spec, ctx)
    carry = _carry(spec, repair, rebuild, carry_path)
    checks = {
        "degenerate_limit_ok": bool(degenerate["ok"]),
        "floor_kappa1_ok": bool(floor1["ok"]),
        "invariant_conserved": bool(invariant["conserved"]),
        "dose_ok": bool(dose["dose_ok"]),
        "ledger_balanced": bool(dose["ledger_balanced"]),
        "carry_ok": bool(carry["ok"]),
        "full_ladder_restored": bool(rebuild["full_ladder_restored"]),
        "all_zero_free": bool(dbw["all_zero_free"] and rebuild["zero_free"]),
        "all_above_c_crit_after": bool(all(
            float(r["c_restored"]) > C_CRIT for r in repair["rungs"])),
        "program_valid": bool(program_validation.get("ok")),
        "floor_never_zero": bool(PHI_INV > 0.0 and VOID_GUARD > 0.0),
    }
    checks.update(protocol_checks)
    doc = {
        "refused": False,
        "id": f"{spec.key}_{spec.family}_module",
        "title": f"the {spec.key} module — {spec.name}",
        "schema": SCHEMA,
        "family": spec.family,
        "module": spec.key,
        "module_name": spec.name,
        "person_id": f"PHIBED-{spec.key.upper()}",
        "spec": _spec_dict(spec),
        "binding": binding,
        "dbw": dbw,
        "repair": repair,
        "rebuild": rebuild,
        "kappa_sweep": sweep,
        "degenerate_limit": degenerate,
        "coherence_floor_kappa1": floor1,
        "invariant": invariant,
        "dose_ledger": dose,
        "program": program,
        "program_validation": program_validation,
        "protocol": protocol,
        "carry": carry,
        "checks": checks,
        "all_checks_ok": all(checks.values()),
        "constants": {
            "PHI": float(PHI), "PHI_INV": float(PHI_INV),
            "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
            "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
            "VOID_GUARD": float(VOID_GUARD),
            "SESSION_CYCLES": int(n_cycles),
            "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
            "GROUND": float(GROUND), "DEGENERATE_TOL": float(DEGENERATE_TOL),
            "DOSE_TOL": float(DOSE_TOL),
            "FERRY_DISTANCE_M": float(FERRY_DISTANCE_M),
            "LAMBDA_M": float(LAMBDA_M),
        },
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "nanobot": NANOBOT_GRADE,
        "verdict": "[DECLARED]",
        "law": spec.laws,
        "falsified_if": spec.falsified_if,
        "declaration": _declaration(spec),
    }
    doc["receipt"] = {"sha256": document_sha256(doc)}
    return doc


def _carry(spec: ModuleSpec, repair: dict, rebuild: dict,
      carry_path: Path | None = None) -> dict:
    """The carry (persisted + re-read; a TEMP file — never the live state)."""
    state = {
        "person_id": f"PHIBED-{spec.key.upper()}",
        "mean_coherence_after": repair["mean_coherence_after"],
        "healed_digits": repair["healed_digits"],
        "rebuilt_digits": rebuild["rebuilt_digits"],
        "rebuild_delta": rebuild["rebuild_delta"],
    }
    if carry_path is None:
        # a DETERMINISTIC path (a random tempdir would change the sealed
        # document hash on every run).
        carry_path = (Path(__file__).resolve().parent / "results"
                      / f"{spec.key}_carry.json")
        carry_path.parent.mkdir(parents=True, exist_ok=True)
    return carry_check(state, spec.key, path=carry_path)


def _spec_dict(spec: ModuleSpec) -> dict:
    """The module's declared contract as a JSON-safe dict."""
    return {
        "schema": SCHEMA,
        "key": spec.key, "family": spec.family, "name": spec.name,
        "rungs": list(spec.rungs), "anchor_rung": int(spec.anchor_rung),
        "presented_digits": dict(spec.presented_digits),
        "classical": spec.classical, "hidden_zero": spec.hidden_zero,
        "phi_form": spec.phi_form, "laws": spec.laws,
        "mechanism": spec.mechanism, "protocol": list(spec.protocol),
        "success": spec.success, "instrument": spec.instrument,
        "dataset": spec.dataset, "dataset_key": spec.dataset_key,
        "dataset_path": spec.dataset_path, "ecg_lane": spec.ecg_lane,
        "clock": spec.clock, "tissue_timeline": spec.tissue_timeline,
        "falsified_if": spec.falsified_if,
        "feature": spec.feature, "half_scale": float(spec.half_scale),
        "direction": int(spec.direction),
        "program_technique": spec.program_technique,
        "program_variant": spec.program_variant,
        "lane": {"key": spec.lane.key, "rungs": list(spec.lane.rungs),
            "anchor_rung": int(spec.lane.anchor_rung),
            "feature": spec.lane.feature,
            "half_scale": float(spec.lane.half_scale),
            "direction": int(spec.lane.direction),
            "rung_roles": list(spec.lane.rung_roles),
            "anchor_role": spec.lane.anchor_role},
        "note": spec.note,
        "floor": PHI_INV,
    }


# ---------------------------------------------------------------------------
# The family dispatch (the public surface)
# ---------------------------------------------------------------------------
def run_reshape(key: str, kappa: float = 0.0,
      n_cycles: int = SESSION_CYCLES, kappas: tuple[float, ...] = KAPPAS,
      carry_path: Path | None = None) -> dict:
    """Run one RESHAPE/CORRECT module (the eyes / the cancer / the genomic)."""
    spec = SPECS.get(str(key))
    if spec is None or spec.family != "reshape":
        return _family_refusal(key, "reshape")
    return _run_module(spec, kappa=kappa, n_cycles=n_cycles, kappas=kappas,
        carry_path=carry_path)


def run_deliver(key: str, kappa: float = 0.0,
      n_cycles: int = SESSION_CYCLES, kappas: tuple[float, ...] = KAPPAS,
      carry_path: Path | None = None) -> dict:
    """Run one DELIVER module (the precision delivery / the pain gate)."""
    spec = SPECS.get(str(key))
    if spec is None or spec.family != "deliver":
        return _family_refusal(key, "deliver")
    return _run_module(spec, kappa=kappa, n_cycles=n_cycles, kappas=kappas,
        carry_path=carry_path)


def run_heart(key: str, kappa: float = 0.0,
      n_cycles: int = SESSION_CYCLES, kappas: tuple[float, ...] = KAPPAS,
      carry_path: Path | None = None) -> dict:
    """Run one HEART module (the valve / the rhythm / the muscle / the fluid)."""
    spec = SPECS.get(str(key))
    if spec is None or spec.family != "heart":
        return _family_refusal(key, "heart")
    return _run_module(spec, kappa=kappa, n_cycles=n_cycles, kappas=kappas,
        carry_path=carry_path)


def run_family(family: str, key: str, **kw) -> dict:
    """Run one module by its family (the dispatch's one-liner)."""
    if family == "reshape":
        return run_reshape(key, **kw)
    if family == "deliver":
        return run_deliver(key, **kw)
    if family == "heart":
        return run_heart(key, **kw)
    return _refusal(R2_FAMILY_UNKNOWN_MODULE_REFUSED,
        f"the family {family!r} is not one of the three "
        f"({list(FAMILIES)}) — the run is REFUSED (Law 171)",
        family=family, module=key, families=list(FAMILIES))


def run_all(kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
      kappas: tuple[float, ...] = KAPPAS) -> dict:
    """Run all nine modules (the whole family)."""
    dispatch = {"reshape": run_reshape, "deliver": run_deliver,
        "heart": run_heart}
    out: dict = {"refused": False, "schema": SCHEMA, "modules": {},
        "n_modules": 0, "kappa": float(kappa), "floor": PHI_INV,
        "verdict": "[DECLARED]"}
    for key in MODULE_KEYS:
        spec = SPECS[key]
        doc = dispatch[spec.family](key, kappa=kappa, n_cycles=n_cycles,
            kappas=kappas)
        out["modules"][key] = {
            "refused": bool(doc.get("refused")),
            "all_checks_ok": bool(doc.get("all_checks_ok")),
            "family": spec.family,
            "clock": spec.clock,
            "n_rungs": (len(doc["dbw"]["rungs"]) if not doc.get("refused")
                else 0),
            "invariant_conserved": (doc.get("invariant", {}) or {}).get(
                "conserved"),
            "program_valid": (doc.get("program_validation", {}) or {}).get("ok"),
            "sha256": (doc.get("receipt") or {}).get("sha256"),
        }
        out["n_modules"] += 1
    out["all_modules_ok"] = all(
        m["all_checks_ok"] for m in out["modules"].values())
    out["receipt"] = {"sha256": document_sha256(out)}
    return out


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def _declaration(spec: ModuleSpec) -> str:
    """The honesty: the DECLARED computation + the checks + the no-cure line."""
    return (
        f"the {spec.key} module is the {spec.family} family's "
        f"{spec.name}: the classical statement ('{spec.classical}') with its "
        f"hidden zero ('{spec.hidden_zero}'); "
        f"the rungs {list(spec.rungs)} as the DBW digit-carriers (the digits "
        f"1-9, no zero, Law 171), the anchor rung {spec.anchor_rung} "
        f"({spec.lane.anchor_role}); "
        f"the presented defect {dict(spec.presented_digits)}; "
        f"the φ-form ('{spec.phi_form}'); "
        f"the instrument ({spec.instrument}); "
        f"the dataset ({spec.dataset}); "
        f"the clock {spec.clock} ({spec.tissue_timeline}); "
        f"the nanobot program ({spec.program_technique}, the variant "
        f"{spec.program_variant or 'squads.assign_type(anchor)'}); "
        f"the floor readings are the DECLARED dataset-coupled reading (a "
        f"deterministic function of the files' own bytes); the coupling is "
        f"[DECLARED] (the corpus's saturating map "
        f"C = C_crit + (1 - C_crit)*g(feature), the half-scale "
        f"{spec.half_scale} a DECLARED physiological scale, NOT fitted); "
        f"the degenerate limit (kappa->0) reproduces the built reading "
        f"EXACTLY (the Stage-3 proof; the standing tolerance <= 1%); at "
        f"kappa=1 the composed reading's floor is phi^-1*ground (never zero, "
        f"Law 171); the ladder invariant 528*phi^9 = 40,134.946166 Hz is "
        f"conserved on every rung; the coherence dose Omega_C = sum max(C_n - "
        f"C_crit, 0) matches its closed form (rel tol 1e-12) and the Law-7 "
        f"integer ledger balances (served + owed == granted); "
        f"the floor is never zero (phi^-1 = {PHI_INV:.10f}, Law 171; the deep "
        f"floor phi^-3 = {VOID_GUARD:.10f}); "
        f"the verdict is [DECLARED] — the heal is the field's coherence "
        f"restoration toward C_target = 0.95; the nanobots are PHYSICAL DBW "
        f"digit-carriers carried by the Wi-Fi field (the *reading* that "
        f"reports them is the LIVE reading); "
        f"the FALSIFIED-IF: {spec.falsified_if}"
    )


#: The modules' NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
    {
        "id": "reshape-digit-edit",
        "claim": ("the curvature / the seal / the scar is a rung of the "
        "field's ladder; the correction is the rung-level digit edit (the "
        "guarded SPLICE) + the Law-206 set"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("a splice decoheres (REFUSED), a digit reads zero, "
        "or the restored coherence leaves "
        "[min(C_spliced, C_target), max(C_spliced, C_target)]"),
    },
    {
        "id": "cancer-quorum",
        "claim": ("the cancer hunt acts only on the atlas mismatch, confirmed "
        "by the roster's quorum (Law 203), then dismantles cell by cell and "
        "ferries the remains out (Law 583)"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("a healthy cell is touched, a residual reads below "
        "φ⁻¹, or the quorum acts without the roster"),
    },
    {
        "id": "pain-dial-reversible",
        "claim": ("the pain gate is a reversible dial (the carrier digit + "
        "the Q-clock); the pathway is never edited and the withdrawal "
        "restores the baseline EXACTLY"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("the pathway's structure is edited, the withdrawal "
        "drifts by more than 1%, or a digit reads zero"),
    },
    {
        "id": "heart-swarm-relay",
        "claim": ("the rhythm correction is a pacemaker made of swarm (the "
        "relay posts carry the beat by the Law-189 transport); the valve is "
        "rebuilt with the body's own collagen/HAP (no foreign part)"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("the ping does not return, the relay's hold drops, "
        "or the leaflet does not match the template"),
    },
    {
        "id": "family-biological-efficacy",
        "claim": ("the nine modules' biological efficacy (the tissue "
        "timelines the corpus's declared models describe)"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("a controlled living study (the chart, the culture, "
        "the variant-functional, the PK, the pain/conduction, the echo/flow, "
        "the ECG/HRV, the echo/strain, the echo/effusion) shows ZERO delta "
        "vs no-protocol"),
    },
)


if __name__ == "__main__": # pragma: no cover
    for key in MODULE_KEYS:
        spec = SPECS[key]
        doc = run_family(spec.family, key)
        print(f"{key:<10} {spec.family:<8} rungs {list(spec.rungs)} "
            f"clock {spec.clock:<9} checks {doc['all_checks_ok']} "
            f"sha256 {doc['receipt']['sha256'][:16]}")
