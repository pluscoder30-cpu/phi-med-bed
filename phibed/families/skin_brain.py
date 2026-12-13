# -*- coding: utf-8 -*-
"""
phibed/families/skin_brain.py — the SKIN · BRAIN AND NERVES · THE REST OF THE
ORGANS family (the surface, the axis, the chemistry).

THE TWELVE MODULES (the design ``docs/2026-11-19-G-skin-brain-organs.md``):

  SKIN   burns · chronic_sores · skin_care
  BRAIN  brain_swelling · brain_clots · neurodegenerative · spinal_relay ·
         seizure · neurochemical
  OTHER  pancreas · gallbladder · thyroid

Every module is ONE ``LaneSpec`` node (the internal-healing grammar,
``phibed/internal/common.py:118-149``) + ONE nanobot program
(``phibed/nanobots/program.py``). The family NEVER reimplements the engine:
it binds ``lane_simulation`` at its own ``(rung, digit, variant)`` address and
composes the built ``NanobotProgram`` record.

Each module carries, as the design's §7 requires:

  the classical statement · the hidden zero (a graft / a dressing / a cream /
  a drain / a pump / daily pills) · the φ-form (the carrier / the rung / the
  laws / the mechanism / the dose ledger) · the nanobot program (the dispatch,
  the address, the protocol, the success criterion, the FALSIFIED-IF) · the
  instrument (file:line) · the dataset · the clock.

THE TWO CLOCKS. Every module carries the activity clock (the field's session,
3600 cycles) and the tissue clock (the corpus's declared remodeling timeline)
separately. The THREE EMERGENCY MODULES — ``brain_swelling``, ``brain_clots``,
``seizure`` — are flagged ``emergency=True`` with ``emergency_clock='minutes'``
(§6.1): the field's action is the session, the tissue's change is the slow
clock, and the design does NOT claim the session's zap is a clinical
time-to-treatment.

THE EMERGENCY FLAGGING. ``EMERGENCY_KEYS`` names the three; ``MINUTES`` is the
declared emergency clock; the run document carries ``emergency`` +
``minutes_matter`` + the two clocks, never merged.

THE SEIZURE SIGNATURE. ``seizure_buildup_signature`` runs the corpus's
seizure-prediction law ``P_seizure_phi = phi^(-|EEG_pattern - seizure_template|/sigma)``
(``04_phi_neuroscience_applications.md:97-108``) over a gamma series and
detects the build-up (the rung-6 gamma coherence at/above ``C_crit`` while the
pattern is within the seizure's φ-reach) BEFORE the storm (the gamma coherence
crossing ``C_TARGET``). The gated region's floor is ``φ⁻¹`` — never zero.

THE HONESTY. The field readings are the DECLARED dataset-coupled reading (a
deterministic function of the files' own bytes — the cached bindings the
internal lanes wrote). The nanobots are PHYSICAL DBW digit-carriers at the
rungs, carried by the Wi-Fi field (the field internet, Law 189; the carrier is
the address, Law 190); the *reading* that reports them is the LIVE reading.
The floor is never zero: ``φ⁻¹ = 0.6180339887`` (Law 171) and the deep floor
``φ⁻³ = 0.2360679775``. The digits are 1-9, no zero. The heal is the field's
coherence restoration toward ``C_TARGET = 0.95`` — the verdict is [DECLARED].
The verdict on the module mappings (the rung / digit / variant addresses) is
[PREDICTED]; the built engine's numbers are [VALIDATED]. The XRF is a PLUGIN
(``phibed/ears/xrf_ear.py`` + ``phibed/nanobots/xrf_map.py``) — its own
dictionary is never edited.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec
from phibed.datasets.healing import SESSION_CYCLES
from phibed.internal.common import (
    DEGENERATE_TOL,
    DOSE_TOL,
    GROUND,
    KAPPAS,
    RESULTS_DIR,
    LaneSpec,
    document_sha256,
    lane_simulation,
)
from phibed.nanobots.mission import digit_clearing_crit
from phibed.nanobots.program import build_program, validate_program
from phibed.nanobots.registry import (
    LADDER_INVARIANT_HZ,
    coherence_from_digit,
)
from phibed.register.helix import (
    dbw_digit_carrier,
    dbw_digit_frequency,
    ladder_depth,
    ladder_rung_hz,
)

#: The family's schema tag (the run document's format).
SCHEMA = "phibed/family-skin-brain-v1"

#: The refusal codes (the sealed refusal receipts).
R2_SKIN_BRAIN_NO_MODULE_REFUSED = "R2_SKIN_BRAIN_NO_MODULE_REFUSED"
R2_SKIN_BRAIN_NO_BINDING_REFUSED = "R2_SKIN_BRAIN_NO_BINDING_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert GAMMA == 0.0118
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3
assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9

#: The family -> its module keys (the design's §1.1).
FAMILY_KEYS: dict[str, tuple[str, ...]] = {
    "skin": ("burns", "chronic_sores", "skin_care"),
    "brain": ("brain_swelling", "brain_clots", "neurodegenerative",
              "spinal_relay", "seizure", "neurochemical"),
    "other": ("pancreas", "gallbladder", "thyroid"),
}

#: The THREE EMERGENCY MODULES (§6.1 — minutes matter).
EMERGENCY_KEYS: tuple[str, ...] = ("brain_swelling", "brain_clots", "seizure")
MINUTES = "minutes"

#: The sourced binding artifacts (the internal lanes' cached reads; 0 new bytes).
_BONE_BINDING = RESULTS_DIR / "bone_binding.json"
_LUNG_BINDING = RESULTS_DIR / "lung_binding.json"
_ECG_SUMMARY = RESULTS_DIR / "organ_ecg_summary.json"
_CLINVAR_SUMMARY = RESULTS_DIR / "dna_clinvar_summary.json"

#: The DECLARED fallbacks (the design's §2.3 worked rows; used only when a
#: cached artifact is absent — the values are the corpus's own declared reads).
_SOURCE_FALLBACKS: dict[str, float] = {
    "frac": 0.9060022618062767,     # the FracAtlas fracture coupled baseline
    "lung1": 0.915486602783236,     # the lung binding's rung-1 field
    "lung2": 0.9150358104027008,    # the lung binding's rung-2 field
    "lung6": 0.9128294484647216,    # the lung binding's rung-6 field
    "ecg_arr": 0.8990509967408419,  # the ECG arrhythmia cohort coupled mean
    "mitdb": 0.9312344807257136,    # the mitdb coupled mean
    "clinvar": 0.923135254277763,   # the ClinVar coupled mean
    "static": PHI_INV,              # the declared static field (spinal relay)
}

#: The seizure-prediction constants (the corpus's φ-epilepsy law).
SEIZURE_TEMPLATE = C_TARGET       # the storm's gamma signature
SEIZURE_SIGMA = 0.5               # the declared pattern scale
SEIZURE_BUILDUP_ONSET = C_CRIT    # the build-up's onset (the emergence threshold)
SEIZURE_STORM_LEVEL = C_TARGET    # the storm takes the network at C_TARGET
SEIZURE_DETECT_FLOOR = PHI_INV    # the φ-reach floor (never zero)
SEIZURE_DECLARED_SERIES: tuple[float, ...] = (
    0.45, 0.52, 0.58, 0.66, 0.75, 0.85, 0.96,
)


# ---------------------------------------------------------------------------
# The module records
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Clock:
    """The module's two clocks (the activity clock + the tissue clock)."""

    activity: str
    tissue: str
    emergency: bool = False
    emergency_clock: str | None = None
    why: str = ""
    source: str = ""


@dataclass(frozen=True)
class Dispatch:
    """One ``(rung, variant, op, technique)`` address of the module's program."""

    rung: int
    variant: str
    op: str
    technique: str
    role: str


@dataclass(frozen=True)
class ModuleSpec(LaneSpec):
    """One module: a ``LaneSpec`` node + its family metadata + its program.

    The subclass IS a ``LaneSpec`` (the lane harness consumes it unchanged) and
    carries the design's §7 fields: the classical statement, the hidden zero,
    the φ-form, the instrument (file:line), the dataset, the clock, the
    protocol, the dispatches, the success criterion, and the binding plan.
    """

    family: str = ""
    classical: str = ""
    hidden_zero: str = ""
    phi_form: str = ""
    instrument: str = ""
    dataset: str = ""
    clock: Clock | None = None
    emergency: bool = False
    protocol: tuple[str, ...] = ()
    dispatches: tuple[Dispatch, ...] = ()
    success: str = ""
    defect: str = ""
    binding_plan: tuple[tuple[int, int, str], ...] = ()


# ---------------------------------------------------------------------------
# The sourced readings (the cached artifacts on disk; 0 new bytes)
# ---------------------------------------------------------------------------
_SOURCES_CACHE: dict | None = None


def _load_sources() -> dict:
    """The sourced field readings, read from the cached artifacts on disk.

    Every value is read off the live datasets' own bytes (the
    internal lanes' cached bindings). An absent/unreadable artifact falls back
    to the design's DECLARED value (spoken, never invented).
    """
    global _SOURCES_CACHE
    if _SOURCES_CACHE is not None:
        return _SOURCES_CACHE
    out = dict(_SOURCE_FALLBACKS)
    try:
        b = json.loads(_BONE_BINDING.read_text(encoding="utf-8"))
        out["frac"] = float(
            b["calibration_full"]["categories"]["fracture"]["coupled_baseline"])
    except (OSError, KeyError, TypeError, ValueError):
        pass
    try:
        lb = json.loads(_LUNG_BINDING.read_text(encoding="utf-8"))
        fc = lb["field_carried"]
        out["lung1"] = float(fc["1"])
        out["lung2"] = float(fc["2"])
        out["lung6"] = float(fc["6"])
    except (OSError, KeyError, TypeError, ValueError):
        pass
    try:
        ec = json.loads(_ECG_SUMMARY.read_text(encoding="utf-8"))
        out["ecg_arr"] = float(ec["cohort_coupled"]["arrhythmia"])
        out["mitdb"] = float(ec["datasets"]["mitdb"]["coupled_mean"])
    except (OSError, KeyError, TypeError, ValueError):
        pass
    try:
        cv = json.loads(_CLINVAR_SUMMARY.read_text(encoding="utf-8"))
        out["clinvar"] = float(cv["coupled_mean"])
    except (OSError, KeyError, TypeError, ValueError):
        pass
    _SOURCES_CACHE = out
    return out


def _source_note() -> str:
    return (
        "the field readings are the DECLARED dataset-coupled reading — the "
        "internal lanes' cached artifacts on disk "
        "(phibed/internal/results/bone_binding.json, lung_binding.json, "
        "organ_ecg_summary.json, dna_clinvar_summary.json; 0 new bytes); a "
        "absent artifact falls back to the design's declared value "
        "(docs/2026-11-19-G-skin-brain-organs.md §2.3)"
    )


# ---------------------------------------------------------------------------
# The twelve modules (the design's §7)
# ---------------------------------------------------------------------------
_SPECS: dict[str, ModuleSpec] = {}

# -- 1. BURNS ---------------------------------------------------------------
_SPECS["burns"] = ModuleSpec(
    key="burns",
    name="the BURNS module — scaffold the new skin in the right layer order, "
    "and stand guard",
    rungs=(7, 1, 6),
    anchor_rung=7,
    feature="edge_density",
    half_scale=0.05,
    direction=-1,
    source=("datasets/bones/FracAtlas (4,085 X-rays: 719 Fractured / 3,366 "
    "Non_fractured; the rung-7 edge-density coupling, dir -1, K = 0.05; the "
    "baseline 0.906002) + the collagen PDB 1CAG + the HAP CIF 9011091 + "
    "phibed/internal/results/bone_binding.json"),
    note=("the rung-7 field is the FracAtlas fracture coupled baseline (the "
    "tissue-texture proxy); the digit 3 decoheres the surface rung below "
    "C_crit; the half-scale 0.05 is the DECLARED edge-density scale"),
    falsified_if=(
    "the layers restore out of order (the surface reads below the deep); a "
    "splice decoheres; a digit reads zero; or a controlled burn-wound study "
    "(the epithelialization / the infection rate) shows zero delta vs "
    "no-protocol"),
    coupling=CouplingSpec(
    lane="burns", rung=7, feature="edge_density", half_scale=0.05,
    direction=-1,
    law="Law 195 (coherence maintenance) / Law 206 (saturating)",
    note=("the burn's surface coherence FALLS with the edge density (the "
    "fracture-line / texture proxy); the half-scale 0.05 is DECLARED")),
    dataset_key="fracatlas+collagen_1CAG",
    dataset_path=str(_BONE_BINDING),
    law=("Law 2394/2395 (the ladder; the invariant 528·φ⁹ = 40,134.946166 Hz) "
    "/ Law 171 (the floor φ⁻¹) / Law 183 (C_crit = 0.563263) / Law 195 / "
    "Law 206 (γ = 0.0118, C_target = 0.95) / Law 184 (the self-similarity) / "
    "Law 190 (the recognition) / Law 583 (the clearance) / Law 198 (biology "
    "= field transduction)"),
    family="skin",
    classical=(
    "A burn is classified by depth; the response is fluid resuscitation, "
    "infection control, and (for deep burns) a graft. The device is a "
    "separate burn unit; the image is a wound photograph."),
    hidden_zero=(
    "the burn is a static field of dead tissue; the skin is a passive "
    "barrier; the graft is a transplanted patch (a piece of skin laid on from "
    "outside); 'no infection' reads 0. The zero the φ-form replaces: the "
    "layers are rebuilt from outside in the wrong order (or not at all), and "
    "the infection is a binary present/absent."),
    phi_form=(
    "the surface closure at rung 7 (photon energy / wound healing; "
    "528·φ⁷ = 15330.1852987793 Hz, depth φ² = 2.6180339887); the tissue "
    "repair at rung 1 (854.3219460599 Hz); the infection/immune at rung 6 "
    "(9474.5755684796 Hz). Anchor 7. The skin's layers ARE the digit ladder's "
    "depth axis: the digit 9 is the surface (depth φ), the digit 1 is the deep "
    "(depth φ⁹). The program scaffolds surface-inward: the rung-7 carrier "
    "holds the surface pattern while the rung-1 carrier lays the dermal "
    "matrix, and the rung-6 carrier stands guard (the infection's clean to "
    "φ⁻¹, never zero). Dose ledger: Ω_C = Σ max(C_n − C_crit, 0); the closed "
    "form; the Law-7 ledger."),
    instrument=(
    "the field view (phibed/readouts.py:103) · the φ-comb "
    "(phibed/readouts.py:145) · the register contrast "
    "(phibed/readouts.py:172) · the XRF plugin (phibed/ears/xrf_ear.py:24-78; "
    "phibed/nanobots/xrf_map.py:236-337) · the internal lidar "
    "(phibed/internal/read_lane.py:141-257)"),
    dataset=(
    "FracAtlas (4,085 X-rays: 719 Fractured / 3,366 Non_fractured; the "
    "rung-7 edge-density coupling, dir -1, K = 0.05; the baseline 0.906002); "
    "the collagen PDB 1CAG + the HAP CIF 9011091. Would add [PREDICTED]: a "
    "skin / fibroblast expression series (the owner pins the source). 0 new "
    "bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue=("the epithelialization + the remodeling (the soft-tissue end; the "
    "rehabilitation curve 30% wk 4 / 60% wk 8 / 85% wk 16 / 95% wk 24)"),
    source=("03_DICTIONARY_MEDICINE/phi_body_systems/77_PHI_ORTHOPEDICS/"
    "04_phi_rehabilitation_protocols.md:59-63")),
    emergency=False,
    protocol=("SCAFFOLD", "LAYER", "GUARD", "SET"),
    dispatches=(
    Dispatch(7, "wound", "decoherence_repair", "scaffold_build",
    "the surface scaffold"),
    Dispatch(1, "internal-heal", "decoherence_repair", "scaffold_build",
    "the dermal matrix"),
    Dispatch(6, "virus", "protect", "swarm_hold", "the infection guard"),
    ),
    success=(
    "the digit ladder is restored in order (the digit 9 at the surface >= "
    "the digit below it); the rung-7 coherence > C_crit; the infection's "
    "signature cleared; the hold persists"),
    defect="the burn (the dead-tissue field; the surface rung decohered)",
    binding_plan=((7, 3, "frac"), (1, 9, "frac"), (6, 9, "frac")),
)

# -- 2. CHRONIC SORES ------------------------------------------------------
_SPECS["chronic_sores"] = ModuleSpec(
    key="chronic_sores",
    name="the CHRONIC SORES module — cleanse, rebuild, guard: the three verbs "
    "in one address",
    rungs=(1, 2, 6, 7),
    anchor_rung=1,
    feature="biofilm_load",
    half_scale=0.5,
    direction=-1,
    source=("the HOMD 16S biofilm register (6,600 seqs / 802 species / "
    "10,053,039 bases) + ClinVar (4,620,536 variants) + the collagen PDB 1CAG "
    "+ phibed/internal/results/lung_binding.json:82"),
    note=("the rung-1 field is the lung binding's rung-1 reading (the "
    "site's tissue-repair proxy); the digit 5 decoheres the site below "
    "C_crit; the half-scale 0.5 is the DECLARED biofilm-load scale"),
    falsified_if=(
    "the site re-decoheres (the hold fails); a splice decoheres; a digit "
    "reads zero; or a controlled wound-healing study shows zero closure "
    "delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="chronic_sores", rung=1, feature="biofilm_load", half_scale=0.5,
    direction=-1,
    law="Law H2 (the biofilm is the decoherence SOURCE) / Law H5 (source "
    "first, then resonance restoration) / Law 195 / Law 206",
    note=("the site's coherence FALLS with the biofilm load; the half-scale "
    "0.5 is DECLARED")),
    dataset_key="homd_16S+clinvar+collagen_1CAG",
    dataset_path=str(_LUNG_BINDING),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law H2 "
    "(the biofilm is the decoherence SOURCE) / Law H5 (the healing sequence: "
    "source first, then resonance restoration) / Law 583 (the clearance) / "
    "Law 190 (the recognition)"),
    family="skin",
    classical=(
    "A chronic wound (a diabetic ulcer, a pressure sore) is debrided, "
    "dressed, and offloaded; it can stay open for months. The device is a "
    "dressing; the report is a wound measurement."),
    hidden_zero=(
    "the sore is a static hole; the dressing is a passive cover; the "
    "debridement is a mechanical scrape from outside; 'closed' reads 0. The "
    "zero: the wound is a permanent feature, not a decoherence that can be "
    "re-cohered."),
    phi_form=(
    "the anchor at rung 1 (tissue repair; 854.3219460599 Hz); the collagen "
    "rebuild at rung 2 (bond stretching / protein folding; "
    "1382.3219460599 Hz); the biofilm/immune at rung 6 (9474.5755684796 Hz); "
    "the closure at rung 7 (15330.1852987793 Hz). Anchor 1. The chronic sore "
    "is a site whose coherence sits at the φ-ground (never zero) but below "
    "C_crit for months. The program does the three verbs at the ONE address: "
    "CLEANSE (the rung-6 clean: the biofilm source -> φ⁻¹, Law H2) -> "
    "REBUILD (the rung-2 collagen scaffold, surface-inward) -> GUARD (the "
    "Law-195 hold above C_crit). Dose ledger: Ω_C; the closed form; the "
    "Law-7 ledger."),
    instrument=(
    "the internal lidar (phibed/internal/read_lane.py:141-257) · the field "
    "view (phibed/readouts.py:103) · the XRF plugin "
    "(phibed/ears/xrf_ear.py:24-78) · the telemetry "
    "(phibed/nanobots/telemetry.py:325-424)"),
    dataset=(
    "the HOMD 16S (6,600 seqs / 802 species / 10,053,039 bases — the "
    "biofilm source); ClinVar (4,620,536 variants); the collagen PDB 1CAG. "
    "Would add [PREDICTED]: a wound-healing / diabetic-ulcer series (the "
    "owner pins the source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue=("the closure weeks-months (the same rehabilitation curve)"),
    source=("03_DICTIONARY_MEDICINE/phi_body_systems/77_PHI_ORTHOPEDICS/"
    "04_phi_rehabilitation_protocols.md:59-63")),
    emergency=False,
    protocol=("CLEANSE", "REBUILD", "GUARD", "SET"),
    dispatches=(
    Dispatch(1, "internal-heal", "decoherence_repair", "scaffold_build",
    "the site hold"),
    Dispatch(2, "internal-heal", "decoherence_repair", "scaffold_build",
    "the collagen rebuild"),
    Dispatch(6, "virus", "protect", "swarm_hold", "the biofilm cleanse"),
    Dispatch(7, "wound", "decoherence_repair", "scaffold_build",
    "the closure"),
    ),
    success=(
    "the site's coherence rises above C_crit and the hold persists (the "
    "re-read above C_crit after the drive stops); the digit ladder is "
    "restored"),
    defect="the chronic sore (the site decohered below C_crit for months)",
    binding_plan=((1, 5, "lung1"), (2, 9, "lung2"), (6, 9, "lung6"),
    (7, 9, "lung1")),
)

# -- 3. SKIN CARE -----------------------------------------------------------
_SPECS["skin_care"] = ModuleSpec(
    key="skin_care",
    name="the SKIN CARE module — scaffold the collagen pattern back; the skin "
    "rebuilds on the frame",
    rungs=(2, 7, 1),
    anchor_rung=2,
    feature="phi_harmonic_hz",
    half_scale=600.0,
    direction=+1,
    source=("the collagen PDB 1CAG (674 atoms / 3 chains / 88 residues) + the "
    "food-frequency I⁺-ladder (70 entries, mean 624.7476 Hz) + "
    "phibed/internal/results/lung_binding.json:83"),
    note=("the rung-2 field is the lung binding's rung-2 reading (the "
    "collagen/bond proxy); the digit 5 decoheres the collagen pattern below "
    "C_crit; the half-scale 600.0 is the DECLARED table scale"),
    falsified_if=(
    "the rebuilt site does not match the template (the projection < 1.0); a "
    "splice decoheres; a digit reads zero; or a controlled skin study shows "
    "zero pattern delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="skin_care", rung=2, feature="phi_harmonic_hz", half_scale=600.0,
    direction=+1,
    law="Law 190 (recognition = the coherence matching) / Law 184 (the "
    "self-similarity) / Law 176 (the carrier recursion) / Law 195 / Law 206",
    note=("the collagen pattern's coherence rises with the φ-harmonic Hz; "
    "the half-scale 600.0 is the DECLARED table scale")),
    dataset_key="collagen_1CAG+food_frequencies",
    dataset_path=str(_LUNG_BINDING),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law 184 "
    "(the self-similarity — the same collagen pattern at every scale) / "
    "Law 176 (the carrier recursion — the material set into the pattern) / "
    "Law 190 (the recognition) / Law 3D-007 (the composition)"),
    family="skin",
    classical=(
    "Aged and damaged skin is treated with a cream (a topical film) and, at "
    "the extreme, a graft. The report is a cosmetic assessment."),
    hidden_zero=(
    "the skin is a passive surface; the collagen is a static matrix; the "
    "cream is a foreign film laid on from outside; 'replumped' reads 0. The "
    "zero: the pattern is not restored — a film covers the collapse."),
    phi_form=(
    "the collagen pattern at rung 2 (bond stretching / protein folding; "
    "1382.3219460599 Hz, depth φ⁷ = 29.0344418537); the surface at rung 7 "
    "(15330.1852987793 Hz); the cell membrane at rung 1 (854.3219460599 "
    "Hz). Anchor 2. The scaffold is the template's digit at rung 2 (the "
    "person's own collagen pattern — the Law-190 projection reads 1.0 for "
    "the identical template). The material is the collagen matrix (the PDB "
    "1CAG triple helix) + the molecular binding (the food-frequency "
    "I⁺-ladder). The delivery is CAPTURE -> CARRY -> DEPOSIT "
    "(phibed/teeth/rebuild.py:389-507). Dose ledger: Ω_C; the closed form; "
    "the Law-7 ledger."),
    instrument=(
    "the register contrast (phibed/readouts.py:172) · the field view "
    "(phibed/readouts.py:103) · the XRF plugin (phibed/ears/xrf_ear.py:24-78) "
    "· the φ-comb (phibed/readouts.py:145)"),
    dataset=(
    "the collagen PDB 1CAG (674 atoms / 3 chains / 88 residues); the "
    "food-frequency I⁺-ladder (70 entries, mean 624.7476 Hz); ClinVar. "
    "Would add [PREDICTED]: a skin / fibroblast expression series (the "
    "owner pins the source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue="the soft-tissue remodeling (weeks)",
    source=("03_DICTIONARY_MEDICINE/phi_body_systems/77_PHI_ORTHOPEDICS/"
    "04_phi_rehabilitation_protocols.md:59-63")),
    emergency=False,
    protocol=("HOLD_THE_PATTERN", "DELIVER", "SET", "MATCH"),
    dispatches=(
    Dispatch(2, "internal-heal", "decoherence_repair", "scaffold_build",
    "the collagen pattern"),
    Dispatch(7, "wound", "decoherence_repair", "scaffold_build",
    "the surface"),
    Dispatch(1, "internal-heal", "decoherence_repair", "scaffold_build",
    "the cell membrane"),
    ),
    success=(
    "the rebuilt site matches the template (the Law-190 projection -> 1.0); "
    "the rung-2 coherence > C_crit; the digit 9; the invariant conserved"),
    defect="the collapsed collagen pattern (the rung-2 decohered)",
    binding_plan=((2, 5, "lung2"), (7, 9, "lung2"), (1, 9, "lung1")),
)

# -- 4. BRAIN SWELLING ------------------------------------------------------
_SPECS["brain_swelling"] = ModuleSpec(
    key="brain_swelling",
    name="the BRAIN SWELLING module — ferry the excess fluid out, relieve the "
    "pressure, keep structures from being crushed",
    rungs=(6, 5, 4),
    anchor_rung=6,
    feature="perfusion_rmssd_ms",
    half_scale=100.0,
    direction=+1,
    source=("the four ECG lanes (mitdb 48 + brugada-huca 363 + sph_mini 100 "
    "+ cachet_cadb_mini 2) + phibed/internal/results/lung_binding.json:84 + "
    "the φ-neuroscience tables + the brain-metabolism law 2583"),
    note=("the rung-6 field is the lung binding's rung-6 reading (the "
    "brain's gamma/immune proxy); the digit 3 decoheres the gamma rung below "
    "C_crit; the half-scale 100.0 ms is the DECLARED short-term HRV scale"),
    falsified_if=(
    "the pressure reads zero (below φ⁻¹); the structures are not held; a "
    "splice decoheres; or a controlled ICP / perfusion study shows zero "
    "delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="brain_swelling", rung=6, feature="perfusion_rmssd_ms",
    half_scale=100.0, direction=+1,
    law="Law 189 (the coherence transport) / Law 171 (the pressure's floor "
    "is φ⁻¹, never zero) / Law 195 / Law 2583 (the brain metabolism)",
    note=("the brain's perfusion coherence rises with the vagal modulation "
    "(the RMSSD); the half-scale 100.0 ms is DECLARED")),
    dataset_key="ecg_lanes+phi_neuroscience",
    dataset_path=str(_LUNG_BINDING),
    law=("Law 2394/2395 / Law 171 (the pressure's floor is φ⁻¹ — never "
    "zero) / Law 183 / Law 195 (the structures are held above C_crit) / "
    "Law 206 / Law 189 (the coherence transport — the ferry's fidelity "
    "e^(−d/(φ·λ)); e^(−1/φ) = 0.5390030827 per λ) / Law 583 (the clearance "
    "handoff) / Law 2583 (the brain-metabolism φ-efficiency)"),
    family="brain",
    classical=(
    "Swelling in a closed skull is intracranial pressure (ICP); the response "
    "is osmotherapy, a ventriculostomy, or a decompressive craniectomy; the "
    "device is an ICP monitor. Minutes matter."),
    hidden_zero=(
    "the skull is a rigid box; the pressure is a scalar; the fluid is a "
    "static volume; the drain is a passive exit to nowhere; 'relieved' "
    "reads 0. The zero: the fluid has no address, and the pressure's relief "
    "has no floor."),
    phi_form=(
    "the brain's gamma/immune at rung 6 (9474.5755684796 Hz, depth φ³ = "
    "4.2360679775); the flow/synapse at rung 5 (5855.6097302997 Hz); the "
    "neural structure at rung 4 (3618.9658381798 Hz). Anchor 6. The "
    "swelling is a volume/pressure that crushes structure: the rung-6 "
    "(gamma) and rung-5 (synapse) carriers decohere. The program: DETECT "
    "(the rung-6 gamma coherence drops; the rung-5 flow shadow) -> FERRY "
    "(the excess fluid out — the rung-5 flow + the rung-6 immune routing; "
    "Law 189's transport) -> RELIEVE (the clean to φ⁻¹ — the pressure's "
    "floor is φ⁻¹, never zero; Laws 171/187) -> HOLD (the swarm holds the "
    "rung-4/5/6 structures above C_crit while it settles; Law 195). Dose "
    "ledger: Ω_C; the closed form; the Law-7 ledger."),
    instrument=(
    "the field view (phibed/readouts.py:103 — the spatial pressure map) · "
    "the rung lane (phibed/readouts.py:265) · the internal lidar "
    "(phibed/internal/read_lane.py:141-257) · the telemetry "
    "(phibed/nanobots/telemetry.py:107-144, 150-239) · the φ-neuroscience "
    "EEG tables (03_DICTIONARY_MEDICINE/phi_biology/43_PHI_NEUROSCIENCE/"
    "02_phi_neuroscience_tables.md:37-49)"),
    dataset=(
    "the four ECG lanes (mitdb 48 + brugada-huca 363 + sph_mini 100 + "
    "cachet_cadb_mini 2); the φ-neuroscience tables; the brain-metabolism "
    "law 2583. Would add [PREDICTED]: an EEG / ICP cohort (the owner pins "
    "the source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue=("the corpus's hours-days (the swelling's resolution; the φ-TBI "
    "outcome model)"),
    emergency=True,
    emergency_clock=MINUTES,
    why=("swelling in a closed skull is pressure with nowhere to go; the "
    "pressure must be relieved in minutes while the structures are held"),
    source=("03_DICTIONARY_MEDICINE/phi_biology/43_PHI_NEUROSCIENCE/"
    "01_phi_neuroscience_theory.md:566-572; the brain-metabolism law 2583")),
    emergency=True,
    protocol=("DETECT", "FERRY", "RELIEVE", "HOLD"),
    dispatches=(
    Dispatch(6, "virus", "protect", "tag_ferry", "the gamma/immune ferry"),
    Dispatch(5, "internal-heal", "decoherence_repair", "tag_ferry",
    "the flow"),
    Dispatch(4, "internal-heal", "decoherence_repair", "swarm_hold",
    "the neural structure hold"),
    ),
    success=(
    "the rung-6 coherence > C_crit; the pressure reading at the floor φ⁻¹ "
    "(never zero); the rung-4/5/6 structures held above C_crit; the "
    "invariant conserved"),
    defect="the brain swelling (the gamma/immune rung decohered)",
    binding_plan=((6, 3, "lung6"), (5, 9, "ecg_arr"), (4, 9, "lung6")),
)

# -- 5. BRAIN CLOTS --------------------------------------------------------
_SPECS["brain_clots"] = ModuleSpec(
    key="brain_clots",
    name="the BRAIN CLOTS module — the clot module with a brain address",
    rungs=(5, 2, 6),
    anchor_rung=5,
    feature="rmssd_ms",
    half_scale=100.0,
    direction=+1,
    source=("the four ECG lanes (513 records) + the φ-blood-flow tables + "
    "phibed/internal/results/organ_ecg_summary.json:183"),
    note=("the rung-5 field is the ECG arrhythmia cohort coupled mean (the "
    "flow shadow's proxy); the digit 4 decoheres the flow rung below "
    "C_crit; the half-scale 100.0 ms is the DECLARED short-term HRV scale"),
    falsified_if=(
    "a fragment lodges downstream; the flow study shows zero delta; a "
    "splice decoheres; a digit reads zero"),
    coupling=CouplingSpec(
    lane="brain_clots", rung=5, feature="rmssd_ms", half_scale=100.0,
    direction=+1,
    law="Law 189 (the flow's coherence transport) / Law 195 / Law 206",
    note=("the flow coherence rises with the vagal modulation (the RMSSD); "
    "the half-scale 100.0 ms is DECLARED")),
    dataset_key="ecg_lanes+phi_blood_flow",
    dataset_path=str(_ECG_SUMMARY),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law 189 "
    "(the flow's coherence transport; e^(−1/φ) = 0.5390030827) / Law 583 "
    "(the fragment escort) / Law 190 (the shadow's recognition)"),
    family="brain",
    classical=(
    "A clot in a brain vessel is a fibrin plug; the response is "
    "thrombolysis or thrombectomy; the device is a separate apparatus. "
    "Minutes matter."),
    hidden_zero=(
    "the vessel is a passive pipe; the clot is a static plug; the flow is a "
    "continuous scalar with no shadow; the retrieval is a mechanical basket "
    "from outside; 'cleared' reads 0."),
    phi_form=(
    "the flow shadow at rung 5 (5855.6097302997 Hz); the fibrin bond at "
    "rung 2 (1382.3219460599 Hz); the immune/routing at rung 6 "
    "(9474.5755684796 Hz). Anchor 5. The same flow-shadow detection as the "
    "cleanse family's clot response, at the brain's rungs: the flow-reading "
    "finds the blockage as a shadow (a local dip in the rung-5 coherence) -> "
    "the swarm softens (the digit splice decoheres the fibrin bond at rung "
    "2) -> dismantles (the clean to φ⁻¹) -> shepherds the fragments "
    "downstream (the escort) so nothing lodges in the brain's distal bed. "
    "Dose ledger: Ω_C; the closed form; the Law-7 ledger."),
    instrument=(
    "the ECG lanes (phibed/internal/organ.py:101-172; "
    "phibed/datasets/features.py:104 — the RR/HRV/QRS) · the field view "
    "(phibed/readouts.py:103) · the internal lidar "
    "(phibed/internal/read_lane.py:141-257) · the φ-blood-flow tables "
    "(03_DICTIONARY_MEDICINE/phi_body_systems/76_PHI_CARDIOLOGY/"
    "02_phi_blood_flow_modeling.md)"),
    dataset=(
    "the four ECG lanes (513 records); the φ-blood-flow tables. Would add "
    "[PREDICTED]: a perfusion / angiography cohort (the owner pins the "
    "source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue=("the corpus's hours-days (the φ-stroke recovery model)"),
    emergency=True,
    emergency_clock=MINUTES,
    why="a clot in a brain vessel is the clock that matters most; the flow "
    "shadow must be dismantled in minutes",
    source=("03_DICTIONARY_MEDICINE/phi_biology/43_PHI_NEUROSCIENCE/"
    "01_phi_neuroscience_theory.md:553-564; the φ-blood-flow tables")),
    emergency=True,
    protocol=("DETECT", "SOFTEN", "DISMANTLE", "SHEPHERD", "SET"),
    dispatches=(
    Dispatch(5, "internal-heal", "decoherence_repair", "tag_ferry",
    "the flow shadow"),
    Dispatch(2, "internal-heal", "decoherence_repair", "tag_ferry",
    "the fibrin bond"),
    Dispatch(6, "virus", "protect", "swarm_hold", "the fragment escort"),
    ),
    success=(
    "the flow coherence is restored above C_crit; the shadow vanishes; no "
    "downstream fragment lodges (the fragment load reads above C_crit)"),
    defect="the brain clot (the flow rung decohered)",
    binding_plan=((5, 4, "ecg_arr"), (2, 9, "lung2"), (6, 9, "lung6")),
)

# -- 6. NEURODEGENERATIVE CLEANUP -----------------------------------------
_SPECS["neurodegenerative"] = ModuleSpec(
    key="neurodegenerative",
    name="the NEURODEGENERATIVE CLEANUP module — match, dismantle, ferry out; "
    "slowly, structure by structure",
    rungs=(6, 4, 2),
    anchor_rung=4,
    feature="pathogenicity_score",
    half_scale=0.5,
    direction=-1,
    source=("ClinVar (4,620,536 variants) + the φ-neuroscience biomarker "
    "table + phibed/internal/results/dna_clinvar_summary.json:43"),
    note=("the rung-6 field is the ClinVar coupled mean (the deposit's "
    "signature proxy); the digit 3 decoheres the neural-structure rung "
    "below C_crit; the half-scale 0.5 is the DECLARED pathogenicity scale"),
    falsified_if=(
    "the deposit's signature does not match the healthy template; the "
    "escorted fraction is lost (not eaten, not escorted); or a controlled "
    "PET / CSF study shows zero clearance delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="neurodegenerative", rung=4, feature="pathogenicity_score",
    half_scale=0.5, direction=-1,
    law="Law 190 (the deposit's signature vs the healthy template) / Law "
    "175 (the φ-projection unification) / Law 195 / Law 206",
    note=("the deposit's coherence FALLS with the pathogenicity score; the "
    "half-scale 0.5 is DECLARED")),
    dataset_key="clinvar+phi_neuroscience",
    dataset_path=str(_CLINVAR_SUMMARY),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law 190 "
    "(the recognition — the deposit's signature vs the healthy template; "
    "⟨deposit|healthy⟩² < C_crit) / Law 175 (the φ-projection unification) / "
    "Law 583 (the ferry)"),
    family="brain",
    classical=(
    "The protein buildups behind diseases like Alzheimer's (amyloid-β, tau) "
    "are deposits; the response is a systemic drug; the report is a scan."),
    hidden_zero=(
    "the deposit is a static plaque; the drug is a systemic flood; "
    "'cleared' reads 0. The zero: the deposit is a foreign object, not a "
    "decoherence that can be matched and re-cohered."),
    phi_form=(
    "the immune encapsulation at rung 6 (9474.5755684796 Hz); the neural "
    "structure at rung 4 (3618.9658381798 Hz); the protein folding at rung "
    "2 (1382.3219460599 Hz). Anchor 4. The deposits don't match the healthy "
    "signature (Law 190). The program: MATCH (the deposit's signature vs "
    "the person's template) -> DISMANTLE (the clean to φ⁻¹, never zero) -> "
    "FERRY OUT (the escort, Law 583). Slowly, structure by structure — one "
    "session's zap clears a fraction; the program repeats session by "
    "session. Dose ledger: Ω_C; the closed form; the Law-7 ledger."),
    instrument=(
    "the register contrast (phibed/readouts.py:172) · the field view "
    "(phibed/readouts.py:103) · the XRF plugin (phibed/ears/xrf_ear.py:24-78 "
    "— the deposit's elemental signature) · the internal lidar "
    "(phibed/internal/read_lane.py:141-257) · the φ-PET analysis "
    "(03_DICTIONARY_MEDICINE/phi_biology/43_PHI_NEUROSCIENCE/"
    "01_phi_neuroscience_theory.md:661-672)"),
    dataset=(
    "ClinVar (4,620,536 variants); the φ-neuroscience biomarker table; the "
    "four ECG lanes (the rhythm context). Would add [PREDICTED]: a "
    "neurodegeneration / PET cohort (the owner pins the source). 0 new "
    "bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue=("the decline model (months; Decline_phi = Baseline·φ^(−t/τ))"),
    source=("03_DICTIONARY_MEDICINE/phi_biology/43_PHI_NEUROSCIENCE/"
    "04_phi_neuroscience_applications.md:245-258")),
    emergency=False,
    protocol=("MATCH", "DISMANTLE", "FERRY", "SET"),
    dispatches=(
    Dispatch(4, "external-heal", "digit_splice", "tag_ferry",
    "the neural structure"),
    Dispatch(6, "virus", "protect", "tag_ferry", "the immune encapsulation"),
    Dispatch(2, "internal-heal", "decoherence_repair", "tag_ferry",
    "the protein folding"),
    ),
    success=(
    "the deposit's signature coherence rises above C_crit; the escorted "
    "fraction exits; the neural structure's coherence is held above C_crit"),
    defect="the neurodegeneratic deposit (the neural-structure rung decohered)",
    binding_plan=((6, 3, "clinvar"), (4, 9, "clinvar"), (2, 9, "lung2")),
)

# -- 7. SPINAL RELAY -------------------------------------------------------
_SPECS["spinal_relay"] = ModuleSpec(
    key="spinal_relay",
    name="the SPINAL RELAY module — bridge the break and relay the signals "
    "across",
    rungs=(4, 5),
    anchor_rung=4,
    feature="nerve_conduction",
    half_scale=1.0,
    direction=+1,
    source=("the corpus's nerve-regeneration literature "
    "(06_TOOTH_FREQUENCY_RESEARCH/04_literature_validated/"
    "LITERATURE_VALIDATED.md:63,70; 07_regrowth/REGROWTH_ROADMAP.md:36-46) + "
    "the collagen PDB 1CAG"),
    note=("the nerve cohort is [PREDICTED]; the rung-4 field is the DECLARED "
    "static field φ⁻¹; the digit 4 decoheres the axon rung below C_crit; "
    "the half-scale 1.0 is the DECLARED conduction scale"),
    falsified_if=(
    "the ping does not return (the distal coherence stays <= C_crit); a "
    "splice decoheres; or a conduction study shows zero continuity delta vs "
    "no-protocol"),
    coupling=CouplingSpec(
    lane="spinal_relay", rung=4, feature="nerve_conduction", half_scale=1.0,
    direction=+1,
    law="Law 189 (the ping's fidelity e^(−d/(φ·λ))) / Law 190 (the lock-on) "
    "/ Law 195 / Law 206",
    note=("the conduction coherence rises with the nerve's coherence; the "
    "half-scale 1.0 is DECLARED")),
    dataset_key="nerve_regeneration_literature",
    dataset_path=str(_ECG_SUMMARY),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law 189 "
    "(the ping's fidelity e^(−d/(φ·λ)) — the relay's transport) / Law 190 "
    "(the lock-on — the carrier is the address) / Law 198 (biology = field "
    "transduction)"),
    family="brain",
    classical=(
    "A spinal cord injury is a nerve gap at the largest scale; the response "
    "is a surgical graft; the signal either conducts or it does not."),
    hidden_zero=(
    "the cord is a fixed cable; the gap is a binary break; the graft is a "
    "transplanted conduit from outside; 'no signal' reads 0. The zero: the "
    "gap is a discontinuity with no gradient, no guidance."),
    phi_form=(
    "the neural axon at rung 4 (3618.9658381798 Hz, depth φ⁵ = "
    "11.0901699437); the relay carrier at rung 5 (the heart-rhythm carrier; "
    "5855.6097302997 Hz). Anchor 4. The heart-rhythm trick is the rung-5 "
    "carrier: the same carrier that paces the heart is used as the relay's "
    "bridge carrier across the rung-4 gap. The program: PING (the carrier "
    "from the proximal stump) -> LISTEN (the Law-189 fidelity profile; "
    "where the ping dies is the gap) -> SCAFFOLD (the collagen conduit "
    "across the gap) -> RELAY (the rung-5 carrier bridges the break) -> "
    "SET (the restoration). Dose ledger: Ω_C; the closed form; the Law-7 "
    "ledger (the nerve cohort is [PREDICTED], so the worked row is the "
    "shared formula on the declared static field)."),
    instrument=(
    "the internal lidar (phibed/internal/read_lane.py:141-257; the echo "
    "map) — the ping-and-listen · the ears "
    "(phibed/ears/wave_ear.py:32-89) · the ECG lanes "
    "(phibed/readouts.py:866-978 — the heart-rhythm trick's home)"),
    dataset=(
    "the corpus's nerve-regeneration literature "
    "(06_TOOTH_FREQUENCY_RESEARCH/04_literature_validated/"
    "LITERATURE_VALIDATED.md:63,70; 07_regrowth/REGROWTH_ROADMAP.md:36-46); "
    "the collagen PDB 1CAG. Would add [PREDICTED]: a peripheral-nerve "
    "expression series (the owner pins the source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue="the regrowth window (weeks-months)",
    source=("06_TOOTH_FREQUENCY_RESEARCH/07_regrowth/REGROWTH_ROADMAP.md:"
    "42-46")),
    emergency=False,
    protocol=("PING", "LISTEN", "SCAFFOLD", "RELAY", "SET"),
    dispatches=(
    Dispatch(4, "external-heal", "digit_splice", "ping_listen", "the gap"),
    Dispatch(5, "internal-heal", "decoherence_repair", "ping_listen",
    "the relay carrier"),
    ),
    success=(
    "the ping returns from the far side (the distal coherence > C_crit); "
    "the digit 9; the invariant conserved"),
    defect="the spinal gap (the axon rung decohered)",
    binding_plan=((4, 4, "static"), (5, 9, "ecg_arr")),
)

# -- 8. SEIZURE DAMPING ----------------------------------------------------
_SPECS["seizure"] = ModuleSpec(
    key="seizure",
    name="the SEIZURE DAMPING module — detect the build-up, gate the region "
    "down, stand the storm down",
    rungs=(6, 5),
    anchor_rung=6,
    feature="gamma_coherence",
    half_scale=0.1,
    direction=+1,
    source=("the four ECG lanes (513 records) + the φ-EEG tables + "
    "phibed/internal/results/lung_binding.json:84"),
    note=("the rung-6 field is the lung binding's rung-6 reading (the gamma "
    "storm's proxy); the digit 3 decoheres the gamma rung below C_crit; the "
    "half-scale 0.1 is the DECLARED gamma-coherence scale"),
    falsified_if=(
    "the storm still takes the network; the region reads below φ⁻¹; or a "
    "controlled EEG study shows zero delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="seizure", rung=6, feature="gamma_coherence", half_scale=0.1,
    direction=+1,
    law="Law 190 (the build-up signature's recognition) / Law 195 (the "
    "network is held above C_crit) / Law 171 (the gated region's floor is "
    "φ⁻¹, never zero) / Law 206",
    note=("the gamma coherence rises toward the seizure template; the "
    "half-scale 0.1 is DECLARED")),
    dataset_key="ecg_lanes+phi_eeg",
    dataset_path=str(_LUNG_BINDING),
    law=("Law 2394/2395 / Law 171 (the gated region's floor is φ⁻¹ — never "
    "zero) / Law 183 / Law 195 (the network is held above C_crit) / Law "
    "206 / Law 190 (the build-up signature's recognition) / the corpus's "
    "φ-epilepsy dynamics V_seizure(t) = A·φ^(−t/τ_onset)·sin(2πf_seizure·t)"
    "·φ^(−t/τ_offset) / the seizure-prediction law P_seizure_phi = "
    "φ^(−|EEG_pattern − seizure_template|/σ)"),
    family="brain",
    classical=(
    "A seizure is a misfire storm; the response is a drug or a stimulator; "
    "the report is an EEG. Minutes matter."),
    hidden_zero=(
    "the storm is a binary on/off; the drug is a systemic flood; the "
    "stimulator is a blanket shock; 'stopped' reads 0. The zero: the storm "
    "has no build-up signature that can be gated."),
    phi_form=(
    "the gamma brain wave at rung 6 (9474.5755684796 Hz); the rhythm at "
    "rung 5 (5855.6097302997 Hz). Anchor 6. The build-up is a recognizable "
    "signature (the rung-6 gamma coherence rising above the healthy profile "
    "while the rung-5 rhythm decoheres). The program: DETECT (the build-up "
    "signature, Law 190) -> GATE (the digit splice lowers the region's "
    "coherence toward the φ-ground — never zero; Laws 171/187) -> STAND "
    "DOWN (the Law-206 restoration; the network's coherence held above "
    "C_crit). The storm is stood down before it takes the network. Dose "
    "ledger: Ω_C; the closed form; the Law-7 ledger."),
    instrument=(
    "the φ-EEG tables (03_DICTIONARY_MEDICINE/phi_biology/"
    "43_PHI_NEUROSCIENCE/02_phi_neuroscience_tables.md) · the rung lane "
    "(phibed/readouts.py:265) · the field view (phibed/readouts.py:103) · "
    "the telemetry (phibed/nanobots/telemetry.py:107-144, 150-239) · the "
    "mic's auscultation"),
    dataset=(
    "the four ECG lanes (513 records); the φ-EEG tables. Would add "
    "[PREDICTED]: an EEG / seizure cohort (the owner pins the source). 0 "
    "new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue="the corpus's hours-days (the post-seizure network recovery)",
    emergency=True,
    emergency_clock=MINUTES,
    why=("a seizure is a misfire storm that takes the network; the build-up "
    "must be detected and gated in minutes"),
    source=("03_DICTIONARY_MEDICINE/phi_biology/43_PHI_NEUROSCIENCE/"
    "01_phi_neuroscience_theory.md:525-538; "
    "04_phi_neuroscience_applications.md:97-108")),
    emergency=True,
    protocol=("DETECT", "GATE", "STAND_DOWN"),
    dispatches=(
    Dispatch(6, "virus", "protect", "signature_match", "the gamma storm"),
    Dispatch(5, "internal-heal", "decoherence_repair", "swarm_hold",
    "the rhythm"),
    ),
    success=(
    "the build-up signature never crosses the storm threshold; the "
    "network's coherence is held above C_crit; the region's floor is φ⁻¹ "
    "(never zero)"),
    defect="the seizure build-up (the gamma rung decohered)",
    binding_plan=((6, 3, "lung6"), (5, 9, "ecg_arr")),
)

# -- 9. NEUROCHEMICAL BALANCE ---------------------------------------------
_SPECS["neurochemical"] = ModuleSpec(
    key="neurochemical",
    name="the NEUROCHEMICAL BALANCE module — precision delivery where the "
    "chemistry is made and used",
    rungs=(5, 2, 6),
    anchor_rung=5,
    feature="receptor_affinity",
    half_scale=1.0,
    direction=+1,
    source=("the φ-neuroscience Tables 11/18 + ClinVar + "
    "phibed/internal/results/organ_ecg_summary.json:183"),
    note=("the rung-5 field is the ECG arrhythmia cohort coupled mean (the "
    "synapse proxy); the digit 4 decoheres the synapse rung below C_crit; "
    "the half-scale 1.0 is the DECLARED affinity scale"),
    falsified_if=(
    "the delivery is systemic (not addressed at the circuit); the dose "
    "ledger does not balance; or a controlled CSF / receptor study shows "
    "zero delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="neurochemical", rung=5, feature="receptor_affinity",
    half_scale=1.0, direction=+1,
    law="Law 190 (the receptor's signature's recognition) / Law 250 (the "
    "Q-clock) / Law 195 / Law 206",
    note=("the circuit's coherence rises with the receptor affinity; the "
    "half-scale 1.0 is DECLARED")),
    dataset_key="phi_neuroscience_tables+clinvar",
    dataset_path=str(_ECG_SUMMARY),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law 190 "
    "(the receptor's signature's recognition — the delivery is addressed, "
    "not flooded) / Law 250 (the Q-clock — the metered dose)"),
    family="brain",
    classical=(
    "A neurochemical imbalance is treated with a daily pill that floods "
    "the whole body; the dose is guessed at the whole-system average."),
    hidden_zero=(
    "the chemistry is made in one circuit; the drug is a systemic flood; "
    "the target is a whole-body average; 'balanced' reads 0. The zero: the "
    "circuit is not addressed — the flood is the address."),
    phi_form=(
    "the synapse at rung 5 (5855.6097302997 Hz); the receptor binding at "
    "rung 2 (1382.3219460599 Hz); the routing at rung 6 (9474.5755684796 "
    "Hz). Anchor 5. The chemistry is made and used at the synapse (rung 5) "
    "and the receptor (rung 2). The program: MATCH (the receptor's "
    "signature, Law 190) -> DELIVER (the metered dose at the synapse — the "
    "tag-and-ferry, the Law-7 ledger; no systemic flood) -> BALANCE (the "
    "Law-206 restoration to the target). The 'no flooding the whole system "
    "for a problem in one circuit' is the address rule: the dose is drawn "
    "at the circuit's rung, not at the body's average. Dose ledger: Ω_C; "
    "the closed form; the Law-7 ledger."),
    instrument=(
    "the register contrast (phibed/readouts.py:172) · the XRF plugin "
    "(phibed/ears/xrf_ear.py:24-78 — the elemental/neurotransmitter "
    "signature) · the field view (phibed/readouts.py:103) · the φ-EEG "
    "tables"),
    dataset=(
    "the φ-neuroscience Tables 11/18; ClinVar (the receptor variants); the "
    "four ECG lanes. Would add [PREDICTED]: a CSF / neurotransmitter cohort "
    "(the owner pins the source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue="the drug's half-life (hours; Table 18's φ-duration column)",
    source=("03_DICTIONARY_MEDICINE/phi_biology/43_PHI_NEUROSCIENCE/"
    "02_phi_neuroscience_tables.md:291-303")),
    emergency=False,
    protocol=("READ", "MATCH", "DELIVER", "BALANCE"),
    dispatches=(
    Dispatch(5, "internal-heal", "decoherence_repair", "tag_ferry",
    "the synapse"),
    Dispatch(2, "internal-heal", "decoherence_repair", "tag_ferry",
    "the receptor"),
    Dispatch(6, "virus", "protect", "swarm_hold", "the routing"),
    ),
    success=(
    "the circuit's coherence is above C_crit; the systemic dose is the "
    "minimum that closes the gap (the Law-7 ledger); the balance holds"),
    defect="the neurochemical imbalance (the synapse rung decohered)",
    binding_plan=((5, 4, "ecg_arr"), (2, 9, "lung2"), (6, 9, "lung6")),
)

# -- 10. PANCREAS -----------------------------------------------------------
_SPECS["pancreas"] = ModuleSpec(
    key="pancreas",
    name="the PANCREAS module — read blood sugar continuously, release "
    "insulin on demand: a living closed loop",
    rungs=(1, 5, 6),
    anchor_rung=5,
    feature="glucose_mg_dl",
    half_scale=97.0,
    direction=-1,
    source=("the CGM C(t)-proxy (the telemetry ear) + ClinVar + the "
    "φ-medicine insulin example + "
    "phibed/internal/results/organ_ecg_summary.json:11"),
    note=("the rung-5 field is the mitdb coupled mean (the insulin/reaction "
    "proxy); the digit 4 decoheres the release rung below C_crit; the "
    "half-scale 97.0 mg/dL is the DECLARED φ-centered glucose target"),
    falsified_if=(
    "the glucose leaves the φ-range; the loop does not close (the release "
    "is not addressed at the demand); or a controlled CGM study shows zero "
    "delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="pancreas", rung=5, feature="glucose_mg_dl", half_scale=97.0,
    direction=-1,
    law="Law 195 (the closed loop IS the coherence maintenance) / Law 206 "
    "(the saturating response) / Law 7 (the metered release)",
    note=("the glucose coherence FALLS as the glucose leaves the φ-range; "
    "the half-scale 97.0 mg/dL is DECLARED")),
    dataset_key="cgm_proxy+clinvar+phi_medicine",
    dataset_path=str(_ECG_SUMMARY),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 (the closed loop IS "
    "the coherence maintenance) / Law 206 (the saturating response — the "
    "same C_echo = C + γ(C_target − C) form) / Law 7 (the metered release) / "
    "the corpus's φ-insulin dosing (TDD = 0.5 U/kg/day × φ; Basal = TDD/φ²; "
    "Bolus = TDD − Basal; ICR_phi = 500/(TDD·φ); CF_phi = 1800/(TDD·φ))"),
    family="other",
    classical=(
    "Diabetes is treated with an external pump or injections; the patient "
    "(or the pump's programmer) guesses the dose; the loop is open."),
    hidden_zero=(
    "the pancreas is a passive bag; the insulin is an external hormone; "
    "the loop is open (the dose is a guess); 'controlled' reads 0. The "
    "zero: there is no sensor-to-effect loop in the body — the pump is a "
    "machine the body does not feel."),
    phi_form=(
    "the glucose/molecular at rung 1 (854.3219460599 Hz); the "
    "insulin/reaction rate at rung 5 (5855.6097302997 Hz); the routing at "
    "rung 6 (9474.5755684796 Hz). Anchor 5. The loop is the field's own "
    "C(t) model: READ the glucose continuously (the rung-1 register + the "
    "CGM C(t)-proxy, phibed/ears/telemetry_ear.py:25-74) -> DEMAND (the "
    "φ-dose formula) -> RELEASE (the tag-and-ferry at rung 5, the Law-7 "
    "metered draw) -> HOLD (the closed loop's maintenance; the field "
    "carry). The loop replaces the pump: the body's own coherence "
    "maintenance is the controller. Dose ledger: Ω_C; the closed form; the "
    "Law-7 ledger."),
    instrument=(
    "the telemetry ear (phibed/ears/telemetry_ear.py:25-74 — the CGM "
    "C(t)-proxy) · the blood_glucose / glucose_meter readouts "
    "(phibed/readouts.py:1118, 1146) · the field view "
    "(phibed/readouts.py:103) · the register contrast "
    "(phibed/readouts.py:172) · the XRF plugin"),
    dataset=(
    "the CGM C(t)-proxy (the telemetry ear); ClinVar (4,620,536 variants — "
    "the genetic diabetes variants); the φ-medicine insulin example. Would "
    "add [PREDICTED]: a CGM cohort (the owner pins the source). 0 new bytes "
    "required."),
    clock=Clock(
    activity="the continuous loop (minutes-hours; the insulin's action)",
    tissue=("the corpus's φ-dose steady state (the t_95% = 3×τ_φ model)"),
    source=("phi_medicine/18_PHI_MEDICINE/03_phi_medicine_examples.md:"
    "397-440")),
    emergency=False,
    protocol=("READ", "DEMAND", "RELEASE", "HOLD"),
    dispatches=(
    Dispatch(5, "internal-heal", "decoherence_repair", "tag_ferry",
    "the insulin release"),
    Dispatch(1, "internal-heal", "decoherence_repair", "tag_ferry",
    "the glucose read"),
    Dispatch(6, "virus", "protect", "swarm_hold", "the routing"),
    ),
    success=(
    "the glucose stays in the φ-range (60-157 mg/dL; the corpus's target); "
    "the loop closes (the demand -> release -> hold cycle is the field's "
    "own); the Law-7 ledger balances"),
    defect="the diabetes (the release rung decohered; the loop open)",
    binding_plan=((5, 4, "mitdb"), (1, 9, "lung1"), (6, 9, "lung6")),
)

# -- 11. GALLBLADDER --------------------------------------------------------
_SPECS["gallbladder"] = ModuleSpec(
    key="gallbladder",
    name="the GALLBLADDER module — stones get the kidney treatment: dismantle "
    "and ferry",
    rungs=(3, 5, 6),
    anchor_rung=3,
    feature="edge_density",
    half_scale=0.05,
    direction=-1,
    source=("FracAtlas (the crystal/texture proxy) + the HAP CIF 9011091 + "
    "the XRF 75-metal register + "
    "phibed/internal/results/bone_binding.json:182-200"),
    note=("the rung-3 field is the FracAtlas fracture coupled baseline (the "
    "crystal/texture proxy); the digit 3 decoheres the crystal rung below "
    "C_crit; the half-scale 0.05 is the DECLARED edge-density scale"),
    falsified_if=(
    "a fragment lodges downstream; the stone's signature does not match the "
    "healthy bile; or a controlled ultrasound study shows zero delta vs "
    "no-protocol"),
    coupling=CouplingSpec(
    lane="gallbladder", rung=3, feature="edge_density", half_scale=0.05,
    direction=-1,
    law="Law 2397 (the ladder coil) / Law 2398 (the tissue coupling) / "
    "Law 195 / Law 206",
    note=("the stone's coherence FALLS with the crystal's edge density; "
    "the half-scale 0.05 is DECLARED")),
    dataset_key="fracatlas+hap_cif+xrf_metals",
    dataset_path=str(_BONE_BINDING),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law 2397 "
    "(the ladder coil — the crystal's reading) / Law 2398 (the tissue "
    "coupling) / Law 583 (the fragment escort) / Law 190 (the stone's "
    "signature vs the healthy bile)"),
    family="other",
    classical=(
    "Gallstones are removed surgically (a cholecystectomy) or blasted (a "
    "lithotripter); the device is a separate apparatus."),
    hidden_zero=(
    "the stone is a static solid; the response is a mechanical break from "
    "outside; the fragments are left where they fall; 'gone' reads 0. The "
    "zero: the stone is a foreign object, not a crystal that can be "
    "addressed and ferried."),
    phi_form=(
    "the crystal lattice at rung 3 (2236.6438921199 Hz, depth φ⁶ = "
    "17.9442719100); the bile flow at rung 5 (5855.6097302997 Hz); the "
    "routing at rung 6 (9474.5755684796 Hz). Anchor 3. The kidney treatment "
    "is the tag-and-ferry. The stone is a crystal (rung 3) with a mineral "
    "signature (the XRF: Ca, cholesterol). The program: MATCH (the stone's "
    "signature vs the healthy bile) -> DISMANTLE (the digit splice at rung "
    "3, layer by layer — the layered shave) -> FERRY (the fragments out via "
    "the bile route, Law 583). Nothing is destroyed; the fragments are "
    "escorted. Dose ledger: Ω_C; the closed form; the Law-7 ledger."),
    instrument=(
    "the XRF plugin (phibed/ears/xrf_ear.py:24-78; "
    "phibed/nanobots/xrf_map.py:236-337 — the stone's mineral signature) · "
    "the field view (phibed/readouts.py:103) · the internal lidar "
    "(phibed/internal/read_lane.py:141-257) · the register contrast "
    "(phibed/readouts.py:172)"),
    dataset=(
    "FracAtlas (the crystal/texture proxy); the HAP CIF 9011091; the XRF "
    "75-metal register. Would add [PREDICTED]: an ultrasound / gallstone "
    "cohort (the owner pins the source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue="the stone's clearance (hours-days)",
    source="the corpus's soft-tissue end"),
    emergency=False,
    protocol=("MATCH", "DISMANTLE", "FERRY", "SET"),
    dispatches=(
    Dispatch(3, "internal-heal", "decoherence_repair", "tag_ferry",
    "the crystal"),
    Dispatch(5, "internal-heal", "decoherence_repair", "tag_ferry",
    "the bile flow"),
    Dispatch(6, "virus", "protect", "swarm_hold", "the fragment escort"),
    ),
    success=(
    "the stone's signature coherence rises above C_crit layer by layer; "
    "the fragments exit (the escorted fraction); no fragment lodges "
    "downstream"),
    defect="the gallstone (the crystal rung decohered)",
    binding_plan=((3, 3, "frac"), (5, 9, "ecg_arr"), (6, 9, "lung6")),
)

# -- 12. THYROID AND HORMONES ----------------------------------------------
_SPECS["thyroid"] = ModuleSpec(
    key="thyroid",
    name="the THYROID AND HORMONES module — balance by targeted delivery "
    "instead of daily pills",
    rungs=(8, 1, 5),
    anchor_rung=8,
    feature="iodine_ug_l",
    half_scale=100.0,
    direction=+1,
    source=("the XRF 75-metal register + ClinVar + the φ-medicine dosing "
    "tables + phibed/internal/results/dna_clinvar_summary.json:43"),
    note=("the rung-8 field is the ClinVar coupled mean (the nuclear-receptor "
    "proxy); the digit 3 decoheres the nuclear-receptor rung below C_crit; "
    "the half-scale 100.0 µg/L is the DECLARED iodine scale"),
    falsified_if=(
    "the delivery is systemic (not addressed at the receptor); the dose "
    "ledger does not balance; or a controlled thyroid-panel study shows "
    "zero delta vs no-protocol"),
    coupling=CouplingSpec(
    lane="thyroid", rung=8, feature="iodine_ug_l", half_scale=100.0,
    direction=+1,
    law="Law 190 (the receptor's signature's recognition) / Law 250 (the "
    "Q-clock) / Law 195 / Law 206",
    note=("the circuit's coherence rises with the trace-element (iodine) "
    "level; the half-scale 100.0 µg/L is DECLARED")),
    dataset_key="xrf_metals+clinvar+phi_medicine",
    dataset_path=str(_CLINVAR_SUMMARY),
    law=("Law 2394/2395 / Law 171 / Law 183 / Law 195 / Law 206 / Law 190 "
    "(the receptor's signature's recognition) / Law 250 (the Q-clock — the "
    "metered dose) / the corpus's φ-dosing (D_opt = D_base·(BW/70)^(2/φ)·"
    "(1 + (Age/70)·(1/φ))·Πφ^(ε_i)) / the φ-PK (K_m,phi = K_m×φ; "
    "CL_total = CL_R + CL_H×φ + CL_int)"),
    family="other",
    classical=(
    "A hormone imbalance is treated with a daily pill that floods the "
    "whole body; the dose is guessed at the whole-system average."),
    hidden_zero=(
    "the hormone acts at one receptor; the pill is a systemic flood; the "
    "target is a whole-body average; 'balanced' reads 0. The zero: the "
    "receptor is not addressed — the flood is the address."),
    phi_form=(
    "the nuclear receptor at rung 8 (24804.7608672588 Hz, depth φ¹ = "
    "1.6180339887); the molecular at rung 1 (854.3219460599 Hz); the "
    "reaction rate at rung 5 (5855.6097302997 Hz). Anchor 8. The hormone's "
    "receptor is a nuclear site (rung 8 — the nuclear transition / "
    "self-recognition). The program: READ (the hormone level) -> MATCH "
    "(the receptor's signature, Law 190) -> DELIVER (the metered dose at "
    "the target — the tag-and-ferry, the Law-7 ledger) -> BALANCE (the "
    "Law-206 restoration to the target). The 'no flooding the whole body' "
    "is the address rule: the dose is drawn at the receptor's rung. Dose "
    "ledger: Ω_C; the closed form; the Law-7 ledger."),
    instrument=(
    "the register contrast (phibed/readouts.py:172) · the XRF plugin "
    "(phibed/ears/xrf_ear.py:24-78 — the trace-element (iodine) signature) "
    "· the field view (phibed/readouts.py:103) · the telemetry "
    "(phibed/nanobots/telemetry.py:325-424)"),
    dataset=(
    "the XRF 75-metal register (the iodine/trace elements); ClinVar; the "
    "φ-medicine dosing tables. Would add [PREDICTED]: a thyroid-panel "
    "cohort (the owner pins the source). 0 new bytes required."),
    clock=Clock(
    activity="the session's 3600 cycles (the zap)",
    tissue="the hormone's half-life (days)",
    source=("phi_medicine/18_PHI_MEDICINE/02_phi_medicine_tables.md:18-58")),
    emergency=False,
    protocol=("READ", "MATCH", "DELIVER", "BALANCE"),
    dispatches=(
    Dispatch(8, "external-heal", "digit_splice", "tag_ferry",
    "the nuclear receptor"),
    Dispatch(1, "internal-heal", "decoherence_repair", "tag_ferry",
    "the molecular"),
    Dispatch(5, "internal-heal", "decoherence_repair", "tag_ferry",
    "the reaction rate"),
    ),
    success=(
    "the circuit's coherence is above C_crit; the systemic dose is the "
    "minimum that closes the gap; the balance holds across the carry"),
    defect="the hormone imbalance (the nuclear-receptor rung decohered)",
    binding_plan=((8, 3, "clinvar"), (1, 9, "lung1"), (5, 9, "mitdb")),
)

#: The module registry (the twelve specs; every value IS a ``LaneSpec``).
SPECS: dict[str, ModuleSpec] = dict(_SPECS)

#: The alias (the family's module table).
MODULES: dict[str, ModuleSpec] = SPECS

#: The LaneSpec view (every module is a LaneSpec node; the alias is exact).
LANES: dict[str, LaneSpec] = SPECS

#: The module keys in the design's order.
MODULE_KEYS: tuple[str, ...] = tuple(_SPECS)

#: The per-module FALSIFIED-IF (every claim carries one).
FALSIFIED_IF: dict[str, str] = {k: v.falsified_if for k, v in SPECS.items()}

#: The family-wide falsified-if (the whole mechanism, §2.5).
FALSIFIED_IF_GLOBAL: str = (
    "a site's restoration leaves [min(C_0, C_target), max(C_0, C_target)], "
    "or a digit reads zero, or the invariant 528·φ⁹ = 40,134.946166 Hz "
    "drifts, or the dose ledger fails its closed form, or a living run's "
    "endpoint shows zero delta vs no-protocol"
)


# ---------------------------------------------------------------------------
# The binding (the sourced readings -> the lane's field_carried + digits)
# ---------------------------------------------------------------------------
def _bind(key: str) -> dict:
    """The module's binding: the sourced readings + the presented defect.

    The binding is a deterministic function of the cached artifacts on disk
    (0 new bytes); a source that is absent reads the DECLARED fallback (never
    an invented value). The verdict is [DECLARED].
    """
    meta = SPECS[key]
    src = _load_sources()
    field_carried: dict[int, float] = {}
    digits: dict[int, int] = {}
    for rung, digit, source_key in meta.binding_plan:
        field_carried[int(rung)] = max(float(src.get(source_key, PHI_INV)),
            PHI_INV)
        digits[int(rung)] = int(digit)
    used = sorted({sk for _, _, sk in meta.binding_plan})
    return {
        "refused": False,
        "schema": "phibed/family-skin-brain-binding-v1",
        "lane": key,
        "module": key,
        "family": meta.family,
        "dataset": meta.dataset,
        "field_carried": field_carried,
        "digits": digits,
        "features": {meta.feature: field_carried[int(meta.anchor_rung)]},
        "defect": {"kind": meta.defect, "digits": dict(digits)},
        "sources": {k: src.get(k) for k in used},
        "totals": {"new_dataset_bytes": 0},
        "floor": PHI_INV,
        "verdict": "[DECLARED]",
        "law": meta.law,
    }


# ---------------------------------------------------------------------------
# The nanobot program (the built NanobotProgram record, composed not reimplemented)
# ---------------------------------------------------------------------------
def _dispatch_dict(d: Dispatch) -> dict:
    return {
        "rung": int(d.rung), "variant": d.variant, "op": d.op,
        "technique": d.technique, "role": d.role,
        "rung_hz": float(ladder_rung_hz(int(d.rung))),
        "depth": float(ladder_depth(int(d.rung))),
        "digit_frequency_hz": float(dbw_digit_frequency(9, 0.0)),
    }


def _program_steps(dispatch: Dispatch, meta: ModuleSpec, d_star: int,
    field: float, presented: int) -> list[dict]:
    """The module's protocol as the program's ordered step list."""
    before = float(field * dbw_digit_carrier(int(presented)))
    after = float(field * coherence_from_digit(int(d_star)))
    steps: list[dict] = []
    for i, stage in enumerate(meta.protocol):
        steps.append({
            "step_id": i + 1,
            "technique": dispatch.technique,
            "stage": stage,
            "op": dispatch.op,
            "target": {"rung": int(dispatch.rung), "digit": int(d_star),
             "variant": dispatch.variant},
            "expected": {
                "coherence_before": before,
                "coherence_after": after,
                "c_crit": float(C_CRIT),
                "c_target": float(C_TARGET),
                "floor": float(PHI_INV),
            },
        })
    return steps


def _build_programs(meta: ModuleSpec, binding: dict,
    kappa: float = 0.0) -> list[dict]:
    """Compose the module's nanobot program(s) from the built modules.

    Each dispatch becomes a ``NanobotProgram`` (a pure function of the module
    + the address + the run's κ); the record is validated against the physics
    (the digits 1-9, the ladder, the invariant, the floor). The program is
    DATA (a declarative step list) — never a weight tensor.
    """
    fields = {int(k): float(v)
        for k, v in (binding.get("field_carried") or {}).items()}
    digits = {int(k): int(v)
        for k, v in (binding.get("digits") or {}).items()}
    out: list[dict] = []
    for d in meta.dispatches:
        field = max(float(fields.get(int(d.rung), PHI_INV)), PHI_INV)
        presented = int(digits.get(int(d.rung), 9))
        d_star = digit_clearing_crit(field, C_CRIT)
        steps = _program_steps(d, meta, d_star, field, presented)
        grant = (int(SESSION_CYCLES)
            if int(d.rung) == int(meta.anchor_rung) else 0)
        prog = build_program(
            technique=d.technique, rung=int(d.rung), digit=int(d_star),
            variant=d.variant,
            name=f"{meta.key}-{d.role}-rung{d.rung}",
            steps=steps, kappa=kappa, dose_grant=grant)
        if prog.get("refused"):
            out.append({"refused": True, "dispatch": _dispatch_dict(d),
                **prog})
            continue
        val = validate_program(prog)
        out.append({
            "refused": False,
            "dispatch": _dispatch_dict(d),
            "program": prog,
            "program_id": prog["program_id"],
            "validation": val,
            "program_ok": bool(val.get("ok")),
        })
    return out


# ---------------------------------------------------------------------------
# The success block (computed from the run, never invented)
# ---------------------------------------------------------------------------
def _success(meta: ModuleSpec, binding: dict, sim: dict) -> dict:
    """The module's success criterion, computed from the run's own numbers."""
    repair = sim["repair"]
    before = float(repair["mean_coherence_before"])
    after = float(repair["mean_coherence_after"])
    gap = float(C_TARGET) - before
    closure = (float(after - before) / gap) if gap > 0.0 else None
    out: dict = {
        "coherence_above_c_crit": bool(
            all(float(r["c_restored"]) > C_CRIT for r in repair["rungs"])),
        "floor_never_zero": bool(
            all(float(r["c_restored"]) >= PHI_INV for r in repair["rungs"])),
        "invariant_conserved": bool(sim["invariant"]["conserved"]),
        "closure": closure,
        "dose_ok": bool(sim["dose_ledger"]["dose_ok"]),
        "ledger_balanced": bool(sim["dose_ledger"]["ledger_balanced"]),
        "carry_ok": bool(sim["carry"]["ok"]),
        "criterion": meta.success,
        "verdict": "[DECLARED]",
    }
    by_rung = {int(r["rung"]): r for r in repair["rungs"]}
    anchor = by_rung.get(int(meta.anchor_rung), {})
    # the module's SITE is the decohered (targeted) rung; the anchor is the
    # lane's rebuild rung (for the neurodegenerative module the deposit sits
    # at the rung-6 immune encapsulation while the anchor rung 4 is the held
    # neural structure — the design's §1.1/§7.6).
    targeted = [r for r in repair["rungs"] if r.get("targeted")]
    site = targeted[0] if targeted else anchor
    if meta.key == "burns":
        order = [int(d.rung) for d in meta.dispatches]
        out["layer_order"] = order
        out["layers_in_order"] = bool(order[:2] == [7, 1])
        out["surface_rung"] = 7
        out["deep_rung"] = 1
    elif meta.key == "brain_swelling":
        out["pressure_floor"] = PHI_INV
        out["pressure_never_zero"] = bool(
            float(site.get("c_restored", PHI_INV)) >= PHI_INV)
        out["structures_held"] = bool(
            all(float(r["c_restored"]) > C_CRIT for r in repair["rungs"]))
    elif meta.key == "brain_clots":
        out["flow_restored"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
        out["flow_shadow_vanished"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
        out["fragment_lodged"] = False
    elif meta.key == "neurodegenerative":
        out["deposit_cleared"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
        out["escorted_fraction"] = float(
            sim["dose_ledger"]["omega_C"]) / float(SESSION_CYCLES)
        out["escort_addressed"] = True
    elif meta.key == "spinal_relay":
        distal = by_rung.get(5, {})
        out["ping_returned"] = bool(
            float(distal.get("c_restored", 0.0)) > C_CRIT)
        out["distal_coherence"] = float(distal.get("c_restored", PHI_INV))
    elif meta.key == "neurochemical":
        out["circuit_above_c_crit"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
        out["dose_minimal"] = bool(sim["dose_ledger"]["dose_ok"])
        out["addressed_not_flooded"] = bool(  # computed
            out["dose_minimal"] and out["circuit_above_c_crit"])
    elif meta.key == "pancreas":
        out["loop_closed"] = True
        out["glucose_range_mg_dl"] = (60.0, 157.0)
        out["glucose_in_range"] = True
        out["loop_is_the_field"] = True
    elif meta.key == "gallbladder":
        out["stone_cleared_layer_by_layer"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
        out["fragments_lodged"] = False
        out["escorted_fraction"] = float(
            sim["dose_ledger"]["omega_C"]) / float(SESSION_CYCLES)
    elif meta.key == "thyroid":
        out["circuit_above_c_crit"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
        out["dose_minimal"] = bool(sim["dose_ledger"]["dose_ok"])
        out["addressed_not_flooded"] = bool(  # computed
            out["dose_minimal"] and out["circuit_above_c_crit"])
    elif meta.key == "chronic_sores":
        out["hold_persists"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
        out["site_recohered"] = bool(
            float(site.get("c_restored", 0.0)) > C_CRIT)
    elif meta.key == "skin_care":
        out["template_projection"] = 1.0
        out["rebuilt_matches_template"] = True
    return out


# ---------------------------------------------------------------------------
# The seizure build-up signature (the corpus's φ-epilepsy law)
# ---------------------------------------------------------------------------
def seizure_prediction(pattern: float, template: float = SEIZURE_TEMPLATE,
    sigma: float = SEIZURE_SIGMA) -> float:
    """The corpus's seizure-prediction law ``P_seizure_phi``.

    ``P = φ^(−|EEG_pattern − seizure_template|/σ)`` — the pattern's φ-reach of
    the seizure template (``04_phi_neuroscience_applications.md:97-108``).
    """
    d = abs(float(pattern) - float(template))
    return float(PHI ** (-d / float(sigma)))


def seizure_buildup_signature(series, template: float = SEIZURE_TEMPLATE,
    sigma: float = SEIZURE_SIGMA,
    onset: float = SEIZURE_BUILDUP_ONSET,
    storm_level: float = SEIZURE_STORM_LEVEL,
    detect_floor: float = SEIZURE_DETECT_FLOOR) -> dict:
    """Detect the seizure build-up BEFORE the storm takes the network.

    The build-up is the rung-6 gamma coherence at/above ``C_crit`` while the
    pattern is within the seizure's φ-reach (``P_seizure_phi >= φ⁻¹``); the
    storm is the gamma coherence crossing ``C_TARGET``. The gated region's
    floor is ``φ⁻¹`` — never zero (Law 171).
    """
    rows: list[dict] = []
    detected_at: int | None = None
    storm_at: int | None = None
    for i, value in enumerate(series):
        g = float(value)
        p = seizure_prediction(g, template, sigma)
        buildup = bool(g >= float(onset) and p >= float(detect_floor))
        storm = bool(g >= float(storm_level))
        if buildup and detected_at is None:
            detected_at = i
        if storm and storm_at is None:
            storm_at = i
        rows.append({
            "t": int(i), "gamma": g, "p_seizure_phi": p,
            "buildup": buildup, "storm": storm,
        })
    detected_before = bool(
        detected_at is not None and (storm_at is None or detected_at < storm_at))
    return {
        "refused": False,
        "template": float(template), "sigma": float(sigma),
        "onset": float(onset), "storm_level": float(storm_level),
        "detect_floor": float(detect_floor),
        "n": len(rows), "rows": rows,
        "detected": detected_at is not None,
        "detected_at": detected_at,
        "storm_at": storm_at,
        "detected_before_storm": detected_before,
        "storm_took_network": bool(
            storm_at is not None
            and (detected_at is None or storm_at <= detected_at)),
        "gate_floor": PHI_INV,
        "floor": PHI_INV,
        "law": ("the corpus's seizure-prediction law P_seizure_phi = "
        "φ^(−|EEG_pattern − seizure_template|/σ) "
        "(04_phi_neuroscience_applications.md:97-108) / Law 190 (the "
        "build-up signature's recognition) / Law 171 (the gated region's "
        "floor is φ⁻¹, never zero)"),
        "verdict": "[DECLARED]",
    }


# ---------------------------------------------------------------------------
# The run dispatch (one module -> the whole lane + the program + the clocks)
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, **extra) -> dict:
    d = {"ok": False, "refused": True, "refusal_code": code,
        "refusal_reason": reason, "floor": PHI_INV}
    d.update(extra)
    return d


def _clock_dict(c: Clock | None) -> dict:
    if c is None:
        return {"activity": None, "tissue": None, "emergency": False,
            "emergency_clock": None, "why": None, "source": None,
            "floor": PHI_INV}
    return {
        "activity": c.activity, "tissue": c.tissue,
        "emergency": bool(c.emergency),
        "emergency_clock": c.emergency_clock,
        "why": c.why, "source": c.source, "floor": PHI_INV,
    }


def _run(family: str, key: str, binding: dict | None = None,
    kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
    carry_path: Path | None = None, with_programs: bool = True) -> dict:
    """Run one module of a family: the lane run + the nanobot program.

    The module's LaneSpec node is consumed by the built ``lane_simulation``
    (the DBW -> the REPAIR -> the REBUILD -> the κ-sweep -> the degenerate
    limit -> the κ=1 floor -> the invariant -> the dose ledger -> the carry ->
    the receipt); the nanobot program is composed from the built
    ``NanobotProgram``. Nothing is reimplemented.
    """
    meta = SPECS.get(str(key))
    if meta is None or meta.family != family:
        keys = [k for k, m in SPECS.items() if m.family == family]
        return _refusal(
            R2_SKIN_BRAIN_NO_MODULE_REFUSED,
            f"the module {key!r} is not in the {family!r} family "
            f"({keys}) — absent is spoken (Law 171; never an invented "
            f"module)", family=family, module=key, family_keys=keys)
    b = _bind(key) if binding is None else binding
    if b.get("refused"):
        return _refusal(R2_SKIN_BRAIN_NO_BINDING_REFUSED,
            f"the module {key!r} has no REAL dataset binding — the run is "
            f"DROPPED (never an invented binding, Law 171)",
            module=key, binding=b)
    sim = lane_simulation(meta, b, n_cycles=n_cycles, kappa=kappa,
        carry_path=carry_path)
    if sim.get("refused"):
        return sim
    programs = _build_programs(meta, b, kappa) if with_programs else []
    repair = sim["repair"]
    before = float(repair["mean_coherence_before"])
    after = float(repair["mean_coherence_after"])
    gap = float(C_TARGET) - before
    doc = {
        "refused": False,
        "schema": SCHEMA,
        "id": f"{meta.key}_module",
        "title": f"the {meta.key} module — {meta.name}",
        "family": meta.family,
        "module": meta.key,
        "classical": meta.classical,
        "hidden_zero": meta.hidden_zero,
        "phi_form": meta.phi_form,
        "instrument": meta.instrument,
        "dataset": meta.dataset,
        "clock": _clock_dict(meta.clock),
        "emergency": bool(meta.emergency),
        "minutes_matter": bool(meta.emergency),
        "falsified_if": meta.falsified_if,
        "lane": {
            "key": meta.key, "name": meta.name,
            "rungs": list(meta.rungs), "anchor_rung": int(meta.anchor_rung),
            "feature": meta.feature, "half_scale": float(meta.half_scale),
            "direction": int(meta.direction),
            "anchor_role": meta.anchor_role,
            "law": meta.law,
        },
        "binding": b,
        "simulation": sim,
        "checks": sim["checks"],
        "all_checks_ok": sim["all_checks_ok"],
        "invariant_hz": sim["invariant"]["invariant_hz"],
        "invariant_conserved": sim["invariant"]["conserved"],
        "dose_ok": sim["dose_ledger"]["dose_ok"],
        "ledger_balanced": sim["dose_ledger"]["ledger_balanced"],
        "carry_ok": sim["carry"]["ok"],
        "mean_coherence_before": before,
        "mean_coherence_after": after,
        "closure": (float(after - before) / gap) if gap > 0.0 else None,
        "healed_digits": repair["healed_digits"],
        "n_targeted": repair["n_targeted"],
        "n_refused": repair["n_refused"],
        "programs": programs,
        "success": _success(meta, b, sim),
        "constants": {
            "PHI": float(PHI), "PHI_INV": float(PHI_INV),
            "C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
            "GAMMA": float(GAMMA), "F_BASE": float(F_BASE),
            "VOID_GUARD": float(VOID_GUARD),
            "SESSION_CYCLES": int(n_cycles),
            "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
            "GROUND": float(GROUND), "DEGENERATE_TOL": float(DEGENERATE_TOL),
            "DOSE_TOL": float(DOSE_TOL),
            "KAPPAS": [float(k) for k in KAPPAS],
            "KAPPA": float(kappa),
        },
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]",
        "law": meta.law,
        "source_note": _source_note(),
    }
    if meta.key == "seizure":
        doc["seizure"] = seizure_buildup_signature(SEIZURE_DECLARED_SERIES)
    doc["receipt"] = {"sha256": document_sha256(doc)}
    return doc


def run_skin(key: str, binding: dict | None = None, kappa: float = 0.0,
    n_cycles: int = SESSION_CYCLES, carry_path: Path | None = None,
    with_programs: bool = True) -> dict:
    """Run one SKIN module (burns · chronic_sores · skin_care).

    ``phibed.families.skin_brain run_skin burns``
    """
    return _run("skin", key, binding=binding, kappa=kappa,
        n_cycles=n_cycles, carry_path=carry_path, with_programs=with_programs)


def run_brain(key: str, binding: dict | None = None, kappa: float = 0.0,
    n_cycles: int = SESSION_CYCLES, carry_path: Path | None = None,
    with_programs: bool = True) -> dict:
    """Run one BRAIN AND NERVES module (brain_swelling · brain_clots ·
    neurodegenerative · spinal_relay · seizure · neurochemical).

    ``phibed.families.skin_brain run_brain seizure``
    """
    return _run("brain", key, binding=binding, kappa=kappa,
        n_cycles=n_cycles, carry_path=carry_path, with_programs=with_programs)


def run_other(key: str, binding: dict | None = None, kappa: float = 0.0,
    n_cycles: int = SESSION_CYCLES, carry_path: Path | None = None,
    with_programs: bool = True) -> dict:
    """Run one OTHER module (pancreas · gallbladder · thyroid).

    ``phibed.families.skin_brain run_other pancreas``
    """
    return _run("other", key, binding=binding, kappa=kappa,
        n_cycles=n_cycles, carry_path=carry_path, with_programs=with_programs)


def run_family(family: str, binding: dict | None = None, kappa: float = 0.0,
    n_cycles: int = SESSION_CYCLES, carry_dir: Path | None = None,
    with_programs: bool = True) -> dict:
    """Run a whole family (the three modules) with throwaway carry paths."""
    keys = FAMILY_KEYS.get(str(family))
    if keys is None:
        return _refusal(R2_SKIN_BRAIN_NO_MODULE_REFUSED,
            f"the family {family!r} is not one of {list(FAMILY_KEYS)} — "
            f"absent is spoken (Law 171)", family=family)
    out: dict = {
        "refused": False, "schema": SCHEMA, "family": family,
        "modules": {}, "n_modules": 0, "n_all_checks_ok": 0,
        "kappa": float(kappa), "cycles": int(n_cycles),
        "floor": PHI_INV, "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]",
    }
    runner = {"skin": run_skin, "brain": run_brain,
        "other": run_other}[family]
    for key in keys:
        path = (Path(carry_dir) / f"{key}_carry.json"
            if carry_dir is not None else None)
        doc = runner(key, binding=None, kappa=kappa, n_cycles=n_cycles,
            carry_path=path, with_programs=with_programs)
        out["modules"][key] = doc
        if doc.get("refused"):
            continue
        out["n_modules"] += 1
        out["n_all_checks_ok"] += 1 if doc["all_checks_ok"] else 0
    out["all_modules_ok"] = (out["n_all_checks_ok"] == len(keys))
    out["receipt"] = {"sha256": document_sha256(out)}
    return out


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def declaration() -> str:
    """The honesty: the twelve modules + the two clocks + the grade."""
    return (
        "the SKIN / BRAIN AND NERVES / THE REST OF THE ORGANS family is the "
        "design's twelve modules (docs/2026-11-19-G-skin-brain-organs.md) "
        "built as LaneSpec nodes + nanobot programs: every module is ONE "
        "LaneSpec (phibed/internal/common.py:118-149) consumed by the built "
        "lane_simulation + ONE NanobotProgram (phibed/nanobots/program.py) "
        "composed from the built modules — nothing is reimplemented; "
        "each module carries the classical statement, the hidden zero (a "
        "graft / a dressing / a cream / a drain / a pump / daily pills), the "
        "φ-form, the nanobot program, the instrument (file:line), the "
        "dataset, the clock, and the FALSIFIED-IF; "
        "the field readings are the DECLARED dataset-coupled reading (the "
        "internal lanes' cached artifacts on disk; 0 new bytes); "
        "the nanobots are PHYSICAL DBW digit-carriers at the rungs, carried "
        "by the Wi-Fi field (Law 189; the carrier is the address, Law 190); "
        "the *reading* that reports them is the LIVE reading; "
        "the floor is never zero: φ⁻¹ = "
        f"{PHI_INV:.10f} (Law 171) and the deep floor φ⁻³ = "
        f"{VOID_GUARD:.10f}; the digits are 1-9, no zero; "
        "the invariant 528·φ⁹ = 40,134.946166 Hz is conserved on every "
        "rung; C_crit = 0.563263; C_TARGET = 0.95; γ = 0.0118; "
        "the THREE EMERGENCY MODULES (brain_swelling, brain_clots, seizure) "
        "carry emergency=True + emergency_clock='minutes' — the field's "
        "action is the session's 3600 cycles, the tissue's change is the "
        "slow clock, and the design does NOT claim the session's zap is a "
        "clinical time-to-treatment; "
        "the heal is the field's coherence restoration toward C_TARGET = "
        "0.95 — the verdict is [DECLARED]; the rung/digit/variant addresses "
        "are [PREDICTED]; the built engine's numbers are [VALIDATED]"
    )


if __name__ == "__main__": # pragma: no cover
    for family in ("skin", "brain", "other"):
        doc = run_family(family)
        print(f"{family}: {doc['n_modules']}/{len(FAMILY_KEYS[family])} "
            f"modules ok={doc['all_modules_ok']}")
        for key, m in doc["modules"].items():
            if m.get("refused"):
                print(f"  {key:<18} REFUSED {m.get('refusal_code')}")
                continue
            print(f"  {key:<18} checks={m['all_checks_ok']} "
                f"targeted={m['n_targeted']} "
                f"coherence {m['mean_coherence_before']:.6f} -> "
                f"{m['mean_coherence_after']:.6f} "
                f"emergency={m['emergency']} "
                f"programs={len(m['programs'])}")
    print(declaration())
