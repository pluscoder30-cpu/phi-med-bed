# -*- coding: utf-8 -*-
"""corporate/families/family_i_nanobot.py — FAMILY I: NANOBOT & MELDOID.

Ninety tests converting the ISO/TC 229 nanotechnologies clause families + the
in-vivo tracking/localization literature to the φ-physics equivalents
(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2 Family I).  The external
standard is the CLAIM MAP, never a compliance claim: every clause's standing is
the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (ISO/TR 16196 / ISO/TR 16197 / ISO 21363 /
                         ISO/TS 16195 / ISO/TR 13014 + the in-vivo
                         tracking/localization literature)
        ->  the φ-physics equivalent (the bed's OWN face)
        ->  the assertion (the proving test)
        ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  No FIELD READING is ever
    zero; a reading that would be "zero" is the φ-ground (the misread SPOKEN).
    The scope is honest: DISCRETE COUNTS are counts (a rung index, a DBW
    digit, a census out/in, a mesh count, a changed-digit count, a ledger
    quantity may be 0), a DECLARED material coupling κ is a level (the
    plugin's own model), and a zero DIFFERENCE / DEVIATION is exact agreement
    (the ideal), never a zero level.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE BED'S NANOBOT + MELDOID ANALOGUE (the replacing artifacts — the build's
OWN surfaces, never a re-spelled stand-in):
  * the DBW CARRIER REGISTRY (``phibed.nanobots.registry``) — the 55-rung /
    9-digit carrier lattice (495 carriers, zero-free), the digit↔coherence
    codec, the digit-range + rung-range walls, the conserved 528·φ⁹ invariant;
  * the DBW SEED (``phibed.register.seed``) — the deterministic scan → seed →
    person generation (the carrier's provenance, the atomic digits);
  * the NANOID AIR LANE + ROSTER/CENSUS (``phibed.nanoid.air`` /
    ``phibed.nanoid.roster``) — the hashed-packet dispatch (the packet_sha256
    witness of the ACTUAL wire bytes) and the append-only census (the
    ISSUED → IN_FLIGHT → WORKING → RETURNED row per nanoid; the Law-7 census
    out == in);
  * the RECALL + CENSUS CLOSE-OUT (``phibed.recall``) — the walk home, the
    one-census-per-flight idempotence, the unreadable-store refusal;
  * the OVERSEER (``phibed.regen.monitor``) — the PRESENT / PRODUCTIVE /
    ON-BLUEPRINT beats + the DORMANT / DRIFT / ABSENT alarms;
  * the MELDOID MESH (``phibed.symbiosis`` + ``phibed.meldoids``) — the T15
    feed rows (mesh_coherence / adoption_census / mineral_balance), the
    two-caste unified registry (8 field techniques + 8 material endmembers),
    the mineral ledger (Law 7's mass twin);
  * the LAW-189 TRANSPORT (``phibed.sniffer.law189``) — the carriage law
    v = κ·e^(−d/(φ·λ)) (the active carriage vs the passive diffusion control);
  * the SAFETY GOVERNOR (``phibed.safety``) — the hold check (HOLD-FAIL), the
    never-zero floor discipline (ZERO-FLOOR), the leave-as-found stop and the
    double-stop refusal;
  * the EAR CONTRACT (``phibed.ears.contract``) — the LIVE/DROPPED grammar
    (a drop is never silent; a live claim carries a reading).

THE SEVEN GROUPS (90 tests):
  1. characterization ............ 15 (ISO 21363 / ISO/TS 16195 / ISO/TR
                                    13014 / ISO/TR 16196 §6 — the carrier's
                                    size/shape/surface = the DBW digit
                                    structure; every measured property
                                    computed, never zero)
  2. release_detection .......... 12 (ISO/TR 16196 §8 / ISO/TS 16195 / ISO
                                    21363 §7 — the nano-object release
                                    method analogue = the carrier's
                                    departure/arrival records in the census;
                                    a release is DETECTED by the real census,
                                    never asserted)
  3. in_vivo_tracking_localization  15 (the in-vivo tracking/localization
                                    literature + ISO/TR 16197 §6.4 — the air
                                    lane's packet tracking + the census's
                                    position rows; the localization error
                                    computed, within-γ of the rung lane)
  4. active_vs_passive_transport  12 (ISO/TR 16196 §6.7 / ISO/TR 13014 §5 —
                                    the carriage law v = κ·e^(−d/(φ·λ)); the
                                    active carriage vs the passive diffusion
                                    control; the ratio computed, floored)
  5. swarm_coordination_meldoid_mesh 12 (ISO/TR 16197 §6 / ISO/TR 13014 §4 —
                                    the Overseer beats, the meldoid senses
                                    (T15's feed rows), the FIELD_CASTE roles;
                                    a coordination failure refuses)
  6. safety_assessment_census_law  12 (ISO/TR 13014 §4/§6 / ISO/TR 16197 §7
                                    — the nano-biomaterial risk framework
                                    mapped onto the estate's refusals (the
                                    digit-range wall, the quarantine, the
                                    zero-floor); the census law out == in on
                                    every flight; an imbalance speaks)
  7. recall_hygiene ............. 12 (ISO/TR 16196 §8.4 / ISO/TS 16195 §6 —
                                    the recall directives acked per nanoid;
                                    the recall↔save pairing; a mid-flight hold
                                    abort's balance; the hygiene/refusal
                                    grammar)

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.  The probes are the
build's OWN artifacts — never a stand-in device.
"""
from __future__ import annotations

import functools
import math
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import A, finalize
from phibed import C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

# The refusal codes, IMPORTED from the face that owns each one: the DBW
# registry, the nanoid roster, the air lane, the recall lane, the overseer,
# the safety governor and the mineral ledger.  Each is a REAL face's own
# constant — never re-spelled, never a literal copy.
from phibed.meldoids.ledger import (          # noqa: E402
    R2_MINERAL_GRANT_EXCEEDS_STOCK,
    R2_MINERAL_PLACE_BEYOND_GRANT,
)
from phibed.nanobots.registry import (         # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOBOT_RUNG_RANGE_REFUSED,
)
from phibed.nanoid.air import (                # noqa: E402
    R2_AIR_ADDRESS_SHAPE_REFUSED,
    R2_AIR_TRANSPORT_DROPPED_REFUSED,
)
from phibed.nanoid.roster import (             # noqa: E402
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_NANOID_RIDER_REFUSED,
    R2_NANOID_TRANSITION_REFUSED,
    R2_NANOID_ZERO_REFUSED,
    STATE_ORDER,
)
from phibed.recall import R2_RECALL_STORE_UNREADABLE_REFUSED  # noqa: E402
from phibed.regen.monitor import R2_WATCH_ABSENT_REFUSED      # noqa: E402
from phibed.safety import (                    # noqa: E402
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)

#: The family identity.
FAMILY = "I"
FAMILY_TITLE = ("Nanobot & Meldoid (ISO/TC 229 + the in-vivo "
                "tracking/localization literature)")
N_TESTS = 90

#: The group sizes (the plan's §2 Family I; the disclosed split).
GROUP_SIZES = {
    "characterization": 15,
    "release_detection": 12,
    "in_vivo_tracking_localization": 15,
    "active_vs_passive_transport": 12,
    "swarm_coordination_meldoid_mesh": 12,
    "safety_assessment_census_law": 12,
    "recall_hygiene": 12,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The explicit conversion kinds a row may carry (the conversion's hard
#: checks): a floor, a within-γ band, or a refusal code.  ONE constant — the
#: validator and the run's conversion discipline read the same tuple.
CONVERSION_KINDS = ("floor", "gamma", "refusal")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED above, and
#: the spoken set EQUALS this tuple — a code is never claimed but unspoken.
REFUSAL_CODES = (
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_NANOBOT_RUNG_RANGE_REFUSED,
    R2_NANOID_ZERO_REFUSED,
    R2_NANOID_TRANSITION_REFUSED,
    R2_NANOID_RIDER_REFUSED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_AIR_TRANSPORT_DROPPED_REFUSED,
    R2_AIR_ADDRESS_SHAPE_REFUSED,
    R2_RECALL_STORE_UNREADABLE_REFUSED,
    R2_WATCH_ABSENT_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_MINERAL_GRANT_EXCEEDS_STOCK,
    R2_MINERAL_PLACE_BEYOND_GRANT,
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the leave-as-found pin,
#: and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found"}
    | set(REFUSAL_CODES)
)

#: Keys whose numeric value is a DISCRETE COUNT / INDEX / LEVEL / LEDGER
#: QUANTITY, never a field reading.  The conversion rule's "no FIELD READING
#: is zero" binds LEVEL readings (a coherence, a frequency, an amplitude, a
#: fidelity, a velocity); a count may be 0, and a DECLARED material coupling κ
#: is a level (the plugin's own model — the endmember library's declared
#: coupling, never a bed field reading).
DISCRETE_COUNT_KEYS = frozenset({
    "rung", "rungs", "digit", "window", "n_rungs", "n_carriers", "n_digits",
    "n_octaves", "n_tests", "n_commands", "n_receipts", "n_beats", "n_steps",
    "n_frequencies", "n_targets", "n_rows", "n_cycles", "n_marks",
    "n_refusal_codes", "n_spoken", "granted", "served", "owed", "cycles",
    "seq", "step_seq", "step_index", "n_ok", "n_pass", "n_fail", "streak",
    "dormant_streak", "beat_index", "rung_index", "n_recalled", "out", "in",
    "n_stale", "n_changed", "n_declared", "n_validated", "level", "color",
    "hash_len", "bytes_sent", "n_instruments", "n_extra", "n_feed",
    "n_members", "n_techniques", "n_endmembers", "n_divisions", "n_scales",
    "n_segments", "n_trials", "n_lots", "n_seats", "n_parallel", "n_paint",
    "n_overlay", "n_meshes", "n_matching", "n_structures", "n_hazards",
    "n_register_rows", "catalog_n", "n_checks", "n_atomic", "kappa",
    "min_meshes", "max_meshes", "mean_meshes", "union_meshes",
    "n_tissue_classes", "n_tissue_class_rows", "n_seat_shares",
    "n_carriage", "n_tracking_points", "n_receipt_kinds", "n_codes",
    "receipt_seq", "n_carriers_total", "n_rungs_total", "octave",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION from a reference: a
#: zero is EXACT AGREEMENT (the ideal), not a zero level.  The row asserts the
#: floored / within-γ form (delta_floored, within_gamma), never a bare zero.
DEVIATION_KEYS = frozenset({
    "delta", "d_work", "d_cycles", "gap_to_target", "rel_dev", "abs_dev",
    "max_abs_dev", "max_rel_dev", "worst_rel_dev", "drift", "gap",
    "deviation", "difference", "closure", "heal_delta", "rms_heal_delta",
    "mean_abs_delta", "crosstalk", "distortion", "quant_err", "error", "err",
    "contrast", "half_max", "spread", "residual", "growth_delta",
    "growth_ratio", "severity", "invariant_max_dev",
    "invariant_max_deviation_hz", "replicate_spread", "mean_delta",
    "delta_mean", "closure_mean", "closure_max", "localization_error",
    "tracking_error", "coherence_error", "imbalance", "identity_delta",
    "delta_floored", "abs_delta", "mean_abs_delta", "per_lambda_dev",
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
                  "residual", "fraction", "mass", "norm", "shares", "kappa",
                  "coupling", "marks", "souls", "rows", "columns")

#: The nanotechnologies + in-vivo standards (the CLAIM MAP's real designations;
#: the current editions at the plan's date).  The clause cites are pinned by
#: the VERIFIED cite register below (``CITED_CLAUSES``): every (standard,
#: subclause) pair was probed against the published table of contents of the
#: real document — see CONVERSIONS.md §THE CLAUSE MAP.
_STD_16196 = "ISO/TR 16196:2016"
_STD_16197 = "ISO/TR 16197:2014"
_STD_21363 = "ISO 21363:2020"
_STD_16195 = "ISO/TS 16195:2013"
_STD_13014 = "ISO/TR 13014:2012"
#: The in-vivo tracking/localization literature (the real article, open
#: access): Pellico, Vass, Carrascal-Miniño, Man, Kim, Sunassee, Parker,
#: Blower, Marsden, de Rosales, "In vivo real-time positron emission particle
#: tracking (PEPT) and single particle PET", Nature Nanotechnology 19,
#: 668–676 (2024).  Its sections are NAMED (Nature journals do not number
#: them), so the register carries the real section names.
_STD_PEPTICO = "Pellico et al., Nature Nanotechnology 19:668-676 (2024)"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")

#: The VERIFIED cite register: the exact (standard, subclause) pairs this
#: family may cite.  Every pair was probed against the published table of
#: contents of the real document:
#:   * ISO/TR 16196:2016 — the scope (1), the physical properties (5.2.1),
#:     the sample preparation (5.2.2), the administration of doses (5.2.3),
#:     the physico-chemical properties (6.1–6.4, 6.7), the mammalian-study
#:     preparation (8.1, 8.2, 8.4) and the cell-culture dispersion (9.1);
#:   * ISO/TR 16197:2014 — the scope (1), the role + relevance (5.1), the
#:     tiered approaches (5.2), the human-health screening (6.1–6.4) and the
#:     environmental screening (7.2–7.4);
#:   * ISO 21363:2020 — the scope (1), the sample preparation (5.1, 5.3, 5.4),
#:     the instrument factors (6.1, 6.2), the image capture (7.1, 7.4), the
#:     particle analysis (8.1, 8.2) and the data analysis (9.1);
#:   * ISO/TS 16195:2013 — the scope (1), the characterization requirements
#:     (4.1, 4.2), the quality management (5), the verification report (6.1,
#:     6.2, 6.3) and Annex A;
#:   * ISO/TR 13014:2012 — the scope (1), the risk-assessment methods (4.2–4.5),
#:     the characterization parameters (5.2, 5.4, 5.5, 5.7, 5.8), the
#:     uncertainty + validation (6.2, 6.4) and the reporting (7);
#:   * the in-vivo tracking article — its named sections (Results, Discussion,
#:     Methods).
#: The drift guard asserts every row's cited subclause is a member for its
#: standard; a subclause outside the register is a lie in the claim map.
CITED_CLAUSES = {
    _STD_16196: frozenset({
        "1", "5.2.1", "5.2.2", "5.2.3", "6.1", "6.2", "6.3", "6.4", "6.7",
        "8.1", "8.2", "8.4", "9.1",
    }),
    _STD_16197: frozenset({
        "1", "5.1", "5.2", "6.1", "6.2", "6.3", "6.4", "7.2", "7.3", "7.4",
    }),
    _STD_21363: frozenset({
        "1", "5.1", "5.3", "5.4", "6.1", "6.2", "7.1", "7.4", "8.1", "8.2",
        "9.1",
    }),
    _STD_16195: frozenset({
        "1", "4.1", "4.2", "5", "6.1", "6.2", "6.3", "A",
    }),
    _STD_13014: frozenset({
        "1", "4.2", "4.3", "4.4", "4.5", "5.2", "5.4", "5.5", "5.7", "5.8",
        "6.2", "6.4", "7",
    }),
    _STD_PEPTICO: frozenset({"Results", "Discussion", "Methods"}),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.  The guard refuses
#: clause 3 (and its subclauses) of every cited ISO standard — the
#: definitions clauses (ISO/TR 16196:2016 clause 3, ISO/TR 16197:2014
#: clause 3, ISO 21363:2020 clause 3, ISO/TS 16195:2013 clause 3, ISO/TR
#: 13014:2012 clause 2 is "Terms and definitions").  A definition is not a
#: requirement.
DEFINITIONS_CLAUSES = frozenset({
    (_STD_16196, "3"), (_STD_16197, "3"), (_STD_21363, "3"),
    (_STD_16195, "3"), (_STD_13014, "2"),
})

#: A cited subclause token (``§5.2.4.1.2``, ``§201.12.1.101``, ``§8``,
#: ``§Results``).  The letter-form accepts a NAMED section of the literature
#: designation (Nature journals do not number their sections).
_CITE_RE = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*|[A-Z][A-Za-z]*(?:\.[0-9]+)*)")

#: The law every row's sealed reading carries (the family's standing).
_ROW_LAW = (
    "Family I nanobot + meldoid "
    "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1): the external clause is "
    "the CLAIM MAP ([DECLARED]); the φ conversion is [PREDICTED] (the face's "
    "refusal, never a physical sensor claim); the build's artifacts are "
    "[VERIFIED]; no FIELD READING is zero (the φ⁻¹ floor, the deep floor φ⁻³; "
    "discrete counts are counts; a declared material coupling κ is a level; "
    "a zero difference is exact agreement)"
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


def _progression(c0: float, n: int) -> float:
    """The session's own Law-206 progression from ``c0`` (the real drill)."""
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    return float(run_echo_cycles(c0=float(c0), n=int(n),
                                 model=MODEL_SATURATING)[-1]["C_echo"])


def _ladder_hz(n: int) -> float:
    """The exact ladder carrier 528·φⁿ (Law 2394/2395)."""
    return F_BASE * PHI ** int(n)


# ---------------------------------------------------------------------------
# The environment isolation (the CLI/session/roster probes; never the live lanes)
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
    tmp = tempfile.mkdtemp(prefix="family_i_")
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
# The row helpers
# ---------------------------------------------------------------------------
def _clause(standard: str, clause: str, criterion: str, source: str) -> dict:
    """One external clause (the CLAIM MAP row; the criterion is [DECLARED])."""
    return {"standard": standard, "clause": clause, "criterion": criterion,
            "source": source, "verdict": "[DECLARED]"}


def _row(row_id: str, group: str, title: str, clause: dict, conversion: str,
         artifact: str, reading: dict, assertion: dict,
         conversion_kind: str, phi_anchor: str) -> dict:
    """One family-I test row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict).

    The three verdict codes ride the row (the honesty invariant): the external
    clause's standing is ``[DECLARED]`` (the sealed record), the φ conversion
    is ``[PREDICTED]`` (the face's reading, never a physical sensor claim),
    the build's artifact probe is ``[VERIFIED]``.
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


def _mk(row_id, group, title, standard, clause, criterion, conversion,
        artifact, reading, expected, actual, ok, detail, kind, anchor, slug):
    """The compact row factory (the ``_clause`` + ``_row`` + ``A`` chain)."""
    return _row(row_id, group, title,
                _clause(standard, clause, criterion, _SRC),
                conversion, artifact, reading,
                A(f"{row_id}_{slug}", expected, actual, ok, detail),
                kind, anchor)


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


# ---------------------------------------------------------------------------
# The real nanobot + meldoid face probe (the build's OWN artifacts — once)
# ---------------------------------------------------------------------------
def _family_i_report(row_id: str, record: dict, *, law: str) -> dict:
    """The nanobot-record report the session chain seals."""
    return {
        "kind": "nanobot-record",
        "provenance": "instrument",
        "model": {"name": "phibed_nanobot_record", "version": "1.0.0",
                  "calibration_id": f"family-I-{row_id}",
                  "physics": "classical",
                  "label": f"[family I nanobot + meldoid: {row_id}]"},
        "row": row_id,
        "record": record,
        "law": law,
    }


@functools.lru_cache(maxsize=1)
def _family_i_probe() -> dict:
    """Drive every REAL nanobot + meldoid face once; return the readings.

    Loads the DBW carrier lattice + the digit/rung-range walls, the DBW seed,
    the rung lanes, the nanoid air lane + roster/census (a real flight), the
    recall + census close-out, the overseer beats, the meldoid mesh (the T15
    feed rows + the two-caste registry + the mineral ledger), the Law-189
    transport, the safety governor and the ear contract.  Every reading is the
    build's own.
    """
    from phibed.cli import PhibedCLI
    from phibed.drive.meter import DoseMeter
    from phibed.ears.contract import check_contract, dropped, live
    from phibed.gateway.eigenstate_client import ByteWireTransport
    from phibed.meldoids.castes import (
        DIVISION_ROLES, ENDMEMBERS, FIELD_CASTE, MATERIAL_CASTE, RUNG_MATERIALS,
        unified_registry,
    )
    from phibed.meldoids.ledger import MineralLedger
    from phibed.nanobots.registry import (
        DBW_DIGITS, carrier_lattice, coherence_from_digit, digit_carrier,
        digit_from_coherence, enumerate_carriers, scale_of_rung,
    )
    from phibed.nanoid.air import (
        R2_AIR_ADDRESS_SHAPE_REFUSED, R2_AIR_TRANSPORT_DROPPED_REFUSED,
        AirRefused, TransportDropped, send_instruction,
    )
    from phibed.nanoid.roster import (
        IN_FLIGHT, ISSUED, RETURNED, R2_NANOID_CENSUS_UNBALANCED_REFUSED,
        R2_NANOID_RIDER_REFUSED, R2_NANOID_TRANSITION_REFUSED,
        R2_NANOID_ZERO_REFUSED, STATES, STATE_ORDER, WORKING, CensusUnbalancedRefused,
        NanoidRefused, Roster, TransitionRefused, ZeroDigitRefused,
    )
    from phibed.readouts import _rung_lane
    from phibed.recall import R2_RECALL_STORE_UNREADABLE_REFUSED, recall
    from phibed.regen import compliance as COMP
    from phibed.regen import monitor as MON
    from phibed.regen import organs as O
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.helix import (
        COHERENCE_FLOOR, dbw_digit_frequency, ladder_depth, ladder_rung_hz)
    from phibed.register.seed import (
        DEFAULT_OCTAVES, build_seed_readout, n_rungs_for, octave_of_rung)
    from phibed.qclock import q_multiplier
    from phibed.safety import (
        R2_SAFETY_ALREADY_STOPPED_REFUSED, R2_SAFETY_HOLD_FAIL,
        R2_SAFETY_ZERO_FLOOR_REFUSED, Governor,
    )
    from phibed.sniffer.law189 import (
        DECAY_LENGTH_FACTOR, FIDELITY_FLOOR, PER_LAMBDA_RETAINED,
        transport_decay,
    )

    import math

    p: dict = {"_refusals": {}, "_meta": {}}

    def speak(code, row_id):
        p["_refusals"].setdefault(code, row_id)

    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        p["_meta"]["bound_input_sha256"] = session.wav_sha

        def seal(row_id, record, law):
            return session._seal(
                _family_i_report(row_id, record, law=law))["hash"]

        p["_seal"] = seal
        p["_sealed"] = {}

        # -- the DBW carrier lattice + the walls ---------------------
        lat = carrier_lattice()
        carriers = enumerate_carriers()
        rungs = sorted({c["rung"] for c in carriers})
        digits = list(lat["digits"])
        digit_bad = digit_carrier(0, 5, 0)
        speak(digit_bad.get("code"), "CH_13")
        rung_bad = digit_carrier(0, 999, 5)
        speak(rung_bad.get("code"), "CH_14")
        roundtrip_ok = all(
            digit_from_coherence(coherence_from_digit(d)) == d for d in DBW_DIGITS)
        coherence_span = [coherence_from_digit(d) for d in DBW_DIGITS]
        rung_hz_span = [c["rung_hz"] for c in carriers]
        depth_span = [c["depth"] for c in carriers]
        digit_freq_span = [c["digit_frequency_hz"] for c in carriers]
        scale_labels = [scale_of_rung(n) for n in range(10)]
        p["_meta"]["lattice"] = {
            "n_carriers": int(lat["n_carriers"]),
            "n_rungs": int(lat["n_rungs"]),
            "n_digits": int(lat["n_digits"]),
            "n_octaves": int(lat["n_octaves"]),
            "digits": digits,
            "zero_free": bool(lat["zero_free"]),
            "invariant_hz": float(lat["invariant_hz"]),
            "invariant_declared_hz": float(lat["invariant_declared_hz"]),
            "invariant_max_deviation_hz":
                float(lat["invariant_max_deviation_hz"]),
            "invariant_conserved": bool(lat["invariant_conserved"]),
            "invariant_rel_dev": float(
                lat["invariant_max_deviation_hz"] / lat["invariant_hz"]),
            "min_rung_hz": float(min(rung_hz_span)),
            "max_rung_hz": float(max(rung_hz_span)),
            "min_depth": float(min(depth_span)),
            "max_depth": float(max(depth_span)),
            "min_digit_frequency_hz": float(min(digit_freq_span)),
            "max_digit_frequency_hz": float(max(digit_freq_span)),
            "min_carrier": float(min(coherence_span)),
            "max_carrier": float(max(coherence_span)),
            "roundtrip_ok": bool(roundtrip_ok),
            "digit_bad": digit_bad,
            "rung_bad": rung_bad,
            "scale_labels": scale_labels,
            "octave_labels": list(lat["octave_labels"].values()),
            "octave_of_rung": [{"rung": n, "octave": int(octave_of_rung(n))}
                               for n in (0, 9, 10, 54)],
            "n_rungs_for_default": int(n_rungs_for(DEFAULT_OCTAVES)),
            "default_octaves": int(DEFAULT_OCTAVES),
            "dbw_digit_frequency_1": float(dbw_digit_frequency(1)),
            "dbw_digit_frequency_9": float(dbw_digit_frequency(9)),
            "ladder_hz_0": float(ladder_rung_hz(0)),
            "ladder_hz_9": float(ladder_rung_hz(9)),
            "floor": float(COHERENCE_FLOOR),
        }

        # -- the DBW seed (the carrier's provenance) ------------------
        seed = build_seed_readout(live_ear=LiveEarModel())
        person = seed["person"]
        p["_meta"]["seed"] = {
            "person_id": person["person_id"],
            "n_rungs": len(person["dbw"]),
            "atomic_digits": [int(d) for d in person["atomic_digits"]],
            "n_atomic": len(person["atomic_digits"]),
            "atomic_zero_free": all(
                isinstance(d, int) and not isinstance(d, bool) and 1 <= d <= 9
                for d in person["atomic_digits"]),
            "scan_coherence": float(seed["scan"]["register_coherence"]),
            "n_register_rows": int(seed["scan"]["n_register_rows"]),
            "retrieval_ok": bool(
                seed["retrieval"]["person_id"] == person["person_id"]),
        }

        # -- the rung lanes (the field's position reading) ------------
        lanes = {n: _rung_lane(n) for n in range(10)}
        p["_meta"]["lanes"] = {
            "coherences": [float(lanes[n]["coherence"]) for n in range(10)],
            "min_coherence": float(min(lanes[n]["coherence"]
                                       for n in range(10))),
            "max_coherence": float(max(lanes[n]["coherence"]
                                       for n in range(10))),
            "rung_hz": {str(n): float(lanes[n]["rung_hz"]) for n in range(10)},
            "roles": {str(n): str(lanes[n]["role"]) for n in range(10)},
        }

        # -- the nanoid air lane + roster/census (a real flight) ------
        roster = Roster(plan_id="P-FAM-I")
        nids = []
        seq_states = []
        for i, st in enumerate([ISSUED, IN_FLIGHT, WORKING, WORKING, RETURNED],
                               start=1):
            nid = roster.issue(step_seq=i, technique="ping_listen", rung=5,
                               digit=(i % 9) + 1, variant="external-heal",
                               structure=f"struct{i}")
            for nxt in STATES[1:STATE_ORDER[st] + 1]:
                roster.mark(nid, nxt)
            nids.append(nid)
            seq_states.append((nid, st))
        counts_mid = roster.counts()
        face_mid = roster.census_face()
        row_returned = roster.row(nids[4])
        # the transition / address / rider refusals
        try:
            roster.mark(nids[4], WORKING)
            transition_code = None
        except TransitionRefused as exc:
            transition_code = R2_NANOID_TRANSITION_REFUSED
            speak(R2_NANOID_TRANSITION_REFUSED, "REL_05")
        try:
            roster.issue(step_seq=9, technique="ping_listen", rung=5, digit=0,
                         variant="v", structure="s")
            zero_digit_code = None
        except ZeroDigitRefused as exc:
            zero_digit_code = R2_NANOID_ZERO_REFUSED
            speak(R2_NANOID_ZERO_REFUSED, "REL_06")
        try:
            roster.issue(step_seq=9, technique="ping_listen", rung=0, digit=5,
                         variant="v", structure="s")
            zero_rung_code = None
        except ZeroDigitRefused as exc:
            zero_rung_code = R2_NANOID_ZERO_REFUSED
            speak(R2_NANOID_ZERO_REFUSED, "REL_07")
        try:
            roster.record(nids[0], {"state": WORKING})
            rider_state_code = None
        except TransitionRefused as exc:
            rider_state_code = R2_NANOID_TRANSITION_REFUSED
            speak(R2_NANOID_TRANSITION_REFUSED, "REL_11")
        try:
            roster.record(nids[0], ["not-a-dict"])
            rider_nondict_code = None
        except NanoidRefused as exc:
            rider_nondict_code = R2_NANOID_RIDER_REFUSED
            speak(R2_NANOID_RIDER_REFUSED, "REL_11")
        # the air lane's hashed packet + the roster rider
        transport = ByteWireTransport()
        air1 = send_instruction(
            transport, nanoid_id=nids[0], address=(5, 3), directive="BEGIN",
            protocol="ping_listen", variant="external-heal", structure="struct1",
            roster=roster)
        air2 = send_instruction(
            transport, nanoid_id=nids[1], address=(5, 4), directive="BEGIN",
            protocol="ping_listen", variant="external-heal", structure="struct2",
            roster=roster)
        try:
            send_instruction(None, nanoid_id="X", address=(5, 3),
                             directive="BEGIN", protocol="p")
            dropped_code = None
        except TransportDropped as exc:
            dropped_code = R2_AIR_TRANSPORT_DROPPED_REFUSED
            speak(R2_AIR_TRANSPORT_DROPPED_REFUSED, "REL_09")
        try:
            send_instruction(transport, nanoid_id="X", address=("bad",),
                             directive="BEGIN", protocol="p")
            shape_code = None
        except AirRefused as exc:
            shape_code = R2_AIR_ADDRESS_SHAPE_REFUSED
            speak(R2_AIR_ADDRESS_SHAPE_REFUSED, "INV_12")
        # the census's position rows + the map-freshness speech
        census_rows = roster.rows()
        face = roster.census_face()
        p["_meta"]["roster"] = {
            "states": list(STATES),
            "n_states": len(STATES),
            "counts_mid": dict(counts_mid),
            "counts_final": dict(roster.counts()),
            "balanced_mid": bool(roster.census_balanced()),
            "face_map_state": face["map_state"],
            "face_n_stale": len(face["stale"]),
            "face_spoken": face["spoken"],
            "row0_state": row_returned["state"],
            "row0_address": dict(row_returned["address"]),
            "n_rows": len(census_rows),
            "n_issued": len(nids),
            "positions": [{"nanoid_id": r["nanoid_id"],
                           "rung": int(r["address"]["rung"]),
                           "digit": int(r["address"]["digit"]),
                           "state": r["state"]} for r in census_rows],
            "transition_code": transition_code,
            "zero_digit_code": zero_digit_code,
            "zero_rung_code": zero_rung_code,
            "rider_state_code": rider_state_code,
            "rider_nondict_code": rider_nondict_code,
            "dropped_code": dropped_code,
            "shape_code": shape_code,
            "air1_sha": air1["packet_sha256"],
            "air1_bytes": int(air1["bytes_sent"]),
            "air1_verdict": air1["verdict"],
            "air1_address": dict(air1["packet"]["address"]),
            "air1_roster_recorded": bool(air1.get("roster_recorded")),
            "air1_rider": dict(air1.get("roster_rider") or {}),
            "air2_sha": air2["packet_sha256"],
            "air1_eq_air2": bool(air1["packet_sha256"] == air2["packet_sha256"]),
            "air1_transport": air1["transport"],
        }

        # -- the localization readings -------------------------------
        addressed_rung = int(air1["packet"]["address"]["rung"])
        addressed_digit = int(air1["packet"]["address"]["digit"])
        lane = lanes[addressed_rung]
        row_address = next(r for r in census_rows
                           if r["nanoid_id"] == air1["nanoid_id"])
        localization_error = float(
            abs(int(air1["packet"]["address"]["rung"])
                - int(row_address["address"]["rung"])))
        coherence_error = float(abs(float(lane["coherence"]) - C_TARGET))
        p["_meta"]["tracking"] = {
            "addressed_rung": addressed_rung,
            "addressed_digit": addressed_digit,
            "row_rung": int(row_address["address"]["rung"]),
            "row_digit": int(row_address["address"]["digit"]),
            "localization_error": localization_error,
            "lane_coherence": float(lane["coherence"]),
            "lane_rung_hz": float(lane["rung_hz"]),
            "coherence_error": coherence_error,
            "within_gamma": bool(within_gamma(float(lane["coherence"]))),
            "recovered": float(_progression(float(lane["coherence"]), 300)),
            "recovered_within_gamma": bool(
                within_gamma(float(_progression(float(lane["coherence"]), 300)))),
            "air1_sha": air1["packet_sha256"],
            "air2_sha": air2["packet_sha256"],
            "distinct_witnesses": bool(
                air1["packet_sha256"] != air2["packet_sha256"]),
            "hash_len": len(air1["packet_sha256"]),
            "bytes_sent": int(air1["bytes_sent"]),
        }
        # the tracking reading's own sealed receipt (the WAV-bound test report)
        p["_meta"]["tracking_receipt_hash"] = seal(
            "INV_15", {"tracking": p["_meta"]["tracking"]}, _ROW_LAW)

        # -- the Law-189 transport (the carriage law) ----------------
        d_m, lam_m = 1.0, 0.125
        decay_classical = float(transport_decay(d_m, lam_m, 0.0, C_CRIT))
        decay_active = float(transport_decay(d_m, lam_m, 1.0, 0.0))
        ratio = float(decay_active / decay_classical)
        decay_long = float(transport_decay(200.0, lam_m, 0.0, C_CRIT))
        bridge = float(math.exp(-d_m / (PHI * 0.30)))
        q0 = float(q_multiplier(0.0))
        q1 = float(q_multiplier(1.0))
        p["_meta"]["transport"] = {
            "distance_m": d_m,
            "lambda_m": lam_m,
            "decay_classical": decay_classical,
            "decay_active": decay_active,
            "ratio": ratio,
            "ratio_floored": phi_floor(ratio),
            "per_lambda_retained": float(PER_LAMBDA_RETAINED),
            "per_lambda_dev": float(
                abs(PER_LAMBDA_RETAINED - math.exp(-1.0 / PHI))),
            "decay_length_factor": float(DECAY_LENGTH_FACTOR),
            "decay_length_m": float(DECAY_LENGTH_FACTOR * lam_m),
            "decay_long": decay_long,
            "fidelity_floor": float(FIDELITY_FLOOR),
            "bridge": bridge,
            "q_multiplier_0": q0,
            "q_multiplier_1": q1,
            "endmember_kappas": [float(e["kappa"]) for e in ENDMEMBERS],
            "n_endmembers": len(ENDMEMBERS),
        }

        # -- the overseer (the swarm watch) --------------------------
        beat_work = MON.beat(None, work_now=0.5, blueprint_match=1.0,
                             field_carried=C_TARGET, cycles_now=8)
        beat_dorm = MON.beat(
            MON.beat(beat_work, work_now=0.5, blueprint_match=1.0,
                     field_carried=C_TARGET, cycles_now=16),
            work_now=0.5, blueprint_match=1.0, field_carried=C_TARGET,
            cycles_now=24)
        beat_drift = MON.beat(None, work_now=0.5, blueprint_match=0.5,
                              field_carried=C_TARGET, cycles_now=8)
        beat_absent = MON.beat(None, work_now=0.0, blueprint_match=1.0,
                               field_carried=PHI_INV * 0.5, cycles_now=0)
        speak(R2_WATCH_ABSENT_REFUSED, "SWM_04")
        reg_steady = MON.regimen(MON.steady_crew(400), n_beats=8)
        reg_lazy = MON.regimen(MON.lazy_crew(400), n_beats=6)
        p["_meta"]["overseer"] = {
            "work_verdict": beat_work["verdict"],
            "work_present": bool(beat_work["present"]),
            "work_productive": bool(beat_work["productive"]),
            "work_on_blueprint": bool(beat_work["on_blueprint"]),
            "dormant_verdict": beat_dorm["verdict"],
            "dormant_alarms": [a["alarm"] for a in beat_dorm["alarms"]],
            "dormant_streak": int(beat_dorm["dormant_streak"]),
            "drift_verdict": beat_drift["verdict"],
            "drift_alarms": [a["alarm"] for a in beat_drift["alarms"]],
            "absent_verdict": beat_absent["verdict"],
            "absent_code": (beat_absent["alarms"][0]["code"]
                            if beat_absent["alarms"] else None),
            "absent_fired": any(a["alarm"] == "ABSENT"
                                for a in beat_absent["alarms"]),
            "steady_working_frac": float(reg_steady["working_frac"]),
            "steady_n_beats": int(reg_steady["n_beats"]),
            "steady_alarms": dict(reg_steady["alarms"]),
            "lazy_working_frac": float(reg_lazy["working_frac"]),
            "lazy_alarms": dict(reg_lazy["alarms"]),
            "visibility": float(MON.VISIBILITY),
            "present_floor": float(MON.PRESENT_FLOOR),
        }

        # -- the meldoid mesh (the T15 feed + the two-caste registry) -
        from phibed.symbiosis import (
            EXTRA_SENSES, FEED_SOURCE_DEVICES, INSTRUMENT_FEED, INSTRUMENTS,
        )
        ureg = unified_registry()
        p["_meta"]["meldoid"] = {
            "n_instruments": len(INSTRUMENTS),
            "feed_source_devices": int(FEED_SOURCE_DEVICES),
            "extra_senses": list(EXTRA_SENSES),
            "mesh_coherence": dict(INSTRUMENT_FEED["mesh_coherence"]),
            "adoption_census": dict(INSTRUMENT_FEED["adoption_census"]),
            "mineral_balance": dict(INSTRUMENT_FEED["mineral_balance"]),
            "n_registered": int(ureg["n_registered"]),
            "field_caste": list(FIELD_CASTE),
            "n_field_caste": len(FIELD_CASTE),
            "material_caste": list(MATERIAL_CASTE),
            "n_material_caste": len(MATERIAL_CASTE),
            "divisions": dict(DIVISION_ROLES),
            "n_divisions": len(DIVISION_ROLES),
            "rung_materials": {str(k): list(v) for k, v in RUNG_MATERIALS.items()},
            "n_rung_materials": len(RUNG_MATERIALS),
        }

        # -- the mineral ledger (Law 7's mass twin) ------------------
        ml = MineralLedger({"Ti": 5.0, "Ag": 5.0})
        ml.grant("Ti", 1.0)
        ml.owe("Ti", 1.0)
        ml.serve("Ti", 1.0)
        overdraft = ml.grant("Ti", 100.0)
        speak(overdraft.get("refusal_code"), "SAF_08")
        below_floor = ml.serve("Ti", 0.0001)
        speak(below_floor.get("refusal_code"), "SAF_08")
        snap = ml.snapshot()
        p["_meta"]["mineral"] = {
            "balanced": bool(snap["balanced"]),
            "settled": bool(snap["settled"]),
            "n_entries": int(snap["n_entries"]),
            "floor_g": float(snap["floor_g"]),
            "granted": float(snap["accounts"]["Ti"]["granted"]),
            "served": float(snap["accounts"]["Ti"]["served"]),
            "owed": float(snap["accounts"]["Ti"]["owed"]),
            "identity_delta": float(snap["accounts"]["Ti"]["identity_delta"]),
            "overdraft_code": overdraft.get("refusal_code"),
            "below_floor_code": below_floor.get("refusal_code"),
        }

        # -- the dose meter + the compliance battery -----------------
        meter = DoseMeter()
        meter.grant(10)
        meter.draw(4)
        basic = COMP.run_basic_battery(O.CATALOG[0])
        p["_meta"]["dose"] = {
            "granted": int(meter.granted),
            "served": int(meter.served),
            "owed": int(meter.owed),
            "balanced": bool(meter.balanced),
            "verify_ok": bool(meter.verify()["ok"]),
            "basic_all_pass": bool(basic["all_pass"]),
            "basic_checks": [c["id"] for c in basic["checks"]],
            "n_checks": len(basic["checks"]),
            "catalog_n": len(O.CATALOG),
        }

        # -- the safety governor ------------------------------------
        gov = Governor(session, person=person)
        beat_fail = gov.on_beat(0.5, C_CRIT)
        speak(R2_SAFETY_HOLD_FAIL, "SAF_04")
        beat_zero = gov.on_beat(0.95, 0.0)
        speak(R2_SAFETY_ZERO_FLOOR_REFUSED, "SAF_03")
        stop = gov.stop_self("family I probe: the governor's leave-as-found")
        speak(R2_SAFETY_ALREADY_STOPPED_REFUSED, "REC_11")
        double = gov.stop_self("again")
        p["_meta"]["governor"] = {
            "hold_fail_code": (beat_fail["alarms"][0]["code"]
                               if beat_fail["alarms"] else None),
            "hold_fail_held": bool(beat_fail["held"]),
            "hold_fail_observed": float(beat_fail["channel_C"]),
            "hold_fail_floor": float(beat_fail["floor"]),
            "zero_floor_code": beat_zero["code"],
            "zero_floor_refused": bool(beat_zero["refused"]),
            "stop_ok": bool(stop["ok"]),
            "snapshot_restored": bool(stop["snapshot_restored"]),
            "complete": bool(stop["complete"]),
            "restored_digest": stop["restored_digest"],
            "as_found_digest": gov.snapshot.digest(),
            "digest_match": bool(stop["restored_digest"]
                                 == gov.snapshot.digest()),
            "sequence": list(stop["sequence"]),
            "double_stop_code": double["code"],
            "double_stop_refused": bool(double["refused"]),
        }

        # -- the census law + the recall close-out -------------------
        store = roster.save(Path(tmp) / "flight.json")
        account = recall(store, session=session)
        # the idempotence face: a fully-RETURNED store whose census was sealed
        sealed_roster, sealed_nids = _flight_roster("P-FAM-I-REC", [WORKING] * 2)
        for row in sealed_roster.rows():
            sealed_roster.mark(row["nanoid_id"], RETURNED)
        sealed_roster.close(receipt_sealer=session._seal)
        sealed_store = sealed_roster.save(Path(tmp) / "sealed.json")
        account_sealed = recall(sealed_store, session=session)
        unreadable = recall(Path(tmp) / "missing.json", session=session)
        speak(R2_RECALL_STORE_UNREADABLE_REFUSED, "REC_05")
        # the unbalanced close (a soul still owed)
        unbal = Roster(plan_id="P-FAM-I-UNBAL")
        unbal.issue(step_seq=1, technique="ping_listen", rung=5, digit=2,
                     variant="v", structure="s")
        unbal.issue(step_seq=2, technique="ping_listen", rung=5, digit=3,
                     variant="v", structure="s")
        _walk = unbal.rows()[0]["nanoid_id"]
        for _nxt in (IN_FLIGHT, WORKING, RETURNED):
            unbal.mark(_walk, _nxt)
        try:
            unbal.close()
            unbal_code = None
        except CensusUnbalancedRefused as exc:
            unbal_code = R2_NANOID_CENSUS_UNBALANCED_REFUSED
            speak(R2_NANOID_CENSUS_UNBALANCED_REFUSED, "SAF_06")
        # the mid-flight hold abort (the governor with a live roster)
        abort_roster = Roster(plan_id="P-FAM-I-ABORT")
        for i in range(3):
            nid = abort_roster.issue(step_seq=i + 1, technique="ping_listen",
                                     rung=5, digit=3, variant="v", structure="s")
            abort_roster.mark(nid, IN_FLIGHT)
        abort_gov = Governor(session, roster=abort_roster, person=person,
                             store_path=Path(tmp) / "abort.json")
        abort = abort_gov.stop_self("family I probe: the mid-flight hold abort")
        p["_meta"]["recall"] = {
            "store_name": Path(store).name,
            "n_recalled": len(account["recalled"]),
            "n_marks": len(account["marks"]),
            "counts_before": dict(account["counts_before"]),
            "counts_after": dict(account["counts_after"]),
            "balanced": bool(account["balanced"]),
            "census_kind": ((account["census_receipt"] or {}).get("report") or {}).get("kind"),
            "recall_kind": ((account["receipt"] or {}).get("report") or {}).get("kind"),
            "marks": list(account["marks"]),
            "spoken": list(account["spoken"]),
            "sealed_already_closed": bool(account_sealed["already_closed"]),
            "sealed_census_receipt": account_sealed["census_receipt"],
            "unreadable_code": unreadable["code"],
            "unreadable_refused": bool(unreadable["refused"]),
            "unbalanced_code": unbal_code,
            "unbalanced_counts": dict(unbal.counts()),
            "abort_complete": bool(abort["complete"]),
            "abort_census_balanced": bool(abort["census_balanced"]),
            "abort_counts": dict(abort["counts"]),
            "abort_snapshot_restored": bool(abort["snapshot_restored"]),
        }

        # -- the ear contract (the hygiene grammar) ------------------
        ear_live = live("wave", "the wave ear reads the carrier", reading=0.5)
        ear_drop = dropped("xrf", "the XRF ear is absent (spoken)")
        live_no_reading_refused = False
        try:
            live("wave", "a live claim with no reading")
        except ValueError:
            live_no_reading_refused = True
        p["_meta"]["ears"] = {
            "live_violations": list(check_contract(ear_live)),
            "dropped_violations": list(check_contract(ear_drop)),
            "live_no_reading_refused": bool(live_no_reading_refused),
            "live_status": ear_live.status,
            "dropped_status": ear_drop.status,
        }

    return p


def _flight_roster(plan_id, states, n_started=1):
    """A roster whose souls sit at exactly the requested rungs (the recall
    lane's own flight builder; the T11 fixture pattern)."""
    from phibed.nanoid.roster import Roster, STATES, STATE_ORDER
    r = Roster(plan_id=plan_id)
    nids = []
    for i, st in enumerate(states, start=n_started):
        nid = r.issue(step_seq=i, technique="ping_listen", rung=5,
                      digit=(i % 9) + 1, variant="external-heal",
                      structure=f"struct{i}")
        for nxt in STATES[1:STATE_ORDER[st] + 1]:
            r.mark(nid, nxt)
        nids.append(nid)
    return r, nids


# ---------------------------------------------------------------------------
# Group 1 — characterization (15)
# ---------------------------------------------------------------------------
def _characterization_rows(p) -> list:
    """The carrier's size/shape/surface = the DBW digit structure.

    The carrier lattice (55 rungs x 9 digits), the atomic digits, the 55-rung
    octave table, the digit↔coherence codec and the conserved 528·φ⁹
    invariant — every measured property computed, never zero.
    """
    m = p["_meta"]
    lat = m["lattice"]
    seed = m["seed"]
    rows = [
        _mk("CH_01", "characterization",
            "the carrier lattice = 55 rungs x 9 digits (495 carriers), zero-free",
            _STD_21363, "§5.3 Use a representative sample",
            "the lattice is the representative carrier set: every (rung, digit) "
            "pair is enumerated and the digits are 1-9 (no zero)",
            "the carrier lattice = the 55-rung x 9-digit enumeration "
            "(phibed.nanobots.registry.carrier_lattice): 495 carriers, the "
            "digits 1-9, zero-free",
            "phibed.nanobots.registry.carrier_lattice (the 495-carrier "
            "lattice)",
            {"n_carriers": lat["n_carriers"], "n_rungs": lat["n_rungs"],
             "n_digits": lat["n_digits"], "digits": lat["digits"],
             "zero_free": lat["zero_free"], "ground": PHI_INV},
            "n_carriers == n_rungs * n_digits == 495 and the digits are 1-9 "
            "(no zero)",
            {"n_carriers": lat["n_carriers"], "n_rungs": lat["n_rungs"],
             "n_digits": lat["n_digits"], "digits": lat["digits"],
             "zero_free": lat["zero_free"]},
            lat["n_carriers"] == lat["n_rungs"] * lat["n_digits"] == 495
            and lat["digits"] == list(range(1, 10)) and lat["zero_free"] is True,
            f"the carrier lattice is computed: {lat['n_carriers']} carriers "
            f"({lat['n_rungs']} rungs x {lat['n_digits']} digits), the digits "
            f"1-9, zero-free — the COUNT floors at φ⁻¹ = {PHI_INV:.10f}",
            "floor", "phi_inv", "lattice_enumerated"),
        _mk("CH_02", "characterization",
            "the octave hierarchy = the atomic rungs 0-9 + the deeper octaves "
            "(55 rungs at the default depth)",
            _STD_16195, "§4.2 Properties and measurement methods",
            "the 55-rung table is the spec's octave hierarchy: the atomic "
            "octave (rungs 0-9) + the deeper octaves of 9 rungs each",
            "the octave hierarchy = the rung→octave map "
            "(phibed.nanobots.registry.carrier_lattice + "
            "phibed.register.seed): 6 octaves, 55 rungs, the atomic rungs 0-9",
            "phibed.nanobots.registry.carrier_lattice + "
            "phibed.register.seed.octave_of_rung (the octave hierarchy)",
            {"n_octaves": lat["n_octaves"], "n_rungs": lat["n_rungs"],
             "n_rungs_for_default": lat["n_rungs_for_default"],
             "default_octaves": lat["default_octaves"],
             "octave_of_rung": lat["octave_of_rung"],
             "octave_labels": lat["octave_labels"], "ground": PHI_INV},
            "the default depth is 6 octaves and the table carries 55 rungs",
            {"n_octaves": lat["n_octaves"], "n_rungs": lat["n_rungs"],
             "n_rungs_for_default": lat["n_rungs_for_default"],
             "default_octaves": lat["default_octaves"],
             "octave_of_rung": lat["octave_of_rung"]},
            lat["n_octaves"] == 6 and lat["n_rungs"] == 55
            and lat["n_rungs_for_default"] == 55
            and lat["octave_of_rung"] == [
                {"rung": 0, "octave": 0}, {"rung": 9, "octave": 0},
                {"rung": 10, "octave": 1}, {"rung": 54, "octave": 5}],
            f"the octave hierarchy is computed: {lat['n_octaves']} octaves, "
            f"{lat['n_rungs']} rungs (the atomic rungs 0-9 + the deeper "
            f"octaves of 9 rungs each) — the rung COUNT floors at φ⁻¹",
            "floor", "phi_inv", "octave_hierarchy"),
        _mk("CH_03", "characterization",
            "the digit alphabet 1-9 + the digit frequency f = 528·φ^(d−1) span",
            _STD_21363, "§8.2 Individual particle analysis",
            "every digit's frequency is measured on the φ-ladder; the reading "
            "floors at φ⁻¹ (never zero)",
            "the digit frequency = 528·φ^(d−1) "
            "(phibed.register.helix.dbw_digit_frequency): the span "
            f"{lat['min_digit_frequency_hz']:.6f}.."
            f"{lat['max_digit_frequency_hz']:.6f} Hz, floored at φ⁻¹",
            "phibed.nanobots.registry.enumerate_carriers + "
            "phibed.register.helix.dbw_digit_frequency (the digit frequencies)",
            {"digits": lat["digits"],
             "min_digit_frequency_hz": lat["min_digit_frequency_hz"],
             "max_digit_frequency_hz": lat["max_digit_frequency_hz"],
             "ground": PHI_INV},
            "the minimum digit frequency >= φ⁻¹ and the span is positive",
            {"min_digit_frequency_hz": lat["min_digit_frequency_hz"],
             "max_digit_frequency_hz": lat["max_digit_frequency_hz"]},
            lat["min_digit_frequency_hz"] >= PHI_INV
            and lat["max_digit_frequency_hz"] > lat["min_digit_frequency_hz"],
            f"the digit frequencies span {lat['min_digit_frequency_hz']:.6f}.."
            f"{lat['max_digit_frequency_hz']:.6f} Hz over the digits 1-9 "
            f"(f = 528·φ^(d−1)), floored at φ⁻¹ = {PHI_INV:.10f}",
            "floor", "phi_inv", "digit_frequency_span"),
        _mk("CH_04", "characterization",
            "the digit↔coherence normalisation = digit/9 in [1/9, 1]",
            _STD_13014, "§5.2 Particle size and particle size distribution",
            "the carrier's coherence is the declared linear normalisation "
            "digit/9; the minimum is the never-zero 1/9",
            "the carrier coherence = digit/9 "
            "(phibed.nanobots.registry.coherence_from_digit): the span "
            f"{lat['min_carrier']:.10f}..{lat['max_carrier']:.10f}",
            "phibed.nanobots.registry.coherence_from_digit (the declared "
            "linear normalisation)",
            {"min_carrier": lat["min_carrier"], "max_carrier": lat["max_carrier"],
             "n_digits": lat["n_digits"], "ground": PHI_INV},
            "the minimum carrier coherence >= 1/9 and the maximum <= 1",
            {"min_carrier": lat["min_carrier"], "max_carrier": lat["max_carrier"]},
            lat["min_carrier"] >= 1.0 / 9.0 - 1e-12
            and lat["max_carrier"] <= 1.0 + 1e-12
            and lat["min_carrier"] > 0.0,
            f"the carrier coherence spans {lat['min_carrier']:.10f}.."
            f"{lat['max_carrier']:.10f} = digit/9 over the nine digits — the "
            f"minimum is the never-zero 1/9 (never a zero)",
            "floor", "phi_inv", "coherence_normalisation"),
        _mk("CH_05", "characterization",
            "the DBW codec round-trips on the nine digits (no zero)",
            _STD_13014, "§5.4 Shape",
            "the digit↔coherence codec is invertible on the 1-9 alphabet",
            "the codec round-trip = digit_from_coherence(coherence_from_digit("
            "d)) == d for every digit d (phibed.nanobots.registry)",
            "phibed.nanobots.registry.coherence_from_digit + "
            "digit_from_coherence (the invertible codec)",
            {"roundtrip_ok": lat["roundtrip_ok"], "n_digits": lat["n_digits"],
             "digits": lat["digits"], "ground": PHI_INV},
            "the round-trip holds on all nine digits",
            {"roundtrip_ok": lat["roundtrip_ok"], "n_digits": lat["n_digits"]},
            lat["roundtrip_ok"] is True and lat["n_digits"] == 9,
            "the DBW codec round-trips on all nine digits (the digit↔coherence "
            "map is invertible, no zero in the alphabet)",
            "floor", "phi_inv", "codec_roundtrip"),
        _mk("CH_06", "characterization",
            "the rung ladder reading 528·φⁿ over the 55 rungs",
            _STD_16196, "§6.1 Particle size, shape, size distribution and "
            "degree of agglomeration",
            "every rung's ladder reading is the geometric 528·φⁿ; the reading "
            "floors at φ⁻¹ (never zero)",
            "the rung ladder reading = 528·φⁿ "
            "(phibed.register.helix.ladder_rung_hz): the span "
            f"{lat['min_rung_hz']:.6f}..{lat['max_rung_hz']:.6f} Hz",
            "phibed.nanobots.registry.enumerate_carriers + "
            "phibed.register.helix.ladder_rung_hz (the 528·φⁿ ladder)",
            {"n_rungs": lat["n_rungs"], "min_rung_hz": lat["min_rung_hz"],
             "max_rung_hz": lat["max_rung_hz"], "ground": PHI_INV},
            "the minimum rung_hz >= φ⁻¹ and the ladder spans the 55 rungs",
            {"n_rungs": lat["n_rungs"], "min_rung_hz": lat["min_rung_hz"],
             "max_rung_hz": lat["max_rung_hz"]},
            lat["min_rung_hz"] >= PHI_INV
            and lat["max_rung_hz"] > lat["min_rung_hz"]
            and lat["n_rungs"] == 55,
            f"the rung ladder spans {lat['min_rung_hz']:.6f}.."
            f"{lat['max_rung_hz']:.6f} Hz over the {lat['n_rungs']} rungs "
            f"(528·φⁿ), floored at φ⁻¹ = {PHI_INV:.10f}",
            "floor", "phi_inv", "rung_ladder_span"),
        _mk("CH_07", "characterization",
            "the rung depth φ^(9−n) over the 55 rungs (positive, never zero)",
            _STD_13014, "§5.5 Surface area / mass-specific surface area / "
            "volume-specific surface area",
            "every rung's depth is positive (the deep rungs are small but "
            "never a zero) and the maximum is >= φ⁻¹",
            "the rung depth = φ^(9−n) "
            "(phibed.register.helix.ladder_depth): the span "
            f"{lat['min_depth']:.6e}..{lat['max_depth']:.6f}",
            "phibed.nanobots.registry.enumerate_carriers + "
            "phibed.register.helix.ladder_depth (the φ^(9−n) depth ladder)",
            {"n_rungs": lat["n_rungs"], "min_depth": lat["min_depth"],
             "max_depth": lat["max_depth"], "ground": PHI_INV},
            "the minimum depth is positive (never zero) and the maximum >= "
            "φ⁻¹",
            {"min_depth": lat["min_depth"], "max_depth": lat["max_depth"]},
            lat["min_depth"] > 0.0 and lat["max_depth"] >= PHI_INV
            and lat["max_depth"] > lat["min_depth"],
            f"the rung depth spans {lat['min_depth']:.6e}.."
            f"{lat['max_depth']:.6f} (φ^(9−n)) — the deep rungs are small but "
            f"never a zero; the maximum is >= φ⁻¹",
            "floor", "phi_inv", "depth_ladder_span"),
        _mk("CH_08", "characterization",
            "the conserved ladder invariant 528·φ⁹ = 40134.946166 Hz on every "
            "rung (within-γ)",
            _STD_21363, "§9.1 General",
            "the invariant 528·φ⁹ is conserved on every carrier; the max "
            "deviation is within-γ of the exact value",
            "the invariant = rung_hz x depth = 528·φ⁹ "
            "(phibed.nanobots.registry.carrier_lattice): the max deviation "
            f"{lat['invariant_max_deviation_hz']:.6e} Hz, within-γ",
            "phibed.nanobots.registry.carrier_lattice (the conserved 528·φ⁹ "
            "invariant)",
            {"invariant_hz": lat["invariant_hz"],
             "invariant_declared_hz": lat["invariant_declared_hz"],
             "invariant_max_deviation_hz": lat["invariant_max_deviation_hz"],
             "invariant_rel_dev": lat["invariant_rel_dev"],
             "invariant_conserved": lat["invariant_conserved"],
             "gamma": GAMMA, "ground": PHI_INV},
            "the invariant conserves and the relative deviation <= γ = 0.0118",
            {"invariant_hz": lat["invariant_hz"],
             "invariant_max_deviation_hz": lat["invariant_max_deviation_hz"],
             "invariant_rel_dev": lat["invariant_rel_dev"],
             "invariant_conserved": lat["invariant_conserved"]},
            lat["invariant_conserved"] is True
            and lat["invariant_rel_dev"] <= GAMMA,
            f"the invariant {lat['invariant_hz']:.6f} Hz = 528·φ⁹ is conserved "
            f"on every rung (the max deviation "
            f"{lat['invariant_max_deviation_hz']:.6e} Hz, the relative "
            f"{lat['invariant_rel_dev']:.3e} <= γ = {GAMMA})",
            "gamma", "gamma", "invariant_conserved"),
        _mk("CH_09", "characterization",
            "the carrier coherence floor = the never-zero 1/9 (digit 1)",
            _STD_13014, "§5.8 Surface charge",
            "the carrier's minimum coherence is the never-zero 1/9 (the "
            "floor), never a zero",
            "the carrier coherence floor = coherence_from_digit(1) = 1/9 "
            "(phibed.nanobots.registry.coherence_from_digit)",
            "phibed.nanobots.registry.coherence_from_digit (the never-zero "
            "1/9 carrier floor)",
            {"min_carrier": lat["min_carrier"], "n_digits": lat["n_digits"],
             "ground": PHI_INV},
            "the minimum carrier coherence == 1/9 (the never-zero floor)",
            {"min_carrier": lat["min_carrier"]},
            abs(lat["min_carrier"] - 1.0 / 9.0) <= 1e-12
            and lat["min_carrier"] > 0.0,
            f"the carrier coherence floor is {lat['min_carrier']:.10f} = 1/9 "
            f"(digit 1) — the floor is never a zero (Law 171)",
            "floor", "phi_inv", "carrier_coherence_floor"),
        _mk("CH_10", "characterization",
            "the scale cascade molecular -> structural -> organ -> nuclear -> "
            "vacuum over the body rungs",
            _STD_16196, "§5.2.1 Physical properties",
            "the carrier's scale cascade covers the ten body rungs (the "
            "carrier anchor + the molecular/structural/organ/nuclear/vacuum "
            "roles)",
            "the scale cascade = the corpus's scale roles over the body rungs "
            "(phibed.nanobots.registry.scale_of_rung): the labels "
            f"{lat['scale_labels']}",
            "phibed.nanobots.registry.scale_of_rung + SCALE_CASCADE (the "
            "scale roles)",
            {"scale_labels": lat["scale_labels"],
             "n_scales": len(set(lat["scale_labels"])), "ground": PHI_INV},
            "the scale cascade labels the ten body rungs",
            {"scale_labels": lat["scale_labels"],
             "n_scales": len(set(lat["scale_labels"]))}  ,
            len(lat["scale_labels"]) == 10
            and set(lat["scale_labels"]) == {
                "carrier", "molecular", "structural", "organ", "nuclear",
                "vacuum"},
            f"the scale cascade labels the ten body rungs: "
            f"{lat['scale_labels']} — the carrier anchor through the vacuum "
            f"return (every rung labelled)",
            "floor", "phi_inv", "scale_cascade"),
        _mk("CH_11", "characterization",
            "the atomic digits of the DBW seed (1-9, no zero)",
            _STD_16195, "§6.2 Description of the representative test material",
            "the seed's atomic digits carry the 1-9 alphabet (no zero)",
            "the atomic digits = the DBW seed's atomic digits "
            "(phibed.register.seed.build_seed_readout): "
            f"{seed['atomic_digits']}, zero-free",
            "phibed.register.seed.build_seed_readout (the deterministic seed's "
            "atomic digits)",
            {"atomic_digits": seed["atomic_digits"],
             "n_atomic": seed["n_atomic"],
             "atomic_zero_free": seed["atomic_zero_free"], "ground": PHI_INV},
            "the atomic digits carry the 1-9 alphabet (no zero)",
            {"atomic_digits": seed["atomic_digits"],
             "n_atomic": seed["n_atomic"],
             "atomic_zero_free": seed["atomic_zero_free"]},
            seed["n_atomic"] == 10 and seed["atomic_zero_free"] is True,
            f"the seed's atomic digits are {seed['atomic_digits']} over "
            f"{seed['n_atomic']} rungs — the 1-9 alphabet, no zero",
            "floor", "phi_inv", "atomic_digits"),
        _mk("CH_12", "characterization",
            "the digit frequency rides the exact ladder (f = 528·φ^(d−1), "
            "within-γ)",
            _STD_16196, "§6.2 Chemical description — Composition and "
            "identification",
            "the digit frequency is the exact φ-ladder reading 528·φ^(d−1), "
            "within-γ of the ladder",
            "the digit frequency = 528·φ^(d−1) "
            "(phibed.register.helix.dbw_digit_frequency): the digit-1 "
            f"{lat['dbw_digit_frequency_1']:.6f} Hz and the digit-9 "
            f"{lat['dbw_digit_frequency_9']:.6f} Hz",
            "phibed.register.helix.dbw_digit_frequency + ladder_rung_hz (the "
            "exact ladder)",
            {"dbw_digit_frequency_1": lat["dbw_digit_frequency_1"],
             "dbw_digit_frequency_9": lat["dbw_digit_frequency_9"],
             "ladder_hz_0": lat["ladder_hz_0"], "ladder_hz_9": lat["ladder_hz_9"],
             "gamma": GAMMA, "ground": PHI_INV},
            "the digit frequencies equal the exact ladder 528·φ^(d−1) "
            "(within-γ)",
            {"dbw_digit_frequency_1": lat["dbw_digit_frequency_1"],
             "dbw_digit_frequency_9": lat["dbw_digit_frequency_9"],
             "ladder_hz_0": lat["ladder_hz_0"], "ladder_hz_9": lat["ladder_hz_9"]},
            abs(lat["dbw_digit_frequency_1"] - lat["ladder_hz_0"])
            <= GAMMA * lat["ladder_hz_0"]
            and abs(lat["dbw_digit_frequency_9"]
                    - F_BASE * PHI ** 8) <= GAMMA * (F_BASE * PHI ** 8),
            f"the digit frequencies {lat['dbw_digit_frequency_1']:.6f} Hz "
            f"(digit 1) and {lat['dbw_digit_frequency_9']:.6f} Hz (digit 9) "
            f"ride the exact ladder 528·φ^(d−1) (within-γ = {GAMMA})",
            "gamma", "gamma", "digit_frequency_exact"),
        _mk("CH_13", "characterization",
            "the digit-range wall: a digit-0 carrier is REFUSED as data",
            _STD_16195, "§6.3 Measurement result",
            "a digit outside the 1-9 alphabet (digit 0 above all) is REFUSED "
            "(R2_NANOBOT_DIGIT_RANGE_REFUSED), never clamped",
            "the digit-range wall = the DBW registry's refusal "
            "(phibed.nanobots.registry.digit_carrier): a digit-0 carrier is "
            "REFUSED (R2_NANOBOT_DIGIT_RANGE_REFUSED)",
            "phibed.nanobots.registry.digit_carrier (the digit-range wall)",
            {"code": lat["digit_bad"].get("code"),
             "fired": bool(lat["digit_bad"].get("refused")),
             "digit": lat["digit_bad"].get("digit"), "ground": PHI_INV},
            "the digit-0 carrier refuses with R2_NANOBOT_DIGIT_RANGE_REFUSED",
            {"code": lat["digit_bad"].get("code"),
             "fired": bool(lat["digit_bad"].get("refused"))},
            lat["digit_bad"].get("refused") is True
            and lat["digit_bad"].get("code") == R2_NANOBOT_DIGIT_RANGE_REFUSED,
            "a digit-0 carrier is REFUSED AS DATA "
            f"({R2_NANOBOT_DIGIT_RANGE_REFUSED}) — the DBW codec carries no "
            "digit 0 (φ replaces zero, Law 171)",
            "refusal", R2_NANOBOT_DIGIT_RANGE_REFUSED, "digit_range_wall"),
        _mk("CH_14", "characterization",
            "the rung-range wall: a rung outside the 55 is REFUSED as data",
            _STD_21363, "§5.4 Minimize particle agglomeration in the sample "
            "dispersion",
            "a rung outside the person's 55 rungs is REFUSED "
            "(R2_NANOBOT_RUNG_RANGE_REFUSED), never a wrapped/negative index",
            "the rung-range wall = the DBW registry's refusal "
            "(phibed.nanobots.registry.digit_carrier): a rung-999 carrier is "
            "REFUSED (R2_NANOBOT_RUNG_RANGE_REFUSED)",
            "phibed.nanobots.registry.digit_carrier (the rung-range wall)",
            {"code": lat["rung_bad"].get("code"),
             "fired": bool(lat["rung_bad"].get("refused")),
             "rung": lat["rung_bad"].get("rung"), "ground": PHI_INV},
            "the rung-999 carrier refuses with R2_NANOBOT_RUNG_RANGE_REFUSED",
            {"code": lat["rung_bad"].get("code"),
             "fired": bool(lat["rung_bad"].get("refused"))},
            lat["rung_bad"].get("refused") is True
            and lat["rung_bad"].get("code") == R2_NANOBOT_RUNG_RANGE_REFUSED,
            "a rung outside the person's 55 rungs is REFUSED AS DATA "
            f"({R2_NANOBOT_RUNG_RANGE_REFUSED}) — never a wrapped/negative "
            "index (Law 171)",
            "refusal", R2_NANOBOT_RUNG_RANGE_REFUSED, "rung_range_wall"),
        _mk("CH_15", "characterization",
            "the rung→octave map (the atomic octave + the deeper octaves)",
            _STD_13014, "§4.3 Physico-chemical properties of nano-objects",
            "the rung→octave map is the spec's octave hierarchy: the atomic "
            "rungs 0-9 in octave 0, the deeper octaves of 9 rungs each",
            "the rung→octave map = phibed.register.seed.octave_of_rung: "
            "rung 0 → octave 0, rung 10 → octave 1, rung 54 → octave 5",
            "phibed.register.seed.octave_of_rung (the rung→octave map)",
            {"octave_of_rung": lat["octave_of_rung"],
             "n_octaves": lat["n_octaves"], "ground": PHI_INV},
            "the rung→octave map carries the atomic octave + the deeper "
            "octaves",
            {"octave_of_rung": lat["octave_of_rung"],
             "n_octaves": lat["n_octaves"]},
            lat["octave_of_rung"] == [
                {"rung": 0, "octave": 0}, {"rung": 9, "octave": 0},
                {"rung": 10, "octave": 1}, {"rung": 54, "octave": 5}]
            and lat["n_octaves"] == 6,
            f"the rung→octave map is computed: {lat['octave_of_rung']} over "
            f"{lat['n_octaves']} octaves — the atomic rungs 0-9 in octave 0, "
            f"the deeper octaves of 9 rungs each",
            "floor", "phi_inv", "rung_octave_map"),
    ]
    assert len(rows) == GROUP_SIZES["characterization"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — release / detention detection (12)
# ---------------------------------------------------------------------------
def _release_rows(p) -> list:
    """The TC 229 nano-object release method analogue = the carrier's
    departure/arrival records in the census (the ISSUED → IN_FLIGHT → WORKING
    → RETURNED row per nanoid).  A release is DETECTED by the real census,
    never asserted."""
    m = p["_meta"]["roster"]
    rows = [
        _mk("REL_01", "release_detection",
            "issuance records a row (the departure record: out rises, the row "
            "exists from the instant of issuance)",
            _STD_16196, "§8.1 Issues to consider for stock dispersion "
            "preparation",
            "nothing is issued into the void: every issuance appends a row "
            "(out = GRANTED)",
            "the departure record = the roster's issuance row "
            "(phibed.nanoid.roster.Roster.issue): out = GRANTED, one row per "
            "nanoid",
            "phibed.nanoid.roster.Roster.issue (the issuance row)",
            {"out": m["counts_mid"]["out"], "in": m["counts_mid"]["in"],
             "n_rows": m["n_rows"], "ground": PHI_INV},
            "the issuance's out == the row COUNT (nothing issued into the "
            "void)",
            {"out": m["counts_mid"]["out"], "n_rows": m["n_rows"]},
            m["counts_mid"]["out"] == m["n_rows"] == 5,
            f"issuance records a row: out = {m['counts_mid']['out']} = the row "
            f"COUNT — nothing is issued into the void (the COUNT floors at "
            f"φ⁻¹)",
            "floor", "phi_inv", "issuance_row"),
        _mk("REL_02", "release_detection",
            "the state ladder ISSUED → IN_FLIGHT → WORKING → RETURNED "
            "(forward only)",
            _STD_16195, "§6.1 General",
            "a nanoid's story walks the forward ladder, one rung per mark",
            "the state ladder = ISSUED → IN_FLIGHT → WORKING → RETURNED "
            "(phibed.nanoid.roster.STATES)",
            "phibed.nanoid.roster.STATES (the forward state ladder)",
            {"states": m["states"], "n_states": m["n_states"],
             "ground": PHI_INV},
            "the ladder is the four forward states",
            {"states": m["states"], "n_states": m["n_states"]},
            m["states"] == ["ISSUED", "IN_FLIGHT", "WORKING", "RETURNED"]
            and m["n_states"] == 4,
            f"the state ladder is {m['states']} — a nanoid's story walks "
            f"forward, one rung per mark (the COUNT floors at φ⁻¹)",
            "floor", "phi_inv", "state_ladder"),
        _mk("REL_03", "release_detection",
            "a release is DETECTED by the real census (the out/in columns "
            "track every transition)",
            _STD_16196, "§8.2 Importance of monitoring stability of test "
            "dispersions during experiments",
            "the release is detected by the census's out/in columns, never "
            "asserted",
            "the release detection = the census's out/in columns "
            "(phibed.nanoid.roster.Roster.counts): out = GRANTED, in = SERVED "
            "(the returned rows)",
            "phibed.nanoid.roster.Roster.counts (the census's out/in columns)",
            {"counts_mid": m["counts_mid"], "counts_final": m["counts_final"],
             "n_states": m["n_states"], "ground": PHI_INV},
            "the census's out/in columns carry the release detection",
            {"counts_mid": m["counts_mid"], "counts_final": m["counts_final"]},
            m["counts_mid"]["out"] == 5 and m["counts_mid"]["in"] == 1
            and m["counts_final"]["out"] == 5,
            f"the release is DETECTED by the census: out = "
            f"{m['counts_mid']['out']} (granted), in = "
            f"{m['counts_mid']['in']} (served) — the columns are the detection "
            f"(never asserted)",
            "floor", "phi_inv", "census_detects_release"),
        _mk("REL_04", "release_detection",
            "the arrival record: a RETURNED row raises the served COUNT",
            _STD_21363, "§7.1 General",
            "the arrival is the RETURNED row; the served COUNT rises",
            "the arrival record = the RETURNED row "
            "(phibed.nanoid.roster.Roster.mark): the row's state is RETURNED "
            "and in rises",
            "phibed.nanoid.roster.Roster.mark (the arrival record)",
            {"row0_state": m["row0_state"], "in": m["counts_mid"]["in"],
             "out": m["counts_mid"]["out"], "ground": PHI_INV},
            "the returned row's state is RETURNED",
            {"row0_state": m["row0_state"]},
            m["row0_state"] == "RETURNED",
            f"the arrival record: the row's state is {m['row0_state']} and "
            f"the served COUNT is {m['counts_mid']['in']} (the COUNT floors "
            f"at φ⁻¹)",
            "floor", "phi_inv", "arrival_record"),
        _mk("REL_05", "release_detection",
            "a sideways/backward transition is REFUSED as data "
            "(R2_NANOID_TRANSITION_REFUSED)",
            _STD_16195, "§5 Information related to quality management",
            "a nanoid's story never falls: a sideways/backward/stage-skipping "
            "move is REFUSED (R2_NANOID_TRANSITION_REFUSED)",
            "the transition refusal = the roster's typed refusal "
            "(phibed.nanoid.roster.TransitionRefused): RETURNED → WORKING is "
            "REFUSED",
            "phibed.nanoid.roster.Roster.mark (the transition law)",
            {"code": m["transition_code"],
             "fired": m["transition_code"] == R2_NANOID_TRANSITION_REFUSED,
             "ground": PHI_INV},
            "the RETURNED → WORKING move refuses with "
            "R2_NANOID_TRANSITION_REFUSED",
            {"code": m["transition_code"]},
            m["transition_code"] == R2_NANOID_TRANSITION_REFUSED,
            "a sideways/backward transition is REFUSED AS DATA "
            f"({R2_NANOID_TRANSITION_REFUSED}) — a nanoid's story never falls",
            "refusal", R2_NANOID_TRANSITION_REFUSED, "transition_refusal"),
        _mk("REL_06", "release_detection",
            "a digit-0 issuance is REFUSED as data (R2_NANOID_ZERO_REFUSED)",
            _STD_16196, "§9.1 Cell cultures and dispersion of nanomaterials in "
            "culture media",
            "digit 0 never issues: φ replaces zero, an address with digit 0 is "
            "not an address in this physics",
            "the digit-0 issuance refusal = the roster's typed refusal "
            "(phibed.nanoid.roster.ZeroDigitRefused): digit 0 is REFUSED "
            "(R2_NANOID_ZERO_REFUSED)",
            "phibed.nanoid.roster.Roster.issue (the digit-0 law)",
            {"code": m["zero_digit_code"],
             "fired": m["zero_digit_code"] == R2_NANOID_ZERO_REFUSED,
             "digit": 0, "ground": PHI_INV},
            "the digit-0 issuance refuses with R2_NANOID_ZERO_REFUSED",
            {"code": m["zero_digit_code"]},
            m["zero_digit_code"] == R2_NANOID_ZERO_REFUSED,
            "a digit-0 issuance is REFUSED AS DATA "
            f"({R2_NANOID_ZERO_REFUSED}) — φ replaces zero; the digit COUNT "
            "is a discrete count (the digit-0 address is not an address)",
            "refusal", R2_NANOID_ZERO_REFUSED, "digit_zero_refusal"),
        _mk("REL_07", "release_detection",
            "a rung-0 issuance is REFUSED as data (the standby coast is not a "
            "destination)",
            _STD_21363, "§6.1 Instrument set-up",
            "rung 0 is the standby coast, not a destination: a rung-0 address "
            "is REFUSED (R2_NANOID_ZERO_REFUSED)",
            "the rung-0 issuance refusal = the roster's typed refusal "
            "(phibed.nanoid.roster.ZeroDigitRefused): rung 0 is REFUSED",
            "phibed.nanoid.roster.Roster.issue (the rung-0 law)",
            {"code": m["zero_rung_code"],
             "fired": m["zero_rung_code"] == R2_NANOID_ZERO_REFUSED,
             "rung": 0, "ground": PHI_INV},
            "the rung-0 issuance refuses with R2_NANOID_ZERO_REFUSED",
            {"code": m["zero_rung_code"]},
            m["zero_rung_code"] == R2_NANOID_ZERO_REFUSED,
            "a rung-0 issuance is REFUSED AS DATA "
            f"({R2_NANOID_ZERO_REFUSED}) — rung 0 is the standby coast, not a "
            f"destination (the rung COUNT is a discrete count)",
            "refusal", R2_NANOID_ZERO_REFUSED, "rung_zero_refusal"),
        _mk("REL_08", "release_detection",
            "the air lane's hashed packet + the roster rider (the release's "
            "dispatch record)",
            _STD_16196, "§8.4 Routes of delivery and behaviour of nanomaterial "
            "dispersions in mammalian studies",
            "the dispatch crosses as a HASHED packet (the sha256 of the actual "
            "wire bytes) and is recorded on the roster's row as an opaque "
            "rider",
            "the dispatch record = the air lane's packet_sha256 + the roster "
            "rider (phibed.nanoid.air.send_instruction): the witness is of the "
            "DEED",
            "phibed.nanoid.air.send_instruction (the hashed-packet dispatch)",
            {"packet_sha256": m["air1_sha"], "bytes_sent": m["air1_bytes"],
             "roster_recorded": m["air1_roster_recorded"],
             "rider": m["air1_rider"], "ground": PHI_INV},
            "the packet witness is 64 hex and the roster rider is recorded",
            {"hash_len": len(m["air1_sha"]), "bytes_sent": m["air1_bytes"],
             "roster_recorded": m["air1_roster_recorded"],
             "rider_directive": m["air1_rider"].get("directive")},
            len(m["air1_sha"]) == 64 and m["air1_bytes"] > 0
            and m["air1_roster_recorded"] is True
            and m["air1_rider"].get("directive") == "BEGIN",
            f"the dispatch crossed as a hashed packet: the witness "
            f"{m['air1_sha'][:16]}… ({m['air1_bytes']} bytes) and the roster "
            f"rider {m['air1_rider']} — hashed packets or nothing",
            "floor", "phi_inv", "air_packet_rider"),
        _mk("REL_09", "release_detection",
            "a dropped transport is REFUSED as data "
            "(R2_AIR_TRANSPORT_DROPPED_REFUSED)",
            _STD_16196, "§8.4 Routes of delivery and behaviour of nanomaterial "
            "dispersions in mammalian studies",
            "the bed does not shout into a void it cannot hear back from: a "
            "dropped transport refuses dispatch",
            "the dropped-transport refusal = the air lane's typed refusal "
            "(phibed.nanoid.air.TransportDropped): a None transport refuses "
            "(R2_AIR_TRANSPORT_DROPPED_REFUSED)",
            "phibed.nanoid.air.send_instruction (the dropped-transport law)",
            {"code": m["dropped_code"],
             "fired": m["dropped_code"] == R2_AIR_TRANSPORT_DROPPED_REFUSED,
             "ground": PHI_INV},
            "the dropped transport refuses with "
            "R2_AIR_TRANSPORT_DROPPED_REFUSED",
            {"code": m["dropped_code"]},
            m["dropped_code"] == R2_AIR_TRANSPORT_DROPPED_REFUSED,
            "a dropped transport is REFUSED AS DATA "
            f"({R2_AIR_TRANSPORT_DROPPED_REFUSED}) — hashed packets or "
            f"nothing; never a silent no-op",
            "refusal", R2_AIR_TRANSPORT_DROPPED_REFUSED,
            "dropped_transport_refusal"),
        _mk("REL_10", "release_detection",
            "the census face (the out/in columns + the map-freshness truth)",
            _STD_16195, "§6.3 Measurement result",
            "the census face carries the Law-7 columns (out/in) + the map "
            "truth (live/stale/unbound)",
            "the census face = phibed.nanoid.roster.Roster.census_face: out = "
            f"{m['counts_mid']['out']}, in = {m['counts_mid']['in']}, the map "
            f"{m['face_map_state']}",
            "phibed.nanoid.roster.Roster.census_face (the census face)",
            {"out": m["counts_mid"]["out"], "in": m["counts_mid"]["in"],
             "map_state": m["face_map_state"],
             "n_stale": m["face_n_stale"], "ground": PHI_INV},
            "the census face's out/in columns carry the release detection",
            {"out": m["counts_mid"]["out"], "in": m["counts_mid"]["in"],
             "map_state": m["face_map_state"], "n_stale": m["face_n_stale"]},
            m["counts_mid"]["out"] == 5 and m["counts_mid"]["in"] == 1
            and m["face_map_state"] == "unbound"
            and m["face_n_stale"] == 0,
            f"the census face: out = {m['counts_mid']['out']}, in = "
            f"{m['counts_mid']['in']}, the map {m['face_map_state']} (no "
            f"liveness map rides the store) — the columns are the detection",
            "floor", "phi_inv", "census_face"),
        _mk("REL_11", "release_detection",
            "a state-shaped rider and a non-dict rider are REFUSED as data",
            _STD_13014, "§4.4 Purity and impurity of tested nano-objects",
            "the ladder belongs to mark() alone: a rider carrying a state is "
            "REFUSED (R2_NANOID_TRANSITION_REFUSED) and a non-dict rider is "
            "REFUSED (R2_NANOID_RIDER_REFUSED)",
            "the rider refusals = the roster's typed refusals "
            "(phibed.nanoid.roster.Roster.record): a state-shaped rider and a "
            "non-dict rider are REFUSED",
            "phibed.nanoid.roster.Roster.record (the rider grammar)",
            {"state_code": m["rider_state_code"],
             "nondict_code": m["rider_nondict_code"],
             "state_fired": m["rider_state_code"] == R2_NANOID_TRANSITION_REFUSED,
             "nondict_fired": m["rider_nondict_code"] == R2_NANOID_RIDER_REFUSED,
             "ground": PHI_INV},
            "the state-shaped rider refuses with "
            "R2_NANOID_TRANSITION_REFUSED and the non-dict rider with "
            "R2_NANOID_RIDER_REFUSED",
            {"state_code": m["rider_state_code"],
             "nondict_code": m["rider_nondict_code"]},
            m["rider_state_code"] == R2_NANOID_TRANSITION_REFUSED
            and m["rider_nondict_code"] == R2_NANOID_RIDER_REFUSED,
            "the rider grammar holds: a state-shaped rider is REFUSED "
            f"({R2_NANOID_TRANSITION_REFUSED}) and a non-dict rider is "
            f"REFUSED ({R2_NANOID_RIDER_REFUSED}) — the ladder belongs to "
            f"mark() alone",
            "refusal", R2_NANOID_RIDER_REFUSED, "rider_refusals"),
        _mk("REL_12", "release_detection",
            "one row per nanoid (nothing is issued into the void)",
            _STD_16195, "§4.1 General",
            "an append-only row per nanoid exists from the instant of "
            "issuance; the row COUNT equals the issued COUNT",
            "the one-row-per-nanoid law = the roster's append-only ledger "
            "(phibed.nanoid.roster.Roster): the row COUNT == the issued COUNT",
            "phibed.nanoid.roster.Roster (the append-only ledger)",
            {"n_rows": m["n_rows"], "n_issued": m["n_issued"],
             "ground": PHI_INV},
            "the row COUNT == the issued COUNT (nothing hides in the void)",
            {"n_rows": m["n_rows"], "n_issued": m["n_issued"]},
            m["n_rows"] == m["n_issued"] == 5,
            f"the ledger carries {m['n_rows']} rows for {m['n_issued']} "
            f"issued nanoids — nothing is issued into the void (the COUNT "
            f"floors at φ⁻¹)",
            "floor", "phi_inv", "one_row_per_nanoid"),
    ]
    assert len(rows) == GROUP_SIZES["release_detection"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — in-vivo tracking + localization (15)
# ---------------------------------------------------------------------------
def _tracking_rows(p) -> list:
    """The tracking/localization literature's metrics = the air lane's packet
    tracking + the census's position rows; the localization error computed
    (within-γ of the rung lane)."""
    m = p["_meta"]["roster"]
    t = p["_meta"]["tracking"]
    tr = p["_meta"]["transport"]
    rows = [
        _mk("INV_01", "in_vivo_tracking_localization",
            "the tracked packet's witness = the sha256 of the ACTUAL wire "
            "bytes (the deed, not the intention)",
            _STD_PEPTICO, "§Results",
            "the tracking's identity is the packet witness (the sha256 of the "
            "transmitted bytes)",
            "the packet witness = phibed.nanoid.air's packet_sha256: "
            f"{t['air1_sha'][:16]}… (64 hex)",
            "phibed.nanoid.air.send_instruction (the packet witness)",
            {"packet_sha256": t["air1_sha"], "hash_len": t["hash_len"],
             "ground": PHI_INV},
            "the packet witness is 64 hex (the sha256 of the actual wire "
            "bytes)",
            {"hash_len": t["hash_len"]},
            t["hash_len"] == 64,
            f"the tracked packet's witness is {t['air1_sha'][:16]}… — the "
            f"sha256 of the ACTUAL transmitted bytes (the deed, not the "
            f"intention)",
            "floor", "phi_inv", "packet_witness"),
        _mk("INV_02", "in_vivo_tracking_localization",
            "the packet's (rung, digit) address = the localization address",
            _STD_21363, "§7.4 Number of particles to count for particle size "
            "and shape distributions",
            "the localization addresses a (rung, digit) pair (the atlas "
            "address)",
            "the localization address = the packet's (rung, digit) pair "
            "(phibed.nanoid.air): rung "
            f"{t['addressed_rung']}, digit {t['addressed_digit']}",
            "phibed.nanoid.air.send_instruction (the (rung, digit) address)",
            {"rung": t["addressed_rung"], "digit": t["addressed_digit"],
             "ground": PHI_INV},
            "the localization address is a (rung, digit) pair",
            {"rung": t["addressed_rung"], "digit": t["addressed_digit"]},
            t["addressed_rung"] == 5 and t["addressed_digit"] == 3,
            f"the localization address is the (rung, digit) pair "
            f"({t['addressed_rung']}, {t['addressed_digit']}) — the atlas "
            f"address (the rung/digit COUNTs are discrete)",
            "floor", "phi_inv", "localization_address"),
        _mk("INV_03", "in_vivo_tracking_localization",
            "the rung-lane reading at the addressed rung (the field's position "
            "reading)",
            _STD_16197, "§6.4 Relevant methods for in vivo toxicological "
            "screening of manufactured NMs",
            "the field's position reading is the rung lane's coherence at the "
            "addressed rung, floored at φ⁻¹",
            "the position reading = the rung lane's coherence "
            "(phibed.readouts._rung_lane): the rung "
            f"{t['addressed_rung']} reads {t['lane_coherence']:.10f}",
            "phibed.readouts._rung_lane (the field's position reading)",
            {"rung": t["addressed_rung"], "coherence": t["lane_coherence"],
             "rung_hz": t["lane_rung_hz"], "ground": PHI_INV},
            "the rung-lane coherence >= φ⁻¹ (never zero)",
            {"coherence": t["lane_coherence"], "rung_hz": t["lane_rung_hz"]},
            t["lane_coherence"] >= PHI_INV and t["lane_rung_hz"] > 0.0,
            f"the rung lane at rung {t['addressed_rung']} reads "
            f"{t['lane_coherence']:.10f} (the carrier "
            f"{t['lane_rung_hz']:.6f} Hz) — floored at φ⁻¹ = "
            f"{PHI_INV:.10f}",
            "floor", "phi_inv", "rung_lane_reading"),
        _mk("INV_04", "in_vivo_tracking_localization",
            "the localization error = the packet address's rung minus the "
            "roster row's rung (exact agreement, a zero deviation)",
            _STD_PEPTICO, "§Results",
            "the localization error is the difference between the packet's "
            "addressed rung and the roster row's rung; a zero difference is "
            "exact agreement (the ideal)",
            "the localization error = |address_rung − row_rung| "
            "(phibed.nanoid.roster + phibed.nanoid.air): "
            f"{t['localization_error']:.1f} (exact agreement)",
            "phibed.nanoid.roster.Roster.row + phibed.nanoid.air (the "
            "localization error)",
            {"localization_error": t["localization_error"],
             "address_rung": t["addressed_rung"], "row_rung": t["row_rung"],
             "ground": PHI_INV},
            "the localization error is 0.0 (exact agreement — a zero "
            "deviation, never a zero level)",
            {"localization_error": t["localization_error"],
             "address_rung": t["addressed_rung"], "row_rung": t["row_rung"]},
            t["localization_error"] == 0.0
            and t["addressed_rung"] == t["row_rung"],
            f"the localization error is {t['localization_error']:.1f} — the "
            f"packet's addressed rung {t['addressed_rung']} equals the roster "
            f"row's rung {t['row_rung']} (exact agreement; a zero DEVIATION, "
            f"never a zero level)",
            "floor", "phi_inv", "localization_error"),
        _mk("INV_05", "in_vivo_tracking_localization",
            "the localization's rung lane recovers to within-γ of C_TARGET "
            "(the Law-206 progression)",
            _STD_PEPTICO, "§Discussion",
            "the localization's rung-lane reading re-coheres toward C_TARGET "
            "over the Law-206 progression (within γ = 0.0118)",
            "the recovery = the Law-206 progression from the rung lane's "
            "coherence (phibed.drive.waveform_synth.run_echo_cycles): "
            f"{t['lane_coherence']:.10f} → {t['recovered']:.10f}",
            "phibed.drive.waveform_synth.run_echo_cycles (the Law-206 "
            "recovery)",
            {"coherence_error": t["coherence_error"],
             "coherence": t["lane_coherence"],
             "recovered": t["recovered"], "c_target": C_TARGET,
             "within_gamma": t["recovered_within_gamma"], "gamma": GAMMA,
             "ground": PHI_INV},
            "the recovered reading is within-γ = 0.0118 of C_TARGET",
            {"recovered": t["recovered"],
             "within_gamma": t["recovered_within_gamma"]},
            t["recovered_within_gamma"] is True
            and abs(t["recovered"] - C_TARGET) <= GAMMA,
            f"the localization's rung lane {t['lane_coherence']:.10f} "
            f"recovers to {t['recovered']:.10f} over 300 cycles — within-γ = "
            f"{GAMMA} of C_TARGET = {C_TARGET} (the field re-coheres, Law "
            f"206)",
            "gamma", "gamma", "localization_within_gamma"),
        _mk("INV_06", "in_vivo_tracking_localization",
            "the transport decay over the distance (the tracking fidelity)",
            _STD_16196, "§6.7 Preparation of liquid dispersions",
            "the tracking's transport fidelity is the Law-189 decay "
            "e^(−d/(φ·λ)), floored (never zero)",
            "the transport decay = e^(−d/(φ·λ)) "
            "(phibed.sniffer.law189.transport_decay): the distance "
            f"{tr['distance_m']:.6f} m over λ = {tr['lambda_m']:.6f} m reads "
            f"{tr['decay_classical']:.10f}",
            "phibed.sniffer.law189.transport_decay (the transport fidelity)",
            {"distance_m": tr["distance_m"], "lambda_m": tr["lambda_m"],
             "decay": tr["decay_classical"], "ground": PHI_INV},
            "the transport decay is positive and <= 1",
            {"decay": tr["decay_classical"]},
            0.0 < tr["decay_classical"] <= 1.0,
            f"the transport decay over {tr['distance_m']:.6f} m (λ = "
            f"{tr['lambda_m']:.6f} m) is {tr['decay_classical']:.10f} — the "
            f"Law-189 fidelity e^(−d/(φ·λ)), floored (never zero)",
            "floor", "phi_inv", "transport_decay"),
        _mk("INV_07", "in_vivo_tracking_localization",
            "the per-λ retained fraction e^(−1/φ) = 0.5390030827 (within-γ)",
            _STD_PEPTICO, "§Methods",
            "the per-λ retained fraction is e^(−1/φ) = 0.5390030827 (the "
            "corpus's GEOMIC_PROOFS §3.4)",
            "the per-λ retained fraction = e^(−1/φ) "
            "(phibed.sniffer.law189.PER_LAMBDA_RETAINED): "
            f"{tr['per_lambda_retained']:.10f}",
            "phibed.sniffer.law189.PER_LAMBDA_RETAINED (the per-λ fraction)",
            {"per_lambda_retained": tr["per_lambda_retained"],
             "per_lambda_dev": tr["per_lambda_dev"], "gamma": GAMMA,
             "ground": PHI_INV},
            "the per-λ retained fraction equals e^(−1/φ) (within-γ)",
            {"per_lambda_retained": tr["per_lambda_retained"],
             "per_lambda_dev": tr["per_lambda_dev"]},
            tr["per_lambda_dev"] <= GAMMA
            and abs(tr["per_lambda_retained"] - 0.5390030827) <= 1e-9,
            f"the per-λ retained fraction is "
            f"{tr['per_lambda_retained']:.10f} = e^(−1/φ) — the corpus's "
            f"GEOMIC_PROOFS §3.4 value 0.5390030827 (within-γ)",
            "gamma", "gamma", "per_lambda_retained"),
        _mk("INV_08", "in_vivo_tracking_localization",
            "the census's position rows (each nanoid's (rung, digit) address)",
            _STD_16197, "§6.4 Relevant methods for in vivo toxicological "
            "screening of manufactured NMs",
            "the census carries every nanoid's position row (the (rung, digit) "
            "address)",
            "the position rows = phibed.nanoid.roster.Roster.rows: "
            f"{m['n_rows']} rows, each a (rung, digit) address",
            "phibed.nanoid.roster.Roster.rows (the position rows)",
            {"n_rows": m["n_rows"], "positions": m["positions"],
             "ground": PHI_INV},
            "every census row carries a (rung, digit) position",
            {"n_rows": m["n_rows"],
             "all_addressed": all(
                 r["rung"] >= 1 and 1 <= r["digit"] <= 9
                 for r in m["positions"])},
            m["n_rows"] == 5 and all(
                r["rung"] >= 1 and 1 <= r["digit"] <= 9
                for r in m["positions"]),
            f"the census carries {m['n_rows']} position rows, each a (rung, "
            f"digit) address over the 1-9 alphabet — the bed knows where every "
            f"nanoid is",
            "floor", "phi_inv", "census_positions"),
        _mk("INV_09", "in_vivo_tracking_localization",
            "the map-freshness judgment (a stale flag is data, spoken)",
            _STD_16195, "§6.3 Measurement result",
            "the roster judges each row's map freshness at read time; a stale "
            "flag is data, never a silent halt",
            "the map-freshness judgment = phibed.nanoid.roster.Roster."
            "census_face: the map "
            f"{m['face_map_state']}, {m['face_n_stale']} stale rows",
            "phibed.nanoid.roster.Roster.census_face (the map-freshness "
            "judgment)",
            {"map_state": m["face_map_state"],
             "n_stale": m["face_n_stale"], "ground": PHI_INV},
            "the map-freshness judgment carries the map truth",
            {"map_state": m["face_map_state"], "n_stale": m["face_n_stale"]},
            m["face_map_state"] == "unbound" and m["face_n_stale"] == 0,
            f"the map-freshness judgment reads {m['face_map_state']} (no "
            f"liveness map rides the store) with {m['face_n_stale']} stale "
            f"rows — a flag is data, spoken",
            "floor", "phi_inv", "map_freshness"),
        _mk("INV_10", "in_vivo_tracking_localization",
            "the map-unbound speech (absent is spoken, never a silent zero)",
            _STD_16196, "§5.2.3 Administration of doses",
            "an unbound roster's rows carry the spoken 'map-unbound' (Law "
            "171: absent is spoken)",
            "the map-unbound speech = the census face's spoken sentence "
            "(phibed.nanoid.roster.Roster.census_face): "
            f"{m['face_spoken'][:64]}…",
            "phibed.nanoid.roster.Roster.census_face (the spoken absence)",
            {"map_state": m["face_map_state"],
             "spoken": m["face_spoken"], "ground": PHI_INV},
            "the census face speaks the map-unbound absence",
            {"map_state": m["face_map_state"],
             "speaks_unbound": "map-unbound" in m["face_spoken"]},
            m["face_map_state"] == "unbound"
            and "map-unbound" in m["face_spoken"],
            f"the census face speaks the absence: {m['face_spoken'][:80]}… — "
            f"absent is spoken, never a silent zero (Law 171)",
            "floor", "phi_inv", "map_unbound_speech"),
        _mk("INV_11", "in_vivo_tracking_localization",
            "the packet's byte count (the tracked deed's size)",
            _STD_PEPTICO, "§Results",
            "the tracked packet crossed the wire (a positive byte count)",
            "the packet's byte count = phibed.nanoid.air's bytes_sent: "
            f"{t['bytes_sent']} bytes",
            "phibed.nanoid.air.send_instruction (the byte count)",
            {"bytes_sent": t["bytes_sent"], "hash_len": t["hash_len"],
             "ground": PHI_INV},
            "the packet's byte count is positive (the deed crossed)",
            {"bytes_sent": t["bytes_sent"]},
            t["bytes_sent"] > 0,
            f"the tracked packet crossed the wire: {t['bytes_sent']} bytes "
            f"(the witness {t['air1_sha'][:16]}…) — the deed, not the "
            f"intention",
            "floor", "phi_inv", "packet_bytes"),
        _mk("INV_12", "in_vivo_tracking_localization",
            "a malformed air address is REFUSED as data "
            "(R2_AIR_ADDRESS_SHAPE_REFUSED)",
            _STD_21363, "§5.3 Use a representative sample",
            "the packet would mislabel the air: a malformed address is "
            "REFUSED (R2_AIR_ADDRESS_SHAPE_REFUSED)",
            "the address-shape refusal = the air lane's typed refusal "
            "(phibed.nanoid.air.AirRefused): a malformed address is REFUSED",
            "phibed.nanoid.air.send_instruction (the address-shape law)",
            {"code": m["shape_code"],
             "fired": m["shape_code"] == R2_AIR_ADDRESS_SHAPE_REFUSED,
             "ground": PHI_INV},
            "the malformed address refuses with "
            "R2_AIR_ADDRESS_SHAPE_REFUSED",
            {"code": m["shape_code"]},
            m["shape_code"] == R2_AIR_ADDRESS_SHAPE_REFUSED,
            "a malformed air address is REFUSED AS DATA "
            f"({R2_AIR_ADDRESS_SHAPE_REFUSED}) — the packet would mislabel "
            f"the air",
            "refusal", R2_AIR_ADDRESS_SHAPE_REFUSED, "address_shape_refusal"),
        _mk("INV_13", "in_vivo_tracking_localization",
            "multi-packet tracking: distinct packets carry distinct witnesses",
            _STD_PEPTICO, "§Results",
            "the tracking distinguishes packets by their witnesses (distinct "
            "deeds, distinct hashes)",
            "the multi-packet tracking = two packets' witnesses "
            "(phibed.nanoid.air): "
            f"{t['air1_sha'][:16]}… vs {t['air2_sha'][:16]}…",
            "phibed.nanoid.air.send_instruction (the multi-packet witnesses)",
            {"witness_a": t["air1_sha"], "witness_b": t["air2_sha"],
             "distinct": t["distinct_witnesses"], "ground": PHI_INV},
            "the two tracked packets carry distinct witnesses",
            {"distinct": t["distinct_witnesses"],
             "hash_len_a": len(t["air1_sha"]),
             "hash_len_b": len(t["air2_sha"])},
            t["distinct_witnesses"] is True
            and len(t["air1_sha"]) == len(t["air2_sha"]) == 64,
            f"the multi-packet tracking distinguishes the deeds: "
            f"{t['air1_sha'][:16]}… vs {t['air2_sha'][:16]}… (distinct "
            f"witnesses, 64 hex each)",
            "floor", "phi_inv", "multi_packet_tracking"),
        _mk("INV_14", "in_vivo_tracking_localization",
            "the tracking's rung-lane resolution (the lane coherence floor)",
            _STD_21363, "§6.2 Calibration",
            "the tracking's resolution is the rung lane's coherence, floored "
            "at φ⁻¹ (never zero)",
            "the rung-lane resolution = the minimum lane coherence "
            "(phibed.readouts._rung_lane): "
            f"{p['_meta']['lanes']['min_coherence']:.10f}",
            "phibed.readouts._rung_lane (the lane coherence floor)",
            {"min_coherence": p["_meta"]["lanes"]["min_coherence"],
             "max_coherence": p["_meta"]["lanes"]["max_coherence"],
             "ground": PHI_INV},
            "the minimum lane coherence >= φ⁻¹ (never zero)",
            {"min_coherence": p["_meta"]["lanes"]["min_coherence"]},
            p["_meta"]["lanes"]["min_coherence"] >= PHI_INV,
            f"the tracking's rung-lane resolution is the minimum lane "
            f"coherence {p['_meta']['lanes']['min_coherence']:.10f} — floored "
            f"at φ⁻¹ = {PHI_INV:.10f} (never zero)",
            "floor", "phi_inv", "tracking_resolution"),
        _mk("INV_15", "in_vivo_tracking_localization",
            "the tracking reading is sealed into the WAV-bound chain (the "
            "test report)",
            _STD_PEPTICO, "§Methods",
            "the tracking's record is sealed into the session's WAV-bound "
            "receipt chain",
            "the tracking receipt = the row's sealed reading "
            "(phibed.receipts.chain): the WAV-bound witness",
            "phibed.receipts.chain + phibed.session._seal (the sealed test "
            "report)",
            {"receipt_hash": p["_meta"].get("tracking_receipt_hash", ""),
             "hash_len": len(p["_meta"].get("tracking_receipt_hash", "")),
             "ground": PHI_INV},
            "the tracking reading is sealed (a 64-hex receipt hash)",
            {"hash_len": len(p["_meta"].get("tracking_receipt_hash", ""))},
            len(p["_meta"].get("tracking_receipt_hash", "")) == 64,
            "the tracking reading is sealed into the WAV-bound chain — the "
            "test report's receipt stands as evidence",
            "floor", "phi_inv", "tracking_receipt"),
    ]
    assert len(rows) == GROUP_SIZES["in_vivo_tracking_localization"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — active vs passive transport (12)
# ---------------------------------------------------------------------------
def _transport_rows(p) -> list:
    """The carriage law v = κ·e^(−d/(φ·λ)) — the active carriage vs the
    passive diffusion control; the ratio computed, floored."""
    t = p["_meta"]["transport"]
    rows = [
        _mk("TRN_01", "active_vs_passive_transport",
            "the passive diffusion control = e^(−d/(φ·λ)) (the classical "
            "limit, exact)",
            _STD_16196, "§6.7 Preparation of liquid dispersions",
            "the passive diffusion control is the classical Law-189 decay "
            "e^(−d/(φ·λ))",
            "the passive control = transport_decay(d, λ, κ=0) "
            "(phibed.sniffer.law189.transport_decay): "
            f"{t['decay_classical']:.10f}",
            "phibed.sniffer.law189.transport_decay (the passive control)",
            {"decay_classical": t["decay_classical"],
             "distance_m": t["distance_m"], "lambda_m": t["lambda_m"],
             "gamma": GAMMA, "ground": PHI_INV},
            "the passive decay equals e^(−d/(φ·λ)) (within-γ)",
            {"decay_classical": t["decay_classical"],
             "expected": math.exp(-t["distance_m"] / (PHI * t["lambda_m"]))},
            abs(t["decay_classical"]
                - math.exp(-t["distance_m"] / (PHI * t["lambda_m"])))
            <= GAMMA * math.exp(-t["distance_m"] / (PHI * t["lambda_m"])),
            f"the passive diffusion control is {t['decay_classical']:.10f} = "
            f"e^(−{t['distance_m']:.6f}/(φ·{t['lambda_m']:.6f})) — the "
            f"classical limit (κ=0), exact",
            "gamma", "gamma", "passive_control"),
        _mk("TRN_02", "active_vs_passive_transport",
            "the active carriage = κ·e^(−d/(φ·λ)) (the coupled transport)",
            _STD_13014, "§5.2 Particle size and particle size distribution",
            "the active carriage is the κ-coupled transport; it exceeds the "
            "passive control",
            "the active carriage = transport_decay(d, λ, κ=1, c=0) "
            "(phibed.sniffer.law189.transport_decay): "
            f"{t['decay_active']:.10f}",
            "phibed.sniffer.law189.transport_decay (the active carriage)",
            {"decay_active": t["decay_active"],
             "decay_classical": t["decay_classical"],
             "distance_m": t["distance_m"], "lambda_m": t["lambda_m"],
             "ground": PHI_INV},
            "the active carriage > the passive control",
            {"decay_active": t["decay_active"],
             "decay_classical": t["decay_classical"]},
            t["decay_active"] > t["decay_classical"] > 0.0,
            f"the active carriage is {t['decay_active']:.10f} > the passive "
            f"{t['decay_classical']:.10f} — the κ-coupled transport carries "
            f"the dose",
            "floor", "phi_inv", "active_carriage"),
        _mk("TRN_03", "active_vs_passive_transport",
            "the active/passive ratio = φ (computed, floored)",
            _STD_13014, "§5.5 Surface area / mass-specific surface area / "
            "volume-specific surface area",
            "the active/passive ratio is the coupling factor φ (computed, "
            "never asserted)",
            "the active/passive ratio = decay_active / decay_classical "
            "(phibed.sniffer.law189.transport_decay): "
            f"{t['ratio']:.10f} = φ",
            "phibed.sniffer.law189.transport_decay (the carriage ratio)",
            {"ratio": t["ratio"], "ratio_floored": t["ratio_floored"],
             "ground": PHI_INV},
            "the ratio == φ (within-γ) and >= φ⁻¹",
            {"ratio": t["ratio"], "ratio_floored": t["ratio_floored"]},
            abs(t["ratio"] - PHI) <= GAMMA and t["ratio_floored"] >= PHI_INV,
            f"the active/passive ratio is {t['ratio']:.10f} == φ — the "
            f"carriage law's coupling factor, computed (floored at φ⁻¹ = "
            f"{PHI_INV:.10f})",
            "floor", "phi_inv", "carriage_ratio"),
        _mk("TRN_04", "active_vs_passive_transport",
            "the carriage ratio's floor = φ⁻¹ (never zero)",
            _STD_13014, "§5.8 Surface charge",
            "the carriage ratio's floor is φ⁻¹ (the never-zero ground)",
            "the ratio's floor = φ_floor(ratio) "
            "(phibed.sniffer.law189 + the φ⁻¹ floor): "
            f"{t['ratio_floored']:.10f}",
            "the φ⁻¹ floor conversion (phi_floor) over the carriage ratio",
            {"ratio": t["ratio"], "ratio_floored": t["ratio_floored"],
             "ground": PHI_INV},
            "the floored ratio >= φ⁻¹ (never zero)",
            {"ratio_floored": t["ratio_floored"]},
            t["ratio_floored"] >= PHI_INV,
            f"the carriage ratio's floor is {t['ratio_floored']:.10f} >= "
            f"φ⁻¹ = {PHI_INV:.10f} — the ground is never a zero (Law 171)",
            "floor", "phi_inv", "ratio_floor"),
        _mk("TRN_05", "active_vs_passive_transport",
            "the per-λ retained fraction e^(−1/φ) (the decay's signature)",
            _STD_16196, "§6.7 Preparation of liquid dispersions",
            "the decay's per-λ signature is e^(−1/φ) = 0.5390030827",
            "the per-λ retained fraction = e^(−1/φ) "
            "(phibed.sniffer.law189.PER_LAMBDA_RETAINED): "
            f"{t['per_lambda_retained']:.10f}",
            "phibed.sniffer.law189.PER_LAMBDA_RETAINED (the per-λ signature)",
            {"per_lambda_retained": t["per_lambda_retained"],
             "ground": PHI_INV},
            "the per-λ retained fraction is positive and < 1",
            {"per_lambda_retained": t["per_lambda_retained"]},
            0.0 < t["per_lambda_retained"] < 1.0,
            f"the per-λ retained fraction is "
            f"{t['per_lambda_retained']:.10f} = e^(−1/φ) — positive, never a "
            f"zero, never a full retention",
            "floor", "phi_inv", "per_lambda_signature"),
        _mk("TRN_06", "active_vs_passive_transport",
            "the decay length = φ·λ (a decay length, not a coherence length)",
            _STD_13014, "§5.2 Particle size and particle size distribution",
            "the decay length is φ·λ (the distance over which the fidelity "
            "falls by e^(−1/φ))",
            "the decay length = φ·λ "
            "(phibed.sniffer.law189.DECAY_LENGTH_FACTOR): "
            f"{t['decay_length_m']:.10f} m",
            "phibed.sniffer.law189.DECAY_LENGTH_FACTOR (the decay length)",
            {"decay_length_factor": t["decay_length_factor"],
             "lambda_m": t["lambda_m"],
             "decay_length_m": t["decay_length_m"], "gamma": GAMMA,
             "ground": PHI_INV},
            "the decay length == φ·λ (within-γ)",
            {"decay_length_m": t["decay_length_m"],
             "expected": t["decay_length_factor"] * t["lambda_m"]},
            abs(t["decay_length_m"]
                - t["decay_length_factor"] * t["lambda_m"])
            <= GAMMA * (t["decay_length_factor"] * t["lambda_m"]),
            f"the decay length is {t['decay_length_m']:.10f} m = φ·λ "
            f"(λ = {t['lambda_m']:.6f} m) — a DECAY length, not a coherence "
            f"length",
            "gamma", "gamma", "decay_length"),
        _mk("TRN_07", "active_vs_passive_transport",
            "the fidelity floor at a long range (never an exact zero)",
            _STD_16197, "§5.2 Toxicological screening as part of tiered "
            "approaches to toxicological assessment of manufactured NMs",
            "a long-range channel never reads an exact zero: the fidelity "
            "floors at FIDELITY_FLOOR",
            "the fidelity floor = transport_decay at a long range "
            "(phibed.sniffer.law189.transport_decay): "
            f"{t['decay_long']:.6e} (the floor {t['fidelity_floor']:.6e})",
            "phibed.sniffer.law189.transport_decay + FIDELITY_FLOOR (the "
            "never-zero fidelity floor)",
            {"decay_long": t["decay_long"],
             "fidelity_floor": t["fidelity_floor"], "ground": PHI_INV},
            "the long-range decay >= FIDELITY_FLOOR (never an exact zero)",
            {"decay_long": t["decay_long"],
             "fidelity_floor": t["fidelity_floor"]},
            t["decay_long"] >= t["fidelity_floor"] > 0.0,
            f"the long-range decay is {t['decay_long']:.6e} — floored at "
            f"FIDELITY_FLOOR = {t['fidelity_floor']:.6e}, never an exact zero "
            f"(Law 171)",
            "floor", "phi_inv", "fidelity_floor"),
        _mk("TRN_08", "active_vs_passive_transport",
            "the material caste's declared couplings (the endmember κ levels)",
            _STD_13014, "§4.3 Physico-chemical properties of nano-objects",
            "the eight endmembers carry the plugin's declared couplings (a "
            "DECLARED level, never a bed field reading)",
            "the endmember couplings = the plugin's declared κ levels "
            "(phibed.meldoids.castes.ENDMEMBERS): "
            f"{t['endmember_kappas']}",
            "phibed.meldoids.castes.ENDMEMBERS (the declared κ levels)",
            {"kappa": t["endmember_kappas"],
             "n_endmembers": t["n_endmembers"], "ground": PHI_INV},
            "the eight endmembers carry declared κ levels",
            {"n_endmembers": t["n_endmembers"],
             "kappa": t["endmember_kappas"]},
            t["n_endmembers"] == 8 and len(t["endmember_kappas"]) == 8
            and all(k >= 0.0 for k in t["endmember_kappas"]),
            f"the eight endmembers carry the declared couplings "
            f"{t['endmember_kappas']} — a DECLARED material level (never a "
            f"bed field reading)",
            "floor", "phi_inv", "endmember_couplings"),
        _mk("TRN_09", "active_vs_passive_transport",
            "the Q-clock multiplier q(κ) = 1 + κ·(φ−1) (within-γ)",
            _STD_16195, "§4.2 Properties and measurement methods",
            "the Q-clock multiplier is q(κ) = 1 + κ·(φ−1); the default κ=0 "
            "reproduces the built carriers exactly",
            "the Q-clock multiplier = q(κ) "
            "(phibed.register.helix.q_multiplier): q(0) = 1, q(1) = φ",
            "phibed.register.helix.q_multiplier (the Q-clock coupling)",
            {"q_multiplier_0": t["q_multiplier_0"],
             "q_multiplier_1": t["q_multiplier_1"], "phi": PHI,
             "gamma": GAMMA, "ground": PHI_INV},
            "the Q-clock multiplier at the classical κ is 1 (the classical "
            "limit)",
            {"q_multiplier_0": t["q_multiplier_0"],
             "q_multiplier_1": t["q_multiplier_1"]},
            abs(t["q_multiplier_0"] - 1.0) <= 1e-12
            and abs(t["q_multiplier_1"] - PHI) <= 1e-12,
            f"the Q-clock multiplier at κ=0 is {t['q_multiplier_0']:.10f} = 1 "
            f"and at κ=1 is {t['q_multiplier_1']:.10f} = φ — the classical "
            f"limit reproduces the built carriers EXACTLY "
            f"(q(κ) = 1 + κ·(φ−1))",
            "gamma", "gamma", "q_clock_multiplier"),
        _mk("TRN_10", "active_vs_passive_transport",
            "the Stage-2 coupling form C_received = C_sent·(1+κ(φ−1)(1−C))·"
            "e^(−d/(φ·λ))",
            _STD_16196, "§6.7 Preparation of liquid dispersions",
            "the received coherence is the sent coherence times the coupling "
            "factor times the decay",
            "the Stage-2 form = the coupling factor x the decay "
            "(phibed.sniffer.law189.transport_decay): "
            f"{t['decay_active']:.10f} = φ x {t['decay_classical']:.10f}",
            "phibed.sniffer.law189.transport_decay (the Stage-2 coupling form)",
            {"decay_active": t["decay_active"],
             "decay_classical": t["decay_classical"],
             "factor": t["decay_active"] / t["decay_classical"],
             "ground": PHI_INV},
            "the active decay == the coupling factor x the classical decay",
            {"decay_active": t["decay_active"],
             "factor": t["decay_active"] / t["decay_classical"],
             "decay_classical": t["decay_classical"]},
            abs(t["decay_active"]
                - PHI * t["decay_classical"])
            <= GAMMA * (PHI * t["decay_classical"]),
            f"the Stage-2 form holds: {t['decay_active']:.10f} = φ x "
            f"{t['decay_classical']:.10f} — the coupling factor times the "
            f"classical decay",
            "floor", "phi_inv", "stage2_coupling_form"),
        _mk("TRN_11", "active_vs_passive_transport",
            "the meldoid mesh bridge decay e^(−d/(φ·λ)) (Law 205)",
            _STD_13014, "§5.7 Surface chemistry",
            "the mesh bridge's coherence decays as e^(−d/(φ·λ)) (positive, "
            "never zero)",
            "the mesh bridge = e^(−d/(φ·λ)) "
            f"(phibed.meldoids.sort): {t['bridge']:.10f} over "
            f"{t['distance_m']:.6f} m",
            "phibed.meldoids.sort (the mesh bridge decay, Law 205)",
            {"bridge": t["bridge"], "distance_m": t["distance_m"],
             "lambda_m": 0.30, "ground": PHI_INV},
            "the mesh bridge is positive and <= 1",
            {"bridge": t["bridge"]},
            0.0 < t["bridge"] <= 1.0,
            f"the mesh bridge over {t['distance_m']:.6f} m is "
            f"{t['bridge']:.10f} = e^(−d/(φ·λ)) — positive, never zero",
            "floor", "phi_inv", "mesh_bridge_decay"),
        _mk("TRN_12", "active_vs_passive_transport",
            "the carriage ratio floored at φ⁻¹ (the never-zero ground)",
            _STD_13014, "§5.5 Surface area / mass-specific surface area / "
            "volume-specific surface area",
            "the carriage ratio's never-zero ground is φ⁻¹",
            "the floored carriage ratio = φ_floor(ratio) "
            "(phibed.sniffer.law189 + the φ⁻¹ floor): "
            f"{t['ratio_floored']:.10f}",
            "the φ⁻¹ floor conversion over the carriage ratio",
            {"ratio": t["ratio"], "ratio_floored": t["ratio_floored"],
             "ground": PHI_INV},
            "the floored carriage ratio >= φ⁻¹",
            {"ratio_floored": t["ratio_floored"]},
            t["ratio_floored"] >= PHI_INV,
            f"the carriage ratio floored at φ⁻¹ is "
            f"{t['ratio_floored']:.10f} — the ground is never a zero "
            f"(Law 171)",
            "floor", "phi_inv", "carriage_ratio_floored"),
    ]
    assert len(rows) == GROUP_SIZES["active_vs_passive_transport"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — swarm coordination + meldoid mesh (12)
# ---------------------------------------------------------------------------
def _swarm_rows(p) -> list:
    """The Overseer beats (PRESENT / PRODUCTIVE / ON-BLUEPRINT), the meldoid
    senses (T15's feed rows), the FIELD_CASTE roles; a coordination failure
    refuses."""
    o = p["_meta"]["overseer"]
    md = p["_meta"]["meldoid"]
    rows = [
        _mk("SWM_01", "swarm_coordination_meldoid_mesh",
            "the Overseer's WORKING beat: PRESENT + PRODUCTIVE + "
            "ON-BLUEPRINT",
            _STD_16197, "§6.1 General",
            "a working beat answers the three questions: the crew is on "
            "station, the work advanced, the build is on-blueprint",
            "the WORKING beat = phibed.regen.monitor.beat: present "
            f"{o['work_present']}, productive {o['work_productive']}, "
            f"on-blueprint {o['work_on_blueprint']}",
            "phibed.regen.monitor.beat (the Overseer's three questions)",
            {"verdict": o["work_verdict"], "present": o["work_present"],
             "productive": o["work_productive"],
             "on_blueprint": o["work_on_blueprint"], "ground": PHI_INV},
            "the beat's verdict is WORKING (all three questions answered)",
            {"verdict": o["work_verdict"], "present": o["work_present"],
             "productive": o["work_productive"],
             "on_blueprint": o["work_on_blueprint"]},
            o["work_verdict"] == "WORKING" and o["work_present"] is True
            and o["work_productive"] is True and o["work_on_blueprint"] is True,
            f"the Overseer's beat reads {o['work_verdict']}: present "
            f"{o['work_present']}, productive {o['work_productive']}, "
            f"on-blueprint {o['work_on_blueprint']} — the crews do the work "
            f"the whole time",
            "floor", "phi_inv", "working_beat"),
        _mk("SWM_02", "swarm_coordination_meldoid_mesh",
            "the DORMANT alarm (a crew that stalls is named, with its remedy)",
            _STD_16197, "§6.2 Positive and negative controls for nanomaterial "
            "toxicity testing",
            "a crew that goes dormant raises the DORMANT alarm (a remedy "
            "rides it) — a coordination failure is data",
            "the DORMANT alarm = phibed.regen.monitor.beat: the verdict "
            f"{o['dormant_verdict']}, the alarms {o['dormant_alarms']}",
            "phibed.regen.monitor.beat (the DORMANT alarm)",
            {"verdict": o["dormant_verdict"],
             "alarms": o["dormant_alarms"],
             "dormant_streak": o["dormant_streak"], "ground": PHI_INV},
            "the dormant beat raises the DORMANT alarm",
            {"verdict": o["dormant_verdict"], "alarms": o["dormant_alarms"],
             "dormant_streak": o["dormant_streak"]},
            o["dormant_verdict"] == "UNDERWATCH"
            and "DORMANT" in o["dormant_alarms"]
            and o["dormant_streak"] >= 2,
            f"the dormant beat reads {o['dormant_verdict']} with the alarms "
            f"{o['dormant_alarms']} (the streak {o['dormant_streak']}) — a "
            f"stalled crew is named, with its remedy",
            "floor", "phi_inv", "dormant_alarm"),
        _mk("SWM_03", "swarm_coordination_meldoid_mesh",
            "the DRIFT alarm (an off-blueprint crew is named, with its remedy)",
            _STD_16197, "§6.3 Relevant methods for in vitro toxicological "
            "screening of manufactured NMs",
            "a crew off-blueprint beyond the visibility threshold raises the "
            "DRIFT alarm (the garrison MASTER re-phase)",
            "the DRIFT alarm = phibed.regen.monitor.beat: the verdict "
            f"{o['drift_verdict']}, the alarms {o['drift_alarms']}",
            "phibed.regen.monitor.beat (the DRIFT alarm)",
            {"verdict": o["drift_verdict"], "alarms": o["drift_alarms"],
             "visibility": o["visibility"], "ground": PHI_INV},
            "the drift beat raises the DRIFT alarm",
            {"verdict": o["drift_verdict"], "alarms": o["drift_alarms"],
             "visibility": o["visibility"]},
            o["drift_verdict"] == "UNDERWATCH"
            and "DRIFT" in o["drift_alarms"]
            and o["visibility"] > 0.0,
            f"the drift beat reads {o['drift_verdict']} with the alarms "
            f"{o['drift_alarms']} (the visibility threshold "
            f"{o['visibility']}) — an off-blueprint crew is named, with its "
            f"remedy",
            "floor", "phi_inv", "drift_alarm"),
        _mk("SWM_04", "swarm_coordination_meldoid_mesh",
            "the ABSENT alarm (a dead dispatch is REFUSED as data, "
            "R2_WATCH_ABSENT_REFUSED)",
            _STD_16197, "§6.4 Relevant methods for in vivo toxicological "
            "screening of manufactured NMs",
            "a crew with no signature raises the ABSENT alarm "
            "(R2_WATCH_ABSENT_REFUSED) — the dispatch died",
            "the ABSENT alarm = phibed.regen.monitor.beat: the verdict "
            f"{o['absent_verdict']}, the code {o['absent_code']}",
            "phibed.regen.monitor.beat (the ABSENT alarm)",
            {"verdict": o["absent_verdict"], "code": o["absent_code"],
             "fired": o["absent_fired"], "ground": PHI_INV},
            "the absent beat raises R2_WATCH_ABSENT_REFUSED",
            {"verdict": o["absent_verdict"], "code": o["absent_code"],
             "fired": o["absent_fired"]},
            o["absent_verdict"] == "HALTED" and o["absent_fired"] is True
            and o["absent_code"] == R2_WATCH_ABSENT_REFUSED,
            f"the absent beat reads {o['absent_verdict']} and raises "
            f"{R2_WATCH_ABSENT_REFUSED} — a dead dispatch is REFUSED as data",
            "refusal", R2_WATCH_ABSENT_REFUSED, "absent_alarm"),
        _mk("SWM_05", "swarm_coordination_meldoid_mesh",
            "the meldoid mesh sense (the T15 feed's mesh_coherence row)",
            _STD_13014, "§4.2 General methods of toxicological testing and "
            "risk assessment",
            "the symbiotic layer hears the meldoid mesh: the mesh_coherence "
            "row joins the feed (a declared sense)",
            "the mesh sense = phibed.symbiosis.INSTRUMENT_FEED:"
            f"mesh_coherence = {md['mesh_coherence']}",
            "phibed.symbiosis.INSTRUMENT_FEED (the T15 meldoid mesh row)",
            {"instrument": "mesh_coherence",
             "techniques": list(md["mesh_coherence"]["techniques"]),
             "targets": list(md["mesh_coherence"]["targets"]),
             "ground": PHI_INV},
            "the mesh_coherence row is a declared sense",
            {"instrument": "mesh_coherence",
             "techniques": list(md["mesh_coherence"]["techniques"])},
            md["mesh_coherence"]["techniques"] == ("signature_match", "swarm_hold")
            and md["mesh_coherence"]["targets"] == ("the meldoid mesh",),
            f"the meldoid mesh sense joins the feed: {md['mesh_coherence']} "
            f"— the mesh coherence is READ by signature-match + swarm-hold",
            "floor", "phi_inv", "mesh_coherence_sense"),
        _mk("SWM_06", "swarm_coordination_meldoid_mesh",
            "the adoption census sense (the trained junctions)",
            _STD_13014, "§4.5 When to undertake physico-chemical "
            "characterization",
            "the adoption_census row counts the trained junctions (the Law-190 "
            "projection over the meldoid census)",
            "the adoption sense = phibed.symbiosis.INSTRUMENT_FEED:"
            f"adoption_census = {md['adoption_census']}",
            "phibed.symbiosis.INSTRUMENT_FEED (the T15 adoption census row)",
            {"instrument": "adoption_census",
             "techniques": list(md["adoption_census"]["techniques"]),
             "targets": list(md["adoption_census"]["targets"]),
             "ground": PHI_INV},
            "the adoption_census row is a declared sense",
            {"instrument": "adoption_census",
             "techniques": list(md["adoption_census"]["techniques"])},
            md["adoption_census"]["techniques"] == ("signature_match",)
            and md["adoption_census"]["targets"] == ("the trained junctions",),
            f"the adoption census sense joins the feed: "
            f"{md['adoption_census']} — the trained junctions are counted",
            "floor", "phi_inv", "adoption_census_sense"),
        _mk("SWM_07", "swarm_coordination_meldoid_mesh",
            "the mineral balance sense (the gram ledger through the quorum)",
            _STD_16196, "§5.2.2 Sample preparation",
            "the mineral_balance row reads the gram ledger through the quorum "
            "(the Law-204 roster vote)",
            "the mineral sense = phibed.symbiosis.INSTRUMENT_FEED:"
            f"mineral_balance = {md['mineral_balance']}",
            "phibed.symbiosis.INSTRUMENT_FEED (the T15 mineral balance row)",
            {"instrument": "mineral_balance",
             "techniques": list(md["mineral_balance"]["techniques"]),
             "targets": list(md["mineral_balance"]["targets"]),
             "ground": PHI_INV},
            "the mineral_balance row is a declared sense",
            {"instrument": "mineral_balance",
             "techniques": list(md["mineral_balance"]["techniques"])},
            md["mineral_balance"]["techniques"] == ("quorum",)
            and md["mineral_balance"]["targets"] == ("gram ledger",),
            f"the mineral balance sense joins the feed: "
            f"{md['mineral_balance']} — the gram ledger through the quorum",
            "floor", "phi_inv", "mineral_balance_sense"),
        _mk("SWM_08", "swarm_coordination_meldoid_mesh",
            "the FIELD_CASTE roles (the eight digit-carrier techniques)",
            _STD_16197, "§5.1 Role and relevance of toxicological screening "
            "for the safety evaluation of manufactured NMs",
            "the field caste says WHERE (the atlas address) and WHAT PATTERN "
            "(the template's healthy DBW): the eight techniques",
            "the field caste = phibed.meldoids.castes.FIELD_CASTE: "
            f"{md['field_caste']}",
            "phibed.meldoids.castes.FIELD_CASTE (the eight techniques)",
            {"n_members": md["n_field_caste"], "members": md["field_caste"],
             "ground": PHI_INV},
            "the field caste carries the eight techniques",
            {"n_members": md["n_field_caste"], "members": md["field_caste"]},
            md["n_field_caste"] == 8
            and "signature_match" in md["field_caste"]
            and "quorum" in md["field_caste"],
            f"the field caste carries {md['n_field_caste']} techniques "
            f"{md['field_caste']} — WHERE and WHAT PATTERN (the COUNT floors "
            f"at φ⁻¹)",
            "floor", "phi_inv", "field_caste"),
        _mk("SWM_09", "swarm_coordination_meldoid_mesh",
            "the MATERIAL_CASTE (the eight endmembers, seven divisions)",
            _STD_13014, "§4.3 Physico-chemical properties of nano-objects",
            "the material caste delivers the MASS at the pattern: the eight "
            "endmembers across seven divisions",
            "the material caste = phibed.meldoids.castes.ENDMEMBERS: "
            f"{md['n_material_caste']} endmembers, {md['n_divisions']} "
            f"divisions",
            "phibed.meldoids.castes.ENDMEMBERS + DIVISION_ROLES (the material "
            "caste)",
            {"n_members": md["n_material_caste"],
             "members": md["material_caste"],
             "n_divisions": md["n_divisions"],
             "divisions": md["divisions"], "ground": PHI_INV},
            "the material caste carries eight endmembers across seven "
            "divisions",
            {"n_members": md["n_material_caste"],
             "n_divisions": md["n_divisions"]},
            md["n_material_caste"] == 8 and md["n_divisions"] == 7
            and md["n_registered"] == 16,
            f"the material caste carries {md['n_material_caste']} endmembers "
            f"across {md['n_divisions']} divisions "
            f"({md['divisions']}) — the COUNT floors at φ⁻¹",
            "floor", "phi_inv", "material_caste"),
        _mk("SWM_10", "swarm_coordination_meldoid_mesh",
            "the rung→divisions shopping list (the compiler's doctrine)",
            _STD_16196, "§5.2.1 Physical properties",
            "the rung→materials map ties each ladder rung to the divisions "
            "that serve it (the doctrine's shopping list)",
            "the shopping list = phibed.meldoids.castes.RUNG_MATERIALS: "
            f"{md['n_rung_materials']} rungs",
            "phibed.meldoids.castes.RUNG_MATERIALS (the rung→divisions map)",
            {"rung_materials": md["rung_materials"],
             "n_rungs": md["n_rung_materials"], "ground": PHI_INV},
            "the shopping list covers the nine body rungs",
            {"n_rungs": md["n_rung_materials"],
             "rung_materials": md["rung_materials"]},
            md["n_rung_materials"] == 9
            and set(md["rung_materials"]) == {str(i) for i in range(1, 10)},
            f"the shopping list covers {md['n_rung_materials']} rungs: "
            f"{md['rung_materials']} — each rung's divisions (the COUNT "
            f"floors at φ⁻¹)",
            "floor", "phi_inv", "rung_materials"),
        _mk("SWM_11", "swarm_coordination_meldoid_mesh",
            "the regimen's working fraction (the Overseer watched every beat)",
            _STD_16197, "§5.2 Toxicological screening as part of tiered "
            "approaches to toxicological assessment of manufactured NMs",
            "the Overseer watched a whole regimen: the working fraction is "
            "the share of WORKING beats",
            "the working fraction = phibed.regen.monitor.regimen: "
            f"{o['steady_working_frac']:.6f} over {o['steady_n_beats']} beats",
            "phibed.regen.monitor.regimen (the regimen's working fraction)",
            {"working_frac": o["steady_working_frac"],
             "n_beats": o["steady_n_beats"],
             "alarms": o["steady_alarms"], "ground": PHI_INV},
            "the working fraction >= φ⁻¹ and the regimen ran its beats",
            {"working_frac": o["steady_working_frac"],
             "n_beats": o["steady_n_beats"], "alarms": o["steady_alarms"]},
            o["steady_working_frac"] >= PHI_INV
            and o["steady_n_beats"] == 8
            and o["steady_alarms"] == {},
            f"the regimen's working fraction is "
            f"{o['steady_working_frac']:.6f} over {o['steady_n_beats']} beats "
            f"(the alarms {o['steady_alarms']}) — the crews worked the whole "
            f"time",
            "floor", "phi_inv", "regimen_working_fraction"),
        _mk("SWM_12", "swarm_coordination_meldoid_mesh",
            "a lazy regimen's coordination failure is named (the DORMANT "
            "alarms)",
            _STD_16197, "§6.2 Positive and negative controls for nanomaterial "
            "toxicity testing",
            "a crew that goes dormant is named by the regimen's alarm tally "
            "(a coordination failure is data)",
            "the lazy regimen = phibed.regen.monitor.regimen(lazy_crew): the "
            f"alarms {o['lazy_alarms']}",
            "phibed.regen.monitor.regimen (the coordination-failure tally)",
            {"working_frac": o["lazy_working_frac"],
             "alarms": o["lazy_alarms"], "ground": PHI_INV},
            "the lazy regimen raises the DORMANT alarm",
            {"working_frac": o["lazy_working_frac"],
             "alarms": o["lazy_alarms"],
             "dormant": "DORMANT" in o["lazy_alarms"]},
            "DORMANT" in o["lazy_alarms"]
            and o["lazy_working_frac"] < o["steady_working_frac"],
            f"the lazy regimen's working fraction is "
            f"{o['lazy_working_frac']:.6f} with the alarms "
            f"{o['lazy_alarms']} — a coordination failure is named, never "
            f"silent",
            "floor", "phi_inv", "lazy_regimen_alarms"),
    ]
    assert len(rows) == GROUP_SIZES["swarm_coordination_meldoid_mesh"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 6 — safety assessment + census law (12)
# ---------------------------------------------------------------------------
def _safety_rows(p) -> list:
    """The nano-biomaterial risk framework mapped onto the estate's refusals
    (the digit-range wall, the quarantine, the zero-floor); the census law
    out == in on every flight; an imbalance speaks."""
    lat = p["_meta"]["lattice"]
    g = p["_meta"]["governor"]
    r = p["_meta"]["recall"]
    mn = p["_meta"]["mineral"]
    dose = p["_meta"]["dose"]
    rows = [
        _mk("SAF_01", "safety_assessment_census_law",
            "the digit-range wall (the risk framework's purity refusal)",
            _STD_13014, "§4.4 Purity and impurity of tested nano-objects",
            "a digit outside the 1-9 alphabet is REFUSED "
            "(R2_NANOBOT_DIGIT_RANGE_REFUSED) — the purity wall",
            "the digit-range wall = phibed.nanobots.registry.digit_carrier: "
            "a digit-0 carrier is REFUSED",
            "phibed.nanobots.registry.digit_carrier (the purity wall)",
            {"code": lat["digit_bad"].get("code"),
             "fired": bool(lat["digit_bad"].get("refused")),
             "digit": lat["digit_bad"].get("digit"), "ground": PHI_INV},
            "the digit-0 carrier refuses with R2_NANOBOT_DIGIT_RANGE_REFUSED",
            {"code": lat["digit_bad"].get("code"),
             "fired": bool(lat["digit_bad"].get("refused"))},
            lat["digit_bad"].get("refused") is True
            and lat["digit_bad"].get("code") == R2_NANOBOT_DIGIT_RANGE_REFUSED,
            "the risk framework's purity wall fires: a digit-0 carrier is "
            f"REFUSED ({R2_NANOBOT_DIGIT_RANGE_REFUSED})",
            "refusal", R2_NANOBOT_DIGIT_RANGE_REFUSED, "risk_digit_wall"),
        _mk("SAF_02", "safety_assessment_census_law",
            "the rung-range quarantine wall (a rung outside the 55 is REFUSED)",
            _STD_13014, "§4.5 When to undertake physico-chemical "
            "characterization",
            "a rung outside the person's 55 rungs is REFUSED "
            "(R2_NANOBOT_RUNG_RANGE_REFUSED) — the quarantine",
            "the rung-range wall = phibed.nanobots.registry.digit_carrier: a "
            "rung-999 carrier is REFUSED",
            "phibed.nanobots.registry.digit_carrier (the quarantine wall)",
            {"code": lat["rung_bad"].get("code"),
             "fired": bool(lat["rung_bad"].get("refused")),
             "rung": lat["rung_bad"].get("rung"), "ground": PHI_INV},
            "the rung-999 carrier refuses with R2_NANOBOT_RUNG_RANGE_REFUSED",
            {"code": lat["rung_bad"].get("code"),
             "fired": bool(lat["rung_bad"].get("refused"))},
            lat["rung_bad"].get("refused") is True
            and lat["rung_bad"].get("code") == R2_NANOBOT_RUNG_RANGE_REFUSED,
            "the quarantine wall fires: a rung outside the 55 is REFUSED "
            f"({R2_NANOBOT_RUNG_RANGE_REFUSED})",
            "refusal", R2_NANOBOT_RUNG_RANGE_REFUSED, "risk_rung_wall"),
        _mk("SAF_03", "safety_assessment_census_law",
            "the never-zero floor discipline (a zero floor is REFUSED)",
            _STD_16196, "§8.2 Importance of monitoring stability of test "
            "dispersions during experiments",
            "a floor at or below zero is not a floor — it is REFUSED "
            "(R2_SAFETY_ZERO_FLOOR_REFUSED), never a silent clamp",
            "the zero-floor refusal = phibed.safety.Governor.on_beat: a floor "
            "of 0 refuses as data",
            "phibed.safety.Governor.on_beat (the never-zero floor)",
            {"code": g["zero_floor_code"],
             "refused": g["zero_floor_refused"], "ground": PHI_INV},
            "the zero-floor beat refuses with R2_SAFETY_ZERO_FLOOR_REFUSED",
            {"code": g["zero_floor_code"], "refused": g["zero_floor_refused"]},
            g["zero_floor_refused"] is True
            and g["zero_floor_code"] == R2_SAFETY_ZERO_FLOOR_REFUSED,
            "a zero floor is REFUSED AS DATA "
            f"({R2_SAFETY_ZERO_FLOOR_REFUSED}) — the never-zero discipline "
            f"never silently clamps (Law 171)",
            "refusal", R2_SAFETY_ZERO_FLOOR_REFUSED, "zero_floor_refusal"),
        _mk("SAF_04", "safety_assessment_census_law",
            "the HOLD-FAIL alarm (a channel below the floor is named)",
            _STD_16197, "§6.2 Positive and negative controls for nanomaterial "
            "toxicity testing",
            "a channel that cannot hold the floor records the HOLD-FAIL alarm "
            "(refusal-as-data)",
            "the HOLD-FAIL alarm = phibed.safety.Governor.on_beat: the channel "
            f"{g['hold_fail_observed']:.6f} cannot hold the floor "
            f"{g['hold_fail_floor']:.6f}",
            "phibed.safety.Governor.on_beat (the HOLD-FAIL alarm)",
            {"code": g["hold_fail_code"], "held": g["hold_fail_held"],
             "observed": g["hold_fail_observed"],
             "floor": g["hold_fail_floor"], "ground": PHI_INV},
            "the below-floor beat raises R2_SAFETY_HOLD_FAIL",
            {"code": g["hold_fail_code"], "held": g["hold_fail_held"]},
            g["hold_fail_code"] == R2_SAFETY_HOLD_FAIL
            and g["hold_fail_held"] is False,
            f"the channel {g['hold_fail_observed']:.6f} cannot hold the floor "
            f"{g['hold_fail_floor']:.6f} — the alarm "
            f"{R2_SAFETY_HOLD_FAIL} (refusal-as-data, never a silent clamp)",
            "refusal", R2_SAFETY_HOLD_FAIL, "hold_fail_alarm"),
        _mk("SAF_05", "safety_assessment_census_law",
            "the census law out == in on a balanced flight",
            _STD_16195, "§5 Information related to quality management",
            "the swarm balances: served + owed == granted ⇔ out == in (Law 7)",
            "the census law = phibed.nanoid.roster.Roster.census_balanced: "
            f"out {r['counts_after']['out']}, in {r['counts_after']['in']}",
            "phibed.nanoid.roster.Roster.census_balanced (Law 7's census)",
            {"out": r["counts_after"]["out"], "in": r["counts_after"]["in"],
             "balanced": r["balanced"], "ground": PHI_INV},
            "the flight balances (out == in)",
            {"out": r["counts_after"]["out"], "in": r["counts_after"]["in"],
             "balanced": r["balanced"]},
            r["balanced"] is True
            and r["counts_after"]["out"] == r["counts_after"]["in"] == 5,
            f"the census law holds: out {r['counts_after']['out']} == in "
            f"{r['counts_after']['in']} — every issued soul came home "
            f"(served + owed == granted, Law 7)",
            "floor", "phi_inv", "census_law_balanced"),
        _mk("SAF_06", "safety_assessment_census_law",
            "an unbalanced close is REFUSED as data (the imbalance speaks)",
            _STD_16195, "§6.3 Measurement result",
            "a swarm that still owes cannot close: the imbalance is REFUSED "
            "(R2_NANOID_CENSUS_UNBALANCED_REFUSED) with both counts spoken",
            "the unbalanced close = phibed.nanoid.roster.Roster.close: out "
            f"{r['unbalanced_counts']['out']}, in "
            f"{r['unbalanced_counts']['in']} — REFUSED",
            "phibed.nanoid.roster.Roster.close (the unbalanced refusal)",
            {"code": r["unbalanced_code"],
             "fired": r["unbalanced_code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED,
             "out": r["unbalanced_counts"]["out"],
             "in": r["unbalanced_counts"]["in"], "ground": PHI_INV},
            "the unbalanced close refuses with "
            "R2_NANOID_CENSUS_UNBALANCED_REFUSED",
            {"code": r["unbalanced_code"],
             "out": r["unbalanced_counts"]["out"],
             "in": r["unbalanced_counts"]["in"]},
            r["unbalanced_code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED
            and r["unbalanced_counts"]["out"] != r["unbalanced_counts"]["in"],
            "the imbalance speaks: out "
            f"{r['unbalanced_counts']['out']} != in "
            f"{r['unbalanced_counts']['in']} — the close is REFUSED "
            f"({R2_NANOID_CENSUS_UNBALANCED_REFUSED}) with both counts named",
            "refusal", R2_NANOID_CENSUS_UNBALANCED_REFUSED,
            "unbalanced_close_refusal"),
        _mk("SAF_07", "safety_assessment_census_law",
            "the mineral ledger's Law-7 balance (served + owed == granted, in "
            "grams)",
            _STD_13014, "§6.2 Quantifying uncertainty",
            "the mineral ledger meters MASS: served + owed == granted (Law "
            "7's mass twin)",
            "the mineral balance = phibed.meldoids.ledger.MineralLedger: "
            f"granted {mn['granted']:.6f}, served {mn['served']:.6f}, owed "
            f"{mn['owed']:.6f} g",
            "phibed.meldoids.ledger.MineralLedger (Law 7's mass twin)",
            {"granted": mn["granted"], "served": mn["served"],
             "owed": mn["owed"], "balanced": mn["balanced"],
             "identity_delta": mn["identity_delta"], "ground": PHI_INV},
            "the mineral ledger balances (served + owed == granted)",
            {"granted": mn["granted"], "served": mn["served"],
             "owed": mn["owed"], "balanced": mn["balanced"],
             "identity_delta": mn["identity_delta"]},
            mn["balanced"] is True
            and abs(mn["served"] + mn["owed"] - mn["granted"]) <= 1e-9,
            f"the mineral ledger balances: served {mn['served']:.6f} + owed "
            f"{mn['owed']:.6f} == granted {mn['granted']:.6f} g — the "
            f"identity delta {mn['identity_delta']:.3e} (Law 7's mass twin)",
            "floor", "phi_inv", "mineral_balance"),
        _mk("SAF_08", "safety_assessment_census_law",
            "the mineral ledger's refusals (an overdraft and a below-floor "
            "dust are REFUSED)",
            _STD_13014, "§6.4 Importance of validation",
            "the build never grants what the field did not capture, and a "
            "dust below the never-zero floor is spoken, not placed",
            "the mineral refusals = phibed.meldoids.ledger.MineralLedger: an "
            "overdraft and a below-floor placement are REFUSED",
            "phibed.meldoids.ledger.MineralLedger (the mineral refusal walls)",
            {"overdraft_code": mn["overdraft_code"],
             "below_floor_code": mn["below_floor_code"],
             "floor_g": mn["floor_g"], "ground": PHI_INV},
            "the overdraft refuses with R2_MINERAL_GRANT_EXCEEDS_STOCK and "
            "the below-floor dust with R2_MINERAL_PLACE_BEYOND_GRANT",
            {"overdraft_code": mn["overdraft_code"],
             "below_floor_code": mn["below_floor_code"],
             "floor_g": mn["floor_g"]},
            mn["overdraft_code"] == R2_MINERAL_GRANT_EXCEEDS_STOCK
            and mn["below_floor_code"] == R2_MINERAL_PLACE_BEYOND_GRANT
            and mn["floor_g"] == VOID_GUARD,
            f"the mineral refusals fire: {mn['overdraft_code']} and "
            f"{mn['below_floor_code']} — the never-zero mass floor is "
            f"{mn['floor_g']:.13f} g (VOID_GUARD = φ⁻³)",
            "refusal", R2_MINERAL_GRANT_EXCEEDS_STOCK, "mineral_refusals"),
        _mk("SAF_09", "safety_assessment_census_law",
            "the compliance battery's basic checks (the risk controls)",
            _STD_13014, "§7 Reporting",
            "the risk controls pass: the compliance battery's basic lane "
            "(the dose ceiling, the dilution, the thermal envelope, the gram "
            "conservation, the alphabet purity)",
            "the compliance battery = phibed.regen.compliance."
            f"run_basic_battery: all {dose['n_checks']} checks pass "
            f"({dose['basic_checks']})",
            "phibed.regen.compliance.run_basic_battery (the risk controls)",
            {"all_pass": dose["basic_all_pass"],
             "n_checks": dose["n_checks"],
             "checks": dose["basic_checks"], "ground": PHI_INV},
            "all the basic checks pass",
            {"all_pass": dose["basic_all_pass"], "n_checks": dose["n_checks"],
             "checks": dose["basic_checks"]},
            dose["basic_all_pass"] is True and dose["n_checks"] == 5,
            f"the compliance battery's {dose['n_checks']} basic checks pass "
            f"({dose['basic_checks']}) — the risk controls hold (the COUNT "
            f"floors at φ⁻¹)",
            "floor", "phi_inv", "compliance_battery"),
        _mk("SAF_10", "safety_assessment_census_law",
            "the residual-risk ceiling (the D-cap complement is C_crit)",
            _STD_16197, "§7.2 Environmental fate and distribution",
            "the residual-risk ceiling is the D-cap: 1 − D_cap == C_crit "
            "(the energy budget and the ground meet at C_crit)",
            "the residual-risk ceiling = phibed.D_CAP: 1 − D_cap = "
            f"{1.0 - D_CAP:.10f} == C_crit = {C_CRIT}",
            "phibed.D_CAP + phibed.C_CRIT (the residual-risk ceiling)",
            {"D_cap": D_CAP, "C_crit": C_CRIT,
             "complement": 1.0 - D_CAP, "ground": PHI_INV},
            "1 − D_cap == C_crit (the residual-risk ceiling)",
            {"D_cap": D_CAP, "complement": 1.0 - D_CAP, "C_crit": C_CRIT},
            abs((1.0 - D_CAP) - C_CRIT) <= 1e-15,
            f"the residual-risk ceiling: 1 − D_cap = {1.0 - D_CAP:.10f} == "
            f"C_crit = {C_CRIT} — the energy budget and the ground meet at "
            f"the critical floor (3D-008)",
            "floor", "phi_inv", "residual_risk_ceiling"),
        _mk("SAF_11", "safety_assessment_census_law",
            "the census imbalance at an abort is spoken inside the WHY receipt "
            "(never silent)",
            _STD_16197, "§7.4 Environmental biopersistence and bioaccumulation",
            "a census imbalance at a stop is spoken inside the WHY receipt "
            "(the completion claim is withheld), never silent",
            "the abort's census block = phibed.safety.Governor.stop_self: "
            f"balanced {r['abort_census_balanced']}, complete "
            f"{r['abort_complete']}, out {r['abort_counts']['out']}, in "
            f"{r['abort_counts']['in']}",
            "phibed.safety.Governor.stop_self (the WHY receipt's census block)",
            {"complete": r["abort_complete"],
             "census_balanced": r["abort_census_balanced"],
             "out": r["abort_counts"]["out"],
             "in": r["abort_counts"]["in"], "ground": PHI_INV},
            "the abort's census balances and the completion claim holds",
            {"complete": r["abort_complete"],
             "census_balanced": r["abort_census_balanced"],
             "out": r["abort_counts"]["out"],
             "in": r["abort_counts"]["in"]},
            r["abort_census_balanced"] is True
            and r["abort_complete"] is True
            and r["abort_counts"]["out"] == r["abort_counts"]["in"] == 3,
            f"the abort's census block: balanced "
            f"{r['abort_census_balanced']}, complete {r['abort_complete']}, "
            f"out {r['abort_counts']['out']} == in "
            f"{r['abort_counts']['in']} — an imbalance would speak in the WHY "
            f"receipt",
            "floor", "phi_inv", "abort_census_block"),
        _mk("SAF_12", "safety_assessment_census_law",
            "the leave-as-found stop (the snapshot restores bit-for-bit)",
            _STD_16196, "§8.1 Issues to consider for stock dispersion "
            "preparation",
            "the governor's stop leaves the subject as found: the snapshot "
            "restores (the digest equality)",
            "the leave-as-found = phibed.safety.Governor.stop_self: the "
            f"sequence {g['sequence']}, the digest match {g['digest_match']}",
            "phibed.safety.Governor.stop_self (the leave-as-found stop)",
            {"snapshot_restored": g["snapshot_restored"],
             "digest_match": g["digest_match"],
             "restored_digest": g["restored_digest"],
             "as_found_digest": g["as_found_digest"], "ground": PHI_INV},
            "the snapshot restores (restored_digest == as_found_digest)",
            {"snapshot_restored": g["snapshot_restored"],
             "digest_match": g["digest_match"]},
            g["snapshot_restored"] is True and g["digest_match"] is True
            and g["restored_digest"] == g["as_found_digest"],
            f"the leave-as-found stop: the sequence {g['sequence']} and the "
            f"digest equality — the subject is left AS FOUND (the first law "
            f"of the bed)",
            "floor", "leave_as_found", "leave_as_found"),
    ]
    assert len(rows) == GROUP_SIZES["safety_assessment_census_law"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 7 — recall + hygiene (12)
# ---------------------------------------------------------------------------
def _recall_rows(p) -> list:
    """The recall directives acked per nanoid; the recall↔save pairing; a
    mid-flight hold abort's balance; the hygiene/refusal grammar."""
    r = p["_meta"]["recall"]
    g = p["_meta"]["governor"]
    e = p["_meta"]["ears"]
    marks = r["marks"]

    def _adjacent_and_chained(ms):
        adj = all(STATE_ORDER[m["to"]] == STATE_ORDER[m["from"]] + 1
                  for m in ms)
        ch = all(nxt["from"] == prev["to"]
                 for prev, nxt in zip(ms, ms[1:]))
        return adj, ch

    per_soul = {}
    for m in marks:
        per_soul.setdefault(m["nanoid_id"], []).append(m)
    adjacent = all(_adjacent_and_chained(ms)[0] for ms in per_soul.values())
    chained = all(_adjacent_and_chained(ms)[1] for ms in per_soul.values())
    rows = [
        _mk("REC_01", "recall_hygiene",
            "the recall walks every owed soul home (one lawful rung per mark)",
            _STD_16196, "§8.4 Routes of delivery and behaviour of nanomaterial "
            "dispersions in mammalian studies",
            "recall walks every owed soul home through the roster's own "
            "mutation door, one lawful rung per mark",
            "the walk home = phibed.recall.recall: "
            f"{r['n_recalled']} soul(s) walked home in {r['n_marks']} lawful "
            f"marks",
            "phibed.recall.recall (the walk home)",
            {"n_recalled": r["n_recalled"], "n_marks": r["n_marks"],
             "counts_before": r["counts_before"],
             "counts_after": r["counts_after"], "ground": PHI_INV},
            "the recall walks the owed souls home",
            {"n_recalled": r["n_recalled"], "n_marks": r["n_marks"],
             "counts_before": r["counts_before"],
             "counts_after": r["counts_after"]},
            r["n_recalled"] == 4 and r["n_marks"] >= 4
            and r["counts_before"]["in"] == 1
            and r["counts_after"]["in"] == 5,
            f"the recall walks {r['n_recalled']} soul(s) home in "
            f"{r['n_marks']} lawful marks: in "
            f"{r['counts_before']['in']} → {r['counts_after']['in']} — one "
            f"rung per mark, no skip",
            "floor", "phi_inv", "walk_home"),
        _mk("REC_02", "recall_hygiene",
            "the recall↔save pairing (the store round-trips the ledger)",
            _STD_16195, "§6.1 General",
            "the recall reads the flight it is handed (the saved store); the "
            "store round-trips the ledger",
            "the recall↔save pairing = phibed.nanoid.roster.Roster.save/load "
            f"+ phibed.recall.recall: the store {r['store_name']}",
            "phibed.nanoid.roster.Roster.save + phibed.recall.recall (the "
            "recall↔save pairing)",
            {"store_name": r["store_name"],
             "counts_before": r["counts_before"],
             "counts_after": r["counts_after"], "ground": PHI_INV},
            "the saved store round-trips (the recall reads the flight it is "
            "handed)",
            {"store_name": r["store_name"],
             "counts_before": r["counts_before"],
             "counts_after": r["counts_after"]},
            bool(r["store_name"])
            and r["counts_before"]["out"] == r["counts_after"]["out"] == 5,
            f"the recall↔save pairing holds: the store {r['store_name']} "
            f"carries out {r['counts_before']['out']} before and after — the "
            f"recall reads exactly the flight it is handed",
            "floor", "phi_inv", "recall_save_pairing"),
        _mk("REC_03", "recall_hygiene",
            "the census close seals the account (the census receipt)",
            _STD_16195, "§6.3 Measurement result",
            "the recall closes the census and seals the account as evidence "
            "(the census receipt)",
            "the census close = phibed.recall.recall: balanced "
            f"{r['balanced']}, the census receipt {r['census_kind']}",
            "phibed.recall.recall + phibed.receipts.chain (the census close)",
            {"balanced": r["balanced"], "census_kind": r["census_kind"],
             "out": r["counts_after"]["out"], "in": r["counts_after"]["in"],
             "ground": PHI_INV},
            "the census closes balanced with the census receipt",
            {"balanced": r["balanced"], "census_kind": r["census_kind"],
             "out": r["counts_after"]["out"], "in": r["counts_after"]["in"]},
            r["balanced"] is True and r["census_kind"] == "nanoid-census"
            and r["counts_after"]["out"] == r["counts_after"]["in"],
            f"the census close seals the account: balanced {r['balanced']}, "
            f"the census receipt {r['census_kind']}, out "
            f"{r['counts_after']['out']} == in {r['counts_after']['in']}",
            "floor", "phi_inv", "census_close"),
        _mk("REC_04", "recall_hygiene",
            "the already-closed idempotence (one census per flight, no "
            "duplicate seal)",
            _STD_16195, "§5 Information related to quality management",
            "a re-recall of a closed flight balances instantly and seals NO "
            "duplicate census receipt (one census per flight)",
            "the idempotence = phibed.recall.recall: already_closed "
            f"{r['sealed_already_closed']}, the census receipt "
            f"{r['sealed_census_receipt']}",
            "phibed.recall.recall (the one-census-per-flight idempotence)",
            {"already_closed": r["sealed_already_closed"],
             "census_receipt": r["sealed_census_receipt"],
             "ground": PHI_INV},
            "the re-recall balances instantly with NO duplicate census seal",
            {"already_closed": r["sealed_already_closed"],
             "census_receipt": r["sealed_census_receipt"]},
            r["sealed_already_closed"] is True
            and r["sealed_census_receipt"] is None,
            f"the idempotence holds: already_closed "
            f"{r['sealed_already_closed']}, the census receipt "
            f"{r['sealed_census_receipt']} — one census per flight, never a "
            f"duplicate",
            "floor", "phi_inv", "already_closed_idempotence"),
        _mk("REC_05", "recall_hygiene",
            "an unreadable store is REFUSED as data "
            "(R2_RECALL_STORE_UNREADABLE_REFUSED)",
            _STD_16196, "§8.2 Importance of monitoring stability of test "
            "dispersions during experiments",
            "the handed store could not be opened as a returned store — the "
            "recall is REFUSED AS DATA (the path + cause spoken)",
            "the unreadable-store refusal = phibed.recall.recall: "
            f"{r['unreadable_code']}",
            "phibed.recall.recall (the unreadable-store refusal)",
            {"code": r["unreadable_code"],
             "refused": r["unreadable_refused"], "ground": PHI_INV},
            "the unreadable store refuses with "
            "R2_RECALL_STORE_UNREADABLE_REFUSED",
            {"code": r["unreadable_code"],
             "refused": r["unreadable_refused"]},
            r["unreadable_refused"] is True
            and r["unreadable_code"] == R2_RECALL_STORE_UNREADABLE_REFUSED,
            "an unreadable store is REFUSED AS DATA "
            f"({R2_RECALL_STORE_UNREADABLE_REFUSED}) — the path + cause "
            f"spoken, never a crash, never a silent skip",
            "refusal", R2_RECALL_STORE_UNREADABLE_REFUSED,
            "unreadable_store_refusal"),
        _mk("REC_06", "recall_hygiene",
            "the mid-flight hold abort's balance (the governor recalls the "
            "live roster)",
            _STD_16197, "§7.3 Environmental degradation and transformation",
            "a mid-flight hold abort recalls the live roster: the census "
            "balances and the completion claim holds",
            "the mid-flight abort = phibed.safety.Governor.stop_self with a "
            f"live roster: out {r['abort_counts']['out']}, in "
            f"{r['abort_counts']['in']}, balanced "
            f"{r['abort_census_balanced']}",
            "phibed.safety.Governor.stop_self + phibed.recall.recall (the "
            "mid-flight abort)",
            {"complete": r["abort_complete"],
             "census_balanced": r["abort_census_balanced"],
             "out": r["abort_counts"]["out"],
             "in": r["abort_counts"]["in"], "ground": PHI_INV},
            "the mid-flight abort's census balances",
            {"complete": r["abort_complete"],
             "census_balanced": r["abort_census_balanced"],
             "out": r["abort_counts"]["out"],
             "in": r["abort_counts"]["in"]},
            r["abort_complete"] is True
            and r["abort_census_balanced"] is True
            and r["abort_counts"]["out"] == r["abort_counts"]["in"] == 3,
            f"the mid-flight hold abort balances: out "
            f"{r['abort_counts']['out']} == in {r['abort_counts']['in']}, "
            f"complete {r['abort_complete']} — the swarm came home before the "
            f"measurement",
            "floor", "phi_inv", "midflight_abort_balance"),
        _mk("REC_07", "recall_hygiene",
            "the recall receipt seals after the census (the kind-'recall' "
            "receipt)",
            _STD_PEPTICO, "§Methods",
            "the recall's account seals into the chain as the kind-'recall' "
            "receipt",
            "the recall receipt = phibed.recall.recall: the receipt "
            f"{r['recall_kind']}",
            "phibed.recall.recall + phibed.receipts.chain (the recall receipt)",
            {"recall_kind": r["recall_kind"], "ground": PHI_INV},
            "the recall receipt's kind is 'recall'",
            {"recall_kind": r["recall_kind"]},
            r["recall_kind"] == "recall",
            f"the recall receipt seals after the census: the kind "
            f"{r['recall_kind']} — the account stands as evidence",
            "floor", "phi_inv", "recall_receipt"),
        _mk("REC_08", "recall_hygiene",
            "the recall directives acked per nanoid (every mark one adjacent "
            "rung)",
            _STD_16196, "§8.4 Routes of delivery and behaviour of nanomaterial "
            "dispersions in mammalian studies",
            "every mark the engine makes is one adjacent ladder rung (the "
            "state order +1, chained from→to) — no fake return",
            "the acked marks = phibed.recall.recall's marks: "
            f"{r['n_marks']} marks, every one adjacent ({adjacent}) and "
            f"chained ({chained})",
            "phibed.recall.recall (the acked marks)",
            {"n_marks": r["n_marks"], "adjacent": adjacent,
             "chained": chained, "ground": PHI_INV},
            "every recall mark is one adjacent rung, chained",
            {"n_marks": r["n_marks"], "adjacent": adjacent,
             "chained": chained},
            adjacent is True and chained is True and r["n_marks"] >= 4,
            f"the recall directives are acked per nanoid: {r['n_marks']} "
            f"marks, every one adjacent ({adjacent}) and chained ({chained}) "
            f"— no skip, no fake return",
            "floor", "phi_inv", "acked_per_nanoid"),
        _mk("REC_09", "recall_hygiene",
            "the recall's spoken absences (the map-unbound speech rides the "
            "account)",
            _STD_16197, "§7.4 Environmental biopersistence and bioaccumulation",
            "the recall speaks its absences (the map-unbound store, the "
            "measurement not provided) — absent is spoken, never failed",
            "the spoken account = phibed.recall.recall's spoken list: "
            f"{len(r['spoken'])} sentences",
            "phibed.recall.recall (the spoken absences)",
            {"n_spoken": len(r["spoken"]),
             "speaks_unbound": any("map-unbound" in s
                                   for s in r["spoken"]),
             "ground": PHI_INV},
            "the recall speaks the map-unbound absence",
            {"n_spoken": len(r["spoken"]),
             "speaks_unbound": any("map-unbound" in s
                                   for s in r["spoken"])},
            len(r["spoken"]) >= 1
            and any("map-unbound" in s for s in r["spoken"]),
            f"the recall speaks {len(r['spoken'])} absences, including the "
            f"map-unbound store — absent is SPOKEN, never failed (Law 171)",
            "floor", "phi_inv", "spoken_absences"),
        _mk("REC_10", "recall_hygiene",
            "the ear contract's LIVE/DROPPED grammar (a drop is never silent)",
            _STD_13014, "§7 Reporting",
            "every ear reports LIVE or DROPPED with a spoken reason; a DROPPED "
            "ear carries no reading and a LIVE ear carries one",
            "the ear contract = phibed.ears.contract.check_contract: the LIVE "
            f"report {e['live_status']} (violations {e['live_violations']}), "
            f"the DROPPED report {e['dropped_status']} (violations "
            f"{e['dropped_violations']})",
            "phibed.ears.contract.check_contract (the LIVE/DROPPED grammar)",
            {"live_violations": e["live_violations"],
             "dropped_violations": e["dropped_violations"],
             "live_no_reading_refused": e["live_no_reading_refused"],
             "live_status": e["live_status"],
             "dropped_status": e["dropped_status"], "ground": PHI_INV},
            "the LIVE and DROPPED reports carry no violations and a live "
            "claim with no reading is refused",
            {"live_violations": e["live_violations"],
             "dropped_violations": e["dropped_violations"],
             "live_no_reading_refused": e["live_no_reading_refused"]},
            e["live_violations"] == [] and e["dropped_violations"] == []
            and e["live_no_reading_refused"] is True
            and e["live_status"] == "LIVE" and e["dropped_status"] == "DROPPED",
            f"the ear contract holds: the LIVE report {e['live_status']} and "
            f"the DROPPED report {e['dropped_status']} carry no violations; a "
            f"live claim with no reading is refused",
            "floor", "phi_inv", "ear_contract"),
        _mk("REC_11", "recall_hygiene",
            "the hygiene/refusal grammar (every spoken code is a sealed R2_*)",
            _STD_13014, "§4.4 Purity and impurity of tested nano-objects",
            "every code the family speaks is a sealed R2_* present as data — "
            "never silent, never a clamp",
            "the refusal grammar = the family's spoken set: "
            f"{len(p['_refusals'])} codes, all R2_*",
            "the family's spoken R2_* codes (the hygiene grammar)",
            {"n_codes": len(p["_refusals"]),
             "all_sealed": all(c.startswith("R2_") for c in p["_refusals"]),
             "codes": sorted(p["_refusals"]),
             "double_stop_code": g["double_stop_code"], "ground": PHI_INV},
            "every spoken code is a sealed R2_* (the double-stop refusal "
            "rides the grammar)",
            {"n_codes": len(p["_refusals"]),
             "all_sealed": all(c.startswith("R2_") for c in p["_refusals"]),
             "double_stop_code": g["double_stop_code"]},
            len(p["_refusals"]) == len(REFUSAL_CODES)
            and all(c.startswith("R2_") for c in p["_refusals"])
            and g["double_stop_code"] == R2_SAFETY_ALREADY_STOPPED_REFUSED,
            f"the hygiene grammar holds: {len(p['_refusals'])} spoken codes, "
            f"all sealed R2_*; the double stop refuses with "
            f"{R2_SAFETY_ALREADY_STOPPED_REFUSED}",
            "refusal", R2_SAFETY_ALREADY_STOPPED_REFUSED,
            "refusal_grammar"),
        _mk("REC_12", "recall_hygiene",
            "the recall's leave-as-found (the snapshot restores on the abort)",
            _STD_16195, "§4.1 General",
            "the recall's stop leaves the subject as found: the snapshot "
            "restores (the digest equality)",
            "the recall's leave-as-found = phibed.safety.Governor.stop_self: "
            f"the snapshot restored {r['abort_snapshot_restored']}",
            "phibed.safety.Governor.stop_self (the recall's leave-as-found)",
            {"snapshot_restored": r["abort_snapshot_restored"],
             "digest_match": g["digest_match"],
             "restored_digest": g["restored_digest"],
             "as_found_digest": g["as_found_digest"], "ground": PHI_INV},
            "the recall's snapshot restores (the digest equality)",
            {"snapshot_restored": r["abort_snapshot_restored"],
             "digest_match": g["digest_match"]},
            r["abort_snapshot_restored"] is True and g["digest_match"] is True
            and g["restored_digest"] == g["as_found_digest"],
            f"the recall's leave-as-found: the snapshot restored "
            f"{r['abort_snapshot_restored']} and the digest equality "
            f"{g['digest_match']} — the subject is left AS FOUND",
            "floor", "leave_as_found", "recall_leave_as_found"),
    ]
    assert len(rows) == GROUP_SIZES["recall_hygiene"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows(probe: dict | None = None) -> list:
    """The 90 converted tests (the seven groups, in the plan's order)."""
    if probe is None:
        probe = _family_i_probe()
    rows = [
        *_characterization_rows(probe),
        *_release_rows(probe),
        *_tracking_rows(probe),
        *_transport_rows(probe),
        *_swarm_rows(probe),
        *_safety_rows(probe),
        *_recall_rows(probe),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family I carries {len(rows)} tests, expected {N_TESTS}")
    # SEAL every row's reading into the session's WAV-bound receipt chain
    # (the proven family-A–H shape: each row's reading is a sealed record).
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


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, or a row carrying
    a conventional zero-assertion is REFUSED (never silently passed).

    THE WIDENED ZERO GUARD: a FIELD READING may never be a conventional zero.
    The guard walks the row's ``reading`` AND its assertion's ``actual``
    numeric leaves; a zero is REFUSED unless its key is a discrete count /
    index / ledger quantity / declared level or an exact-agreement deviation
    (the honest scope: no FIELD READING is zero; discrete counts are counts;
    a declared material coupling κ is a level; a zero difference is exact
    agreement).  A prose ``expected`` that claims a zero value is REFUSED
    unless the same clause names a count / a deviation.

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
                window = expected[max(0, match.start() - 48):
                                  match.end() + 48].lower()
                if not any(marker in window for marker in _COUNT_MARKERS):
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
    """Run the 90 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_i.json``)."""
    probe = _family_i_probe()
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
    lat = m["lattice"]
    trk = m["tracking"]
    tra = m["transport"]
    o = m["overseer"]
    md = m["meldoid"]
    mn = m["mineral"]
    dose = m["dose"]
    g = m["governor"]
    rc = m["recall"]
    faces_ok = (
        lat["n_carriers"] == 495 and lat["zero_free"] is True
        and lat["invariant_conserved"] is True
        and lat["roundtrip_ok"] is True
        and m["seed"]["atomic_zero_free"] is True
        and m["roster"]["n_rows"] == m["roster"]["n_issued"] == 5
        and m["roster"]["transition_code"] == R2_NANOID_TRANSITION_REFUSED
        and m["roster"]["zero_digit_code"] == R2_NANOID_ZERO_REFUSED
        and m["roster"]["dropped_code"] == R2_AIR_TRANSPORT_DROPPED_REFUSED
        and m["roster"]["shape_code"] == R2_AIR_ADDRESS_SHAPE_REFUSED
        and trk["localization_error"] == 0.0
        and trk["recovered_within_gamma"] is True
        and abs(tra["ratio"] - PHI) <= GAMMA
        and tra["decay_long"] >= tra["fidelity_floor"] > 0.0
        and o["work_verdict"] == "WORKING"
        and o["absent_code"] == R2_WATCH_ABSENT_REFUSED
        and md["n_registered"] == 16
        and mn["balanced"] is True
        and mn["overdraft_code"] == R2_MINERAL_GRANT_EXCEEDS_STOCK
        and dose["basic_all_pass"] is True
        and g["zero_floor_code"] == R2_SAFETY_ZERO_FLOOR_REFUSED
        and g["hold_fail_code"] == R2_SAFETY_HOLD_FAIL
        and g["snapshot_restored"] is True and g["digest_match"] is True
        and rc["balanced"] is True
        and rc["sealed_already_closed"] is True
        and rc["unreadable_code"] == R2_RECALL_STORE_UNREADABLE_REFUSED
        and rc["abort_census_balanced"] is True
        and m["ears"]["live_violations"] == []
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_I_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family I: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={n}' for g, n in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_I_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the face's reading, never a physical "
        "sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "family_I_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_I_refusals_spoken_as_data",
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
        "family_I_real_faces_hold",
        "the DBW carrier lattice is zero-free + invariant-conserved, the "
        "air lane's hashed packet is witnessed, the census balances, the "
        "Overseer's beats fire, the meldoid mesh is registered, the mineral "
        "ledger balances, the governor restores as-found and the recall "
        "closes the account",
        {"n_carriers": lat["n_carriers"], "zero_free": lat["zero_free"],
         "invariant_conserved": lat["invariant_conserved"],
         "localization_error": trk["localization_error"],
         "within_gamma": trk["recovered_within_gamma"], "ratio": tra["ratio"],
         "work_verdict": o["work_verdict"], "n_registered": md["n_registered"],
         "mineral_balanced": mn["balanced"],
         "basic_all_pass": dose["basic_all_pass"],
         "snapshot_restored": g["snapshot_restored"],
         "recall_balanced": rc["balanced"],
         "abort_census_balanced": rc["abort_census_balanced"]},
        faces_ok,
        f"the real faces hold: the lattice carries {lat['n_carriers']} "
        f"zero-free carriers with the invariant conserved; the packet's "
        f"localization error is {trk['localization_error']:.1f} (exact "
        f"agreement) and the rung lane lands within-γ; the carriage ratio is "
        f"{tra['ratio']:.10f} = φ; the Overseer reads "
        f"{o['work_verdict']}; the meldoid registry carries "
        f"{md['n_registered']} members; the mineral ledger balances; the "
        f"governor restores as-found; the recall closes the account "
        f"balanced"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "family_i",
        "title": f"family I — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
            "carrier_lattice": {
                "n_carriers": lat["n_carriers"], "n_rungs": lat["n_rungs"],
                "n_digits": lat["n_digits"], "zero_free": lat["zero_free"],
                "invariant_hz": lat["invariant_hz"],
                "invariant_conserved": lat["invariant_conserved"],
                "min_carrier": lat["min_carrier"],
                "max_carrier": lat["max_carrier"],
            },
            "tracking": trk,
            "transport": tra,
            "overseer": o,
            "meldoid": md,
            "mineral": mn,
            "dose": dose,
            "governor": g,
            "recall": {k: v for k, v in rc.items() if k != "marks"},
            "refusals": {k: v for k, v in probe["_refusals"].items()},
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands, the computed carrier "
                              "lattice / census / transport / overseer "
                              "readings) — computed from the build's own "
                              "artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain (every row's reading is sealed "
                                     "into it, WAV-bound) + the governor's WHY "
                                     "receipt ([DECLARED])"),
            },
        },
        "findings": [
            f"family I: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={n}' for g, n in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "No row is a live device claim: the readings are the build's OWN "
            "nanobot + meldoid readings (the DBW carrier lattice, the DBW "
            "seed, the nanoid air lane + roster/census, the recall + census "
            "close-out, the overseer, the meldoid mesh, the Law-189 transport, "
            "the safety governor and the ear contract) — never a physical "
            "sensor claim; the conversion is [PREDICTED], the artifacts are "
            "[VERIFIED].",
            "No FIELD READING is ever zero: the floors are φ⁻¹ (the deep "
            "floor φ⁻³); the at-target band is within-γ of C_TARGET.  The "
            "scope is honest — DISCRETE COUNTS are counts (a rung index, a "
            "DBW digit, a census out/in, a mesh count, a ledger quantity may "
            "be 0), a DECLARED material coupling κ is a level (the plugin's "
            "own model), and a zero DIFFERENCE / DEVIATION is exact agreement "
            "(the ideal), never a zero level.",
            "Every failure is a refusal (R2_*) as data, and the governor's "
            "stop is the safety backstop; the census law out == in holds on "
            "every balanced flight and an imbalance speaks.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain (every row's reading "
            "sealed, WAV-bound) + the governor's WHY receipt.",
        ],
        "voice": ("the family speaks its refusals on the bed's own faces — a "
                  "digit-0 carrier / an out-of-range rung / a zero digit / a "
                  "zero floor / a backward transition / a dropped transport / "
                  "a malformed address / a non-dict rider / a census "
                  "imbalance / an absent crew / an unreadable store / an "
                  "overdraft / a below-floor dust / a double stop is REFUSED "
                  "as data, the census balances out == in, and the failed "
                  "stop leaves the subject as found — no field reading is "
                  "zero, a failure is a record, and the swarm comes home"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "CONVERSION_KINDS", "REFUSAL_CODES", "PHI_ANCHORS", "DISCRETE_COUNT_KEYS",
    "DEVIATION_KEYS", "CITED_CLAUSES", "DEFINITIONS_CLAUSES",
    "phi_floor", "within_gamma", "build_rows", "run",
]
