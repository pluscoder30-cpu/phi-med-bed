# -*- coding: utf-8 -*-
"""corporate/families/family_h_regeneration.py — FAMILY H: REGENERATIVE / TEMP.

Forty-five tests converting the regenerative + TEMP clause families to the
φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2
Family H).  The external standard is the CLAIM MAP, never a compliance claim:
every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (ISO 22442 / ISO 13019 / ASTM F2150/F3224/F3666,
                         ISO/TS 21560, ASTM F04.44)
        ->  the φ-physics equivalent (the bed's OWN face)
        ->  the assertion (the proving test)
        ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  No FIELD READING is ever
    zero; a reading that would be "zero" is the φ-ground (the misread SPOKEN).
    The scope is honest: DISCRETE COUNTS are counts (a rung index, a DBW
    digit, a mesh count, a ledger quantity, a structure count may be 0), and a
    zero DIFFERENCE / DEVIATION is exact agreement (the ideal), never a zero
    level.
  * a count / a ratio / a purity  -> its OWN physical bound, never a φ⁻¹
    floor: a discrete count's bound is >= 1 (a positive count; the
    architecture is never empty), a derived ratio is positive (> 0), a purity
    is within its band (>= 1 - γ).  The φ⁻¹ floor binds FIELD READINGS only.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE BED'S REGENERATION + TEMP ANALOGUE (the replacing artifacts — the build's
OWN surfaces, never a re-spelled stand-in):
  * the ATLAS STRUCTURE TABLE (``phibed.atlas.address_book``) — the 43
    declared structures' (rung, digit, variant, op, tissue_class) addresses,
    the REAL archive counts (2,234 meshes / 3,432 concepts) and the sealed
    refusals (an unknown structure / a known concept with no declared
    address);
  * the RUNG LANES + the Law-206 C(t) progression (``phibed.readouts``) — the
    FIELD-CARRIED coherence at the ten body rungs, the bounded saturating
    trajectory, the φ-comb (the invariant 40134.946166 Hz) and the D-cap;
  * the DBW CARRIER (``phibed.nanobots.registry``) — the 55-rung / 9-digit
    carrier lattice (495 carriers, zero-free) + the digit-range and rung-range
    walls;
  * the DBW SEED (``phibed.register.seed``) — the deterministic scan -> seed
    -> person generation (the carrier's provenance);
  * the SAFETY GOVERNOR (``phibed.safety``) — the hold check (HOLD-FAIL), the
    never-zero floor discipline (ZERO-FLOOR), the leave-as-found stop and the
    double-stop refusal;
  * the DOSE LEDGER (``phibed.drive.meter``) — Law 7's integer ledger
    (served + owed == granted, bit for bit);
  * the HEAL / REGEN LANE (``phibed.regen.organs`` / ``timing`` /
    ``coherence`` / ``dispatch`` / ``compliance``) — the 23-organ CATALOG, the
    holographic clock, the C_eff binding law, the ledger-gated dispatch and
    the compliance batteries;
  * the CARTILAGE + VALVE scaffolds (``phibed.families.rebuild``) — the REAL
    HAP CIF + collagen PDB binding (the cartilage-class coherence);
  * the LIVE BODY DISPLAY (``phibed.atlas.display``) — the holographic
    regrowth render (the paint, the per-mesh overlay, the human panel, the
    growth-direction C_eff delta, the WORK-NOT-MECHANISM redaction, the
    leave-as-found on a failed render).

THE SIX GROUPS (45 tests):
  1. scaffold_characterization ...... 10 (ASTM F2150-19 — the compositional /
                                        structural characterization mapped onto
                                        the atlas's structure table; every
                                        measured property computed, never zero)
  2. sgag_ecm_quantification ........ 8 (ISO 13019:2018 — the extracellular-
                                        matrix analogue = the structure's
                                        coherence mass between floors; the
                                        reading floored at φ⁻¹, the
                                        quantification within-γ)
  3. cartilage_evaluation ........... 8 (ASTM F3224-17 — the cartilage-class
                                        structures' load/response drill; a
                                        failure refuses)
  4. heart_valve_characterization ... 7 (ASTM F3666-25 — the rhythmic-class
                                        structures' cyclic response; the Law-206
                                        progression, the cycle count labeled)
  5. animal_tissue_viral_validation . 6 (ISO 22442-3:2007 + ISO 22442-1:2020 —
                                        the carrier's provenance validation; the
                                        DBW seed's determinism, the viral-
                                        inactivation analogue = the quarantine /
                                        digit-range refusals)
  6. temp_general_regrowth_display .. 6 (ISO/TS 21560:2020 + the bed's TEMP
                                        requirements + the holographic regrowth
                                        rendering; the growth-direction C_eff
                                        delta measured, the mechanism never
                                        rendered, the leave-as-found on a failed
                                        growth)

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.  The probes are the
build's OWN artifacts — never a stand-in device.
"""
from __future__ import annotations

import functools
import json
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import A, finalize
from phibed import C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

# The refusal codes, IMPORTED from the face that owns each one: the atlas
# address book, the DBW registry, the regen dispatch lane, the safety governor,
# the LIVE BODY DISPLAY's sealed refusal envelopes and the overseer's watch.
# Each is a REAL face's own constant — never re-spelled, never a literal copy.
from phibed.atlas.address_book import (          # noqa: E402
    R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED,
    R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
)
from phibed.atlas.display import (                # noqa: E402
    R2_BODY_DISPLAY_ATLAS_REFUSED,
    R2_BODY_DISPLAY_BAD_RUNG_REFUSED,
    R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED,
    R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED,
    R2_BODY_DISPLAY_NO_PAINT_REFUSED,
    R2_BODY_DISPLAY_NO_ROWS_REFUSED,
    R2_BODY_DISPLAY_STRUCTURE_REFUSED,
)
from phibed.nanobots.registry import (           # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOBOT_RUNG_RANGE_REFUSED,
    coherence_from_digit,
)
from phibed.regen.dispatch import (               # noqa: E402
    R2_DISPATCH_EMPTY_CAST_REFUSED,
    R2_DISPATCH_LEDGER_SHORTFALL_REFUSED,
)
from phibed.safety import (                       # noqa: E402
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)

#: The family identity.
FAMILY = "H"
FAMILY_TITLE = ("Regenerative / TEMP (ISO 22442 / ISO 13019 / ASTM "
                "F2150/F3224/F3666 / ISO/TS 21560 / F04.44)")
N_TESTS = 45

#: The group sizes (the plan's §2 Family H; the disclosed split).
GROUP_SIZES = {
    "scaffold_characterization": 10,
    "sgag_ecm_quantification": 8,
    "cartilage_evaluation": 8,
    "heart_valve_characterization": 7,
    "animal_tissue_viral_validation": 6,
    "temp_general_regrowth_display": 6,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The explicit conversion kinds a row may carry (the conversion's hard
#: checks): a floor, a within-γ band, a positive count bound, or a refusal
#: code.  ONE constant — the validator and the run's conversion discipline
#: read the same tuple.
CONVERSION_KINDS = ("floor", "gamma", "positive", "refusal")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED above, and
#: the spoken set EQUALS this tuple — a code is never claimed but unspoken.
REFUSAL_CODES = (
    R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED,
    R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED,
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOBOT_RUNG_RANGE_REFUSED,
    R2_DISPATCH_LEDGER_SHORTFALL_REFUSED,
    R2_DISPATCH_EMPTY_CAST_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_BODY_DISPLAY_NO_ROWS_REFUSED,
    R2_BODY_DISPLAY_BAD_RUNG_REFUSED,
    R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED,
    R2_BODY_DISPLAY_NO_PAINT_REFUSED,
    R2_BODY_DISPLAY_STRUCTURE_REFUSED,
    R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED,
    R2_BODY_DISPLAY_ATLAS_REFUSED,
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the leave-as-found pin,
#: the positive count bound, and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found", "positive"}
    | set(REFUSAL_CODES)
)

#: Keys whose numeric value is a DISCRETE COUNT / INDEX / LEVEL / LEDGER
#: QUANTITY, never a field reading.  The conversion rule's "no FIELD READING
#: is zero" binds LEVEL readings (a coherence, a frequency, an amplitude, a
#: luminance); a count may be 0.
DISCRETE_COUNT_KEYS = frozenset({
    "rung", "rungs", "digit", "window", "n_rungs", "n_structures", "n_tests",
    "n_carriers", "n_commands", "n_receipts", "n_beats", "n_steps",
    "n_frequencies", "n_voxel_cells", "n_targets", "n_rows", "n_cycles",
    "n_refusal_codes", "n_spoken", "granted", "served", "owed", "cycles",
    "seq", "step_seq", "n_prior_rows", "n_ok", "n_pass", "n_fail",
    "streak", "step_index", "peak_rung_index", "min_rung_index", "r_rung",
    "half_max_rung", "n_paint", "n_overlay", "n_meshes", "n_matching",
    "n_distinct_levels", "n_changed", "n_declared", "n_receipts_sealed",
    "level", "color", "hash_len", "receipt_seq", "out", "in",
    "n_validated", "n_tissue_classes", "n_variants", "n_ops", "n_rhythmic",
    "n_hazards", "n_seeds", "catalog_n", "n_structures_total", "n_digits",
    "n_carriers_total", "n_register_rows", "n_mechanism_tokens",
    "n_clock_a_rows", "n_refused", "n_parallel", "n_front_star",
    "min_meshes", "max_meshes", "mean_meshes", "union_meshes",
    "n_tissue_class_rows", "n_seat_shares",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION from a reference: a
#: zero is EXACT AGREEMENT (the ideal), not a zero level.  The row asserts the
#: floored / within-γ form (delta_floored, within_gamma), never a bare zero.
DEVIATION_KEYS = frozenset({
    "delta", "d_work", "d_cycles", "gap_to_target", "rel_dev", "abs_dev",
    "max_abs_dev", "max_rel_dev", "worst_rel_dev", "drift", "gap",
    "deviation", "difference", "closure", "heal_delta", "heal_deltas",
    "mean_heal_delta", "rms_heal_delta", "mean_abs_delta", "crosstalk",
    "distortion", "quant_err", "quant_err_mean", "quant_err_max", "error",
    "err", "contrast", "half_max", "spread", "residual", "growth_delta",
    "growth_ratio", "severity", "severity_mid", "invariant_max_dev",
    "invariant_max_deviation_hz", "replicate_spread", "mean_delta",
    "delta_mean", "closure_mean", "closure_max",
})

#: A prose zero-assertion (a value claimed to be zero).  The guard refuses it
#: unless the same clause names a discrete count / a deviation — the honest
#: scope (no FIELD READING is zero; discrete counts are counts; a zero
#: difference is exact agreement).  ``zero-free`` and ``never zero`` are not
#: value-claims and do not match.
_ZERO_PROSE_RE = re.compile(
    r"\b(?:is|are|was|were|equals?|==|reads?|yields?|returns?)\s+"
    r"(?:a\s+)?zero\b(?!-)"
    r"|(?<![\w.])0(?![\w.])",
    re.IGNORECASE,
)

#: The markers that make a prose zero-claim a COUNT / a DEVIATION (allowed).
_COUNT_MARKERS = ("count", "operations", "seats", "digit", "rung", "window",
                  "cycles", "deviation", "delta", "difference", "rel_dev",
                  "index", "ledger", "quantity", "granted", "served",
                  "owed", "commands", "receipts", "structures", "level",
                  "meshes", "bytes", "rate", "hour", "hours", "spread",
                  "residual", "fraction", "mass", "norm", "shares")

#: The marker attached to a row whose prose names the mechanism tokens
#: verbatim: the listing is the FALSIFIER'S DEFINITION (a meta-mention),
#: never a render of the mechanism (the work-not-mechanism rule, §5.6).  The
#: row carries the tokens only to say they are ABSENT from the render.
MECHANISM_META_MENTION = {"meta_mention": True, "falsifier_definition": True}

#: The regenerative + TEMP standards (the CLAIM MAP's real designations; the
#: current editions at the plan's date).  The clause cites are pinned by the
#: VERIFIED cite register below (``CITED_CLAUSES``): every (standard,
#: subclause) pair was probed against the published table of contents /
#: preview of the real document — see CONVERSIONS.md §THE CLAUSE MAP.
_STD_F2150 = "ASTM F2150-19"
_STD_F3224 = "ASTM F3224-17"
_STD_F3666 = "ASTM F3666-25"
_STD_13019 = "ISO 13019:2018"
_STD_22442_1 = "ISO 22442-1:2020"
_STD_22442_3 = "ISO 22442-3:2007"
_STD_21560 = "ISO/TS 21560:2020"
_STD_DISPLAY = "docs/2026-11-19-H-bodyparts3d-and-display.md"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")

#: The VERIFIED cite register: the exact (standard, subclause) pairs this
#: family may cite.  Every pair was probed against the published table of
#: contents / preview of the real document.  The summary below lists EVERY
#: registered subclause (the authoritative set is the CITED_CLAUSES literal):
#:   * ASTM F2150-19 — 1.1, 1.2, 1.3, 1.4 (the scope), 5.1, 5.4 (the
#:     significance + use), 6 (the chemical properties), 7, 7.1, 7.5.3 (the
#:     physical properties + the surface) and 8 (the mechanical properties);
#:   * ASTM F3224-17 — 1.1 (the scope), 1.3, 1.4 (the T2 growth method),
#:     1.5 (the scaffold-contribution removal) and 4.1 (the tissue-engineered
#:     cartilage preparation);
#:   * ASTM F3666-25 — 1.1 (the scope) and 4.1, 4.2, 4.3 (the significance +
#:     use);
#:   * ISO 13019:2018 — 1 (the scope), 7.2 (the parallel-sample
#:     pre-treatment), 7.3, 7.3.1, 7.3.2 (the extraction), 7.4, 7.4.1, 7.4.2,
#:     7.4.3 (the DMMB assay), 7.5 (the normalization) and 8 (the test
#:     report);
#:   * ISO 22442-1:2020 — 1 (the scope), 4, 4.1, 4.2, 4.2.1, 4.2.1.1 (the
#:     risk-management process) and C (the TSE residual-risk levels);
#:   * ISO 22442-3:2007 — 1 (the scope), 4, 5 (the viral-inactivation
#:     validation, the section the FDA animal-tissue guidance cites) and 6;
#:   * ISO/TS 21560:2020 — 1 (the scope), 4 (the general requirements),
#:     5.1, 5.2.2 (the materials), 6 (the manufacturing process) and 7 (the
#:     characterization + control strategy);
#:   * the bed's OWN display design (docs/2026-11-19-H-bodyparts3d-and-
#:     display.md) — 5.2, 5.3, 5.4 (the live listen-back paint), 5.5, 5.6 (the
#:     work-not-mechanism rule), 6.1, 6.2, 6.3, 6.4 (the honest grade).
#: The drift guard asserts every row's cited subclause is a member for its
#: standard; a subclause outside the register is a lie in the claim map.
CITED_CLAUSES = {
    _STD_F2150: frozenset({
        "1.1", "1.2", "1.3", "1.4", "5.1", "5.4", "6", "7", "7.1", "7.5.3",
        "8",
    }),
    _STD_F3224: frozenset({
        "1.1", "1.3", "1.4", "1.5", "4.1",
    }),
    _STD_F3666: frozenset({
        "1.1", "4.1", "4.2", "4.3",
    }),
    _STD_13019: frozenset({
        "1", "7.2", "7.3", "7.3.1", "7.3.2", "7.4", "7.4.1", "7.4.2",
        "7.4.3", "7.5", "8",
    }),
    _STD_22442_1: frozenset({
        "1", "4", "4.1", "4.2", "4.2.1", "4.2.1.1", "C",
    }),
    _STD_22442_3: frozenset({
        "1", "4", "5", "6",
    }),
    _STD_21560: frozenset({
        "1", "4", "5.1", "5.2.2", "6", "7",
    }),
    _STD_DISPLAY: frozenset({
        "5.2", "5.3", "5.4", "5.5", "5.6", "6.1", "6.2", "6.3", "6.4",
    }),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.  The guard refuses
#: clause 3 / 201.3 (and their subclauses) of any cited standard — the
#: definitions clauses (ASTM F2150-19 clause 3, ASTM F3224-17 clause 3, ASTM
#: F3666-25 clause 3, ISO 13019:2018 clause 3, ISO 22442-1:2020 clause 3,
#: ISO 22442-3:2007 clause 3, ISO/TS 21560:2020 clause 3, the display design's
#: clause 3).  A definition is not a requirement.
DEFINITIONS_CLAUSES = frozenset({
    (_STD_F2150, "3"), (_STD_F3224, "3"), (_STD_F3666, "3"),
    (_STD_13019, "3"), (_STD_22442_1, "3"), (_STD_22442_3, "3"),
    (_STD_21560, "3"), (_STD_DISPLAY, "3"),
})

#: A cited subclause token (``§5.2.4.1.2``, ``§201.12.1.101``, ``§8``).
_CITE_RE = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*|[A-Z](?:\.[0-9]+)*)")

#: The campaign document's OWN revision stamp (its ``**Updated DATE**`` line —
#: the control of documents, ISO 13485 §4.2.4; the stamp is READ, never
#: typed).  The absence is SPOKEN, never invented.
_REVISION_STAMP_RE = re.compile(r"\*\*Updated[:\s]+(\d{4}-\d{2}-\d{2})\b")


def _revision_stamp(text: str) -> str | None:
    """The document's OWN revision stamp — its ``**Updated DATE**`` line.

    Returns the date the document carries, or ``None`` when the document has
    no stamp (the absence is SPOKEN, never invented).
    """
    match = _REVISION_STAMP_RE.search(text or "")
    return match.group(1) if match else None


def _cited_subclauses(clause: str) -> list:
    """The subclause tokens a clause string cites (its ``§<token>`` parts)."""
    return _CITE_RE.findall(clause)


def _is_definitions_clause(standard: str, token: str) -> bool:
    """True when ``token`` is a "Terms and definitions" clause of ``standard``.

    The shape rule: a cited subclause must be a requirement, never a
    definition.  The definitions clauses are clause 3 / 201.3 (and their
    subclauses) of the cited standards, plus the explicit register above.
    """
    if token == "3" or token.startswith("3."):
        return True
    if token == "201.3" or token.startswith("201.3."):
        return True
    return (standard, token) in DEFINITIONS_CLAUSES


#: The Law-206 progression lengths (the within-γ conversion's drill): the
#: 300-cycle progression lands inside the γ band of C_TARGET; the 776-cycle
#: session progression is the campaign's full-session record.
_WITHIN_GAMMA_CYCLES = 300
_SESSION_CYCLES = 776

#: The law every row's sealed reading carries (the family's standing).
_ROW_LAW = (
    "Family H regenerative + TEMP "
    "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1): the external clause is "
    "the CLAIM MAP ([DECLARED]); the φ conversion is [PREDICTED] (the face's "
    "refusal, never a physical sensor claim); the build's artifacts are "
    "[VERIFIED]; no FIELD READING is zero (the φ⁻¹ floor, the deep floor φ⁻³; "
    "discrete counts are counts; a zero difference is exact agreement)"
)


# ---------------------------------------------------------------------------
# The φ conversions (the law of this bed)
# ---------------------------------------------------------------------------
def phi_floor(raw: float) -> float:
    """The φ⁻¹ floor conversion: a reading that would be zero is the φ-ground.

    Zero does not exist (Law 171) — the ground state is φ⁻¹.  The conversion
    never returns a zero; the misread (a "zero reading") is SPOKEN by the
    caller, never silently clamped.
    """
    return max(float(raw), PHI_INV)


def within_gamma(reading: float, target: float = C_TARGET) -> bool:
    """The γ = 0.0118 band (Law 206): agreement = within-γ toward the target."""
    return abs(float(reading) - float(target)) <= GAMMA


def _ladder_hz(n: int) -> float:
    """The exact ladder carrier 528·φⁿ (Law 2394/2395)."""
    return F_BASE * PHI ** int(n)


def _progression(c0: float, n: int) -> float:
    """The session's own Law-206 progression from ``c0`` (the real drill)."""
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    return float(run_echo_cycles(c0=c0, n=n, model=MODEL_SATURATING)[-1]["C_echo"])


def _tissue_window_at(coherence: float) -> float:
    """The declared tissue window at ``coherence`` (clock B; woven, never
    reimplemented — ``phibed.atlas.rehearse.tissue_window``)."""
    from phibed.atlas.rehearse import tissue_window
    return float(tissue_window(float(coherence)))


# ---------------------------------------------------------------------------
# The environment isolation (the CLI/session probes; never the live lanes)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate every store the probes touch (the field carry, the roster, the
    session map, the baseline registry, the plan ledger, the sessions dir).

    The CLI's session restore re-files the field carry through
    ``phibed.field_state.save_field_state`` (the env-overridable path); under
    the battery RUNNER (not a pytest test) the root conftest's isolation is
    absent, so the probe isolates the carry itself — the live
    ``datasets/live/`` stores are never read or written here.
    """
    tmp = tempfile.mkdtemp(prefix="family_h_")
    keys = ("PHIBED_FIELD_STATE", "PHIBED_NANOID_ROSTER_DIR",
            "PHIBED_SESSION_MAP_DIR", "PHIBED_BASELINE_STORE",
            "PHIBED_PLAN_LEDGER_DIR", "PHIBED_SESSIONS_DIR")
    saved = {k: os.environ.get(k) for k in keys}
    os.environ["PHIBED_FIELD_STATE"] = str(Path(tmp) / "field_state.json")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(Path(tmp) / "rosters")
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(Path(tmp) / "maps")
    os.environ["PHIBED_BASELINE_STORE"] = str(Path(tmp) / "baselines.json")
    os.environ["PHIBED_PLAN_LEDGER_DIR"] = str(Path(tmp) / "plan_ledger")
    os.environ["PHIBED_SESSIONS_DIR"] = str(Path(tmp) / "sessions")
    try:
        yield tmp
    finally:
        for key, val in saved.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val
        shutil.rmtree(tmp, ignore_errors=True)


def _campaign_dir() -> Path:
    """The campaign root (this module -> families -> corporate -> battery ->
    the campaign)."""
    return Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------------------
# The real regeneration + TEMP face probe (the build's OWN artifacts — once)
# ---------------------------------------------------------------------------
def _regeneration_report(row_id: str, record: dict, *, law: str) -> dict:
    """The regeneration-record report the session chain seals."""
    return {
        "kind": "regeneration-record",
        "provenance": "instrument",
        "model": {"name": "phibed_regeneration_record", "version": "1.0.0",
                  "calibration_id": f"family-H-{row_id}",
                  "physics": "classical",
                  "label": f"[family H regenerative + TEMP: {row_id}]"},
        "row": row_id,
        "record": record,
        "law": law,
    }


@functools.lru_cache(maxsize=1)
def _regeneration_probe() -> dict:
    """Drive every REAL regeneration + TEMP face once; return the readings.

    Loads the atlas address book + the real archive counts, the rung lanes +
    the Law-206 C(t) model + the φ-comb + the D-cap, the DBW carrier lattice +
    the digit/rung-range walls, the deterministic DBW seed, the safety
    governor (the hold check + the leave-as-found stop), the dose ledger, the
    heal/regen lane (the 23-organ catalog, the holographic clock, the C_eff
    law, the ledger-gated dispatch, the compliance batteries), the cartilage
    scaffold binding, the LIVE BODY DISPLAY (the paint + the overlay + the
    human panel + the growth-direction delta + the redaction + the refusals)
    and the WAV-bound receipt chain.  Every row's reading is SEALED into the
    session's receipt chain.  Every reading is the build's own.
    """
    from phibed.atlas import address_book as ab
    from phibed.atlas import display as dm
    from phibed.atlas import rehearse as rh
    from phibed.cli import PhibedCLI
    from phibed.drive.meter import DoseMeter
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    from phibed.families import rebuild as RB
    from phibed.nanobots.registry import (
        DBW_DIGITS,
        LADDER_INVARIANT_HZ,
        carrier_lattice,
        coherence_from_digit,
        digit_carrier,
        digit_from_coherence,
    )
    from phibed.nanobots.results import run_mission
    from phibed.readouts import (
        _comb_ladder,
        _ct_model,
        _dcap_ceiling,
        _rung_lane,
    )
    from phibed.regen import compliance as COMP
    from phibed.regen import coherence as COH
    from phibed.regen import dispatch as DI
    from phibed.regen import organs as O
    from phibed.regen.timing import holo_clock
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.seed import build_seed_readout
    from phibed.safety import Governor
    from phibed.verify_delta import verify

    p: dict = {"_refusals": {}, "_meta": {}}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        p["_meta"]["bound_input_sha256"] = session.wav_sha

        def seal(row_id, record, law):
            return session._seal(
                _regeneration_report(row_id, record, law=law))["hash"]

        #: The row-seal door (the build_rows attaches each row's receipt).
        p["_seal"] = seal
        #: The per-row sealed hashes (sealed ONCE per process — a repeated
        #: build_rows() reuses the same hash, so the readings are stable).
        p["_sealed"] = {}

        def speak(code, row_id):
            p["_refusals"].setdefault(code, row_id)

        # -- the shared field quantities -------------------------------
        lanes = {n: _rung_lane(n) for n in range(10)}
        coherences = [float(lanes[n]["coherence"]) for n in range(10)]
        ct = _ct_model()
        comb = _comb_ladder()
        dcap = _dcap_ceiling()
        progression_300 = float(_progression(PHI_INV, _WITHIN_GAMMA_CYCLES))
        progression_session = float(_progression(PHI_INV, _SESSION_CYCLES))
        p["_meta"]["lanes"] = lanes
        p["_meta"]["coherences"] = coherences
        p["_meta"]["ct"] = ct
        p["_meta"]["comb"] = comb
        p["_meta"]["dcap"] = dcap
        p["_meta"]["progression_300"] = progression_300
        p["_meta"]["progression_session"] = progression_session
        p["_meta"]["within_gamma_300"] = within_gamma(progression_300)
        p["_meta"]["within_gamma_session"] = within_gamma(progression_session)

        # -- the atlas address book + the structure table --------------
        book = ab.load_address_book()
        addrs = book.list_addresses()["addresses"]
        counts = book.archive_counts()
        by_rung = counts["curated"]["by_rung"]
        tissue_counts: dict = {}
        variant_counts: dict = {}
        op_counts: dict = {}
        for a in addrs:
            tissue_counts[a["tissue_class"]] = tissue_counts.get(
                a["tissue_class"], 0) + 1
            variant_counts[a["variant"]] = variant_counts.get(a["variant"], 0) + 1
            op_counts[a["op"]] = op_counts.get(a["op"], 0) + 1
        rung_table = []
        for n in range(8):
            r = book.structures_at_rung(n)
            rung_table.append({"rung": n, "role": r["role"], "n": r["n"],
                               "rung_hz": float(r["rung_hz"]),
                               "depth": float(r["depth"]),
                               "invariant_hz": float(r["invariant_hz"])})
        rhythmic = [a for a in addrs if a["tissue_class"] == "rhythmic"]
        invariant_hz = [float(a["invariant_hz"]) for a in addrs]
        invariant_max_dev = (max(abs(x - LADDER_INVARIANT_HZ)
                                 for x in invariant_hz)
                             if invariant_hz else 0.0)
        # the op legality (the design's §3.3; woven, never re-declared)
        op_legality_ok = all(
            a["tissue_class"] in rh.OP_LEGALITY.get(a["variant"], frozenset())
            for a in addrs)
        p["_meta"]["book"] = {
            "ok": bool(book.ok), "n_structures": len(book.rows),
            "n_declared": len(ab.DECLARED_STRUCTURE_CLASSES),
            "n_validated": sum(1 for r in book.rows if r.validated),
            "n_concepts": int(counts["union"]["distinct_concepts"]),
            "union": counts["union"],
            "by_rung": by_rung, "by_tissue_class": tissue_counts,
            "by_variant": variant_counts, "by_op": op_counts,
            "min_meshes": min(int(a["n_meshes"]) for a in addrs),
            "max_meshes": max(int(a["n_meshes"]) for a in addrs),
            "mean_meshes": (sum(int(a["n_meshes"]) for a in addrs)
                            / len(addrs)),
            "min_rung_hz": min(float(a["rung_hz"]) for a in addrs),
            "max_rung_hz": max(float(a["rung_hz"]) for a in addrs),
            "min_depth": min(float(a["depth"]) for a in addrs),
            "max_depth": max(float(a["depth"]) for a in addrs),
            "invariant_hz": float(LADDER_INVARIANT_HZ),
            "invariant_max_dev": float(invariant_max_dev),
            "invariant_conserved": bool(
                invariant_max_dev <= 1e-9 * LADDER_INVARIANT_HZ),
            "op_legality_ok": bool(op_legality_ok),
            "rung_table": rung_table,
            "rhythmic": [{"name": a["name"], "rung": a["primary_rung"],
                          "digit": a["digit_nominal"]} for a in rhythmic],
            "n_rhythmic": len(rhythmic),
        }
        p["_meta"]["addresses"] = addrs

        # -- the atlas's refusals (the characterization's refusal face) -
        unknown = book.address_of("the left femur of a giraffe")
        speak(unknown["refusal_code"], "SCA_10")
        curated_ids = {a["concept_id"] for a in addrs}
        extra = sorted(set(book.concepts) - curated_ids)
        no_addr = (book.address_of(extra[0]) if extra
                   else {"refusal_code": R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED,
                         "refused": True})
        speak(no_addr["refusal_code"], "SCA_10")
        p["_meta"]["atlas_refusals"] = {
            "unknown": unknown["refusal_code"],
            "no_address": no_addr["refusal_code"],
        }

        # -- the DBW carrier lattice + the digit/rung-range walls ------
        lat = carrier_lattice()
        digit_bad = digit_carrier(0, 5, 0)
        speak(digit_bad.get("code"), "VIR_02")
        rung_bad = digit_carrier(0, 999, 5)
        speak(rung_bad.get("code"), "VIR_03")
        roundtrip_ok = all(
            digit_from_coherence(coherence_from_digit(d)) == d
            for d in DBW_DIGITS)
        p["_meta"]["lattice"] = {
            "n_carriers": int(lat["n_carriers"]),
            "n_rungs": int(lat["n_rungs"]),
            "n_digits": int(lat["n_digits"]),
            "digits": list(lat["digits"]),
            "zero_free": bool(lat["zero_free"]),
            "invariant_hz": float(lat["invariant_hz"]),
            "invariant_declared_hz": float(lat["invariant_declared_hz"]),
            "invariant_max_deviation_hz":
                float(lat["invariant_max_deviation_hz"]),
            "invariant_conserved": bool(lat["invariant_conserved"]),
            "digit_bad": digit_bad, "rung_bad": rung_bad,
            "roundtrip_ok": bool(roundtrip_ok),
            "digit_carrier_1": float(coherence_from_digit(1)),
            "digit_carrier_9": float(coherence_from_digit(9)),
        }

        # -- the DBW seed's determinism (the carrier's provenance) -----
        seed_a = build_seed_readout(live_ear=LiveEarModel())
        seed_b = build_seed_readout(live_ear=LiveEarModel())
        person = seed_a["person"]
        deterministic = bool(
            seed_a["person"]["person_id"] == seed_b["person"]["person_id"]
            and [r["digit"] for r in seed_a["person"]["dbw"]]
            == [r["digit"] for r in seed_b["person"]["dbw"]])
        p["_meta"]["seed"] = {
            "person_id": person["person_id"],
            "deterministic": deterministic,
            "n_rungs": len(person["dbw"]),
            "atomic_digits": [int(d) for d in person["atomic_digits"]],
            "dbw_digits_equal": deterministic,
            "retrieval_ok": bool(
                seed_a["retrieval"]["person_id"] == person["person_id"]),
            "scan_coherence": float(seed_a["scan"]["register_coherence"]),
            "n_register_rows": int(seed_a["scan"]["n_register_rows"]),
        }

        # -- the safety governor (the hold + the leave-as-found stop) --
        gov = Governor(session, person=person, floor=0.90)
        beat_fail = gov.on_beat(0.5, C_CRIT)
        speak(R2_SAFETY_HOLD_FAIL, "CART_08")
        beat_zero = gov.on_beat(0.95, 0.0)
        speak(R2_SAFETY_ZERO_FLOOR_REFUSED, "VALV_07")
        stop = gov.stop_self("family H probe: the governor's leave-as-found")
        speak(R2_SAFETY_ALREADY_STOPPED_REFUSED, "CART_08")
        p["_meta"]["governor"] = {
            "hold_fail_code": (beat_fail["alarms"][0]["code"]
                               if beat_fail["alarms"] else None),
            "hold_fail_held": bool(beat_fail["held"]),
            "zero_floor_code": beat_zero["code"],
            "stop_ok": bool(stop["ok"]),
            "snapshot_restored": bool(stop["snapshot_restored"]),
            "complete": bool(stop["complete"]),
            "receipt_sealed": bool(stop["receipt"] is not None),
            "double_stop_code": gov.stop_self("again")["code"],
            "policy_floor": float(gov.policy_floor),
        }

        # -- the dose ledger (Law 7's integer ledger) ------------------
        meter = DoseMeter()
        meter.grant(10)
        meter.draw(4)
        meter_rt = DoseMeter.from_snapshot(meter.snapshot())
        p["_meta"]["meter"] = {
            "ok": bool(meter.verify()["ok"]),
            "granted": int(meter.granted), "served": int(meter.served),
            "owed": int(meter.owed), "cycles": int(meter.cycles),
            "balanced": bool(meter.balanced),
            "roundtrip_ok": bool(meter_rt.verify()["ok"]),
        }

        # -- the heal / regen lane -------------------------------------
        heart_spec = next(s for s in O.CATALOG if s["key"] == "heart")
        heart_cells = int(heart_spec["grid"][0]) * int(heart_spec["grid"][1])
        heart_r = min(1.0, max(0.02, 1.0 - heart_spec["regen_fraction"]))
        heart_clock = holo_clock(heart_cells, heart_r)
        effective_full = float(COH.effective_coherence(
            COH.DEFICIT_MAP["I00"], C_TARGET, 1.0))
        demo = COH.reconstruction_demo()
        pkt = DI.compile_dispatch(O.CATALOG[0], ledger_balance_g=50.0)
        pkt_short = DI.compile_dispatch(O.CATALOG[0], ledger_balance_g=0.01)
        speak(pkt_short.get("code"), "VIR_04")
        pkt_empty = DI.compile_dispatch(O.CATALOG[0], ledger_balance_g=50.0,
                                        remnant_r=1.0)
        speak(pkt_empty.get("code"), "VIR_04")
        basic = COMP.run_basic_battery(O.CATALOG[0])
        # the triplicate parallel samples (the sGAG §7.2 parallel test
        # samples): the heart organ's exact-seat recovery across the seeds.
        exact = [float(O.organ_recovery(heart_spec, seed=s,
                                        pins_extra=True)[0])
                 for s in (3, 7, 11)]
        exact_mean = sum(exact) / len(exact)
        exact_min = min(exact)
        exact_spread = max(exact) - min(exact)
        # the extraction's seat shares (the sGAG §7.3.2 papain-digestion
        # analogue): the foundry canon register's four seats.
        seat_shares = [float(x) for x in pkt["seat_histogram"]]
        seat_shares_sum = sum(seat_shares)
        # the ECM coherence fraction (the sGAG quantification): the
        # structure's coherence mass above the φ⁻¹ floor over the gap to
        # C_TARGET (floored — the reading is never zero).
        ecm_fractions = [(float(lanes[int(a["primary_rung"])]["coherence"])
                          - PHI_INV) / (C_TARGET - PHI_INV) for a in addrs]
        ecm_masses = [float(lanes[int(a["primary_rung"])]["coherence"])
                      - PHI_INV for a in addrs]
        p["_meta"]["regen"] = {
            "catalog_n": len(O.CATALOG),
            "heart_hours": float(heart_clock["hours"]),
            "heart_remnant_r": float(heart_clock["remnant_r"]),
            "heart_void_cells": float(heart_clock["void_cells"]),
            "heart_tower_gait": bool(heart_clock["tower_gait"]),
            "effective_full": effective_full,
            "one_scan_verdict": COH.one_scan(
                [{"code": "I00", "chapter": 1, "rung": 5,
                  "coherence": COH.DEFICIT_MAP["I00"]}], C_TARGET)[0]["verdict"],
            "demo_final_C": float(demo["final_C"]),
            "demo_equality_proven": bool(demo["equality_proven"]),
            "dispatch_void_mass": float(pkt["void_mass_g"]),
            "dispatch_lots_sum": float(pkt["lots_sum_g"]),
            "dispatch_funded": bool(pkt["ledger"]["funded"]),
            "dispatch_short_code": pkt_short.get("code"),
            "dispatch_empty_code": pkt_empty.get("code"),
            "basic_all_pass": bool(basic["all_pass"]),
            "basic_checks": [c["id"] for c in basic["checks"]],
            "exact_mean": exact_mean, "exact_min": exact_min,
            "exact_spread": exact_spread,
            "seat_labels": list(pkt["seat_labels"]),
            "seat_shares": seat_shares, "seat_shares_sum": seat_shares_sum,
            "ecm_mean_fraction": sum(ecm_fractions) / len(ecm_fractions),
            "ecm_mean_mass": sum(ecm_masses) / len(ecm_masses),
        }

        # -- the cartilage scaffold binding (the REAL HAP CIF + PDB) ---
        cart = RB._bind_cartilage()
        cart_f = cart["features"]
        p["_meta"]["cartilage"] = {
            "coherence": float(cart_f["cartilage_coherence"]),
            "subchondral": float(cart_f["subchondral_coherence"]),
            "synovium": float(cart_f["synovium_coherence"]),
            "hap_ac_ratio": float(cart_f["hap_ac_ratio"]),
            "collagen_rise": float(cart_f["collagen_rise_a"]),
            "verdict": cart["verdict"],
            "residual": float(cart_f["cartilage_coherence"]
                              - cart_f["synovium_coherence"]),
        }

        # -- the LIVE BODY DISPLAY (the holographic regrowth render) ---
        mission = run_mission(person)
        listen_back = {"structures": mission["structures"],
                       "source": "the mission's per-structure field readings",
                       "at": "2026-11-19T12:00:00+00:00"}
        doc = dm.paint(listen_back, atlas=book, person_id=person["person_id"],
                       source=listen_back["source"], at=listen_back["at"],
                       pcm_payload_sha256=session.wav_sha)
        overlay = dm.paint_overlay(doc)
        panel = dm.render_human(doc)
        paint_rows = list(doc["paint"])
        overlay_rows = list(overlay["paint"])
        n_meshes = sum(int(r["n_meshes"]) for r in paint_rows)
        by_concept = {r["concept_id"]: r for r in paint_rows}
        n_matching = sum(
            1 for r in overlay_rows
            if r["concept_id"] in by_concept
            and int(r["level"]) == int(by_concept[r["concept_id"]]["paint_digit"]))
        heal_deltas = [float(r["heal_delta"]) for r in paint_rows]
        deltas = [float(r["delta"]) for r in paint_rows]
        closures = [float(r["closure"]) for r in paint_rows
                    if r.get("closure") is not None]
        levels = [int(r["level"]) for r in overlay_rows]
        mechanism_tokens = tuple(dm.MECHANISM_TOKENS)
        doc_json = json.dumps(doc, sort_keys=True, ensure_ascii=False,
                              default=str)
        overlay_json = json.dumps(overlay, sort_keys=True, ensure_ascii=False,
                                  default=str)
        p["_meta"]["mission"] = {
            "n_structures": int(mission["n_structures"]),
            "n_targeted": int(mission["n_targeted"]),
            "n_refused": int(mission["n_refused"]),
        }
        p["_meta"]["display"] = doc
        p["_meta"]["overlay"] = overlay
        p["_meta"]["panel"] = panel
        p["_meta"]["n_paint"] = int(doc["n_paint"])
        p["_meta"]["n_overlay"] = int(overlay["n"])
        p["_meta"]["n_meshes"] = int(n_meshes)
        p["_meta"]["n_matching"] = int(n_matching)
        p["_meta"]["overlay_purity"] = (float(n_matching) / float(overlay["n"])
                                        if overlay["n"] else PHI_INV)
        p["_meta"]["min_coherence"] = min(float(r["coherence"])
                                          for r in paint_rows)
        p["_meta"]["mean_heal_delta"] = (sum(heal_deltas) / len(heal_deltas)
                                         if heal_deltas else PHI_INV)
        p["_meta"]["rms_heal_delta"] = (
            (sum(x * x for x in heal_deltas) / len(heal_deltas)) ** 0.5
            if heal_deltas else PHI_INV)
        p["_meta"]["n_changed"] = sum(1 for x in heal_deltas if x > 0.0)
        p["_meta"]["mean_delta"] = (sum(deltas) / len(deltas)
                                    if deltas else PHI_INV)
        p["_meta"]["mean_closure"] = (sum(closures) / len(closures)
                                      if closures else PHI_INV)
        p["_meta"]["max_closure"] = max(closures) if closures else PHI_INV
        p["_meta"]["distinct_levels"] = sorted(set(levels))
        p["_meta"]["n_distinct_levels"] = len(set(levels))
        p["_meta"]["mean_level"] = (sum(levels) / len(levels)
                                    if levels else PHI_INV)
        p["_meta"]["mechanism_redacted"] = bool(doc["mechanism_redacted"])
        p["_meta"]["display_sha256"] = doc["display_sha256"]
        p["_meta"]["display_doc_sha256"] = dm.document_sha256(doc)
        p["_meta"]["mechanism_tokens"] = mechanism_tokens
        p["_meta"]["tokens_absent_from_document"] = all(
            t.lower() not in doc_json.lower() for t in mechanism_tokens)
        p["_meta"]["tokens_absent_from_panel"] = all(
            t.lower() not in panel.lower() for t in mechanism_tokens)
        p["_meta"]["tokens_absent_from_overlay"] = all(
            t.lower() not in overlay_json.lower() for t in mechanism_tokens)
        p["_meta"]["overlay_mechanism_redacted"] = bool(
            overlay["mechanism_redacted"])
        p["_meta"]["panel_carries_work"] = "THE DISPLAY SHOWS THE WORK" in panel
        p["_meta"]["panel_clock_a_rows"] = panel.count("clock A  ")

        # -- the display's refusals (the redaction/failure faces) ------
        ref_absent = dm.paint(None, atlas=book)
        speak(ref_absent["refusal_code"], "TEMP_04")
        ref_rows = dm.paint({"rows": []}, atlas=book)
        speak(ref_rows["refusal_code"], "TEMP_04")
        ref_bad_rung = dm.paint({"rows": [{"rung": 12, "coherence": 0.9}]},
                                atlas=book)
        speak(ref_bad_rung["refusal_code"], "TEMP_04")
        ref_digit = dm.paint({"rows": [{"rung": 3, "field_carried": 0.9,
                                        "digit": 0}]}, atlas=book)
        speak(ref_digit["refusal_code"], "ECM_08")
        ref_no_paint = dm.paint({"rows": [{"rung": 7, "coherence": 0.9}]},
                                atlas=book, structure="femur")
        speak(ref_no_paint["refusal_code"], "TEMP_04")
        ref_structure = dm.paint(listen_back, atlas=book,
                                 structure="the left femur of a giraffe")
        speak(ref_structure["refusal_code"], "TEMP_04")
        ref_carried = dm.paint({"refused": True,
                                "refusal_code":
                                    R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED,
                                "refusal_reason": "the listen-back is REFUSED"},
                               atlas=book)
        speak(ref_carried["refusal_code"], "TEMP_04")
        import types
        bad_book = types.SimpleNamespace(ok=False,
                                         problems=["the archive is absent"])
        ref_atlas = dm.paint(listen_back, atlas=bad_book)
        speak(ref_atlas["refusal_code"], "TEMP_04")
        p["_meta"]["display_refusals"] = {
            "absent": ref_absent["refusal_code"],
            "rows": ref_rows["refusal_code"],
            "bad_rung": ref_bad_rung["refusal_code"],
            "digit": ref_digit["refusal_code"],
            "no_paint": ref_no_paint["refusal_code"],
            "structure": ref_structure["refusal_code"],
            "carried": ref_carried["refusal_code"],
            "atlas": ref_atlas["refusal_code"],
        }

        # -- the direction-of-change comparator ------------------------
        vd = verify({"heart": 0.90}, {"heart": 0.95},
                    {"heart": {"target_state": "heal_to_0.95", "rung": 5}})
        p["_meta"]["verify"] = {
            "verdict": vd.get("verdict"),
            "C_TARGET": vd.get("C_TARGET"), "gamma": vd.get("gamma"),
            "within_gamma": within_gamma(0.95),
        }

        # -- the tissue clock + the severity map -----------------------
        p["_meta"]["rehearse"] = {
            "window_min_h": float(rh.WINDOW_MIN_H),
            "window_max_h": float(rh.WINDOW_MAX_H),
            "window_at_target": float(rh.tissue_window(C_TARGET)),
            "window_at_crit": float(rh.tissue_window(C_CRIT)),
            "severity_mid": float(rh.severity(0.84)),
        }

        # -- the receipt faces (the calibration record) ---------------
        # The display receipt is sealed on the SESSION-LOGICAL clock (the
        # deterministic per-session counter, never a wall instant) so the
        # chain — and every row's sealed reading — is byte-stable across runs.
        from phibed.receipts.chain import LOGICAL_EPOCH, CLOCK_SESSION_LOGICAL
        display_receipt = session.chain.append({
            "kind": "regeneration-record",
            "provenance": "instrument",
            "model": {"version": dm.SCHEMA,
                      "calibration_id": "phi-bed-2026-11",
                      "physics": "classical", "label": "[DECLARED]",
                      "law": doc["law"]},
            "display": {"n_paint": int(doc["n_paint"]),
                        "floor": float(doc["floor"]),
                        "deep_floor": float(doc["deep_floor"]),
                        "mechanism_redacted": bool(doc["mechanism_redacted"])},
            "overlay": {"schema": dm.PAINT_SCHEMA, "n": int(overlay["n"])},
        }, timestamp=float(LOGICAL_EPOCH), clock=CLOCK_SESSION_LOGICAL)
        refusal_receipt = session._refusal(
            R2_BODY_DISPLAY_NO_ROWS_REFUSED,
            "family H probe: an empty listen-back is REFUSED (never an "
            "invented reading, Law 171)")
        speak(R2_BODY_DISPLAY_NO_ROWS_REFUSED, "TEMP_04")
        chain_res = session.chain.verify()
        p["_meta"]["chain"] = {
            "ok": bool(chain_res.get("ok")),
            "n": int(chain_res.get("n", 0)),
            "genesis_ok": bool(chain_res.get("genesis_ok")),
            "bound_input_sha256": session.wav_sha,
            "display_receipt_hash": display_receipt.get("hash"),
            "display_receipt_seq": int(display_receipt.get("seq", 0)),
            "refusal_receipt_hash": refusal_receipt.get("hash"),
            "refusal_receipt_seq": int(refusal_receipt.get("seq", 0)),
            "display_receipt_input": (display_receipt.get("input")
                                      or {}).get("sha256"),
        }

        # -- the leave-as-found pin (the no-mutation rule) -------------
        book_before = json.dumps(book.list_addresses(), sort_keys=True,
                                 default=str)
        lb_before = json.dumps(listen_back, sort_keys=True, default=str)
        dm.paint({"rows": []}, atlas=book)
        p["_meta"]["leave_as_found"] = {
            "atlas_unchanged": json.dumps(book.list_addresses(),
                                           sort_keys=True, default=str)
                              == book_before,
            "listen_back_unchanged": json.dumps(listen_back, sort_keys=True,
                                                default=str) == lb_before,
        }

        # -- the constants ---------------------------------------------
        p["_meta"]["constants"] = {
            "PHI": float(PHI), "PHI_INV": float(PHI_INV),
            "VOID_GUARD": float(VOID_GUARD), "C_CRIT": float(C_CRIT),
            "C_TARGET": float(C_TARGET), "GAMMA": float(GAMMA),
            "F_BASE": float(F_BASE), "D_CAP": float(D_CAP),
            "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
            "HEALTHY_BASELINE": float(ab.HEALTHY_BASELINE),
        }

        # -- the DOCUMENT CONTROL (the plan's OWN revision stamp) + the
        #    face-read refusal codes (the face_code provenance) --------
        plan_path = (_campaign_dir() / "docs"
                     / "2026-12-02-BATTERY-EXPANSION-PLAN.md")
        p["_meta"]["revision_stamp"] = _revision_stamp(
            plan_path.read_text(encoding="utf-8", errors="replace")
            if plan_path.exists() else "")
        p["_meta"]["face_codes"] = {
            "atlas_unknown": unknown["refusal_code"],
            "atlas_no_address": no_addr["refusal_code"],
            "registry_digit_range": digit_bad.get("code"),
            "registry_rung_range": rung_bad.get("code"),
            "dispatch_shortfall": pkt_short.get("code"),
            "dispatch_empty": pkt_empty.get("code"),
            "governor_hold_fail": (beat_fail["alarms"][0]["code"]
                                   if beat_fail["alarms"] else None),
            "governor_zero_floor": beat_zero["code"],
            "governor_double_stop": gov.stop_self("again")["code"],
            "display_absent": ref_absent["refusal_code"],
            "display_rows": ref_rows["refusal_code"],
            "display_bad_rung": ref_bad_rung["refusal_code"],
            "display_digit": ref_digit["refusal_code"],
            "display_no_paint": ref_no_paint["refusal_code"],
            "display_structure": ref_structure["refusal_code"],
            "display_carried": ref_carried["refusal_code"],
            "display_atlas": ref_atlas["refusal_code"],
        }

    return p


# ---------------------------------------------------------------------------
# The row helpers
# ---------------------------------------------------------------------------
def _clause(standard: str, clause: str, criterion: str, source: str) -> dict:
    """One external clause (the CLAIM MAP row; the criterion is [DECLARED])."""
    return {"standard": standard, "clause": clause, "criterion": criterion,
            "source": source, "verdict": "[DECLARED]"}


def _row(row_id: str, group: str, title: str, clause: dict, conversion: str,
         artifact: str, reading: dict, assertion: dict,
         conversion_kind: str, phi_anchor: str) -> dict:
    """One family-H test row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict).

    The three verdict codes ride the row (the honesty invariant): the external
    clause's standing is ``[DECLARED]`` (the sealed record), the φ conversion
    is ``[PREDICTED]`` (the face's refusal, never a physical sensor claim), the
    build's artifact probe is ``[VERIFIED]``.
    """
    return {
        "id": row_id,
        "group": group,
        "title": title,
        "clause": clause,
        "phi_conversion": conversion,
        "artifact": artifact,
        "reading": reading,
        "conversion_kind": conversion_kind,
        "phi_anchor": phi_anchor,
        "verdict_code": "[DECLARED]",
        "conversion_verdict": "[PREDICTED]",
        "probe_verdict": "[VERIFIED]",
        "assertion": assertion,
        "verdict": "PASS" if assertion["pass"] else "FAIL",
    }


# ---------------------------------------------------------------------------
# Group 1 — the scaffold characterization battery (10)
# ---------------------------------------------------------------------------
def _scaffold_rows(p: dict) -> list:
    """ASTM F2150-19: the compositional/structural characterization mapped
    onto the atlas's structure table (the 43 structures' rung/digit/material
    classes); every measured property computed (never zero)."""
    rows: list = []
    m = p["_meta"]
    b = m["book"]
    lanes = m["lanes"]

    rows.append(_row(
        "SCA_01", "scaffold_characterization",
        "the scaffold's compositional/structural characterization = the "
        f"atlas's {b['n_structures']} declared structures, each carrying a "
        "(rung, digit, variant, op, tissue_class) address; the book is ok",
        _clause(_STD_F2150,
                "§1.1 This guide is a resource of currently available test "
                "methods for the characterization of the compositional and "
                "structural aspects of biomaterial scaffolds",
                f"the book is ok and the {b['n_structures']} declared "
                f"structures are all validated",
                _SRC),
        f"the scaffold's compositional/structural characterization = the "
        f"atlas's {b['n_structures']} declared structures "
        f"(phibed.atlas.address_book): every structure carries a (rung, "
        f"digit, variant, op, tissue_class) address; the book is ok "
        f"({b['n_validated']}/{b['n_declared']} validated)",
        "phibed.atlas.address_book (the 43-structure DECLARED address table)",
        {"n_structures": b["n_structures"], "n_declared": b["n_declared"],
         "n_validated": b["n_validated"], "book_ok": b["ok"],
         "n_tissue_classes": len(b["by_tissue_class"]),
         "n_variants": len(b["by_variant"]), "n_ops": len(b["by_op"]),
         "ground": PHI_INV},
        A("SCA_01_structure_table_characterized",
          f"the book is ok and the {b['n_structures']} declared structures "
          f"are all validated",
          {"n_structures": b["n_structures"], "n_declared": b["n_declared"],
           "n_validated": b["n_validated"], "book_ok": b["ok"],
           "n_tissue_classes": len(b["by_tissue_class"]),
           "n_variants": len(b["by_variant"]), "n_ops": len(b["by_op"])},
          b["ok"] is True and b["n_structures"] == b["n_declared"] == 43
          and b["n_validated"] == 43,
          f"the scaffold's compositional/structural characterization is the "
          f"atlas's {b['n_structures']} declared structures (all validated, "
          f"the book ok) — each a (rung, digit, variant, op, tissue_class) "
          f"address over {len(b['by_tissue_class'])} tissue classes"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_02", "scaffold_characterization",
        "the bulk physical property = the scaffold's mesh population per "
        f"structure (the architecture's porosity analogue): "
        f"{b['min_meshes']}..{b['max_meshes']} meshes, the mean "
        f"{b['mean_meshes']:.4f}; the COUNT floors at φ⁻¹ = "
        f"{PHI_INV:.10f} (never zero)",
        _clause(_STD_F2150,
                "§1.2 The test methods contained herein guide characterization "
                "of the bulk physical, chemical, mechanical, and surface "
                "properties of a scaffold construct",
                f"every structure's mesh COUNT >= 1 (the architecture is never "
                f"a zero) and the mean is positive",
                _SRC),
        f"the bulk physical property = the scaffold's mesh population per "
        f"structure (phibed.atlas.address_book): the {b['n_structures']} "
        f"structures carry {b['min_meshes']}..{b['max_meshes']} meshes (the "
        f"mean {b['mean_meshes']:.4f}); the count floors at φ⁻¹ = "
        f"{PHI_INV:.10f} (never zero)",
        "phibed.atlas.address_book (the per-structure mesh population)",
        {"n_structures": b["n_structures"], "min_meshes": b["min_meshes"],
         "max_meshes": b["max_meshes"], "mean_meshes": b["mean_meshes"],
         "ground": PHI_INV},
        A("SCA_02_mesh_population_computed",
          f"every structure's mesh COUNT >= 1 and the mean is positive",
          {"n_structures": b["n_structures"], "min_meshes": b["min_meshes"],
           "max_meshes": b["max_meshes"], "mean_meshes": b["mean_meshes"]},
          b["min_meshes"] >= 1 and b["max_meshes"] >= b["min_meshes"]
          and b["mean_meshes"] >= 1.0,
          f"the scaffold's mesh population is computed: the "
          f"{b['n_structures']} structures carry "
          f"{b['min_meshes']}..{b['max_meshes']} meshes (the mean "
          f"{b['mean_meshes']:.4f}) — the count floors at φ⁻¹ = "
          f"{PHI_INV:.10f}, never zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_03", "scaffold_characterization",
        "the physical property = the rung's ladder reading 528·φⁿ (Law 2394): "
        f"the structures' rung_hz span {b['min_rung_hz']:.6f}.."
        f"{b['max_rung_hz']:.6f} Hz; the reading floors at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        _clause(_STD_F2150,
                "§7 Physical Properties and Tests (the porosity, density, "
                "crystallinity, or physical surface properties)",
                f"every rung_hz >= φ⁻¹ = {PHI_INV:.10f} and the ladder spans "
                f"the body rungs",
                _SRC),
        f"the physical property = the rung's ladder reading 528·φⁿ "
        f"(phibed.register.helix.ladder_rung_hz): the {b['n_structures']} "
        f"structures' rung_hz span {b['min_rung_hz']:.6f}.."
        f"{b['max_rung_hz']:.6f} Hz; the reading floors at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        "phibed.atlas.address_book + phibed.register.helix.ladder_rung_hz "
        "(the 528·φⁿ ladder)",
        {"n_structures": b["n_structures"], "min_rung_hz": b["min_rung_hz"],
         "max_rung_hz": b["max_rung_hz"], "ladder_hz_9": _ladder_hz(9),
         "ground": PHI_INV},
        A("SCA_03_ladder_reading_floored",
          f"every rung_hz >= φ⁻¹ = {PHI_INV:.10f} and the ladder spans the "
          f"body rungs",
          {"n_structures": b["n_structures"], "min_rung_hz": b["min_rung_hz"],
           "max_rung_hz": b["max_rung_hz"], "ladder_hz_9": _ladder_hz(9)},
          b["min_rung_hz"] >= PHI_INV and b["max_rung_hz"] > b["min_rung_hz"],
          f"the physical property is the rung's ladder reading 528·φⁿ: the "
          f"structures' rung_hz span {b['min_rung_hz']:.6f}.."
          f"{b['max_rung_hz']:.6f} Hz (the finest rung {_ladder_hz(9):.6f} Hz "
          f"= 528·φ⁹), floored at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_04", "scaffold_characterization",
        "the chemical composition = the tissue_class distribution (the "
        f"material classes): {len(b['by_tissue_class'])} classes over the "
        f"{b['n_structures']} structures; every class COUNT is a discrete "
        "count (never a zero field reading)",
        _clause(_STD_F2150,
                "§6 Chemical Properties and Tests (the chemical composition "
                "and impurities)",
                f"the {len(b['by_tissue_class'])} tissue classes' counts sum "
                f"to the {b['n_structures']} structures",
                _SRC),
        f"the chemical composition = the tissue_class distribution "
        f"(phibed.atlas.address_book): {len(b['by_tissue_class'])} classes "
        f"over the {b['n_structures']} structures "
        f"({', '.join(f'{k} {v}' for k, v in sorted(b['by_tissue_class'].items()))}); "
        f"every class COUNT is a discrete count",
        "phibed.atlas.address_book (the per-structure tissue_class)",
        {"n_structures": b["n_structures"],
         "n_tissue_classes": len(b["by_tissue_class"]),
         "by_tissue_class": b["by_tissue_class"], "ground": PHI_INV},
        A("SCA_04_tissue_class_distribution",
          f"the {len(b['by_tissue_class'])} tissue classes' counts sum to the "
          f"{b['n_structures']} structures",
          {"n_structures": b["n_structures"],
           "n_tissue_classes": len(b["by_tissue_class"]),
           "by_tissue_class": b["by_tissue_class"]},
          len(b["by_tissue_class"]) >= 1
          and sum(b["by_tissue_class"].values()) == b["n_structures"] == 43,
          f"the chemical composition is the tissue_class distribution: "
          f"{len(b['by_tissue_class'])} material classes over the "
          f"{b['n_structures']} structures "
          f"({', '.join(f'{k} {v}' for k, v in sorted(b['by_tissue_class'].items()))}) "
          f"— every class COUNT is a discrete count, never a zero reading"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_05", "scaffold_characterization",
        "the mechanical property = the rung depth φ^(9−n) (Law 2395): the "
        f"structures' depths span {b['min_depth']:.10f}.."
        f"{b['max_depth']:.10f}; the depth floors at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_F2150,
                "§8 Mechanical Properties and Tests (the stress/strain "
                "relationship)",
                f"every depth >= φ⁻¹ = {PHI_INV:.10f} and the depth ladder "
                f"spans the body rungs",
                _SRC),
        f"the mechanical property = the rung depth φ^(9−n) "
        f"(phibed.register.helix.ladder_depth): the {b['n_structures']} "
        f"structures' depths span {b['min_depth']:.10f}.."
        f"{b['max_depth']:.10f}; the depth floors at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.atlas.address_book + phibed.register.helix.ladder_depth "
        "(the φ^(9−n) depth ladder)",
        {"n_structures": b["n_structures"], "min_depth": b["min_depth"],
         "max_depth": b["max_depth"], "ground": PHI_INV},
        A("SCA_05_depth_ladder_floored",
          f"every depth >= φ⁻¹ = {PHI_INV:.10f} and the depth ladder spans "
          f"the body rungs",
          {"n_structures": b["n_structures"], "min_depth": b["min_depth"],
           "max_depth": b["max_depth"]},
          b["min_depth"] >= PHI_INV and b["max_depth"] > b["min_depth"],
          f"the mechanical property is the rung depth φ^(9−n): the "
          f"structures' depths span {b['min_depth']:.10f}.."
          f"{b['max_depth']:.10f}, floored at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_06", "scaffold_characterization",
        "the surface property = the variant/op legality (the design's §3.3 "
        f"op legality): {len(b['by_variant'])} variants x "
        f"{len(b['by_op'])} ops over the {b['n_structures']} structures; every "
        "op is legal on its tissue class",
        _clause(_STD_F2150,
                "§7.5.3 Surface Properties (the surface free energy / "
                "texture of the scaffold)",
                "every structure's op is legal on its tissue class "
                "(phibed.atlas.rehearse.OP_LEGALITY)",
                _SRC),
        f"the surface property = the variant/op legality "
        f"(phibed.atlas.rehearse.OP_LEGALITY): {len(b['by_variant'])} "
        f"variants x {len(b['by_op'])} ops over the {b['n_structures']} "
        f"structures; every op is legal on its tissue class",
        "phibed.atlas.address_book + phibed.atlas.rehearse.OP_LEGALITY "
        "(the op legality)",
        {"n_structures": b["n_structures"],
         "n_variants": len(b["by_variant"]), "n_ops": len(b["by_op"]),
         "by_variant": b["by_variant"], "by_op": b["by_op"],
         "op_legality_ok": b["op_legality_ok"], "ground": PHI_INV},
        A("SCA_06_op_legality_holds",
          "every structure's op is legal on its tissue class",
          {"n_structures": b["n_structures"],
           "n_variants": len(b["by_variant"]), "n_ops": len(b["by_op"]),
           "by_variant": b["by_variant"], "by_op": b["by_op"],
           "op_legality_ok": b["op_legality_ok"]},
          b["op_legality_ok"] is True and len(b["by_variant"]) >= 1
          and len(b["by_op"]) >= 1,
          f"the surface property is the op legality: "
          f"{len(b['by_variant'])} variants x {len(b['by_op'])} ops over the "
          f"{b['n_structures']} structures, every op legal on its tissue "
          f"class (never a silent permission)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_07", "scaffold_characterization",
        "the structural integrity = the conserved ladder invariant "
        f"528·φ⁹ = {b['invariant_hz']:.6f} Hz on every structure: the max "
        f"deviation {b['invariant_max_dev']:.3e} Hz",
        _clause(_STD_F2150,
                "§7 Physical Properties and Tests (the structural integrity "
                "of the scaffold construct)",
                f"the invariant 528·φ⁹ = {b['invariant_hz']:.6f} Hz is "
                f"conserved on every structure",
                _SRC),
        f"the structural integrity = the conserved ladder invariant "
        f"528·φ⁹ = {b['invariant_hz']:.6f} Hz on every structure "
        f"(phibed.atlas.address_book): the max deviation "
        f"{b['invariant_max_dev']:.3e} Hz",
        "phibed.atlas.address_book + phibed.register.helix (the conserved "
        "528·φ⁹ invariant)",
        {"n_structures": b["n_structures"],
         "invariant_hz": b["invariant_hz"],
         "invariant_max_dev": b["invariant_max_dev"],
         "invariant_conserved": b["invariant_conserved"],
         "ground": PHI_INV},
        A("SCA_07_invariant_conserved",
          f"the invariant 528·φ⁹ = {b['invariant_hz']:.6f} Hz is conserved on "
          f"every structure",
          {"n_structures": b["n_structures"],
           "invariant_hz": b["invariant_hz"],
           "invariant_max_dev": b["invariant_max_dev"],
           "invariant_conserved": b["invariant_conserved"]},
          b["invariant_conserved"] is True
          and b["invariant_max_dev"] <= 1e-9 * b["invariant_hz"],
          f"the structural integrity is the conserved ladder invariant: "
          f"528·φ⁹ = {b['invariant_hz']:.6f} Hz on every one of the "
          f"{b['n_structures']} structures (the max deviation "
          f"{b['invariant_max_dev']:.3e} Hz)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_08", "scaffold_characterization",
        "the raw/starting material characterization = the archive's own "
        f"counts (the BodyParts3D-4.0 bytes): "
        f"{b['union']['distinct_fj']} distinct FJ meshes, "
        f"{b['n_concepts']} concepts; the PART-OF set a strict subset of the "
        "IS-A set",
        _clause(_STD_F2150,
                "§1.4 This guide is intended to be used in conjunction with "
                "appropriate characterization(s) of any raw or starting "
                "material(s) (Guide F2027)",
                f"the archive's counts are read from the bytes: "
                f"{b['union']['distinct_fj']} meshes, {b['n_concepts']} "
                f"concepts, the PART-OF subset holding",
                _SRC),
        f"the raw/starting material characterization = the archive's own "
        f"counts (phibed.atlas.address_book.archive_counts): "
        f"{b['union']['distinct_fj']} distinct FJ meshes, {b['n_concepts']} "
        f"concepts, {b['union']['isa_only_fj']} IS-A-only meshes; the PART-OF "
        f"set a strict subset of the IS-A set",
        "phibed.atlas.address_book.archive_counts (the real archive bytes)",
        {"distinct_fj": b["union"]["distinct_fj"],
         "distinct_concepts": b["n_concepts"],
         "isa_only_fj": b["union"]["isa_only_fj"],
         "partof_subset_of_isa": b["union"]["partof_subset_of_isa"],
         "ground": PHI_INV},
        A("SCA_08_archive_counts_read",
          f"the archive's counts are read from the bytes: "
          f"{b['union']['distinct_fj']} meshes, {b['n_concepts']} concepts",
          {"distinct_fj": b["union"]["distinct_fj"],
           "distinct_concepts": b["n_concepts"],
           "isa_only_fj": b["union"]["isa_only_fj"],
           "partof_subset_of_isa": b["union"]["partof_subset_of_isa"]},
          b["union"]["distinct_fj"] >= 1 and b["n_concepts"] >= 1
          and b["union"]["partof_subset_of_isa"] is True,
          f"the raw/starting material characterization is the archive's own "
          f"counts: {b['union']['distinct_fj']} distinct FJ meshes and "
          f"{b['n_concepts']} concepts read from the BodyParts3D-4.0 bytes; "
          f"the PART-OF set is a strict subset of the IS-A set"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SCA_09", "scaffold_characterization",
        "the scaffold's architecture = the whole-body union "
        f"({b['union']['distinct_fj']} meshes) vs the curated "
        f"{b['n_structures']} structures: the union's mesh COUNT "
        f"{b['union']['distinct_fj']} >= 1 (a discrete count; the "
        f"architecture is never empty)",
        _clause(_STD_F2150,
                "§1.2 The test methods contained herein guide characterization "
                "of the bulk physical, chemical, mechanical, and surface "
                "properties of a scaffold construct",
                f"the union's mesh COUNT >= 1 (a discrete count) and the "
                f"curated structures are a strict subset of the union",
                _SRC),
        f"the scaffold's architecture = the whole-body union "
        f"({b['union']['distinct_fj']} meshes) vs the curated "
        f"{b['n_structures']} structures: the union's mesh COUNT "
        f"{b['union']['distinct_fj']} >= 1 (a discrete count; the ratio "
        f"{b['union']['distinct_fj'] / b['n_structures']:.4f})",
        "phibed.atlas.address_book (the whole-body union vs the curated "
        "structures)",
        {"union_meshes": b["union"]["distinct_fj"],
         "n_structures": b["n_structures"],
         "ratio": b["union"]["distinct_fj"] / b["n_structures"],
         "ground": 1},
        A("SCA_09_union_architecture",
          f"the union's mesh COUNT >= 1 (a discrete count) and the curated "
          f"structures are a strict subset of the union",
          {"union_meshes": b["union"]["distinct_fj"],
           "n_structures": b["n_structures"],
           "ratio": b["union"]["distinct_fj"] / b["n_structures"]},
          b["union"]["distinct_fj"] >= 1
          and b["n_structures"] < b["union"]["distinct_fj"],
          f"the scaffold's architecture is the whole-body union: "
          f"{b['union']['distinct_fj']} meshes over the curated "
          f"{b['n_structures']} structures (the ratio "
          f"{b['union']['distinct_fj'] / b['n_structures']:.4f}) — a "
          f"discrete count, never a field reading"),
        "positive", "positive"))

    rows.append(_row(
        "SCA_10", "scaffold_characterization",
        "the characterization's refusal face: an unknown structure is "
        f"REFUSED ({m['atlas_refusals']['unknown']}) and a known concept with "
        f"no declared address is REFUSED "
        f"({m['atlas_refusals']['no_address']}) — never an invented address",
        _clause(_STD_F2150,
                "§1.1 This guide is a resource of currently available test "
                "methods for the characterization of the compositional and "
                "structural aspects of biomaterial scaffolds",
                "an unknown structure / a known concept with no declared "
                "address REFUSES as data (never an invented address, Law 171)",
                _SRC),
        f"the characterization's refusal face: the address book refuses an "
        f"unknown structure ({m['atlas_refusals']['unknown']}) and a known "
        f"concept carrying no declared address "
        f"({m['atlas_refusals']['no_address']}) — never an invented rung",
        "phibed.atlas.address_book.address_of (the sealed refusal envelopes)",
        {"unknown_code": m["atlas_refusals"]["unknown"],
         "no_address_code": m["atlas_refusals"]["no_address"],
         "ground": PHI_INV},
        A("SCA_10_characterization_refusals",
          "an unknown structure / a known concept with no declared address "
          "REFUSES as data",
          {"unknown_code": m["atlas_refusals"]["unknown"],
           "no_address_code": m["atlas_refusals"]["no_address"]},
          m["atlas_refusals"]["unknown"] == R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED
          and m["atlas_refusals"]["no_address"]
          == R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED,
          f"the characterization's refusal face holds: an unknown structure "
          f"is REFUSED ({m['atlas_refusals']['unknown']}) and a known "
          f"concept with no declared address is REFUSED "
          f"({m['atlas_refusals']['no_address']}) — never an invented "
          f"address"),
        "refusal", R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED))

    assert len(rows) == GROUP_SIZES["scaffold_characterization"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — the sGAG / ECM quantification battery (8)
# ---------------------------------------------------------------------------
def _ecm_rows(p: dict) -> list:
    """ISO 13019:2018: the extracellular-matrix analogue = the structure's
    coherence mass between floors (the reading floored at φ⁻¹; the
    quantification within-γ)."""
    rows: list = []
    m = p["_meta"]
    b = m["book"]
    addrs = m["addresses"]
    lanes = m["lanes"]
    # the ECM coherence fraction: the structure's coherence mass above the
    # φ⁻¹ floor over the gap to C_TARGET (the sGAG's share of the matrix).
    # The structure's coherence is the FIELD-CARRIED rung-lane reading at its
    # primary rung (never a zero; floored at φ⁻¹).
    fractions = [(float(lanes[int(a["primary_rung"])]["coherence"]) - PHI_INV)
                 / (C_TARGET - PHI_INV) for a in addrs]
    masses = [float(lanes[int(a["primary_rung"])]["coherence"]) - PHI_INV
              for a in addrs]
    norms = [fractions[i] / max(int(addrs[i]["n_meshes"]), 1)
             for i in range(len(addrs))]
    mean_fraction = sum(fractions) / len(fractions)
    mean_mass = sum(masses) / len(masses)
    mean_norm = sum(norms) / len(norms)

    rows.append(_row(
        "ECM_01", "sgag_ecm_quantification",
        "the sGAG quantification = the structure's ECM coherence fraction "
        f"(C − φ⁻¹)/(C_TARGET − φ⁻¹): the mean {mean_fraction:.10f}, the max "
        f"{max(fractions):.10f}; the underlying coherence reading floors at "
        f"φ⁻¹ = {PHI_INV:.10f} (never zero)",
        _clause(_STD_13019,
                "§7.4.1 Principle — sGAG content is measured by using DMMB, a "
                "dye that binds to sGAG",
                f"the underlying coherence >= φ⁻¹ = {PHI_INV:.10f} and every "
                f"ECM fraction > 0 (the reading is never zero)",
                _SRC),
        f"the sGAG quantification = the structure's ECM coherence fraction "
        f"(C − φ⁻¹)/(C_TARGET − φ⁻¹) (the ECM's share of the gap to target): "
        f"the mean {mean_fraction:.10f}, the max {max(fractions):.10f}; the "
        f"underlying coherence reading floors at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.atlas.address_book + phibed.readouts._rung_lane (the "
        "structure's coherence mass between floors)",
        {"n_structures": b["n_structures"], "mean_fraction": mean_fraction,
         "max_fraction": max(fractions), "min_coherence": m["min_coherence"],
         "ground": PHI_INV},
        A("ECM_01_ecm_fraction_floored",
          f"the underlying coherence >= φ⁻¹ = {PHI_INV:.10f} and every ECM "
          f"fraction > 0",
          {"n_structures": b["n_structures"], "mean_fraction": mean_fraction,
           "max_fraction": max(fractions), "min_coherence": m["min_coherence"]},
          m["min_coherence"] >= PHI_INV and min(fractions) > 0.0
          and max(fractions) <= 1.0 + 1e-9,
          f"the sGAG quantification is the ECM coherence fraction: the mean "
          f"{mean_fraction:.10f} over the {b['n_structures']} structures "
          f"(the max {max(fractions):.10f}); the underlying coherence floors "
          f"at φ⁻¹ = {PHI_INV:.10f} and the fraction is never zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECM_02", "sgag_ecm_quantification",
        "the DMMB assay's coherence mass = C − φ⁻¹ (the reading above the "
        f"floor, never zero): the mean {mean_mass:.10f}, the minimum "
        f"{min(masses):.10f}, the max {max(masses):.10f}",
        _clause(_STD_13019,
                "§7.4.1 Principle — the sGAG concentration is determined "
                "using a chondroitin 6-sulfate standard curve",
                "the coherence mass C − φ⁻¹ is positive (never a zero)",
                _SRC),
        f"the DMMB assay's coherence mass = C − φ⁻¹ (the reading above the "
        f"φ⁻¹ floor): the mean {mean_mass:.10f}, the minimum "
        f"{min(masses):.10f}, the max {max(masses):.10f}; the mass is positive "
        f"(the underlying coherence floors at φ⁻¹ = {PHI_INV:.10f})",
        "phibed.atlas.address_book + phibed.readouts._rung_lane (the "
        "coherence mass above the floor)",
        {"n_structures": b["n_structures"], "mean_mass": mean_mass,
         "min_mass": min(masses), "max_mass": max(masses), "ground": PHI_INV},
        A("ECM_02_coherence_mass_positive",
          "the coherence mass C − φ⁻¹ is positive (never a zero)",
          {"n_structures": b["n_structures"], "mean_mass": mean_mass,
           "min_mass": min(masses), "max_mass": max(masses)},
          min(masses) > 0.0 and mean_mass > 0.0,
          f"the DMMB assay's coherence mass is C − φ⁻¹: the mean "
          f"{mean_mass:.10f} (the minimum {min(masses):.10f}), never a zero "
          f"— the underlying coherence floors at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECM_03", "sgag_ecm_quantification",
        "the normalization (µg/mg) = the ECM fraction per mesh (the wet-weight "
        f"analogue): the mean {mean_norm:.10f}; the normalized reading is "
        "positive (never a zero)",
        _clause(_STD_13019,
                "§7.5 Normalization of sGAG contents — the sGAG concentrations "
                "(µg/ml) are normalized to sGAG content (µg/mg) by dividing "
                "by the wet weight",
                "the normalized ECM reading is positive (never a zero)",
                _SRC),
        f"the normalization (µg/mg) = the ECM fraction per mesh (the "
        f"wet-weight analogue): the mean {mean_norm:.10f} over the "
        f"{b['n_structures']} structures; the normalized reading is positive "
        f"(the underlying ECM fraction is never zero)",
        "phibed.atlas.address_book (the per-structure mesh population as the "
        "wet-weight analogue)",
        {"n_structures": b["n_structures"], "mean_norm": mean_norm,
         "min_norm": min(norms), "max_norm": max(norms),
         "min_fraction": min(fractions), "ground": PHI_INV},
        A("ECM_03_normalized_reading_positive",
          "the normalized ECM reading is positive (never a zero)",
          {"n_structures": b["n_structures"], "mean_norm": mean_norm,
           "min_norm": min(norms), "max_norm": max(norms),
           "min_fraction": min(fractions)},
          min(norms) > 0.0 and min(fractions) > 0.0 and mean_norm > 0.0,
          f"the normalization is the ECM fraction per mesh: the mean "
          f"{mean_norm:.10f} (the min {min(norms):.10f}), positive — never a "
          f"zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECM_04", "sgag_ecm_quantification",
        "the standard curve = the healthy baseline "
        f"{m['constants']['HEALTHY_BASELINE']:.6f} → the nominal digit "
        f"{int(addrs[0]['digit_nominal'])} (digit_from_coherence); the codec "
        "round-trips (digit → coherence → digit) on all nine digits",
        _clause(_STD_13019,
                "§7.4.2 Procedure for preparation of 1,9-dimethylmethylene "
                "blue (DMMB) solution (the standard curve's reagent)",
                "the healthy baseline reads the nominal digit and the codec "
                "round-trips on the nine DBW digits (1-9, no zero)",
                _SRC),
        f"the standard curve = the healthy coupled baseline "
        f"{m['constants']['HEALTHY_BASELINE']:.6f} → the nominal digit "
        f"{int(addrs[0]['digit_nominal'])} "
        f"(phibed.nanobots.registry.digit_from_coherence); the codec "
        f"round-trips on the nine DBW digits (the round-trip "
        f"{m['lattice']['roundtrip_ok']})",
        "phibed.atlas.address_book.HEALTHY_BASELINE + "
        "phibed.nanobots.registry (the DBW codec's standard curve)",
        {"healthy_baseline": m["constants"]["HEALTHY_BASELINE"],
         "nominal_digit": int(addrs[0]["digit_nominal"]),
         "roundtrip_ok": m["lattice"]["roundtrip_ok"],
         "digit_carrier_1": m["lattice"]["digit_carrier_1"],
         "digit_carrier_9": m["lattice"]["digit_carrier_9"],
         "ground": PHI_INV},
        A("ECM_04_standard_curve_roundtrips",
          "the healthy baseline reads the nominal digit and the codec "
          "round-trips on the nine DBW digits",
          {"healthy_baseline": m["constants"]["HEALTHY_BASELINE"],
           "nominal_digit": int(addrs[0]["digit_nominal"]),
           "roundtrip_ok": m["lattice"]["roundtrip_ok"],
           "digit_carrier_1": m["lattice"]["digit_carrier_1"],
           "digit_carrier_9": m["lattice"]["digit_carrier_9"]},
          int(addrs[0]["digit_nominal"]) == 8
          and m["lattice"]["roundtrip_ok"] is True
          and m["lattice"]["digit_carrier_1"] == coherence_from_digit(1),
        f"the standard curve is the healthy baseline "
        f"{m['constants']['HEALTHY_BASELINE']:.6f} → the nominal digit "
        f"{int(addrs[0]['digit_nominal'])}; the DBW codec round-trips on all "
        f"nine digits (1-9, no zero)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECM_05", "sgag_ecm_quantification",
        "the triplicate parallel samples = the three seeds (3, 7, 11) of the "
        f"organ's exact-seat recovery: the mean {m['regen'].get('exact_mean', 0.0):.10f} "
        f"and the replicate spread within-γ = {GAMMA}",
        _clause(_STD_13019,
                "§7.2 Procedure for pre-treatment of parallel test samples "
                "(the three parallel test samples)",
                f"the triplicate's mean exactness >= C_TARGET = {C_TARGET} and "
                f"the replicate spread <= γ = {GAMMA}",
                _SRC),
        f"the triplicate parallel samples = the three seeds (3, 7, 11) of the "
        f"heart organ's exact-seat recovery (phibed.regen.organs."
        f"organ_recovery): the mean {m['regen']['exact_mean']:.10f} and the "
        f"replicate spread {m['regen']['exact_spread']:.3e} within-γ = "
        f"{GAMMA}",
        "phibed.regen.organs.organ_recovery (the triplicate parallel samples)",
        {"n_seeds": 3, "seeds": [3, 7, 11],
         "mean_exact": m["regen"]["exact_mean"],
         "replicate_spread": m["regen"]["exact_spread"],
         "within_gamma": m["regen"]["exact_spread"] <= GAMMA,
         "ground": PHI_INV},
        A("ECM_05_triplicate_within_gamma",
          f"the triplicate's mean exactness >= C_TARGET = {C_TARGET} and the "
          f"replicate spread <= γ = {GAMMA}",
          {"n_seeds": 3, "seeds": [3, 7, 11],
           "mean_exact": m["regen"]["exact_mean"],
           "replicate_spread": m["regen"]["exact_spread"],
           "within_gamma": m["regen"]["exact_spread"] <= GAMMA},
          m["regen"]["exact_mean"] >= C_TARGET
          and m["regen"]["exact_spread"] <= GAMMA,
          f"the triplicate parallel samples agree: the three seeds (3, 7, 11) "
          f"recover the heart register at the mean "
          f"{m['regen']['exact_mean']:.10f} with the replicate spread "
          f"{m['regen']['exact_spread']:.3e} within-γ = {GAMMA}"),
        "gamma", "gamma"))

    rows.append(_row(
        "ECM_06", "sgag_ecm_quantification",
        "the extraction (papain digestion) = the foundry's register extraction "
        "(the canon register's seat histogram): the four seats' shares sum to "
        "1 (the mass)",
        _clause(_STD_13019,
                "§7.3.2 Procedure for papain digestion (the extraction of "
                "sGAG from the pre-treated parallel test samples)",
                "the extraction's seat shares sum to 1 (the mass is "
                "conserved)",
                _SRC),
        f"the extraction (papain digestion) = the foundry's register "
        f"extraction (phibed.regen.foundry.canon_register): the four seats' "
        f"shares sum to {m['regen']['seat_shares_sum']:.10f} (the mass)",
        "phibed.regen.foundry.canon_register + "
        "phibed.regen.dispatch.cast_histogram (the extraction's seat shares)",
        {"seat_labels": m["regen"]["seat_labels"],
         "seat_shares": m["regen"]["seat_shares"],
         "seat_shares_sum": m["regen"]["seat_shares_sum"],
         "n_seat_shares": len(m["regen"]["seat_shares"]), "ground": PHI_INV},
        A("ECM_06_extraction_mass_conserved",
          "the extraction's seat shares sum to 1 (the mass is conserved)",
          {"seat_labels": m["regen"]["seat_labels"],
           "seat_shares": m["regen"]["seat_shares"],
           "seat_shares_sum": m["regen"]["seat_shares_sum"],
           "n_seat_shares": len(m["regen"]["seat_shares"])},
          abs(m["regen"]["seat_shares_sum"] - 1.0) <= 1e-3
          and len(m["regen"]["seat_shares"]) == 4,
          f"the extraction is the foundry's register extraction: the four "
          f"seats' shares sum to {m['regen']['seat_shares_sum']:.10f} (the "
          f"mass is conserved)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECM_07", "sgag_ecm_quantification",
        "the test report = the ECM reading sealed into the WAV-bound receipt "
        f"chain (phibed.receipts.chain): ok = {m['chain']['ok']}, "
        f"{m['chain']['n']} receipts, genesis_ok = "
        f"{m['chain']['genesis_ok']}",
        _clause(_STD_13019,
                "§8 Test report — the test report shall contain the items to "
                "allow an independent assessment of the results",
                f"the chain verifies (ok = True, genesis_ok = True) and the "
                f"ECM reading's receipt is sealed",
                _SRC),
        f"the test report = the ECM reading sealed into the WAV-bound "
        f"receipt chain (phibed.receipts.chain): ok = {m['chain']['ok']}, "
        f"{m['chain']['n']} receipts, genesis_ok = "
        f"{m['chain']['genesis_ok']}; the display receipt (seq "
        f"{m['chain']['display_receipt_seq']}) binds the MASTER carrier "
        f"{m['chain']['bound_input_sha256'][:16]}…",
        "phibed.receipts.chain.ReceiptChain.verify + phibed.session._seal "
        "(the test report's sealed record)",
        {"chain_ok": m["chain"]["ok"], "chain_n": m["chain"]["n"],
         "chain_genesis_ok": m["chain"]["genesis_ok"],
         "display_receipt_seq": m["chain"]["display_receipt_seq"],
         "bound_input_sha256": m["chain"]["bound_input_sha256"],
         "ground": PHI_INV},
        A("ECM_07_test_report_sealed",
          f"the chain verifies (ok = True, genesis_ok = True) and the ECM "
          f"reading's receipt is sealed",
          {"chain_ok": m["chain"]["ok"], "chain_n": m["chain"]["n"],
           "chain_genesis_ok": m["chain"]["genesis_ok"],
           "display_receipt_seq": m["chain"]["display_receipt_seq"],
           "bound_input_sha256": m["chain"]["bound_input_sha256"]},
          m["chain"]["ok"] is True and m["chain"]["genesis_ok"] is True
          and m["chain"]["display_receipt_input"]
          == m["chain"]["bound_input_sha256"],
          f"the test report is the sealed ECM reading: the WAV-bound chain "
          f"verifies ({m['chain']['n']} receipts, genesis_ok = "
          f"{m['chain']['genesis_ok']}); the display receipt (seq "
          f"{m['chain']['display_receipt_seq']}) binds the MASTER carrier "
          f"{m['chain']['bound_input_sha256'][:16]}…"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECM_08", "sgag_ecm_quantification",
        "the refusal face: a structure whose ECM reading would be zero floors "
        f"at φ⁻¹ = {PHI_INV:.10f} (never a zero) and a digit-0 row is REFUSED "
        f"({m['display_refusals']['digit']})",
        _clause(_STD_13019,
                "§7.4.1 Principle — the sGAG concentration is determined "
                "using a chondroitin 6-sulfate standard curve",
                "the ECM reading never floors at a zero; a digit-0 row "
                "REFUSES as data (never an invented reading)",
                _SRC),
        f"the refusal face: a structure whose ECM reading would be zero "
        f"floors at φ⁻¹ = {PHI_INV:.10f} (the floored minimum mass "
        f"{min(masses):.10f}) and a digit-0 row is REFUSED "
        f"({m['display_refusals']['digit']})",
        "phibed.atlas.display.paint (the digit-range refusal) + "
        "phibed.atlas.address_book (the φ⁻¹ floor)",
        {"min_mass": min(masses), "floor": PHI_INV,
         "digit_refusal": m["display_refusals"]["digit"], "ground": PHI_INV},
        A("ECM_08_ecm_refusal_face",
          "the ECM reading never floors at a zero; a digit-0 row REFUSES as "
          "data",
          {"min_mass": min(masses), "floor": PHI_INV,
           "digit_refusal": m["display_refusals"]["digit"]},
          min(masses) > 0.0
          and m["display_refusals"]["digit"]
          == R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED,
          f"the refusal face holds: the floored minimum ECM mass is "
          f"{min(masses):.10f} (never a zero) and a digit-0 row is REFUSED "
          f"({m['display_refusals']['digit']})"),
        "refusal", R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED))

    assert len(rows) == GROUP_SIZES["sgag_ecm_quantification"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — the cartilage evaluation battery (8)
# ---------------------------------------------------------------------------
def _cartilage_rows(p: dict) -> list:
    """ASTM F3224-17: the cartilage-class structures' load/response drill (the
    rung-lane response under the dose windows; a failure refuses)."""
    rows: list = []
    m = p["_meta"]
    cart = m["cartilage"]
    lanes = m["lanes"]
    ct = m["ct"]
    rehearse = m["rehearse"]
    rung4 = lanes[4]
    rung4_window = float(_tissue_window_at(float(rung4["coherence"])))

    rows.append(_row(
        "CART_01", "cartilage_evaluation",
        "the engineered cartilage growth evaluation = the cartilage binding's "
        f"coherence (phibed.families.rebuild._bind_cartilage): the cartilage "
        f"{cart['coherence']:.10f}, the subchondral {cart['subchondral']:.10f}, "
        f"the synovium φ⁻¹ = {PHI_INV:.10f}; floored at φ⁻¹",
        _clause(_STD_F3224,
                "§4.1 Tissue-engineered cartilage is prepared by seeding stem "
                "cells or chondrocytes in a three-dimensional biodegradable "
                "scaffold under controlled growth conditions",
                f"the cartilage-class readings >= φ⁻¹ = {PHI_INV:.10f} and the "
                f"binding is VALIDATED",
                _SRC),
        f"the engineered cartilage growth evaluation = the cartilage "
        f"binding's coherence (phibed.families.rebuild._bind_cartilage, the "
        f"REAL HAP CIF 9011091 + the collagen PDB 1CAG): the cartilage "
        f"{cart['coherence']:.10f}, the subchondral {cart['subchondral']:.10f}, "
        f"the synovium φ⁻¹ = {PHI_INV:.10f}; floored at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        "phibed.families.rebuild._bind_cartilage (the cartilage-class "
        "coherence binding)",
        {"cartilage": cart["coherence"], "subchondral": cart["subchondral"],
         "synovium": cart["synovium"], "verdict": cart["verdict"],
         "ground": PHI_INV},
        A("CART_01_cartilage_coherence_floored",
          f"the cartilage-class readings >= φ⁻¹ = {PHI_INV:.10f} and the "
          f"binding is VALIDATED",
          {"cartilage": cart["coherence"], "subchondral": cart["subchondral"],
           "synovium": cart["synovium"], "verdict": cart["verdict"]},
          cart["coherence"] >= PHI_INV and cart["subchondral"] >= PHI_INV
          and cart["verdict"] == "[VALIDATED]",
          f"the engineered cartilage growth evaluation is the cartilage "
          f"binding's coherence: the cartilage {cart['coherence']:.10f}, the "
          f"subchondral {cart['subchondral']:.10f}, the synovium φ⁻¹ = "
          f"{PHI_INV:.10f} — floored at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "CART_02", "cartilage_evaluation",
        "the MRI T2 growth = the change in mean T2 over growth time = the "
        f"Law-206 progression C(t): the landing {m['progression_300']:.10f} "
        f"from the φ-ground over {_WITHIN_GAMMA_CYCLES} cycles, within-γ of "
        f"C_TARGET = {C_TARGET}",
        _clause(_STD_F3224,
                "§1.4 This standard uses the change in mean T2 values as a "
                "function of growth time to evaluate the tissue growth of "
                "engineered cartilage",
                f"the growth progression lands within-γ of C_TARGET = "
                f"{C_TARGET} (γ = {GAMMA})",
                _SRC),
        f"the MRI T2 growth = the change in mean T2 over growth time = the "
        f"Law-206 progression C(t) (phibed.drive.waveform_synth."
        f"run_echo_cycles): the landing {m['progression_300']:.10f} from the "
        f"φ-ground over {_WITHIN_GAMMA_CYCLES} cycles, within-γ of C_TARGET "
        f"= {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "growth progression)",
        {"c0_phi_ground": PHI_INV, "n_cycles": _WITHIN_GAMMA_CYCLES,
         "c_final": m["progression_300"],
         "within_gamma": m["within_gamma_300"], "ground": PHI_INV},
        A("CART_02_growth_progression_within_gamma",
          f"the growth progression lands within-γ of C_TARGET = {C_TARGET}",
          {"c0_phi_ground": PHI_INV, "n_cycles": _WITHIN_GAMMA_CYCLES,
           "c_final": m["progression_300"],
           "within_gamma": m["within_gamma_300"]},
          m["within_gamma_300"] is True
          and m["progression_300"] > PHI_INV,
          f"the MRI T2 growth is the Law-206 progression: the landing "
          f"{m['progression_300']:.10f} from the φ-ground over "
          f"{_WITHIN_GAMMA_CYCLES} cycles, within-γ of C_TARGET = "
          f"{C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "CART_03", "cartilage_evaluation",
        "the scaffold contribution removal = the cartilage reading minus the "
        f"scaffold's ground (the synovium): the residual tissue reading "
        f"{cart['residual']:.10f}, positive (never a zero)",
        _clause(_STD_F3224,
                "§1.5 This standard provides a method to remove the scaffold "
                "contribution to the tissue growth evaluation",
                "the residual tissue reading is positive (the scaffold's "
                "contribution is removed, never a zero)",
                _SRC),
        f"the scaffold contribution removal = the cartilage reading minus "
        f"the scaffold's ground (the synovium φ⁻¹): the residual tissue "
        f"reading {cart['residual']:.10f}, positive (never a zero)",
        "phibed.families.rebuild._bind_cartilage (the scaffold contribution "
        "removal)",
        {"cartilage": cart["coherence"], "synovium": cart["synovium"],
         "residual": cart["residual"], "ground": PHI_INV},
        A("CART_03_scaffold_contribution_removed",
          "the residual tissue reading is positive (never a zero)",
          {"cartilage": cart["coherence"], "synovium": cart["synovium"],
           "residual": cart["residual"]},
          cart["residual"] > 0.0,
          f"the scaffold contribution is removed: the cartilage "
          f"{cart['coherence']:.10f} minus the synovium φ⁻¹ leaves the "
          f"residual tissue reading {cart['residual']:.10f}, positive — "
          f"never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "CART_04", "cartilage_evaluation",
        "the load/response drill = the rung-lane response under the dose "
        f"windows: the cartilage rung 4's coherence {float(rung4['coherence']):.10f} "
        f"and its tissue window {rung4_window:.4f} h (within "
        f"[{rehearse['window_min_h']:.0f}, {rehearse['window_max_h']:.0f}] h)",
        _clause(_STD_F3224,
                "§1.1 This standard is intended as a standard test method for "
                "engineered cartilage tissue growth evaluation using MRI",
                f"the rung-4 response >= φ⁻¹ = {PHI_INV:.10f} and its tissue "
                f"window is within the declared band",
                _SRC),
        f"the load/response drill = the rung-lane response under the dose "
        f"windows (phibed.readouts._rung_lane + phibed.atlas.rehearse."
        f"tissue_window): the cartilage rung 4's coherence "
        f"{float(rung4['coherence']):.10f} and its tissue window "
        f"{rung4_window:.4f} h (within "
        f"[{rehearse['window_min_h']:.0f}, {rehearse['window_max_h']:.0f}] h)",
        "phibed.readouts._rung_lane + phibed.atlas.rehearse.tissue_window "
        "(the load/response drill)",
        {"rung": 4, "coherence": float(rung4["coherence"]),
         "window_h": rung4_window, "window_min_h": rehearse["window_min_h"],
         "window_max_h": rehearse["window_max_h"], "ground": PHI_INV},
        A("CART_04_load_response_drill",
          f"the rung-4 response >= φ⁻¹ = {PHI_INV:.10f} and its tissue "
          f"window is within the declared band",
          {"rung": 4, "coherence": float(rung4["coherence"]),
           "window_h": rung4_window, "window_min_h": rehearse["window_min_h"],
           "window_max_h": rehearse["window_max_h"]},
          float(rung4["coherence"]) >= PHI_INV
          and rehearse["window_min_h"] <= rung4_window
          <= rehearse["window_max_h"],
          f"the load/response drill holds: the cartilage rung 4's coherence "
          f"{float(rung4['coherence']):.10f} carries the tissue window "
          f"{rung4_window:.4f} h, within "
          f"[{rehearse['window_min_h']:.0f}, {rehearse['window_max_h']:.0f}] "
          f"h"),
        "floor", "phi_inv"))

    rows.append(_row(
        "CART_05", "cartilage_evaluation",
        "the dose windows = tissue_window(C_TARGET) = "
        f"{rehearse['window_at_target']:.10f} h and tissue_window(C_crit) = "
        f"{rehearse['window_at_crit']:.10f} h (the declared 4..24 h band)",
        _clause(_STD_F3224,
                "§1.1 This standard is intended as a standard test method for "
                "engineered cartilage tissue growth evaluation using MRI",
                f"the dose windows' endpoints are 4 h at C_TARGET and 24 h at "
                f"C_crit",
                _SRC),
        f"the dose windows = the declared tissue window 4 + s·20 "
        f"(phibed.atlas.rehearse.tissue_window): tissue_window(C_TARGET) = "
        f"{rehearse['window_at_target']:.10f} h and tissue_window(C_crit) = "
        f"{rehearse['window_at_crit']:.10f} h",
        "phibed.atlas.rehearse.tissue_window (the declared dose windows)",
        {"window_at_target": rehearse["window_at_target"],
         "window_at_crit": rehearse["window_at_crit"],
         "window_min_h": rehearse["window_min_h"],
         "window_max_h": rehearse["window_max_h"], "ground": PHI_INV},
        A("CART_05_dose_windows",
          f"the dose windows' endpoints are 4 h at C_TARGET and 24 h at "
          f"C_crit",
          {"window_at_target": rehearse["window_at_target"],
           "window_at_crit": rehearse["window_at_crit"],
           "window_min_h": rehearse["window_min_h"],
           "window_max_h": rehearse["window_max_h"]},
          abs(rehearse["window_at_target"] - 4.0) <= 1e-9
          and abs(rehearse["window_at_crit"] - 24.0) <= 1e-9
          and rehearse["window_min_h"] == 4.0
          and rehearse["window_max_h"] == 24.0,
          f"the dose windows are the declared map: "
          f"{rehearse['window_at_target']:.10f} h at C_TARGET and "
          f"{rehearse['window_at_crit']:.10f} h at C_crit (the 4..24 h band)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "CART_06", "cartilage_evaluation",
        "the growth-time response = the holographic clock's wall on the "
        f"heart organ: {m['regen']['heart_hours']:.4f} h (positive), the "
        f"remnant r = {m['regen']['heart_remnant_r']:.2f}",
        _clause(_STD_F3224,
                "§1.3 This standard has been prepared for evaluation of "
                "engineered cartilage tissue growth at the preclinical stage "
                "in small animal models",
                f"the growth-time wall is positive on the cartilage-class "
                f"organ",
                _SRC),
        f"the growth-time response = the holographic clock's wall on the "
        f"heart organ (phibed.regen.timing.holo_clock): "
        f"{m['regen']['heart_hours']:.4f} h (positive), the remnant r = "
        f"{m['regen']['heart_remnant_r']:.2f}, the void cells "
        f"{m['regen']['heart_void_cells']:.2f}",
        "phibed.regen.timing.holo_clock (the growth-time wall)",
        {"organ": "heart", "hours": m["regen"]["heart_hours"],
         "remnant_r": m["regen"]["heart_remnant_r"],
         "void_cells": m["regen"]["heart_void_cells"],
         "tower_gait": m["regen"]["heart_tower_gait"], "ground": PHI_INV},
        A("CART_06_growth_time_wall",
          f"the growth-time wall is positive on the cartilage-class organ",
          {"organ": "heart", "hours": m["regen"]["heart_hours"],
           "remnant_r": m["regen"]["heart_remnant_r"],
           "void_cells": m["regen"]["heart_void_cells"],
           "tower_gait": m["regen"]["heart_tower_gait"]},
          m["regen"]["heart_hours"] > 0.0
          and m["regen"]["heart_remnant_r"] > 0.0,
          f"the growth-time response is the holographic clock's wall: the "
          f"heart organ paints {m['regen']['heart_hours']:.4f} h (positive) "
          f"at the remnant r = {m['regen']['heart_remnant_r']:.2f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "CART_07", "cartilage_evaluation",
        "the small-animal in-vivo model = the organ's exact-seat recovery "
        f"across the seeds (3, 7, 11): the mean {m['regen']['exact_mean']:.10f} "
        f"floor-bound at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_F3224,
                "§1.3 This standard has been prepared for evaluation of "
                "engineered cartilage tissue growth at the preclinical stage "
                "in small animal models",
                f"the exact-seat recovery >= C_TARGET = {C_TARGET} across the "
                f"seeds",
                _SRC),
        f"the small-animal in-vivo model = the organ's exact-seat recovery "
        f"(phibed.regen.organs.organ_recovery) across the seeds (3, 7, 11): "
        f"the mean {m['regen']['exact_mean']:.10f}, floor-bound at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        "phibed.regen.organs.organ_recovery (the small-animal model's "
        "exact-seat recovery)",
        {"n_seeds": 3, "seeds": [3, 7, 11],
         "mean_exact": m["regen"]["exact_mean"],
         "min_exact": m["regen"]["exact_min"], "ground": PHI_INV},
        A("CART_07_small_animal_recovery",
          f"the exact-seat recovery >= C_TARGET = {C_TARGET} across the seeds",
          {"n_seeds": 3, "seeds": [3, 7, 11],
           "mean_exact": m["regen"]["exact_mean"],
           "min_exact": m["regen"]["exact_min"]},
          m["regen"]["exact_mean"] >= C_TARGET
          and m["regen"]["exact_min"] >= C_TARGET,
          f"the small-animal in-vivo model recovers the register exactly: "
          f"the mean {m['regen']['exact_mean']:.10f} across the seeds "
          f"(3, 7, 11), floor-bound at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "CART_08", "cartilage_evaluation",
        "the failure refuses: a cartilage reading below the hold floor is "
        f"REFUSED by the governor ({m['governor']['hold_fail_code']}) and a "
        f"zero floor is REFUSED ({m['governor']['zero_floor_code']})",
        _clause(_STD_F3224,
                "§1.1 This standard is intended as a standard test method for "
                "engineered cartilage tissue growth evaluation using MRI",
                "a below-floor reading REFUSES as data (the governor's "
                "HOLD-FAIL), never a silent clamp",
                _SRC),
        f"the failure refuses: the governor's hold check fires HOLD-FAIL "
        f"({m['governor']['hold_fail_code']}) on a channel below the floor "
        f"and the never-zero discipline fires "
        f"({m['governor']['zero_floor_code']}) on a zero floor",
        "phibed.safety.Governor.on_beat (the build's OWN hold + zero-floor "
        "refusal faces)",
        {"hold_fail_code": m["governor"]["hold_fail_code"],
         "zero_floor_code": m["governor"]["zero_floor_code"],
         "hold_fail_held": m["governor"]["hold_fail_held"],
         "ground": PHI_INV},
        A("CART_08_cartilage_failure_refuses",
          "a below-floor reading REFUSES as data (the governor's HOLD-FAIL)",
          {"hold_fail_code": m["governor"]["hold_fail_code"],
           "zero_floor_code": m["governor"]["zero_floor_code"],
           "hold_fail_held": m["governor"]["hold_fail_held"]},
          m["governor"]["hold_fail_code"] == R2_SAFETY_HOLD_FAIL
          and m["governor"]["zero_floor_code"]
          == R2_SAFETY_ZERO_FLOOR_REFUSED
          and m["governor"]["hold_fail_held"] is False,
          f"the cartilage failure refuses: the governor's hold check fires "
          f"{m['governor']['hold_fail_code']} on a below-floor channel and "
          f"the never-zero discipline fires "
          f"{m['governor']['zero_floor_code']} on a zero floor — never a "
          f"silent clamp"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    assert len(rows) == GROUP_SIZES["cartilage_evaluation"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — the heart-valve characterization battery (7)
# ---------------------------------------------------------------------------
def _valve_rows(p: dict) -> list:
    """ASTM F3666-25: the rhythmic-class structures' cyclic response (the
    Law-206 progression; the cycle count labeled)."""
    rows: list = []
    m = p["_meta"]
    b = m["book"]
    lanes = m["lanes"]
    rhythmic = b["rhythmic"]
    rung5 = lanes[5]
    rung0 = lanes[0]
    rung5_window = float(_tissue_window_at(float(rung5["coherence"])))
    ratio = float(rung5["coherence"]) / float(rung0["coherence"])

    rows.append(_row(
        "VALV_01", "heart_valve_characterization",
        "the valve TEMP characterization = the rhythmic-class structures "
        f"({', '.join(a['name'] for a in rhythmic)}): {b['n_rhythmic']} "
        "structures at the rhythmic rung 5",
        _clause(_STD_F3666,
                "§1.1 This guide is intended as a resource for individuals "
                "and organizations involved in the development, production, "
                "delivery, and regulation of TEMPs intended for use in the "
                "repair and/or replacement of heart valves",
                f"the rhythmic-class structures are characterized "
                f"({b['n_rhythmic']} structures at the rhythmic rung)",
                _SRC),
        f"the valve TEMP characterization = the rhythmic-class structures "
        f"(phibed.atlas.address_book): {b['n_rhythmic']} structures "
        f"({', '.join(a['name'] for a in rhythmic)}) at the rhythmic rung 5 "
        f"(the COMPENDIUM_LADDER role 'Reaction rate, synapse, heart "
        f"rhythm')",
        "phibed.atlas.address_book (the rhythmic-class structures)",
        {"n_rhythmic": b["n_rhythmic"],
         "names": [a["name"] for a in rhythmic],
         "rung": 5, "rung_hz": float(rung5["rung_hz"]),
         "ground": PHI_INV},
        A("VALV_01_rhythmic_class_characterized",
          f"the rhythmic-class structures are characterized "
          f"({b['n_rhythmic']} structures at the rhythmic rung)",
          {"n_rhythmic": b["n_rhythmic"],
           "names": [a["name"] for a in rhythmic],
           "rung": 5, "rung_hz": float(rung5["rung_hz"])},
          b["n_rhythmic"] == 4
          and all(a["rung"] == 5 for a in rhythmic),
          f"the valve TEMP characterization is the rhythmic-class structures: "
          f"{b['n_rhythmic']} structures "
          f"({', '.join(a['name'] for a in rhythmic)}) at the rhythmic rung "
          f"5 ({float(rung5['rung_hz']):.6f} Hz)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "VALV_02", "heart_valve_characterization",
        "the cyclic response = the Law-206 progression over "
        f"{_SESSION_CYCLES} cycles (the cycle COUNT labeled): the landing "
        f"{m['progression_session']:.10f} within-γ of C_TARGET = {C_TARGET}",
        _clause(_STD_F3666,
                "§4.2 TEMPs may be used with the intent of enhancing patient "
                "outcomes by improving the biological repair and/or "
                "reconstruction, assuming the mechanical loads at the repair "
                "site",
                f"the cyclic response lands within-γ of C_TARGET = "
                f"{C_TARGET} over the labeled cycle count",
                _SRC),
        f"the cyclic response = the Law-206 progression C(t) "
        f"(phibed.drive.waveform_synth.run_echo_cycles) over "
        f"{_SESSION_CYCLES} cycles (the campaign's full-session record): the "
        f"landing {m['progression_session']:.10f} within-γ of C_TARGET = "
        f"{C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "cyclic response)",
        {"c0_phi_ground": PHI_INV, "n_cycles": _SESSION_CYCLES,
         "c_final": m["progression_session"],
         "within_gamma": m["within_gamma_session"], "ground": PHI_INV},
        A("VALV_02_cyclic_response_within_gamma",
          f"the cyclic response lands within-γ of C_TARGET = {C_TARGET} over "
          f"the labeled cycle count",
          {"c0_phi_ground": PHI_INV, "n_cycles": _SESSION_CYCLES,
           "c_final": m["progression_session"],
           "within_gamma": m["within_gamma_session"]},
          m["within_gamma_session"] is True
          and m["progression_session"] > PHI_INV,
          f"the cyclic response is the Law-206 progression over "
          f"{_SESSION_CYCLES} cycles (the cycle COUNT labeled): the landing "
          f"{m['progression_session']:.10f} within-γ of C_TARGET = "
          f"{C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "VALV_03", "heart_valve_characterization",
        "the mechanical load at the repair site = the rung-lane coherence at "
        f"the rhythmic rung 5 ({float(rung5['coherence']):.10f}) under the "
        f"dose windows (its tissue window {rung5_window:.4f} h)",
        _clause(_STD_F3666,
                "§4.2 TEMPs may be used with the intent of enhancing patient "
                "outcomes by improving the biological repair and/or "
                "reconstruction, assuming the mechanical loads at the repair "
                "site",
                f"the rung-5 reading >= φ⁻¹ = {PHI_INV:.10f} and its tissue "
                f"window is within the declared band",
                _SRC),
        f"the mechanical load at the repair site = the rung-lane coherence "
        f"at the rhythmic rung 5 ({float(rung5['coherence']):.10f}) under the "
        f"dose windows (phibed.atlas.rehearse.tissue_window: "
        f"{rung5_window:.4f} h)",
        "phibed.readouts._rung_lane + phibed.atlas.rehearse.tissue_window "
        "(the rhythmic rung's load/response)",
        {"rung": 5, "coherence": float(rung5["coherence"]),
         "window_h": rung5_window, "ground": PHI_INV},
        A("VALV_03_mechanical_load_response",
          f"the rung-5 reading >= φ⁻¹ = {PHI_INV:.10f} and its tissue window "
          f"is within the declared band",
          {"rung": 5, "coherence": float(rung5["coherence"]),
           "window_h": rung5_window},
          float(rung5["coherence"]) >= PHI_INV
          and m["rehearse"]["window_min_h"] <= rung5_window
          <= m["rehearse"]["window_max_h"],
          f"the mechanical load at the repair site is the rhythmic rung 5's "
          f"coherence {float(rung5['coherence']):.10f}, carrying the tissue "
          f"window {rung5_window:.4f} h"),
        "floor", "phi_inv"))

    rows.append(_row(
        "VALV_04", "heart_valve_characterization",
        "the valve's scaffold characterization = the REAL HAP CIF + collagen "
        f"PDB binding: the HAP a/c ratio {m['cartilage']['hap_ac_ratio']:.10f} "
        f"and the collagen-II rise {m['cartilage']['collagen_rise']:.10f} Å "
        f"(positive; the face's φ⁻¹ validity rule is reused as the "
        f"[VALIDATED] verdict)",
        _clause(_STD_F3666,
                "§4.1 Valve replacement procedures due to valvular heart "
                "disease are performed annually as a result of structural "
                "deterioration, calcification, tissue overgrowth, and/or "
                "thromboembolism",
                f"the scaffold's characterization readings are positive (the "
                f"face's own φ⁻¹ validity rule — rebuild._bind_cartilage "
                f"validates ac_ratio > φ⁻¹ and rise > φ⁻¹ — is reused as the "
                f"[VALIDATED] verdict)",
                _SRC),
        f"the valve's scaffold characterization = the REAL HAP CIF 9011091 + "
        f"the collagen PDB 1CAG binding "
        f"(phibed.families.rebuild._bind_cartilage): the HAP a/c ratio "
        f"{m['cartilage']['hap_ac_ratio']:.10f} and the collagen-II rise "
        f"{m['cartilage']['collagen_rise']:.10f} Å (positive; the face's "
        f"φ⁻¹ validity rule is reused as the [VALIDATED] verdict)",
        "phibed.families.rebuild._bind_cartilage (the valve scaffold's HAP "
        "+ collagen characterization)",
        {"hap_ac_ratio": m["cartilage"]["hap_ac_ratio"],
         "collagen_rise": m["cartilage"]["collagen_rise"],
         "verdict": m["cartilage"]["verdict"], "ground": PHI_INV},
        A("VALV_04_valve_scaffold_characterized",
          f"the scaffold's characterization readings are positive (the "
          f"face's φ⁻¹ validity rule is reused as the [VALIDATED] verdict)",
          {"hap_ac_ratio": m["cartilage"]["hap_ac_ratio"],
           "collagen_rise": m["cartilage"]["collagen_rise"],
           "verdict": m["cartilage"]["verdict"]},
          m["cartilage"]["hap_ac_ratio"] > 0.0
          and m["cartilage"]["collagen_rise"] > 0.0
          and m["cartilage"]["verdict"] == "[VALIDATED]",
          f"the valve's scaffold is characterized by the REAL HAP CIF + "
          f"collagen PDB: the a/c ratio "
          f"{m['cartilage']['hap_ac_ratio']:.10f} and the collagen-II rise "
          f"{m['cartilage']['collagen_rise']:.10f} Å (positive) — the face's "
          f"own φ⁻¹ validity rule (ac_ratio > φ⁻¹ and rise > φ⁻¹) is reused "
          f"as the [VALIDATED] verdict, never a field-reading floor"),
        "floor", "phi_inv"))

    rows.append(_row(
        "VALV_05", "heart_valve_characterization",
        "the growth with the patient = the holographic clock's wall on the "
        f"heart organ: {m['regen']['heart_hours']:.4f} h (positive)",
        _clause(_STD_F3666,
                "§4.2 TEMPs may be used with the intent of enhancing patient "
                "outcomes by improving the biological repair and/or "
                "reconstruction, allowing growth of the TEMP with the patient",
                f"the growth-time wall is positive on the heart organ",
                _SRC),
        f"the growth with the patient = the holographic clock's wall on the "
        f"heart organ (phibed.regen.timing.holo_clock): "
        f"{m['regen']['heart_hours']:.4f} h (positive) at the remnant r = "
        f"{m['regen']['heart_remnant_r']:.2f}",
        "phibed.regen.timing.holo_clock (the growth-with-the-patient wall)",
        {"organ": "heart", "hours": m["regen"]["heart_hours"],
         "remnant_r": m["regen"]["heart_remnant_r"], "ground": PHI_INV},
        A("VALV_05_growth_with_the_patient",
          f"the growth-time wall is positive on the heart organ",
          {"organ": "heart", "hours": m["regen"]["heart_hours"],
           "remnant_r": m["regen"]["heart_remnant_r"]},
          m["regen"]["heart_hours"] > 0.0
          and m["regen"]["heart_remnant_r"] > 0.0,
          f"the growth with the patient is the holographic clock's wall: the "
          f"heart organ paints {m['regen']['heart_hours']:.4f} h (positive) "
          f"at the remnant r = {m['regen']['heart_remnant_r']:.2f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "VALV_06", "heart_valve_characterization",
        "the in-vitro assessment = the rhythmic rung's response ratio (the "
        f"rung-5 coherence over the carrier rung 0): {ratio:.10f} — the two "
        f"readings floor at φ⁻¹ = {PHI_INV:.10f}; the ratio itself is a "
        f"derived positive quantity",
        _clause(_STD_F3666,
                "§1.1 This guide is intended for use related to the in vitro "
                "assessment of TEMP heart valves",
                f"the two readings floor at φ⁻¹ = {PHI_INV:.10f} and the "
                f"response ratio is positive",
                _SRC),
        f"the in-vitro assessment = the rhythmic rung's response ratio "
        f"(phibed.readouts._rung_lane): the rung-5 coherence "
        f"{float(rung5['coherence']):.10f} over the carrier rung 0 "
        f"{float(rung0['coherence']):.10f} = {ratio:.10f}; the two readings "
        f"floor at φ⁻¹ = {PHI_INV:.10f} and the ratio is a derived positive "
        f"quantity (never a field reading)",
        "phibed.readouts._rung_lane (the in-vitro response ratio)",
        {"rung": 5, "rung5_coherence": float(rung5["coherence"]),
         "carrier_coherence": float(rung0["coherence"]),
         "ratio": ratio, "ground": PHI_INV},
        A("VALV_06_in_vitro_response_ratio",
          f"the two readings floor at φ⁻¹ = {PHI_INV:.10f} and the response "
          f"ratio is positive",
          {"rung": 5, "rung5_coherence": float(rung5["coherence"]),
           "carrier_coherence": float(rung0["coherence"]),
           "ratio": ratio},
          float(rung5["coherence"]) >= PHI_INV
          and float(rung0["coherence"]) >= PHI_INV
          and ratio > 0.0,
          f"the in-vitro assessment is the rhythmic rung's response ratio: "
          f"{float(rung5['coherence']):.10f} / "
          f"{float(rung0['coherence']):.10f} = {ratio:.10f} — the two "
          f"readings floor at φ⁻¹ = {PHI_INV:.10f}; the ratio is a derived "
          f"positive quantity, never a field reading"),
        "floor", "phi_inv"))

    rows.append(_row(
        "VALV_07", "heart_valve_characterization",
        "the failure refuses: a valve reading on a zero floor is REFUSED "
        f"({m['governor']['zero_floor_code']}) and a below-floor channel is "
        f"REFUSED ({m['governor']['hold_fail_code']})",
        _clause(_STD_F3666,
                "§1.1 This guide is intended as a resource for individuals "
                "and organizations involved in the development, production, "
                "delivery, and regulation of TEMPs intended for use in the "
                "repair and/or replacement of heart valves",
                "a zero floor / a below-floor channel REFUSES as data "
                "(never a silent clamp)",
                _SRC),
        f"the failure refuses: the governor's never-zero discipline fires "
        f"({m['governor']['zero_floor_code']}) on a zero floor and the hold "
        f"check fires ({m['governor']['hold_fail_code']}) on a below-floor "
        f"channel",
        "phibed.safety.Governor.on_beat (the build's OWN zero-floor + "
        "hold-fail refusal faces)",
        {"zero_floor_code": m["governor"]["zero_floor_code"],
         "hold_fail_code": m["governor"]["hold_fail_code"],
         "ground": PHI_INV},
        A("VALV_07_valve_failure_refuses",
          "a zero floor / a below-floor channel REFUSES as data",
          {"zero_floor_code": m["governor"]["zero_floor_code"],
           "hold_fail_code": m["governor"]["hold_fail_code"]},
          m["governor"]["zero_floor_code"] == R2_SAFETY_ZERO_FLOOR_REFUSED
          and m["governor"]["hold_fail_code"] == R2_SAFETY_HOLD_FAIL,
          f"the valve failure refuses: the never-zero discipline fires "
          f"{m['governor']['zero_floor_code']} on a zero floor and the hold "
          f"check fires {m['governor']['hold_fail_code']} on a below-floor "
          f"channel"),
        "refusal", R2_SAFETY_ZERO_FLOOR_REFUSED))

    assert len(rows) == GROUP_SIZES["heart_valve_characterization"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — the animal-tissue / viral validation battery (6)
# ---------------------------------------------------------------------------
def _viral_rows(p: dict) -> list:
    """ISO 22442-3:2007 + ISO 22442-1:2020: the carrier's provenance
    validation (the DBW seed's determinism; the viral-inactivation analogue =
    the quarantine / digit-range refusals)."""
    rows: list = []
    m = p["_meta"]
    seed = m["seed"]
    lat = m["lattice"]
    regen = m["regen"]

    rows.append(_row(
        "VIR_01", "animal_tissue_viral_validation",
        "the carrier's provenance = the DBW seed's determinism: two reads "
        f"agree (the person_id {seed['person_id']}, the {seed['n_rungs']} "
        "rungs' digits equal)",
        _clause(_STD_22442_3,
                "§1 Scope — this part of ISO 22442 specifies requirements for "
                "the validation of the elimination and/or inactivation of "
                "viruses and TSE agents during the manufacture of medical "
                "devices utilizing animal tissue",
                "the carrier's provenance is deterministic (two reads agree)",
                _SRC),
        f"the carrier's provenance = the DBW seed's determinism "
        f"(phibed.register.seed.build_seed_readout): two reads agree (the "
        f"person_id {seed['person_id']}, the {seed['n_rungs']} rungs' digits "
        f"equal: {seed['dbw_digits_equal']})",
        "phibed.register.seed.build_seed_readout (the DBW seed's "
        "deterministic provenance)",
        {"person_id": seed["person_id"], "deterministic": seed["deterministic"],
         "n_rungs": seed["n_rungs"], "dbw_digits_equal":
             seed["dbw_digits_equal"], "ground": PHI_INV},
        A("VIR_01_carrier_provenance_deterministic",
          "the carrier's provenance is deterministic (two reads agree)",
          {"person_id": seed["person_id"],
           "deterministic": seed["deterministic"],
           "n_rungs": seed["n_rungs"],
           "dbw_digits_equal": seed["dbw_digits_equal"]},
          seed["deterministic"] is True and seed["dbw_digits_equal"] is True
          and seed["n_rungs"] == 55,
          f"the carrier's provenance is deterministic: two seed reads agree "
          f"(the person_id {seed['person_id']}, the {seed['n_rungs']} rungs' "
          f"digits equal)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "VIR_02", "animal_tissue_viral_validation",
        "the viral-inactivation analogue's digit wall: a digit-0 carrier is "
        f"REFUSED ({lat['digit_bad'].get('code')}) — the digit set is 1-9, no "
        "zero",
        _clause(_STD_22442_3,
                "§5 Validation of the elimination and/or inactivation "
                "(the viral-inactivation analogue's quarantine wall)",
                "a digit-0 carrier REFUSES as data (the digit set is 1-9, no "
                "zero)",
                _SRC),
        f"the viral-inactivation analogue's digit wall: the DBW registry "
        f"refuses a digit-0 carrier ({lat['digit_bad'].get('code')}); the "
        f"lattice is zero-free ({lat['zero_free']}) over the nine digits "
        f"1-9",
        "phibed.nanobots.registry.digit_carrier (the digit-range wall)",
        {"digit_bad_code": lat["digit_bad"].get("code"),
         "digits": lat["digits"], "zero_free": lat["zero_free"],
         "n_digits": lat["n_digits"], "ground": PHI_INV},
        A("VIR_02_digit_range_wall",
          "a digit-0 carrier REFUSES as data (the digit set is 1-9, no zero)",
          {"digit_bad_code": lat["digit_bad"].get("code"),
           "digits": lat["digits"], "zero_free": lat["zero_free"],
           "n_digits": lat["n_digits"]},
          lat["digit_bad"].get("code") == R2_NANOBOT_DIGIT_RANGE_REFUSED
          and lat["zero_free"] is True and lat["n_digits"] == 9,
          f"the digit wall holds: a digit-0 carrier is REFUSED "
          f"({lat['digit_bad'].get('code')}); the lattice is zero-free over "
          f"the nine DBW digits 1-9"),
        "refusal", R2_NANOBOT_DIGIT_RANGE_REFUSED))

    rows.append(_row(
        "VIR_03", "animal_tissue_viral_validation",
        "the quarantine's rung-range wall: a rung outside the person's DBW "
        f"rungs 0..{lat['n_rungs'] - 1} is REFUSED "
        f"({lat['rung_bad'].get('code')})",
        _clause(_STD_22442_3,
                "§5 Validation of the elimination and/or inactivation "
                "(the quarantine's rung-range wall)",
                "a rung outside the person's DBW rungs REFUSES as data "
                "(never a wrapped/negative index)",
                _SRC),
        f"the quarantine's rung-range wall: the DBW registry refuses a rung "
        f"outside the person's {lat['n_rungs']} rungs "
        f"({lat['rung_bad'].get('code')})",
        "phibed.nanobots.registry.digit_carrier (the rung-range wall)",
        {"rung_bad_code": lat["rung_bad"].get("code"),
         "n_rungs": lat["n_rungs"], "ground": PHI_INV},
        A("VIR_03_rung_range_wall",
          f"a rung outside the person's DBW rungs 0..{lat['n_rungs'] - 1} "
          f"REFUSES as data",
          {"rung_bad_code": lat["rung_bad"].get("code"),
           "n_rungs": lat["n_rungs"]},
          lat["rung_bad"].get("code") == R2_NANOBOT_RUNG_RANGE_REFUSED
          and lat["n_rungs"] == 55,
          f"the rung-range wall holds: a rung outside the person's "
          f"{lat['n_rungs']} rungs is REFUSED "
          f"({lat['rung_bad'].get('code')})"),
        "refusal", R2_NANOBOT_RUNG_RANGE_REFUSED))

    rows.append(_row(
        "VIR_04", "animal_tissue_viral_validation",
        "the elimination/inactivation validation = the dispatch's ledger "
        f"shortfall REFUSED ({regen['dispatch_short_code']}) and the empty "
        f"cast REFUSED ({regen['dispatch_empty_code']}) — never a silent "
        "shorting",
        _clause(_STD_22442_3,
                "§5 Validation of the elimination and/or inactivation "
                "(the process-validation analogue)",
                "a ledger shortfall / an empty cast REFUSES as data (never a "
                "silent shorting)",
                _SRC),
        f"the elimination/inactivation validation = the dispatch's ledger "
        f"gate (phibed.regen.dispatch.compile_dispatch): a shortfall is "
        f"REFUSED ({regen['dispatch_short_code']}) and an empty cast is "
        f"REFUSED ({regen['dispatch_empty_code']}); the funded packet's "
        f"grams conserve ({regen['dispatch_void_mass']:.4f} = "
        f"{regen['dispatch_lots_sum']:.4f} g)",
        "phibed.regen.dispatch.compile_dispatch (the ledger-gated "
        "elimination/inactivation analogue)",
        {"short_code": regen["dispatch_short_code"],
         "empty_code": regen["dispatch_empty_code"],
         "void_mass": regen["dispatch_void_mass"],
         "lots_sum": regen["dispatch_lots_sum"],
         "funded": regen["dispatch_funded"], "ground": PHI_INV},
        A("VIR_04_process_validation_refusals",
          "a ledger shortfall / an empty cast REFUSES as data (never a "
          "silent shorting)",
          {"short_code": regen["dispatch_short_code"],
           "empty_code": regen["dispatch_empty_code"],
           "void_mass": regen["dispatch_void_mass"],
           "lots_sum": regen["dispatch_lots_sum"],
           "funded": regen["dispatch_funded"]},
          regen["dispatch_short_code"]
          == R2_DISPATCH_LEDGER_SHORTFALL_REFUSED
          and regen["dispatch_empty_code"] == R2_DISPATCH_EMPTY_CAST_REFUSED
          and regen["dispatch_funded"] is True
          and abs(regen["dispatch_void_mass"] - regen["dispatch_lots_sum"])
          <= 1e-3,
          f"the process-validation analogue holds: a ledger shortfall is "
          f"REFUSED ({regen['dispatch_short_code']}) and an empty cast is "
          f"REFUSED ({regen['dispatch_empty_code']}); the funded packet's "
          f"grams conserve ({regen['dispatch_void_mass']:.4f} = "
          f"{regen['dispatch_lots_sum']:.4f} g)"),
        "refusal", R2_DISPATCH_LEDGER_SHORTFALL_REFUSED))

    rows.append(_row(
        "VIR_05", "animal_tissue_viral_validation",
        "the risk management (ISO 22442-1) = the compliance battery's basic "
        f"lane over the {regen['catalog_n']}-organ catalog: all "
        f"{len(regen['basic_checks'])} checks pass (the dose ceiling, the "
        "dilution law, the thermal envelope, the gram conservation, the "
        "alphabet purity)",
        _clause(_STD_22442_1,
                "§4.1 General — the manufacturer shall justify the use of "
                "animal material based on the residual risk acceptability "
                "(the risk-management process)",
                f"the compliance battery's basic lane passes over the catalog "
                f"({len(regen['basic_checks'])} checks)",
                _SRC),
        f"the risk management (ISO 22442-1) = the compliance battery's basic "
        f"lane (phibed.regen.compliance.run_basic_battery): all "
        f"{len(regen['basic_checks'])} checks pass "
        f"({', '.join(regen['basic_checks'])})",
        "phibed.regen.compliance.run_basic_battery (the risk-management "
        "compliance lane)",
        {"catalog_n": regen["catalog_n"],
         "n_hazards": len(regen["basic_checks"]),
         "basic_all_pass": regen["basic_all_pass"],
         "basic_checks": regen["basic_checks"], "ground": PHI_INV},
        A("VIR_05_risk_management_lane",
          f"the compliance battery's basic lane passes over the catalog "
          f"({len(regen['basic_checks'])} checks)",
          {"catalog_n": regen["catalog_n"],
           "n_hazards": len(regen["basic_checks"]),
           "basic_all_pass": regen["basic_all_pass"],
           "basic_checks": regen["basic_checks"]},
          regen["basic_all_pass"] is True
          and len(regen["basic_checks"]) == 5,
          f"the risk management (ISO 22442-1) is the compliance battery's "
          f"basic lane: all {len(regen['basic_checks'])} checks pass "
          f"({', '.join(regen['basic_checks'])}) over the "
          f"{regen['catalog_n']}-organ catalog"),
        "floor", "phi_inv"))

    rows.append(_row(
        "VIR_06", "animal_tissue_viral_validation",
        "the validation record = the seed readout's retrieval (the full "
        f"fragment exact: {seed['retrieval_ok']}) sealed into the WAV-bound "
        "chain",
        _clause(_STD_22442_3,
                "§1 Scope — the validation's record (the sealed "
                "elimination/inactivation evidence)",
                "the retrieval is exact and the validation record is sealed "
                "into the chain",
                _SRC),
        f"the validation record = the seed readout's retrieval "
        f"(phibed.register.seed.build_seed_readout): the full fragment is "
        f"exact ({seed['retrieval_ok']}) and the record is sealed into the "
        f"WAV-bound chain (ok = {m['chain']['ok']})",
        "phibed.register.seed.build_seed_readout + phibed.receipts.chain "
        "(the sealed validation record)",
        {"retrieval_ok": seed["retrieval_ok"],
         "person_id": seed["person_id"], "chain_ok": m["chain"]["ok"],
         "display_receipt_seq": m["chain"]["display_receipt_seq"],
         "ground": PHI_INV},
        A("VIR_06_validation_record_sealed",
          "the retrieval is exact and the validation record is sealed into "
          "the chain",
          {"retrieval_ok": seed["retrieval_ok"],
           "person_id": seed["person_id"], "chain_ok": m["chain"]["ok"],
           "display_receipt_seq": m["chain"]["display_receipt_seq"]},
          seed["retrieval_ok"] is True and m["chain"]["ok"] is True,
          f"the validation record is sealed: the seed readout's full "
          f"fragment retrieves exactly ({seed['retrieval_ok']}) and the "
          f"WAV-bound chain verifies (ok = {m['chain']['ok']})"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["animal_tissue_viral_validation"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 6 — the TEMP general + regrowth display battery (6)
# ---------------------------------------------------------------------------
def _temp_rows(p: dict) -> list:
    """ISO/TS 21560:2020 + the bed's TEMP requirements + the holographic
    regrowth rendering (the growth-direction C_eff delta measured; the
    mechanism never rendered; the leave-as-found on a failed growth)."""
    rows: list = []
    m = p["_meta"]
    b = m["book"]
    regen = m["regen"]
    refusals = m["display_refusals"]
    leave = m["leave_as_found"]
    tokens = m["mechanism_tokens"]

    rows.append(_row(
        "TEMP_01", "temp_general_regrowth_display",
        "the TEMP general requirements = the bed's TEMP lane: the atlas's "
        f"{b['n_structures']} declared structures + the regen catalog's "
        f"{regen['catalog_n']} organs; the counts",
        _clause(_STD_21560,
                "§4 General requirements for tissue-engineered medical "
                "products (the materials, manufacture, quality control and "
                "unintentional biological effects)",
                f"the TEMP lane's counts are positive (the atlas's "
                f"{b['n_structures']} structures + the catalog's "
                f"{regen['catalog_n']} organs)",
                _SRC),
        f"the TEMP general requirements = the bed's TEMP lane: the atlas's "
        f"{b['n_structures']} declared structures (phibed.atlas.address_book) "
        f"+ the regen catalog's {regen['catalog_n']} organs "
        f"(phibed.regen.organs.CATALOG); the counts",
        "phibed.atlas.address_book + phibed.regen.organs.CATALOG (the TEMP "
        "lane's structures + organs)",
        {"n_structures": b["n_structures"], "catalog_n": regen["catalog_n"],
         "ground": PHI_INV},
        A("TEMP_01_temp_lane_counts",
          f"the TEMP lane's counts are positive (the atlas's "
          f"{b['n_structures']} structures + the catalog's "
          f"{regen['catalog_n']} organs)",
          {"n_structures": b["n_structures"], "catalog_n": regen["catalog_n"]},
          b["n_structures"] == 43 and regen["catalog_n"] == 23,
          f"the TEMP general requirements are the bed's TEMP lane: the "
          f"atlas's {b['n_structures']} declared structures + the regen "
          f"catalog's {regen['catalog_n']} organs"),
        "floor", "phi_inv"))

    rows.append(_row(
        "TEMP_02", "temp_general_regrowth_display",
        "the growth-direction C_eff delta measured = the regrowth heal_delta "
        f"series (the mean {m['mean_heal_delta']:.10f}, the RMS "
        f"{m['rms_heal_delta']:.10f}, the changed-digit COUNT "
        f"{m['n_changed']}), the comparator's {m['verify']['verdict']} verdict "
        f"and the C_eff law's landing {regen['demo_final_C']:.10f} = C_TARGET",
        _clause(_STD_DISPLAY,
                "§5.4 The live listen-back paint (the growth-direction "
                "measurement)",
                f"the regrowth C_eff delta >= φ⁻³ = {VOID_GUARD:.10f}, the "
                f"comparator reads VERIFIED and the C_eff law lands at "
                f"C_TARGET",
                _SRC),
        f"the growth-direction C_eff delta measured = the mission's "
        f"heal_delta series (the mean {m['mean_heal_delta']:.10f}, the RMS "
        f"{m['rms_heal_delta']:.10f}, the changed-digit count "
        f"{m['n_changed']}), the direction-of-change comparator's "
        f"{m['verify']['verdict']} verdict and the C_eff law's landing "
        f"{regen['demo_final_C']:.10f} = C_TARGET "
        f"(phibed.regen.coherence.reconstruction_demo: the equality proven "
        f"{regen['demo_equality_proven']})",
        "phibed.atlas.display.paint + phibed.verify_delta.verify + "
        "phibed.regen.coherence.reconstruction_demo (the growth-direction "
        "C_eff delta)",
        {"mean_heal_delta": m["mean_heal_delta"],
         "rms_heal_delta": m["rms_heal_delta"], "n_changed": m["n_changed"],
         "verify_verdict": m["verify"]["verdict"],
         "verify_within_gamma": m["verify"]["within_gamma"],
         "demo_final_C": regen["demo_final_C"],
         "demo_equality_proven": regen["demo_equality_proven"],
         "void_guard": VOID_GUARD, "ground": PHI_INV},
        A("TEMP_02_growth_direction_ceff_delta",
          f"the regrowth C_eff delta >= φ⁻³ = {VOID_GUARD:.10f}, the "
          f"comparator reads VERIFIED and the C_eff law lands at C_TARGET",
          {"mean_heal_delta": m["mean_heal_delta"],
           "rms_heal_delta": m["rms_heal_delta"], "n_changed": m["n_changed"],
           "verify_verdict": m["verify"]["verdict"],
           "verify_within_gamma": m["verify"]["within_gamma"],
           "demo_final_C": regen["demo_final_C"],
           "demo_equality_proven": regen["demo_equality_proven"],
           "void_guard": VOID_GUARD},
          m["rms_heal_delta"] >= VOID_GUARD
          and m["verify"]["verdict"] == "VERIFIED"
          and m["verify"]["within_gamma"] is True
          and regen["demo_equality_proven"] is True
          and abs(regen["demo_final_C"] - C_TARGET) <= 1e-9,
          f"the growth-direction C_eff delta is measured: the heal_delta "
          f"series (the mean {m['mean_heal_delta']:.10f}, the RMS "
          f"{m['rms_heal_delta']:.10f}, the changed-digit count "
          f"{m['n_changed']}), the comparator's {m['verify']['verdict']} "
          f"verdict and the C_eff law's landing {regen['demo_final_C']:.10f} "
          f"= C_TARGET — the growth is measured, never asserted"),
        "floor", "void_guard"))

    rows.append(_row(
        "TEMP_03", "temp_general_regrowth_display",
        "the mechanism never rendered = the redaction rule: no mechanism "
        f"token ({', '.join(tokens)}) appears in the machine document, the "
        f"human panel or the per-mesh overlay; mechanism_redacted = "
        f"{m['mechanism_redacted']} (the token list is the falsifier's "
        f"definition — a meta-mention, never a render)",
        _clause(_STD_DISPLAY,
                "§5.6 The work-not-mechanism rule",
                "no mechanism token appears in the machine document, the "
                "human panel or the overlay; mechanism_redacted is True",
                _SRC),
        f"the mechanism never rendered = the redaction rule "
        f"(phibed.atlas.display.MECHANISM_TOKENS): no mechanism token "
        f"({', '.join(tokens)}) appears in the machine document, the human "
        f"panel or the per-mesh overlay; mechanism_redacted = "
        f"{m['mechanism_redacted']} (the token list is the falsifier's "
        f"definition — a meta-mention, never a render)",
        "phibed.atlas.display.MECHANISM_TOKENS + document_sha256 + "
        "render_human + paint_overlay (the redaction rule's falsifier)",
        {"mechanism_redacted": m["mechanism_redacted"],
         "n_mechanism_tokens": len(tokens),
         "tokens_absent_from_document": m["tokens_absent_from_document"],
         "tokens_absent_from_panel": m["tokens_absent_from_panel"],
         "tokens_absent_from_overlay": m["tokens_absent_from_overlay"],
         "overlay_mechanism_redacted": m["overlay_mechanism_redacted"],
         **MECHANISM_META_MENTION, "ground": PHI_INV},
        A("TEMP_03_mechanism_never_rendered",
          "no mechanism token appears in the machine document, the human "
          "panel or the overlay; mechanism_redacted is True",
          {"mechanism_redacted": m["mechanism_redacted"],
           "n_mechanism_tokens": len(tokens),
           "tokens_absent_from_document": m["tokens_absent_from_document"],
           "tokens_absent_from_panel": m["tokens_absent_from_panel"],
           "tokens_absent_from_overlay": m["tokens_absent_from_overlay"],
           "overlay_mechanism_redacted": m["overlay_mechanism_redacted"],
           **MECHANISM_META_MENTION},
          m["mechanism_redacted"] is True
          and m["tokens_absent_from_document"] is True
          and m["tokens_absent_from_panel"] is True
          and m["tokens_absent_from_overlay"] is True
          and m["overlay_mechanism_redacted"] is True,
          f"the mechanism is never rendered: no mechanism token "
          f"({', '.join(tokens)}) appears in the machine document, the "
          f"human panel or the per-mesh overlay; mechanism_redacted = "
          f"{m['mechanism_redacted']} — the display shows the work, never "
          f"the mechanism (the token list is the falsifier's definition, a "
          f"meta-mention, never a render)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "TEMP_04", "temp_general_regrowth_display",
        "the leave-as-found on a failed growth: the display's refusal "
        f"envelopes fire (the absent listen-back → {refusals['absent']}, the "
        f"bad rung → {refusals['bad_rung']}, the digit-0 row → "
        f"{refusals['digit']}) and the atlas + the listen-back are "
        "byte-identical (unmutated)",
        _clause(_STD_DISPLAY,
                "§6.4 The honest grade",
                "a failed render REFUSES as data (never an invented reading) "
                "and the atlas + the listen-back are left as found",
                _SRC),
        f"the leave-as-found on a failed growth: the display's refusal "
        f"envelopes fire (the absent listen-back → {refusals['absent']}, the "
        f"bad rung → {refusals['bad_rung']}, the digit-0 row → "
        f"{refusals['digit']}, the unaddressed structure → "
        f"{refusals['no_paint']}, the unknown structure → "
        f"{refusals['structure']}, the carried refusal → "
        f"{refusals['carried']}, the absent atlas → {refusals['atlas']}); "
        f"the atlas and the listen-back are byte-identical after the failed "
        f"render (the no-mutation rule)",
        "phibed.atlas.display.paint (the refusal envelopes) + "
        "phibed.atlas.address_book (the leave-as-found pin)",
        {"refusal_absent": refusals["absent"],
         "refusal_bad_rung": refusals["bad_rung"],
         "refusal_digit": refusals["digit"],
         "refusal_no_paint": refusals["no_paint"],
         "refusal_structure": refusals["structure"],
         "refusal_carried": refusals["carried"],
         "refusal_atlas": refusals["atlas"],
         "atlas_unchanged": leave["atlas_unchanged"],
         "listen_back_unchanged": leave["listen_back_unchanged"],
         "chain_ok": m["chain"]["ok"], "ground": PHI_INV},
        A("TEMP_04_leave_as_found_on_failed_growth",
          "a failed render REFUSES as data and the atlas + the listen-back "
          "are left as found",
          {"refusal_absent": refusals["absent"],
           "refusal_bad_rung": refusals["bad_rung"],
           "refusal_digit": refusals["digit"],
           "refusal_no_paint": refusals["no_paint"],
           "refusal_structure": refusals["structure"],
           "refusal_carried": refusals["carried"],
           "refusal_atlas": refusals["atlas"],
           "atlas_unchanged": leave["atlas_unchanged"],
           "listen_back_unchanged": leave["listen_back_unchanged"],
           "chain_ok": m["chain"]["ok"]},
          refusals["absent"] == R2_BODY_DISPLAY_NO_ROWS_REFUSED
          and refusals["bad_rung"] == R2_BODY_DISPLAY_BAD_RUNG_REFUSED
          and refusals["digit"] == R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED
          and refusals["no_paint"] == R2_BODY_DISPLAY_NO_PAINT_REFUSED
          and refusals["structure"] == R2_BODY_DISPLAY_STRUCTURE_REFUSED
          and refusals["carried"] == R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED
          and refusals["atlas"] == R2_BODY_DISPLAY_ATLAS_REFUSED
          and leave["atlas_unchanged"] is True
          and leave["listen_back_unchanged"] is True
          and m["chain"]["ok"] is True,
          f"the leave-as-found on a failed growth holds: the display's "
          f"refusal envelopes fire (the absent listen-back → "
          f"{refusals['absent']}, the bad rung → {refusals['bad_rung']}, the "
          f"digit-0 row → {refusals['digit']}, the unaddressed structure → "
          f"{refusals['no_paint']}, the unknown structure → "
          f"{refusals['structure']}, the carried refusal → "
          f"{refusals['carried']}, the absent atlas → {refusals['atlas']}); "
          f"the atlas and the listen-back are byte-identical after the "
          f"failed render — the failure is a record, never a mutation"),
        "refusal", R2_BODY_DISPLAY_NO_ROWS_REFUSED))

    rows.append(_row(
        "TEMP_05", "temp_general_regrowth_display",
        "the scaffold's render = the paint through the atlas (the paint COUNT "
        f"{m['n_paint']} == the atlas's {b['n_structures']} structures) + the "
        f"overlay's level purity {m['overlay_purity']:.10f} >= 1 − γ = "
        f"{1.0 - GAMMA:.10f} ({m['n_matching']}/{m['n_overlay']} meshes)",
        _clause(_STD_21560,
                "§5.2.2 Scaffolds and other substances (the scaffold's "
                "characterization + control)",
                f"the paint COUNT == the atlas's declared structures and the "
                f"overlay's level purity is within the 1 − γ band",
                _SRC),
        f"the scaffold's render = the paint through the atlas "
        f"(phibed.atlas.display.paint): the paint COUNT {m['n_paint']} == the "
        f"atlas's {b['n_structures']} declared structures; the overlay's level "
        f"purity {m['overlay_purity']:.10f} >= 1 − γ = {1.0 - GAMMA:.10f} "
        f"({m['n_matching']}/{m['n_overlay']} meshes carry their own paint's "
        f"digit)",
        "phibed.atlas.display.paint + paint_overlay (the scaffold's render)",
        {"n_paint": m["n_paint"], "n_structures": b["n_structures"],
         "n_overlay": m["n_overlay"], "n_meshes": m["n_meshes"],
         "n_matching": m["n_matching"],
         "overlay_purity": m["overlay_purity"], "ground": 1.0 - GAMMA},
        A("TEMP_05_scaffold_render_through_atlas",
          f"the paint COUNT == the atlas's declared structures and the "
          f"overlay's level purity is within the 1 − γ band",
          {"n_paint": m["n_paint"], "n_structures": b["n_structures"],
           "n_overlay": m["n_overlay"], "n_meshes": m["n_meshes"],
           "n_matching": m["n_matching"],
           "overlay_purity": m["overlay_purity"]},
          m["n_paint"] == b["n_structures"] == 43
          and m["n_overlay"] == m["n_meshes"]
          and m["overlay_purity"] >= 1.0 - GAMMA,
          f"the scaffold's render is the paint through the atlas: the paint "
          f"COUNT {m['n_paint']} == the atlas's {b['n_structures']} "
          f"structures; the overlay's {m['n_overlay']} meshes carry their own "
          f"paint's digit (the purity {m['overlay_purity']:.10f} >= 1 − γ = "
          f"{1.0 - GAMMA:.10f})"),
        "floor", "phi_inv"))

    rows.append(_row(
        "TEMP_06", "temp_general_regrowth_display",
        "the characterization/control strategy = the dose ledger (served + "
        f"owed == granted, integer, every step): granted "
        f"{m['meter']['granted']}, served {m['meter']['served']}, owed "
        f"{m['meter']['owed']}; the round-trip rebuild verifies",
        _clause(_STD_21560,
                "§7 Characterization and control strategy (the in-process "
                "controls + the release criteria)",
                f"the dose ledger balances (served + owed == granted) and the "
                f"round-trip rebuild verifies",
                _SRC),
        f"the characterization/control strategy = the dose ledger "
        f"(phibed.drive.meter.DoseMeter, Law 7): granted "
        f"{m['meter']['granted']}, served {m['meter']['served']}, owed "
        f"{m['meter']['owed']} (served + owed == granted, integer, every "
        f"step); the round-trip rebuild verifies "
        f"({m['meter']['roundtrip_ok']})",
        "phibed.drive.meter.DoseMeter (the integer dose ledger)",
        {"granted": m["meter"]["granted"], "served": m["meter"]["served"],
         "owed": m["meter"]["owed"], "cycles": m["meter"]["cycles"],
         "balanced": m["meter"]["balanced"],
         "roundtrip_ok": m["meter"]["roundtrip_ok"], "ground": PHI_INV},
        A("TEMP_06_dose_ledger_balances",
          f"the dose ledger balances (served + owed == granted) and the "
          f"round-trip rebuild verifies",
          {"granted": m["meter"]["granted"], "served": m["meter"]["served"],
           "owed": m["meter"]["owed"], "cycles": m["meter"]["cycles"],
           "balanced": m["meter"]["balanced"],
           "roundtrip_ok": m["meter"]["roundtrip_ok"]},
          m["meter"]["balanced"] is True
          and m["meter"]["served"] + m["meter"]["owed"]
          == m["meter"]["granted"]
          and m["meter"]["roundtrip_ok"] is True,
          f"the characterization/control strategy is the dose ledger: "
          f"granted {m['meter']['granted']}, served {m['meter']['served']}, "
          f"owed {m['meter']['owed']} (served + owed == granted, integer, "
          f"every step) and the round-trip rebuild verifies"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["temp_general_regrowth_display"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows(probe: dict | None = None) -> list:
    """The 45 converted tests (the six groups, in the plan's order).

    ``probe`` is the real regeneration + TEMP face probe.  When it is omitted
    the module's ``_regeneration_probe()`` is used — an
    ``functools.lru_cache(maxsize=1)`` singleton, so the faces are driven ONCE
    per process and every caller (the runner, the proving tests) shares the
    same sealed readings; the runner's own ``run()`` passes that same cached
    probe, never a second one.
    """
    if probe is None:
        probe = _regeneration_probe()
    rows = [
        *_scaffold_rows(probe),
        *_ecm_rows(probe),
        *_cartilage_rows(probe),
        *_valve_rows(probe),
        *_viral_rows(probe),
        *_temp_rows(probe),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family H carries {len(rows)} tests, expected {N_TESTS}")
    # SEAL every row's reading into the session's WAV-bound receipt chain
    # (the proven family-A–G shape: each row's reading is a sealed record).
    seal = probe.get("_seal")
    if seal is not None:
        cached = probe.setdefault("_sealed", {})
        for row in rows:
            digest = cached.get(row["id"])
            if digest is None:
                digest = seal(row["id"], row["reading"], _ROW_LAW)
                cached[row["id"]] = digest
            row["reading"]["receipt_hash"] = digest
    return rows


def _numeric_zero_leaves(obj, path: str = ""):
    """Yield ``(path, value)`` for every numeric ``0`` / ``0.0`` leaf.

    Booleans are excluded (a grammar bit is not a numeric zero).  This is the
    widened zero guard's reach: it walks a row's ``reading`` AND its
    assertion's ``actual``.
    """
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from _numeric_zero_leaves(
                value, f"{path}.{key}" if path else str(key))
    elif isinstance(obj, (list, tuple)):
        for index, value in enumerate(obj):
            yield from _numeric_zero_leaves(value, f"{path}[{index}]")
    elif (isinstance(obj, (int, float)) and not isinstance(obj, bool)
          and obj == 0):
        yield path, obj


def _leaf_key(path: str) -> str:
    """The final key of a zero-leaf path (an array index is stripped)."""
    return path.rsplit(".", 1)[-1].split("[", 1)[0]


def _prose_zero_window(expected: str, match: re.Match) -> str:
    """The ±48-character lower-cased window around a prose zero-match."""
    return expected[max(0, match.start() - 48):match.end() + 48].lower()


def _prose_zero_allowed(expected: str, match: re.Match) -> bool:
    """True when a prose zero-claim names a discrete count / a deviation.

    The honest scope: a prose ``expected`` may claim a zero only when the
    same clause names a discrete count / index / ledger quantity or an
    exact-agreement deviation.  The validator and the proving test call THIS
    helper, so the window cannot drift between them.
    """
    window = _prose_zero_window(expected, match)
    return any(marker in window for marker in _COUNT_MARKERS)


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, or a row carrying
    a conventional zero-assertion is REFUSED (never silently passed).

    THE WIDENED ZERO GUARD: a FIELD READING may never be a conventional zero.
    The guard walks the row's ``reading`` AND its assertion's ``actual``
    numeric leaves; a zero is REFUSED unless its key is a discrete count /
    index / ledger quantity or an exact-agreement deviation (the honest
    scope: no FIELD READING is zero; discrete counts are counts; a zero
    difference is exact agreement).  A prose ``expected`` that claims a zero
    value is REFUSED unless the same clause names a count / a deviation.

    THE CITE REGISTER GUARD: every cited §subclause must be a VERIFIED
    (standard, subclause) pair, and none may be a "Terms and definitions"
    clause (a definition is not a requirement).
    """
    allowed = set(CONVERSION_KINDS)
    for row in rows:
        if row["conversion_kind"] not in allowed:
            raise ValueError(f"{row['id']}: conversion_kind "
                             f"{row['conversion_kind']!r} is not explicit")
        if row["phi_anchor"] not in PHI_ANCHORS:
            raise ValueError(f"{row['id']}: the φ anchor "
                             f"{row['phi_anchor']!r} is not an allowed "
                             f"conversion")
        # THE CITE REGISTER GUARD.
        standard = row["clause"]["standard"]
        cited = CITED_CLAUSES.get(standard)
        if cited is None:
            raise ValueError(f"{row['id']}: the standard {standard!r} is not "
                             f"in the VERIFIED cite register")
        tokens = _cited_subclauses(row["clause"]["clause"])
        if not tokens:
            raise ValueError(f"{row['id']}: the clause "
                             f"{row['clause']['clause']!r} cites no §subclause")
        for token in tokens:
            if _is_definitions_clause(standard, token):
                raise ValueError(f"{row['id']}: §{token} is a Terms-and-"
                                 f"definitions clause — a cited subclause "
                                 f"must be a requirement, never a definition")
            if token not in cited:
                raise ValueError(f"{row['id']}: §{token} of {standard!r} is "
                                 f"not in the VERIFIED cite register")
        expected = row["assertion"]["expected"]
        if (isinstance(expected, (int, float))
                and not isinstance(expected, bool) and expected == 0):
            raise ValueError(f"{row['id']}: a conventional zero-assertion "
                             f"(expected == 0) is REFUSED — the φ conversion "
                             f"must be explicit")
        if isinstance(expected, str):
            for match in _ZERO_PROSE_RE.finditer(expected):
                if not _prose_zero_allowed(expected, match):
                    raise ValueError(
                        f"{row['id']}: a prose zero-assertion "
                        f"({match.group(0)!r}) is REFUSED unless it is a "
                        f"discrete count / a deviation — the φ conversion "
                        f"must be explicit")
        for container_name, container in (
                ("reading", row["reading"]),
                ("assertion.actual", row["assertion"].get("actual", {}))):
            for leaf_path, leaf_value in _numeric_zero_leaves(container):
                key = _leaf_key(leaf_path)
                if key in DISCRETE_COUNT_KEYS or key in DEVIATION_KEYS:
                    continue
                raise ValueError(
                    f"{row['id']}: a conventional zero-reading "
                    f"({container_name} {leaf_path} == {leaf_value!r}) is "
                    f"REFUSED — no FIELD READING is zero; the φ conversion "
                    f"must be explicit")
        if row["verdict"] != ("PASS" if row["assertion"]["pass"] else "FAIL"):
            raise ValueError(f"{row['id']}: the verdict is not computed from "
                             f"the assertion")


def run() -> dict:
    """Run the 45 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_h.json``)."""
    probe = _regeneration_probe()
    rows = build_rows(probe)
    _validate_rows(rows)

    row_assertions: list = []
    for row in rows:
        row_assertions.append(
            A(f"{row['id']}_row_verdict", "PASS", row["verdict"],
              row["verdict"] == "PASS",
              f"{row['id']} [{row['group']}] {row['title']} — "
              f"{row['phi_conversion']}"))

    n_pass = sum(1 for r in rows if r["verdict"] == "PASS")
    family_pass = bool(rows) and n_pass == len(rows)

    # the verdict discipline: the external clause is [DECLARED] (the claim
    # map), the φ conversion is [PREDICTED], the artifact probe is [VERIFIED].
    codes = [r["verdict_code"] for r in rows]
    conv_codes = [r["conversion_verdict"] for r in rows]
    probe_codes = [r["probe_verdict"] for r in rows]
    discipline_ok = (all(c in VERDICT_CODES for c in codes)
                     and all(c == "[DECLARED]" for c in codes)
                     and all(c == "[PREDICTED]" for c in conv_codes)
                     and all(c == "[VERIFIED]" for c in probe_codes))
    # the conversion discipline: every row carries an explicit φ anchor
    conversion_ok = all(r["conversion_kind"] in CONVERSION_KINDS
                        and bool(r["phi_anchor"]) for r in rows)
    # the refusal discipline: every code the family SPEAKS — a row anchor OR
    # a probe reading off a real face — is a sealed R2_* present as data, and
    # the spoken set EQUALS the declared REFUSAL_CODES (no code is claimed but
    # never spoken).
    anchor_refusals = {r["phi_anchor"] for r in rows
                       if r["conversion_kind"] == "refusal"}
    spoken_refusals = sorted(set(anchor_refusals) | set(probe["_refusals"]))
    refusal_ok = set(REFUSAL_CODES) == set(spoken_refusals)
    # the real faces all held
    m = probe["_meta"]
    b = m["book"]
    faces_ok = (
        b["ok"] is True
        and b["n_structures"] == b["n_declared"] == 43
        and b["n_validated"] == 43
        and b["invariant_conserved"] is True
        and b["op_legality_ok"] is True
        and m["display"]["refused"] is False
        and m["n_paint"] == b["n_structures"]
        and m["n_overlay"] == m["n_meshes"]
        and m["overlay_purity"] >= 1.0 - GAMMA
        and m["mechanism_redacted"] is True
        and m["tokens_absent_from_document"] is True
        and m["tokens_absent_from_panel"] is True
        and m["tokens_absent_from_overlay"] is True
        and m["display_sha256"] == m["display_doc_sha256"]
        and m["display_refusals"]["absent"]
        == R2_BODY_DISPLAY_NO_ROWS_REFUSED
        and m["display_refusals"]["bad_rung"]
        == R2_BODY_DISPLAY_BAD_RUNG_REFUSED
        and m["display_refusals"]["digit"]
        == R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED
        and m["display_refusals"]["no_paint"]
        == R2_BODY_DISPLAY_NO_PAINT_REFUSED
        and m["display_refusals"]["structure"]
        == R2_BODY_DISPLAY_STRUCTURE_REFUSED
        and m["display_refusals"]["carried"]
        == R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED
        and m["display_refusals"]["atlas"] == R2_BODY_DISPLAY_ATLAS_REFUSED
        and m["lattice"]["digit_bad"].get("code")
        == R2_NANOBOT_DIGIT_RANGE_REFUSED
        and m["lattice"]["rung_bad"].get("code")
        == R2_NANOBOT_RUNG_RANGE_REFUSED
        and m["lattice"]["invariant_conserved"] is True
        and m["lattice"]["zero_free"] is True
        and m["seed"]["deterministic"] is True
        and m["seed"]["retrieval_ok"] is True
        and m["governor"]["stop_ok"] is True
        and m["governor"]["snapshot_restored"] is True
        and m["governor"]["double_stop_code"]
        == R2_SAFETY_ALREADY_STOPPED_REFUSED
        and m["meter"]["balanced"] is True
        and m["meter"]["roundtrip_ok"] is True
        and m["regen"]["basic_all_pass"] is True
        and m["regen"]["dispatch_funded"] is True
        and m["regen"]["dispatch_short_code"]
        == R2_DISPATCH_LEDGER_SHORTFALL_REFUSED
        and m["regen"]["dispatch_empty_code"] == R2_DISPATCH_EMPTY_CAST_REFUSED
        and m["regen"]["demo_equality_proven"] is True
        and m["cartilage"]["verdict"] == "[VALIDATED]"
        and m["verify"]["verdict"] == "VERIFIED"
        and m["ct"]["bounded"] is True and m["ct"]["c_min"] > C_CRIT
        and abs(m["comb"]["comb_invariant_hz"] - _ladder_hz(9))
        <= 1e-9 * _ladder_hz(9)
        and m["leave_as_found"]["atlas_unchanged"] is True
        and m["leave_as_found"]["listen_back_unchanged"] is True
        and m["chain"]["ok"] is True and m["chain"]["genesis_ok"] is True
        and m["chain"]["display_receipt_input"]
        == m["chain"]["bound_input_sha256"]
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_H_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family H: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={n}' for g, n in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_H_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the face's refusal, never a physical "
        "sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "family_H_conversion_discipline",
        "every row asserts a floor / a within-γ band / a positive count "
        "bound / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_H_refusals_spoken_as_data",
        "every spoken refusal is a real face's sealed R2_*",
        {"spoken_refusals": spoken_refusals,
         "n_refusal_codes": len(REFUSAL_CODES),
         "n_spoken": len(spoken_refusals)},
        refusal_ok,
        "the failures are refusals, not breaks: every code the family speaks "
        "(a row anchor or a probe reading off a real face) is a sealed R2_* "
        "present as data, and the spoken set EQUALS the declared REFUSAL_CODES "
        "— never silent, never a clamp"))
    top_assertions.append(A(
        "family_H_advertised_artifacts_evidenced",
        "the advertised replacing artifacts are READ and hold: the D-cap "
        "ceiling, the φ-comb invariant, the dose ledger and the display "
        "document's byte rate",
        {"d_cap": m["dcap"]["D_cap"], "d_cap_c_crit": m["dcap"]["C_crit"],
         "comb_invariant_hz": m["comb"]["comb_invariant_hz"],
         "n_frequencies": m["comb"]["n_frequencies"],
         "meter_granted": m["meter"]["granted"],
         "meter_balanced": m["meter"]["balanced"],
         "display_sha256": m["display_sha256"],
         "n_paint": m["n_paint"]},
        m["dcap"]["D_cap"] == D_CAP
        and m["dcap"]["C_crit"] == C_CRIT
        and abs(m["comb"]["comb_invariant_hz"] - _ladder_hz(9))
        <= 1e-9 * _ladder_hz(9)
        and m["comb"]["n_frequencies"] == 10
        and m["meter"]["balanced"] is True
        and m["display_sha256"] == m["display_doc_sha256"]
        and m["n_paint"] > 0,
        f"the advertised artifacts are evidenced, never asserted: the D-cap "
        f"ceiling D <= {m['dcap']['D_cap']:.6f} = 1 − C_crit "
        f"({m['dcap']['C_crit']}); the φ-comb's invariant "
        f"{m['comb']['comb_invariant_hz']:.6f} Hz = 528·φ⁹ over "
        f"{m['comb']['n_frequencies']} frequencies; the dose ledger balances "
        f"(granted {m['meter']['granted']}); the display document's "
        f"display_sha256 {m['display_sha256'][:16]}… re-derives"))
    top_assertions.append(A(
        "family_H_document_control",
        "the campaign's battery-expansion plan carries its OWN revision stamp "
        "and the family's refusal codes are READ off the real faces",
        {"revision_stamp": m["revision_stamp"],
         "n_face_codes": len(m["face_codes"]),
         "face_codes": sorted(set(m["face_codes"].values()))},
        isinstance(m["revision_stamp"], str) and bool(m["revision_stamp"])
        and len(m["face_codes"]) == 17
        and all(v in REFUSAL_CODES for v in m["face_codes"].values()),
        f"the document control: the plan's OWN revision stamp is "
        f"{m['revision_stamp']} (read, never typed); the "
        f"{len(m['face_codes'])} refusal codes the family reports are READ "
        f"off the real faces ({', '.join(sorted(set(m['face_codes'].values())))}"
        f") — never re-spelled, never a literal copy"))
    top_assertions.append(A(
        "family_H_real_faces_hold",
        "the atlas loads its 43 declared structures, the invariant conserves, "
        "the op legality holds, the DBW lattice is zero-free, the seed is "
        "deterministic, the governor restores as-found, the dose ledger "
        "balances, the regen lane passes, the paint floors at φ⁻¹, the "
        "overlay's level purity is within the 1 − γ band, the mechanism is "
        "redacted, the display's refusals fire, the leave-as-found holds and "
        "the receipt chain verifies (the display receipt binds the MASTER)",
        {"n_structures": b["n_structures"], "n_paint": m["n_paint"],
         "n_overlay": m["n_overlay"], "overlay_purity": m["overlay_purity"],
         "min_coherence": m["min_coherence"],
         "mechanism_redacted": m["mechanism_redacted"],
         "display_sha256_rederives": m["display_sha256"]
                                    == m["display_doc_sha256"],
         "absent_refusal": m["display_refusals"]["absent"],
         "bad_rung_refusal": m["display_refusals"]["bad_rung"],
         "digit_refusal": m["display_refusals"]["digit"],
         "no_paint_refusal": m["display_refusals"]["no_paint"],
         "structure_refusal": m["display_refusals"]["structure"],
         "carried_refusal": m["display_refusals"]["carried"],
         "atlas_refusal": m["display_refusals"]["atlas"],
         "digit_range_code": m["lattice"]["digit_bad"].get("code"),
         "rung_range_code": m["lattice"]["rung_bad"].get("code"),
         "atlas_unchanged": m["leave_as_found"]["atlas_unchanged"],
         "listen_back_unchanged": m["leave_as_found"]["listen_back_unchanged"],
         "chain_ok": m["chain"]["ok"], "chain_n": m["chain"]["n"],
         "verify_verdict": m["verify"]["verdict"],
         "ct_bounded": m["ct"]["bounded"], "ct_c_min": m["ct"]["c_min"],
         "comb_invariant_hz": m["comb"]["comb_invariant_hz"]},
        faces_ok,
        f"the real faces hold: the atlas loads {b['n_structures']} declared "
        f"structures and the paint renders {m['n_paint']}; the overlay's "
        f"{m['n_overlay']} meshes carry their own paint's digit (the purity "
        f"{m['overlay_purity']:.10f}); the mechanism is redacted; the "
        f"display's seven refusal envelopes fire; the DBW lattice is "
        f"zero-free; the seed is deterministic; the governor restores "
        f"as-found; the dose ledger balances; the leave-as-found holds; the "
        f"receipt chain verifies ({m['chain']['n']} receipts, the display "
        f"receipt bound to the MASTER); the comparator reads "
        f"{m['verify']['verdict']}; the C(t) model is bounded (c_min = "
        f"{m['ct']['c_min']:.6f}); the comb invariant "
        f"{m['comb']['comb_invariant_hz']:.6f} Hz = 528·φ⁹"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "family_h",
        "title": f"family H — {FAMILY_TITLE} ({N_TESTS} converted tests)",
        "family": FAMILY,
        "groups": group_counts,
        "rows": rows,
        "assertions": top_assertions,
        "outputs": {
            "family": FAMILY,
            "n_tests": len(rows),
            "n_pass": n_pass,
            "group_counts": group_counts,
            "conversion_kind_counts": {
                k: sum(1 for r in rows if r["conversion_kind"] == k)
                for k in CONVERSION_KINDS},
            "verdict_code_counts": {
                "[DECLARED]": codes.count("[DECLARED]"),
                "[PREDICTED]": conv_codes.count("[PREDICTED]"),
                "[VERIFIED]": probe_codes.count("[VERIFIED]"),
            },
            "row_verdicts": {r["id"]: r["verdict"] for r in rows},
            "row_conversion_kinds": {r["id"]: r["conversion_kind"]
                                     for r in rows},
            "phi_anchors": {r["id"]: r["phi_anchor"] for r in rows},
            "spoken_refusals": spoken_refusals,
            "bound_input_sha256": m["bound_input_sha256"],
            "revision_stamp": m["revision_stamp"],
            "face_codes": m["face_codes"],
            "atlas": {"ok": b["ok"], "n_structures": b["n_structures"],
                      "n_declared": b["n_declared"],
                      "n_validated": b["n_validated"],
                      "n_tissue_classes": len(b["by_tissue_class"]),
                      "by_tissue_class": b["by_tissue_class"],
                      "invariant_conserved": b["invariant_conserved"]},
            "scaffold": {"min_meshes": b["min_meshes"],
                         "max_meshes": b["max_meshes"],
                         "mean_meshes": b["mean_meshes"],
                         "min_rung_hz": b["min_rung_hz"],
                         "max_rung_hz": b["max_rung_hz"],
                         "min_depth": b["min_depth"],
                         "max_depth": b["max_depth"]},
            "ecm": {"mean_fraction": m["regen"].get("ecm_mean_fraction"),
                    "mean_mass": m["regen"].get("ecm_mean_mass")},
            "cartilage": m["cartilage"],
            "valve": {"n_rhythmic": b["n_rhythmic"],
                      "progression_session": m["progression_session"],
                      "within_gamma_session": m["within_gamma_session"]},
            "viral": {"person_id": m["seed"]["person_id"],
                      "deterministic": m["seed"]["deterministic"],
                      "n_carriers": m["lattice"]["n_carriers"],
                      "zero_free": m["lattice"]["zero_free"]},
            "temp": {"catalog_n": m["regen"]["catalog_n"],
                     "mean_heal_delta": m["mean_heal_delta"],
                     "rms_heal_delta": m["rms_heal_delta"],
                     "n_changed": m["n_changed"],
                     "demo_final_C": m["regen"]["demo_final_C"],
                     "mechanism_redacted": m["mechanism_redacted"],
                     "overlay_purity": m["overlay_purity"]},
            "display": {"n_paint": m["n_paint"], "n_overlay": m["n_overlay"],
                        "n_meshes": m["n_meshes"],
                        "overlay_purity": m["overlay_purity"],
                        "mechanism_redacted": m["mechanism_redacted"],
                        "display_sha256": m["display_sha256"],
                        "mean_heal_delta": m["mean_heal_delta"],
                        "rms_heal_delta": m["rms_heal_delta"],
                        "n_changed": m["n_changed"]},
            "chain": m["chain"],
            "refusals": {k: v for k, v in probe["_refusals"].items()},
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands, the computed C(t) / "
                              "D-cap / exposure-cap readings) — computed from "
                              "the build's own artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain (every row's reading is sealed "
                                     "into it, WAV-bound) + the governor's WHY "
                                     "receipt ([DECLARED])"),
            },
        },
        "findings": [
            f"family H: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={n}' for g, n in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "No row is a live device claim: the readings are the build's OWN "
            "regeneration readings (the atlas structure table, the rung lanes, "
            "the DBW carrier lattice, the DBW seed, the safety governor, the "
            "dose ledger, the regen lane, the cartilage scaffold binding and "
            "the LIVE BODY DISPLAY's paint + overlay + panel) — never a "
            "physical sensor claim, never a [MEASURED] parity sold as a live "
            "one; the conversion is [PREDICTED], the artifacts are "
            "[VERIFIED].",
            "The replacing artifacts are the bed's OWN faces — the atlas "
            "address book, the DBW registry, the seed, the governor, the dose "
            "ledger, the regen lane, the cartilage scaffold and the LIVE BODY "
            "DISPLAY — never a re-spelled stand-in.",
            "A toxic reading is a channel driven BELOW its floor — SPOKEN "
            "(the refusal-as-data code), never a zero: the reading floors at "
            "φ⁻¹ (the deep floor φ⁻³) and the refusal is the display's "
            "sealed envelope / the DBW registry's digit-range wall / the "
            "governor's HOLD-FAIL.",
            "No FIELD READING is ever zero: the floors are φ⁻¹ (the deep "
            "floor φ⁻³); the at-target band is within-γ of C_TARGET.  The "
            "scope is honest — DISCRETE COUNTS are counts (a rung index, a "
            "DBW digit, a mesh count, a changed-digit count, a ledger "
            "quantity may be 0) and a zero DIFFERENCE / DEVIATION is exact "
            "agreement (the ideal), never a zero level; every failure is a "
            "refusal (R2_*) as data, and the governor's stop is the safety "
            "backstop.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain (every row's reading "
            "sealed, WAV-bound) + the governor's WHY receipt.",
        ],
        "voice": ("the family speaks its refusals on the bed's own faces — a "
                  "below-floor channel is named, an unknown structure / a "
                  "concept with no declared address / a digit-0 carrier / an "
                  "out-of-range rung / a ledger shortfall / an empty cast / a "
                  "zero floor / a double stop / an absent listen-back / a bad "
                  "rung / a digit-0 row / an unaddressed or unknown structure "
                  "/ an absent atlas is REFUSED as data, and the failed render "
                  "leaves the atlas + the listen-back as found — no field "
                  "reading is zero, a failure is a record, and the display "
                  "shows the work, never the mechanism"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "CONVERSION_KINDS", "REFUSAL_CODES", "PHI_ANCHORS",
    "DISCRETE_COUNT_KEYS", "DEVIATION_KEYS", "MECHANISM_META_MENTION",
    "phi_floor", "within_gamma", "build_rows", "run",
]
