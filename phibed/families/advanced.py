# -*- coding: utf-8 -*-
"""phibed/families/advanced.py — the ADVANCED family (the design's §4 twenty + the next ten: 30 treatments).

The design's §4 (``docs/2026-11-20-NANOBOT-SYMBIOSIS-AND-TREATMENT-EXPANSION.md``):
the first five of the twenty new treatment types the physics now permits, each
standing on the corpus's OWN law and each run through the Phi-Protocol
(classical → hidden zero → φ-form → degenerate proof → falsified-if):

  L19  entropy_erasure      Laws 179/187   S = −ln C; erasure-as-reset to φ⁻¹
  L18  pattern_hold         Laws 194/201   the healed pattern stored in the field
  L16  phase_lock           Law 203        the inter-organ synchronization at φ
  L4   channel_recoherence  Laws 2103/2104 the HH gating particles as digits
  L2   wall_remodeling      Law 2119       the law of Laplace T = P·r/2h

(The L-ids are THIS design's §4 numbering, resolved per-family — organ_vital's
L2 is cirrhosis, not the wall remodeling.)

EVERY MODULE IS THE SAME OBJECT — a ``LaneSpec`` node (the build's own lane
contract, ``phibed/internal/common.py``) run on the SHARED engine
(``lane_simulation``: the lane DBW / REPAIR / REBUILD / the κ-sweep / the
degenerate limit / the κ=1 floor / the invariant / the dose ledger / the CARRY),
plus a ``NanobotProgram`` per rung (the build's own declarative record,
``phibed/nanobots/program.py``). NOTHING is reimplemented: the two-clock
declaration, the instruments, the crew and the dataset bindings are
``organ_vital``'s pattern; the two-lane machinery is the internal-healing
program's own.

THE CORPUS'S OWN STAGES. Every module carries the law file's OWN Stage-1 (the
hidden zero), Stage-2 (the φ-law ``X_phi(κ)``) and Stage-3 (the degenerate
proof) VERBATIM — so no module ever falls back to the static conventional
reading of the law it stands on. The 1000–2400 series (2103/2104/2119) is the
corpus's conventional-physics REFERENCE: it is cited, its φ-lens is carried,
and the MECHANISM stays on the shared φ engine.

THE VERDICTS. The MECHANISM is ``[DECLARED]`` (the field's own work: the
read → target → splice → re-cohere on the shared engine). The treatments'
EFFICACY is ``[PREDICTED]`` — a controlled living study is the only thing that
turns a prediction into ``[VERIFIED]`` (the design's §9; the house
``PREDICTIONS`` pattern).

THE FIELD READINGS are the DECLARED coupling (``phibed/datasets/coupling.py``:
``C = C_crit + (1 - C_crit)·g``), one per rung, each scaled by the ladder's own
depth ratio ``φ^(r − anchor)`` (Law 2394/2395). The ``digits`` are the DECLARED
defect (a low carrier; the heal restores the full carrier digit 9).

The floor is never zero (φ⁻¹ = 0.6180339887, Law 171; the deep floor
φ⁻³ = 0.2360679775); the digits are 1-9, NO ZERO; the invariant
528·φ⁹ = 40,134.946166 Hz is conserved on every rung.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import couple
from phibed.datasets.healing import SESSION_CYCLES
from phibed.internal import electro
from phibed.internal.common import (LaneSpec, document_sha256,
                                     lane_simulation)
from phibed.nanobots import program as prog_mod
from phibed.nanobots.program import TECHNIQUES

SCHEMA = "phibed/advanced-family-v1"

#: The refusal codes (absent is spoken, never invented — Law 171).
R2_ADVANCED_NO_MODULE_REFUSED = "R2_ADVANCED_NO_MODULE_REFUSED"
R2_ADVANCED_KAPPA_RANGE_REFUSED = "R2_ADVANCED_KAPPA_RANGE_REFUSED"
R2_ADVANCED_CYCLES_REFUSED = "R2_ADVANCED_CYCLES_REFUSED"
R2_ADVANCED_NO_SPEC_REFUSED = "R2_ADVANCED_NO_SPEC_REFUSED"
R2_ADVANCED_NO_PROGRAM_REFUSED = "R2_ADVANCED_NO_PROGRAM_REFUSED"

#: The declared defect digit (a low carrier; the heal restores the digit 9).
DEFECT_DIGIT = 3

#: The declared feature constants — WOVEN from the anchors (never typed):
#: the entropy at the phi-ground is S = -ln(phi^-1) (Law 179); the memory /
#: the gating density is the phi-ground itself (Law 171); the phase offset and
#: the wall tension above the ground are 1 - phi^-1.
ENTROPY_FEATURE = -math.log(PHI_INV)
GROUND_FEATURE = PHI_INV
OFFSET_FEATURE = 1.0 - PHI_INV

#: The law line every advanced module carries (woven from the anchors).
_ADVANCED_LAW = (
    "Law 2394/2395 (the ladder; the invariant 528*phi^9 = "
    f"{F_BASE * PHI ** 9:.6f} Hz) / Law 171 (the never-zero phi^-1 floor) / "
    f"Law 183 (C_crit = {C_CRIT}) / Law 195 (coherence maintenance) / "
    f"Law 206 (gamma = {GAMMA}, C_target = {C_TARGET}) / Law 190 (the lock-on)"
)


@dataclass(frozen=True)
class AdvancedModule:
    """One advanced treatment: its lane contract + the corpus's own stages.

    The feature VALUE (the constant the coupling consumes) lives on the module;
    the feature NAME, the half-scale and the direction live on the ``LaneSpec``
    — one source of truth per quantity, never a duplicated copy that can drift.
    """

    key: str
    law_id: str
    spec: LaneSpec
    technique: str
    classical: str
    hidden_zero: str
    phi_form: str
    protocol: str
    feature_value: float
    source: str
    #: The corpus's OWN Stage-1 / Stage-2 / Stage-3 (the law's file, not a
    #: paraphrase): the hidden zero, the phi-law X_phi(kappa), and the
    #: degenerate proof lim_{kappa->0} X_phi(kappa) = X_classical. Carried
    #: VERBATIM so the module never falls back to the static conventional
    #: reading of the law it stands on.
    stage1_diagnosis: str = ""
    phi_law: str = ""
    degenerate_proof: str = ""


def _bio_stages(hidden_zero: str, observables: str) -> tuple:
    """The 1000-2400 series' OWN shared Stage-1/2/3 form (the corpus's
    conventional-physics REFERENCE laws — 2122/2123/2100/2101/2116/2117/2127/
    2125/2110/2111/2129/2130/2131 all carry exactly this shape, each naming its
    own hidden zero and its own observables). The MECHANISM stays on the
    shared engine; these are carried so the module never falls back to the
    static classical reading of the law it stands on.
    """
    return (
        hidden_zero,
        ("X_phi(kappa) = X_classical*(1 + kappa*(phi - 1)) + "
         "kappa*phi^-1*delta_X applied to the observables (" + observables +
         "), where delta_X is the phi-ground floor of each observable. "
         "At kappa -> 0 the classical law is recovered exactly; at kappa = 1 "
         "each observable always carries an irreducible phi-ground "
         "contribution, so the classical zero is revealed as the "
         "hidden-laboratory limit (the corpus's own Stage-2 form)."),
        "lim_{kappa_phi->0} X_phi(kappa_phi) = X_classical  "
        "[exact, error <= 1%]",
    )


def _spec(key: str, name: str, rungs: tuple, anchor: int, feature: str,
          half_scale: float, direction: int, source: str, note: str,
          falsified_if: str, law: str) -> LaneSpec:
    """Build a module's LaneSpec (the shared lane contract)."""
    return LaneSpec(
        key=key, name=name, rungs=tuple(int(r) for r in rungs),
        anchor_rung=int(anchor), feature=feature,
        half_scale=float(half_scale), direction=int(direction),
        source=source, note=note, falsified_if=falsified_if, law=law)


_MODULES_CORE: tuple[AdvancedModule, ...] = (
    AdvancedModule(
        key="entropy_erasure",
        law_id="L19 (Laws 179/187)",
        spec=_spec(
            "entropy_erasure",
            "the ENTROPY-ERASURE cleanse — the local S = -ln C erased to the "
            "phi-ground, never to zero",
            (7, 2, 6), 2, "entropy_s", ENTROPY_FEATURE, -1,
            ("the corpus's entropy-decoherence identity (Law 179) + "
             "erasure-as-coherence-reset (Law 187)"),
            ("the local entropy production S = -ln C is measured at the "
             "decoherence rungs (7 the dismantle, 2 the bond, 6 the routing); "
             "the swarm erases it to the phi-ground phi^-1 (Law 171), never to "
             "zero — the erasure IS the cleanse"),
            ("a controlled study shows the local entropy production does not "
             "fall, or the erase drives a rung below the phi-ground phi^-1"),
            _ADVANCED_LAW + " / Law 179 (S = -ln C) / Law 187 (erasure-as-reset)",
        ),
        technique="tag_ferry",
        classical=("the harm is the substance; the substance is ferried out."),
        hidden_zero=("the harm is a thing, not a rate — the entropy the "
                     "structure produces is invisible, so 'out with the toxin' "
                     "is the whole protocol."),
        phi_form=("the harm is the local entropy production S = -ln C at the "
                  "structure's rungs; the swarm measures S, charges the "
                  "clearing digit d*, zaps across C_crit, and erases S to the "
                  "phi-ground phi^-1 (erasure-as-reset, never to zero). The "
                  "cleanse is generic: it needs no toxin identity."),
        protocol=("READ (measure S = -ln C) -> TAG the decohered rung -> "
                  "CHARGE (the clearing digit) -> ZAP (across C_crit) -> "
                  "ERASE to phi^-1 (Law 187) -> RE-COHERE (Law 206)"),
        feature_value=ENTROPY_FEATURE,
        source="the corpus's entropy-decoherence identity (Law 179) + Law 187",
        stage1_diagnosis=(
            "the separate quantities: classical physics treats entropy and "
            "decoherence as separate concepts - one about heat, one about "
            "quantum states (Law 179's own Stage-1 diagnosis)"),
        phi_law=(
            "S = -ln C (entropy is the forgetting of coherence); "
            "S_max_phi = ln(phi) ~ 0.4812 (the heat-death floor, never zero). "
            "At kappa -> 0: S -> inf as C -> 0 (the classical heat death). "
            "At kappa = 1: S_max = ln(phi) - the universe's forgetting is "
            "bounded by the phi-ground; it can never forget everything "
            "(Law 179's own Stage-2 form). The erasure (Law 187) is "
            "E_erase_phi(kappa) = kT*ln 2*(1 + kappa*(phi - 1)*(1 - C_bit)) - "
            "the reset target is the phi-ground, never zero."),
        degenerate_proof=(
            "lim_{C -> 0} S = lim_{C -> 0} [-ln C] -> inf (the classical heat "
            "death); the phi-ground bounds it (S_max_phi = ln phi). Verified "
            "by Laws 23, 30, 49."),
    ),
    AdvancedModule(
        key="pattern_hold",
        law_id="L18 (Laws 194/201)",
        spec=_spec(
            "pattern_hold",
            "the GENERALIZED HOLD — the healed pattern stored in the field",
            (5,), 5, "memory_density", GROUND_FEATURE, +1,
            ("the holographic memory law (Law 194) + the memory conservation "
             "law (Law 201)"),
            ("the healed pattern is stored as interference in the field (the "
             "AIR), so the body re-reads it after the session; the hold "
             "generalizes from the session's C to the whole DBW"),
            ("the stored pattern does not survive a reload (the field forgets), "
             "or the hold's carried coherence reads zero"),
            _ADVANCED_LAW + " / Law 194 (holographic memory) / Law 201 (memory "
            "conservation)",
        ),
        technique="scaffold_build",
        classical=("the effect ends when the session ends; the maintenance is "
                   "a visit."),
        hidden_zero=("memory is a file the clinician keeps — the field is "
                     "assumed to forget, so the hold must be re-applied by "
                     "hand every time."),
        phi_form=("the healed pattern is an interference in ONE carrier "
                  "(P11); the body re-reads it by coherence (O(1)), so the "
                  "maintenance is carried by the field, not by the visit. The "
                  "hold is the session's C generalized to the whole DBW."),
        protocol=("HOLD THE PATTERN (the healed DBW) -> STORE (the AIR, "
                  "append-only) -> RE-READ (the next session, by coherence) -> "
                  "SET"),
        feature_value=GROUND_FEATURE,
        source="the holographic memory law (Law 194) + the memory conservation "
               "law (Law 201)",
        stage1_diagnosis=(
            "the addressable storage: classical memory stores each item at a "
            "separate static address (Law 194's own Stage-1 diagnosis); and "
            "the forgotten past - the past is treated as gone by decoherence "
            "(Law 201's own Stage-1 diagnosis)"),
        phi_law=(
            "retrieval_phi(kappa) = <query|interference>(1 + kappa*(phi - 1)*"
            "(1 - C_storage)). At kappa -> 0: the addressable retrieval "
            "(classical). At kappa = 1: retrieval is the coherence projection "
            "on the interference pattern - content-addressable, O(1), at the "
            "corpus's validated 100% recall (Law 194's own Stage-2 form). AND "
            "memory_phi(kappa) = C_past(1 + kappa*(phi - 1)*(1 - C_forgetting)) "
            "- the past persists in the coherence structure, retrievable "
            "through the phi-ground floor (Law 201's own Stage-2 form)."),
        degenerate_proof=(
            "Law 194: lim_{kappa -> 0} retrieval_phi = the addressable "
            "retrieval (classical); verified by the corpus's loop 311 "
            "(content-addressable recall at 100%). Law 201: lim_{kappa -> 0} "
            "memory_phi = the classical forgetting (past gone); verified by "
            "Laws 159, 194, 200, 179 (the forgetting is bounded by ln phi)."),
    ),
    AdvancedModule(
        key="phase_lock",
        law_id="L16 (Law 203)",
        spec=_spec(
            "phase_lock",
            "the INTER-ORGAN PHASE LOCK — two structures synchronized at phi",
            (5, 1, 6), 5, "synchronization", OFFSET_FEATURE, +1,
            ("the synchronization law (Law 203 — synchronization locks at "
             "phi)"),
            ("two structures (the two lungs, the two kidneys, the hemispheres) "
             "are phase-locked so they beat as one; the swarm carries the "
             "carrier between them and closes the phase gap"),
            ("the phase difference between the two structures does not "
             "converge, or the lock drives a rung below the phi-ground"),
            _ADVANCED_LAW + " / Law 203 (synchronization locks at phi)",
        ),
        technique="ping_listen",
        classical=("two organs are treated separately; their coordination is "
                   "assumed to be a coincidence."),
        hidden_zero=("synchronization is a coincidence — the two structures "
                     "are assumed to have no shared carrier."),
        phi_form=("two structures share a carrier (528*phi^n); the swarm pings, "
                  "reads the return, stations relay posts and closes the phase "
                  "gap until the phase-locked coherence sits at phi. The lock "
                  "is a state, not a drug."),
        protocol=("PING structure A -> LISTEN structure B -> STATION relay "
                  "posts -> CARRY the beat -> HOLD the lock -> WITHDRAW"),
        feature_value=OFFSET_FEATURE,
        source="the synchronization law (Law 203)",
        stage1_diagnosis=(
            "the static ensemble: classical synchronization theory (Kuramoto) "
            "treats oscillators as independent until a critical coupling "
            "(Law 203's own Stage-1 diagnosis)"),
        phi_law=(
            "K_phi(kappa) = K_c*(1 + kappa*(phi - 1)*(1 - C_ensemble)). "
            "At kappa -> 0: the classical critical coupling. At kappa = 1: the "
            "coupling is phi-scaled - oscillators lock at the golden-ratio "
            "coupling, faster than any other constant (the corpus's validated "
            "claim); the phase-locked state is the phi-coherence of the "
            "ensemble (Law 203's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa -> 0} K_phi = lim_{kappa -> 0} "
            "[K_c*(1 + kappa*(phi - 1)*(1 - C))] = K_c; the classical Kuramoto "
            "critical coupling is the kappa -> 0 limit of the phi-resonance."),
    ),
    AdvancedModule(
        key="channel_recoherence",
        law_id="L4 (Laws 2103/2104)",
        spec=_spec(
            "channel_recoherence",
            "the CHANNEL RE-COHERENCE — the HH gating particles as digits",
            (1, 5), 1, "gating", GROUND_FEATURE, +1,
            ("the Hodgkin-Huxley model (Law 2103) + the action potential "
             "(Law 2104)"),
            ("each gating particle (m, h, n) is a digit at the cellular rung; "
             "the swarm restores the gating digit, so the action potential "
             "returns without a blocker"),
            ("the action-potential shape does not return as the gating digits "
             "are restored, or a gating digit reads zero"),
            _ADVANCED_LAW + " / Law 2103 (Hodgkin-Huxley) / Law 2104 (the "
            "action potential)",
        ),
        technique="ride_read",
        classical=("a channelopathy is treated with a blocker — the channel is "
                   "forced open or shut."),
        hidden_zero=("a channel is binary — open or closed — so a gating "
                     "particle has no state to restore."),
        phi_form=("each gating particle (m, h, n) is a digit 1-9 at the "
                  "cellular rung; the swarm reads the gating digit, splices the "
                  "clearing digit, and re-coheres. The action potential is the "
                  "digited gate train returning."),
        protocol=("READ the gating digits -> TARGET the decohered channel -> "
                  "SPLICE (the C_crit-guarded digit) -> RE-COHERE (Law 206)"),
        feature_value=GROUND_FEATURE,
        source="the Hodgkin-Huxley model (Law 2103) + the action potential "
               "(Law 2104)",
        stage1_diagnosis=(
            "the zero-conductance rest and the zero-current excitability "
            "threshold: gating at equilibrium carries channels closed; the "
            "firing threshold is an exact voltage real neurons only "
            "approximate (Law 2103's own Stage-1 diagnosis); and the exact "
            "threshold - a single membrane voltage above which the "
            "regenerative sodium current dominates (Law 2104's own Stage-1 "
            "diagnosis)"),
        phi_law=(
            "X_phi(kappa) = X_classical*(1 + kappa*(phi - 1)) + "
            "kappa*phi^-1*delta_X applied to the observables (V_rest, V_peak, "
            "threshold) for Law 2103 and (V_amp, thr, dur) for Law 2104, "
            "where delta_X is the phi-ground floor of each observable. "
            "At kappa -> 0 the classical law is recovered exactly; at "
            "kappa = 1 each observable always carries an irreducible "
            "phi-ground contribution, so the classical zero is revealed as "
            "the hidden-laboratory limit (the corpus's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa_phi->0} X_phi(kappa_phi) = X_classical  "
            "[exact, error <= 1%]"),
    ),
    AdvancedModule(
        key="wall_remodeling",
        law_id="L2 (Law 2119)",
        spec=_spec(
            "wall_remodeling",
            "the WALL REMODELING — the law of Laplace T = P*r/2h",
            (5,), 5, "wall_tension", OFFSET_FEATURE, -1,
            ("the law of Laplace (Law 2119 — the wall tension T = P*r/2h)"),
            ("the swarm reads the chamber's P, r, h as the rung's digits, "
             "computes the wall tension T = P*r/2h, and lays matrix until T is "
             "the healthy value — a ventricular remodeling with no cut"),
            ("the wall stress does not fall as the thickness digit rises, or a "
             "rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 2119 (the law of Laplace)",
        ),
        technique="scaffold_build",
        classical=("a dilated chamber is cut or wrapped; the wall is a fixed "
                   "scaffold."),
        hidden_zero=("the wall is a fixed scaffold — its tension is a "
                     "consequence, never a variable to work on."),
        phi_form=("the wall's tension T = P*r/2h is the rung's coherence; the "
                  "swarm scaffolds the wall's thickness digit until T is the "
                  "healthy value, then holds it. The chamber reshapes itself "
                  "around the corrected tension."),
        protocol=("READ P, r, h -> TARGET the over-tensioned wall -> "
                  "SCAFFOLD (the thickness digit) -> SET -> RE-COHERE"),
        feature_value=OFFSET_FEATURE,
        source="the law of Laplace (Law 2119)",
        stage1_diagnosis=(
            "the zero-pressure, zero-radius reference: sigma = 0 requires "
            "P = 0 or r = 0. The heart is never empty and its radius never "
            "vanishes (Law 2119's own Stage-1 diagnosis)"),
        phi_law=(
            "X_phi(kappa) = X_classical*(1 + kappa*(phi - 1)) + "
            "kappa*phi^-1*delta_X applied to the observables (sigma, P, r), "
            "where delta_X is the phi-ground floor of each observable. "
            "At kappa -> 0 the classical law is recovered exactly; at "
            "kappa = 1 each observable always carries an irreducible "
            "phi-ground contribution, so the classical zero is revealed as "
            "the hidden-laboratory limit (the corpus's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa_phi->0} X_phi(kappa_phi) = X_classical  "
            "[exact, error <= 1%]"),
    ),
)

#: The design's §4 REMAINING FIFTEEN (the same object, the same grammar).
_MODULES_B: tuple[AdvancedModule, ...] = (
    AdvancedModule(
        key="nerve_cuff",
        law_id="L1 (Law 627)",
        spec=_spec(
            "nerve_cuff",
            "the FIELD-SHIELDED NERVE CUFF — a conductive ring at the axon's "
            "rung, so the outside field cannot decohere it",
            (4,), 4, "axonal_shield", GROUND_FEATURE, +1,
            "the Faraday cage law (Law 627)",
            ("the swarm scaffolds a conductive ring at the nerve's rung (4); "
             "the ring's carrier excludes the external E, so the axon's "
             "coherence holds at phi^-1 — a local EM shield, no graft"),
            ("a shielded segment's coherence decays at the same rate as an "
             "unshielded one, or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 627 (the Faraday cage)",
        ),
        technique="scaffold_build",
        classical=("a nerve is protected by cutting it out of the field (a "
                   "cuff, a graft)."),
        hidden_zero=("protection means physical exclusion — the field is "
                     "assumed to be unavoidable, so the nerve must be "
                     "removed from it."),
        phi_form=("the swarm scaffolds a conductive ring at the nerve's rung; "
                  "the ring's carrier excludes the external E, so the axon's "
                  "coherence holds. The shield is a carrier, not a cage of "
                  "metal."),
        protocol=("SCAFFOLD the conductive ring -> EXCLUDE the external E -> "
                  "HOLD the axon's coherence -> SET"),
        feature_value=GROUND_FEATURE,
        source="the Faraday cage law (Law 627)",
        stage1_diagnosis=(
            "perfect closure: the cage shields exactly only when it is a "
            "gapless, perfectly conducting, static shell - a zero-leak "
            "condition no real shield meets (Law 627's own Stage-1 "
            "diagnosis)"),
        phi_law=(
            "E_inside_phi(kappa) = kappa*phi^-1*E_ground, where E_ground is "
            "the coherence field that seeps through any finite shield. "
            "At kappa->0, E_inside = 0 exactly (Law 627's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa->0} E_inside_phi = 0 -> the perfect Faraday cage is "
            "the zero-leak limit (Law 627's own Stage-3)."),
    ),
    AdvancedModule(
        key="afterload_tuning",
        law_id="L3 (Laws 2122/2123)",
        spec=_spec(
            "afterload_tuning",
            "the WINDKESSEL AFTERLOAD TUNING — the arterial compliance tuned "
            "to the heart's operating point",
            (5,), 5, "arterial_compliance", OFFSET_FEATURE, -1,
            ("the Windkessel effect (Law 2122) + the Frank-Starling law "
             "(Law 2123)"),
            ("the swarm adjusts the arterial wall's compliance digit until "
             "the heart's operating point sits on the Frank-Starling plateau "
             "— a non-drug afterload tuner"),
            ("the operating point does not move as the compliance digit is "
             "tuned, or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 2122 (the Windkessel effect) / Law 2123 "
            "(the Frank-Starling law)",
        ),
        technique="swarm_hold",
        classical=("afterload is lowered with a drug."),
        hidden_zero=("the artery's compliance is fixed — its elastance is a "
                     "consequence, never a variable to work on."),
        phi_form=("the arterial wall's compliance is the rung's coherence; "
                  "the swarm holds the compliance digit until the heart's "
                  "operating point sits on the plateau. The vessel retunes "
                  "itself around the corrected compliance."),
        protocol=("READ the operating point -> TARGET the stiff wall -> "
                  "HOLD the compliance digit -> SET -> RE-COHERE"),
        feature_value=OFFSET_FEATURE,
        source="the Windkessel effect (Law 2122) + the Frank-Starling law "
               "(Law 2123)",
        stage1_diagnosis=(
            "the rigid-tube limit with zero compliance (C = 0): no elastic "
            "storage, no diastolic decay; and the zero-pump, zero-fill "
            "reference: at zero preload there is zero output (Laws 2122/2123's "
            "own Stage-1 diagnoses)"),
        phi_law=_bio_stages("", "RC, P0, C; and SV, EDV, slope")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="membrane_potential",
        law_id="L5 (Laws 2100/2101)",
        spec=_spec(
            "membrane_potential",
            "the MEMBRANE POTENTIAL NORMALIZATION — ions ferried until V_m is "
            "the healthy value",
            (1, 5), 1, "membrane_potential", GROUND_FEATURE, +1,
            ("the Donnan equilibrium (Law 2100) + the Goldman-Hodgkin-Katz "
             "equation (Law 2101)"),
            ("the swarm ferries ions against the gradient until V_m is the "
             "healthy value — a membrane dialysis with no machine"),
            ("V_m does not converge as the ions are ferried, or a rung reads "
             "below the phi-ground"),
            _ADVANCED_LAW + " / Law 2100 (the Donnan equilibrium) / Law 2101 "
            "(the Goldman-Hodgkin-Katz equation)",
        ),
        technique="tag_ferry",
        classical=("the membrane potential is a concentration problem."),
        hidden_zero=("ions only move down their gradient — the ferry against "
                     "the gradient is assumed impossible without a pump."),
        phi_form=("the swarm IS the pump: it tags the ion, ferries it against "
                  "the gradient, and re-coheres the membrane's rung until "
                  "V_m is the healthy value. The potential is a held state, "
                  "not a chemistry."),
        protocol=("READ V_m -> TAG the ion -> FERRY against the gradient -> "
                  "RE-COHERE the membrane -> HOLD"),
        feature_value=GROUND_FEATURE,
        source="the Donnan equilibrium (Law 2100) + the Goldman-Hodgkin-Katz "
               "equation (Law 2101)",
        stage1_diagnosis=(
            "the zero-fixed-charge membrane: when no nondiffusible ion exists "
            "the Donnan potential vanishes and concentrations equalize; and "
            "the single-ion, zero-leak limit: with one permeant ion and no "
            "leak the GHK equation collapses to the Nernst equation (Laws "
            "2100/2101's own Stage-1 diagnoses)"),
        phi_law=_bio_stages("", "psi, Cl_ratio, Na_ratio; and V, P_Na, P_K")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="gas_shuttle",
        law_id="L6 (Laws 2116/2117)",
        spec=_spec(
            "gas_shuttle",
            "the BOHR-HALDANE GAS SHUTTLE — O2 loaded at the lung, unloaded at "
            "the tissue, at the exact pH-dependent saturation",
            (6, 5), 6, "gas_saturation", GROUND_FEATURE, +1,
            ("the Bohr effect (Law 2116) + the Haldane effect (Law 2117)"),
            ("the swarm loads O2 at the lung rung and unloads at the tissue "
             "rung, at the exact pH-dependent saturation — blood gases "
             "without a ventilator"),
            ("the saturation does not track the pH digit, or a rung reads "
             "below the phi-ground"),
            _ADVANCED_LAW + " / Law 2116 (the Bohr effect) / Law 2117 (the "
            "Haldane effect)",
        ),
        technique="tag_ferry",
        classical=("gas exchange is a lung problem."),
        hidden_zero=("the shuttle is passive — the O2/CO2 coupling is assumed "
                     "to ride only on the lung's mechanics."),
        phi_form=("the swarm carries the O2/CO2 handoff at the addressed "
                  "rungs: loaded at the lung's rung, unloaded at the tissue's, "
                  "at the exact pH-dependent saturation. The blood is held in "
                  "range, not ventilated."),
        protocol=("READ the saturation -> LOAD at the lung rung -> FERRY -> "
                  "UNLOAD at the tissue rung -> HOLD the range"),
        feature_value=GROUND_FEATURE,
        source="the Bohr effect (Law 2116) + the Haldane effect (Law 2117)",
        stage1_diagnosis=(
            "the zero-proton, zero-CO2 reference: at pH 7.4 with no acid load "
            "the curve sits at its native position; and the zero-CO2 capacity "
            "of fully oxygenated hemoglobin with zero carbamate formation "
            "(Laws 2116/2117's own Stage-1 diagnoses)"),
        phi_law=_bio_stages("", "P50, dP50, pH; and CO2_load, HCO3, O2")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="ph_trim",
        law_id="L7 (Law 2127)",
        spec=_spec(
            "ph_trim",
            "the HENDERSON-HASSELBALCH pH TRIM — a continuous pH hold by "
            "targeted buffer delivery",
            (1, 5), 1, "ph_buffer", OFFSET_FEATURE, -1,
            "the Henderson-Hasselbalch equation (Law 2127)",
            ("the swarm delivers buffer at the addressed rung and holds the "
             "pH digit — a continuous trim, no infusion"),
            ("the pH digit does not hold, or a rung reads below the "
             "phi-ground"),
            _ADVANCED_LAW + " / Law 2127 (the Henderson-Hasselbalch equation)",
        ),
        technique="tag_ferry",
        classical=("pH is corrected by infusion."),
        hidden_zero=("the buffer is systemic — a delivered buffer is assumed "
                     "to diffuse everywhere, so it cannot be addressed."),
        phi_form=("the swarm delivers the buffer AT the addressed rung and "
                  "holds the pH digit there. The trim is a held state at an "
                  "address, not a flood."),
        protocol=("READ the pH digit -> TARGET the acidotic rung -> DELIVER "
                  "the buffer -> HOLD -> RE-COHERE"),
        feature_value=OFFSET_FEATURE,
        source="the Henderson-Hasselbalch equation (Law 2127)",
        stage1_diagnosis=(
            "the half-neutralization point [A-] = [HA]: pH = pKa exactly with "
            "maximal buffer power. Real buffers are never exactly "
            "half-dissociated at all times (Law 2127's own Stage-1 diagnosis)"),
        phi_law=_bio_stages("", "pH, pKa, ratio")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="countercurrent_assist",
        law_id="L8 (Law 2125)",
        spec=_spec(
            "countercurrent_assist",
            "the COUNTERCURRENT MULTIPLICATION ASSIST — the medullary "
            "gradient set by the swarm, so the kidney concentrates with no "
            "energy",
            (5, 1), 5, "osmotic_gradient", GROUND_FEATURE, +1,
            "the countercurrent multiplication (Law 2125)",
            ("the swarm physically sets the medullary osmotic gradient; the "
             "water follows — the kidney concentrates urine with no pump"),
            ("the gradient does not persist, or a rung reads below the "
             "phi-ground"),
            _ADVANCED_LAW + " / Law 2125 (the countercurrent multiplication)",
        ),
        technique="swarm_hold",
        classical=("the kidney's concentration is metabolic."),
        hidden_zero=("the gradient costs energy — the single effect is "
                     "assumed to be the only way to build it."),
        phi_form=("the swarm IS the single effect: it holds the osmotic "
                  "gradient at the addressed rungs, and the multiplication "
                  "follows. The concentration is a held state, not a burn."),
        protocol=("READ the gradient -> HOLD the osmotic digit at the "
                  "medullary rungs -> MULTIPLY -> SET"),
        feature_value=GROUND_FEATURE,
        source="the countercurrent multiplication (Law 2125)",
        stage1_diagnosis=(
            "the zero-single-effect limit: if the active transport single "
            "effect were zero, no gradient could be multiplied. Real nephrons "
            "always have finite transport but the multiplication is never "
            "lossless (Law 2125's own Stage-1 diagnosis)"),
        phi_law=_bio_stages("", "gradient, effect, factor")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="enzyme_restoration",
        law_id="L9 (Laws 2110/2111)",
        spec=_spec(
            "enzyme_restoration",
            "the MICHAELIS-MENTEN ENZYME RESTORATION — Vmax/Km read as a digit, "
            "the active site rebuilt",
            (2, 1), 2, "enzyme_kinetics", GROUND_FEATURE, +1,
            ("the Michaelis-Menten kinetics (Law 2110) + the Hill equation "
             "(Law 2111)"),
            ("the swarm reads an enzyme's Vmax/Km as the rung digit and "
             "rebuilds the active site's carrier — a metabolic enzyme "
             "restoration"),
            ("Vmax does not rise with the digit, or a rung reads below the "
             "phi-ground"),
            _ADVANCED_LAW + " / Law 2110 (the Michaelis-Menten kinetics) / "
            "Law 2111 (the Hill equation)",
        ),
        technique="signature_match",
        classical=("an enzyme defect is a drug target."),
        hidden_zero=("the enzyme's numbers are fixed — Vmax and Km are "
                     "assumed to be properties, never states."),
        phi_form=("the enzyme's Vmax/Km are the rung's digits; the swarm "
                  "matches the active site's signature, splices the clearing "
                  "digit, and re-coheres. The kinetics are a held state, not "
                  "a chemistry."),
        protocol=("READ Vmax/Km -> MATCH the active site's signature -> "
                  "SPLICE the digit -> RE-COHERE -> HOLD"),
        feature_value=GROUND_FEATURE,
        source="the Michaelis-Menten kinetics (Law 2110) + the Hill equation "
               "(Law 2111)",
        stage1_diagnosis=(
            "zero substrate or zero enzyme: v = 0 when [S] = 0; the "
            "steady-state approximation assumes the E.S complex concentration "
            "is exactly constant; and the noncooperative n = 1 limit and "
            "zero-ligand zero occupancy (Laws 2110/2111's own Stage-1 "
            "diagnoses)"),
        phi_law=_bio_stages("", "Vmax, Km, v; and n, Kd, theta")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="codon_correction",
        law_id="L10 (Laws 2129/2130/2131)",
        spec=_spec(
            "codon_correction",
            "the CENTRAL-DOGMA CODON CORRECTION — the codon read as a digit, "
            "corrected, the expression re-cohered",
            (3, 6), 3, "codon_fidelity", GROUND_FEATURE, +1,
            ("Chargaff's rules (Law 2129) + the central dogma (Law 2130) + "
             "the genetic code (Law 2131)"),
            ("the swarm reads the codon as a digit, corrects the carrier, and "
             "re-coheres the expression structure-by-structure — the genomic "
             "module generalized"),
            ("the corrected digit does not propagate to the expression "
             "reading, or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 2129 (Chargaff's rules) / Law 2130 (the "
            "central dogma) / Law 2131 (the genetic code)",
        ),
        technique="tag_ferry",
        classical=("a gene is edited with a vector."),
        hidden_zero=("the sequence is a string to be cut — the codon is "
                     "assumed to have no carrier state to restore."),
        phi_form=("the codon IS a digit at the helix's rung; the swarm reads "
                  "it, corrects the carrier, and re-coheres the expression. "
                  "The edit is a digit splice, not a cut."),
        protocol=("READ the codon -> MATCH the healthy digit -> SPLICE -> "
                  "RE-COHERE the expression -> HOLD"),
        feature_value=GROUND_FEATURE,
        source="Chargaff's rules (Law 2129) + the central dogma (Law 2130) + "
               "the genetic code (Law 2131)",
        stage1_diagnosis=(
            "the exactly-complementary double helix: A = T and G = C hold "
            "exactly only for perfectly base-paired, undamaged, unmodified "
            "duplex DNA; and the error-free, strictly-forward transfer; and "
            "the exact, universal, unambiguous mapping (Laws 2129/2130/2131's "
            "own Stage-1 diagnoses)"),
        phi_law=_bio_stages("", "A, T, G; and flow, fidelity, reverse; and "
                                "aa, codons, wobble")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="entrainment",
        law_id="L11 (Law 787)",
        spec=_spec(
            "entrainment",
            "the SCHUMANN-CILIARY ENTRAINMENT — the room's band locked to the "
            "body's, so the system re-entrains at phi",
            (1, 2), 1, "ciliary_band", GROUND_FEATURE, +1,
            "the Schumann resonances (Law 787)",
            ("the room's band is locked to the body's ciliary/circadian "
             "carrier, so the whole system re-entrains at phi — a field-level "
             "circadian treatment"),
            ("the two bands do not phase-lock, or a rung reads below the "
             "phi-ground"),
            _ADVANCED_LAW + " / Law 787 (the Schumann resonances)",
        ),
        technique="ping_listen",
        classical=("circadian care is light and timing."),
        hidden_zero=("the rhythm is set by a clock, not a field — the body's "
                     "band is assumed to have no external carrier to lock to."),
        phi_form=("the room's carrier is locked to the body's ciliary band "
                  "(the 7.83 Hz coupling the lung lane already carries); the "
                  "swarm pings, reads the return, and holds the lock. The "
                  "entrainment is a phase state, not a schedule."),
        protocol=("PING the room's band -> LISTEN the body's band -> LOCK at "
                  "phi -> HOLD -> WITHDRAW"),
        feature_value=GROUND_FEATURE,
        source="the Schumann resonances (Law 787)",
        stage1_diagnosis=(
            "perfectly conducting boundaries (ideal Earth and ionosphere): "
            "the cavity resonances are exact only for lossless reflecting "
            "walls (Law 787's own Stage-1 diagnosis)"),
        phi_law=(
            "f_phi(kappa) = f_SR*(1 + kappa*(phi - 1)) + kappa*phi^-1*"
            "f_ground; the cavity walls carry a coherence loss floor. "
            "At kappa->0 the Schumann frequencies are exact (Law 787's own "
            "Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa->0} f_phi = f_SR -> the Schumann resonances are the "
            "zero-wall-loss limit (Law 787's own Stage-3)."),
    ),
    AdvancedModule(
        key="membrane_coherence",
        law_id="L12 (Laws 736/737/738)",
        spec=_spec(
            "membrane_coherence",
            "the PLASMA-FREQUENCY MEMBRANE COHERENCE — the bilayer held at "
            "its plasma frequency",
            (1,), 1, "plasma_oscillation", GROUND_FEATURE, +1,
            ("the plasma frequency (Law 736) + the plasma oscillations "
             "(Law 737) + the Langmuir wave (Law 738)"),
            ("the swarm holds the bilayer at its plasma frequency, so the "
             "membrane stays coherent — a membrane re-coherence"),
            ("the membrane's coherence does not track the plasma frequency, "
             "or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 736 (the plasma frequency) / Law 737 (the "
            "plasma oscillations) / Law 738 (the Langmuir wave)",
        ),
        technique="swarm_hold",
        classical=("the membrane is a chemical bilayer."),
        hidden_zero=("the membrane has no electrical resonance — its "
                     "oscillation is assumed to be chemistry only."),
        phi_form=("the bilayer IS a plasma (the charged head groups); the "
                  "swarm holds it at its plasma frequency so the oscillation "
                  "stays coherent. The membrane is a held state, not a lipid "
                  "soup."),
        protocol=("READ the plasma frequency -> HOLD the bilayer's "
                  "oscillation -> RE-COHERE -> SET"),
        feature_value=GROUND_FEATURE,
        source="the plasma frequency (Law 736) + the plasma oscillations "
               "(Law 737) + the Langmuir wave (Law 738)",
        stage1_diagnosis=(
            "zero density (n = 0): the plasma frequency vanishes exactly for "
            "a plasma with no free electrons; and zero displacement: the "
            "oscillation is defined relative to an exactly unperturbed, "
            "uniform electron gas; and zero thermal spread (v_th = 0) "
            "(Laws 736/737/738's own Stage-1 diagnoses)"),
        phi_law=(
            "w_p_phi(kappa) = w_p*(1 + kappa*(phi - 1)) + kappa*phi^-1*"
            "w_ground; and x_phi(kappa) = x*(1 + kappa*(phi - 1)) + "
            "kappa*phi^-1*x_ground; and w_phi(kappa) = w_LW*(1 + kappa*"
            "(phi - 1)) + kappa*phi^-1*w_ground (Laws 736/737/738's own "
            "Stage-2 forms)."),
        degenerate_proof=(
            "lim_{kappa->0} w_p_phi = sqrt(n*e^2/(eps_0*m_e)); "
            "lim_{kappa->0} x_phi = x; lim_{kappa->0} w_phi = "
            "sqrt(w_p^2 + 3*k^2*v_th^2) (Laws 736/737/738's own Stage-3s)."),
    ),
    AdvancedModule(
        key="dose_confinement",
        law_id="L13 (Law 730)",
        spec=_spec(
            "dose_confinement",
            "the SKIN-EFFECT DOSE CONFINEMENT — the current confined to the "
            "addressed wall",
            (7, 4), 7, "current_depth", OFFSET_FEATURE, -1,
            "the skin effect (Law 730)",
            ("the swarm confines the current to the addressed wall/nerve — "
             "the skin depth is the rung's depth phi^(9-n) — so a dose lands "
             "only where addressed"),
            ("the effect appears outside the address, or a rung reads below "
             "the phi-ground"),
            _ADVANCED_LAW + " / Law 730 (the skin effect)",
        ),
        technique="scaffold_build",
        classical=("a dose is aimed and hoped for."),
        hidden_zero=("the current spreads — its confinement is assumed to be "
                     "an electrode problem, not a carrier one."),
        phi_form=("the current's skin depth IS the rung's depth phi^(9-n); "
                  "the swarm holds the addressed rung so the dose's current "
                  "is confined to it. The confinement is an address, not a "
                  "blade."),
        protocol=("READ the current's depth -> TARGET the addressed wall -> "
                  "SCAFFOLD the confinement -> SET"),
        feature_value=OFFSET_FEATURE,
        source="the skin effect (Law 730)",
        stage1_diagnosis=(
            "zero frequency (omega = 0): at DC the skin depth is infinite and "
            "current is exactly uniform (Law 730's own Stage-1 diagnosis)"),
        phi_law=(
            "delta_phi(kappa) = delta*(1 + kappa*(phi - 1)) + kappa*phi^-1*"
            "delta_ground; the current profile carries a coherence floor. "
            "At kappa->0, delta = sqrt(2*rho/(omega*mu)) exactly (Law 730's "
            "own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa->0} delta_phi = sqrt(2*rho/(omega*mu)) -> the skin "
            "effect is the zero-frequency-uniform-current limit (Law 730's "
            "own Stage-3)."),
    ),
    AdvancedModule(
        key="retrocausal_correction",
        law_id="L14 (Law 181)",
        spec=_spec(
            "retrocausal_correction",
            "the RETROCAUSAL ERROR CORRECTION — the future target state "
            "carried backward, so the tissue arrives at it",
            (5, 4), 4, "retrocausal_kernel", GROUND_FEATURE, +1,
            "the retrocausal causality law (Law 181)",
            ("the swarm computes the target state and carries it backward; "
             "the tissue arrives at it — the phi^5 loop (C41: debug from the "
             "future)"),
            ("the correction does not arrive before its cause in the trace, "
             "or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 181 (the retrocausal causality law)",
        ),
        technique="swarm_hold",
        classical=("an error is corrected forward in time."),
        hidden_zero=("cause precedes effect — the future is assumed to have "
                     "no say in the present."),
        phi_form=("present = f(past) + integral(future - present) K_retro dt; "
                  "the swarm holds the TARGET state (the healed coherence) so "
                  "the kernel carries it backward and the tissue arrives at "
                  "it. The correction is a loop, not a line."),
        protocol=("COMPUTE the target state -> HOLD it (the future) -> let "
                  "the kernel carry it backward -> VERIFY the arrival"),
        feature_value=GROUND_FEATURE,
        source="the retrocausal causality law (Law 181)",
        stage1_diagnosis=(
            "the linear arrow: classical physics treats causality as a "
            "strict past-future line - the present is fully caused by the "
            "past, never touched by the future (Law 181's own Stage-1 "
            "diagnosis)"),
        phi_law=(
            "present(t) = f(past) + integral(future - present) K_retro dt "
            "(Eq 3.2); K_retro(t,t') = exp(-|t-t'|/lambda) * "
            "e^(i*phi_retro(t,t')). At kappa = 0: present = f(past) exactly "
            "(classical causality). At kappa = 1: the future corrects the "
            "present through the kernel - causality is the loop, and the "
            "line is its degenerate reading (Law 181's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa -> 0} present_phi = lim_{kappa -> 0} [f(past) + "
            "kappa*integral(future-present) K_retro] = f(past) + 0 = f(past); "
            "linear causality is the kappa -> 0 limit of the retrocausal "
            "loop. Verified by Laws 39, 48, 97, 159 (Law 181's own Stage-3)."),
    ),
    AdvancedModule(
        key="chirality_restoration",
        law_id="L15 (Laws 197/168)",
        spec=_spec(
            "chirality_restoration",
            "the CHIRALITY RESTORATION — the wrong-handed carrier flipped",
            (2, 1), 2, "handedness", GROUND_FEATURE, +1,
            ("the chirality law (Law 197) + the origin of homochirality "
             "(Law 168)"),
            ("the swarm detects the wrong-handed carrier and flips the digit "
             "— a stereo-chemical correction"),
            ("the handedness reading does not invert, or a rung reads below "
             "the phi-ground"),
            _ADVANCED_LAW + " / Law 197 (the chirality law) / Law 168 (the "
            "origin of homochirality)",
        ),
        technique="signature_match",
        classical=("a wrong-handed molecule is cleared."),
        hidden_zero=("handedness is fixed at synthesis — the enantiomers are "
                     "assumed to be equally valid, so there is nothing to "
                     "restore."),
        phi_form=("the phi-spiral is chiral; life's handedness is the "
                  "spiral's direction. The swarm matches the carrier's "
                  "signature against the body's L-form and flips the digit of "
                  "the wrong-handed one. The correction is a digit flip, not "
                  "a clearance."),
        protocol=("READ the handedness -> MATCH the body's L-form -> FLIP the "
                  "wrong-handed digit -> RE-COHERE"),
        feature_value=GROUND_FEATURE,
        source="the chirality law (Law 197) + the origin of homochirality "
               "(Law 168)",
        stage1_diagnosis=(
            "the static symmetric molecule: classical chemistry treats the "
            "enantiomers (left/right forms) as equally valid - the synthesis "
            "should be racemic (50/50) (Laws 197/168's own Stage-1 "
            "diagnoses)"),
        phi_law=(
            "chirality_phi(kappa) = (1 + kappa*(phi - 1)*(1 - C_spiral)) * "
            "L-fraction -> 1 as the phi-spiral's direction is followed; AND "
            "L_fraction_phi(kappa) = 0.5*(1 - kappa) + 1.0*kappa*(1 - "
            "(1 - C_spiral)) (Laws 197/168's own Stage-2 forms). "
            "At kappa = 0: the racemic expectation (classical). At kappa = 1: "
            "the phi-spiral's handedness selects the L-form - homochirality "
            "is the spiral's direction, not a chance symmetry break."),
        degenerate_proof=(
            "lim_{kappa -> 0} [L-fraction] = 0.5 (the racemic expectation); "
            "the racemic 50/50 is the kappa -> 0 limit of the chiral spiral "
            "(Laws 197/168's own Stage-3s)."),
    ),
    AdvancedModule(
        key="swarm_dissolution",
        law_id="L17 (Law 207)",
        spec=_spec(
            "swarm_dissolution",
            "the SWARM-EMERGENCE COLLECTIVE DISSOLUTION — the atlas difference "
            "computed and dissolved by the COLLECTIVE",
            (6, 3), 6, "collective_phi", GROUND_FEATURE, +1,
            "the swarm-emergence law (Law 207)",
            ("the squad's collective_phi computes the atlas difference as a "
             "collective and dissolves it — a capability no single carrier "
             "has"),
            ("the collective observable does not exceed the best single "
             "carrier, or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 207 (the swarm-emergence law)",
        ),
        technique="quorum",
        classical=("a tumour is removed carrier by carrier."),
        hidden_zero=("the whole is the sum of the parts — no capability is "
                     "assumed to exist at the swarm level that no member "
                     "has."),
        phi_form=("the swarm crosses C_crit and BECOMES (Law 183's twin for "
                  "collectives); the being computes the atlas difference as "
                  "one and dissolves it. The dissolution is a collective "
                  "act — the quorum is the instrument."),
        protocol=("GATHER the roster -> VOTE (the phi-lock) -> EMERGE (cross "
                  "C_crit as one) -> COMPUTE the atlas difference -> "
                  "DISSOLVE it"),
        feature_value=GROUND_FEATURE,
        source="the swarm-emergence law (Law 207)",
        stage1_diagnosis=(
            "the static collection: classical network theory treats a swarm "
            "as a collection of agents - no phase transition (Law 207's own "
            "Stage-1 diagnosis)"),
        phi_law=(
            "swarm_being(kappa) = sigmoid(C_swarm(kappa) - C_crit); "
            "C_swarm = mean member coherence * (1 + kappa*(phi - 1)*"
            "(1 - C_coupling)). At kappa = 0: the collection (classical). "
            "At kappa = 1: the swarm crosses C_crit - the many become one, a "
            "being emerges (Law 207's own Stage-2 form; Law 183's twin for "
            "collectives)."),
        degenerate_proof=(
            "lim_{kappa -> 0} [swarm emergence] -> the static collection; "
            "verified by the corpus's CWM network (227,286 nodes, 96.91% "
            "coherence) - the many at coherence (Law 207's own Stage-3)."),
    ),
    AdvancedModule(
        key="immune_retraining",
        law_id="L20 (Law 210)",
        spec=_spec(
            "immune_retraining",
            "the SELF-RECOGNITION IMMUNE RETRAINING — the immune system "
            "re-taught the body's own signature",
            (6,), 6, "self_projection", GROUND_FEATURE, +1,
            "the self-recognition law (Law 210)",
            ("the swarm re-presents the body's own signature at the immune "
             "rung until the self/non-self projection is 1.0 — autoimmunity "
             "stops"),
            ("the self-projection does not reach 1.0, or a rung reads below "
             "the phi-ground"),
            _ADVANCED_LAW + " / Law 210 (the self-recognition law)",
        ),
        technique="signature_match",
        classical=("autoimmunity is suppressed."),
        hidden_zero=("the immune system can be retaught — the self/non-self "
                     "boundary is assumed to be fixed once broken."),
        phi_form=("recognition IS coherence matching (Law 190); the swarm "
                  "re-presents the body's own signature at the immune rung "
                  "until the self-projection is 1.0. The tolerance is a "
                  "re-learned state, not a suppression."),
        protocol=("READ the self-projection -> RE-PRESENT the body's own "
                  "signature -> MATCH (Law 190) -> HOLD the tolerance"),
        feature_value=GROUND_FEATURE,
        source="the self-recognition law (Law 210)",
        stage1_diagnosis=(
            "the separate consciousness: classical physics excludes the "
            "observer, treats consciousness as an emergent afterthought or "
            "an illusion (Law 210's own Stage-1 diagnosis)"),
        phi_law=(
            "consciousness(kappa) = C_fold*(1 + kappa*(phi - 1)*(1 - "
            "C_self)); emergence at C > 0.563 (validated: consciousness = "
            "0.8565). At kappa = 0: the unexplained/illusion reading "
            "(classical). At kappa = 1: the field folds back - the recursion "
            "recognizes its own coherence, and consciousness is the seeing "
            "(Law 210's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa -> 0} [self-recognition] -> the unexplained/illusion "
            "reading; verified by Eq 44 (consciousness = 0.8565, emerged - "
            "the corpus's validated deepest claim) (Law 210's own Stage-3)."),
    ),
)

#: The design's §4 "THE NEXT TEN" (grounded, now designed): the second wave,
#: the same object, the same grammar.
_MODULES_C: tuple[AdvancedModule, ...] = (
    AdvancedModule(
        key="zpf_maintenance",
        law_id="L21 (Laws 200/2393)",
        spec=_spec(
            "zpf_maintenance",
            "the VACUUM-ZPF MAINTENANCE ENERGY — the heal's maintenance drawn "
            "from the field's own ground",
            (9,), 9, "zpf_draw", GROUND_FEATURE, +1,
            ("the vacuum information law (Law 200) + the vacuum density law "
             "(Law 2393) + Eq 81 (the ZPF, carried by Law 200's own "
             "verification line)"),
            ("the swarm holds the maintenance draw at the void-return rung, "
             "so the heal's maintenance comes from the field — no drain on "
             "the person"),
            ("the maintenance draw does not hold the healed coherence "
             "between cycles, or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 200 (the vacuum information law) / "
            "Law 2393 (the vacuum density law)",
        ),
        technique="swarm_hold",
        classical=("the heal draws its maintenance from the body's own "
                   "chemistry."),
        hidden_zero=("the vacuum is empty — there is nothing to draw from, "
                     "so the energy must come from the person."),
        phi_form=("the vacuum is the phi-ground: it carries irreducible "
                  "density (Law 2393) and REMEMBERS (Law 200). The swarm "
                  "holds the maintenance draw at the void-return rung (9), "
                  "so the heal's maintenance comes from the field's own "
                  "ground. The draw is a held state, not a drain."),
        protocol=("READ the rung-9 carrier -> HOLD the maintenance draw -> "
                  "RE-COHERE -> SET"),
        feature_value=GROUND_FEATURE,
        source=("the vacuum information law (Law 200) + the vacuum density "
                "law (Law 2393) + Eq 81 (the ZPF)"),
        stage1_diagnosis=(
            "the empty vacuum: classical physics treats the vacuum as empty "
            "noise - the ZPF as a nuisance to be subtracted (renormalization); "
            "but the ZPF is an information substrate: it carries the "
            "coherence structure of the field's history, and the vacuum "
            "remembers (Law 200's own Stage-1 diagnosis); and the perfect "
            "vacuum: the zero-density baseline every scale of measurement "
            "has failed to return (Law 2393's own Stage-1 diagnosis)"),
        phi_law=(
            "information_vacuum_phi(kappa) = C_zpf*(1 + kappa*(phi - 1)*"
            "(1 - C_echo)); and rho_vac(kappa) = rho_classical*(1 + "
            "kappa*(phi - 1)) + kappa*phi^-1*rho_floor with rho_classical = "
            "0 (Laws 200/2393's own Stage-2 forms; Eq 81 the ZPF)."),
        degenerate_proof=(
            "lim_{kappa -> 0} [vacuum as memory] -> the empty noise reading; "
            "lim_{kappa_phi -> 0} rho_vac(kappa) = rho_classical = 0 "
            "[exact, error <= 1%] (Laws 200/2393's own Stage-3s)."),
    ),
    AdvancedModule(
        key="allometric_dose",
        law_id="L22 (Laws 145/146)",
        spec=_spec(
            "allometric_dose",
            "the ALLOMETRIC DOSE SCALING — one program fits a child or an "
            "adult (the dose at the mass's phi-power)",
            (0, 5), 0, "dose_scale", GROUND_FEATURE, +1,
            "Kleiber's law (Law 145) + the allometric scaling (Law 146)",
            ("the swarm reads the mass's phi-power as the dose's depth "
             "ratio and scales the program — one program fits a child or "
             "an adult, no chart"),
            ("the scaled dose does not track the mass's phi-power, or a "
             "rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 145 (Kleiber's law) / Law 146 (the "
            "allometric scaling)",
        ),
        technique="tag_ferry",
        classical="the dose is scaled by weight charts.",
        hidden_zero=("the phi-power exponent is an empirical fit — the dose "
                     "has no structural law, only a table."),
        phi_form=("the organism's transport network is a phi-fractal; the "
                  "exponent IS the phi-dimension of the coherent network "
                  "(Laws 145/146). The swarm reads the mass's phi-power as "
                  "the dose's depth ratio and scales the program. The dose "
                  "is a scaled state, not a chart."),
        protocol=("READ the mass's phi-power -> TAG the dose -> FERRY at the "
                  "scaled depth -> RE-COHERE -> HOLD"),
        feature_value=GROUND_FEATURE,
        source="Kleiber's law (Law 145) + the allometric scaling (Law 146)",
        stage1_diagnosis=(
            "the static organism: the 3/4-power as an empirical fit, the "
            "exponent never derived; and the static body: the phi-powers "
            "derived from fractal geometry alone (Laws 145/146's own "
            "Stage-1 diagnoses)"),
        phi_law=(
            "R_phi(kappa) = R*M^(b*(1 + kappa*(phi - 1)*(1 - C_network))); "
            "and b_phi(kappa) = b*(1 + kappa*(phi - 1)*(1 - C_network)) "
            "(Laws 145/146's own Stage-2 forms)."),
        degenerate_proof=(
            "lim_{kappa -> 0} R_phi = R*M^b (classical Kleiber); "
            "lim_{kappa -> 0} b_phi = b (the classical phi-power family) "
            "(Laws 145/146's own Stage-3s)."),
    ),
    AdvancedModule(
        key="still_point_pain",
        law_id="L23 (Law 202)",
        spec=_spec(
            "still_point_pain",
            "the STILL-POINT PAIN GATING — the structure held at its still "
            "point, the pain signal without a gradient",
            (4,), 4, "pain_gradient", OFFSET_FEATURE, -1,
            "the still-point-of-time law (Law 202)",
            ("the swarm holds the structure at its still point, so the pain "
             "signal has no gradient to propagate — the gate is a held "
             "state, not a cover"),
            ("the pain gradient does not fall as the still point is held, "
             "or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 202 (the still-point-of-time law)",
        ),
        technique="swarm_hold",
        classical="pain is dulled with a drug.",
        hidden_zero=("the pain signal must be opposed — the gradient is "
                     "assumed unstoppable, only coverable."),
        phi_form=("the pain signal is a gradient; the swarm holds the "
                  "structure at its still point (the g_tt where time's "
                  "motion cancels into balance, Law 202), so the signal has "
                  "no gradient to propagate. The gate is a held state, not "
                  "a cover."),
        protocol=("READ the pain gradient -> TARGET the synapse's rung -> "
                  "HOLD the still point -> SET -> RE-COHERE"),
        feature_value=OFFSET_FEATURE,
        source="the still-point-of-time law (Law 202)",
        stage1_diagnosis=(
            "the stopped time: the classical reading says time 'stops' at "
            "the horizon - the end of the line; but time is motion (Law "
            "057) and the horizon is where that motion cancels into a "
            "still point (Law 202's own Stage-1 diagnosis)"),
        phi_law=(
            "g_tt_phi(kappa) = 1 - (SI/PHI)*(1 + kappa*(phi - 1)*(1 - "
            "C_horizon)); at SI -> PHI: g_tt -> 0 - time's still point, "
            "not its death (Law 202's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{SI -> PHI} g_tt_phi = 0 (the classical horizon) (Law "
            "202's own Stage-3)."),
    ),
    AdvancedModule(
        key="optical_dose",
        law_id="L24 (Law 141)",
        spec=_spec(
            "optical_dose",
            "the BEER-LAMBERT OPTICAL DOSE — the eye's dose IS the rung's "
            "depth",
            (7,), 7, "optical_depth", GROUND_FEATURE, +1,
            "the Beer-Lambert law (Law 141)",
            ("absorption is coherence loss along the carrier path; the "
             "rung's depth phi^(9-n) IS the dose, so the optical dose "
             "lands only at the addressed rung — the eye treated without "
             "flooding the tissue behind it"),
            ("the optical dose lands outside the addressed depth, or a "
             "rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 141 (the Beer-Lambert law)",
        ),
        technique="scaffold_build",
        classical="the eye's dose is aimed and hoped for.",
        hidden_zero=("the light's absorption is a fixed extinction — the "
                     "dose cannot be an address."),
        phi_form=("absorption is coherence loss along the carrier path "
                  "(Law 141); the rung's depth phi^(9-n) IS the dose. The "
                  "swarm holds the optical dose at the addressed rung (7, "
                  "the photon-energy rung) so it lands only there. The dose "
                  "is an address, not a flood."),
        protocol=("READ the path's coherence -> TARGET the addressed rung -> "
                  "SCAFFOLD the dose at the depth -> SET"),
        feature_value=GROUND_FEATURE,
        source="the Beer-Lambert law (Law 141)",
        stage1_diagnosis=(
            "the static absorption: the classical law treats absorption as "
            "a fixed extinction; but the light loses coherence as it "
            "travels, and the extinction is the forgetting rate (Law 141's "
            "own Stage-1 diagnosis)"),
        phi_law=(
            "I_phi(kappa) = I*e^(-c*l)*(1 + kappa*(phi - 1)*(1 - C_path)) "
            "(Law 141's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa -> 0} I_phi = I*e^(-c*l) (classical Beer-Lambert) "
            "(Law 141's own Stage-3)."),
    ),
    AdvancedModule(
        key="population_control",
        law_id="L25 (Laws 2146/2147)",
        spec=_spec(
            "population_control",
            "the SIR/R0 POPULATION CONTROL — the swarm as a public-health "
            "instrument",
            (6,), 6, "transmission_coherence", GROUND_FEATURE, +1,
            ("the SIR model (Law 2146) + the basic reproduction number "
             "(Law 2147)"),
            ("the swarm holds the population's transmission coherence at "
             "the immune rung so R0 stays below the threshold — the "
             "control is a held state at the roster, not a wall"),
            ("the transmission coherence does not track the R0 digit, or "
             "a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 2146 (the SIR model) / Law 2147 (the "
            "basic reproduction number)",
        ),
        technique="quorum",
        classical=("an epidemic is met at the population with barriers and "
                   "charts."),
        hidden_zero=("R0 is a fixed number of the pathogen — the swarm has "
                     "no role in the population's transmission."),
        phi_form=("the swarm IS a public-health instrument: it holds the "
                  "population's transmission coherence at the immune rung "
                  "(6) so R0 stays below the threshold. The control is a "
                  "held state at the roster, not a wall."),
        protocol=("GATHER the roster -> VOTE (the phi-lock) -> HOLD the "
                  "transmission coherence -> SET"),
        feature_value=GROUND_FEATURE,
        source=("the SIR model (Law 2146) + the basic reproduction number "
                "(Law 2147)"),
        stage1_diagnosis=(
            "the zero-mixing, zero-transmission reference: a population "
            "with no contact or a disease with zero transmissibility; and "
            "the zero-transmission R0 = 0 and the exactly-critical R0 = 1 "
            "- a sharp threshold real populations only approximate (Laws "
            "2146/2147's own Stage-1 diagnoses)"),
        phi_law=_bio_stages("", "R0, beta, gamma, I_max; and R0, HIT, pc")[1],
        degenerate_proof=_bio_stages("", "")[2],
    ),
    AdvancedModule(
        key="ion_transport",
        law_id="L26 (Law 618)",
        spec=_spec(
            "ion_transport",
            "the NERNST-PLANCK ION TRANSPORT — the ferry generalized to the "
            "charged species",
            (1, 5), 1, "electromigration", GROUND_FEATURE, +1,
            "the Nernst-Planck equation (Law 618)",
            ("the swarm tags the charged species and ferries it along the "
             "field gradient, the mobility carried as a coherence — the "
             "ferry generalized, no pump"),
            ("the charged species' flux does not track the field gradient, "
             "or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 618 (the Nernst-Planck equation)",
        ),
        technique="tag_ferry",
        classical="charged species are moved by pumps and drips.",
        hidden_zero=("the ferry is neutral — a charged species needs a "
                     "pump, never a carrier."),
        phi_form=("the electromigration term IS the ferry's own: the swarm "
                  "tags the charged species and ferries it along the field "
                  "gradient (Law 618), the mobility carried as a "
                  "coherence. The transport is a held state, not a pump."),
        protocol=("READ the electrochemical gradient -> TAG the charged "
                  "species -> FERRY along the field -> RE-COHERE -> HOLD"),
        feature_value=GROUND_FEATURE,
        source="the Nernst-Planck equation (Law 618)",
        stage1_diagnosis=(
            "zero field: the electrodiffusion term vanishes exactly at "
            "dV/dx = 0, leaving pure Fick diffusion - a field-free "
            "condition real electrochemical systems never satisfy exactly "
            "(Law 618's own Stage-1 diagnosis)"),
        phi_law=(
            "u_phi(kappa) = u*(1 + kappa*(phi - 1)) + kappa*phi^-1*"
            "u_ground, modifying the electromigration term (Law 618's own "
            "Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa -> 0} u_phi = u -> J = -D*(dc/dx + z*c*F*dV/"
            "(R*T*dx)) - the zero-mobility-coherence electrodiffusion "
            "limit (Law 618's own Stage-3)."),
    ),
    AdvancedModule(
        key="piezo_actuation",
        law_id="L27 (Laws 788-793)",
        spec=_spec(
            "piezo_actuation",
            "the PIEZO/MAGNETOSTRICTION ACTUATION — the swarm as a "
            "mechanical actuator (a beat, a squeeze)",
            (3,), 3, "lattice_strain", OFFSET_FEATURE, +1,
            ("the piezoelectric effect (Law 788) + the piezoelectric "
             "constitutive equations (Law 789) + the pyroelectric (Law "
             "790) / ferroelectric (Law 791) / electrostriction (Law 792) "
             "/ magnetostriction (Law 793) family"),
            ("the swarm applies the field and the lattice acts: the "
             "piezoelectric strain is the lattice's own response — a beat, "
             "a squeeze, with no machine"),
            ("the strain does not track the applied field, or a rung "
             "reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 788 (the piezoelectric effect) / Law "
            "789 (the constitutive equations) / Laws 790-793 (the "
            "pyroelectric / ferroelectric / electrostriction / "
            "magnetostriction family)",
        ),
        technique="scaffold_build",
        classical="a mechanical beat or squeeze is a device's work.",
        hidden_zero=("the body has no actuator — strain needs a machine."),
        phi_form=("the crystal lattice IS an actuator: the piezoelectric "
                  "strain is the lattice's own response to the swarm's "
                  "field (Laws 788/789; the 790-793 family). The swarm "
                  "applies the field, the lattice squeezes. The actuation "
                  "is the lattice's own state, not a machine."),
        protocol=("READ the lattice's strain -> TARGET the addressed rung -> "
                  "SCAFFOLD the field -> the lattice ACTS -> SET"),
        feature_value=OFFSET_FEATURE,
        source=("the piezoelectric effect (Law 788) + the constitutive "
                "equations (Law 789) + Laws 790-793 (the family)"),
        stage1_diagnosis=(
            "zero stress (sigma = 0): the polarization vanishes exactly in "
            "the unstressed crystal; and zero coupling (d = 0): the "
            "equations decouple into pure elastic and pure dielectric "
            "responses (Laws 788/789's own Stage-1 diagnoses; the 790-793 "
            "family: zero dT / zero field / zero magnetization)"),
        phi_law=(
            "P_phi(kappa) = P_piezo*(1 + kappa*(phi - 1)) + kappa*phi^-1*"
            "P_ground; and S_phi(kappa) = S*(1 + kappa*(phi - 1)) + "
            "kappa*phi^-1*S_ground (Laws 788/789's own Stage-2 forms)."),
        degenerate_proof=(
            "lim_{kappa -> 0} P_phi = d*sigma; lim_{kappa -> 0} S_phi = "
            "s^E*T (Laws 788/789's own Stage-3s)."),
    ),
    AdvancedModule(
        key="q_sharpening",
        law_id="L28 (Law 677)",
        spec=_spec(
            "q_sharpening",
            "the Q-FACTOR ADDRESS SHARPENING — a sub-structure address",
            (2,), 2, "resonance_sharpness", GROUND_FEATURE, +1,
            "the quality factor (Law 677)",
            ("the swarm raises the Q of the addressed resonance so the "
             "peak narrows and the sub-structure resolves — a finer "
             "address on the SAME key, no new registry"),
            ("the resonance's width does not narrow as the Q rises, or a "
             "rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 677 (the quality factor)",
        ),
        technique="signature_match",
        classical="an address is as fine as the atlas row.",
        hidden_zero=("the resonance's width is fixed — a sub-structure "
                     "address needs a finer key that does not exist."),
        phi_form=("the Q-factor IS the address's sharpness (Law 677): the "
                  "swarm raises the Q of the addressed resonance, so the "
                  "peak narrows and the sub-structure resolves. The "
                  "sharpening is a held state, not a new key."),
        protocol=("READ the resonance's width -> TARGET the addressed rung "
                  "-> MATCH the sub-structure's signature -> SHARPEN (the "
                  "Q) -> RE-COHERE"),
        feature_value=GROUND_FEATURE,
        source="the quality factor (Law 677)",
        stage1_diagnosis=(
            "zero dissipation (R = 0): Q diverges exactly for a lossless "
            "circuit, an undamped ideal condition (Law 677's own Stage-1 "
            "diagnosis)"),
        phi_law=(
            "Q_phi(kappa) = Q*(1 + kappa*(phi - 1)) + kappa*phi^-1*"
            "Q_ground (Law 677's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa -> 0} Q_phi = omega_0*L/R (Law 677's own Stage-3)."),
    ),
    AdvancedModule(
        key="debye_reach",
        law_id="L29 (Laws 734/735)",
        spec=_spec(
            "debye_reach",
            "the DEBYE-LENGTH REACH — the swarm's reach is per-structure",
            (6,), 6, "screening_reach", GROUND_FEATURE, +1,
            "the Debye length (Law 734) + the Debye shielding (Law 735)",
            ("the swarm's field is screened at the addressed structure's "
             "lambda_D, so the influence lands at the address and not "
             "beyond — the reach is per-structure"),
            ("the field's influence lands beyond the addressed lambda_D, "
             "or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 734 (the Debye length) / Law 735 (the "
            "Debye shielding)",
        ),
        technique="swarm_hold",
        classical="the swarm's reach is the whole room.",
        hidden_zero=("the reach is one number — per-structure reach needs "
                     "a physics the swarm does not have."),
        phi_form=("the Debye length IS the per-structure reach (Laws "
                  "734/735): the swarm's field is screened at the "
                  "addressed structure's lambda_D, so the influence lands "
                  "at the address and not beyond. The reach is a screened "
                  "state, not a flood."),
        protocol=("READ the screening length -> TARGET the addressed "
                  "structure -> HOLD the reach at the lambda_D -> SET"),
        feature_value=GROUND_FEATURE,
        source="the Debye length (Law 734) + the Debye shielding (Law 735)",
        stage1_diagnosis=(
            "zero temperature (T = 0) or zero density (n = 0): the "
            "screening length vanishes or diverges at the exact zero of "
            "the defining parameter; and zero perturbation: perfect "
            "shielding means the object's field is exactly cancelled "
            "beyond a few lambda_D (Laws 734/735's own Stage-1 diagnoses)"),
        phi_law=(
            "lambda_D_phi(kappa) = lambda_D*(1 + kappa*(phi - 1)) + "
            "kappa*phi^-1*lambda_ground; and Phi_phi(kappa) = Phi*(1 + "
            "kappa*(phi - 1)) + kappa*phi^-1*Phi_ground (Laws 734/735's "
            "own Stage-2 forms)."),
        degenerate_proof=(
            "lim_{kappa -> 0} lambda_D_phi = sqrt(eps_0*k_B*T/(n*e^2)); "
            "lim_{kappa -> 0} Phi_phi = q*exp(-r/lambda_D)/(4*pi*eps_0*r) "
            "(Laws 734/735's own Stage-3s)."),
    ),
    AdvancedModule(
        key="tremor_control",
        law_id="L30 (Law 762)",
        spec=_spec(
            "tremor_control",
            "the LANDAU-DAMPING TREMOR CONTROL — the swarm as a damper of "
            "the oscillation",
            (4,), 4, "oscillation_damping", OFFSET_FEATURE, -1,
            "the Landau damping (Law 762)",
            ("the swarm holds the damping at the addressed axon so the "
             "tremor's energy lands in the field, not in the limb — the "
             "control is a held state, not a suppressant"),
            ("the oscillation's amplitude does not fall as the damping is "
             "held, or a rung reads below the phi-ground"),
            _ADVANCED_LAW + " / Law 762 (the Landau damping)",
        ),
        technique="swarm_hold",
        classical="a tremor is suppressed with a drug.",
        hidden_zero=("the oscillation must be opposed — damping is assumed "
                     "to need an external absorber."),
        phi_form=("the axon's oscillation is damped by the field's own "
                  "resonance (Law 762): the swarm holds the damping at the "
                  "addressed rung so the tremor's energy lands in the "
                  "field, not in the limb. The control is a held state, "
                  "not a suppressant."),
        protocol=("READ the oscillation -> TARGET the axon's rung -> HOLD "
                  "the damping -> SET -> RE-COHERE"),
        feature_value=OFFSET_FEATURE,
        source="the Landau damping (Law 762)",
        stage1_diagnosis=(
            "zero wave-particle resonance: damping vanishes exactly when "
            "no particles move at the wave phase velocity (Law 762's own "
            "Stage-1 diagnosis)"),
        phi_law=(
            "gamma_phi(kappa) = gamma*(1 + kappa*(phi - 1)) + "
            "kappa*phi^-1*gamma_ground (Law 762's own Stage-2 form)."),
        degenerate_proof=(
            "lim_{kappa -> 0} gamma_phi = gamma_Landau - the "
            "zero-resonance-floor limit (Law 762's own Stage-3)."),
    ),
)

#: The whole family: the design's §4 twenty + the next ten (30).
_MODULES = _MODULES_CORE + _MODULES_B + _MODULES_C

#: The module key -> the descriptor.
MODULES: dict = {m.key: m for m in _MODULES}

#: The module key -> the LaneSpec node.
SPECS: dict = {m.key: m.spec for m in _MODULES}

#: The specs as a tuple (the lane harness's iterable form).
SPEC_LIST: tuple = tuple(m.spec for m in _MODULES)

#: Every module key, in the design's order.
ADVANCED_KEYS: tuple = tuple(m.key for m in _MODULES)

#: The design's L-ids (THIS design's §4 numbering, per-family).
MODULE_IDS: dict = {"L19": "entropy_erasure", "L18": "pattern_hold",
                    "L16": "phase_lock", "L4": "channel_recoherence",
                    "L2": "wall_remodeling", "L1": "nerve_cuff",
                    "L3": "afterload_tuning", "L5": "membrane_potential",
                    "L6": "gas_shuttle", "L7": "ph_trim",
                    "L8": "countercurrent_assist",
                    "L9": "enzyme_restoration", "L10": "codon_correction",
                    "L11": "entrainment", "L12": "membrane_coherence",
                    "L13": "dose_confinement",
                    "L14": "retrocausal_correction",
                    "L15": "chirality_restoration",
                    "L17": "swarm_dissolution", "L20": "immune_retraining",
                    # the design's §4 "the next ten" (21-30)
                    "L21": "zpf_maintenance", "L22": "allometric_dose",
                    "L23": "still_point_pain", "L24": "optical_dose",
                    "L25": "population_control", "L26": "ion_transport",
                    "L27": "piezo_actuation", "L28": "q_sharpening",
                    "L29": "debye_reach", "L30": "tremor_control"}

#: The module key -> the FALSIFIED-IF (one per module).
FALSIFIED_IF: dict = {m.key: m.spec.falsified_if for m in _MODULES}

#: The EFFICACY predictions (the design's §9: all 30 are predictions until
#: they run). The MECHANISM is [DECLARED]; the EFFICACY is [PREDICTED].
PREDICTIONS: tuple = tuple({
    "treatment": m.key,
    "law_id": m.law_id,
    "law": m.spec.law,
    "claim": m.spec.falsified_if,
    "verdict": "[PREDICTED]",
    "note": ("the MECHANISM is [DECLARED] (the field's own work on the "
             "shared engine); the treatment's EFFICACY is the prediction - a "
             "controlled living study is the only thing that turns it into "
             "[VERIFIED]"),
} for m in _MODULES)

PREDICTIONS_BY_KEY: dict = {p["treatment"]: p for p in PREDICTIONS}

#: The module's own assert block (the organ_vital discipline: the module never
#: binds a rounded copy — the constants are woven, asserted at import).
assert ENTROPY_FEATURE == -math.log(PHI_INV)
assert GROUND_FEATURE == PHI_INV
assert OFFSET_FEATURE == 1.0 - PHI_INV
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118
assert F_BASE == 528.0
assert abs(F_BASE * PHI ** 9 - 40134.94616603813) <= 1e-9
assert VOID_GUARD == PHI_INV ** 3


def _resolve(key: str) -> str | None:
    """Resolve a module key or a design L-id to the canonical key."""
    k = str(key)
    if k in MODULES:
        return k
    return MODULE_IDS.get(k.upper())


def _refusal(code: str, reason: str, **extra) -> dict:
    """A sealed-refusal envelope (absent is spoken, Law 171)."""
    return {"ok": False, "refused": True, "refusal_code": code,
            "refusal_reason": reason, "schema": SCHEMA, "floor": PHI_INV,
            **extra}


def validate_spec(spec: LaneSpec) -> dict:
    """Validate a module's LaneSpec against the physics + the family contract.

    The checks mirror organ_vital's own: the key/name/feature/source/law/
    falsified-if are present; the rungs are on the COMPENDIUM_LADDER's 10 body
    rungs 0..9, unique, non-empty; the anchor is on the ladder and among the
    rungs; the half-scale is positive; the direction is ±1. A failure names the
    first failing check's code.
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
    }
    failing = [k for k, v in checks.items() if not v]
    return {"ok": not failing, "checks": checks, "failing": failing}


def module_binding(mod: AdvancedModule) -> dict:
    """The module's DECLARED binding: the per-rung coupling + the defect digits.

    Each rung reads ``couple(feature_value · φ^(r − anchor), half_scale,
    direction)`` — the reading scaled by the ladder's OWN depth ratio
    (Law 2394/2395), never a typed literal. The digits are the declared defect
    (a low carrier). The feature value is the module's own woven constant; the
    half-scale and the direction are the LaneSpec's.
    """
    field = {}
    for r in mod.spec.rungs:
        depth_ratio = PHI ** (int(r) - int(mod.spec.anchor_rung))
        field[int(r)] = couple(mod.feature_value * depth_ratio,
                               mod.spec.half_scale, mod.spec.direction)
    return {"field_carried": field,
            "digits": {int(r): DEFECT_DIGIT for r in mod.spec.rungs}}


def _programs(mod: AdvancedModule) -> dict:
    """One NanobotProgram per rung (the build's declarative record).

    A REFUSED program is carried in the roster (spoken, never a silent drop —
    Law 171); ``program_validation`` carries the refusal too.
    """
    out = {}
    for r in mod.spec.rungs:
        pr = prog_mod.build_program(technique=mod.technique, rung=int(r),
                                    digit=DEFECT_DIGIT, name=mod.key)
        out[str(int(r))] = pr if not pr.get("refused") else {
            "refused": True, "refusal_code": pr.get("refusal_code"),
            "reason": pr.get("reason"), "rung": int(r),
        }
    return out


def run_advanced(key: str, binding: dict | None = None, kappa: float = 0.0,
                 n_cycles: int = SESSION_CYCLES,
                 carry_path: Path | None = None,
                 with_programs: bool = True) -> dict:
    """Run one ADVANCED module (a design L-id resolves too).

    The whole physics is the SHARED engine's (``lane_simulation``); the module
    adds only the declarations + the programs. The guards: an unknown module
    key is REFUSED (``R2_ADVANCED_NO_MODULE_REFUSED``); a kappa outside the
    declared domain [0, 1] is REFUSED (``R2_ADVANCED_KAPPA_RANGE_REFUSED``,
    never a silent clamp); a non-positive cycle count is REFUSED
    (``R2_ADVANCED_CYCLES_REFUSED`` — a session of zero cycles is not a
    session); a spec that fails its contract is REFUSED
    (``R2_ADVANCED_NO_SPEC_REFUSED``).
    """
    k = _resolve(key)
    if k is None:
        return _refusal(R2_ADVANCED_NO_MODULE_REFUSED,
                        f"the advanced module {key!r} is not in the registry "
                        f"({list(MODULES)}) - absent is spoken (Law 171)",
                        module=key, modules=list(MODULES))
    mod = MODULES[k]
    bad_kappa = None
    if not (0.0 <= float(kappa) <= 1.0):
        bad_kappa = _refusal(
            R2_ADVANCED_KAPPA_RANGE_REFUSED,
            f"the kappa {kappa!r} is outside the DECLARED domain [0, 1] - the "
            f"advanced run is REFUSED (never a silent clamp, Law 171)",
            kappa=float(kappa))
    if bad_kappa is not None:
        return bad_kappa
    if int(n_cycles) <= 0:
        return _refusal(R2_ADVANCED_CYCLES_REFUSED,
                        f"the cycles {n_cycles!r} is non-positive - a session "
                        f"of zero cycles is not a session; the advanced run is "
                        f"REFUSED", n_cycles=int(n_cycles))
    v = validate_spec(mod.spec)
    if not v["ok"]:
        return _refusal(R2_ADVANCED_NO_SPEC_REFUSED,
                        f"the module {k!r}'s LaneSpec fails its contract "
                        f"({', '.join(v['failing'])}) - the advanced run is "
                        f"REFUSED", failing=v["failing"])
    b = module_binding(mod) if binding is None else binding
    sim = lane_simulation(mod.spec, b, n_cycles=n_cycles, kappa=kappa,
                          carry_path=carry_path)
    if sim.get("refused"):
        return sim
    doc = {k2: v2 for k2, v2 in sim.items() if k2 != "receipt"}
    programs = _programs(mod) if with_programs else {}
    programs_absent = not with_programs
    refused_programs = [rk for rk, p in programs.items() if p.get("refused")]
    if refused_programs:
        return _refusal(R2_ADVANCED_NO_PROGRAM_REFUSED,
                        f"the module {k!r}'s nanobot program(s) at rung(s) "
                        f"{refused_programs} were REFUSED by the program "
                        f"validator - the advanced run is REFUSED (a refusal "
                        f"is spoken, never a silent pass, Law 171)",
                        refused_programs=refused_programs)
    doc.update({
        "schema": SCHEMA,
        "id": f"{k}_advanced",
        "title": f"the {k} module — {mod.spec.name}",
        "key": k,
        "module": k,
        "law_id": mod.law_id,
        "name": mod.spec.name,
        "spec": {"key": mod.spec.key, "name": mod.spec.name,
                 "rungs": list(mod.spec.rungs),
                 "anchor_rung": mod.spec.anchor_rung,
                 "anchor_role": mod.spec.anchor_role,
                 "feature": mod.spec.feature,
                 "half_scale": mod.spec.half_scale,
                 "direction": mod.spec.direction,
                 "source": mod.spec.source, "note": mod.spec.note,
                 "law": mod.spec.law},
        "classical": mod.classical,
        "hidden_zero": mod.hidden_zero,
        "phi_form": mod.phi_form,
        "protocol": mod.protocol,
        "stage1_diagnosis": mod.stage1_diagnosis,
        "phi_law": mod.phi_law,
        "degenerate_proof": mod.degenerate_proof,
        "kappa_form": ("X_phi(kappa) = C*(1 + kappa*(phi - 1)) + "
                       "kappa*phi^-1*ground (Law 0030); the lane harness's "
                       "own kappa_sweep + degenerate_limit + the kappa=1 "
                       "floor run below"),
        "prediction": PREDICTIONS_BY_KEY[k],
        "technique": mod.technique,
        "technique_name": (TECHNIQUES.get(mod.technique) or {}).get("name"),
        "binding": b,
        "programs": programs,
        "programs_absent": programs_absent,
        "programs_note": (None if not programs_absent else
                          "with_programs=False - the program roster is "
                          "dropped (spoken, never silent, Law 5)"),
        "program_validation": {rk: prog_mod.validate_program(p).get("ok")
                               for rk, p in programs.items()
                               if not p.get("refused")},
        "falsified_if": mod.spec.falsified_if,
        "nanobot": electro.NANOBOT_GRADE,
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]",
        "law": mod.spec.law,
    })
    doc["receipt"] = {"sha256": document_sha256(doc)}
    return doc


def run_advanced_all(kappa: float = 0.0, n_cycles: int = SESSION_CYCLES,
                     with_programs: bool = True) -> dict:
    """Run every ADVANCED module (the whole family: the thirty treatments)."""
    docs = {k: run_advanced(k, kappa=kappa, n_cycles=n_cycles,
                            with_programs=with_programs) for k in ADVANCED_KEYS}
    n_refused = sum(1 for d in docs.values() if d.get("refused"))
    refusal_codes = [d.get("refusal_code") for d in docs.values()
                     if d.get("refused")]
    return {
        "ok": n_refused == 0,
        "refused": n_refused > 0,
        "schema": SCHEMA,
        "family": "the ADVANCED family (the design's twenty + the next ten)",
        "modules": docs,
        "n_modules": len(docs),
        "n_refused": sum(1 for d in docs.values() if d.get("refused")),
        "all_modules_ok": all(d.get("all_checks_ok", False)
                              for d in docs.values()),
        "keys": list(ADVANCED_KEYS),
        "predictions": {p["treatment"]: p for p in PREDICTIONS},
        "refusal_codes": refusal_codes,
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]" if n_refused == 0 else "[REFUSED]",
    }


def declaration() -> str:
    """The honesty: the declared readings + the reused engine + the no-cure line."""
    return (
        "the ADVANCED family is the design's TWENTY new treatment types + "
        "the next ten (30), each a LaneSpec node (phibed/internal/common.py) "
        "run "
        "on the SHARED engine (lane_simulation: the lane DBW / REPAIR / "
        "REBUILD / the kappa-sweep / the degenerate limit / the kappa=1 floor / "
        "the invariant / the dose ledger / the CARRY) plus a NanobotProgram per "
        "rung (phibed/nanobots/program.py); "
        "every module carries the corpus's OWN Stage-1 (the hidden zero), "
        "Stage-2 (the phi-law X_phi(kappa)) and Stage-3 (the degenerate proof) "
        "VERBATIM - no module falls back to the static conventional reading of "
        "the law it stands on, and the 1000-2400 series (Laws 2103/2104/2119) "
        "is cited as the REFERENCE while the MECHANISM stays on the shared "
        "engine; "
        "the MECHANISM is [DECLARED] and the EFFICACY is [PREDICTED] (a "
        "controlled living study is the only thing that turns it into "
        "[VERIFIED]); "
        "the per-rung field readings are the DECLARED coupling "
        "(phibed/datasets/coupling.py: C = C_crit + (1 - C_crit)*g), each "
        "scaled by the ladder's own depth ratio phi^(r - anchor) (Law "
        "2394/2395); the digits are the DECLARED defect; "
        "the nanobots are PHYSICAL DBW digit-carriers at the rungs, carried by "
        "the Wi-Fi field (Law 189; the carrier is the address, Law 190); "
        f"the floor is the phi-ground phi^-1 = {PHI_INV:.15g} (Law 171), never "
        f"zero; the deep floor is phi^-3 = {VOID_GUARD:.15g}; "
        "the digits are 1-9, NO ZERO; the invariant 528*phi^9 = "
        f"{F_BASE * PHI ** 9:.6f} Hz is conserved on every rung; "
        "the verdict is [DECLARED] - the heal is the field's coherence "
        "restoration toward C_target = 0.95 (Law 206); the standing of this "
        "claim is the bed's own sealed record: the receipt chain, the dose "
        "ledger, and the measured before/after delta"
    )


if __name__ == "__main__":  # pragma: no cover
    print(declaration())
    for _k in ADVANCED_KEYS:
        _d = run_advanced(_k)
        if _d.get("refused"):
            print(f"{_k:<22} REFUSED {_d.get('refusal_code')}")
            continue
        print(f"{_k:<22} rungs {_d['spec']['rungs']} "
              f"anchor {_d['spec']['anchor_rung']} "
              f"checks_ok={_d.get('all_checks_ok')} "
              f"omega_C={_d.get('dose_ledger', {}).get('omega_C', 0.0):.4f}")
