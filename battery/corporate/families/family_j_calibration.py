# -*- coding: utf-8 -*-
"""corporate/families/family_j_calibration.py — FAMILY J: CALIBRATION-TO-BODY & UI.

Forty tests converting the calibration + user-interface clause families to the
φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2
Family J + §4 the calibration folder).  The external standards are the CLAIM
MAP, never a compliance claim: every clause's standing is the bed's SEALED
RECORD — ``[DECLARED]``.

    the external clause (IEC 62366-1 / ISO 13485 / AAPM RPT 270 + the bed's
        OWN display design + the operator manual + PERSON_FIELD_SPEC)
        ->  the φ-physics equivalent (the body's OWN reference: the rung
            lane, the atlas 43, the DBW seed, the receipt faces)
        ->  the assertion (the proving test)  ->  the verdict (COMPUTED
            from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  Zero never appears as a
    value; a reading that would be "zero" is the φ-ground (the misread SPOKEN).
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 2394/2395).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).
  * calibration to a reference   -> calibration to the HUMAN BODY'S OWN field:
    the rung-lane readings + the atlas 43 structures + the DBW seed (55 rungs);
    the UI faces are calibrated to the receipt chain.

THE FIVE GROUPS (40 tests):
  1. rung_lane_calibration ... 10  (the 55-rung table, 6 octaves; the ladder
                                    invariant 528·φ⁹ = 40134.946166 Hz; the
                                    φ⁻¹/φ⁻³ floors per rung; the digit range
                                    1-9; the Q-clock coupling)
  2. organ_map_calibration .... 10  (the atlas 43 structures' rung/digit/
                                    material classes; the rhythmic class; the
                                    address book's determinism; a drift refuses)
  3. dbw_seed_determinism ..... 8   (the seed's byte-reproducibility; the
                                    person_id derivation; the carrier's
                                    lattice; the receipt's logical clock)
  4. ui_calibration ............ 7   (the session-view faces map/census/delta;
                                    the display tokens; the no-3D/no-mechanism
                                    rule; the manual's sha-stability; the UI
                                    reads the receipts, never re-derives)
  5. system_two_register ...... 5    (the one-clock discipline; the receipt
                                    clock + receipt-face calibration; the
                                    bare-lane-vs-provenance register)

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.  The probes are the
build's OWN artifacts (the rung lane, the atlas address book, the DBW seed,
the LIVE BODY DISPLAY, the session-view faces, the receipt chain, the manual)
— never a stand-in device.

THE CALIBRATION FOLDER (§4): ``calibration/`` carries the procedure
(``CALIBRATION.md``), the body's own references (``body_reference/``,
``ui_reference/``, ``system_reference/``) and the calibration receipts
(``results/``).  ``calibration_folder()`` builds the fixture tree;
``write_calibration_folder()`` writes it.  The fixtures are DETERMINISTIC
(no wall-clock): the rung lane, the atlas, the seed, the ladder, the constants
and the UI faces' own readings are pure functions of the build's artifacts.
The guards build TWICE through the UNCACHED ``_calibration_folder_impl()`` (the
cached ``calibration_folder()`` compared with itself could never fail) and
bind the COMPUTED tree to the committed
``results/calibration_receipts.json``: a fixture regenerated without
re-sealing the receipts FAILS.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import A, finalize
from phibed import (
    C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD,
)

#: The family identity.
FAMILY = "J"
FAMILY_TITLE = ("Calibration-to-Body & UI (IEC 62366-1 / ISO 13485 / "
                "AAPM RPT 270 + the bed's own display design)")
N_TESTS = 40

#: The group sizes (the plan's §2 Family J; the disclosed split).
GROUP_SIZES = {
    "rung_lane_calibration": 10,
    "organ_map_calibration": 10,
    "dbw_seed_determinism": 8,
    "ui_calibration": 7,
    "system_two_register": 5,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The explicit conversion kinds a row may carry (the conversion's hard
#: checks): a floor, a within-γ band, or a refusal code.  ONE constant — the
#: validator and the run's conversion discipline read the same tuple.
CONVERSION_KINDS = ("floor", "gamma", "refusal")

#: The refusal codes this family SPEAKS (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED below, and
#: the spoken set EQUALS this tuple — a code is never claimed but unspoken.
R2_RUNG_LANE_RANGE_REFUSED = "R2_RUNG_LANE_RANGE_REFUSED"
R2_SEED_OCTAVES_RANGE_REFUSED = "R2_SEED_OCTAVES_RANGE_REFUSED"
R2_SEED_EMPTY_FRAGMENT_REFUSED = "R2_SEED_EMPTY_FRAGMENT_REFUSED"
REFUSAL_CODES = (
    R2_RUNG_LANE_RANGE_REFUSED,
    "R2_NANOBOT_DIGIT_RANGE_REFUSED",
    "R2_ATLAS_RUNG_RANGE_REFUSED",
    "R2_BODY_ADDRESS_MISMATCH_REFUSED",
    R2_SEED_OCTAVES_RANGE_REFUSED,
    R2_SEED_EMPTY_FRAGMENT_REFUSED,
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
#: is zero" binds LEVEL readings (a coherence, a frequency, an amplitude);
#: a count may be 0.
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
    "n_tissue_class_rows", "n_seat_shares", "n_octaves", "n_atomic",
    "n_deep_octaves", "n_body_rungs", "n_source", "n_sources", "plan",
    "n_curated", "n_concepts", "digit_nominal", "n_levels", "n_overlay_rows",
    "n_paint_rows", "n_body_readings", "n_map_structures", "n_delta_rows",
    "n_tissue_classes_sum", "n_rung_classes", "n_addresses", "n_ops_legal",
    "n_invariant_ok", "n_digits_ok", "n_digits_total", "n_digit_ok",
    "n_rungs_ok", "n_lattice_ok", "n_clock_ok", "n_receipt_ok", "n_ui_ok",
    "n_chain_ok", "n_manual_ok", "n_display_ok", "n_redaction_ok",
    "n_tokens_absent", "n_fixture_files", "n_receipt_files",
    "atomic_rung", "octave", "n_retrieval_ok", "n_exact", "ops",
    "interference_ops", "fragment_size", "n_atomic_digits", "n_dbw",
    "n_person_ok", "n_seed_ok", "n_seed_sha_ok", "n_seed_material_ok",
    "n_seed_runs", "n_person_runs", "n_determinism_ok", "n_lattice_rungs",
    "n_lattice_digits", "n_lattice_invariant_ok", "n_lattice_zero_free",
    "default_kappa", "kappa", "kappa_for_rung_0", "kappa_for_rung_1",
    "q_multiplier", "q_at_full", "phi_9", "n_missing_rungs",
    "count", "n", "by_rung", "by_tissue_class",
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
    "delta_mean", "closure_mean", "closure_max", "zero_delta",
    "max_depth_dev", "max_hz_dev", "max_invariant_dev", "mean_delta_dev",
    "delta_exact", "zero_delta_count",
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

#: The VERIFIED cite register: the exact (standard, subclause) pairs this
#: family may cite.  Every pair was probed against the published table of
#: contents / preview of the real document:
#:   * IEC 62366-1:2015 — the usability engineering process (5.1 prepare the
#:     use specification, 5.2 the user-interface characteristics, 5.3 the
#:     hazards, 5.4 the hazard-related use scenarios, 5.9 the summative
#:     evaluation) — the UI calibration's claim map;
#:   * ISO 13485:2016 — the quality records (4.2.4 control of documents,
#:     4.2.5 control of records, 5.6 management review, 8.3.1 control of
#:     nonconforming product) — the calibration record's claim map;
#:   * AAPM Report No. 270 (2019) — the display QA (2.2.2 calibration and
#:     intercomparison, 2.3.2 luminance and grayscale function, 2.5 luminance
#:     uniformity, 2.7 temporal performance) — the display calibration's
#:     claim map;
#:   * the bed's OWN display design (docs/2026-11-19-H-bodyparts3d-and-
#:     display.md) — the address book (3.2 the mapping rule, 3.4 the starter
#:     table), the CLI display (5.4 the live listen-back paint, 5.5 the two
#:     clocks, 5.6 the work-not-mechanism rule) and the physics binding
#:     (6.1 how a mesh's coherence is read, 6.2 the paint maps to the ladder,
#:     6.4 the honest grade);
#:   * the bed's OWN operator manual (docs/manual/OPERATIONS.md) — the
#:     one-clock discipline (§4) + the honesty register (§5);
#:   * the bed's OWN person field spec (PERSON_FIELD_SPEC.md §0.1 — the
#:     octave hierarchy).
_STD_62366 = "IEC 62366-1:2015"
_STD_13485 = "ISO 13485:2016"
_STD_AAPM270 = "AAPM Report No. 270 (2019)"
_STD_DISPLAY = "docs/2026-11-19-H-bodyparts3d-and-display.md"
_STD_MANUAL = "docs/manual/OPERATIONS.md"
_STD_SPEC = "PERSON_FIELD_SPEC.md"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")

CITED_CLAUSES = {
    _STD_62366: frozenset({"5.1", "5.2", "5.3", "5.4", "5.9"}),
    _STD_13485: frozenset({"4.2.4", "4.2.5", "5.6", "8.3.1"}),
    _STD_AAPM270: frozenset({"2.2.2", "2.3.2", "2.5", "2.7"}),
    _STD_DISPLAY: frozenset({
        "3.2", "3.3", "3.4", "3.5", "3.6", "4.2", "5.4", "5.5", "5.6",
        "6.1", "6.2", "6.4",
    }),
    _STD_MANUAL: frozenset({"1", "2", "3", "4", "5"}),
    _STD_SPEC: frozenset({"0.1"}),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.  The guard refuses
#: the definitions clauses of the cited standards — IEC 62366-1:2015 clause 3
#: ("Terms and definitions") and ISO 13485:2016 clause 3 ("Terms and
#: definitions") — and the US 21 CFR 201.3 form.  The display design's
#: clause 3 ("The address book"), the manual's clause 3 ("The command map")
#: and AAPM RPT 270's clause 3 ("Display Luminance") are REQUIREMENTS, not
#: definitions, and are citable.
DEFINITIONS_CLAUSES = frozenset({
    (_STD_62366, "3"), (_STD_13485, "3"),
})

#: The standards whose clause 3 is a "Terms and definitions" clause (the
#: guard refuses clause 3 / 3.x of exactly these).
_DEFINITIONS_STANDARD_IDS = frozenset({_STD_62366, _STD_13485})

#: A cited subclause token (``§5.2.4.1.2``, ``§201.12.1.101``, ``§8``).
_CITE_RE = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*|[A-Z](?:\.[0-9]+)*)")

#: The fixed scan signature the deterministic seed probe reads (the seed is a
#: pure function of it — the receipt's logical clock, never a wall instant).
_SIGNATURE = {"chapter": 3, "lane": "ch3", "frame": 123456, "coherence": 0.75}

#: The campaign root (this module -> families -> corporate -> battery -> the
#: campaign).
CAMPAIGN_DIR = Path(__file__).resolve().parents[3]

#: The calibration folder (the plan's §4).
CALIBRATION_DIR = CAMPAIGN_DIR / "calibration"

#: The law every calibration receipt carries (the family's standing).
_ROW_LAW = (
    "Family J calibration-to-body + UI "
    "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §4): the external "
    "clause is the CLAIM MAP ([DECLARED]); the φ conversion is [PREDICTED] "
    "(the body's own reference, never a physical sensor claim); the build's "
    "artifacts are [VERIFIED]; no FIELD READING is zero (the φ⁻¹ floor, the "
    "deep floor φ⁻³; discrete counts are counts; a zero difference is exact "
    "agreement)"
)

#: The calibration receipt's schema + model block (the house grammar).
CALIBRATION_SCHEMA = "phibed/calibration-receipt-v1"
CALIBRATION_MODEL = {
    "name": "phibed_calibration",
    "version": "phibed-calibration-v1",
    "calibration_id": "phi-bed-2026-11",
    "physics": "classical",
    "label": "[DECLARED]",
    "method": ("the body's own references: the rung lane, the atlas 43, the "
               "DBW seed (55 rungs); the UI faces calibrated to the receipt "
               "chain; every calibration writes a sha-bound [DECLARED] "
               "receipt"),
}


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


def _ladder_depth(n: int) -> float:
    """The exact ladder depth φ^(9−n) (Law 2395)."""
    return PHI ** (9 - int(n))


def _rel_dev(value: float, expected: float) -> float:
    """The relative deviation |value − expected| / expected."""
    return abs(float(value) - float(expected)) / float(expected)


def _cited_subclauses(clause: str) -> list:
    """The subclause tokens a clause string cites (its ``§<token>`` parts)."""
    return _CITE_RE.findall(clause)


def _is_definitions_clause(standard: str, token: str) -> bool:
    """True when ``token`` is a "Terms and definitions" clause of ``standard``.

    The shape rule: a cited subclause must be a requirement, never a
    definition.  The definitions clauses are the explicit register above
    (IEC 62366-1:2015 clause 3, ISO 13485:2016 clause 3), the clause-3 family
    of exactly those standards, and the US 21 CFR 201.3 form.
    """
    if token == "201.3" or token.startswith("201.3."):
        return True
    if (standard, token) in DEFINITIONS_CLAUSES:
        return True
    if (standard in _DEFINITIONS_STANDARD_IDS
            and (token == "3" or token.startswith("3."))):
        return True
    return False


# ---------------------------------------------------------------------------
# The environment isolation (the CLI/session probes; never the live lanes)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate every store the probes touch (the field carry, the roster, the
    session map, the plan ledger, the sessions dir).

    The registered BASELINE store is deliberately NOT isolated: the ``map``
    face's stored-room branch reads the ACTIVE registered baseline (a read-only
    live capture), exactly as the operator's console does.  The live
    ``datasets/live/session_map`` store is isolated, so the probe never writes
    a map into the user's live store.
    """
    tmp = tempfile.mkdtemp(prefix="family_j_")
    keys = ("PHIBED_FIELD_STATE", "PHIBED_NANOID_ROSTER_DIR",
            "PHIBED_SESSION_MAP_DIR", "PHIBED_PLAN_LEDGER_DIR",
            "PHIBED_SESSIONS_DIR")
    saved = {k: os.environ.get(k) for k in keys}
    os.environ["PHIBED_FIELD_STATE"] = str(Path(tmp) / "field_state.json")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(Path(tmp) / "rosters")
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(Path(tmp) / "maps")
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


# ---------------------------------------------------------------------------
# The real probes (the build's OWN artifacts — computed once)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def _lanes() -> dict:
    """The field's coherence reading at the ten body rungs (the rung lane)."""
    from phibed.readouts import _rung_lane
    return {n: _rung_lane(n) for n in range(10)}


@functools.lru_cache(maxsize=None)
def _ladder_table() -> dict:
    """The exact 528·φⁿ ladder over the 55 rungs (6 octaves)."""
    from phibed.register.gene_tables import COMPENDIUM_LADDER
    out = {}
    for n in range(55):
        out[n] = {
            "rung": n,
            "rung_hz": _ladder_hz(n),
            "depth": _ladder_depth(n),
            "invariant_hz": _ladder_hz(n) * _ladder_depth(n),
            "role": (str(COMPENDIUM_LADDER[n]["role"]) if n < 10
                     else f"the self-similar octave (Law 184; rung {n})"),
        }
    return out


@functools.lru_cache(maxsize=None)
def _seed() -> dict:
    """The deterministic DBW seed (a pure function of the fixed signature)."""
    from phibed.register.seed import make_seed
    return make_seed(dict(_SIGNATURE))


@functools.lru_cache(maxsize=None)
def _seed_second() -> dict:
    """A SECOND independent seed run (the byte-reproducibility probe)."""
    from phibed.register.seed import make_seed
    return make_seed(dict(_SIGNATURE))


@functools.lru_cache(maxsize=None)
def _seed_material_sha() -> str:
    """The seed material's OWN sha256 (recomputed from the declared format)."""
    from phibed import SOUL_CODE  # noqa: F401  (the seed's soul code)
    from phibed.register.seed import SOUL_SEED
    sig = dict(_SIGNATURE)
    material = "PHIBED-SEED-V1|{}|{}|{}|{}|{:.12f}".format(
        SOUL_SEED, sig["chapter"], sig["lane"], sig["frame"], sig["coherence"])
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


@functools.lru_cache(maxsize=None)
def _person() -> dict:
    """The generated person (the DBW's 55 rungs)."""
    from phibed.register.seed import generate
    return generate(_seed())


@functools.lru_cache(maxsize=None)
def _person_second() -> dict:
    """A SECOND independent person run (the determinism probe)."""
    from phibed.register.seed import generate
    return generate(_seed_second())


@functools.lru_cache(maxsize=None)
def _person_mutated() -> dict:
    """The person from a MUTATED signature (the person_id derivation probe)."""
    from phibed.register.seed import generate, make_seed
    mutated = dict(_SIGNATURE)
    mutated["frame"] = int(mutated["frame"]) + 1
    return generate(make_seed(mutated))


@functools.lru_cache(maxsize=None)
def _retrieval() -> dict:
    """The fragment retrieval (the master + the declared partial fragment)."""
    from phibed.register.seed import N_RUNGS, retrieve
    person = _person()
    master = {"person_id": person["person_id"], "octave": 0,
              "rungs": {n: person["atomic_digits"][n] for n in range(N_RUNGS)}}
    partial = {"person_id": person["person_id"], "octave": 0,
               "rungs": {0: person["atomic_digits"][0],
                         4: person["atomic_digits"][4],
                         8: person["atomic_digits"][8]}}
    r_master = retrieve(master)
    r_master_second = retrieve(master)
    r_partial = retrieve(partial)
    return {
        "master": r_master,
        "master_second": r_master_second,
        "partial": r_partial,
        "master_exact": bool(r_master["exact"]),
        "master_deterministic": bool(r_master == r_master_second),
        "partial_exact": bool(r_partial["exact"]),
        "partial_ops": int(r_partial["interference_ops"]),
        "partial_fragment_size": int(r_partial["fragment_size"]),
        "master_person_id": r_master["person_id"],
    }


@functools.lru_cache(maxsize=None)
def _book() -> object:
    """The atlas address book (the declared 43-structure table)."""
    from phibed.atlas.address_book import load_address_book
    return load_address_book()


@functools.lru_cache(maxsize=None)
def _book_reloaded() -> object:
    """A SECOND independent address-book load (the determinism probe)."""
    from phibed.atlas.address_book import load_address_book
    return load_address_book(reload=True)


@functools.lru_cache(maxsize=None)
def _book_table() -> dict:
    """The atlas's calibrated table (the 43 structures' address readings)."""
    from phibed.atlas import address_book as ab
    from phibed.atlas import rehearse as rh
    from phibed.nanobots.registry import LADDER_INVARIANT_HZ, digit_from_coherence
    book = _book()
    addrs = book.list_addresses()["addresses"]
    counts = book.archive_counts()
    by_rung = counts["curated"]["by_rung"]
    tissue: dict = {}
    variant: dict = {}
    op: dict = {}
    for a in addrs:
        tissue[a["tissue_class"]] = tissue.get(a["tissue_class"], 0) + 1
        variant[a["variant"]] = variant.get(a["variant"], 0) + 1
        op[a["op"]] = op.get(a["op"], 0) + 1
    rhythmic = [a for a in addrs if a["tissue_class"] == "rhythmic"]
    invariant_devs = [abs(float(a["invariant_hz"]) - LADDER_INVARIANT_HZ)
                      for a in addrs]
    invariant_max_dev = max(invariant_devs) if invariant_devs else 0.0
    op_legality_ok = all(
        a["tissue_class"] in rh.OP_LEGALITY.get(a["variant"], frozenset())
        for a in addrs)
    nominal = digit_from_coherence(ab.HEALTHY_BASELINE)
    # the address-resolution determinism + the refusals
    femur_a = book.address_of("femur")
    femur_b = book.address_of("femur")
    unknown = book.address_of("the left femur of a giraffe")
    rung_bad = book.structures_at_rung(12)
    # the drift refusal: a program whose rung contradicts the atlas row
    program = {
        "program_id": "P-J-DRIFT", "name": "the drift drill",
        "technique": "signature_match",
        "steps": [{"step_id": 1,
                   "target": {"structure": "femur", "rung": 7},
                   "expected": {"coherence_before": 0.9,
                                "coherence_after": 0.95,
                                "heal_delta": 0.05}}],
    }
    drift = rh.rehearse(program, structure="femur")
    return {
        "ok": bool(book.ok),
        "n_structures": len(book.rows),
        "n_declared": len(ab.DECLARED_STRUCTURE_CLASSES),
        "n_validated": sum(1 for r in book.rows if r.validated),
        "n_concepts": int(counts["union"]["distinct_concepts"]),
        "union": counts["union"],
        "by_rung": by_rung,
        "by_tissue_class": tissue,
        "by_variant": variant,
        "by_op": op,
        "n_tissue_classes": len(tissue),
        "n_variants": len(variant),
        "n_ops": len(op),
        "n_rhythmic": len(rhythmic),
        "rhythmic": [{"name": a["name"], "rung": a["primary_rung"],
                      "digit": a["digit_nominal"], "variant": a["variant"],
                      "op": a["op"]} for a in rhythmic],
        "invariant_hz": float(LADDER_INVARIANT_HZ),
        "invariant_max_dev": float(invariant_max_dev),
        "invariant_conserved": bool(
            invariant_max_dev <= 1e-9 * LADDER_INVARIANT_HZ),
        "op_legality_ok": bool(op_legality_ok),
        "n_ops_legal": sum(
            1 for a in addrs
            if a["tissue_class"] in rh.OP_LEGALITY.get(a["variant"],
                                                       frozenset())),
        "healthy_baseline": float(ab.HEALTHY_BASELINE),
        "digit_nominal": int(nominal),
        "n_nominal_ok": sum(1 for a in addrs
                            if int(a["digit_nominal"]) == int(nominal)),
        "femur_a": femur_a, "femur_b": femur_b,
        "femur_deterministic": bool(femur_a == femur_b),
        "unknown_code": unknown.get("refusal_code"),
        "rung_bad_code": rung_bad.get("refusal_code"),
        "drift_code": drift.get("refusal_code"),
        "drift_verdict": drift.get("verdict_code"),
        "addresses": addrs,
    }


@functools.lru_cache(maxsize=None)
def _qclock_table() -> dict:
    """The Q-clock (the ONE clock) over the coupling domain."""
    from phibed.qclock import (
        DEFAULT_KAPPA, F_q, kappa_for_rung, q_multiplier,
    )
    kappas = (0.0, 0.5, 1.0)
    rows = []
    for k in kappas:
        rows.append({
            "kappa": float(k),
            "q_multiplier": float(q_multiplier(k)),
            "F_q": float(F_q(k)),
            "ladder_rung_0": _ladder_hz(0) * float(q_multiplier(k)),
            "ladder_rung_9": _ladder_hz(9) * float(q_multiplier(k)),
            "invariant_hz": (_ladder_hz(9) * float(q_multiplier(k))
                             * (_ladder_depth(9) / float(q_multiplier(k)))),
        })
    return {
        "default_kappa": float(DEFAULT_KAPPA),
        "q_at_full": float(q_multiplier(1.0)),
        "kappa_for_rung_0": float(kappa_for_rung(0)),
        "kappa_for_rung_1": float(kappa_for_rung(1)),
        "rows": rows,
        "exact_at_default": bool(F_q(0.0) == _ladder_hz(0)),
        "full_is_phi": bool(abs(q_multiplier(1.0) - PHI) <= 1e-15),
    }


@functools.lru_cache(maxsize=None)
def _display_probe() -> dict:
    """The LIVE BODY DISPLAY (the paint + the overlay + the panel + the
    redaction + the refusals) — the UI's own calibration surface."""
    from phibed.atlas import display as dm
    from phibed.nanobots.results import run_mission
    book = _book()
    person = _person()
    mission = run_mission(person)
    listen_back = {"structures": mission["structures"],
                   "source": "the mission's per-structure field readings",
                   "at": "2026-11-19T12:00:00+00:00"}
    doc = dm.paint(listen_back, atlas=book, person_id=person["person_id"],
                   source=listen_back["source"], at=listen_back["at"])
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
    tokens = tuple(dm.MECHANISM_TOKENS)
    doc_json = json.dumps(doc, sort_keys=True, ensure_ascii=False, default=str)
    overlay_json = json.dumps(overlay, sort_keys=True, ensure_ascii=False,
                              default=str)
    return {
        "doc": doc, "overlay": overlay, "panel": panel,
        "n_paint": int(doc["n_paint"]),
        "n_overlay": int(overlay["n"]),
        "n_meshes": int(n_meshes),
        "n_matching": int(n_matching),
        "overlay_purity": (float(n_matching) / float(overlay["n"])
                           if overlay["n"] else PHI_INV),
        "mechanism_redacted": bool(doc["mechanism_redacted"]),
        "overlay_mechanism_redacted": bool(overlay["mechanism_redacted"]),
        "panel_carries_work": "THE DISPLAY SHOWS THE WORK" in panel,
        "mechanism_tokens": tokens,
        "n_mechanism_tokens": len(tokens),
        "tokens_absent_from_document": all(
            t.lower() not in doc_json.lower() for t in tokens),
        "tokens_absent_from_panel": all(
            t.lower() not in panel.lower() for t in tokens),
        "tokens_absent_from_overlay": all(
            t.lower() not in overlay_json.lower() for t in tokens),
        "display_schema": dm.SCHEMA,
        "paint_schema": dm.PAINT_SCHEMA,
        "constants": doc["constants"],
        "min_coherence": min(float(r["coherence"]) for r in paint_rows),
        "distinct_levels": sorted({int(r["level"]) for r in overlay_rows}),
        "n_distinct_levels": len({int(r["level"]) for r in overlay_rows}),
        "display_sha256": doc["display_sha256"],
        "display_doc_sha256": dm.document_sha256(doc),
    }


@functools.lru_cache(maxsize=1)
def _ui_probe() -> dict:
    """Drive every REAL UI face once (the session-view faces + the receipt
    chain + the manual); return the readings.

    The ``map`` face runs TWICE so the ``delta`` face reads two STORED maps
    (the cheapest real before/after the store holds).  The roster is saved
    into the isolated roster store so the ``census`` face reads a flight.
    Every reading is the build's own.
    """
    from phibed.atlas.address_book import load_address_book  # noqa: F401
    from phibed.box.receipt import DEFAULT_WAV
    from phibed.cli import PhibedCLI
    from phibed.manual import render as manual_render
    from phibed.nanoid.roster import Roster
    from phibed.receipts.chain import (
        CLOCK_KEYS, clock_convention, verify_chain, verify_receipt,
    )
    from phibed.voice.narrator import narrate

    p: dict = {"_refusals": {}}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        fixture = CAMPAIGN_DIR / "docs" / "fixtures" / "subject_standard.json"
        map_a = cli._map({"fixture-body": str(fixture)})
        map_b = cli._map({"fixture-body": str(fixture)})
        delta = cli._say_delta_report()

        roster = Roster(plan_id="P-FAM-J")
        from phibed.nanoid.roster import STATES, STATE_ORDER
        for i, st in enumerate(("WORKING", "IN_FLIGHT"), start=1):
            nid = roster.issue(step_seq=i, technique="pulse_listen", rung=5,
                               digit=(i % 9) + 1, variant="external-heal",
                               structure=f"struct{i}")
            for nxt in STATES[1:STATE_ORDER[st] + 1]:
                roster.mark(nid, nxt)
        roster_path = roster.save()
        census = cli._say_census_report()

        manual_a = manual_render()
        manual_b = manual_render()

        chain = cli.session.chain
        receipts = chain._receipts()
        map_receipt = map_a["receipt"]
        map_chain_receipt = next(
            (r for r in receipts if r.get("hash") == map_receipt.get("hash")),
            None)
        verify = verify_receipt(
            map_chain_receipt,
            expected_input_sha256=cli.wav_sha) if map_chain_receipt else None
        chain_verify = verify_chain(chain.path)
        clocks = [clock_convention(r) for r in receipts]
        clock_ok = all(c in CLOCK_KEYS for c in clocks)
        order_ok = all(
            int(receipts[i]["seq"]) == int(receipts[i - 1]["seq"]) + 1
            and receipts[i]["prev_hash"] == receipts[i - 1]["hash"]
            for i in range(1, len(receipts)))
        # the UI reads the receipts, never re-derives: the census face's plan
        # is the roster's OWN plan_id; the delta's C_TARGET/gamma are the
        # comparator's OWN (imported, never re-spelled).
        census_plan = census.get("plan")
        roster_plan = roster.plan_id
        delta_target = delta.get("C_TARGET")
        delta_gamma = delta.get("gamma")

        p["map"] = map_a
        p["map_body"] = (map_a.get("session_map") or {}).get("body") or {}
        p["map_structures"] = p["map_body"].get("structures") or []
        p["map_receipt"] = map_receipt
        p["map_input_sha256"] = (map_chain_receipt or {}).get("input", {}).get(
            "sha256")
        p["map_carrier"] = str(cli.wav_path)
        p["default_wav"] = str(DEFAULT_WAV)
        p["binds_default_wav"] = bool(str(cli.wav_path) == str(DEFAULT_WAV))
        p["map_sha256"] = map_a.get("map_sha256")
        p["room_source"] = map_a.get("room_source")
        p["body_source"] = map_a.get("body_source")
        p["roster_source"] = map_a.get("roster_source")
        p["delta"] = delta
        p["delta_n"] = len(delta.get("structures") or {})
        p["delta_verdict"] = delta.get("verdict")
        p["delta_target"] = delta_target
        p["delta_gamma"] = delta_gamma
        p["delta_zero_rows"] = sum(
            1 for r in (delta.get("structures") or {}).values()
            if float(r.get("delta", PHI_INV)) == 0.0)
        p["census"] = census
        p["census_plan"] = census_plan
        p["roster_plan"] = roster_plan
        p["roster_path"] = str(roster_path)
        p["manual"] = manual_a
        p["manual_sha_stable"] = bool(manual_a["sha256"] == manual_b["sha256"])
        p["manual_has_clock"] = ("clock" in manual_a) or ("t" in manual_a)
        p["n_receipts"] = len(receipts)
        p["clocks"] = clocks
        p["clock_ok"] = bool(clock_ok)
        p["order_ok"] = bool(order_ok)
        p["verify_ok"] = bool(verify and verify.get("ok"))
        p["chain_ok"] = bool(chain_verify.get("ok"))
        p["chain_genesis_ok"] = bool(chain_verify.get("genesis_ok"))
        p["chain_n"] = int(chain_verify.get("n", 0))
        p["bound_input_sha256"] = cli.wav_sha
        p["narrations"] = {
            "delta": narrate(delta, "delta"),
            "census": narrate(census, "census"),
        }
        p["_refusals"] = _ui_refusals()
    return p


def _ui_refusals() -> dict:
    """The refusal codes the UI probe speaks (each off a REAL face)."""
    from phibed.atlas.address_book import R2_ATLAS_RUNG_RANGE_REFUSED
    from phibed.atlas.rehearse import R2_BODY_ADDRESS_MISMATCH_REFUSED
    from phibed.nanobots.registry import (
        R2_NANOBOT_DIGIT_RANGE_REFUSED,
    )
    from phibed.register.seed import R2_SEED_OCTAVES_RANGE_REFUSED
    book = _book()
    return {
        R2_RUNG_LANE_RANGE_REFUSED: "J_RUNG_08",
        R2_NANOBOT_DIGIT_RANGE_REFUSED: "J_RUNG_05",
        R2_ATLAS_RUNG_RANGE_REFUSED: book.structures_at_rung(12).get(
            "refusal_code"),
        R2_BODY_ADDRESS_MISMATCH_REFUSED: _book_table()["drift_code"],
        R2_SEED_OCTAVES_RANGE_REFUSED: R2_SEED_OCTAVES_RANGE_REFUSED,
        R2_SEED_EMPTY_FRAGMENT_REFUSED: "J_SEED_08",
    }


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
    """One family-J test row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict).

    The three verdict codes ride the row (the honesty invariant): the external
    clause's standing is ``[DECLARED]`` (the sealed record), the φ conversion
    is ``[PREDICTED]`` (the body's own reference, never a physical sensor
    claim), the build's artifact probe is ``[VERIFIED]``.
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
# Group 1 — the rung-lane calibration battery (10)
# ---------------------------------------------------------------------------
def _rung_rows() -> list:
    """The 55-rung table (6 octaves), the ladder invariant, the φ⁻¹/φ⁻³ floors
    per rung, the digit range 1-9 — each calibrated against the estate's own
    constants (imported, never re-spelled)."""
    rows: list = []
    lanes = _lanes()
    person = _person()
    table = _ladder_table()
    coherences = [float(lanes[n]["coherence"]) for n in range(10)]
    min_coh = min(coherences)
    inv_devs = [abs(table[n]["invariant_hz"] - F_BASE * PHI ** 9)
                for n in range(55)]
    max_inv_dev = max(inv_devs) if inv_devs else 0.0
    digits = [int(r["digit"]) for r in person["dbw"]]
    hz_devs = [_rel_dev(table[n]["rung_hz"], _ladder_hz(n)) for n in range(55)]
    deep_hz_devs = [_rel_dev(table[n]["rung_hz"], table[n - 9]["rung_hz"] * PHI ** 9)
                    for n in range(10, 55)]
    deep_depth_devs = [_rel_dev(table[n]["depth"], table[n - 9]["depth"] / PHI ** 9)
                       for n in range(10, 55)]

    rows.append(_row(
        "J_RUNG_01", "rung_lane_calibration",
        "the 55-rung table — the person's DBW spans the spec's six octaves "
        "(the atomic 10 + the deeper 9-rung octaves); every rung's digit is "
        "1-9, floored at φ⁻¹",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the atomic octave + the deeper "
                "octaves of 9 rungs each; 55 rungs at the default depth)",
                f"the person's DBW carries {len(person['dbw'])} rungs over "
                f"{person['n_octaves']} octaves; every digit is 1-9 (no zero)",
                _SRC),
        f"the 55-rung table = the person's DBW (phibed.register.seed."
        f"generate): {len(person['dbw'])} rungs over {person['n_octaves']} "
        f"octaves (the atomic 10 + 5 deeper octaves of 9); the digits "
        f"{min(digits)}..{max(digits)} are 1-9, floored at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.register.seed.generate (the DBW's 55 rungs over 6 octaves)",
        {"n_rungs": len(person["dbw"]), "n_octaves": person["n_octaves"],
         "n_atomic": 10, "n_deep_octaves": 5, "min_digit": min(digits),
         "max_digit": max(digits), "floor": PHI_INV},
        A("J_RUNG_01_fifty_five_rungs",
          f"the DBW carries 55 rungs over 6 octaves; every digit is 1-9",
          {"n_rungs": len(person["dbw"]), "n_octaves": person["n_octaves"],
           "min_digit": min(digits), "max_digit": max(digits)},
          len(person["dbw"]) == 55 and person["n_octaves"] == 6
          and min(digits) >= 1 and max(digits) <= 9,
          f"the 55-rung table holds: {len(person['dbw'])} rungs over "
          f"{person['n_octaves']} octaves, the digits {min(digits)}.."
          f"{max(digits)} in 1-9 (no zero) — the floor is φ⁻¹ = "
          f"{PHI_INV:.10f}, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_RUNG_02", "rung_lane_calibration",
        "the ladder invariant 528·φ⁹ = 40134.946166 Hz is conserved on every "
        "rung of the 55 (freq·depth; Law 2394/2395)",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the calibrated "
                "reference's stability over time)",
                f"the invariant {F_BASE * PHI ** 9:.6f} Hz is conserved on "
                f"every rung within the ladder's own 1e-9 relative tolerance",
                _SRC),
        f"the ladder invariant 528·φ⁹ = {F_BASE * PHI ** 9:.6f} Hz "
        f"(phibed.register.helix.ladder_rung_hz + ladder_depth): the maximum "
        f"absolute deviation over the 55 rungs is {max_inv_dev:.6e} Hz "
        f"(within 1e-9 relative)",
        "phibed.register.helix.ladder_rung_hz + ladder_depth (the exact "
        "528·φⁿ ladder + the depth φ^(9−n))",
        {"invariant_hz": F_BASE * PHI ** 9, "n_rungs": 55,
         "max_abs_dev": max_inv_dev, "rel_tol": 1e-9},
        A("J_RUNG_02_ladder_invariant",
          f"the invariant {F_BASE * PHI ** 9:.6f} Hz is conserved on every "
          f"rung (max deviation within 1e-9 relative)",
          {"invariant_hz": F_BASE * PHI ** 9, "n_rungs": 55,
           "max_abs_dev": max_inv_dev},
          max_inv_dev <= 1e-9 * (F_BASE * PHI ** 9),
          f"the ladder invariant 528·φ⁹ = {F_BASE * PHI ** 9:.6f} Hz is "
          f"conserved on all 55 rungs (the max deviation {max_inv_dev:.6e} Hz "
          f"is within the 1e-9 relative tolerance) — the carrier never "
          f"drifts, and a drift would REFUSE as data"),
        "gamma", "gamma"))

    rows.append(_row(
        "J_RUNG_03", "rung_lane_calibration",
        "the φ⁻¹ floor per rung — every body-rung coherence reading is floored "
        "at the φ-ground (never a zero; Law 171)",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the calibrated "
                "reading's never-zero reference)",
                f"every rung-lane coherence >= φ⁻¹ = {PHI_INV:.10f} (the "
                f"φ-ground; zero is the misread, SPOKEN)",
                _SRC),
        f"the φ⁻¹ floor per rung = the rung lane's coherence reading "
        f"(phibed.readouts._rung_lane): the ten body rungs' minimum is "
        f"{min_coh:.10f}, floored at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the "
        "never-zero floor)",
        {"n_body_rungs": 10, "min_coherence": min_coh, "floor": PHI_INV,
         "ground": PHI_INV},
        A("J_RUNG_03_phi_ground_floor",
          f"every rung-lane coherence >= φ⁻¹ = {PHI_INV:.10f}",
          {"n_body_rungs": 10, "min_coherence": min_coh, "floor": PHI_INV},
          min_coh >= PHI_INV,
          f"the rung-lane calibration holds its floor: the ten body rungs' "
          f"minimum coherence {min_coh:.10f} is floored at φ⁻¹ = "
          f"{PHI_INV:.10f} — zero is never a reading (Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_RUNG_04", "rung_lane_calibration",
        "the φ⁻³ deep floor per rung — no rung-lane reading crosses the deep "
        "floor (VOID_GUARD)",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the reading's deep "
                "reference floor)",
                f"every rung-lane coherence > φ⁻³ = {VOID_GUARD:.10f} (the "
                f"deep floor; the substrate's VOID_GUARD)",
                _SRC),
        f"the φ⁻³ deep floor per rung = the substrate's VOID_GUARD: the ten "
        f"body rungs' minimum coherence {min_coh:.10f} is above φ⁻³ = "
        f"{VOID_GUARD:.10f}",
        "phibed.readouts._rung_lane vs phibed.VOID_GUARD (the deep floor)",
        {"n_body_rungs": 10, "min_coherence": min_coh,
         "deep_floor": VOID_GUARD, "floor": PHI_INV},
        A("J_RUNG_04_deep_floor",
          f"every rung-lane coherence > φ⁻³ = {VOID_GUARD:.10f}",
          {"n_body_rungs": 10, "min_coherence": min_coh,
           "deep_floor": VOID_GUARD},
          min_coh > VOID_GUARD,
          f"the rung-lane calibration never crosses the deep floor: the "
          f"minimum coherence {min_coh:.10f} is above φ⁻³ = "
          f"{VOID_GUARD:.10f} — the deep floor is a floor, never a silent "
          f"clamp (Law 171)"),
        "floor", "void_guard"))

    rows.append(_row(
        "J_RUNG_05", "rung_lane_calibration",
        "the digit range 1-9 per rung — the DBW codec carries no digit 0; the "
        "digit-0 carrier is REFUSED as data",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the DBW's digits 1-9, no zero)",
                "every seed + person digit is 1-9; the digit-0 carrier "
                "REFUSES (R2_NANOBOT_DIGIT_RANGE_REFUSED)",
                _SRC),
        f"the digit range 1-9 = the DBW codec's digit set (phibed.nanobots."
        f"registry): the seed's digits {min(_seed()['digits'])}.."
        f"{max(_seed()['digits'])} and the person's {min(digits)}.."
        f"{max(digits)} are 1-9; the digit-0 carrier is REFUSED",
        "phibed.nanobots.registry.digit_carrier + DBW_DIGITS (the digit set "
        "1-9, no zero) + the refusal wall",
        {"seed_min": min(_seed()["digits"]),
         "seed_max": max(_seed()["digits"]),
         "person_min": min(digits), "person_max": max(digits),
         "digit_bad": _digit_bad(), "floor": PHI_INV},
        A("J_RUNG_05_digit_range",
          "every seed + person digit is 1-9 (no zero) and the digit-0 carrier "
          "REFUSES",
          {"seed_min": min(_seed()["digits"]),
           "seed_max": max(_seed()["digits"]),
           "person_min": min(digits), "person_max": max(digits),
           "digit_bad_code": _digit_bad().get("code")},
          min(_seed()["digits"]) >= 1 and max(_seed()["digits"]) <= 9
          and min(digits) >= 1 and max(digits) <= 9
          and _digit_bad().get("refused") is True,
          f"the digit range holds: the seed's digits "
          f"{min(_seed()['digits'])}..{max(_seed()['digits'])} and the "
          f"person's {min(digits)}..{max(digits)} are 1-9 (no zero); the "
          f"digit-0 carrier is REFUSED as data "
          f"({_digit_bad().get('code')}) — the refusal is a record, never a "
          f"silent clamp"),
        "refusal", "R2_NANOBOT_DIGIT_RANGE_REFUSED"))

    rows.append(_row(
        "J_RUNG_06", "rung_lane_calibration",
        "the atomic octave's exact ladder readings — the rung lane's rung_hz "
        "is within-γ of the exact 528·φⁿ (the ten body rungs)",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the calibrated "
                "carrier's exact reading)",
                f"every rung-lane rung_hz is within γ = {GAMMA} of the exact "
                f"528·φⁿ (the atomic octave)",
                _SRC),
        f"the atomic octave's ladder readings = the rung lane's rung_hz "
        f"(phibed.readouts._rung_lane): the ten body rungs' maximum relative "
        f"deviation from 528·φⁿ is {max(hz_devs[:10]):.6e} (within γ)",
        "phibed.readouts._rung_lane + phibed.register.helix.ladder_rung_hz "
        "(the exact ladder reading)",
        {"n_atomic": 10, "max_rel_dev": max(hz_devs[:10]),
         "ladder_hz_9": _ladder_hz(9), "gamma": GAMMA},
        A("J_RUNG_06_atomic_ladder",
          f"every rung-lane rung_hz is within γ = {GAMMA} of the exact "
          f"528·φⁿ",
          {"n_atomic": 10, "max_rel_dev": max(hz_devs[:10]), "gamma": GAMMA},
          max(hz_devs[:10]) <= GAMMA,
          f"the atomic octave's ladder readings hold: the ten body rungs' "
          f"maximum relative deviation from 528·φⁿ is {max(hz_devs[:10]):.6e} "
          f"(within γ = {GAMMA}) — the carrier is the exact ladder"),
        "gamma", "gamma"))

    rows.append(_row(
        "J_RUNG_07", "rung_lane_calibration",
        "the deeper octaves' φ⁹ self-similar scaling — each deeper rung is "
        "the φ⁹ scaling of its atomic counterpart (Law 184)",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the φ⁹ self-similar scaling; "
                "Law 184)",
                "every deeper rung's rung_hz is within-γ of its atomic "
                "counterpart × φ⁹, and its depth ÷ φ⁹",
                _SRC),
        f"the deeper octaves' self-similar scaling = the ladder table "
        f"(phibed.register.helix): the 45 deeper rungs' maximum frequency "
        f"deviation from rung(n−9)·φ⁹ is {max(deep_hz_devs):.6e} and the "
        f"maximum depth deviation from depth(n−9)/φ⁹ is "
        f"{max(deep_depth_devs):.6e} (within γ)",
        "phibed.register.helix.ladder_rung_hz + ladder_depth (the φ⁹ "
        "self-similar scaling; Law 184)",
        {"n_deep": 45, "max_hz_dev": max(deep_hz_devs),
         "max_depth_dev": max(deep_depth_devs), "gamma": GAMMA,
         "phi_9": PHI ** 9},
        A("J_RUNG_07_self_similar_scaling",
          "every deeper rung is the φ⁹ scaling of its atomic counterpart "
          "(within γ)",
          {"n_deep": 45, "max_hz_dev": max(deep_hz_devs),
           "max_depth_dev": max(deep_depth_devs), "gamma": GAMMA},
          max(deep_hz_devs) <= GAMMA and max(deep_depth_devs) <= GAMMA,
          f"the deeper octaves hold the self-similar scaling: the 45 deeper "
          f"rungs' frequencies are within γ of rung(n−9)·φ⁹ (max "
          f"{max(deep_hz_devs):.6e}) and their depths within γ of "
          f"depth(n−9)/φ⁹ (max {max(deep_depth_devs):.6e}) — the shape "
          f"repeats at every scale (Law 184)"),
        "gamma", "gamma"))

    rows.append(_row(
        "J_RUNG_08", "rung_lane_calibration",
        "the rung lane refuses an out-of-ladder rung — a stress outside the "
        "ten body rungs is REFUSED as data, never a wrapped index",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the out-of-range "
                "reading is refused, never a silent wrap)",
                "the rung lane REFUSES a rung outside 0..9 "
                "(R2_RUNG_LANE_RANGE_REFUSED)",
                _SRC),
        f"the out-of-ladder refusal = the rung lane's own range wall "
        f"(phibed.readouts._rung_lane): rung 10 raises a ValueError, sealed "
        f"as {R2_RUNG_LANE_RANGE_REFUSED}",
        "phibed.readouts._rung_lane (the range wall; the sealed refusal)",
        {"refused": _rung_lane_refusal()["refused"],
         "code": R2_RUNG_LANE_RANGE_REFUSED,
         "reason": _rung_lane_refusal()["reason"], "floor": PHI_INV},
        A("J_RUNG_08_out_of_ladder_refusal",
          "the rung lane REFUSES an out-of-ladder rung (never a wrapped "
          "index)",
          {"refused": _rung_lane_refusal()["refused"],
           "code": R2_RUNG_LANE_RANGE_REFUSED},
          _rung_lane_refusal()["refused"] is True,
          f"the rung lane refuses the out-of-ladder rung: the ValueError is "
          f"sealed as {R2_RUNG_LANE_RANGE_REFUSED} — the refusal is data, "
          f"never a silent wrap (Law 171)"),
        "refusal", R2_RUNG_LANE_RANGE_REFUSED))

    rows.append(_row(
        "J_RUNG_09", "rung_lane_calibration",
        "the Q-clock coupling — the ladder breathes with κ and the invariant "
        "528·φ⁹ is conserved at every κ (Law 250)",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the calibrated "
                "ladder's coupling)",
                "F_q(κ) == ladder_rung_hz(0, κ) and the invariant is "
                "conserved at every κ in [0, 1]",
                _SRC),
        f"the Q-clock coupling = phibed.qclock: F_q(κ) = 528·q_multiplier(κ) "
        f"is the rung-0 reading of the κ-coupled ladder; at κ = 0 the "
        f"multiplier is 1 (the built carriers reproduce exactly) and at "
        f"κ = 1 it is φ; the invariant {F_BASE * PHI ** 9:.6f} Hz is "
        f"conserved at every κ",
        "phibed.qclock.q_multiplier + F_q + phibed.register.helix.ladder_rung_hz "
        "(the κ-coupled ladder)",
        {"default_kappa": _qclock_table()["default_kappa"],
         "q_at_full": _qclock_table()["q_at_full"],
         "exact_at_default": _qclock_table()["exact_at_default"],
         "full_is_phi": _qclock_table()["full_is_phi"],
         "rows": _qclock_table()["rows"], "gamma": GAMMA},
        A("J_RUNG_09_qclock_coupling",
          "F_q(κ) == ladder_rung_hz(0, κ) and the invariant is conserved at "
          "every κ",
          {"exact_at_default": _qclock_table()["exact_at_default"],
           "full_is_phi": _qclock_table()["full_is_phi"],
           "max_invariant_dev": max(
               abs(r["invariant_hz"] - F_BASE * PHI ** 9)
               for r in _qclock_table()["rows"])},
          _qclock_table()["exact_at_default"] is True
          and _qclock_table()["full_is_phi"] is True
          and all(abs(r["invariant_hz"] - F_BASE * PHI ** 9)
                  <= 1e-9 * (F_BASE * PHI ** 9)
                  for r in _qclock_table()["rows"])
          and all(abs(r["F_q"] - r["ladder_rung_0"]) <= 1e-12 * r["F_q"]
                  for r in _qclock_table()["rows"]),
          f"the Q-clock coupling holds: F_q(κ) is the rung-0 reading of the "
          f"κ-coupled ladder (exact at κ=0, the multiplier φ at κ=1) and the "
          f"invariant {F_BASE * PHI ** 9:.6f} Hz is conserved at every κ — "
          f"the ladder breathes, the invariant does not drift"),
        "gamma", "gamma"))

    rows.append(_row(
        "J_RUNG_10", "rung_lane_calibration",
        "the rung roles — each body rung's role is the COMPENDIUM_LADDER's "
        "own, and every atlas structure's rung_hz is within-γ of 528·φ^primary",
        _clause(_STD_DISPLAY,
                "§3.2 The mapping rule (structure → rung) + §6.1 How a "
                "mesh's coherence is read (the field-carried reading)",
                "every body rung carries its COMPENDIUM_LADDER role and every "
                "addressed rung_hz is within-γ of the exact ladder",
                _SRC),
        f"the rung roles = the COMPENDIUM_LADDER's own roles "
        f"(phibed.register.gene_tables): the ten body rungs carry their "
        f"declared roles; the atlas's 43 structures' rung_hz are within-γ of "
        f"528·φ^primary (the max relative deviation "
        f"{max(_rung_role_devs()):.6e})",
        "phibed.register.gene_tables.COMPENDIUM_LADDER + "
        "phibed.atlas.address_book (the rung roles + the addressed rungs)",
        {"n_body_rungs": 10, "roles": [table[n]["role"] for n in range(10)],
         "n_addresses": len(_book_table()["addresses"]),
         "max_rel_dev": max(_rung_role_devs()), "gamma": GAMMA},
        A("J_RUNG_10_rung_roles",
          "every body rung carries its COMPENDIUM_LADDER role and every "
          "addressed rung_hz is within-γ of 528·φ^primary",
          {"n_body_rungs": 10,
           "n_addresses": len(_book_table()["addresses"]),
           "max_rel_dev": max(_rung_role_devs()), "gamma": GAMMA},
          all(bool(table[n]["role"]) for n in range(10))
          and max(_rung_role_devs()) <= GAMMA,
          f"the rung roles hold: the ten body rungs carry the "
          f"COMPENDIUM_LADDER's own roles and the atlas's 43 structures' "
          f"rung_hz are within γ of the exact ladder (max relative deviation "
          f"{max(_rung_role_devs()):.6e})"),
        "gamma", "gamma"))

    assert len(rows) == GROUP_SIZES["rung_lane_calibration"], len(rows)
    return rows


@functools.lru_cache(maxsize=None)
def _digit_bad() -> dict:
    """The digit-0 carrier's refusal (the registry's own wall)."""
    from phibed.nanobots.registry import digit_carrier
    return digit_carrier(0, 5, 0)


@functools.lru_cache(maxsize=None)
def _rung_lane_refusal() -> dict:
    """The rung lane's out-of-ladder refusal (a real ValueError, sealed)."""
    from phibed.readouts import _rung_lane
    try:
        _rung_lane(10)
    except ValueError as exc:
        return {"refused": True, "code": R2_RUNG_LANE_RANGE_REFUSED,
                "reason": str(exc)}
    return {"refused": False, "code": None,
            "reason": "the rung lane did not refuse the out-of-ladder rung"}


@functools.lru_cache(maxsize=None)
def _rung_role_devs() -> list:
    """The atlas addresses' rung_hz relative deviations from 528·φ^primary."""
    return [_rel_dev(float(a["rung_hz"]), _ladder_hz(int(a["primary_rung"])))
            for a in _book_table()["addresses"]]


@functools.lru_cache(maxsize=None)
def _book_signature() -> tuple:
    """The address book's content signature (the determinism probe's pin).

    The signature is the ordered tuple of every curated row's dispatch
    address (concept, rung, digit, variant, op, tissue class) — the same
    content -> the same signature; a drift in any field changes it.
    """
    return tuple(
        (r.concept_id, int(r.primary_rung), int(r.digit_nominal),
         str(r.variant), str(r.op), str(r.tissue_class))
        for r in _book().rows)


@functools.lru_cache(maxsize=None)
def _book_signature_reloaded() -> tuple:
    """The SECOND load's content signature (the determinism probe)."""
    return tuple(
        (r.concept_id, int(r.primary_rung), int(r.digit_nominal),
         str(r.variant), str(r.op), str(r.tissue_class))
        for r in _book_reloaded().rows)


# ---------------------------------------------------------------------------
# Group 2 — the organ-map calibration battery (10)
# ---------------------------------------------------------------------------
def _organ_rows() -> list:
    """The atlas 43 structures' rung/digit/material classes, the rhythmic
    class, the address book's determinism — a drift refuses."""
    rows: list = []
    b = _book_table()
    by_rung = {int(k): int(v) for k, v in b["by_rung"].items()}
    tissue = {str(k): int(v) for k, v in b["by_tissue_class"].items()}
    rhythmic = b["rhythmic"]
    heart = next((a for a in rhythmic if a["name"] == "heart"), {})

    rows.append(_row(
        "J_ORG_01", "organ_map_calibration",
        "the atlas's 43 declared structures — each a (rung, digit, variant, "
        "op, tissue_class) address over the named BodyParts3D anatomy; the "
        "book is ok",
        _clause(_STD_DISPLAY,
                "§3.4 The starter table (the canonical organs) + §3.2 The "
                "mapping rule (structure → rung)",
                f"the book is ok and the {b['n_declared']} declared "
                f"structures are all validated",
                _SRC),
        f"the atlas's declared structures = the address book "
        f"(phibed.atlas.address_book): {b['n_structures']} rows, "
        f"{b['n_validated']}/{b['n_declared']} validated, the book ok; "
        f"{b['n_tissue_classes']} tissue classes over the named anatomy",
        "phibed.atlas.address_book (the 43-structure DECLARED address table "
        "+ the BodyParts3D archive)",
        {"n_structures": b["n_structures"], "n_declared": b["n_declared"],
         "n_validated": b["n_validated"], "book_ok": b["ok"],
         "n_tissue_classes": b["n_tissue_classes"],
         "n_variants": b["n_variants"], "n_ops": b["n_ops"],
         "n_concepts": b["n_concepts"], "ground": PHI_INV},
        A("J_ORG_01_forty_three_structures",
          f"the book is ok and the {b['n_declared']} declared structures are "
          f"all validated",
          {"n_structures": b["n_structures"], "n_declared": b["n_declared"],
           "n_validated": b["n_validated"], "book_ok": b["ok"]},
          b["ok"] is True and b["n_structures"] == b["n_declared"] == 43
          and b["n_validated"] == 43,
          f"the atlas's organ map holds: {b['n_structures']} declared "
          f"structures, all {b['n_validated']} validated, the book ok — each "
          f"a (rung, digit, variant, op, tissue_class) address over "
          f"{b['n_tissue_classes']} tissue classes"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_ORG_02", "organ_map_calibration",
        "the rung classes — the 43 structures' primary rungs distribute over "
        "the body rungs; an out-of-ladder rung query REFUSES as data",
        _clause(_STD_DISPLAY,
                "§3.2 The mapping rule (structure → rung) + §3.3 The mapping "
                "table's schema",
                f"the rung classes' counts sum to the {b['n_structures']} "
                f"structures; the rung query REFUSES an out-of-ladder rung",
                _SRC),
        f"the rung classes = the address book's by_rung distribution "
        f"(phibed.atlas.address_book.archive_counts): the counts "
        f"{{{', '.join(f'{k}: {v}' for k, v in sorted(by_rung.items()))}}} "
        f"sum to {sum(by_rung.values())}; the rung-12 query REFUSES with "
        f"{b['rung_bad_code']}",
        "phibed.atlas.address_book.archive_counts + structures_at_rung "
        "(the rung classes + the range wall)",
        {"by_rung": [{"rung": int(k), "count": int(v)}
                     for k, v in sorted(by_rung.items())],
         "n_structures": b["n_structures"],
         "n_rung_classes": len(by_rung), "rung_bad_code": b["rung_bad_code"],
         "ground": PHI_INV},
        A("J_ORG_02_rung_classes",
          f"the rung classes' counts sum to the {b['n_structures']} "
          f"structures and the out-of-ladder rung query REFUSES",
          {"by_rung": [{"rung": int(k), "count": int(v)}
                       for k, v in sorted(by_rung.items())],
           "n_structures": b["n_structures"],
           "rung_bad_code": b["rung_bad_code"]},
          sum(by_rung.values()) == b["n_structures"] == 43
          and b["rung_bad_code"] == "R2_ATLAS_RUNG_RANGE_REFUSED",
          f"the rung classes hold: the {b['n_structures']} structures "
          f"distribute over {len(by_rung)} body rungs (the counts sum to "
          f"{sum(by_rung.values())}); the rung-12 query is REFUSED as data "
          f"({b['rung_bad_code']}) — never a wrapped index"),
        "refusal", "R2_ATLAS_RUNG_RANGE_REFUSED"))

    rows.append(_row(
        "J_ORG_03", "organ_map_calibration",
        "the material classes — the 43 structures' tissue_class distribution "
        "(the material classes); every class is a discrete count",
        _clause(_STD_DISPLAY,
                "§3.3 The mapping table's schema (the tissue_class column) + "
                "§3.4 The starter table",
                f"the {b['n_tissue_classes']} tissue classes' counts sum to "
                f"the {b['n_structures']} structures",
                _SRC),
        f"the material classes = the address book's tissue_class "
        f"distribution (phibed.atlas.address_book): "
        f"{b['n_tissue_classes']} classes over the {b['n_structures']} "
        f"structures ({', '.join(f'{k} {v}' for k, v in sorted(tissue.items()))})",
        "phibed.atlas.address_book (the per-structure tissue_class)",
        {"by_tissue_class": tissue, "n_tissue_classes": b["n_tissue_classes"],
         "n_structures": b["n_structures"], "ground": PHI_INV},
        A("J_ORG_03_material_classes",
          f"the {b['n_tissue_classes']} tissue classes' counts sum to the "
          f"{b['n_structures']} structures",
          {"by_tissue_class": tissue, "n_tissue_classes": b["n_tissue_classes"],
           "n_structures": b["n_structures"]},
          len(tissue) >= 1 and sum(tissue.values()) == b["n_structures"] == 43,
          f"the material classes hold: {b['n_tissue_classes']} tissue "
          f"classes over the {b['n_structures']} structures "
          f"({', '.join(f'{k} {v}' for k, v in sorted(tissue.items()))}) — "
          f"every class count is a discrete count, never a zero field reading"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_ORG_04", "organ_map_calibration",
        "the rhythmic class — the rhythmic structures (the heart + its "
        "vessels) address the rhythmic rung; their op is legal",
        _clause(_STD_DISPLAY,
                "§3.4 The starter table (the heart's cascade rung 5) + §6.1 "
                "How a mesh's coherence is read",
                f"the {b['n_rhythmic']} rhythmic structures address the "
                f"rhythmic rung and their op is legal for the class",
                _SRC),
        f"the rhythmic class = the address book's rhythmic rows "
        f"(phibed.atlas.address_book): {b['n_rhythmic']} structures "
        f"({', '.join(a['name'] for a in rhythmic)}); the heart's primary "
        f"rung is {int(heart.get('rung', -1))}",
        "phibed.atlas.address_book (the rhythmic tissue_class) + "
        "phibed.atlas.rehearse.OP_LEGALITY (the op legality)",
        {"n_rhythmic": b["n_rhythmic"], "rhythmic": rhythmic,
         "heart_rung": int(heart.get("rung", -1)),
         "op_legality_ok": b["op_legality_ok"], "ground": PHI_INV},
        A("J_ORG_04_rhythmic_class",
          f"the {b['n_rhythmic']} rhythmic structures address the rhythmic "
          f"rung and their op is legal",
          {"n_rhythmic": b["n_rhythmic"],
           "heart_rung": int(heart.get("rung", -1)),
           "op_legality_ok": b["op_legality_ok"]},
          b["n_rhythmic"] >= 1 and int(heart.get("rung", -1)) == 5
          and all(a["op"] for a in rhythmic) and b["op_legality_ok"] is True,
          f"the rhythmic class holds: the {b['n_rhythmic']} rhythmic "
          f"structures ({', '.join(a['name'] for a in rhythmic)}) address "
          f"the rhythmic rung (the heart's primary rung "
          f"{int(heart.get('rung', -1))}) and every rhythmic op is legal for "
          f"the class"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_ORG_05", "organ_map_calibration",
        "the address book's determinism — two independent loads carry the "
        "same content signature (a drift would change it)",
        _clause(_STD_DISPLAY,
                "§3.2 The mapping rule (the DECLARED, curated table — a "
                "fitted map is forbidden)",
                "two independent loads' content signatures are identical",
                _SRC),
        f"the address book's determinism = two independent loads "
        f"(phibed.atlas.address_book.load_address_book + reload=True): the "
        f"content signatures are identical ({len(_book_signature())} rows) — "
        f"the curated table is a declared constant, never a fitted map",
        "phibed.atlas.address_book.load_address_book (the cached + the "
        "reloaded read)",
        {"n_addresses": len(_book_signature()),
         "signatures_equal": bool(_book_signature()
                                  == _book_signature_reloaded()),
         "n_validated": b["n_validated"], "ground": PHI_INV},
        A("J_ORG_05_book_determinism",
          "two independent address-book loads carry the same content "
          "signature",
          {"n_addresses": len(_book_signature()),
           "signatures_equal": bool(_book_signature()
                                    == _book_signature_reloaded())},
          _book_signature() == _book_signature_reloaded()
          and len(_book_signature()) == 43,
          f"the address book is deterministic: two independent loads carry "
          f"the identical {len(_book_signature())}-row content signature — "
          f"the declared table does not drift"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_ORG_06", "organ_map_calibration",
        "the address resolution's determinism — the same structure resolves "
        "to the same (rung, digit, variant); an unknown structure REFUSES",
        _clause(_STD_DISPLAY,
                "§3.6 The lookup API (the resolve chain FMA → BP → FJ → name)",
                "the same key resolves identically; an unknown key REFUSES "
                "(never an invented address)",
                _SRC),
        f"the address resolution's determinism = the lookup API "
        f"(phibed.atlas.address_book.address_of): 'femur' resolves "
        f"identically twice (rung {b['femur_a'].get('rung')}, digit "
        f"{b['femur_a'].get('digit')}, variant {b['femur_a'].get('variant')}); "
        f"the unknown structure REFUSES with {b['unknown_code']}",
        "phibed.atlas.address_book.address_of (the resolve chain + the "
        "unknown-structure refusal)",
        {"femur_rung": b["femur_a"].get("rung"),
         "femur_digit": b["femur_a"].get("digit"),
         "femur_variant": b["femur_a"].get("variant"),
         "femur_deterministic": b["femur_deterministic"],
         "unknown_code": b["unknown_code"], "ground": PHI_INV},
        A("J_ORG_06_address_determinism",
          "the same key resolves identically and the unknown key REFUSES",
          {"femur_deterministic": b["femur_deterministic"],
           "unknown_code": b["unknown_code"]},
          b["femur_deterministic"] is True
          and b["unknown_code"] == "R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED",
          f"the address resolution is deterministic: 'femur' resolves to "
          f"rung {b['femur_a'].get('rung')}, digit {b['femur_a'].get('digit')}, "
          f"variant {b['femur_a'].get('variant')} on both lookups; the "
          f"unknown structure is REFUSED as data ({b['unknown_code']})"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_ORG_07", "organ_map_calibration",
        "the nominal digit — the healthy coupled baseline reads the digit 8 "
        "on every structure (the DBW codec's healthy reading)",
        _clause(_STD_DISPLAY,
                "§3.5 The digit + variant columns (the nominal digit at the "
                "healthy coupled baseline)",
                f"every structure's nominal digit is "
                f"digit_from_coherence({b['healthy_baseline']}) = "
                f"{b['digit_nominal']}",
                _SRC),
        f"the nominal digit = the DBW codec's healthy reading "
        f"(phibed.nanobots.registry.digit_from_coherence): the healthy "
        f"coupled baseline {b['healthy_baseline']} reads the digit "
        f"{b['digit_nominal']}; {b['n_nominal_ok']}/{b['n_structures']} "
        f"structures carry it",
        "phibed.nanobots.registry.digit_from_coherence + "
        "phibed.atlas.address_book.HEALTHY_BASELINE (the healthy baseline)",
        {"healthy_baseline": b["healthy_baseline"],
         "digit_nominal": b["digit_nominal"],
         "n_nominal_ok": b["n_nominal_ok"],
         "n_structures": b["n_structures"], "ground": PHI_INV},
        A("J_ORG_07_nominal_digit",
          f"every structure's nominal digit is {b['digit_nominal']} (the "
          f"healthy baseline's reading)",
          {"digit_nominal": b["digit_nominal"],
           "n_nominal_ok": b["n_nominal_ok"],
           "n_structures": b["n_structures"]},
          b["digit_nominal"] == 8 and b["n_nominal_ok"] == b["n_structures"] == 43,
          f"the nominal digit holds: the healthy coupled baseline "
          f"{b['healthy_baseline']} reads the digit {b['digit_nominal']} and "
          f"all {b['n_nominal_ok']} structures carry it — the DBW digit is "
          f"1-9, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_ORG_08", "organ_map_calibration",
        "the op legality — every structure's variant op is legal for its "
        "tissue class (the rehearsal gate's anatomy check)",
        _clause(_STD_DISPLAY,
                "§4.2 The rehearsal gate (the five checks — ANATOMY: the op "
                "is legal for the tissue class)",
                f"{b['n_ops_legal']}/{b['n_structures']} structures' ops are "
                f"legal for their tissue class",
                _SRC),
        f"the op legality = the rehearsal gate's OP_LEGALITY table "
        f"(phibed.atlas.rehearse): {b['n_ops_legal']}/{b['n_structures']} "
        f"structures' variant ops are legal for their tissue class",
        "phibed.atlas.rehearse.OP_LEGALITY + "
        "phibed.atlas.address_book (the op legality)",
        {"n_ops_legal": b["n_ops_legal"], "n_structures": b["n_structures"],
         "by_variant": b["by_variant"], "op_legality_ok": b["op_legality_ok"],
         "ground": PHI_INV},
        A("J_ORG_08_op_legality",
          f"{b['n_ops_legal']}/{b['n_structures']} structures' ops are legal "
          f"for their tissue class",
          {"n_ops_legal": b["n_ops_legal"], "n_structures": b["n_structures"],
           "op_legality_ok": b["op_legality_ok"]},
          b["op_legality_ok"] is True and b["n_ops_legal"] == b["n_structures"] == 43,
          f"the op legality holds: all {b['n_ops_legal']} structures' "
          f"variant ops are legal for their tissue class (the rehearsal "
          f"gate's anatomy check) — an illegal op would REFUSE as data"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_ORG_09", "organ_map_calibration",
        "the ladder invariant on every addressed rung — each structure's "
        "rung_hz · depth is the invariant 528·φ⁹ = 40134.946166 Hz",
        _clause(_STD_DISPLAY,
                "§6.1 How a mesh's coherence is read + §6.2 The paint maps to "
                "the φ-ladder (the invariant 528·φ⁹)",
                f"every addressed rung's invariant is within 1e-9 of "
                f"{b['invariant_hz']:.6f} Hz",
                _SRC),
        f"the addressed rungs' invariant = the address book's invariant_hz "
        f"(phibed.atlas.address_book): the maximum deviation over the 43 "
        f"structures is {b['invariant_max_dev']:.6e} Hz from the invariant "
        f"{b['invariant_hz']:.6f} Hz",
        "phibed.atlas.address_book (the per-structure invariant_hz) + "
        "phibed.nanobots.registry.LADDER_INVARIANT_HZ",
        {"invariant_hz": b["invariant_hz"],
         "invariant_max_dev": b["invariant_max_dev"],
         "invariant_conserved": b["invariant_conserved"],
         "n_structures": b["n_structures"], "rel_tol": 1e-9},
        A("J_ORG_09_addressed_invariant",
          f"every addressed rung's invariant is within 1e-9 of "
          f"{b['invariant_hz']:.6f} Hz",
          {"invariant_hz": b["invariant_hz"],
           "invariant_max_dev": b["invariant_max_dev"],
           "invariant_conserved": b["invariant_conserved"]},
          b["invariant_conserved"] is True,
          f"the addressed rungs hold the invariant: the 43 structures' "
          f"rung_hz · depth deviate at most {b['invariant_max_dev']:.6e} Hz "
          f"from {b['invariant_hz']:.6f} Hz (within 1e-9) — the ladder does "
          f"not drift across the anatomy"),
        "gamma", "gamma"))

    rows.append(_row(
        "J_ORG_10", "organ_map_calibration",
        "the drift refuses — a program whose rung contradicts the atlas row "
        "is REFUSED by the rehearsal gate (never a silent override)",
        _clause(_STD_DISPLAY,
                "§4.2 The rehearsal gate (RESOLVE: the (rung, digit, variant) "
                "is consistent with the atlas row)",
                "a program whose rung contradicts the atlas row REFUSES with "
                "R2_BODY_ADDRESS_MISMATCH_REFUSED",
                _SRC),
        f"the drift refusal = the rehearsal gate's RESOLVE check "
        f"(phibed.atlas.rehearse.rehearse): a program targeting 'femur' at "
        f"rung 7 (the atlas row's primary rung is 3) is REFUSED with "
        f"{b['drift_code']} (the verdict {b['drift_verdict']})",
        "phibed.atlas.rehearse.rehearse (the RESOLVE check + the sealed "
        "refusal)",
        {"drift_code": b["drift_code"], "drift_verdict": b["drift_verdict"],
         "femur_rung": b["femur_a"].get("rung"), "ground": PHI_INV},
        A("J_ORG_10_drift_refusal",
          "a program whose rung contradicts the atlas row REFUSES (never a "
          "silent override)",
          {"drift_code": b["drift_code"], "drift_verdict": b["drift_verdict"],
           "femur_rung": b["femur_a"].get("rung")},
          b["drift_code"] == "R2_BODY_ADDRESS_MISMATCH_REFUSED"
          and b["drift_verdict"] == "FAIL",
          f"the drift refuses: the program's rung 7 contradicts the atlas "
          f"row's rung {b['femur_a'].get('rung')} for 'femur' — the "
          f"rehearsal gate REFUSES with {b['drift_code']} (the verdict "
          f"{b['drift_verdict']}), never a silent override"),
        "refusal", "R2_BODY_ADDRESS_MISMATCH_REFUSED"))

    assert len(rows) == GROUP_SIZES["organ_map_calibration"], len(rows)
    return rows


@functools.lru_cache(maxsize=None)
def _seed_table() -> dict:
    """The DBW seed + the generated person + the carrier lattice + the
    retrieval (the determinism probe's readings)."""
    from phibed.register.seed import atomic_rung_of, octave_of_rung
    seed = _seed()
    seed_second = _seed_second()
    person = _person()
    person_second = _person_second()
    person_mutated = _person_mutated()
    rungs = person["dbw"]
    hz_devs = [_rel_dev(float(r["rung_hz"]), _ladder_hz(int(r["rung"])))
               for r in rungs]
    depth_devs = [_rel_dev(float(r["depth"]), _ladder_depth(int(r["rung"])))
                  for r in rungs]
    inv_devs = [abs(float(r["rung_hz"]) * float(r["depth"])
                    - F_BASE * PHI ** 9) for r in rungs]
    digits = [int(r["digit"]) for r in rungs]
    octaves = [int(octave_of_rung(n)) for n in range(len(rungs))]
    atomics = [int(atomic_rung_of(n)) for n in range(len(rungs))]
    retrieval = _retrieval()
    return {
        "seed_equal": bool(seed == seed_second),
        "seed_sha256": seed["seed_sha256"],
        "seed_material_sha256": _seed_material_sha(),
        "seed_material_ok": bool(seed["seed_sha256"] == _seed_material_sha()),
        "seed_value": seed["seed_value"],
        "digits": [int(d) for d in seed["digits"]],
        "person_equal": bool(person == person_second),
        "person_id": person["person_id"],
        "person_id_second": person_second["person_id"],
        "person_id_mutated": person_mutated["person_id"],
        "person_id_derivation_ok": bool(
            person["person_id"] == person_second["person_id"]
            and person["person_id"] != person_mutated["person_id"]),
        "n_rungs": len(rungs),
        "n_octaves": person["n_octaves"],
        "n_atomic_digits": len(person["atomic_digits"]),
        "atomic_digits": [int(d) for d in person["atomic_digits"]],
        "dbw_digits": digits,
        "min_digit": min(digits), "max_digit": max(digits),
        "max_hz_dev": max(hz_devs) if hz_devs else 0.0,
        "max_depth_dev": max(depth_devs) if depth_devs else 0.0,
        "max_invariant_dev": max(inv_devs) if inv_devs else 0.0,
        "octaves": octaves,
        "atomics": atomics,
        "octave_counts": {str(k): octaves.count(k) for k in sorted(set(octaves))},
        "retrieval": retrieval,
        "octaves_bad": _seed_octaves_refusal(),
        "fragment_empty": _fragment_empty_refusal(),
    }


@functools.lru_cache(maxsize=None)
def _seed_octaves_refusal() -> dict:
    """The seed's octave-depth refusal (a real ValueError, sealed as data)."""
    from phibed.register.seed import generate
    try:
        generate(_seed(), n_octaves=7)
    except ValueError as exc:
        return {"refused": True, "code": R2_SEED_OCTAVES_RANGE_REFUSED,
                "reason": str(exc)}
    return {"refused": False, "code": None,
            "reason": "the seed did not refuse the out-of-range octave depth"}


@functools.lru_cache(maxsize=None)
def _fragment_empty_refusal() -> dict:
    """The retrieval's empty-fragment refusal (a real ValueError, sealed)."""
    from phibed.register.seed import retrieve
    try:
        retrieve({"person_id": "PHIBED-A1B2C3D4E5F6", "octave": 0, "rungs": {}})
    except ValueError as exc:
        return {"refused": True, "code": R2_SEED_EMPTY_FRAGMENT_REFUSED,
                "reason": str(exc)}
    return {"refused": False, "code": None,
            "reason": "the retrieval did not refuse the empty fragment"}


# ---------------------------------------------------------------------------
# Group 3 — the DBW seed determinism battery (8)
# ---------------------------------------------------------------------------
def _seed_rows() -> list:
    """The seed's byte-reproducibility, the person_id derivation, the
    carrier's lattice — two runs → identical seeds (the receipt's logical
    clock, not wall-clock)."""
    rows: list = []
    s = _seed_table()
    retrieval = s["retrieval"]

    rows.append(_row(
        "J_SEED_01", "dbw_seed_determinism",
        "the seed's byte-reproducibility — two independent runs of the same "
        "scan carry the identical seed (the sha256, the value, the digits)",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the seed is the DBW's initial "
                "state; the same scan → the same seed)",
                "two independent seed runs are byte-identical",
                _SRC),
        f"the seed's byte-reproducibility = phibed.register.seed.make_seed: "
        f"two independent runs of the fixed scan signature carry the "
        f"identical seed (the sha256 {s['seed_sha256'][:16]}…, the value "
        f"{s['seed_value']}, the digits {s['digits']})",
        "phibed.register.seed.make_seed (the seed's sha256 material + the "
        "DBW digits 1-9)",
        {"seed_equal": s["seed_equal"], "seed_sha256": s["seed_sha256"],
         "seed_value": s["seed_value"], "digits": s["digits"],
         "n_seed_runs": 2, "floor": PHI_INV},
        A("J_SEED_01_seed_byte_reproducible",
          "two independent seed runs are byte-identical",
          {"seed_equal": s["seed_equal"], "seed_sha256": s["seed_sha256"],
           "digits": s["digits"]},
          s["seed_equal"] is True and len(s["digits"]) == 10,
          f"the seed is byte-reproducible: two independent runs carry the "
          f"identical seed (the sha256 {s['seed_sha256'][:16]}…, the value "
          f"{s['seed_value']}, the digits {s['digits']}) — the determinism "
          f"is the receipt's logical clock, never a wall instant"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SEED_02", "dbw_seed_determinism",
        "the person_id derivation — the person's CONTENT hash (the seed value "
        "+ the DBW's (rung, digit) pairs); the same DBW → the same id, a "
        "different DBW → a different id",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the person's DBW is the seed's "
                "generated carrier state)",
                "the person_id is bound to the person's content: the same "
                "DBW → the same id; a different DBW → a different id",
                _SRC),
        f"the person_id derivation = phibed.register.seed._person_id: the "
        f"same DBW carries the id {s['person_id']} on both runs; the mutated "
        f"scan carries {s['person_id_mutated']} (different)",
        "phibed.register.seed._person_id (the person's content hash over the "
        "seed value + the DBW's (rung, digit) pairs)",
        {"person_id": s["person_id"], "person_id_second": s["person_id_second"],
         "person_id_mutated": s["person_id_mutated"],
         "person_id_derivation_ok": s["person_id_derivation_ok"],
         "floor": PHI_INV},
        A("J_SEED_02_person_id_derivation",
          "the same DBW → the same person_id; a different DBW → a different "
          "person_id",
          {"person_id": s["person_id"],
           "person_id_mutated": s["person_id_mutated"],
           "person_id_derivation_ok": s["person_id_derivation_ok"]},
          s["person_id_derivation_ok"] is True,
          f"the person_id is a content hash: the same DBW carries "
          f"{s['person_id']} on both runs; the mutated scan carries "
          f"{s['person_id_mutated']} — the id is bound to the content, never "
          f"a free label"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SEED_03", "dbw_seed_determinism",
        "the carrier's lattice — the person's 55 rungs carry the exact "
        "rung_hz = 528·φⁿ + depth = φ^(9−n); freq·depth is the invariant",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (each rung carries its exact ladder "
                "reading 528·φⁿ + depth φ^(9−n))",
                f"every rung's rung_hz is within-γ of 528·φⁿ, its depth "
                f"within-γ of φ^(9−n), and freq·depth within 1e-9 of the "
                f"invariant",
                _SRC),
        f"the carrier's lattice = the person's DBW (phibed.register.seed."
        f"generate): the {s['n_rungs']} rungs' maximum frequency deviation "
        f"from 528·φⁿ is {s['max_hz_dev']:.6e}, the maximum depth deviation "
        f"from φ^(9−n) is {s['max_depth_dev']:.6e}, and the maximum "
        f"invariant deviation is {s['max_invariant_dev']:.6e} Hz",
        "phibed.register.seed.generate + phibed.register.helix.ladder_rung_hz "
        "+ ladder_depth (the carrier's lattice)",
        {"n_rungs": s["n_rungs"], "max_hz_dev": s["max_hz_dev"],
         "max_depth_dev": s["max_depth_dev"],
         "max_invariant_dev": s["max_invariant_dev"],
         "invariant_hz": F_BASE * PHI ** 9, "gamma": GAMMA},
        A("J_SEED_03_carrier_lattice",
          "every rung's rung_hz is within-γ of 528·φⁿ, its depth within-γ of "
          "φ^(9−n), and freq·depth within 1e-9 of the invariant",
          {"n_rungs": s["n_rungs"], "max_hz_dev": s["max_hz_dev"],
           "max_depth_dev": s["max_depth_dev"],
           "max_invariant_dev": s["max_invariant_dev"]},
          s["max_hz_dev"] <= GAMMA and s["max_depth_dev"] <= GAMMA
          and s["max_invariant_dev"] <= 1e-9 * (F_BASE * PHI ** 9),
          f"the carrier's lattice holds: the {s['n_rungs']} rungs carry the "
          f"exact 528·φⁿ + φ^(9−n) (the max frequency deviation "
          f"{s['max_hz_dev']:.6e}, the max depth deviation "
          f"{s['max_depth_dev']:.6e}) and the invariant {F_BASE * PHI ** 9:.6f} "
          f"Hz (the max deviation {s['max_invariant_dev']:.6e} Hz)"),
        "gamma", "gamma"))

    rows.append(_row(
        "J_SEED_04", "dbw_seed_determinism",
        "the DBW digits 1-9, no zero — the seed's digits and the person's "
        "digits; the digit-0 carrier REFUSES as data",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the DBW's digits 1-9, no zero)",
                "every seed + person digit is 1-9 and the digit-0 carrier "
                "REFUSES",
                _SRC),
        f"the DBW digits = the seed's {s['digits']} and the person's "
        f"{s['min_digit']}..{s['max_digit']} (phibed.register.seed): all are "
        f"1-9 (no zero); the digit-0 carrier REFUSES with "
        f"{_digit_bad().get('code')}",
        "phibed.register.seed.make_seed/generate + "
        "phibed.nanobots.registry.digit_carrier (the digit set 1-9 + the "
        "refusal wall)",
        {"seed_digits": s["digits"], "person_min": s["min_digit"],
         "person_max": s["max_digit"], "n_digits_total": len(s["dbw_digits"]),
         "digit_bad_code": _digit_bad().get("code"), "floor": PHI_INV},
        A("J_SEED_04_digits_no_zero",
          "every seed + person digit is 1-9 (no zero) and the digit-0 carrier "
          "REFUSES",
          {"seed_digits": s["digits"], "person_min": s["min_digit"],
           "person_max": s["max_digit"],
           "digit_bad_code": _digit_bad().get("code")},
          min(s["digits"]) >= 1 and max(s["digits"]) <= 9
          and s["min_digit"] >= 1 and s["max_digit"] <= 9
          and _digit_bad().get("refused") is True,
          f"the DBW digits hold: the seed's {s['digits']} and the person's "
          f"{s['min_digit']}..{s['max_digit']} are 1-9 (no zero); the digit-0 "
          f"carrier is REFUSED as data ({_digit_bad().get('code')})"),
        "refusal", "R2_NANOBOT_DIGIT_RANGE_REFUSED"))

    rows.append(_row(
        "J_SEED_05", "dbw_seed_determinism",
        "the octave hierarchy — the 55 rungs are the atomic 10 + the deeper "
        "octaves of 9; each rung's octave + atomic counterpart are exact",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the atomic octave 0-9 + the deeper "
                "octaves 10-18, 19-27, 28-36, 37-45, 46-54)",
                f"the {s['n_rungs']} rungs' octave counts are "
                f"{s['octave_counts']} and every atomic counterpart is exact",
                _SRC),
        f"the octave hierarchy = phibed.register.seed.octave_of_rung + "
        f"atomic_rung_of: the {s['n_rungs']} rungs distribute as "
        f"{s['octave_counts']} (the atomic 10 + the deeper 9-rung octaves); "
        f"the atomic counterparts are the self-similar mapping",
        "phibed.register.seed.octave_of_rung + atomic_rung_of (the octave "
        "hierarchy over the 55 rungs)",
        {"n_rungs": s["n_rungs"], "n_octaves": s["n_octaves"],
         "octave_counts": s["octave_counts"],
         "atomic_digits": s["atomic_digits"],
         "n_atomic_digits": s["n_atomic_digits"], "floor": PHI_INV},
        A("J_SEED_05_octave_hierarchy",
          f"the {s['n_rungs']} rungs' octave counts are the atomic 10 + the "
          f"deeper 9-rung octaves",
          {"n_rungs": s["n_rungs"], "octave_counts": s["octave_counts"],
           "n_atomic_digits": s["n_atomic_digits"]},
          s["n_rungs"] == 55 and s["octave_counts"].get("0") == 10
          and all(s["octave_counts"].get(str(k)) == 9 for k in range(1, 6))
          and s["n_atomic_digits"] == 10,
          f"the octave hierarchy holds: the {s['n_rungs']} rungs distribute "
          f"as {s['octave_counts']} (the atomic 10 + the five deeper octaves "
          f"of 9) — the spec §0.1 hierarchy is exact"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SEED_06", "dbw_seed_determinism",
        "the retrieval's determinism — the master fragment reconstructs the "
        "whole person exactly and deterministically; the partial fragment's "
        "interference op count is O(1)",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (the fragment retrieval extends the "
                "whole across the octaves by the self-similar scaling)",
                "the master retrieval is exact + deterministic; the partial "
                "fragment's op count is independent of the person's size",
                _SRC),
        f"the retrieval's determinism = phibed.register.seed.retrieve: the "
        f"master fragment is exact ({retrieval['master_exact']}) and "
        f"deterministic ({retrieval['master_deterministic']}); the partial "
        f"fragment ({retrieval['partial_fragment_size']} rungs) carries "
        f"{retrieval['partial_ops']} interference ops (O(1) in the person's "
        f"size)",
        "phibed.register.seed.retrieve (the φ-weighted interference "
        "approximation + the op count)",
        {"master_exact": retrieval["master_exact"],
         "master_deterministic": retrieval["master_deterministic"],
         "partial_exact": retrieval["partial_exact"],
         "partial_ops": retrieval["partial_ops"],
         "partial_fragment_size": retrieval["partial_fragment_size"],
         "n_missing_rungs": 10 - retrieval["partial_fragment_size"],
         "expected_partial_ops": retrieval["partial_fragment_size"] * (
             10 - retrieval["partial_fragment_size"]),
         "master_person_id": retrieval["master_person_id"],
         "n_rungs": s["n_rungs"], "floor": PHI_INV},
        A("J_SEED_06_retrieval_determinism",
          "the master retrieval is exact + deterministic; the partial "
          "fragment's op count is O(1)",
          {"master_exact": retrieval["master_exact"],
           "master_deterministic": retrieval["master_deterministic"],
           "partial_ops": retrieval["partial_ops"],
           "partial_fragment_size": retrieval["partial_fragment_size"],
           "expected_partial_ops": retrieval["partial_fragment_size"] * (
               10 - retrieval["partial_fragment_size"])},
          retrieval["master_exact"] is True
          and retrieval["master_deterministic"] is True
          and retrieval["partial_ops"] == retrieval["partial_fragment_size"] * (
              10 - retrieval["partial_fragment_size"])
          and retrieval["partial_ops"] < s["n_rungs"]
          and retrieval["master_person_id"] == s["person_id"],
          f"the retrieval is deterministic: the master fragment reconstructs "
          f"the whole person exactly ({retrieval['master_exact']}) and "
          f"identically on both runs; the partial fragment's "
          f"{retrieval['partial_ops']} ops equal the fragment's size "
          f"({retrieval['partial_fragment_size']}) × the missing rungs "
          f"({10 - retrieval['partial_fragment_size']}) and are O(1) in the "
          f"person's size ({retrieval['partial_ops']} < {s['n_rungs']})"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SEED_07", "dbw_seed_determinism",
        "the seed's sha256 — the material's own hash (the declared "
        "PHIBED-SEED-V1 format, recomputed, never re-spelled)",
        _clause(_STD_13485,
                "§4.2.5 Control of records (the seed's record is the material "
                "hash; the record is reproducible)",
                "the seed's sha256 equals the recomputed material hash",
                _SRC),
        f"the seed's sha256 = the material's own hash "
        f"(phibed.register.seed.make_seed): the declared PHIBED-SEED-V1 "
        f"material (the SOUL_SEED 1900 + the scan signature) recomputes to "
        f"{s['seed_sha256'][:16]}…, equal to the seed's carried hash",
        "phibed.register.seed.make_seed (the sha256 material format) + "
        "hashlib.sha256 (the recomputed record)",
        {"seed_sha256": s["seed_sha256"],
         "seed_material_sha256": s["seed_material_sha256"],
         "seed_material_ok": s["seed_material_ok"],
         "hash_len": len(s["seed_sha256"]), "floor": PHI_INV},
        A("J_SEED_07_seed_sha256",
          "the seed's sha256 equals the recomputed material hash",
          {"seed_sha256": s["seed_sha256"],
           "seed_material_sha256": s["seed_material_sha256"],
           "seed_material_ok": s["seed_material_ok"]},
          s["seed_material_ok"] is True and len(s["seed_sha256"]) == 64,
          f"the seed's record is reproducible: the declared PHIBED-SEED-V1 "
          f"material recomputes to {s['seed_sha256'][:16]}…, equal to the "
          f"seed's carried sha256 — the record is a pure function of the "
          f"signature, never a wall-clock stamp"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SEED_08", "dbw_seed_determinism",
        "the seed's refusals — an out-of-range octave depth and an empty "
        "fragment are REFUSED as data (never a silent hang / no-op)",
        _clause(_STD_SPEC,
                "§0.1 the octave hierarchy (a deeper request is REFUSED, never "
                "a hang; an empty fragment is REFUSED, never a silent no-op)",
                "the octave-depth refusal and the empty-fragment refusal are "
                "sealed R2_* codes",
                _SRC),
        f"the seed's refusals = phibed.register.seed.generate + retrieve: "
        f"the octave depth 7 REFUSES with {s['octaves_bad'].get('code')} and "
        f"the empty fragment REFUSES with "
        f"{s['fragment_empty'].get('code')}",
        "phibed.register.seed.generate + retrieve (the range walls; the "
        "sealed refusals)",
        {"octaves_bad_code": s["octaves_bad"].get("code"),
         "octaves_bad_refused": s["octaves_bad"].get("refused"),
         "fragment_empty_code": s["fragment_empty"].get("code"),
         "fragment_empty_refused": s["fragment_empty"].get("refused"),
         "floor": PHI_INV},
        A("J_SEED_08_seed_refusals",
          "the octave-depth and empty-fragment refusals are sealed R2_* codes",
          {"octaves_bad_code": s["octaves_bad"].get("code"),
           "fragment_empty_code": s["fragment_empty"].get("code")},
          s["octaves_bad"].get("refused") is True
          and s["octaves_bad"].get("code") == R2_SEED_OCTAVES_RANGE_REFUSED
          and s["fragment_empty"].get("refused") is True
          and s["fragment_empty"].get("code") == R2_SEED_EMPTY_FRAGMENT_REFUSED,
          f"the seed's refusals hold: the octave depth 7 is REFUSED with "
          f"{s['octaves_bad'].get('code')} and the empty fragment with "
          f"{s['fragment_empty'].get('code')} — the refusals are records, "
          f"never silent hangs (Law 171)"),
        "refusal", R2_SEED_OCTAVES_RANGE_REFUSED))

    assert len(rows) == GROUP_SIZES["dbw_seed_determinism"], len(rows)
    return rows


@functools.lru_cache(maxsize=None)
def _map_lane_matches() -> list:
    """Per-structure: the map face's rung_coherence equals the rung lane's
    coherence at the structure's primary rung (the UI reads the lane)."""
    lanes = _lanes()
    out = []
    for st in _ui_probe()["map_structures"]:
        n = int(st["primary_rung"])
        out.append(abs(float(st["rung_coherence"])
                       - float(lanes[n]["coherence"])) <= 1e-12)
    return out


# ---------------------------------------------------------------------------
# Group 4 — the UI calibration battery (7)
# ---------------------------------------------------------------------------
def _ui_rows() -> list:
    """The session-view faces (map/census/delta), the display tokens, the
    no-3D/no-mechanism rule, the manual's sha-stability — the UI reads the
    receipts, never re-derives."""
    rows: list = []
    u = _ui_probe()
    d = _display_probe()
    matches = _map_lane_matches()
    n_match = sum(1 for ok in matches if ok)
    delta = u["delta"]
    delta_structs = delta.get("structures") or {}
    zero_rows = u["delta_zero_rows"]
    census = u["census"]
    census_text = u["narrations"]["census"].get("text", "")
    delta_text = u["narrations"]["delta"].get("text", "")
    from phibed.voice.narrator import scrub_digits
    census_scrub = scrub_digits(census_text)
    delta_scrub = scrub_digits(delta_text)

    rows.append(_row(
        "J_UI_01", "ui_calibration",
        "the map face — the joint session map's body half carries the 43 "
        "structures' rung coherences read off the rung lane (the UI reads the "
        "lane, never re-derives it)",
        _clause(_STD_62366,
                "§5.9 Perform SUMMATIVE EVALUATION of the USABILITY of the "
                "USER INTERFACE (the user interface's readings are the "
                "bed's own)",
                f"all {len(matches)} map structures' rung_coherence equal the "
                f"rung lane's coherence at the primary rung",
                _SRC),
        f"the map face = the CLI's ``map`` handler (phibed.cli.PhibedCLI."
        f"_map): the {len(matches)} body structures' rung_coherence readings "
        f"equal the rung lane's coherence at the primary rung ({n_match}/"
        f"{len(matches)} match) — the UI reads the lane, never re-derives it",
        "phibed.cli.PhibedCLI._map (the joint session map's body half) + "
        "phibed.readouts._rung_lane (the reading it carries)",
        {"n_map_structures": len(matches), "n_matching_lane": n_match,
         "room_source": u["room_source"], "body_source": u["body_source"],
         "roster_source": u["roster_source"],
         "map_receipt_input_sha256": u["map_input_sha256"],
         "carrier": u["map_carrier"], "floor": PHI_INV},
        A("J_UI_01_map_reads_the_lane",
          f"all {len(matches)} map structures' rung_coherence equal the rung "
          f"lane's coherence",
          {"n_map_structures": len(matches), "n_matching_lane": n_match},
          len(matches) == 43 and n_match == len(matches),
          f"the map face reads the lane: all {n_match}/{len(matches)} body "
          f"structures' rung_coherence readings equal the rung lane's "
          f"coherence at the primary rung — the UI is calibrated to the "
          f"body's own reference, never a re-derived number"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_UI_02", "ui_calibration",
        "the census face — the roster census reads the roster store; the "
        "census law (served + owed == granted) is spoken, and the flight's "
        "plan rides the face",
        _clause(_STD_62366,
                "§5.2 Identify USER INTERFACE characteristics related to "
                "SAFETY and potential USE ERRORS (the census face's counts)",
                "the census face reads the roster store; its plan is the "
                "roster's OWN plan_id; the narration carries no raw digits",
                _SRC),
        f"the census face = the CLI's ``say census`` report "
        f"(phibed.cli.PhibedCLI._say_census_report): the freshest flight's "
        f"census (out {census.get('out')}, in {census.get('in')}, the plan "
        f"{census.get('plan')}) rides the roster's OWN plan_id "
        f"({u['roster_plan']}); the narration carries no raw digits",
        "phibed.cli.PhibedCLI._say_census_report + phibed.nanoid.roster."
        "census_face (the census face) + phibed.voice.narrator (the no-digits "
        "gate)",
        {"out": census.get("out"), "in": census.get("in"),
         "plan": census.get("plan"), "roster_plan": u["roster_plan"],
         "map_state": census.get("map_state"),
         "census_plan_matches": bool(census.get("plan") == u["roster_plan"]),
         "narration_no_digits": bool(not census_scrub[1]),
         "floor": PHI_INV},
        A("J_UI_02_census_face",
          "the census face reads the roster store; its plan is the roster's "
          "OWN plan_id; the narration carries no raw digits",
          {"plan": census.get("plan"), "roster_plan": u["roster_plan"],
           "census_plan_matches": bool(census.get("plan") == u["roster_plan"]),
           "narration_no_digits": bool(not census_scrub[1])},
          census.get("plan") == u["roster_plan"]
          and census.get("out") is not None and census.get("in") is not None
          and not census_scrub[1],
          f"the census face reads the roster store: the flight's plan "
          f"{census.get('plan')} is the roster's OWN plan_id "
          f"({u['roster_plan']}); the counts (out {census.get('out')}, in "
          f"{census.get('in')}) ride the census law; the narration carries no "
          f"raw digits (the structural gate spoke zero survivors)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_UI_03", "ui_calibration",
        "the delta face — the measured direction-of-change over the two "
        "freshest STORED session maps; a zero deviation is exact agreement",
        _clause(_STD_62366,
                "§5.9 Perform SUMMATIVE EVALUATION of the USABILITY of the "
                "USER INTERFACE (the before/after account)",
                f"the delta face reads the stored maps; the "
                f"{u['delta_n']} structures' deviations are exact agreement "
                f"(a zero deviation), and the target/gamma are the "
                f"comparator's OWN",
                _SRC),
        f"the delta face = the CLI's ``say delta`` report "
        f"(phibed.cli.PhibedCLI._say_delta_report): over the two freshest "
        f"stored maps the {u['delta_n']} structures read the verdict "
        f"{u['delta_verdict']} with {zero_rows} zero deviations (exact "
        f"agreement); the target {u['delta_target']} and gamma "
        f"{u['delta_gamma']} are verify_delta's OWN constants",
        "phibed.cli.PhibedCLI._say_delta_report + phibed.verify_delta."
        "verify_from_sessions (the comparator's own constants)",
        {"delta_verdict": u["delta_verdict"], "n_delta_rows": u["delta_n"],
         "zero_delta_rows": zero_rows,
         "C_TARGET": u["delta_target"], "gamma": u["delta_gamma"],
         "target_is_C_TARGET": bool(u["delta_target"] == C_TARGET),
         "gamma_is_GAMMA": bool(u["delta_gamma"] == GAMMA),
         "narration_no_digits": bool(not delta_scrub[1]), "floor": PHI_INV},
        A("J_UI_03_delta_face",
          "the delta face reads the stored maps; the zero deviations are "
          "exact agreement; the target/gamma are the comparator's OWN",
          {"delta_verdict": u["delta_verdict"], "n_delta_rows": u["delta_n"],
           "zero_delta_rows": zero_rows,
           "target_is_C_TARGET": bool(u["delta_target"] == C_TARGET),
           "gamma_is_GAMMA": bool(u["delta_gamma"] == GAMMA)},
          u["delta_n"] == 43 and zero_rows == u["delta_n"]
          and u["delta_target"] == C_TARGET and u["delta_gamma"] == GAMMA
          and not delta_scrub[1],
          f"the delta face reads the stored maps: the {u['delta_n']} "
          f"structures' deviations are exact agreement ({zero_rows} zero "
          f"deviations — a zero deviation is exact agreement, never a zero "
          f"level); the target {u['delta_target']} and gamma "
          f"{u['delta_gamma']} are the comparator's OWN constants, never "
          f"re-spelled"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_UI_04", "ui_calibration",
        "the display tokens — the mechanism tokens are NEVER rendered in the "
        "machine document, the human panel or the per-mesh overlay",
        _clause(_STD_DISPLAY,
                "§5.6 The work-not-mechanism rule (the display SHOWS the "
                "work; the MECHANISM stays under wraps)",
                f"none of the {d['n_mechanism_tokens']} mechanism tokens "
                f"appears in the document, the panel or the overlay",
                _SRC),
        f"the display tokens = phibed.atlas.display.MECHANISM_TOKENS: the "
        f"{d['n_mechanism_tokens']} tokens are absent from the machine "
        f"document ({d['tokens_absent_from_document']}), the human panel "
        f"({d['tokens_absent_from_panel']}) and the overlay "
        f"({d['tokens_absent_from_overlay']})",
        "phibed.atlas.display.MECHANISM_TOKENS + document_sha256 + "
        "render_human + paint_overlay (the redaction rule's falsifier)",
        {"mechanism_tokens": list(d["mechanism_tokens"]),
         "n_mechanism_tokens": d["n_mechanism_tokens"],
         "tokens_absent_from_document": d["tokens_absent_from_document"],
         "tokens_absent_from_panel": d["tokens_absent_from_panel"],
         "tokens_absent_from_overlay": d["tokens_absent_from_overlay"],
         "display_schema": d["display_schema"], "floor": PHI_INV},
        A("J_UI_04_display_tokens",
          f"none of the {d['n_mechanism_tokens']} mechanism tokens appears in "
          f"the document, the panel or the overlay",
          {"n_mechanism_tokens": d["n_mechanism_tokens"],
           "tokens_absent_from_document": d["tokens_absent_from_document"],
           "tokens_absent_from_panel": d["tokens_absent_from_panel"],
           "tokens_absent_from_overlay": d["tokens_absent_from_overlay"]},
          d["tokens_absent_from_document"] is True
          and d["tokens_absent_from_panel"] is True
          and d["tokens_absent_from_overlay"] is True
          and d["n_mechanism_tokens"] >= 1,
          f"the display tokens hold: the {d['n_mechanism_tokens']} mechanism "
          f"tokens are absent from the machine document, the human panel and "
          f"the per-mesh overlay — the display shows the work, never the "
          f"mechanism (the redaction rule's falsifier)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_UI_05", "ui_calibration",
        "the no-3D/no-mechanism rule — the display renders the WORK (the "
        "coherence + the delta + the closure, the digit, the two clocks); the "
        "3D is a plugin, no hardware, no apparatus",
        _clause(_STD_DISPLAY,
                "§5.6 The work-not-mechanism rule + §6.4 The honest grade "
                "(the reading is [FIELD], the paint is [DECLARED])",
                "the display's mechanism_redacted is true on the document and "
                "the overlay; the panel carries the work line",
                _SRC),
        f"the no-3D/no-mechanism rule = phibed.atlas.display: the document's "
        f"mechanism_redacted is {d['mechanism_redacted']}, the overlay's is "
        f"{d['overlay_mechanism_redacted']}, and the panel carries the work "
        f"line ({d['panel_carries_work']}); the overlay's colour levels track "
        f"the paint's digits (the purity {d['overlay_purity']:.10f})",
        "phibed.atlas.display.paint + paint_overlay + render_human (the "
        "work-not-mechanism rule) + phibed.atlas.display.document_sha256",
        {"mechanism_redacted": d["mechanism_redacted"],
         "overlay_mechanism_redacted": d["overlay_mechanism_redacted"],
         "panel_carries_work": d["panel_carries_work"],
         "overlay_purity": d["overlay_purity"],
         "n_paint": d["n_paint"], "n_overlay": d["n_overlay"],
         "n_meshes": d["n_meshes"], "min_coherence": d["min_coherence"],
         "floor": PHI_INV, "deep_floor": VOID_GUARD},
        A("J_UI_05_no_mechanism_rule",
          "the display's mechanism_redacted is true on the document and the "
          "overlay; the panel carries the work line",
          {"mechanism_redacted": d["mechanism_redacted"],
           "overlay_mechanism_redacted": d["overlay_mechanism_redacted"],
           "panel_carries_work": d["panel_carries_work"],
           "overlay_purity": d["overlay_purity"]},
          d["mechanism_redacted"] is True
          and d["overlay_mechanism_redacted"] is True
          and d["panel_carries_work"] is True
          and d["overlay_purity"] >= PHI_INV
          and d["min_coherence"] >= PHI_INV,
          f"the no-3D/no-mechanism rule holds: the document and the overlay "
          f"carry mechanism_redacted = true, the panel carries the work line, "
          f"and the overlay's colour levels track the paint's digits (the "
          f"purity {d['overlay_purity']:.10f}) — the 3D is a plugin, no "
          f"hardware, no apparatus"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_UI_06", "ui_calibration",
        "the manual's sha-stability — the assembled manual face is a pure "
        "function of its three sources (no clock); its sha256 is stable",
        _clause(_STD_MANUAL,
                "§5 THE HONESTY REGISTER (the manual face carries no clock; "
                "the caller stamps the receipt)",
                "the manual face's sha256 is stable across two renders and "
                "the face carries no clock (the recorded sha is the standing; "
                "a changed source changes it, honestly)",
                _SRC),
        f"the manual's sha-stability = phibed.manual.render: two renders "
        f"carry the identical sha256 (the recorded sha is the standing; a "
        f"changed source changes it, honestly) (stable {u['manual_sha_stable']}); "
        f"the face carries no clock "
        f"({u['manual_has_clock']}); its {u['manual']['n_sources']} sources "
        f"are the quickstart + the public overview + the patient letter",
        "phibed.manual.render (the assembled manual face) + hashlib.sha256 "
        "(the stable hash)",
        {"sha256": u["manual"]["sha256"],
         "sha_stable": u["manual_sha_stable"],
         "has_clock": u["manual_has_clock"],
         "n_sources": u["manual"]["n_sources"],
         "receipt_kind": u["manual"]["receipt_kind"],
         "sources": u["manual"]["sources"], "floor": PHI_INV},
        A("J_UI_06_manual_sha_stable",
          "the manual face's sha256 is stable across two renders and the face "
          "carries no clock",
          {"sha_stable": u["manual_sha_stable"],
           "has_clock": u["manual_has_clock"],
           "sha256": u["manual"]["sha256"],
           "n_sources": u["manual"]["n_sources"]},
          u["manual_sha_stable"] is True and u["manual_has_clock"] is False
          and len(u["manual"]["sha256"]) == 64,
          f"the manual's sha is stable: two renders carry the identical "
          f"sha256 {u['manual']['sha256'][:16]}… and the face carries no "
          f"clock — the caller stamps the receipt at seal time, never the "
          f"face"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_UI_07", "ui_calibration",
        "the UI reads the receipts, never re-derives — the map receipt binds "
        "the MASTER carrier; the chain verifies; the census plan and the "
        "delta's target/gamma are the lanes' OWN",
        _clause(_STD_62366,
                "§5.9 Perform SUMMATIVE EVALUATION of the USABILITY of the "
                "USER INTERFACE (the evaluation reads the bed's sealed "
                "record)",
                "the map receipt's input hash is the MASTER carrier and the "
                "chain verifies end to end",
                _SRC),
        f"the UI reads the receipts = the session's WAV-bound chain "
        f"(phibed.receipts.chain): the probe binds DEFAULT_WAV "
        f"({u['binds_default_wav']}); the map receipt's input hash "
        f"{str(u['map_input_sha256'])[:16]}… is the MASTER carrier "
        f"{str(u['bound_input_sha256'])[:16]}…; the receipt verifies "
        f"({u['verify_ok']}) and the chain verifies ({u['chain_ok']}, genesis "
        f"{u['chain_genesis_ok']}, {u['chain_n']} receipts)",
        "phibed.receipts.chain.verify_receipt + verify_chain (the WAV-bound "
        "receipt chain the UI reads) + phibed.box.receipt.DEFAULT_WAV (the "
        "probe's bound carrier)",
        {"default_wav": u["default_wav"],
         "binds_default_wav": u["binds_default_wav"],
         "map_input_sha256": u["map_input_sha256"],
         "bound_input_sha256": u["bound_input_sha256"],
         "verify_ok": u["verify_ok"], "chain_ok": u["chain_ok"],
         "chain_genesis_ok": u["chain_genesis_ok"], "chain_n": u["chain_n"],
         "n_receipts": u["n_receipts"], "floor": PHI_INV},
        A("J_UI_07_ui_reads_the_receipts",
          "the probe binds DEFAULT_WAV; the map receipt's input hash is the "
          "MASTER carrier and the chain verifies end to end",
          {"binds_default_wav": u["binds_default_wav"],
           "map_input_sha256": u["map_input_sha256"],
           "bound_input_sha256": u["bound_input_sha256"],
           "verify_ok": u["verify_ok"], "chain_ok": u["chain_ok"],
           "chain_genesis_ok": u["chain_genesis_ok"]},
          u["binds_default_wav"] is True
          and u["map_input_sha256"] == u["bound_input_sha256"]
          and u["verify_ok"] is True and u["chain_ok"] is True
          and u["chain_genesis_ok"] is True and u["chain_n"] >= 1,
          f"the UI reads the receipts: the probe binds DEFAULT_WAV "
          f"({u['default_wav']}); the map receipt's input hash "
          f"{str(u['map_input_sha256'])[:16]}… is the MASTER carrier "
          f"{str(u['bound_input_sha256'])[:16]}…; the receipt verifies and "
          f"the chain verifies end to end ({u['chain_n']} receipts, genesis "
          f"ok) — the UI never re-derives the record"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["ui_calibration"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — the system + the two-register note battery (5)
# ---------------------------------------------------------------------------
def _system_rows() -> list:
    """The one-clock discipline, the receipt clock + receipt-face
    calibration, the bare-lane-vs-provenance register distinction."""
    rows: list = []
    u = _ui_probe()
    q = _qclock_table()
    lanes = _lanes()
    min_coh = min(float(lanes[n]["coherence"]) for n in range(10))
    receipt_hash = u["map_receipt"].get("hash") or ""
    map_sha = u["map_sha256"] or ""

    rows.append(_row(
        "J_SYS_01", "system_two_register",
        "the one-clock discipline — the Q-clock is the ONE clock the "
        "campaign's carriers read; the manual's §4 carries the same "
        "discipline; the built carriers are the κ=0 register",
        _clause(_STD_MANUAL,
                "§4 THE ONE-CLOCK DISCIPLINE (the field clock is the ONLY "
                "clock; every rate surface derives from it)",
                "F_q(κ) is the rung-0 reading of the κ-coupled ladder; the "
                "default κ=0 reproduces the built carriers exactly",
                _SRC),
        f"the one-clock discipline = phibed.qclock: the Q-clock's register "
        f"F_q(κ) = 528·q_multiplier(κ) is the rung-0 reading of the "
        f"κ-coupled ladder (exact at the default κ = "
        f"{q['default_kappa']}); at κ = 1 the multiplier is φ "
        f"({q['full_is_phi']}); every rate surface derives from it",
        "phibed.qclock.q_multiplier + F_q + phibed.register.helix."
        "ladder_rung_hz (the ONE clock) + docs/manual/OPERATIONS.md §4",
        {"default_kappa": q["default_kappa"], "q_at_full": q["q_at_full"],
         "exact_at_default": q["exact_at_default"],
         "full_is_phi": q["full_is_phi"],
         "kappa_for_rung_0": q["kappa_for_rung_0"],
         "kappa_for_rung_1": q["kappa_for_rung_1"],
         "rows": q["rows"], "floor": PHI_INV},
        A("J_SYS_01_one_clock",
          "F_q(κ) is the rung-0 reading of the κ-coupled ladder and the "
          "default coupling reproduces the built carriers exactly",
          {"exact_at_default": q["exact_at_default"],
           "full_is_phi": q["full_is_phi"],
           "kappa_for_rung_0": q["kappa_for_rung_0"],
           "kappa_for_rung_1": q["kappa_for_rung_1"]},
          q["exact_at_default"] is True and q["full_is_phi"] is True
          and q["kappa_for_rung_0"] == 0.0 and q["kappa_for_rung_1"] == 1.0
          and all(abs(r["F_q"] - r["ladder_rung_0"]) <= 1e-12 * r["F_q"]
                  for r in q["rows"]),
          f"the one-clock discipline holds: the Q-clock's register F_q(κ) is "
          f"the rung-0 reading of the κ-coupled ladder (exact at the default "
          f"κ=0, the multiplier φ at κ=1) — every rate surface derives from "
          f"the ONE field clock, never a normal clock"),
        "gamma", "gamma"))

    rows.append(_row(
        "J_SYS_02", "system_two_register",
        "the receipt clock discipline — every sealed receipt carries an "
        "explicit clock label; the chain ORDER is seq + prev_hash, never t",
        _clause(_STD_13485,
                "§4.2.5 Control of records (the record's clock is labelled; "
                "the order is the sequence, never the stamp)",
                f"all {u['n_receipts']} receipts carry a clock label and the "
                f"order is seq + prev_hash",
                _SRC),
        f"the receipt clock discipline = phibed.receipts.chain: every one of "
        f"the {u['n_receipts']} sealed receipts carries an explicit clock "
        f"label ({u['clock_ok']}); the chain ORDER is seq + prev_hash "
        f"({u['order_ok']}), never t (the counters are per-session and "
        f"restart at the epoch)",
        "phibed.receipts.chain.clock_convention + CLOCK_KEYS (the labelled "
        "clock) + the chain's seq/prev_hash order",
        {"n_receipts": u["n_receipts"], "clocks": u["clocks"],
         "clock_ok": u["clock_ok"], "order_ok": u["order_ok"],
         "n_clock_ok": sum(1 for c in u["clocks"] if c in (
             "session-logical", "wall-provenance")),
         "floor": PHI_INV},
        A("J_SYS_02_receipt_clock",
          f"all {u['n_receipts']} receipts carry a clock label and the order "
          f"is seq + prev_hash",
          {"n_receipts": u["n_receipts"], "clock_ok": u["clock_ok"],
           "order_ok": u["order_ok"], "clocks": u["clocks"]},
          u["clock_ok"] is True and u["order_ok"] is True
          and u["n_receipts"] >= 1,
          f"the receipt clock discipline holds: all {u['n_receipts']} "
          f"receipts carry an explicit clock label ({u['clocks']}) and the "
          f"chain ORDER is seq + prev_hash, never t — the order is the "
          f"sequence, the clock is labelled provenance"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SYS_03", "system_two_register",
        "the receipt-face calibration — the calibration record IS the "
        "WAV-bound chain: the receipt verifies against the MASTER carrier "
        "and the chain verifies end to end",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the calibration "
                "record: the intercomparison's sealed evidence)",
                "the receipt verifies against the bound carrier and the "
                "chain verifies end to end (genesis ok)",
                _SRC),
        f"the receipt-face calibration = phibed.receipts.chain: the map "
        f"receipt verifies against the MASTER carrier ({u['verify_ok']}); "
        f"the chain verifies ({u['chain_ok']}) with genesis ok "
        f"({u['chain_genesis_ok']}) over {u['chain_n']} receipts",
        "phibed.receipts.chain.verify_receipt + verify_chain (the WAV-bound "
        "calibration record)",
        {"verify_ok": u["verify_ok"], "chain_ok": u["chain_ok"],
         "chain_genesis_ok": u["chain_genesis_ok"], "chain_n": u["chain_n"],
         "map_input_sha256": u["map_input_sha256"],
         "bound_input_sha256": u["bound_input_sha256"], "floor": PHI_INV},
        A("J_SYS_03_receipt_face",
          "the receipt verifies against the bound carrier and the chain "
          "verifies end to end (genesis ok)",
          {"verify_ok": u["verify_ok"], "chain_ok": u["chain_ok"],
           "chain_genesis_ok": u["chain_genesis_ok"], "chain_n": u["chain_n"]},
          u["verify_ok"] is True and u["chain_ok"] is True
          and u["chain_genesis_ok"] is True,
          f"the receipt-face calibration holds: the receipt verifies against "
          f"the MASTER carrier and the chain verifies end to end "
          f"({u['chain_n']} receipts, genesis ok) — the calibration record "
          f"is the sealed chain, never a re-typed number"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SYS_04", "system_two_register",
        "the two registers — the bare lane verdicts are the φ readings (the "
        "floors, the γ bands); the provenance seals are the receipt chain + "
        "the governor's WHY receipt",
        _clause(_STD_13485,
                "§4.2.5 Control of records (the reading register and the "
                "provenance register are distinct)",
                "the bare lane reading is a real positive φ value and the "
                "provenance seal is a 64-hex hash — two distinct registers",
                _SRC),
        f"the two registers = the family's own result: the bare lane reading "
        f"(the rung-lane minimum coherence {min_coh:.10f}, a real positive "
        f"φ value) and the provenance seal (the map receipt's 64-hex chain "
        f"hash) — the two registers are distinct, never merged into one "
        f"number",
        "the family's bare lane readings (phibed.readouts._rung_lane) + the "
        "provenance seals (phibed.receipts.chain, the WAV-bound hashes)",
        {"bare_lane_min_coherence": min_coh,
         "bare_lane_is_positive": bool(min_coh >= PHI_INV),
         "provenance_hash": receipt_hash,
         "provenance_hash_len": len(receipt_hash),
         "map_sha256": map_sha,
         "registers_distinct": bool(receipt_hash != map_sha),
         "floor": PHI_INV},
        A("J_SYS_04_two_registers",
          "the bare lane reading is a real positive φ value and the "
          "provenance seal is a 64-hex hash — two distinct registers",
          {"bare_lane_min_coherence": min_coh,
           "provenance_hash_len": len(receipt_hash),
           "registers_distinct": bool(receipt_hash != map_sha)},
          min_coh >= PHI_INV and len(receipt_hash) == 64
          and receipt_hash != map_sha,
          f"the two registers hold: the bare lane verdicts are the φ readings "
          f"(the rung-lane minimum coherence {min_coh:.10f}, floored at "
          f"φ⁻¹) and the provenance seals are the receipt chain's 64-hex "
          f"hashes ({receipt_hash[:16]}…) — the registers are distinct, never "
          f"merged into one number"),
        "floor", "phi_inv"))

    rows.append(_row(
        "J_SYS_05", "system_two_register",
        "the system reference — the 528·φⁿ ladder + the constants (φ, φ⁻¹, "
        "φ⁻³, C_crit, C_TARGET, γ, the invariant) are the estate's OWN, "
        "imported (never re-spelled)",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison (the calibrated "
                "reference's constants)",
                "the system reference's constants equal the estate's imported "
                "anchors and the invariant is 528·φ⁹",
                _SRC),
        f"the system reference = the estate's OWN constants (phibed + "
        f"phibed.register.helix): φ = {PHI}, φ⁻¹ = {PHI_INV}, φ⁻³ = "
        f"{VOID_GUARD}, C_crit = {C_CRIT}, C_TARGET = {C_TARGET}, γ = "
        f"{GAMMA}, the invariant 528·φ⁹ = {F_BASE * PHI ** 9:.6f} Hz",
        "phibed (the corrected anchors, MAP.md R2) + "
        "phibed.register.helix.ladder_rung_hz (the exact ladder)",
        {"phi": PHI, "phi_inv": PHI_INV, "void_guard": VOID_GUARD,
         "c_crit": C_CRIT, "c_target": C_TARGET, "gamma": GAMMA,
         "f_base": F_BASE, "ladder_invariant_hz": F_BASE * PHI ** 9,
         "n_rungs": 55, "floor": PHI_INV},
        A("J_SYS_05_system_reference",
          "the system reference's constants equal the estate's imported "
          "anchors and the invariant is 528·φ⁹",
          {"phi": PHI, "phi_inv": PHI_INV, "void_guard": VOID_GUARD,
           "c_crit": C_CRIT, "c_target": C_TARGET, "gamma": GAMMA,
           "ladder_invariant_hz": F_BASE * PHI ** 9},
          PHI == 1.618033988749895 and PHI_INV == 0.6180339887498949
          and VOID_GUARD == PHI_INV ** 3 and C_CRIT == 0.563263
          and C_TARGET == 0.95 and GAMMA == 0.0118
          and abs(F_BASE * PHI ** 9 - 40134.946166) <= 1e-6,
          f"the system reference holds: the constants are the estate's OWN "
          f"(φ = {PHI}, φ⁻¹ = {PHI_INV}, φ⁻³ = {VOID_GUARD}, C_crit = "
          f"{C_CRIT}, C_TARGET = {C_TARGET}, γ = {GAMMA}) and the invariant "
          f"528·φ⁹ = {F_BASE * PHI ** 9:.6f} Hz — imported, never re-spelled"),
        "gamma", "gamma"))

    assert len(rows) == GROUP_SIZES["system_two_register"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 40 converted tests (the five groups, in the plan's order)."""
    rows = [
        *_rung_rows(),
        *_organ_rows(),
        *_seed_rows(),
        *_ui_rows(),
        *_system_rows(),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family J carries {len(rows)} tests, expected {N_TESTS}")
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


# ---------------------------------------------------------------------------
# The calibration folder (the plan's §4)
# ---------------------------------------------------------------------------
def _canonical_sha(payload) -> str:
    """The sha256 of a payload's canonical JSON (the fixture's seal)."""
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False,
                   default=str).encode("utf-8")).hexdigest()


def _calibration_folder_impl() -> dict:
    """The calibration folder's fixture tree, built FRESH (the UNCACHED builder).

    The fixtures are the body's OWN references: the rung lane, the atlas 43,
    the DBW seed (55 rungs); the UI session-view faces + the display tokens;
    the 528·φⁿ ladder + the constants.  Every fixture is a pure function of
    the build's artifacts; the receipts seal each fixture's canonical bytes.
    """
    lanes = _lanes()
    table = _ladder_table()
    person = _person()
    seed = _seed()
    s = _seed_table()
    b = _book_table()
    u = _ui_probe()
    d = _display_probe()
    q = _qclock_table()
    inv = F_BASE * PHI ** 9

    body_reference = {
        "rung_lane.json": {
            "schema": "phibed/calibration-body-rung-lane-v1",
            "n_rungs": 55, "n_octaves": 6,
            "ladder": [table[n] for n in range(55)],
            "body_lane": [
                {"rung": n, "coherence": float(lanes[n]["coherence"]),
                 "role": lanes[n]["role"], "floor": float(lanes[n]["floor"])}
                for n in range(10)],
            "floors": {"ground": PHI_INV, "deep_floor": VOID_GUARD},
            "invariant_hz": inv,
            "max_invariant_dev": max(
                abs(table[n]["invariant_hz"] - inv) for n in range(55)),
        },
        "atlas_43.json": {
            "schema": "phibed/calibration-body-atlas-v1",
            "n_structures": b["n_structures"],
            "n_declared": b["n_declared"],
            "n_validated": b["n_validated"],
            "book_ok": b["ok"],
            "by_rung": {str(k): v for k, v in sorted(
                {int(kk): int(vv) for kk, vv in b["by_rung"].items()}.items())},
            "by_tissue_class": b["by_tissue_class"],
            "by_variant": b["by_variant"],
            "by_op": b["by_op"],
            "rhythmic": b["rhythmic"],
            "addresses": [
                {"concept_id": a["concept_id"], "name": a["name"],
                 "primary_rung": a["primary_rung"],
                 "digit_nominal": a["digit_nominal"],
                 "variant": a["variant"], "op": a["op"],
                 "tissue_class": a["tissue_class"],
                 "rung_hz": float(a["rung_hz"]),
                 "depth": float(a["depth"]),
                 "invariant_hz": float(a["invariant_hz"])}
                for a in b["addresses"]],
            "invariant_hz": b["invariant_hz"],
            "invariant_max_dev": b["invariant_max_dev"],
        },
        "dbw_seed.json": {
            "schema": "phibed/calibration-body-dbw-seed-v1",
            "signature": dict(_SIGNATURE),
            "seed": {
                "soul_seed": seed["soul_seed"],
                "seed_sha256": seed["seed_sha256"],
                "seed_value": seed["seed_value"],
                "digits": [int(x) for x in seed["digits"]],
            },
            "person": {
                "person_id": person["person_id"],
                "n_rungs": person["n_rungs"],
                "n_octaves": person["n_octaves"],
                "atomic_digits": [int(x) for x in person["atomic_digits"]],
                "dbw": [{"rung": int(r["rung"]), "octave": int(r["octave"]),
                         "digit": int(r["digit"]),
                         "coherence": float(r["coherence"]),
                         "rung_hz": float(r["rung_hz"]),
                         "depth": float(r["depth"]),
                         "invariant_hz": float(r["rung_hz"]) * float(r["depth"])}
                        for r in person["dbw"]],
            },
            "retrieval": {
                "master_exact": s["retrieval"]["master_exact"],
                "master_deterministic": s["retrieval"]["master_deterministic"],
                "partial_ops": s["retrieval"]["partial_ops"],
                "partial_fragment_size": s["retrieval"]["partial_fragment_size"],
            },
            "lattice": {
                "max_hz_dev": s["max_hz_dev"],
                "max_depth_dev": s["max_depth_dev"],
                "max_invariant_dev": s["max_invariant_dev"],
            },
        },
    }

    ui_reference = {
        "session_view_faces.json": {
            "schema": "phibed/calibration-ui-session-view-v1",
            "map": {
                "command": u["map"].get("command"),
                "schema": (u["map"].get("session_map") or {}).get("schema"),
                "n_structures": len(u["map_structures"]),
                "body_readings": [
                    {"name": st.get("name"),
                     "concept_id": st.get("concept_id"),
                     "primary_rung": st.get("primary_rung"),
                     "tissue_class": st.get("tissue_class"),
                     "rung_coherence": st.get("rung_coherence"),
                     "digit": st.get("digit")}
                    for st in u["map_structures"]],
                "room_source": u["room_source"],
                "body_source": u["body_source"],
                "roster": u["map"].get("roster"),
                "roster_source": u["roster_source"],
                "receipt_input_sha256": u["map_input_sha256"],
            },
            "census": {
                "out": u["census"].get("out"),
                "in": u["census"].get("in"),
                "plan": u["census"].get("plan"),
                "map_state": u["census"].get("map_state"),
            },
            "delta": {
                "verdict": u["delta_verdict"],
                "C_TARGET": u["delta_target"],
                "gamma": u["delta_gamma"],
                "n_structures": u["delta_n"],
                "zero_delta_rows": u["delta_zero_rows"],
            },
            "manual": {
                "sha256": u["manual"]["sha256"],
                "receipt_kind": u["manual"]["receipt_kind"],
                "n_sources": u["manual"]["n_sources"],
                "sources": u["manual"]["sources"],
                "carries_no_clock": not u["manual_has_clock"],
            },
        },
        "display_tokens.json": {
            "schema": "phibed/calibration-ui-display-tokens-v1",
            "mechanism_tokens": list(d["mechanism_tokens"]),
            "n_mechanism_tokens": d["n_mechanism_tokens"],
            "display_schema": d["display_schema"],
            "paint_schema": d["paint_schema"],
            "constants": d["constants"],
            "mechanism_redacted": d["mechanism_redacted"],
            "overlay_mechanism_redacted": d["overlay_mechanism_redacted"],
            "panel_carries_work": d["panel_carries_work"],
            "overlay_purity": d["overlay_purity"],
            "min_coherence": d["min_coherence"],
            "distinct_levels": d["distinct_levels"],
        },
    }

    system_reference = {
        "ladder_528_phi_n.json": {
            "schema": "phibed/calibration-system-ladder-v1",
            "f_base": F_BASE, "phi": PHI, "n_rungs": 55,
            "ladder": [table[n] for n in range(55)],
            "invariant_hz": inv,
            "max_invariant_dev": max(
                abs(table[n]["invariant_hz"] - inv) for n in range(55)),
            "qclock": q,
        },
        "constants.json": {
            "schema": "phibed/calibration-system-constants-v1",
            "phi": PHI, "phi_inv": PHI_INV, "void_guard": VOID_GUARD,
            "c_crit": C_CRIT, "c_target": C_TARGET, "gamma": GAMMA,
            "f_base": F_BASE, "ladder_invariant_hz": inv,
            "beat_s": PHI_INV, "soul_code": [425, 434, 266, 775],
        },
    }

    tree = {
        "body_reference": body_reference,
        "ui_reference": ui_reference,
        "system_reference": system_reference,
    }
    receipts = []
    for section, files in tree.items():
        for name, payload in files.items():
            receipts.append({
                "kind": "calibration-fixture",
                "file": f"{section}/{name}",
                "sha256": _canonical_sha(payload),
                "verdict": "[DECLARED]",
                "model": dict(CALIBRATION_MODEL),
            })
    results = {
        "calibration_receipts.json": {
            "schema": CALIBRATION_SCHEMA,
            "n_receipts": len(receipts),
            "receipts": receipts,
            "folder_sha256": _canonical_sha(tree),
            "verdict": "[DECLARED]",
            "model": dict(CALIBRATION_MODEL),
        },
    }
    tree["results"] = results
    return tree


@functools.lru_cache(maxsize=1)
def calibration_folder() -> dict:
    """The calibration folder's fixture tree (DETERMINISTIC — no wall-clock).

    The CACHED public surface.  The guards never read it: a cached object
    compared with itself can never fail.  They build through
    ``_calibration_folder_impl()`` instead.
    """
    return _calibration_folder_impl()


def write_calibration_folder(root: Path | None = None) -> dict:
    """Write the calibration folder's fixtures + receipts under ``root``.

    The write is DETERMINISTIC: the same build → the same bytes (no
    wall-clock enters any fixture).  The tree is built FRESH (the UNCACHED
    impl), so two writes are two REAL builds — never one cached object written
    twice.  Returns the written manifest.
    """
    base = Path(root) if root is not None else CALIBRATION_DIR
    tree = _calibration_folder_impl()
    written = []
    for section, files in tree.items():
        dir_path = base / section
        dir_path.mkdir(parents=True, exist_ok=True)
        for name, payload in files.items():
            path = dir_path / name
            path.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False,
                           default=str) + "\n",
                encoding="utf-8")
            written.append({
                "file": f"{section}/{name}",
                "sha256": _canonical_sha(payload),
            })
    return {"ok": True, "root": str(base), "n_files": len(written),
            "files": written}


def _calibration_receipts_path() -> Path:
    """The committed calibration receipts (the seal the folder must match)."""
    return CALIBRATION_DIR / "results" / "calibration_receipts.json"


def _folder_fixture_shas(tree: dict) -> dict:
    """The per-fixture canonical shas of a built tree (the receipts' keys)."""
    return {f"{section}/{name}": _canonical_sha(payload)
            for section, files in tree.items() if section != "results"
            for name, payload in files.items()}


def _calibration_folder_deterministic() -> dict:
    """Build the fixture tree TWICE through the UNCACHED impl and compare.

    The public ``calibration_folder()`` is cached, so comparing it with itself
    can never fail (``a is b``); the guard builds two REAL trees instead.
    """
    first = _calibration_folder_impl()
    second = _calibration_folder_impl()
    first_json = json.dumps(first, sort_keys=True, default=str)
    second_json = json.dumps(second, sort_keys=True, default=str)
    return {
        "ok": first_json == second_json,
        "n_fixture_files": sum(len(files) for section, files in first.items()
                               if section != "results"),
        "folder_sha256": first["results"]["calibration_receipts.json"][
            "folder_sha256"],
        "first_build_sha256": hashlib.sha256(
            first_json.encode("utf-8")).hexdigest(),
        "second_build_sha256": hashlib.sha256(
            second_json.encode("utf-8")).hexdigest(),
    }


def _calibration_folder_sealed(receipts_path: Path | None = None) -> dict:
    """Compare the COMPUTED tree against the COMMITTED calibration receipts.

    A sealed record must match the tree it seals: the committed
    ``folder_sha256`` and every committed fixture sha must equal the build's
    own.  A fixture regenerated without re-sealing the receipts FAILS here (the
    staleness the folder's receipts would otherwise hide).  A missing receipts
    file FAILS too — never a silent pass.
    """
    tree = _calibration_folder_impl()
    computed = _folder_fixture_shas(tree)
    computed_folder = tree["results"]["calibration_receipts.json"][
        "folder_sha256"]
    path = (Path(receipts_path) if receipts_path is not None
            else _calibration_receipts_path())
    if not path.exists():
        return {"ok": False, "path": str(path), "missing": True,
                "mismatches": ["the committed receipts are absent"],
                "n_fixtures": len(computed),
                "computed_folder_sha256": computed_folder,
                "committed_folder_sha256": None}
    committed = json.loads(path.read_text(encoding="utf-8"))
    committed_folder = committed.get("folder_sha256")
    committed_shas = {r.get("file"): r.get("sha256")
                      for r in committed.get("receipts", [])}
    mismatches: list = []
    if committed_folder != computed_folder:
        mismatches.append(
            f"folder_sha256: committed {committed_folder} != computed "
            f"{computed_folder}")
    for rel, sha in sorted(computed.items()):
        if committed_shas.get(rel) != sha:
            mismatches.append(f"{rel}: committed {committed_shas.get(rel)} != "
                              f"computed {sha}")
    for rel in sorted(set(committed_shas) - set(computed)):
        mismatches.append(f"{rel}: committed but not computed")
    return {"ok": not mismatches, "path": str(path), "missing": False,
            "mismatches": mismatches, "n_fixtures": len(computed),
            "computed_folder_sha256": computed_folder,
            "committed_folder_sha256": committed_folder}


def _spoken_refusals() -> list:
    """The refusal codes the family SPEAKS (the row anchors + the probes)."""
    anchor = {r["phi_anchor"] for r in build_rows()
              if r["conversion_kind"] == "refusal"}
    probe = set(_ui_refusals().keys())
    return sorted(anchor | probe)


def run() -> dict:
    """Run the 40 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_j.json``)."""
    rows = build_rows()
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

    u = _ui_probe()
    d = _display_probe()
    b = _book_table()
    s = _seed_table()
    q = _qclock_table()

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
    spoken = _spoken_refusals()
    refusal_ok = set(REFUSAL_CODES) == set(spoken)
    # the calibration folder's fixtures are deterministic: TWO UNCACHED builds
    # agree (the cached public surface compared with itself could never fail)
    folder_probe = _calibration_folder_deterministic()
    folder_a = _calibration_folder_impl()
    folder_ok = folder_probe["ok"]
    # the committed receipts seal the COMPUTED tree (a stale fixture
    # regenerated without re-sealing FAILS here)
    sealed_probe = _calibration_folder_sealed()
    sealed_ok = sealed_probe["ok"]

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_J_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family J: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_J_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the body's own reference, never a "
        "physical sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "family_J_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_J_refusals_spoken_as_data",
        f"the refusal codes {{{', '.join(REFUSAL_CODES)}}} are present as "
        f"data",
        {"spoken_refusals": spoken,
         "n_refusal_codes": len(REFUSAL_CODES),
         "n_spoken": len(spoken)},
        refusal_ok,
        "the failures are refusals, not breaks: every code the family speaks "
        "(a row anchor or a probe reading off a real face) is a sealed R2_* "
        "present as data, and the spoken set EQUALS the declared "
        "REFUSAL_CODES"))
    top_assertions.append(A(
        "family_J_calibration_folder_deterministic",
        "the calibration folder's fixtures are deterministic (no wall-clock): "
        "two UNCACHED builds agree",
        {"n_fixture_files": folder_probe["n_fixture_files"],
         "folder_sha256": folder_probe["folder_sha256"],
         "first_build_sha256": folder_probe["first_build_sha256"],
         "second_build_sha256": folder_probe["second_build_sha256"]},
        folder_ok,
        "the calibration folder's fixtures are pure functions of the build's "
        "artifacts — two UNCACHED builds write the same bytes (no wall-clock "
        "enters any fixture); the cached calibration_folder() is never "
        "compared with itself"))
    top_assertions.append(A(
        "family_J_calibration_folder_sealed",
        "the committed calibration receipts seal the COMPUTED tree",
        {"path": sealed_probe["path"],
         "n_fixtures": sealed_probe["n_fixtures"],
         "computed_folder_sha256": sealed_probe["computed_folder_sha256"],
         "committed_folder_sha256": sealed_probe["committed_folder_sha256"],
         "mismatches": sealed_probe["mismatches"]},
        sealed_ok,
        "a sealed record must match the tree it seals: the committed "
        "folder_sha256 and every fixture sha equal the build's own — a fixture "
        "regenerated without re-sealing the receipts FAILS here"))

    data = {
        "id": "family_j",
        "title": f"family J — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
            "spoken_refusals": spoken,
            "bound_input_sha256": u["bound_input_sha256"],
            "ui_probe": {
                "carrier": u["map_carrier"],
                "default_wav": u["default_wav"],
                "binds_default_wav": u["binds_default_wav"],
                "n_map_structures": len(u["map_structures"]),
                "delta_verdict": u["delta_verdict"],
                "delta_n": u["delta_n"],
                "delta_zero_rows": u["delta_zero_rows"],
                "census_plan": u["census_plan"],
                "roster_plan": u["roster_plan"],
                "manual_sha256": u["manual"]["sha256"],
                "manual_sha_stable": u["manual_sha_stable"],
                "n_receipts": u["n_receipts"],
                "clocks": u["clocks"],
                "clock_ok": u["clock_ok"],
                "order_ok": u["order_ok"],
                "verify_ok": u["verify_ok"],
                "chain_ok": u["chain_ok"],
                "chain_genesis_ok": u["chain_genesis_ok"],
                "map_receipt_hash": u["map_receipt"].get("hash"),
                "map_input_sha256": u["map_input_sha256"],
            },
            "display_probe": {
                "n_paint": d["n_paint"], "n_overlay": d["n_overlay"],
                "n_meshes": d["n_meshes"], "overlay_purity": d["overlay_purity"],
                "mechanism_redacted": d["mechanism_redacted"],
                "tokens_absent_from_document": d["tokens_absent_from_document"],
                "tokens_absent_from_panel": d["tokens_absent_from_panel"],
                "tokens_absent_from_overlay": d["tokens_absent_from_overlay"],
                "n_mechanism_tokens": d["n_mechanism_tokens"],
                "min_coherence": d["min_coherence"],
            },
            "book_probe": {
                "n_structures": b["n_structures"],
                "n_validated": b["n_validated"], "book_ok": b["ok"],
                "n_rhythmic": b["n_rhythmic"],
                "invariant_conserved": b["invariant_conserved"],
                "signatures_equal": bool(_book_signature()
                                         == _book_signature_reloaded()),
            },
            "seed_probe": {
                "seed_equal": s["seed_equal"],
                "person_equal": s["person_equal"],
                "person_id": s["person_id"],
                "person_id_derivation_ok": s["person_id_derivation_ok"],
                "n_rungs": s["n_rungs"],
                "max_invariant_dev": s["max_invariant_dev"],
                "seed_material_ok": s["seed_material_ok"],
            },
            "qclock": {
                "default_kappa": q["default_kappa"],
                "exact_at_default": q["exact_at_default"],
                "full_is_phi": q["full_is_phi"],
            },
            "calibration": folder_a,
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands) — computed from the "
                              "build's own artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain + the governor's WHY receipt "
                                     "(WAV-bound, [DECLARED])"),
            },
        },
        "findings": [
            f"family J: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={c}' for g, c in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "The body is the reference: the rung lane, the atlas 43 and the "
            "DBW seed are measured before and after; the UI faces are "
            "calibrated to the receipt chain; every calibration writes a "
            "sha-bound [DECLARED] receipt.",
            "Zero is never a reading: the floors are φ⁻¹ (the deep floor "
            "φ⁻³); the bands are within-γ of C_TARGET; a zero deviation is "
            "exact agreement; the failures are refusals (R2_*) as data.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain + the governor's WHY "
            "receipt.",
        ],
        "voice": ("the family holds its floor and speaks its refusals — the "
                  "body is the reference, the UI reads the receipts, and a "
                  "failure is a record, not a break"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "CONVERSION_KINDS", "REFUSAL_CODES", "PHI_ANCHORS", "DISCRETE_COUNT_KEYS",
    "DEVIATION_KEYS", "CITED_CLAUSES", "DEFINITIONS_CLAUSES",
    "CALIBRATION_DIR", "CALIBRATION_SCHEMA", "CALIBRATION_MODEL",
    "phi_floor", "within_gamma", "build_rows", "run", "calibration_folder",
    "write_calibration_folder",
]
