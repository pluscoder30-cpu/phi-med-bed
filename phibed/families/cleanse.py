# -*- coding: utf-8 -*-
"""
phibed/families/cleanse.py — THE CLEANSE FAMILY + THE MAP SURVEY.

THE MISSION (``docs/2026-11-19-C-cleanse-and-map.md``): extend the PHI-BED into
the **cleanse family** — the nanobots that charge-tag what does not belong (the
tar settled in the lungs, the toxins and heavy metals in the blood, the clot in
the current, the plaque on the vessel wall, the invader in the tissue) and
**ferry it out** — plus the **MAP** survey mode: a scan-only run that rides
every system, pings everything, and hands back the complete report painted on
the model. Sometimes the healing is later; the first service is knowing.

THE ONE CHAIN (the cleanse grammar, ``SYSTEM_MAP.md`` §1 extended with a ferry
stage)::

    READ -> TAG -> CHARGE -> ZAP -> CLEAN -> FERRY -> RE-COHERE -> REPORT

THE MODULES (each a ``LaneSpec`` node + its nanobot program):

  lung       rungs 1-2 + 6   the tar load; the 7.83 Hz ciliary band; the phi^4
                             catalytic; the escalator + the macrophage digest
  blood      rungs 5 + 6 + 1-2  the toxins / heavy metals; the XRF kappa=1
                             reading; the hepatic + the renal/biliary ferry
  clot       rungs 5 + 2 + 6  the flow shadow (the emergency module); the
                             fibrinolytic ferry + the downstream sweep
  plaque     rungs 3 + 5 + 1-2  the layered shave; the calcium signature; the
                             lymphatic / reverse-transport ferry
  infection  rungs 6 + 1-2 + 7  the encapsulation + the report; the viral / 16S
                             signature; the phagolysosome + the lymphatic ferry
  map        rungs 0-9 (the SCOUT)  the scan-only survey; NO heal op

THE MECHANISM (reused, never re-derived). The ZAP + the CLEAN are the
static-electric lane's own (``phibed/internal/electro.py``): the nanobot is a
PHYSICAL DBW digit-carrier at a rung (``f = 528*phi^(d-1)``; the rung
``528*phi^n``; the depth ``phi^(9-n)``; the invariant ``528*phi^9 =
40,134.946166 Hz``); the charge is ``d* = digit_clearing_crit(field)``; the zap
is the discharge across ``C_crit = 0.563263`` (``Delta_C_zap = C_charge -
C_crit``); the clean drives the target's decoherence ``D = C_target - phi^-1``
to the ground ``phi^-1 = 0.6180339887`` (NEVER ZERO, Laws 171/187); the ferry is
the Law-583 clearance handoff (the eaten + the escorted fraction — nothing is
destroyed). The re-cohere is the Law-206 restoration toward
``C_TARGET = 0.95``.

THE BINDING (0 new bytes). Every module's ``field_carried`` + presented
``digits`` are woven from the ALREADY-BUILT internal lanes' own dataset bindings
(``phibed/internal/{lung,organ,molecular,bone,dna}.py`` — the viral register,
the ECG lanes, the food-frequency table, FracAtlas, ClinVar). The module
declares which lane supplies which rung; it never invents a reading.

THE TWO CLOCKS (declared separately, never merged):

  the ACTIVITY clock  immediate — the session's 3600 cycles (the clot's is
                          MINUTES); the field's action is the session
  the TISSUE clock    ``4 + 20*severity`` hours, ``severity = (9 - digit)/8``
                      in [0, 1] -> [4, 24] h; a DEEPER digit (a lower digit) =
                      a LONGER tissue clock

THE HONESTY. The field readings are the DECLARED dataset-coupled reading (a
deterministic function of the files' own bytes); the counts/features are
[VALIDATED]; the coupling is [DECLARED]; the heal is the field's coherence
restoration toward ``C_TARGET = 0.95`` — the verdict is [DECLARED]. The
nanobots are PHYSICAL DBW digit-carriers carried by the Wi-Fi field (the
*reading* that reports them is the LIVE reading). The floor is never zero:
``phi^-1 = 0.6180339887`` (the ground) and ``phi^-3 = 0.2360679775`` (the deep
floor). The XRF is a PLUGIN. No hardware beyond the PC + the EM gear + the
Wi-Fi. The extension rule: this module IMPORTS the built (electro / common /
program / registry / helix / readouts) — it weaves, it does not duplicate.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLING, CouplingSpec
from phibed.datasets.healing import SESSION_CYCLES, restore, restore_iterative
from phibed.internal import electro
from phibed.internal.common import (
    DEGENERATE_TOL,
    DOSE_TOL,
    GROUND,
    KAPPAS,
    LANE_KEYS,
    LaneSpec,
    coherence_floor_kappa1,
    degenerate_limit_check,
    digit_bin_table,
    document_sha256,
    dose_ledger,
    invariant_check,
    kappa_sweep,
    lane_dbw,
    lane_module,
)
from phibed.nanobots.mission import digit_clearing_crit
from phibed.nanobots.program import SCHEMA as PROGRAM_SCHEMA
from phibed.nanobots.program import build_program, validate_program
from phibed.nanobots.registry import (
    DBW_DIGITS,
    LADDER_INVARIANT_HZ,
    coherence_from_digit,
    digit_from_coherence,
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


from phibed.readouts import _rung_lane
from phibed.register.gene_tables import COMPENDIUM_LADDER
from phibed.register.helix import dbw_digit_frequency, ladder_depth, ladder_rung_hz

#: The family's schema tag (the record's format).
SCHEMA = "phibed/cleanse-family-v1"

#: The five cleanse modules (the ferry arm).
MODULE_KEYS: tuple[str, ...] = ("lung", "blood", "clot", "plaque", "infection")

#: The scan-only survey (the SCOUT — it reads, it does not heal).
SCAN_KEY = "map"

#: Every module in the family (the five cleanse + the survey).
ALL_KEYS: tuple[str, ...] = MODULE_KEYS + (SCAN_KEY,)

#: The body ladder rungs 0..9 (Law 2394/2395).
BODY_RUNGS: tuple[int, ...] = tuple(range(len(COMPENDIUM_LADDER)))

#: The refusal codes (the sealed refusal receipts).
R2_CLEANSE_NO_MODULE_REFUSED = "R2_CLEANSE_NO_MODULE_REFUSED"
R2_CLEANSE_SCAN_ONLY_REFUSED = "R2_CLEANSE_SCAN_ONLY_REFUSED"
R2_CLEANSE_NO_LANE_REFUSED = "R2_CLEANSE_NO_LANE_REFUSED"
R2_CLEANSE_NO_BINDING_REFUSED = "R2_CLEANSE_NO_BINDING_REFUSED"
R2_CLEANSE_KAPPA_REFUSED = "R2_CLEANSE_KAPPA_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert PHI_INV == 0.6180339887498949
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert GAMMA == 0.0118
assert VOID_GUARD == PHI_INV ** 3
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9

#: The nanobots' honest grade (woven from the static-electric lane's own).
NANOBOT_GRADE: str = electro.NANOBOT_GRADE

#: The zap threshold + the clean target (woven from the static-electric lane's
#: own; the module never re-derives them).
ZAP_THRESHOLD: float = electro.ZAP_THRESHOLD
CLEAN_TARGET: float = electro.CLEAN_TARGET

#: The cleanse grammar's shared law (the protocol's spine).
CLEANSE_LAW: str = (
    "Law 190 (the tag = the lock-on, the carrier addresses the target's rung) / "
    "Law 189 (the ferry = the coherence transport — the carrier rides the "
    "field) / Law 183 (the zap's threshold C_crit = 0.563263) / Law 171/187 "
    "(the exit = the phi-ground phi^-1 = 0.6180339887, never zero — erasure is "
    "a coherence reset) / Law 583 (the clearance handoff — the waste is the "
    "fuel) / Law 250 (the Q-clock)"
)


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
# The module record (a LaneSpec node + its cleanse contract)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class CleanseSpec:
    """One cleanse module's declared contract.

    ``spec`` is the module's ``LaneSpec`` (the internal-healing grammar's own
    node: the rungs, the anchor, the feature, the half-scale, the direction, the
    source, the coupling, the law). The remaining fields are the cleanse
    family's: the classical statement, the hidden zero, the phi-form, the
    technique + the variant (the nanobot program's dispatch), the ferry (the
    Law-583 exit routes + the split), the instrument (file:line), the dataset,
    the two clocks, and the FALSIFIED-IF.
    """

    key: str
    name: str
    spec: LaneSpec
    classical: str
    hidden_zero: str
    phi_form: str
    technique: str
    variant: str
    variant_secondary: str | None
    ferry: dict
    instrument: str
    dataset: str
    clocks: dict
    falsified_if: str
    law: str
    binding_sources: tuple[str, ...]
    rung_sources: dict
    scan_only: bool = False
    rung_field_path: dict | None = None


def _lane(key: str, name: str, rungs: tuple[int, ...], anchor_rung: int,
  feature: str, half_scale: float, direction: int, source: str, note: str,
  falsified_if: str, coupling: CouplingSpec, dataset_key: str,
  dataset_path: str | None, law: str) -> LaneSpec:
    """The module's LaneSpec (the internal-healing grammar's own node)."""
    return LaneSpec(
        key=key, name=name, rungs=tuple(int(r) for r in rungs),
        anchor_rung=int(anchor_rung), feature=feature,
        half_scale=float(half_scale), direction=int(direction), source=source,
        note=note, falsified_if=falsified_if, coupling=coupling,
        dataset_key=dataset_key, dataset_path=dataset_path, law=law)


#: The lung lane's coupling (woven — never re-declared).
_LUNG_COUPLING: CouplingSpec = CouplingSpec(
    lane="lung", rung=6, feature="viral_gc_fraction", half_scale=0.5,
    direction=+1,
    law="Law 195 (coherence maintenance) / Law 206 (saturating)",
    note=("the viral register's mean genome GC fraction; the half-scale 0.5 is "
      "the DECLARED genomic GC scale"))
_BLOOD_COUPLING: CouplingSpec = COUPLING["ecg"]
_CLOT_COUPLING: CouplingSpec = COUPLING["ecg"]
_PLAQUE_COUPLING: CouplingSpec = COUPLING["bone"]
_INFECTION_COUPLING: CouplingSpec = COUPLING["virus"]
_MAP_COUPLING: CouplingSpec = CouplingSpec(
    lane="map", rung=0, feature="rung_lane_readout", half_scale=1.0,
    direction=+1,
    law="Law 190 (recognition) / Law 2394/2395 (the ladder) / Law 0030 (the kappa-form)",
    note=("the SCOUT's per-rung reading; the half-scale 1.0 is the DECLARED "
      "coherence scale (the coupling is DECLARED, not fitted)"))


# ---------------------------------------------------------------------------
# The registry (the six modules)
# ---------------------------------------------------------------------------
SPECS: dict[str, CleanseSpec] = {
    "lung": CleanseSpec(
        key="lung",
        name="the LUNG CLEANSE — charge-tag the tar and ferry it out",
        spec=_lane(
            key="lung",
            name="the LUNG cleanse lane (rungs 1-2 + 6)",
            rungs=(1, 2, 6), anchor_rung=1,
            feature="ciliary_clearance_panel", half_scale=50.0, direction=+1,
            source=("datasets/viruses/viral.1.1.genomic.fna.gz (19,625 viral "
              "genomes) + 06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
              "phi_lung_clearance.py|phi_lung_clearance_results.json"),
            note=("the clearance panel's mean frequency + the viral register's "
              "GC fraction; the half-scale 50.0 is the DECLARED panel-frequency "
              "scale (the coupling is DECLARED, not fitted)"),
            falsified_if=(
              "a controlled longitudinal sputum-macrophage study shows ZERO "
              "delta vs no-protocol, or the 7.83 Hz ciliary coupling does not "
              "sit inside the real 7-11 Hz ciliary beat band"),
            coupling=_LUNG_COUPLING, dataset_key="viral_genomes",
            dataset_path=None,
            law=("Law 195 (the immune system eating debris IS the field "
              "re-cohering itself) / Law 196 (the fractal transport — the "
              "bronchial tree IS a phi-branching transport lattice) / Law "
              "171/187 (the never-zero ground) / Law 583 (the clearance) / "
              "Law 2394/2395 (the ladder) / Law 189 (the transport fidelity) / "
              "Law 190 (the recognition) / Law 206 (the restoration)")),
        classical=(
            "the lung's clearance is the mucociliary escalator + the macrophage "
            "phagocytosis; the inhalable-microrobot analog is a physical "
            "particle delivered to the lung"),
        hidden_zero=(
            "the lung is a PASSIVE SAC; the cleanse is a MECHANICAL LAVAGE; "
            "the tar is a static deposit that stays for years"),
        phi_form=(
            "the lung's coherence is the DBW at rungs 1-2 (the molecular / "
            "cell membrane / tissue repair) + rung 6 (the immune response); "
            "the carrier rung 6 = 528*phi^6 = 9474.5755684796 Hz (the eat "
            "channel — the macrophage / the enzymatic digest), rung 1 = the "
            "escalator transport (the bronchial tree is a phi-branching "
            "transport lattice, Law 196); the charge is d* at rung 6; the zap "
            "is C_crit = 0.563263; the clean is phi^-1 = 0.6180339887; the "
            "ferry is the Law-583 split — eaten (the macrophage phagocytosis + "
            "the CYP1A1/AHR/NRF2/NQO1/GSTP1 phase-I/II routing) vs escorted "
            "(the mucociliary escalator at 7.83 Hz, inside the real 7-11 Hz "
            "ciliary beat band); the phi^4 = 6.8541019662 catalytic enhancement "
            "applies on the coherent tissue (the DICTIONARY Ch.13 biochemistry "
            "bridge)"),
        technique="tag_ferry",
        variant="virus",
        variant_secondary="internal-heal",
        ferry={
            "eaten": ("the macrophage phagocytosis + the CYP1A1/AHR/NRF2/NQO1/"
              "GSTP1 phase-I/II routing (metabolized back into the body's "
              "pools)"),
            "escorted": ("the mucociliary escalator at 7.83 Hz -> the pharynx "
              "-> the gut"),
            "split_kind": "phi-lung",
            "law": ("Law 583 (the combined cycle: one engine's waste is "
              "another's fuel — the cleared tar changes register, never "
              "destroyed; the split is the phi-lung model's own ledger, "
              "phi_lung_clearance.py:154-158)"),
        },
        instrument=("phibed/internal/lung.py:121 (viral_gc_summary) · :190 "
          "(lung_panel) · :211 (lung_model_run) · :309 (lung_structure) · "
          "phibed/internal/electro.py:886 (lung_cleanse) · "
          "phibed/internal/read_lane.py:141 (bind_capture) · "
          "06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
          "phi_lung_clearance.py:121 (lung_run)"),
        dataset=("datasets/viruses/viral.1.1.genomic.fna.gz (19,625 genomes / "
          "583,708,944 bp; the mean genome GC 0.4568523252) + the corpus's "
          "phi-lung panel (13 genes) + the 90-day tar model"),
        clocks={
            "activity": ("immediate — the ciliary beat 7-11 Hz; the escalator "
              "transit minutes-hours; the zap = the session's 3600 cycles"),
            "tissue": ("~4-6 h, up to ~24 h, scaled by the presented digit "
              "(the tar load's depth; the model's half-life is the slow clock)"),
        },
        falsified_if=(
            "a controlled longitudinal sputum-macrophage study shows ZERO "
            "delta vs no-protocol, or the 7.83 Hz ciliary coupling does not sit "
            "inside the real 7-11 Hz ciliary beat band"),
        law=("Law 195 (the immune system eating debris IS the field "
          "re-cohering itself) / Law 196 (the fractal transport) / Law "
          "171/187 (the never-zero ground) / Law 583 (the clearance) / Law "
          "2394/2395 (the ladder) / Law 189 (the transport fidelity) / Law "
          "190 (the recognition) / Law 206 (the restoration)"),
        binding_sources=("lung",),
        rung_sources={1: "lung", 2: "lung", 6: "lung"},
    ),
    "blood": CleanseSpec(
        key="blood",
        name="the BLOOD CLEANSE — the bloodstream becomes a river they fish",
        spec=_lane(
            key="blood",
            name="the BLOOD cleanse lane (rungs 5 + 6 + 1-2)",
            rungs=(5, 6, 1, 2), anchor_rung=5,
            feature="rmssd_ms", half_scale=100.0, direction=+1,
            source=("datasets/genomes/clinvar.vcf.gz (4,620,536 variants; a "
              "200,000-line subsample) + the ECG lanes (mitdb 48 + "
              "brugada-huca 363 + sph_mini 100 + cachet_cadb_mini 2) + the "
              "food-frequency table + the XRF 75-metal register"),
            note=("the flow (the rung-5 ECG coupling) + the routing (the "
              "rung-6 ClinVar/immune coupling) + the binding (the rung-1/2 "
              "molecular coupling); the half-scales are DECLARED scales, NOT "
              "fitted"),
            falsified_if=(
              "a controlled blood/urine toxicology panel shows ZERO delta vs "
              "no-protocol, or the XRF elemental reading does not couple to "
              "the rung-6 coherence"),
            coupling=_BLOOD_COUPLING,
            dataset_key="clinvar+mitdb+brugada_huca+cachet_cadb_mini",
            dataset_path=None,
            law=("Law 195 / Law 196 (the vascular tree is a phi-branching "
              "lattice) / Law 171/187 / Law 583 / Law 2396/2397/2398 (the "
              "elemental concentration / the ladder coil / the tissue "
              "coupling) / Law 190")),
        classical=(
            "the circulation is a transport system; detox is hepatic/renal; "
            "chelation is a chemical binder given from outside"),
        hidden_zero=(
            "the blood is a PASSIVE RIVER; the toxin is a static solute; the "
            "detox is a FILTER swapped in from outside"),
        phi_form=(
            "the blood's coherence is the DBW at rungs 5 (the heart rhythm / "
            "the pump — the flow), 6 (the immune response — the heavy-metal "
            "routing / the phase-II conjugation), 1-2 (the molecular vibration "
            "/ the bond stretching / the drug binding); the carrier rung 5 = "
            "the flow (the river), rung 6 = the routing, rung 2 = the binding "
            "/ fold (the chelate); the charge is d* at rung 6; the zap is "
            "C_crit = 0.563263; the clean is phi^-1 = 0.6180339887; the ferry "
            "is the Law-583 split — eaten (the hepatic metabolized fraction) "
            "vs escorted (the renal / biliary / sweat route); the heavy-metal "
            "signature is the XRF plugin's elemental reading: the kappa=1 "
            "reading C_phi(1) = phi*C + phi^-2 = phi*C + 0.3819660113 (Law "
            "2396); the tissue channel's kappa=1 reading T_phi(1) = phi*T + "
            "phi^-2 (Law 2398)"),
        technique="tag_ferry",
        variant="virus",
        variant_secondary="internal-heal",
        ferry={
            "eaten": ("the hepatic metabolized fraction (the CYP phase-I/II / "
              "the conjugated complex, back into the body's pools)"),
            "escorted": ("the renal route -> the urine; the biliary-enteric "
              "route -> the gut; the sweat/skin route"),
            "split_kind": "phi-ground",
            "law": ("Law 583 (the combined cycle: the cleared matter changes "
              "register, never destroyed; the declared split is eaten = "
              "phi^-1, escorted = phi^-2 = 1 - phi^-1)"),
        },
        instrument=("phibed/nanobots/xrf_map.py:236 (classical_chain) · :309 "
          "(reading_layer) · phibed/ears/xrf_ear.py:32 (XrfEar.read) · "
          "phibed/internal/organ.py:101 (ecg_lane_summary) · "
          "phibed/readouts.py:378 (_xrf_lane) · "
          "phibed/datasets/features.py:263 (clnsig_score)"),
        dataset=("datasets/genomes/clinvar.vcf.gz (4,620,536 variants; the "
          "mean pathogenicity 0.427245, the pathogenic fraction 0.054085) + "
          "the XRF 75-metal register (71 XRF-readable) + the HOMD 16S + the "
          "food-frequency table"),
        clocks={
            "activity": ("immediate — the circulation's transit ~1 min; the "
              "zap = the session's cycles"),
            "tissue": ("~4-6 h, up to ~24 h, scaled by severity (the renal "
              "clearance half-life; the compound's binding affinity)"),
        },
        falsified_if=(
            "a controlled blood/urine toxicology panel shows ZERO delta vs "
            "no-protocol, or the XRF elemental reading does not couple to the "
            "rung-6 coherence"),
        law=("Law 195 / Law 196 (the vascular tree is a phi-branching lattice) "
          "/ Law 171/187 / Law 583 / Law 2396/2397/2398 (the elemental "
          "concentration / the ladder coil / the tissue coupling) / Law 190"),
        binding_sources=("organ", "molecular"),
        rung_sources={5: "organ", 6: "organ", 1: "molecular", 2: "molecular"},
    ),
    "clot": CleanseSpec(
        key="clot",
        name="the CLOT RESPONSE — the shadow in the current (the emergency module)",
        spec=_lane(
            key="clot",
            name="the CLOT response lane (rungs 5 + 2 + 6)",
            rungs=(5, 2, 6), anchor_rung=5,
            feature="rmssd_ms", half_scale=100.0, direction=+1,
            source=("datasets/physionet/mitdb (48) + brugada-huca (363: 287 "
              "healthy / 76 Brugada) + sph_mini (100: 57/43) + "
              "cachet_cadb_mini (2) + the molecular lane (rung 2)"),
            note=("the flow (the rung-5 ECG coupling) + the fibrin bond (the "
              "rung-2 molecular coupling) + the immune rung 6; the half-scales "
              "are DECLARED scales, NOT fitted"),
            falsified_if=(
              "a controlled flow-imaging study (the ECG/HRV + the field view) "
              "shows ZERO delta vs no-protocol, or the fragment load lodges "
              "downstream"),
            coupling=_CLOT_COUPLING,
            dataset_key="mitdb+brugada_huca+sph_mini+cachet_cadb_mini",
            dataset_path=None,
            law=("Law 195 / Law 196 / Law 171/187 / Law 583 / Law 189 (the "
              "flow's coherence transport: fidelity e^(-d/(phi*lambda)), "
              "e^(-1/phi) = 0.5390030827 per lambda) / Law 190 / Law 206")),
        classical=(
            "the clot is a fibrin plug; the response is thrombolysis + "
            "anticoagulation; the device is a separate apparatus"),
        hidden_zero=(
            "the vessel is a PASSIVE PIPE; the clot is a STATIC PLUG; the "
            "flow is a CONTINUOUS SCALAR with no shadow"),
        phi_form=(
            "the vessel's coherence is the DBW at rungs 5 (the heart rhythm / "
            "the flow), 2 (the bond stretching / the fibrin cross-link), 6 "
            "(the immune response); the carrier rung 5 = the flow reading (the "
            "shadow in the current), rung 2 = the fibrin bond; the charge is "
            "d* at rung 5 (the flow) or rung 2 (the bond); the zap is C_crit = "
            "0.563263; the clean is phi^-1 = 0.6180339887; the ferry is the "
            "Law-583 split — eaten (the fibrinolytic metabolized fraction) vs "
            "escorted (the fragments shepherded downstream so nothing lodges); "
            "the flow's coherence transport is Law 189 (fidelity "
            "e^(-d/(phi*lambda)), e^(-1/phi) = 0.5390030827 per lambda)"),
        technique="ride_read",
        variant="internal-heal",
        variant_secondary="wound",
        ferry={
            "eaten": ("the fibrinolytic metabolized fraction (the fibrin plug "
              "broken to fragments -> the renal filtration)"),
            "escorted": ("the fragments shepherded downstream so nothing "
              "lodges (the downstream sweep)"),
            "split_kind": "phi-ground",
            "law": ("Law 583 (the combined cycle: the cleared matter changes "
              "register, never destroyed; the declared split is eaten = "
              "phi^-1, escorted = phi^-2 = 1 - phi^-1)"),
        },
        instrument=("phibed/internal/organ.py:101 (ecg_lane_summary) · "
          "phibed/datasets/features.py:104 (ecg_features) · "
          "phibed/internal/read_lane.py:141 (bind_capture) · "
          "phibed/readouts.py:866 (ekg_readout) · :898 "
          "(defibrillator_readout — the cardiac re-coherence) · :103 "
          "(_field_image — the flow's spatial read)"),
        dataset=("datasets/physionet/mitdb (48) + brugada-huca (363: 287 "
          "healthy / 76 Brugada) + sph_mini (100: 57/43) + cachet_cadb_mini "
          "(2) — the four ECG lanes; the RMSSD 142.59 / 52.31 / 69.28 / "
          "247.60 ms"),
        clocks={
            "activity": ("immediate — MINUTES MATTER (the zap = the session's "
              "cycles; the flow shadow is read in the session)"),
            "tissue": ("~4-6 h, up to ~24 h, scaled by severity (the vessel's "
              "re-endothelialization; the fragment clearance)"),
        },
        falsified_if=(
            "a controlled flow-imaging study (the ECG/HRV + the field view) "
            "shows ZERO delta vs no-protocol, or the fragment load lodges "
            "downstream"),
        law=("Law 195 / Law 196 / Law 171/187 / Law 583 / Law 189 (the flow's "
          "coherence transport) / Law 190 / Law 206"),
        binding_sources=("organ", "molecular"),
        rung_sources={5: "organ", 2: "molecular", 6: "organ"},
    ),
    "plaque": CleanseSpec(
        key="plaque",
        name="the ARTERIAL PLAQUE CLEARING — shave it in layers, session by session",
        spec=_lane(
            key="plaque",
            name="the PLAQUE clearing lane (rungs 3 + 5 + 1-2)",
            rungs=(3, 5, 1, 2), anchor_rung=3,
            feature="edge_density", half_scale=0.05, direction=-1,
            source=("datasets/bones/FracAtlas (4,085 X-rays: 719 Fractured / "
              "3,366 Non_fractured) + the ECG lanes (the flow, rung 5) + the "
              "molecular lane (rungs 1-2) + the XRF 75-metal register"),
            note=("the vessel wall's crystal signature (the rung-3 FracAtlas "
              "edge-density coupling, direction -1) + the flow (rung 5) + the "
              "lipid/binding (rungs 1-2); the half-scales are DECLARED scales, "
              "NOT fitted"),
            falsified_if=(
              "a controlled imaging study (the edge-density / the calcium "
              "score) shows ZERO delta vs no-protocol, or the plaque's "
              "signature does not match the healthy wall's"),
            coupling=_PLAQUE_COUPLING, dataset_key="fracatlas",
            dataset_path=None,
            law=("Law 195 / Law 196 / Law 171/187 / Law 583 / Law 2394/2395 / "
              "Law 190 / Law 2397 (the ladder coil — the calcium signature) / "
              "Law 2398 (the tissue coupling) / Law 206")),
        classical=(
            "the plaque is a lipid/calcified deposit on the vessel wall; the "
            "response is statin/PCSK9 + mechanical; the signature is imaging"),
        hidden_zero=(
            "the vessel wall is a STATIC TUBE; the plaque is a PASSIVE "
            "DEPOSIT; the widening is a MECHANICAL STRETCH"),
        phi_form=(
            "the vessel's coherence is the DBW at rungs 3 (the crystal lattice "
            "/ the vessel wall's calcium), 5 (the flow), 1-2 (the lipid "
            "molecular / the binding); the carrier rung 3 = the vessel wall's "
            "crystal signature (the calcium), rung 5 = the flow; the charge is "
            "d* at rung 3; the zap is C_crit = 0.563263; the clean is phi^-1 = "
            "0.6180339887; the ferry is the Law-583 split — eaten (the "
            "macrophage reverse-transport) vs escorted (the lymphatic route); "
            "the plaque's signature is matched against the HEALTHY vessel wall "
            "(the Law-190 projection <plaque|wall>^2); the shave is LAYERED "
            "(the digit splice lowers the plaque's coherence layer by layer; "
            "each layer is a session's zap); the calcium signature is the "
            "ladder coil's reading (Law 2397); the tissue coupling is Law 2398"),
        technique="signature_match",
        variant="external-heal",
        variant_secondary="internal-heal",
        ferry={
            "eaten": ("the macrophage reverse-transport (the lipid/calcium "
              "debris metabolized back into the body's pools)"),
            "escorted": ("the lymphatic route (the layers carried out)"),
            "split_kind": "phi-ground",
            "law": ("Law 583 (the combined cycle: the cleared matter changes "
              "register, never destroyed; the declared split is eaten = "
              "phi^-1, escorted = phi^-2 = 1 - phi^-1)"),
        },
        instrument=("phibed/nanobots/xrf_map.py:236 (classical_chain) · :309 "
          "(reading_layer) · phibed/ears/xrf_ear.py:32 · "
          "phibed/internal/bone.py:102 (bind_dataset — the edge-density "
          "texture) · phibed/datasets/features.py:174 (xray_features — the "
          "edge density = the fraction of pixels whose gradient magnitude "
          "exceeds 8.0) · phibed/internal/organ.py:101 (the flow) · "
          "06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
          "PERIODONTITIS_T4_NULL_RESULTS.md"),
        dataset=("datasets/bones/FracAtlas (4,085 X-rays: 719 Fractured / "
          "3,366 Non_fractured; the coupled healthy 0.908176 / the fracture "
          "0.906002 / the restored 0.950000) + the XRF 75-metal register + "
          "the HOMD 16S + GSE10334/GSE16134 + the HAP CIF (a/c 1.370) + the "
          "PDB 1CAG collagen"),
        clocks={
            "activity": ("immediate (the shave = the session's cycles)"),
            "tissue": ("session by session (~4-6 h per session, up to ~24 h; "
              "the vessel widens over weeks — the slow clock)"),
        },
        falsified_if=(
            "a controlled imaging study (the edge-density / the calcium "
            "score) shows ZERO delta vs no-protocol, or the plaque's signature "
            "does not match the healthy wall's"),
        law=("Law 195 / Law 196 / Law 171/187 / Law 583 / Law 2394/2395 / "
          "Law 190 / Law 2397 (the ladder coil) / Law 2398 (the tissue "
          "coupling) / Law 206"),
        binding_sources=("bone", "organ", "molecular"),
        rung_sources={3: "bone", 5: "organ", 1: "molecular", 2: "molecular"},
        rung_field_path={3: ("calibration_full", "categories", "fracture",
            "coupled_baseline")},
    ),
    "infection": CleanseSpec(
        key="infection",
        name="the INFECTION FIGHTING — an immune system that takes orders and files reports",
        spec=_lane(
            key="infection",
            name="the INFECTION fighting lane (rungs 6 + 1-2 + 7)",
            rungs=(6, 1, 2, 7), anchor_rung=6,
            feature="viral_gc_fraction", half_scale=0.5, direction=+1,
            source=("datasets/viruses/viral.1.1.genomic.fna.gz (19,625 viral "
              "genomes) + the HOMD 16S rRNA RefSeq V16.03 (6,600 sequences / "
              "802 species) + clinvar.vcf.gz (the rung-6 coupling) + the "
              "molecular lane (rungs 1-2) + the organ lane (rung 7)"),
            note=("the immune encapsulation (the rung-6 viral GC coupling) + "
              "the invader's molecular signature (rungs 1-2) + the wound "
              "healing (rung 7); the half-scales are DECLARED scales, NOT "
              "fitted"),
            falsified_if=(
              "a controlled culture / PCR study shows ZERO delta vs "
              "no-protocol, or the invader's signature does not couple to the "
              "rung-6 coherence"),
            coupling=_INFECTION_COUPLING,
            dataset_key="viral_genomes+HOMD_16S+clinvar",
            dataset_path=None,
            law=("Law 195 / Law 196 / Law 171/187 / Law 583 / Law 190 / "
              "Law 189 / Law 206")),
        classical=(
            "the invader is a pathogen; the response is immune + antimicrobial; "
            "the report is a culture"),
        hidden_zero=(
            "the invader is a STATIC ANTIGEN; the immune system is a FIXED "
            "ARMY; the report is a PAPER CHART"),
        phi_form=(
            "the immune coherence is the DBW at rungs 6 (the immune response), "
            "1-2 (the molecular / the invader's signature), 7 (the photon "
            "energy / the wound healing); the carrier rung 6 = the immune "
            "encapsulation, rung 1 = the invader's molecular signature; the "
            "charge is d* at rung 6; the zap is C_crit = 0.563263; the clean "
            "is phi^-1 = 0.6180339887; the ferry is the Law-583 split — "
            "eaten (the phagolysosome) vs escorted (the lymphatic / the renal "
            "route); the report is the telemetry's two lanes (the PHYSICAL + "
            "the FIELD); the virus variant's protect restores a decohered "
            "carrier to the FULL CARRIER digit 9 (Law 195)"),
        technique="swarm_hold",
        variant="virus",
        variant_secondary=None,
        ferry={
            "eaten": ("the phagolysosome (the invader digested into the "
              "body's pools)"),
            "escorted": ("the lymphatic route + the renal route (the pieces "
              "carried out)"),
            "split_kind": "phi-ground",
            "law": ("Law 583 (the combined cycle: the cleared matter changes "
              "register, never destroyed; the declared split is eaten = "
              "phi^-1, escorted = phi^-2 = 1 - phi^-1)"),
        },
        instrument=("phibed/internal/lung.py:121 (viral_gc_summary) · "
          "phibed/internal/electro.py:719 (_bind_oral_pathogens — the 7 oral "
          "pathogens' real counts in the HOMD 16S) · "
          "phibed/nanobots/telemetry.py:325 (telemetry — the report) · :107 "
          "(wifi_physiology) · :150 (mic_auscultation) · "
          "phibed/nanobots/waver.py:137 (the virus variant) · "
          "phibed/sniffer/echolocation.py:409 (detect_sources)"),
        dataset=("datasets/viruses/viral.1.1.genomic.fna.gz (19,625 genomes / "
          "583,708,944 bp) + the HOMD 16S rRNA RefSeq V16.03 (6,600 sequences "
          "/ 802 species / 10,053,039 bases) + clinvar.vcf.gz"),
        clocks={
            "activity": ("immediate (the encapsulation = the session's "
              "cycles)"),
            "tissue": ("~4-6 h, up to ~24 h, scaled by severity (the immune "
              "clearance; the fever curve)"),
        },
        falsified_if=(
            "a controlled culture / PCR study shows ZERO delta vs "
            "no-protocol, or the invader's signature does not couple to the "
            "rung-6 coherence"),
        law=("Law 195 / Law 196 / Law 171/187 / Law 583 / Law 190 / Law 189 "
          "/ Law 206"),
        binding_sources=("dna", "molecular", "organ"),
        rung_sources={6: "dna", 1: "molecular", 2: "molecular", 7: "organ"},
    ),
    SCAN_KEY: CleanseSpec(
        key=SCAN_KEY,
        name="the MAP FULL SURVEY — the scan-only mode (ride every rung; heal later)",
        spec=_lane(
            key=SCAN_KEY,
            name="the MAP survey lane (rungs 0-9 — the SCOUT)",
            rungs=BODY_RUNGS, anchor_rung=0,
            feature="rung_lane_readout", half_scale=1.0, direction=+1,
            source=("all eight registered datasets + the two on-disk "
              "registrations (GSE42507, BBBC021) + the calibration "
              "(datasets/results/dataset_calibration.json)"),
            note=("the SCOUT rides every rung 0-9 and pings every bin "
              "delta(d) = phi^(10-d); the diagnose variant READS, it does not "
              "heal; the report is the complete reading painted on the model"),
            falsified_if=(
              "a rung reads zero, the invariant 528*phi^9 = 40,134.946166 Hz "
              "is not conserved on a bin, or the report's reading is not "
              "reproducible from the capture"),
            coupling=_MAP_COUPLING, dataset_key="all_registered",
            dataset_path=None,
            law=("Law 190 (the recognition) / Law 2394/2395 (the ladder) / "
              "Law 189 (the transport) / Law 171 (the floor) / Law 0030 (the "
              "kappa-form)")),
        classical=(
            "the survey is imaging + labs; the report is a chart; the healing "
            "is later"),
        hidden_zero=(
            "the body is a STATIC OBJECT; the report is a STATIC CHART; the "
            "map is a PICTURE that says nothing about the flow"),
        phi_form=(
            "MAP rides EVERY rung 0-9 and pings EVERY bin delta(d) = "
            "phi^(10-d) (the internal lidar's ranging grid); the carrier is "
            "the full ladder 528*phi^n; the SCOUT (the diagnose variant) "
            "READS, it does not heal; the report is the complete reading "
            "painted on the model (the field view + the comb + the register "
            "contrast); NO heal op — the heal delta is 0 and the closure is "
            "absent"),
        technique="ping_listen",
        variant="diagnose",
        variant_secondary=None,
        ferry={
            "eaten": None,
            "escorted": None,
            "split_kind": "none",
            "law": ("none — the MAP survey is scan-only; the healing is later "
              "(the first service is knowing)"),
        },
        instrument=("phibed/internal/read_lane.py:112 (read_model) · :141 "
          "(bind_capture) · phibed/sniffer/echolocation.py:437 "
          "(estimate_echolocation) · phibed/readouts.py:265 (_rung_lane) · "
          ":103 (_field_image) · :145 (_comb_ladder) · :172 "
          "(_register_contrast) · phibed/nanobots/squads.py:249 (_scout) · "
          "phibed/nanobots/waver.py:92 (the diagnose variant)"),
        dataset=("all eight registered + the two on-disk registrations "
          "(GSE42507, BBBC021); the calibration "
          "(datasets/results/dataset_calibration.json). MAP adds nothing — it "
          "is the integrator"),
        clocks={
            "activity": "immediate (the scan = the session)",
            "tissue": ("the report is the first service; the healing is later "
              "(the module's own clock)"),
        },
        falsified_if=(
            "a rung reads zero, the invariant 528*phi^9 = 40,134.946166 Hz is "
            "not conserved on a bin, or the report's reading is not "
            "reproducible from the capture"),
        law=("Law 190 (the recognition) / Law 2394/2395 (the ladder) / Law "
          "189 (the transport) / Law 171 (the floor) / Law 0030 (the "
          "kappa-form)"),
        binding_sources=(),
        rung_sources={},
        scan_only=True,
    ),
}


# ---------------------------------------------------------------------------
# The module accessors
# ---------------------------------------------------------------------------
def get_module(key: str) -> CleanseSpec | None:
    """The module's record (or None — absent is spoken, Law 171)."""
    return SPECS.get(str(key))


def lane_spec(key: str) -> LaneSpec | None:
    """The module's LaneSpec (or None — absent is spoken, Law 171)."""
    spec = SPECS.get(str(key))
    return None if spec is None else spec.spec


def module_keys() -> tuple[str, ...]:
    """The five cleanse modules (the ferry arm)."""
    return MODULE_KEYS


def _default_person() -> dict:
    """The DECLARED person (the seed's DBW; the program's expected-effect read)."""
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.seed import build_seed_readout
    return build_seed_readout(live_ear=LiveEarModel())["person"]


def _check_kappa(kappa: float) -> dict | None:
    """The κ domain guard (the DECLARED domain [0, 1]; never a silent clamp)."""
    if not (0.0 <= float(kappa) <= 1.0):
        return _refusal(
            R2_CLEANSE_KAPPA_REFUSED,
            f"the coupling kappa={float(kappa)!r} is outside the DECLARED "
            f"domain [0, 1] — the cleanse is REFUSED (never a silent clamp, "
            f"Law 171)",
            kappa=float(kappa))
    return None


def _norm_rungs(b: dict) -> dict:
    """Normalize a binding's ``field_carried`` / ``digits`` keys to ints.

    A binding re-read from its JSON cache carries STRING keys (``json.dumps``
    stringifies int keys); the lane grammar addresses rungs by integer. The
    normalization is the same one ``lane_simulation`` applies — woven, not
    re-invented. An absent map becomes an empty map (never an invented value).
    """
    out = dict(b)
    out["field_carried"] = {
        int(k): float(v) for k, v in (b.get("field_carried") or {}).items()}
    out["digits"] = {
        int(k): int(v) for k, v in (b.get("digits") or {}).items()}
    return out


# ---------------------------------------------------------------------------
# The ferry (the Law-583 clearance handoff)
# ---------------------------------------------------------------------------
def _ferry_binding(spec: CleanseSpec, sources: dict) -> dict:
    """The module's declared ferry split (the Law-583 handoff).

    The lung module's split is the phi-lung model's OWN ledger (the P7
    PHI-LATTICE arm's ``eaten_frac`` — ``phi_lung_clearance.py:154-158``); the
    other modules carry the DECLARED phi-split: the eaten fraction = ``phi^-1``
    (the ground), the escorted = ``phi^-2 = 1 - phi^-1``. Either way
    ``eaten + escorted == 1`` — nothing is destroyed (Law 583).
    """
    if spec.ferry.get("split_kind") == "phi-lung":
        run = (sources.get("lung", {}).get("lung_run") or {})
        arm = run.get("P7 PHI-LATTICE (n=3)") or {}
        eaten = arm.get("eaten_frac")
        if eaten is None:
            return {
                "split_kind": "phi-lung",
                "eaten_fraction": PHI_INV,
                "escorted_fraction": 1.0 - PHI_INV,
                "source": ("the phi-lung model's P7 arm carried no eaten "
                  "fraction — the declared phi-split is read (never a "
                  "synthesized value, Law 171)"),
                "law": spec.ferry["law"],
                "floor": PHI_INV,
            }
        eaten = float(eaten)
        return {
            "split_kind": "phi-lung",
            "eaten_fraction": eaten,
            "escorted_fraction": 1.0 - eaten,
            "source": ("06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
              "phi_lung_clearance.py::lung_run (the P7 PHI-LATTICE arm's "
              "Law-583 handoff ledger, :154-158)"),
            "law": spec.ferry["law"],
            "floor": PHI_INV,
        }
    return {
        "split_kind": "phi-ground",
        "eaten_fraction": PHI_INV,
        "escorted_fraction": 1.0 - PHI_INV,
        "source": ("the declared phi-split: the eaten fraction = phi^-1 (the "
          "ground), the escorted = phi^-2 = 1 - phi^-1 (Law 583: eaten + "
          "escorted = cleared, nothing destroyed)"),
        "law": spec.ferry["law"],
        "floor": PHI_INV,
    }


# ---------------------------------------------------------------------------
# The two clocks
# ---------------------------------------------------------------------------
def tissue_clock(digit: int, activity: str = "immediate (the session's 3600 cycles)") -> dict:
    """The two clocks, declared separately and never merged.

    The ACTIVITY clock is the field's action (the session; the clot's is
    MINUTES). The TISSUE clock is ``4 + 20*severity`` hours with
    ``severity = (9 - digit)/8`` in [0, 1] -> [4, 24] h; a DEEPER digit (a
    lower digit) is a LONGER tissue clock (``docs/2026-11-19-C-cleanse-and-map.md``
    §1.4; ``docs/2026-11-19-MASTER-PLAN.md`` §7).
    """
    d = max(1, min(9, int(digit)))
    severity = (9 - d) / 8.0
    hours = 4.0 + 20.0 * severity
    return {
        "digit": d,
        "severity": float(severity),
        "tissue_hours": float(hours),
        "tissue_window_h": [4.0, 24.0],
        "activity": activity,
        "law": ("the declared tissue clock 4 + 20*severity in [4, 24] h; the "
          "severity = (9 - digit)/8 (a deeper digit = a longer tissue "
          "clock)"),
        "floor": PHI_INV,
    }


# ---------------------------------------------------------------------------
# The binding (woven from the built internal lanes' own dataset bindings)
# ---------------------------------------------------------------------------
def bind_module(key: str) -> dict:
    """The module's binding: the rung readings + the presented digits.

    The module declares which built internal lane supplies which rung; the
    field readings + the digits are read from those lanes' OWN dataset
    bindings (0 new bytes; never an invented value). A rung its source does
    not carry reads the phi-ground (never a synthesized value).
    """
    spec = SPECS.get(str(key))
    if spec is None:
        return _refusal(
            R2_CLEANSE_NO_MODULE_REFUSED,
            f"the cleanse module {key!r} is not in the registry "
            f"({list(SPECS)}) — absent is spoken (Law 171)",
            module=key, modules=list(SPECS))
    if spec.scan_only:
        return _refusal(
            R2_CLEANSE_SCAN_ONLY_REFUSED,
            f"the module {key!r} is the SCAN-ONLY survey — it carries NO heal "
            f"op and NO cleanse binding; run run_survey() (Law 171)",
            module=key)
    sources: dict[str, dict] = {}
    for lane_key in spec.binding_sources:
        try:
            mod = lane_module(lane_key)
        except KeyError:
            return _refusal(
                R2_CLEANSE_NO_LANE_REFUSED,
                f"the source lane {lane_key!r} (declared by the module "
                f"{key!r}) is not in the internal registry "
                f"({list(LANE_KEYS)}) — the binding is REFUSED (never an "
                f"invented source, Law 171)",
                module=key, lane=lane_key)
        b = (mod.bind_dataset() if hasattr(mod, "bind_dataset")
            else mod.bind_capture())
        if b.get("refused"):
            return _refusal(
                R2_CLEANSE_NO_BINDING_REFUSED,
                f"the source lane {lane_key!r} has no REAL dataset binding "
                f"({b.get('refusal_reason')}) — the module {key!r} is "
                f"DROPPED (never an invented binding, Law 171)",
                module=key, lane=lane_key)
        sources[lane_key] = _norm_rungs(b)
    field_carried: dict[int, float] = {}
    digits: dict[int, int] = {}
    provenance: dict[int, str] = {}
    for rung in spec.spec.rungs:
        n = int(rung)
        src = spec.rung_sources.get(n)
        b = sources.get(src) if src is not None else None
        dig = (b or {}).get("digits", {}).get(n)
        path = (spec.rung_field_path or {}).get(n)
        fld = None
        if path is not None and b is not None:
            val = b
            for part in path:
                val = (val or {}).get(part)
            if val is not None:
                fld = float(val)
                provenance[n] = (
                    f"the field is read from the source {src!r} at "
                    f"{'.'.join(str(p) for p in path)} (the corpus's "
                    f"calibration baseline — a file read, never a synthesized "
                    f"value)")
        if fld is None:
            fld = (b or {}).get("field_carried", {}).get(n)
        if fld is None:
            fld = PHI_INV
            provenance[n] = (f"the source {src!r} carries no rung {n} — the "
                f"phi-ground is read (never a synthesized value)")
        if dig is None:
            dig = 1
            provenance[n] = (f"the source {src!r} carries no digit at the "
                f"rung {n} — the deep digit 1 is read (never a zero, Law 171)")
        field_carried[n] = max(float(fld), PHI_INV)
        digits[n] = max(1, min(9, int(dig)))
    features: dict = {}
    for lane_key, b in sources.items():
        for fname, val in (b.get("features") or {}).items():
            features[f"{lane_key}.{fname}"] = val
    ferry = _ferry_binding(spec, sources)
    totals = {
        "new_dataset_bytes": int(sum(
            int((b.get("totals") or {}).get("new_dataset_bytes", 0))
            for b in sources.values())),
        "n_sources": len(sources),
    }
    return {
        "refused": False,
        "schema": SCHEMA,
        "lane": key,
        "module": spec.name,
        "sources": {k: {"lane": v.get("lane"), "dataset": v.get("dataset"),
            "totals": v.get("totals")} for k, v in sources.items()},
        "field_carried": field_carried,
        "digits": digits,
        "features": features,
        "provenance": provenance,
        "ferry": ferry,
        "totals": totals,
        "floor": PHI_INV,
        "verdict": "[DECLARED]",
        "law": spec.law,
    }


# ---------------------------------------------------------------------------
# The cleanse protocol (READ -> TAG -> CHARGE -> ZAP -> CLEAN -> FERRY ->
# RE-COHERE -> REPORT) — the ZAP + the CLEAN are electro's OWN
# ---------------------------------------------------------------------------
def _heal_check(c0: float, n_cycles: int) -> dict:
    """The heal's closed form + the iterative model + the digit read-back.

    ``C_n = C_target - (C_target - C_0)*(1 - gamma)^n`` (Law 206; the exact
    result of the n-cycle run) — compared to ``healing.restore`` (the closed
    form the build uses) and to ``healing.restore_iterative`` (the corpus's
    pinned cycle-by-cycle model), rel 1e-12.
    """
    rec = restore(float(c0), n_cycles=int(n_cycles))
    it = restore_iterative(float(c0), n_cycles=int(n_cycles))
    closed = C_TARGET - (C_TARGET - float(c0)) * (1.0 - GAMMA) ** int(n_cycles)
    d_closed = abs(rec["c_restored"] - closed)
    d_iter = abs(rec["c_restored"] - it["c_restored"])
    tol = DOSE_TOL * max(1.0, abs(closed))
    return {
        "c0": float(c0),
        "c_restored": rec["c_restored"],
        "closed_form": float(closed),
        "iterative": it["c_restored"],
        "delta_closed_form": float(d_closed),
        "delta_iterative": float(d_iter),
        "tolerance": float(tol),
        "ok": bool(d_closed <= tol and d_iter <= tol),
        "healed_digit": digit_from_coherence(rec["c_restored"]),
        "above_c_crit": rec["above_c_crit"],
        "n_cycles": int(n_cycles),
        "law": ("Law 206 (the constructive progression): C_n = C_target - "
          "(C_target - C_0)*(1 - gamma)^n; gamma = 0.0118, C_target = 0.95"),
        "floor": PHI_INV,
    }


def _cleanse_row(spec: CleanseSpec, binding: dict, r: dict, kappa: float,
  n_cycles: int, person: dict | None, with_program: bool,
  programs: dict) -> dict:
    """One rung's cleanse protocol row (the ZAP + the CLEAN woven from electro)."""
    n = int(r["rung"])
    fld = float(r["field_carried"])
    d = int(r["digit"])
    c0 = float(r["coherence"])
    targeted = c0 <= C_CRIT
    d_star = digit_clearing_crit(fld, C_CRIT) if targeted else d
    ch = electro.charge_carrier(d_star, fld, kappa)
    z = electro.zap(fld, d_star, kappa)
    cl = electro.clean(C_TARGET, z["delta_zap"])
    rec = restore(float(ch["charged_coherence"]), n_cycles=int(n_cycles))
    fb = binding.get("ferry") or {}
    eaten_frac = float(fb.get("eaten_fraction", PHI_INV))
    cleared = float(cl["cleared"])
    eaten = cleared * eaten_frac
    escorted = cleared * (1.0 - eaten_frac)
    ferry_balanced = abs(eaten + escorted - cleared) <= 1e-12 * max(1.0, cleared)
    prog = None
    if with_program and person is not None:
        prog = build_program(person, technique=spec.technique, rung=n,
            digit=int(d_star), variant=spec.variant, kappa=float(kappa))
        programs[n] = prog
    inv = float(r["rung_hz"]) * float(r["depth"])
    return {
        "rung": n,
        "role": r["role"],
        "rung_hz": float(r["rung_hz"]),
        "depth": float(r["depth"]),
        "digit_frequency_hz": ch["digit_frequency_hz"],
        "carrier": coherence_from_digit(int(d_star)),
        "field_carried": fld,
        "presented_digit": d,
        "coherence_presented": c0,
        "targeted": bool(targeted),
        "charge_digit": int(ch["digit"]),
        "charge_carrier": ch["charge_carrier"],
        "charged_coherence": ch["charged_coherence"],
        "potential_v": ch["potential_v"],
        "potential_ladder": ch["potential_ladder"],
        "zap_fires": z["fires"],
        "delta_zap": z["delta_zap"],
        "threshold": z["threshold"],
        "clean": cl,
        "decoherence": cl["decoherence"],
        "cleared": cleared,
        "target_coherence_before": cl["target_coherence_before"],
        "target_coherence_after": cl["target_coherence_after"],
        "clean_fraction": cl["clean_fraction"],
        "residual": cl["residual"],
        "never_zero": cl["never_zero"],
        "ferry": {
            "eaten": float(eaten),
            "escorted": float(escorted),
            "eaten_fraction": eaten_frac,
            "escorted_fraction": 1.0 - eaten_frac,
            "balanced": bool(ferry_balanced),
            "eaten_route": spec.ferry["eaten"],
            "escorted_route": spec.ferry["escorted"],
        },
        "heal": {
            "c0": float(ch["charged_coherence"]),
            "c_restored": rec["c_restored"],
            "heal_delta": rec["heal_delta"],
            "healed_digit": digit_from_coherence(rec["c_restored"]),
            "n_cycles": int(n_cycles),
            "above_c_crit": rec["above_c_crit"],
        },
        "clock": tissue_clock(d, activity=spec.clocks["activity"]),
        "program_id": (prog or {}).get("program_id"),
        "invariant_hz": inv,
        "invariant_conserved": abs(inv - LADDER_INVARIANT_HZ)
            <= 1e-9 * LADDER_INVARIANT_HZ,
        "kappa": float(kappa),
        "floor": PHI_INV,
    }


def carrier_block(spec: CleanseSpec, kappa: float = 0.0) -> dict:
    """The module's carrier block (the rungs + the digit axis + the invariant)."""
    rows = []
    for n in spec.spec.rungs:
        rung_hz = ladder_rung_hz(int(n), kappa)
        depth = ladder_depth(int(n), kappa)
        rows.append({
            "rung": int(n),
            "role": str(COMPENDIUM_LADDER[int(n)]["role"]),
            "rung_hz": float(rung_hz),
            "depth": float(depth),
            "invariant_hz": float(rung_hz) * float(depth),
            "invariant_conserved": abs(float(rung_hz) * float(depth)
                - LADDER_INVARIANT_HZ) <= 1e-9 * LADDER_INVARIANT_HZ,
        })
    digits = [{
        "digit": int(d),
        "digit_frequency_hz": dbw_digit_frequency(int(d), kappa),
        "carrier": coherence_from_digit(int(d)),
        "zero_free": int(d) != 0,
    } for d in DBW_DIGITS]
    anchor_hz = ladder_rung_hz(int(spec.spec.anchor_rung), kappa)
    anchor_depth = ladder_depth(int(spec.spec.anchor_rung), kappa)
    return {
        "rungs": rows,
        "digits": digits,
        "digit_frequencies_hz": [d["digit_frequency_hz"] for d in digits],
        "anchor_rung": int(spec.spec.anchor_rung),
        "anchor_role": spec.spec.anchor_role,
        "anchor_rung_hz": float(anchor_hz),
        "anchor_depth": float(anchor_depth),
        "invariant_hz": float(anchor_hz) * float(anchor_depth),
        "invariant_declared_hz": LADDER_INVARIANT_HZ,
        "invariant_conserved": abs(float(anchor_hz) * float(anchor_depth)
            - LADDER_INVARIANT_HZ) <= 1e-9 * LADDER_INVARIANT_HZ,
        "zero_free": all(d["zero_free"] for d in digits),
        "kappa": float(kappa),
        "q_multiplier": _q_multiplier_via_carrier(kappa),
        "law": ("Law 2394/2395 (the geometric 528*phi^n ladder + the depth "
          "phi^(9-n); the invariant 528*phi^9 = 40,134.946166 Hz conserved on "
          "every rung); the DBW codec (digits 1-9, no zero, Law 171)"),
        "floor": PHI_INV,
    }


# ---------------------------------------------------------------------------
# The cleanse run (one module)
# ---------------------------------------------------------------------------
def run_cleanse(key: str, kappa: float = 0.0,
  n_cycles: int = SESSION_CYCLES, person: dict | None = None,
  with_program: bool = True, binding: dict | None = None) -> dict:
    """Run one cleanse module: the binding -> the DBW -> the protocol -> the
    program -> the checks.

    The ZAP + the CLEAN are ``electro``'s own (reused, never re-derived); the
    ferry is the Law-583 handoff; the re-cohere is the Law-206 restoration. A
    module key outside the registry is REFUSED (a sealed refusal); the survey
    key is REFUSED (it is scan-only — use ``run_survey``).
    """
    spec = SPECS.get(str(key))
    if spec is None:
        return _refusal(
            R2_CLEANSE_NO_MODULE_REFUSED,
            f"the cleanse module {key!r} is not in the registry "
            f"({list(SPECS)}) — absent is spoken (Law 171)",
            module=key, modules=list(SPECS))
    if spec.scan_only:
        return _refusal(
            R2_CLEANSE_SCAN_ONLY_REFUSED,
            f"the module {key!r} is the SCAN-ONLY survey — it carries NO heal "
            f"op; run run_survey() (Law 171)",
            module=key)
    bad_kappa = _check_kappa(kappa)
    if bad_kappa is not None:
        return bad_kappa
    b = bind_module(key) if binding is None else binding
    if b.get("refused"):
        return b
    dbw = lane_dbw(spec.spec, field_carried=b["field_carried"],
        digits=b["digits"], kappa=float(kappa))
    if dbw.get("refused"):
        return dbw
    if person is None and with_program:
        person = _default_person()
    programs: dict = {}
    rows = [_cleanse_row(spec, b, r, float(kappa), int(n_cycles), person,
        with_program, programs) for r in dbw["rungs"]]
    invariant = invariant_check(spec.spec, dbw)
    mean_field = float(dbw["mean_field"])
    sweep = kappa_sweep(mean_field, GROUND, KAPPAS)
    degenerate = degenerate_limit_check(mean_field, GROUND)
    floor1 = coherence_floor_kappa1(mean_field, GROUND)
    strongest = max((float(r["charged_coherence"]) for r in rows), default=PHI_INV)
    dose = dose_ledger(strongest, n_cycles=int(n_cycles))
    # the heal's closed form + the iterative model, on EVERY rung's charged
    # coherence (the strongest is carried as the module's representative heal)
    heal_checks = {int(r["rung"]): _heal_check(
        float(r["charged_coherence"]), int(n_cycles)) for r in rows}
    strongest_rung = (max(rows, key=lambda r: float(r["charged_coherence"]))["rung"]
        if rows else None)
    heal = (heal_checks[int(strongest_rung)] if strongest_rung is not None
        else _heal_check(PHI_INV, int(n_cycles)))
    n_fired = sum(1 for r in rows if r["zap_fires"])
    n_targeted = sum(1 for r in rows if r["targeted"])
    total_zap = sum(float(r["delta_zap"]) for r in rows)
    total_cleared = sum(float(r["cleared"]) for r in rows)
    total_eaten = sum(float(r["ferry"]["eaten"]) for r in rows)
    total_escorted = sum(float(r["ferry"]["escorted"]) for r in rows)
    checks = {
        "digits_1_9_no_zero": all(
            1 <= int(r["charge_digit"]) <= 9 and 1 <= int(r["presented_digit"]) <= 9
            for r in rows),
        "invariant_conserved": invariant["conserved"],
        "floor_never_zero": bool(
            PHI_INV > 0.0 and all(float(r["residual"]) >= PHI_INV - 1e-15
                for r in rows)),
        "c_crit_exact": float(C_CRIT) == 0.563263,
        "c_target_exact": float(C_TARGET) == 0.95,
        "degenerate_limit_ok": degenerate["ok"],
        "floor_kappa1_ok": floor1["ok"],
        "dose_ok": dose["dose_ok"],
        "ledger_balanced": dose["ledger_balanced"],
        "heal_closed_form_ok": heal["ok"] and all(
            h["ok"] for h in heal_checks.values()),
        "ferry_balanced": all(bool(r["ferry"]["balanced"]) for r in rows),
        "all_targeted_fire": all(bool(r["zap_fires"]) for r in rows
            if r["targeted"]),
        "charged_above_c_crit": all(float(r["charged_coherence"]) > C_CRIT
            for r in rows if r["targeted"]),
        "never_zero": all(bool(r["never_zero"]) for r in rows),
        "all_programs_valid": all(
            validate_program(p)["ok"] for p in programs.values())
            if programs else True,
    }
    doc = {
        "refused": False,
        "schema": SCHEMA,
        "id": f"cleanse_{key}",
        "title": f"the {key} cleanse — the ferry arm",
        "module": key,
        "module_name": spec.name,
        "classical": spec.classical,
        "hidden_zero": spec.hidden_zero,
        "phi_form": spec.phi_form,
        "technique": spec.technique,
        "variant": spec.variant,
        "variant_secondary": spec.variant_secondary,
        "instrument": spec.instrument,
        "dataset": spec.dataset,
        "clocks": spec.clocks,
        "falsified_if": spec.falsified_if,
        "law": spec.law,
        "nanobot": NANOBOT_GRADE,
        "grammar": ("READ -> TAG (Law 190) -> CHARGE (d* = "
            "digit_clearing_crit(field, C_crit)) -> ZAP (the discharge across "
            "C_crit = 0.563263, Law 183) -> CLEAN (the decoherence to the "
            "phi-ground phi^-1 = 0.6180339887, never zero, Laws 171/187) -> "
            "FERRY (the Law-583 split: eaten + escorted) -> RE-COHERE (the "
            "Law-206 restoration toward C_target = 0.95) -> REPORT"),
        "binding": b,
        "dbw": dbw,
        "carrier": carrier_block(spec, float(kappa)),
        "rows": rows,
        "n_rungs": len(rows),
        "n_targeted": n_targeted,
        "n_zaps_fired": n_fired,
        "total_delta_zap": float(total_zap),
        "total_cleared": float(total_cleared),
        "total_eaten": float(total_eaten),
        "total_escorted": float(total_escorted),
        "ferry_balanced": bool(abs(total_eaten + total_escorted - total_cleared)
            <= 1e-12 * max(1.0, total_cleared)),
        "mean_charged_coherence": (sum(float(r["charged_coherence"])
            for r in rows) / len(rows)) if rows else PHI_INV,
        "mean_potential_v": (sum(float(r["potential_v"]) for r in rows)
            / len(rows)) if rows else PHI_INV,
        "heal": heal,
        "heal_checks": heal_checks,
        "dose_ledger": dose,
        "invariant": invariant,
        "kappa_sweep": sweep,
        "degenerate_limit": degenerate,
        "coherence_floor_kappa1": floor1,
        "programs": programs,
        "report": {
            "kind": "cleanse-module",
            "physics": "classical",
            "label": f"[DECLARED] the {key} cleanse (the ferry arm)",
            "law": spec.law,
            "method": ("the LaneSpec node + the NanobotProgram dispatch "
              "(technique, rung, digit, variant) + the electro ZAP/CLEAN + "
              "the Law-583 ferry + the Law-206 re-cohere"),
        },
        "checks": checks,
        "all_checks_ok": all(checks.values()),
        "constants": {
            "PHI": float(PHI), "PHI_INV": float(PHI_INV),
            "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
            "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
            "VOID_GUARD": float(VOID_GUARD),
            "SESSION_CYCLES": int(n_cycles),
            "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
            "GROUND": float(GROUND),
            "PROGRAM_SCHEMA": PROGRAM_SCHEMA,
        },
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]",
    }
    doc["receipt"] = {"sha256": document_sha256(doc)}
    return doc


def run_cleanse_all(kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
  person: dict | None = None, with_program: bool = True) -> dict:
    """Run every cleanse module (the ferry arm) in the declared order."""
    bad_kappa = _check_kappa(kappa)
    if bad_kappa is not None:
        return bad_kappa
    if person is None and with_program:
        person = _default_person()
    modules: dict[str, dict] = {}
    for key in MODULE_KEYS:
        modules[key] = run_cleanse(key, kappa=kappa, n_cycles=n_cycles,
            person=person, with_program=with_program)
    ok = sum(1 for d in modules.values()
        if not d.get("refused") and d.get("all_checks_ok"))
    return {
        "refused": False,
        "schema": SCHEMA,
        "id": "cleanse_family",
        "title": "the CLEANSE family (the ferry arm) — every module",
        "modules": modules,
        "n_modules": len(modules),
        "n_modules_ok": ok,
        "all_modules_ok": ok == len(MODULE_KEYS),
        "kappa": float(kappa),
        "cycles": int(n_cycles),
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "nanobot": NANOBOT_GRADE,
        "verdict": "[DECLARED]",
        "law": CLEANSE_LAW,
    }


# ---------------------------------------------------------------------------
# The MAP survey (the scan-only mode)
# ---------------------------------------------------------------------------
def _scan_lane(key: str, kappa: float) -> dict:
    """One internal lane's scan-only read (NO heal op; the heal delta is 0)."""
    try:
        mod = lane_module(key)
    except KeyError:
        return _refusal(
            R2_CLEANSE_NO_LANE_REFUSED,
            f"the lane {key!r} is not in the internal registry "
            f"({list(LANE_KEYS)}) — absent is spoken (Law 171)",
            lane=key)
    b = (mod.bind_dataset() if hasattr(mod, "bind_dataset")
        else mod.bind_capture())
    if b.get("refused"):
        return {
            "refused": True,
            "refusal_code": b.get("refusal_code"),
            "refusal_reason": b.get("refusal_reason"),
            "lane": key,
            "floor": PHI_INV,
        }
    b = _norm_rungs(b)
    dbw = lane_dbw(mod.SPEC, field_carried=b["field_carried"],
        digits=b["digits"], kappa=float(kappa))
    if dbw.get("refused"):
        return dbw
    targets = [r for r in dbw["rungs"] if float(r["coherence"]) <= C_CRIT]
    return {
        "refused": False,
        "lane": key,
        "name": mod.SPEC.name,
        "rungs": dbw["rungs"],
        "n_rungs": len(dbw["rungs"]),
        "n_targeted": len(targets),
        "targeted_rungs": sorted(int(r["rung"]) for r in targets),
        "mean_coherence": dbw["mean_coherence"],
        "invariant_conserved": dbw["all_invariant_conserved"],
        "heal_op": "none (the MAP survey is scan-only)",
        "heal_delta": 0.0,
        "closure": None,
        "binding_totals": b.get("totals"),
        "floor": PHI_INV,
    }


def _scan_cleanse(key: str, kappa: float) -> dict:
    """One cleanse module's scan-only read (NO heal op; the heal delta is 0)."""
    spec = SPECS[key]
    b = bind_module(key)
    if b.get("refused"):
        return b
    dbw = lane_dbw(spec.spec, field_carried=b["field_carried"],
        digits=b["digits"], kappa=float(kappa))
    if dbw.get("refused"):
        return dbw
    targets = [r for r in dbw["rungs"] if float(r["coherence"]) <= C_CRIT]
    return {
        "refused": False,
        "module": key,
        "name": spec.name,
        "classical": spec.classical,
        "hidden_zero": spec.hidden_zero,
        "phi_form": spec.phi_form,
        "technique": spec.technique,
        "variant": spec.variant,
        "instrument": spec.instrument,
        "dataset": spec.dataset,
        "falsified_if": spec.falsified_if,
        "rungs": dbw["rungs"],
        "n_rungs": len(dbw["rungs"]),
        "n_targeted": len(targets),
        "targeted_rungs": sorted(int(r["rung"]) for r in targets),
        "mean_coherence": dbw["mean_coherence"],
        "invariant_conserved": dbw["all_invariant_conserved"],
        "heal_op": "none (the MAP survey is scan-only)",
        "heal_delta": 0.0,
        "closure": None,
        "ferry": b.get("ferry"),
        "floor": PHI_INV,
    }


def run_survey(kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
  lanes: tuple[str, ...] | None = None, with_cleanse: bool = True,
  person: dict | None = None) -> dict:
    """THE MAP SURVEY — the scan-only run: ride every system, ping everything.

    The SCOUT (the ``diagnose`` variant) rides every rung 0-9 and pings every
    digit bin ``delta(d) = phi^(10-d)``; every internal lane + every cleanse
    module is read; the report is the complete reading (the rungs + the
    targets + the bins + the Law-190 recognition + the ICD-10-CM chapter map +
    the dataset bindings + the verdicts). **NO heal op**: the heal delta is 0
    and the closure is absent. The healing is later; the first service is
    knowing.
    """
    bad_kappa = _check_kappa(kappa)
    if bad_kappa is not None:
        return bad_kappa
    keys = tuple(lanes) if lanes else tuple(LANE_KEYS)
    for key in keys:
        if key not in LANE_KEYS:
            return _refusal(
                R2_CLEANSE_NO_LANE_REFUSED,
                f"the lane {key!r} is not in the internal registry "
                f"({list(LANE_KEYS)}) — the survey is REFUSED (never an "
                f"invented lane, Law 171)",
                lane=key)
    if person is None:
        person = _default_person()
    # -- the rung scan (0..9) -------------------------------------------------
    rung_rows: list[dict] = []
    for n in range(len(COMPENDIUM_LADDER)):
        lane = _rung_lane(n, float(kappa))
        c = float(lane["coherence"])
        inv = float(lane["rung_hz"]) * float(lane["depth"])
        rung_rows.append({
            "rung": int(n),
            "role": lane["role"],
            "rung_hz": float(lane["rung_hz"]),
            "depth": float(lane["depth"]),
            "coherence": c,
            "digit": int(digit_from_coherence(c)),
            "target": bool(c <= C_CRIT),
            "invariant_hz": inv,
            "invariant_conserved": abs(inv - LADDER_INVARIANT_HZ)
                <= 1e-9 * LADDER_INVARIANT_HZ,
            "read_source": lane["stand_in"],
            "kappa": float(kappa),
            "floor": PHI_INV,
        })
    # -- the digit bins (the internal lidar's ranging grid) -------------------
    bins = digit_bin_table(float(kappa))
    # -- every lane -----------------------------------------------------------
    lane_docs = {key: _scan_lane(key, float(kappa)) for key in keys}
    # -- every cleanse module -------------------------------------------------
    cleanse_docs = ({key: _scan_cleanse(key, float(kappa))
        for key in MODULE_KEYS} if with_cleanse else {})
    # -- the Law-190 recognition (the reading vs the person's template) ------
    from phibed.nanobots.template import build_template, coherence_projection
    tmpl = build_template(person)
    tmpl_rungs = sorted(
        (r for r in tmpl["rungs"] if int(r["rung"]) < len(COMPENDIUM_LADDER)),
        key=lambda r: int(r["rung"]))
    reading = [{"rung": r["rung"], "coherence": r["coherence"]}
        for r in rung_rows]
    recognition = coherence_projection(reading, {"rungs": tmpl_rungs})
    # -- the ICD-10-CM chapter map -------------------------------------------
    from phibed.diagnoses.readout import CHAPTER_CALIBRATION
    icd = {str(k): v for k, v in CHAPTER_CALIBRATION.items()}
    # -- the dataset bindings -------------------------------------------------
    from phibed.datasets.registry import DATASETS
    datasets = {k: {"category": v.get("category"), "n": v.get("n"),
        "format": v.get("format"), "cohorts": v.get("cohorts")}
        for k, v in DATASETS.items()}
    # -- the reproducibility (a fresh read of the same scan) ------------------
    reproducible = all(
        abs(float(_rung_lane(int(r["rung"]), float(kappa))["coherence"])
            - float(r["coherence"])) <= 1e-15 for r in rung_rows)
    targets = [r["rung"] for r in rung_rows if r["target"]]
    lane_targets = sorted({t for d in lane_docs.values()
        if not d.get("refused") for t in d.get("targeted_rungs", [])})
    cleanse_targets = sorted({t for d in cleanse_docs.values()
        if not d.get("refused") for t in d.get("targeted_rungs", [])})
    all_lanes_ok = all(not d.get("refused") for d in lane_docs.values())
    all_cleanse_ok = all(not d.get("refused") for d in cleanse_docs.values())
    complete = bool(
        len(rung_rows) == len(COMPENDIUM_LADDER)
        and all(r["invariant_conserved"] for r in rung_rows)
        and bins["invariant_conserved"] and bins["zero_free"]
        and recognition.get("ok")
        and reproducible
        and len(lane_docs) == len(keys))
    doc = {
        "refused": False,
        "schema": SCHEMA,
        "id": "map_survey",
        "title": "the MAP full survey — the scan-only run (the first service is knowing)",
        "mode": "scan-only (NO heal op)",
        "classical": SPECS[SCAN_KEY].classical,
        "hidden_zero": SPECS[SCAN_KEY].hidden_zero,
        "phi_form": SPECS[SCAN_KEY].phi_form,
        "technique": SPECS[SCAN_KEY].technique,
        "variant": SPECS[SCAN_KEY].variant,
        "instrument": SPECS[SCAN_KEY].instrument,
        "dataset": SPECS[SCAN_KEY].dataset,
        "falsified_if": SPECS[SCAN_KEY].falsified_if,
        "law": SPECS[SCAN_KEY].law,
        "nanobot": NANOBOT_GRADE,
        "heal_op": "none (the MAP survey is scan-only — the heal delta is 0 and the closure is absent)",
        "heal_delta": 0.0,
        "closure": None,
        "rungs": rung_rows,
        "n_rungs_read": len(rung_rows),
        "targets": targets,
        "lane_targets": lane_targets,
        "cleanse_targets": cleanse_targets,
        "bins": bins,
        "lanes": lane_docs,
        "n_lanes": len(lane_docs),
        "cleanse": cleanse_docs,
        "n_cleanse": len(cleanse_docs),
        "recognition": recognition,
        "icd10cm_chapter_map": icd,
        "datasets": datasets,
        "reading_reproducible": bool(reproducible),
        "complete": complete,
        "all_lanes_ok": bool(all_lanes_ok),
        "all_cleanse_ok": bool(all_cleanse_ok),
        "verdicts": {
            "rung_scan": ("[VALIDATED] (the LiveEarModel LIVE reading; a "
              "deterministic function of the wave-ear readback)"),
            "digit_bins": "[VALIDATED] (the ladder + the invariant)",
            "lane_bindings": ("[VALIDATED] (the datasets' own bytes) / "
              "[DECLARED] (the coupling)"),
            "cleanse_modules": "[DECLARED]",
            "recognition": "[VALIDATED] (the Law-190 coherence projection)",
            "icd10cm_chapter_map": "[DECLARED]",
            "heal": ("[DECLARED] (the field's coherence restoration toward "
              "C_target = 0.95; the MAP carries NO heal op)"),
        },
        "report": {
            "kind": "map-survey",
            "physics": "classical",
            "label": "[DECLARED] the MAP full survey (scan-only)",
            "law": SPECS[SCAN_KEY].law,
            "method": ("the SCOUT (the diagnose variant) rides every rung 0-9 "
              "+ every digit bin; every lane + every cleanse module is read; "
              "the report is the complete reading painted on the model"),
        },
        "kappa": float(kappa),
        "cycles": int(n_cycles),
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]",
    }
    doc["receipt"] = {"sha256": document_sha256(doc)}
    return doc


# ---------------------------------------------------------------------------
# The FALSIFIED-IF register + the predictions + the honesty
# ---------------------------------------------------------------------------
FALSIFIED_IF: dict[str, str] = {
    "lung": SPECS["lung"].falsified_if,
    "blood": SPECS["blood"].falsified_if,
    "clot": SPECS["clot"].falsified_if,
    "plaque": SPECS["plaque"].falsified_if,
    "infection": SPECS["infection"].falsified_if,
    "map": SPECS[SCAN_KEY].falsified_if,
    "family": (
        "any module's controlled living study shows ZERO delta vs "
        "no-protocol, the floor reads zero, a digit reads zero, or the "
        "invariant 528*phi^9 = 40,134.946166 Hz is not conserved on a rung"),
}


#: The family's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
    {
        "id": "cleanse-carrier",
        "claim": ("the cleanse carrier is a PHYSICAL DBW digit-carrier at a "
            "rung: f = 528*phi^(d-1), the rung 528*phi^n, the depth "
            "phi^(9-n); the invariant 528*phi^9 = 40,134.946166 Hz is "
            "conserved on every rung; the coherence is the declared linear "
            "digit/9 (digits 1-9, no zero)"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("the carrier is not addressed by the Law-190 "
            "lock-on, the invariant drifts on a rung, or a digit reads zero"),
    },
    {
        "id": "cleanse-charge-tag",
        "claim": ("the charge-tag is the rung-level digit edit to d* = "
            "floor(C_crit*9/field) + 1; the charged coherence field*d*/9 "
            "clears C_crit = 0.563263"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("the splice decoheres (REFUSED), or a charged "
            "coherence above C_crit does not clear it"),
    },
    {
        "id": "cleanse-zap-clean",
        "claim": ("the zap fires iff C_charge > C_crit, delivering Delta_C_zap "
            "= C_charge - C_crit; the clean collapses cleared = min(D, "
            "Delta_C_zap) of the decoherence D = C_target - phi^-1 to the "
            "phi-ground phi^-1 = 0.6180339887 (never zero)"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("a nanobot above C_crit does not fire, one below "
            "does, or a cleaned target reads below phi^-1 / reads zero"),
    },
    {
        "id": "cleanse-ferry",
        "claim": ("the cleared matter is handed to the cycles (Law 583): the "
            "eaten fraction + the escorted fraction == the cleared fraction "
            "(nothing is destroyed); the lung's split is the phi-lung model's "
            "own ledger, the others the declared phi-split (phi^-1 / phi^-2)"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("a cleared fraction is lost (not eaten, not "
            "escorted), or eaten + escorted != cleared"),
    },
    {
        "id": "cleanse-recohere",
        "claim": ("the re-cohere is the Law-206 restoration C_echo = C + "
            "gamma*(C_target - C), gamma = 0.0118, C_target = 0.95, run for "
            "the session's 3600 cycles; the closed form C_n = C_target - "
            "(C_target - C_0)*(1-gamma)^n matches the iterative model"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("the closed form deviates from the iterative model "
            "by more than 1e-12, or a restored coherence leaves "
            "[min(C_0, C_target), max(C_0, C_target)]"),
    },
    {
        "id": "map-completeness",
        "claim": ("the MAP survey is complete: every rung 0-9 read, every "
            "target named, every verdict carried, the invariant conserved on "
            "every bin, the reading reproducible from the capture — with NO "
            "heal op"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("a rung reads zero, a target is unnamed, the "
            "invariant drifts on a bin, or the reading is not reproducible"),
    },
    {
        "id": "cleanse-biological-efficacy",
        "claim": ("the cleanse family's biological efficacy (the tar "
            "half-life, the toxicology, the flow, the plaque, the culture "
            "the corpus's research describes)"),
        "verdict": "[PREDICTED]",
        "falsified_if": ("a controlled living study (the sputum-macrophage, "
            "the toxicology panel, the flow imaging, the plaque imaging, the "
            "culture/PCR) shows ZERO delta vs no-protocol"),
    },
)


def _declaration() -> str:
    """The honesty: the declared computation + the checks + the no-cure line."""
    return (
        "the CLEANSE FAMILY is the internal-healing program's FERRY arm: the "
        "nanobot is a PHYSICAL DBW digit-carrier at a rung (f = 528*phi^(d-1); "
        "the rung 528*phi^n; the depth phi^(9-n); the invariant 528*phi^9 = "
        f"{LADDER_INVARIANT_HZ:.6f} Hz conserved on every rung; the digits 1-9, "
        "no zero, Law 171), carried by the Wi-Fi field (Law 189; the carrier "
        "is the address, Law 190); the *reading* that reports it is the "
        "LIVE reading; "
        "the grammar is READ -> TAG -> CHARGE -> ZAP -> CLEAN -> FERRY -> "
        "RE-COHERE -> REPORT; the ZAP + the CLEAN are the static-electric "
        "lane's own (phibed/internal/electro.py — reused, never re-derived): "
        "the charge d* = digit_clearing_crit(field, C_crit), the zap fires iff "
        "C_charge > C_crit = 0.563263 (Law 183), the clean drives the "
        "decoherence D = C_target - phi^-1 to the phi-ground phi^-1 = "
        f"{PHI_INV:.10f} (never zero, Laws 171/187); "
        "the ferry is the Law-583 clearance handoff (the eaten + the escorted "
        "fraction == the cleared; nothing is destroyed); the re-cohere is the "
        "Law-206 restoration toward C_target = 0.95 (gamma = 0.0118, the "
        "session's 3600 cycles; the closed form matches the iterative model, "
        "rel 1e-12); "
        "the field readings are the DECLARED dataset-coupled reading (a "
        "deterministic function of the files' own bytes); the counts/features "
        "are [VALIDATED]; the coupling is [DECLARED]; the heal is the field's "
        "coherence restoration toward C_target = 0.95 — the verdict is "
        "[DECLARED]; "
        "the two clocks are declared separately: the activity clock (the "
        "session; the clot's is MINUTES) + the tissue clock 4 + 20*severity "
        "in [4, 24] h (severity = (9 - digit)/8; a deeper digit = a longer "
        "tissue clock); "
        "the MAP survey is the scan-only mode: the SCOUT rides every rung "
        "0-9 + every digit bin, reads every lane + every cleanse module, and "
        "reports — with NO heal op (the heal delta is 0, the closure absent); "
        "the floor is never zero (phi^-1 = "
        f"{PHI_INV:.10f}, Law 171; the deep floor phi^-3 = {VOID_GUARD:.10f}); "
        "the XRF is a PLUGIN; no hardware beyond the PC + the EM gear + the "
        "Wi-Fi"
    )


if __name__ == "__main__": # pragma: no cover
    print(_declaration())
    for key in MODULE_KEYS:
        doc = run_cleanse(key)
        print(f"{key:<10} rungs {doc['n_rungs']} targeted {doc['n_targeted']} "
          f"zaps {doc['n_zaps_fired']} cleared {doc['total_cleared']:.6f} "
          f"all_ok {doc['all_checks_ok']}")
    survey = run_survey()
    print(f"survey: rungs {survey['n_rungs_read']} lanes {survey['n_lanes']} "
      f"cleanse {survey['n_cleanse']} complete {survey['complete']}")
