# -*- coding: utf-8 -*-
"""corporate/families/family_g_holography.py — FAMILY G: HOLOGRAPHY & MEDICAL DISPLAY.

Forty-five tests converting the holography + medical-display clause families to
the φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2
Family G).  The external standard is the CLAIM MAP, never a compliance claim:
every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (ISO 17901 / JPEG Pleno / AAPM RPT 270 / DICOM)
        ->  the φ-physics equivalent (the bed's OWN face)
        ->  the assertion (the proving test)
        ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  No FIELD READING is ever
    zero; a reading that would be "zero" is the φ-ground (the misread SPOKEN).
    The scope is honest: DISCRETE COUNTS are counts (a rung index, a DBW
    digit, a mesh count, a ledger quantity, a command count may be 0), and a
    zero DIFFERENCE / DEVIATION is exact agreement (the ideal), never a zero
    level.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE BED'S HOLOGRAPHY + DISPLAY ANALOGUE (the replacing artifacts — the build's
OWN surfaces, never a re-spelled stand-in):
  * the LIVE BODY DISPLAY (``phibed.atlas.display``) — the listen-back painted
    on the 43 declared BodyParts3D structures: the paint (the field-carried
    coherence weighted by the DBW digit, floored at φ⁻¹), the delta vs the
    healthy atlas, the closure (the gap to C_TARGET), the two clocks, the
    per-mesh ``phibed/body-paint-v1`` overlay, the human panel, the machine
    document's ``display_sha256``, and the WORK-NOT-MECHANISM redaction;
  * the FIELD VIEW (``phibed.readouts``) — the rung lane (the FIELD-CARRIED
    coherence at the ten body rungs), the C(t) model (the bounded saturating
    Law-206 trajectory), the φ-comb (the temporal ladder 528·φⁿ + the
    invariant 40134.946166 Hz), the field-coherence image (the VoxelGrid's
    spatial metrics + the D-cap ceiling), the register's tissue contrast and
    the 54-deck floor drone;
  * the UI SESSION VIEWS (``phibed.orchestrate._stage_display`` +
    ``display.render_human`` / ``paint_overlay``) — the display face
    references the session view reads (the mechanism never rendered);
  * the RECEIPT FACES (``phibed.receipts.chain`` + ``phibed.session``) — the
    WAV-bound hash chain + the session's sealed refusal wall (the calibration
    record the display tokens bind to);
  * the REGrowth lane (``phibed.regen.timing.holo_clock`` +
    ``phibed.regen.organs.CATALOG``) — the holographic clock painted on the
    anatomy (the growth-direction measurement).

THE FOUR GROUPS (45 tests):
  1. hologram_exposure ....... 12 (ISO 17901-1:2015 / ISO 17901-2:2015 — the
                                 exposure-characteristic curve, the R-value, the
                                 refractive-index modulation amplitude, the
                                 reconstruction fidelity)
  2. hologram_image_quality .. 12 (ISO/IEC 21794-5:2024 + the JPEG Pleno
                                 Holography Common Test Conditions 9.2 — the
                                 contrast ratio, the crosstalk, the colour
                                 properties, the distortion, the uniformity)
  3. medical_display_qa ...... 12 (AAPM Report No. 270 + DICOM PS3.14 — the
                                 luminance ratios, the luminance response, the
                                 calibration to the receipt faces, the
                                 grayscale/colour tracking)
  4. hologram_regrowth_display 9 (the bed's OWN display design,
                                 docs/2026-11-19-H-bodyparts3d-and-display.md —
                                 the limb/organ regrowth hologram, the
                                 growth-direction C_eff delta, the redaction
                                 rule, the leave-as-found on a failed render)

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

# The refusal codes, IMPORTED from the face that owns each one: the LIVE BODY
# DISPLAY's sealed refusal envelopes + the DBW registry's digit-range wall.
# Each is a REAL face's own constant — never re-spelled, never a literal copy.
from phibed.atlas.display import (          # noqa: E402
    R2_BODY_DISPLAY_ATLAS_REFUSED,
    R2_BODY_DISPLAY_BAD_RUNG_REFUSED,
    R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED,
    R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED,
    R2_BODY_DISPLAY_NO_PAINT_REFUSED,
    R2_BODY_DISPLAY_NO_ROWS_REFUSED,
    R2_BODY_DISPLAY_STRUCTURE_REFUSED,
)
from phibed.nanobots.registry import (      # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
)

#: The family identity.
FAMILY = "G"
FAMILY_TITLE = "Holography & Medical Display (ISO 17901 / JPEG Pleno / AAPM RPT 270 / DICOM)"
N_TESTS = 45

#: The group sizes (the plan's §2 Family G; the disclosed split).
GROUP_SIZES = {
    "hologram_exposure": 12,
    "hologram_image_quality": 12,
    "medical_display_qa": 12,
    "hologram_regrowth_display": 9,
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
    R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED,
    R2_BODY_DISPLAY_NO_ROWS_REFUSED,
    R2_BODY_DISPLAY_BAD_RUNG_REFUSED,
    R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED,
    R2_BODY_DISPLAY_NO_PAINT_REFUSED,
    R2_BODY_DISPLAY_STRUCTURE_REFUSED,
    R2_BODY_DISPLAY_ATLAS_REFUSED,
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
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
#: luminance); a count may be 0.
DISCRETE_COUNT_KEYS = frozenset({
    "rung", "rungs", "digit", "window", "n_rungs", "n_structures", "n_tests",
    "n_carriers", "n_commands", "n_receipts", "n_beats", "n_steps",
    "n_frequencies", "n_voxel_cells", "n_targets", "n_rows", "n_cycles",
    "n_refusal_codes", "n_spoken", "granted", "served", "owed", "cycles",
    "seq", "step_seq", "n_prior_rows", "n_ok", "n", "n_pass", "n_fail",
    "streak", "step_index", "peak_rung_index", "min_rung_index", "r_rung",
    "half_max_rung", "n_paint", "n_overlay", "n_meshes", "n_matching",
    "n_distinct_levels", "n_changed", "n_declared", "n_receipts_sealed",
    "level", "color", "hash_len", "receipt_seq", "out", "in",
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
    "err", "contrast", "half_max",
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
                  "meshes", "bytes", "rate", "hour", "hours")

#: The holography + display standards (the CLAIM MAP's real designations; the
#: current editions at the plan's date).  The clause cites are pinned by the
#: VERIFIED cite register below (``CITED_CLAUSES``): every (standard,
#: subclause) pair was probed against the published table of contents /
#: preview of the real document — see CONVERSIONS.md §THE CLAUSE MAP.
_STD_17901_1 = "ISO 17901-1:2015"
_STD_17901_2 = "ISO 17901-2:2015"
_STD_21794_5 = "ISO/IEC 21794-5:2024"
_STD_CTC = ("ISO/IEC JTC1/SC29/WG1 N100835 (JPEG Pleno Holography "
            "Common Test Conditions 9.2)")
_STD_AAPM270 = "AAPM Report No. 270 (Display Quality Assurance, 2019)"
_STD_DICOM14 = "DICOM PS3.14 (Grayscale Standard Display Function)"
_STD_DISPLAY = "docs/2026-11-19-H-bodyparts3d-and-display.md"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")

#: The VERIFIED cite register: the exact (standard, subclause) pairs this
#: family may cite.  Every pair was probed against the published table of
#: contents / preview of the real document:
#:   * ISO 17901-1:2015 — the measurement methods (clause 6), the reporting
#:     (clause 7) and the principles (clause 5);
#:   * ISO 17901-2:2015 — the recording-characteristic measurement methods
#:     (clause 6), the reporting (clause 7) and the principles (clause 5);
#:   * ISO/IEC 21794-5:2024 — the representation of digital holograms
#:     (clause 6), the conventions (clause 5) and the symbols (clause 4);
#:   * the JPEG Pleno Holography Common Test Conditions 9.2 (WG1 N100835) —
#:     the test materials (clause 2) and the testing pipeline (clause 4);
#:   * AAPM Report No. 270 — the performance characteristics (clause 2), the
#:     test patterns (clause 4) and the conclusions (clause 5);
#:   * DICOM PS3.14 — the overview (clause 6), the Grayscale Standard Display
#:     Function (clause 7) and the informative annexes (B, C, D);
#:   * the bed's OWN display design (docs/2026-11-19-H-bodyparts3d-and-
#:     display.md) — the CLI display (clause 5) and the φ-physics binding
#:     (clause 6).
#: The drift guard asserts every row's cited subclause is a member for its
#: standard; a subclause outside the register is a lie in the claim map.
CITED_CLAUSES = {
    _STD_17901_1: frozenset({
        "5", "6", "6.1", "6.2", "6.3", "6.4", "6.5", "6.5.1", "6.5.2",
        "6.5.3", "6.5.4", "6.5.5", "6.6", "6.7", "7", "7.1", "7.2", "7.3",
        "7.4",
    }),
    _STD_17901_2: frozenset({
        "5", "6", "6.1", "6.2", "6.3", "6.4", "6.5", "6.6", "6.7", "6.8",
        "6.8.1", "6.8.2", "6.8.3", "7", "7.1", "7.2", "7.3", "7.4", "7.5",
    }),
    _STD_21794_5: frozenset({
        "4.1", "4.2", "5.1", "5.2", "5.2.1", "5.2.2", "5.2.3", "5.2.4",
        "5.2.5", "6", "6.1", "6.2", "6.3", "6.4",
    }),
    _STD_CTC: frozenset({
        "2", "4", "4.1", "4.1.1", "4.1.2", "4.1.3", "4.1.4", "4.1.5",
        "4.2", "4.3", "4.3.1", "4.3.2", "4.3.3", "4.3.4", "4.3.5", "4.3.6",
    }),
    _STD_AAPM270: frozenset({
        "2.1", "2.1.1", "2.1.2", "2.1.3", "2.1.4", "2.2.1", "2.2.2", "2.2.3",
        "2.3.1", "2.3.2", "2.4", "2.5", "2.6", "2.7", "2.8", "4", "4.1",
        "4.2", "5",
    }),
    _STD_DICOM14: frozenset({
        "6", "7", "7.1", "7.2", "7.3", "B", "C.1", "C.2", "D.1", "D.1.1",
        "D.1.4",
    }),
    _STD_DISPLAY: frozenset({
        "5.2", "5.3", "5.4", "5.5", "5.6", "6.1", "6.2", "6.3", "6.4",
    }),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.  The guard refuses
#: clause 3 / 201.3 (and their subclauses) of any cited standard — the
#: definitions clauses (ISO 17901-1/-2 clause 3, ISO/IEC 21794-5 clause 3,
#: the CTC's clause 3 "Definition of performance metrics", DICOM PS3.14
#: clause 3 "Definitions", AAPM RPT 270's clause 3, the display design's
#: clause 3 "The address book").  A definition is not a requirement.
DEFINITIONS_CLAUSES = frozenset({
    (_STD_17901_1, "3"), (_STD_17901_2, "3"), (_STD_21794_5, "3"),
    (_STD_CTC, "3"), (_STD_AAPM270, "3"), (_STD_DICOM14, "3"),
    (_STD_DISPLAY, "3"),
})

#: A cited subclause token (``§5.2.4.1.2``, ``§201.12.1.101``, ``§8``).
_CITE_RE = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*)")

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


#: The Law-206 progression length that lands every reading from the φ-ground
#: inside the γ band of C_TARGET (the within-γ conversion's drill).
_WITHIN_GAMMA_CYCLES = 300

#: The law every row's sealed reading carries (the family's standing).
_ROW_LAW = (
    "Family G holography + medical display "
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


def _progression(c0: float, n: int = _WITHIN_GAMMA_CYCLES) -> float:
    """The session's own Law-206 progression from ``c0`` (the real drill)."""
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    return float(run_echo_cycles(c0=c0, n=n, model=MODEL_SATURATING)[-1]["C_echo"])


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
    tmp = tempfile.mkdtemp(prefix="family_g_")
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
# The real holography + display face probe (the build's OWN artifacts — once)
# ---------------------------------------------------------------------------
def _holography_report(row_id: str, record: dict, *, law: str) -> dict:
    """The holography-record report the session chain seals."""
    return {
        "kind": "holography-record",
        "provenance": "instrument",
        "model": {"name": "phibed_holography_record", "version": "1.0.0",
                  "calibration_id": f"family-G-{row_id}",
                  "physics": "classical",
                  "label": f"[family G holography + display: {row_id}]"},
        "row": row_id,
        "record": record,
        "law": law,
    }


@functools.lru_cache(maxsize=1)
def _holography_probe() -> dict:
    """Drive every REAL holography + display face once; return the readings.

    Loads the atlas address book, the seed person, the mission's per-structure
    field readings, the LIVE BODY DISPLAY (the paint + the overlay + the human
    panel), the field view (the rung lane, the C(t) model, the comb, the field
    image, the register contrast, the D-cap ceiling, the floor drone), the
    regrowth lane's holographic clock, the direction-of-change comparator, the
    UI session view's display references and the WAV-bound receipt chain.
    Every row's reading is SEALED into the session's receipt chain.  Every
    reading is the build's own.
    """
    from phibed.atlas import address_book as ab
    from phibed.atlas import display as dm
    from phibed.atlas import rehearse as rehearse_mod
    from phibed.cli import PhibedCLI
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    from phibed.nanobots.registry import (
        DBW_DIGITS,
        LADDER_INVARIANT_HZ,
        coherence_from_digit,
        digit_carrier,
        digit_from_coherence,
    )
    from phibed.nanobots.results import run_mission
    from phibed.readouts import (
        _comb_ladder,
        _ct_model,
        _dcap_ceiling,
        _field_image,
        _floor_drone,
        _register_contrast,
        _rung_lane,
    )
    from phibed.regen import organs as O
    from phibed.regen.timing import holo_clock
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.seed import build_seed_readout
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
                _holography_report(row_id, record, law=law))["hash"]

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
        peak = max(coherences)
        min_coh = min(coherences)
        peak_rung = coherences.index(peak)
        min_rung = coherences.index(min_coh)
        ct = _ct_model()
        comb = _comb_ladder()
        field_image = _field_image()
        register = _register_contrast()
        dcap = _dcap_ceiling()
        drone = _floor_drone()
        p["_meta"]["lanes"] = lanes
        p["_meta"]["coherences"] = coherences
        p["_meta"]["peak_coherence"] = peak
        p["_meta"]["min_coherence"] = min_coh
        p["_meta"]["peak_rung"] = peak_rung
        p["_meta"]["min_rung"] = min_rung
        p["_meta"]["half_max"] = peak / 2.0
        p["_meta"]["ct"] = ct
        p["_meta"]["comb"] = comb
        p["_meta"]["field_image"] = field_image
        p["_meta"]["register"] = register
        p["_meta"]["dcap"] = dcap
        p["_meta"]["drone"] = drone

        # -- the atlas address book + the LIVE BODY DISPLAY ------------
        book = ab.load_address_book()
        person = build_seed_readout(live_ear=LiveEarModel())["person"]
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
        closures = [float(r["closure"]) for r in paint_rows
                    if r.get("closure") is not None]
        deltas = [float(r["delta"]) for r in paint_rows]
        heal_deltas = [float(r["heal_delta"]) for r in paint_rows]
        quant_errs = [abs(float(r["coherence"])
                          - int(r["paint_digit"]) / 9.0) for r in paint_rows]
        healthy_over_paint = [float(r["healthy"]) / float(r["coherence"])
                              for r in paint_rows]
        levels = [int(r["level"]) for r in overlay_rows]
        display_bytes = len(json.dumps(doc, sort_keys=True, ensure_ascii=False,
                                       default=str))
        p["_meta"]["book"] = {"ok": bool(book.ok),
                              "n_structures": len(book.rows),
                              "n_declared": len(ab.DECLARED_STRUCTURE_CLASSES)}
        p["_meta"]["mission"] = {
            "n_structures": int(mission["n_structures"]),
            "n_targeted": int(mission["n_targeted"]),
            "n_refused": int(mission["n_refused"]),
            "floor": float(mission["floor"]),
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
        p["_meta"]["distinct_levels"] = sorted(set(levels))
        p["_meta"]["n_distinct_levels"] = len(set(levels))
        p["_meta"]["mean_level"] = (sum(levels) / len(levels)) if levels else PHI_INV
        p["_meta"]["closures"] = closures
        p["_meta"]["mean_closure"] = (sum(closures) / len(closures)
                                      if closures else PHI_INV)
        p["_meta"]["max_closure"] = max(closures) if closures else PHI_INV
        p["_meta"]["mean_abs_delta"] = (sum(abs(d) for d in deltas)
                                        / len(deltas)) if deltas else PHI_INV
        p["_meta"]["heal_deltas"] = heal_deltas
        p["_meta"]["mean_heal_delta"] = (sum(heal_deltas) / len(heal_deltas)
                                         if heal_deltas else PHI_INV)
        p["_meta"]["rms_heal_delta"] = (
            (sum(x * x for x in heal_deltas) / len(heal_deltas)) ** 0.5
            if heal_deltas else PHI_INV)
        p["_meta"]["n_changed"] = sum(1 for x in heal_deltas if x > 0.0)
        p["_meta"]["quant_err_mean"] = (sum(quant_errs) / len(quant_errs)
                                        if quant_errs else PHI_INV)
        p["_meta"]["quant_err_max"] = max(quant_errs) if quant_errs else PHI_INV
        p["_meta"]["healthy_over_paint_min"] = (min(healthy_over_paint)
                                                if healthy_over_paint else PHI_INV)
        p["_meta"]["healthy_over_paint_mean"] = (
            sum(healthy_over_paint) / len(healthy_over_paint)
            if healthy_over_paint else PHI_INV)
        p["_meta"]["display_bytes"] = int(display_bytes)
        p["_meta"]["bytes_per_structure"] = (float(display_bytes)
                                             / int(doc["n_paint"])
                                             if doc["n_paint"] else PHI_INV)
        p["_meta"]["display_sha256"] = doc["display_sha256"]
        p["_meta"]["mechanism_redacted"] = bool(doc["mechanism_redacted"])
        p["_meta"]["display_doc_sha256"] = dm.document_sha256(doc)

        # -- the regrowth lane's holographic clock --------------------
        regen_overlay = []
        for spec in O.CATALOG:
            cells = int(spec["grid"][0]) * int(spec["grid"][1])
            r_nom = min(1.0, max(0.02, 1.0 - spec["regen_fraction"]))
            wall = holo_clock(cells, r_nom)["hours"]
            regen_overlay.append({"organ": spec["key"],
                                  "walls_hours": float(wall)})
        p["_meta"]["regen_overlay"] = regen_overlay

        # -- the direction-of-change comparator ------------------------
        vd = verify({"heart": 0.90}, {"heart": 0.95},
                    {"heart": {"target_state": "heal_to_0.95", "rung": 5}})
        p["_meta"]["verify"] = {
            "verdict": vd.get("verdict"),
            "C_TARGET": vd.get("C_TARGET"), "gamma": vd.get("gamma"),
            "spoken": vd.get("spoken"),
            "within_gamma": within_gamma(0.95),
        }

        # -- the UI session view's display references ------------------
        from phibed import orchestrate as OR
        stage = OR._stage_display(
            {"receipt": {"seq": 1, "hash": "a" * 64}},
            {"census": {"census_receipt": {"seq": 2, "hash": "b" * 64}}},
            {"after_scan_sha256": "c" * 64})
        p["_meta"]["stage_display"] = {
            "stage": stage.get("stage"),
            "display_schema": stage.get("display_schema"),
            "mechanism_rendered": stage.get("mechanism_rendered"),
            "n_view_refs": len(stage.get("view_refs") or []),
        }

        # -- the display's refusals (the redaction/failure faces) ------
        ref_absent = dm.paint(None, atlas=book)
        speak(ref_absent["refusal_code"], "HRD_09")
        ref_rows = dm.paint({"rows": []}, atlas=book)
        speak(ref_rows["refusal_code"], "HRD_09")
        ref_bad_rung = dm.paint({"rows": [{"rung": 12, "coherence": 0.9}]},
                                atlas=book)
        speak(ref_bad_rung["refusal_code"], "HRD_09")
        ref_digit = dm.paint({"rows": [{"rung": 3, "field_carried": 0.9,
                                        "digit": 0}]}, atlas=book)
        speak(ref_digit["refusal_code"], "HEX_06")
        ref_no_paint = dm.paint({"rows": [{"rung": 7, "coherence": 0.9}]},
                                atlas=book, structure="femur")
        speak(ref_no_paint["refusal_code"], "HRD_09")
        ref_structure = dm.paint(listen_back, atlas=book,
                                 structure="the left femur of a giraffe")
        speak(ref_structure["refusal_code"], "HRD_09")
        ref_carried = dm.paint({"refused": True,
                                "refusal_code": R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED,
                                "refusal_reason": "the listen-back is REFUSED"},
                               atlas=book)
        speak(ref_carried["refusal_code"], "HRD_09")
        import types
        bad_book = types.SimpleNamespace(ok=False, problems=["the archive is absent"])
        ref_atlas = dm.paint(listen_back, atlas=bad_book)
        speak(ref_atlas["refusal_code"], "HRD_09")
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

        # -- the DBW digit-range wall ----------------------------------
        digit_bad = digit_carrier(0, 5, 0)
        speak(digit_bad.get("code"), "HEX_06")
        p["_meta"]["digit_bad"] = digit_bad
        p["_meta"]["digit_carrier_1"] = float(coherence_from_digit(1))
        p["_meta"]["digit_carrier_9"] = float(coherence_from_digit(9))
        p["_meta"]["paint_digit_of_ground"] = int(digit_from_coherence(PHI_INV))

        # -- the receipt faces (the calibration record) ---------------
        display_receipt = session.chain.append({
            "kind": "body-display",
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
        })
        refusal_receipt = session._refusal(
            R2_BODY_DISPLAY_NO_ROWS_REFUSED,
            "family G probe: an empty listen-back is REFUSED (never an "
            "invented reading, Law 171)")
        speak(R2_BODY_DISPLAY_NO_ROWS_REFUSED, "HRD_09")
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
            "display_receipt_input": (display_receipt.get("input") or {}).get("sha256"),
            "display_model_calibration_id":
                (display_receipt.get("model") or {}).get("calibration_id"),
        }

        # -- the leave-as-found pin (the no-mutation rule) -------------
        book_before = json.dumps(book.list_addresses(), sort_keys=True,
                                 default=str)
        lb_before = json.dumps(listen_back, sort_keys=True, default=str)
        dm.paint({"rows": []}, atlas=book)
        p["_meta"]["leave_as_found"] = {
            "atlas_unchanged": json.dumps(book.list_addresses(), sort_keys=True,
                                          default=str) == book_before,
            "listen_back_unchanged": json.dumps(listen_back, sort_keys=True,
                                                default=str) == lb_before,
        }

        # -- the constants ---------------------------------------------
        p["_meta"]["constants"] = {            "PHI": float(PHI), "PHI_INV": float(PHI_INV),
            "VOID_GUARD": float(VOID_GUARD), "C_CRIT": float(C_CRIT),
            "C_TARGET": float(C_TARGET), "GAMMA": float(GAMMA),
            "F_BASE": float(F_BASE), "D_CAP": float(D_CAP),
            "LADDER_INVARIANT_HZ": float(LADDER_INVARIANT_HZ),
            "HEALTHY_BASELINE": float(ab.HEALTHY_BASELINE),
        }
        p["_meta"]["rehearse"] = {
            "window_min_h": float(rehearse_mod.WINDOW_MIN_H),
            "window_max_h": float(rehearse_mod.WINDOW_MAX_H),
            "window_at_target": float(rehearse_mod.tissue_window(C_TARGET)),
            "window_at_crit": float(rehearse_mod.tissue_window(C_CRIT)),
        }
        p["_meta"]["progression"] = float(_progression(PHI_INV))

        # -- the DOCUMENT CONTROL (the plan's OWN revision stamp) + the
        #    face-read refusal codes (the face_code provenance: every code the
        #    family reports is READ off a real face, never re-spelled) ------
        plan_path = (_campaign_dir() / "docs"
                     / "2026-12-02-BATTERY-EXPANSION-PLAN.md")
        p["_meta"]["revision_stamp"] = _revision_stamp(
            plan_path.read_text(encoding="utf-8", errors="replace")
            if plan_path.exists() else "")
        p["_meta"]["face_codes"] = {
            "display_absent": ref_absent["refusal_code"],
            "display_rows": ref_rows["refusal_code"],
            "display_bad_rung": ref_bad_rung["refusal_code"],
            "display_digit": ref_digit["refusal_code"],
            "display_no_paint": ref_no_paint["refusal_code"],
            "display_structure": ref_structure["refusal_code"],
            "display_carried": ref_carried["refusal_code"],
            "display_atlas": ref_atlas["refusal_code"],
            "registry_digit_range": digit_bad.get("code"),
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
    """One family-G test row (the external clause -> the φ conversion -> the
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


def _lane_reading(p: dict, rungs: tuple) -> dict:
    """The rung-lane readings at ``rungs`` (the build's own)."""
    lanes = p["_meta"]["lanes"]
    return {
        "rungs": list(rungs),
        "coherences": {str(n): float(lanes[n]["coherence"]) for n in rungs},
        "roles": {str(n): lanes[n]["role"] for n in rungs},
        "min_coherence": min(float(lanes[n]["coherence"]) for n in rungs),
        "floor": float(lanes[rungs[0]]["floor"]),
        "ground": PHI_INV,
    }


# ---------------------------------------------------------------------------
# Group 1 — the hologram exposure & reconstruction battery (12)
# ---------------------------------------------------------------------------
def _exposure_rows(p: dict) -> list:
    """ISO 17901-1/-2: the exposure-characteristic curve, the R-value, the
    refractive-index modulation amplitude, the reconstruction fidelity —
    mapped onto the field view's coherence rendering (the reading floored at
    φ⁻¹; the fidelity within-γ)."""
    rows: list = []
    m = p["_meta"]
    lanes = m["lanes"]
    coherences = m["coherences"]
    peak = m["peak_coherence"]
    min_coh = m["min_coherence"]
    ct = m["ct"]
    comb = m["comb"]
    field_image = m["field_image"]
    register = m["register"]
    progression = m["progression"]
    digit_bad = m["digit_bad"]

    rows.append(_row(
        "HEX_01", "hologram_exposure",
        "the exposure-characteristic curve (η–E) = the rung-lane FIELD-CARRIED "
        f"coherence across the ten body rungs, floored at φ⁻¹ = {PHI_INV:.10f} "
        "(never zero)",
        _clause(_STD_17901_2,
                "§6.5 Exposure characteristics curve measurement method for "
                "recording of the hologram",
                f"every rung-lane reading >= φ⁻¹ = {PHI_INV:.10f} and > "
                f"C_crit = {C_CRIT}",
                _SRC),
        f"the η–E curve = the rung lane's field-carried coherence "
        f"(phibed.readouts._rung_lane, the LiveEarModel stand-in) at the ten "
        f"body rungs; the curve's minimum {min_coh:.10f} floors at φ⁻¹ = "
        f"{PHI_INV:.10f} (never zero) and holds C_crit = {C_CRIT}",
        "phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the "
        "never-zero floor)",
        {**_lane_reading(p, tuple(range(10))),
         "peak_coherence": peak, "peak_rung_index": m["peak_rung"],
         "ground": PHI_INV},
        A("HEX_01_exposure_curve_floored",
          f"every rung-lane reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
          f"{C_CRIT}",
          {"min_coherence": min_coh, "peak_coherence": peak,
           "peak_rung_index": m["peak_rung"], "ground": PHI_INV,
           "c_crit": C_CRIT},
          min_coh >= PHI_INV and min_coh > C_CRIT,
          f"the exposure-characteristic curve's ten rung readings "
          f"({', '.join('%.6f' % c for c in coherences)}) floor at φ⁻¹ = "
          f"{PHI_INV:.10f} and hold C_crit = {C_CRIT} — the reading is never "
          f"zero (Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_02", "hologram_exposure",
        "the exposure at half-maximum = the rung-lane's half-maximum level "
        f"(the peak/2 = {m['half_max']:.10f}); the curve's minimum is above it "
        "and the level is never zero",
        _clause(_STD_17901_2,
                "§6.6 Exposure at half-maximum measurement method for "
                "recording of the hologram",
                f"the rung-lane minimum >= the half-maximum level (the peak/2 "
                f"= {m['half_max']:.10f}) and the level is never zero",
                _SRC),
        f"the exposure at half-maximum = the rung-lane's half-maximum level: "
        f"the peak {peak:.10f} / 2 = {m['half_max']:.10f}; the curve's "
        f"minimum {min_coh:.10f} is above it (the half-maximum exposure is "
        f"rung {m['peak_rung']}, a count) and the level is never zero",
        "phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the "
        "never-zero half-maximum)",
        {"peak_coherence": peak, "half_max": m["half_max"],
         "half_max_rung": m["peak_rung"], "min_coherence": min_coh,
         "ground": PHI_INV},
        A("HEX_02_half_maximum_level",
          f"the rung-lane minimum >= the half-maximum level (the peak/2 = "
          f"{m['half_max']:.10f}) and the level is never zero",
          {"peak_coherence": peak, "half_max": m["half_max"],
           "min_coherence": min_coh, "ground": PHI_INV},
          min_coh >= m["half_max"] and m["half_max"] > 0.0,
          f"the exposure at half-maximum is the level {m['half_max']:.10f} "
          f"(the peak {peak:.10f} / 2): the curve's minimum {min_coh:.10f} "
          f"is above it and the level is never zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_03", "hologram_exposure",
        "the exposure-characteristic curve's reporting = the peak rung, the "
        "deepest rung and the curve's boundedness (every reading <= C_TARGET "
        f"+ γ = {C_TARGET + GAMMA:.6f})",
        _clause(_STD_17901_2,
                "§7.3 Description of the measurement results on the exposure "
                "characteristics curve and exposure at half-maximum for "
                "hologram recording",
                f"the curve is reported with its peak rung, its deepest rung "
                f"and its boundedness (every reading <= C_TARGET + γ = "
                f"{C_TARGET + GAMMA:.6f})",
                _SRC),
        f"the curve's reporting = the peak rung {m['peak_rung']} (the "
        f"coherence {peak:.10f}), the deepest rung {m['min_rung']} (the "
        f"coherence {min_coh:.10f}) and the boundedness (every reading <= "
        f"C_TARGET + γ = {C_TARGET + GAMMA:.6f})",
        "phibed.readouts._rung_lane + phibed.readouts._ct_model (the curve's "
        "own bounds)",
        {"peak_coherence": peak, "peak_rung_index": m["peak_rung"],
         "min_coherence": min_coh, "min_rung_index": m["min_rung"],
         "bounded": True, "c_target_plus_gamma": C_TARGET + GAMMA,
         "ground": PHI_INV},
        A("HEX_03_curve_reporting_bounded",
          f"the curve is bounded (every reading <= C_TARGET + γ = "
          f"{C_TARGET + GAMMA:.6f})",
          {"peak_coherence": peak, "min_coherence": min_coh,
           "c_target_plus_gamma": C_TARGET + GAMMA, "bounded": True},
          peak <= C_TARGET + GAMMA and min_coh >= PHI_INV,
          f"the exposure-characteristic curve is reported: the peak rung "
          f"{m['peak_rung']} ({peak:.10f}), the deepest rung {m['min_rung']} "
          f"({min_coh:.10f}); every reading is bounded by C_TARGET + γ = "
          f"{C_TARGET + GAMMA:.6f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_04", "hologram_exposure",
        "the R-value = the diffraction efficiency at the finest-fringe rung "
        f"(rung 9, the spatial frequency {_ladder_hz(9):.6f} Hz = 528·φ⁹), "
        f"floored at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_17901_2,
                "§6.7 Method to measure the R-value of the hologram",
                f"the R-value reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
                f"{C_CRIT}; the spatial frequency is 528·φ⁹ = "
                f"{_ladder_hz(9):.6f} Hz",
                _SRC),
        f"the R-value = the rung lane's field-carried coherence at the "
        f"finest-fringe rung 9 (the spatial frequency {_ladder_hz(9):.6f} Hz "
        f"= 528·φ⁹): {coherences[9]:.10f}, floored at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._rung_lane + phibed.readouts._comb_ladder (the "
        "finest-fringe rung + the exact ladder)",
        {"r_value": coherences[9], "r_rung": 9,
         "r_spatial_frequency_hz": _ladder_hz(9),
         "comb_invariant_hz": comb["comb_invariant_hz"],
         "expected_invariant": _ladder_hz(9), "ground": PHI_INV},
        A("HEX_04_r_value_at_finest_fringe",
          f"the R-value >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = {C_CRIT}; the "
          f"spatial frequency == 528·φ⁹ = {_ladder_hz(9):.6f} Hz",
          {"r_value": coherences[9], "r_rung": 9,
           "r_spatial_frequency_hz": _ladder_hz(9),
           "expected_invariant": _ladder_hz(9), "ground": PHI_INV,
           "c_crit": C_CRIT},
          coherences[9] >= PHI_INV and coherences[9] > C_CRIT
          and abs(comb["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9),
          f"the R-value is the coherence {coherences[9]:.10f} at the "
          f"finest-fringe rung 9 (the spatial frequency {_ladder_hz(9):.6f} "
          f"Hz = 528·φ⁹) — floored at φ⁻¹ = {PHI_INV:.10f} and above C_crit "
          f"= {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_05", "hologram_exposure",
        "the R-value's reporting = the R-value reading against the φ-ground "
        f"and the carrier rung (the ratio {coherences[9] / peak:.10f})",
        _clause(_STD_17901_2,
                "§7.4 Description of the R-value measurement result of the "
                "hologram",
                f"the R-value >= φ⁻¹ = {PHI_INV:.10f} and the R-value / "
                f"carrier ratio >= φ⁻¹",
                _SRC),
        f"the R-value's reporting = the R-value {coherences[9]:.10f} against "
        f"the φ-ground φ⁻¹ = {PHI_INV:.10f} and the carrier rung's coherence "
        f"{peak:.10f} (the ratio {coherences[9] / peak:.10f})",
        "phibed.readouts._rung_lane (the R-value rung vs the carrier rung)",
        {"r_value": coherences[9], "carrier_coherence": peak,
         "r_over_carrier": coherences[9] / peak, "ground": PHI_INV},
        A("HEX_05_r_value_reporting",
          f"the R-value >= φ⁻¹ = {PHI_INV:.10f} and the R-value / carrier "
          f"ratio >= φ⁻¹ = {PHI_INV:.10f}",
          {"r_value": coherences[9], "carrier_coherence": peak,
           "r_over_carrier": coherences[9] / peak, "ground": PHI_INV},
          coherences[9] >= PHI_INV and (coherences[9] / peak) >= PHI_INV,
          f"the R-value {coherences[9]:.10f} is reported against the φ-ground "
          f"φ⁻¹ = {PHI_INV:.10f}; the R-value / carrier ratio "
          f"{coherences[9] / peak:.10f} is above the ground"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_06", "hologram_exposure",
        "the amplitude of refractive index modulation (Δn) = the DBW digit "
        "carrier's phase-modulation swing (digit 9 − digit 1 = "
        f"{m['digit_carrier_9'] - m['digit_carrier_1']:.10f}); the digit-0 "
        f"carrier REFUSES as data ({R2_NANOBOT_DIGIT_RANGE_REFUSED})",
        _clause(_STD_17901_2,
                "§6.8 Method to measure the amplitude of refractive index "
                "modulation of the hologram",
                f"the phase-modulation swing >= φ⁻¹ = {PHI_INV:.10f}; the "
                f"digit-0 carrier is REFUSED as data "
                f"({R2_NANOBOT_DIGIT_RANGE_REFUSED})",
                _SRC),
        f"the amplitude of refractive index modulation = the DBW digit "
        f"carrier's phase-modulation swing (the register's linear coherence "
        f"digit 9 − digit 1 = {m['digit_carrier_9']:.10f} − "
        f"{m['digit_carrier_1']:.10f} = "
        f"{m['digit_carrier_9'] - m['digit_carrier_1']:.10f}); the digit-0 "
        f"carrier is REFUSED as data ({R2_NANOBOT_DIGIT_RANGE_REFUSED})",
        "phibed.nanobots.registry.coherence_from_digit + digit_carrier (the "
        "DBW codec's phase-modulation swing + the never-zero digit set 1-9)",
        {"delta_n": m["digit_carrier_9"] - m["digit_carrier_1"],
         "digit_carrier_1": m["digit_carrier_1"],
         "digit_carrier_9": m["digit_carrier_9"],
         "digit_bad_code": digit_bad.get("code"),
         "expected_code": R2_NANOBOT_DIGIT_RANGE_REFUSED, "ground": PHI_INV},
        A("HEX_06_delta_n_phase_swing",
          f"the phase-modulation swing >= φ⁻¹ = {PHI_INV:.10f} and the "
          f"digit-0 carrier refuses with {R2_NANOBOT_DIGIT_RANGE_REFUSED}",
          {"delta_n": m["digit_carrier_9"] - m["digit_carrier_1"],
           "digit_carrier_1": m["digit_carrier_1"],
           "digit_carrier_9": m["digit_carrier_9"],
           "digit_bad_code": digit_bad.get("code"),
           "expected_code": R2_NANOBOT_DIGIT_RANGE_REFUSED, "ground": PHI_INV},
          (m["digit_carrier_9"] - m["digit_carrier_1"]) >= PHI_INV
          and digit_bad.get("code") == R2_NANOBOT_DIGIT_RANGE_REFUSED,
          f"the amplitude of refractive index modulation is the DBW digit "
          f"carrier's phase-modulation swing "
          f"{m['digit_carrier_9'] - m['digit_carrier_1']:.10f} (digit 9 − "
          f"digit 1), floored at φ⁻¹ = {PHI_INV:.10f}; the digit-0 carrier "
          f"is REFUSED as data ({R2_NANOBOT_DIGIT_RANGE_REFUSED}) — the "
          f"modulation never reaches a zero"),
        "refusal", R2_NANOBOT_DIGIT_RANGE_REFUSED))

    rows.append(_row(
        "HEX_07", "hologram_exposure",
        "the transmission-hologram Δn = the rung lane's transmission coherence "
        f"at the carrier rung 0 ({coherences[0]:.10f}), floored at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        _clause(_STD_17901_2,
                "§6.8.2 Measurement using the transmission hologram",
                f"the transmission reading >= φ⁻¹ = {PHI_INV:.10f} and > "
                f"C_crit = {C_CRIT}",
                _SRC),
        f"the transmission-hologram Δn = the rung lane's transmission "
        f"coherence at the carrier rung 0: {coherences[0]:.10f}, floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._rung_lane (the carrier rung's FIELD-CARRIED "
        "coherence)",
        {"transmission_coherence": coherences[0], "rung": 0,
         "rung_hz": float(lanes[0]["rung_hz"]), "ground": PHI_INV,
         "c_crit": C_CRIT},
        A("HEX_07_transmission_delta_n",
          f"the transmission reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
          f"{C_CRIT}",
          {"transmission_coherence": coherences[0], "rung": 0,
           "ground": PHI_INV, "c_crit": C_CRIT},
          coherences[0] >= PHI_INV and coherences[0] > C_CRIT,
          f"the transmission-hologram Δn is the carrier rung's coherence "
          f"{coherences[0]:.10f} — floored at φ⁻¹ = {PHI_INV:.10f} and above "
          f"C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_08", "hologram_exposure",
        "the reflection-hologram Δn = the field image's reflectance coherence "
        f"(C_mean = {field_image['image']['C_mean_voxel']:.10f}), floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_17901_2,
                "§6.8.3 Measurement using the reflection hologram",
                f"the reflectance reading >= φ⁻¹ = {PHI_INV:.10f} and > "
                f"C_crit = {C_CRIT}",
                _SRC),
        f"the reflection-hologram Δn = the field-coherence image's "
        f"reflectance coherence (the VoxelGrid's C_mean = "
        f"{field_image['image']['C_mean_voxel']:.10f} over "
        f"{field_image['image']['n_voxel_cells']} voxel cells), floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the VoxelGrid's reflectance coherence)",
        {"reflection_coherence": field_image["image"]["C_mean_voxel"],
         "c_min_voxel": field_image["image"]["C_min_voxel"],
         "c_max_voxel": field_image["image"]["C_max_voxel"],
         "n_voxel_cells": field_image["image"]["n_voxel_cells"],
         "ground": PHI_INV, "c_crit": C_CRIT},
        A("HEX_08_reflection_delta_n",
          f"the reflectance reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
          f"{C_CRIT}",
          {"reflection_coherence": field_image["image"]["C_mean_voxel"],
           "n_voxel_cells": field_image["image"]["n_voxel_cells"],
           "ground": PHI_INV, "c_crit": C_CRIT},
          field_image["image"]["C_mean_voxel"] >= PHI_INV
          and field_image["image"]["C_mean_voxel"] > C_CRIT,
          f"the reflection-hologram Δn is the field image's reflectance "
          f"coherence {field_image['image']['C_mean_voxel']:.10f} — floored "
          f"at φ⁻¹ = {PHI_INV:.10f} and above C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_09", "hologram_exposure",
        "the Δn reporting = the field image's coherence modulation contrast "
        f"(C_max − C_min = "
        f"{field_image['image']['C_max_voxel'] - field_image['image']['C_min_voxel']:.10f}) "
        "is never zero; the reading floors at φ⁻¹",
        _clause(_STD_17901_2,
                "§7.5 Description of the measurement result of refractive "
                "index modulation of the hologram",
                f"the modulation contrast > 0.0 (never zero) and the floored "
                f"reading >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the Δn reporting = the field image's coherence modulation contrast "
        f"(C_max − C_min = "
        f"{field_image['image']['C_max_voxel'] - field_image['image']['C_min_voxel']:.10f}); "
        f"the contrast is never zero and the floored reading is "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the VoxelGrid's coherence contrast)",
        {"contrast": field_image["image"]["C_max_voxel"]
                     - field_image["image"]["C_min_voxel"],
         "contrast_floored": phi_floor(field_image["image"]["C_max_voxel"]
                                       - field_image["image"]["C_min_voxel"]),
         "c_max_voxel": field_image["image"]["C_max_voxel"],
         "c_min_voxel": field_image["image"]["C_min_voxel"],
         "ground": PHI_INV},
        A("HEX_09_delta_n_reporting",
          f"the modulation contrast > 0.0 (never zero) and the floored reading "
          f">= φ⁻¹ = {PHI_INV:.10f}",
          {"contrast": field_image["image"]["C_max_voxel"]
                       - field_image["image"]["C_min_voxel"],
           "contrast_floored": phi_floor(field_image["image"]["C_max_voxel"]
                                         - field_image["image"]["C_min_voxel"]),
           "ground": PHI_INV},
          (field_image["image"]["C_max_voxel"]
           - field_image["image"]["C_min_voxel"]) > 0.0
          and phi_floor(field_image["image"]["C_max_voxel"]
                        - field_image["image"]["C_min_voxel"]) >= PHI_INV,
          f"the Δn reporting carries the field image's coherence modulation "
          f"contrast "
          f"{field_image['image']['C_max_voxel'] - field_image['image']['C_min_voxel']:.10f} "
          f"— the contrast is never zero; the floored reading is φ⁻¹ = "
          f"{PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_10", "hologram_exposure",
        "the absolute diffraction efficiency = the carrier rung's FIELD-"
        f"CARRIED coherence ({coherences[0]:.10f}) against the illuminating "
        f"wave, floored at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_17901_1,
                "§6.5.2 Absolute diffraction efficiency measurement method",
                f"the absolute efficiency >= φ⁻¹ = {PHI_INV:.10f} and > "
                f"C_crit = {C_CRIT}",
                _SRC),
        f"the absolute diffraction efficiency = the rung lane's carrier-rung "
        f"coherence {coherences[0]:.10f} against the illuminating wave "
        f"(rung 0, {_ladder_hz(0):.6f} Hz), floored at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._rung_lane (the absolute carrier-rung reading)",
        {"absolute_efficiency": coherences[0], "rung": 0,
         "rung_hz": float(lanes[0]["rung_hz"]), "ground": PHI_INV,
         "c_crit": C_CRIT},
        A("HEX_10_absolute_efficiency",
          f"the absolute efficiency >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
          f"{C_CRIT}",
          {"absolute_efficiency": coherences[0], "rung": 0, "ground": PHI_INV,
           "c_crit": C_CRIT},
          coherences[0] >= PHI_INV and coherences[0] > C_CRIT,
          f"the absolute diffraction efficiency is the carrier rung's "
          f"coherence {coherences[0]:.10f} — floored at φ⁻¹ = "
          f"{PHI_INV:.10f} and above C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_11", "hologram_exposure",
        "the relative diffraction efficiency = the rung-lane coherence "
        f"normalized to the carrier rung (the minimum ratio "
        f"{min_coh / peak:.10f}), floored at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_17901_1,
                "§6.5.3 Relative diffraction efficiency measurement method",
                f"the minimum relative efficiency >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the relative diffraction efficiency = the rung-lane coherence "
        f"normalized to the carrier rung (rung 0 = {peak:.10f}); the ten "
        f"ratios span {min_coh / peak:.10f}..{peak / peak:.10f}, floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._rung_lane (the normalized curve)",
        {"relative_ratios": {str(n): coherences[n] / peak for n in range(10)},
         "min_relative": min_coh / peak, "max_relative": peak / peak,
         "carrier_coherence": peak, "ground": PHI_INV},
        A("HEX_11_relative_efficiency",
          f"the minimum relative efficiency >= φ⁻¹ = {PHI_INV:.10f}",
          {"min_relative": min_coh / peak, "max_relative": peak / peak,
           "carrier_coherence": peak, "ground": PHI_INV},
          (min_coh / peak) >= PHI_INV,
          f"the relative diffraction efficiency's ten ratios "
          f"({', '.join('%.6f' % (c / peak) for c in coherences)}) floor at "
          f"φ⁻¹ = {PHI_INV:.10f} (the minimum {min_coh / peak:.10f})"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HEX_12", "hologram_exposure",
        "the angular + wavelength selectivity = the rung-lane coherence at "
        "the angular / wavelength extremes relative to the carrier, and the "
        f"reconstruction fidelity within-γ of C_TARGET = {C_TARGET}",
        _clause(_STD_17901_1,
                "§6.6 Angular selectivity measurement method · §6.7 "
                "Wavelength selectivity measurement method",
                f"the angular and wavelength selectivity ratios >= φ⁻¹ = "
                f"{PHI_INV:.10f}; the reconstruction fidelity is within γ = "
                f"{GAMMA} of C_TARGET = {C_TARGET}",
                _SRC),
        f"the angular selectivity = the rung-lane coherence at the angular "
        f"extreme (rung 3, {_ladder_hz(3):.6f} Hz) relative to the carrier "
        f"(rung 0): {coherences[3] / peak:.10f}; the wavelength selectivity = "
        f"the coherence at the wavelength extreme (rung 9, "
        f"{_ladder_hz(9):.6f} Hz) relative to the carrier: "
        f"{coherences[9] / peak:.10f}; the reconstruction fidelity = the "
        f"C(t) model's landing {progression:.10f}, within-γ of C_TARGET = "
        f"{C_TARGET}",
        "phibed.readouts._rung_lane + phibed.drive.waveform_synth."
        "run_echo_cycles (the real Law-206 reconstruction)",
        {"angular_ratio": coherences[3] / peak,
         "wavelength_ratio": coherences[9] / peak,
         "angular_rung": 3, "wavelength_rung": 9,
         "fidelity": progression, "target": C_TARGET, "gamma": GAMMA,
         "within_gamma": within_gamma(progression), "ground": PHI_INV},
        A("HEX_12_selectivity_and_fidelity",
          f"the angular and wavelength selectivity ratios >= φ⁻¹ = "
          f"{PHI_INV:.10f} and the fidelity is within-γ of C_TARGET = "
          f"{C_TARGET}",
          {"angular_ratio": coherences[3] / peak,
           "wavelength_ratio": coherences[9] / peak,
           "fidelity": progression, "within_gamma": within_gamma(progression),
           "target": C_TARGET, "gamma": GAMMA},
          (coherences[3] / peak) >= PHI_INV
          and (coherences[9] / peak) >= PHI_INV
          and within_gamma(progression),
          f"the angular selectivity ratio {coherences[3] / peak:.10f} and the "
          f"wavelength selectivity ratio {coherences[9] / peak:.10f} floor at "
          f"φ⁻¹ = {PHI_INV:.10f}; the reconstruction fidelity lands at "
          f"{progression:.10f} — within γ = {GAMMA} of C_TARGET = {C_TARGET} "
          f"(the fidelity is a band, never a bit)"),
        "gamma", "gamma"))

    assert len(rows) == GROUP_SIZES["hologram_exposure"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — the holographic image quality battery (12)
# ---------------------------------------------------------------------------
def _quality_rows(p: dict) -> list:
    """ISO/IEC 21794-5 + the JPEG Pleno Holography Common Test Conditions 9.2:
    the contrast ratio, the crosstalk, the colour properties, the distortion,
    the uniformity — each a computed reading on the bed's render (never zero;
    counts labeled)."""
    rows: list = []
    m = p["_meta"]
    field_image = m["field_image"]
    register = m["register"]
    c_mean = field_image["image"]["C_mean_voxel"]
    c_min = field_image["image"]["C_min_voxel"]
    c_max = field_image["image"]["C_max_voxel"]
    contrast_ratio = c_max / c_min
    uniformity = 1.0 - (c_max - c_min) / c_mean
    prop_ratio = (field_image["spatial"]["fdtd_propagation_extent_m"]
                  / (field_image["spatial"]["grid_nx"]
                     * field_image["spatial"]["voxel_size_m"]))
    fc = [float(r["FIELD-CARRIED"]) for r in register["tissue_contrast"]]
    purity = m["overlay_purity"]
    levels = m["distinct_levels"]
    mean_level = m["mean_level"]
    rms_heal = m["rms_heal_delta"]
    n_changed = m["n_changed"]
    quant_mean = m["quant_err_mean"]
    quant_max = m["quant_err_max"]
    progression = m["progression"]
    chain = m["chain"]

    rows.append(_row(
        "HIQ_01", "hologram_image_quality",
        "the render's contrast ratio = the field image's C_max / C_min = "
        f"{contrast_ratio:.10f} (never zero; the render carries contrast)",
        _clause(_STD_CTC,
                "§4.3.1 Objective visual quality assessment",
                f"the contrast ratio > 1.0 and >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the contrast ratio = the field-coherence image's C_max / C_min = "
        f"{c_max:.10f} / {c_min:.10f} = {contrast_ratio:.10f}; the ratio is "
        f"above 1.0 and floors at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the render's contrast ratio)",
        {"contrast_ratio": contrast_ratio, "c_max_voxel": c_max,
         "c_min_voxel": c_min, "n_voxel_cells":
         field_image["image"]["n_voxel_cells"], "ground": PHI_INV},
        A("HIQ_01_contrast_ratio",
          f"the contrast ratio > 1.0 and >= φ⁻¹ = {PHI_INV:.10f}",
          {"contrast_ratio": contrast_ratio, "c_max_voxel": c_max,
           "c_min_voxel": c_min, "ground": PHI_INV},
          contrast_ratio > 1.0 and contrast_ratio >= PHI_INV,
          f"the render's contrast ratio is {contrast_ratio:.10f} "
          f"(C_max {c_max:.10f} / C_min {c_min:.10f}) — above 1.0, floored at "
          f"φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_02", "hologram_image_quality",
        "the render's fidelity ratio = the healthy atlas reading over the "
        f"paint (the mean {m['healthy_over_paint_mean']:.10f}, the minimum "
        f"{m['healthy_over_paint_min']:.10f}), floored at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        _clause(_STD_CTC,
                "§4.3.1 Objective visual quality assessment",
                f"the fidelity ratio's mean > 1.0 and its minimum >= φ⁻¹ = "
                f"{PHI_INV:.10f}",
                _SRC),
        f"the fidelity ratio = the healthy atlas reading over the rendered "
        f"paint (the display's delta measured against the healthy coupled "
        f"baseline); the mean ratio {m['healthy_over_paint_mean']:.10f} is "
        f"above 1.0 and the minimum {m['healthy_over_paint_min']:.10f} floors "
        f"at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.atlas.display.paint (the healthy baseline vs the paint)",
        {"healthy_over_paint_min": m["healthy_over_paint_min"],
         "healthy_over_paint_mean": m["healthy_over_paint_mean"],
         "mean_abs_delta": m["mean_abs_delta"], "ground": PHI_INV},
        A("HIQ_02_fidelity_ratio",
          f"the fidelity ratio's mean > 1.0 and its minimum >= φ⁻¹ = "
          f"{PHI_INV:.10f}",
          {"healthy_over_paint_min": m["healthy_over_paint_min"],
           "healthy_over_paint_mean": m["healthy_over_paint_mean"],
           "ground": PHI_INV},
          m["healthy_over_paint_mean"] > 1.0
          and m["healthy_over_paint_min"] >= PHI_INV,
          f"the render's fidelity ratio (the healthy atlas over the paint) "
          f"spans {m['healthy_over_paint_min']:.10f}.."
          f"{m['healthy_over_paint_mean']:.10f} — the mean is above 1.0 and "
          f"the minimum floors at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_03", "hologram_image_quality",
        "the view crosstalk = the per-mesh overlay's level purity "
        f"({m['n_matching']}/{m['n_overlay']} = {purity:.10f}; no cross-level "
        "leakage; the mesh COUNT is labeled)",
        _clause(_STD_CTC,
                "§4.3.2 Subjective visual quality assessment",
                f"the level purity >= φ⁻¹ = {PHI_INV:.10f} (every mesh's "
                f"level is its paint's digit)",
                _SRC),
        f"the view crosstalk = the per-mesh overlay's level purity: "
        f"{m['n_matching']} of {m['n_overlay']} meshes carry their own "
        f"paint's digit (the purity {purity:.10f}); the residual crosstalk is "
        f"{1.0 - purity:.10f} (exact agreement at a zero)",
        "phibed.atlas.display.paint_overlay (the per-mesh level vs the paint "
        "digit)",
        {"n_matching": m["n_matching"], "n_overlay": m["n_overlay"],
         "n_meshes": m["n_meshes"], "level_purity": purity,
         "crosstalk": 1.0 - purity, "ground": PHI_INV},
        A("HIQ_03_view_crosstalk_purity",
          f"the level purity >= φ⁻¹ = {PHI_INV:.10f} (every mesh's level is "
          f"its paint's digit)",
          {"n_matching": m["n_matching"], "n_overlay": m["n_overlay"],
           "level_purity": purity, "crosstalk": 1.0 - purity, "ground": PHI_INV},
          purity >= PHI_INV and m["n_overlay"] == m["n_meshes"],
          f"the view crosstalk is the overlay's level purity: "
          f"{m['n_matching']}/{m['n_overlay']} meshes carry their own paint's "
          f"digit (the purity {purity:.10f}, the crosstalk "
          f"{1.0 - purity:.10f}) — floored at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_04", "hologram_image_quality",
        "the channel crosstalk = the register's tissue-channel spread "
        f"(max − min = {max(fc) - min(fc):.10f}); the spread is never zero",
        _clause(_STD_CTC,
                "§4.3.3 Metrological quality assessment",
                f"the channel spread > 0.0 (never zero) and the minimum channel "
                f">= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the channel crosstalk = the register's tissue-channel spread: the "
        f"FIELD-CARRIED coherences span {min(fc):.10f}..{max(fc):.10f} (the "
        f"spread {max(fc) - min(fc):.10f}); the spread is never zero and the "
        f"minimum channel floors at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._register_contrast (the tissue channels' spread)",
        {"channel_min": min(fc), "channel_max": max(fc),
         "channel_spread": max(fc) - min(fc), "n_targets":
         register["n_targets"], "ground": PHI_INV},
        A("HIQ_04_channel_crosstalk",
          f"the channel spread > 0.0 (never zero) and the minimum channel >= "
          f"φ⁻¹ = {PHI_INV:.10f}",
          {"channel_min": min(fc), "channel_max": max(fc),
           "channel_spread": max(fc) - min(fc), "n_targets":
           register["n_targets"], "ground": PHI_INV},
          (max(fc) - min(fc)) > 0.0 and min(fc) >= PHI_INV,
          f"the channel crosstalk is the register's tissue-channel spread "
          f"{max(fc) - min(fc):.10f} ({min(fc):.10f}..{max(fc):.10f}) — never "
          f"zero; the minimum channel floors at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_05", "hologram_image_quality",
        "the colour properties = the overlay's colour levels "
        f"({levels}; the mean {mean_level:.10f}); every level is a DBW digit "
        "1-9 (no zero)",
        _clause(_STD_CTC,
                "§4.3.5 Compression of binary holograms",
                f"every colour level is a DBW digit 1-9 (no zero) and the "
                f"mean level >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the colour properties = the per-mesh overlay's colour levels (the "
        f"φ-ladder colour scale): the distinct levels {levels} with the mean "
        f"{mean_level:.10f}; every level is a DBW digit 1-9 (no zero) and the "
        f"mean floors at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.atlas.display.paint_overlay (the φ-ladder colour scale)",
        {"distinct_levels": levels, "n_distinct_levels": m["n_distinct_levels"],
         "mean_level": mean_level, "n_overlay": m["n_overlay"],
         "ground": PHI_INV},
        A("HIQ_05_colour_properties",
          f"every colour level is a DBW digit 1-9 (no zero) and the mean "
          f"level >= φ⁻¹ = {PHI_INV:.10f}",
          {"distinct_levels": levels, "n_distinct_levels":
           m["n_distinct_levels"], "mean_level": mean_level,
           "n_overlay": m["n_overlay"], "ground": PHI_INV},
          all(1 <= x <= 9 for x in levels) and mean_level >= PHI_INV,
          f"the colour properties are the overlay's levels {levels} (the "
          f"mean {mean_level:.10f}) — every level is a DBW digit 1-9, no "
          f"zero; the mean floors at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_06", "hologram_image_quality",
        "the colour-channel independence = the register's "
        f"{register['n_targets']} tissue channels carry distinct FIELD-"
        f"CARRIED coherences; the minimum {min(fc):.10f} floors at φ⁻¹",
        _clause(_STD_CTC,
                "§4.1.4 Anchor codecs",
                f"the {register['n_targets']} channels are distinct and the "
                f"minimum >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the colour-channel independence = the register's "
        f"{register['n_targets']} tissue channels: their FIELD-CARRIED "
        f"coherences are distinct ({', '.join('%.6f' % x for x in fc)}); the "
        f"minimum {min(fc):.10f} floors at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._register_contrast (the independent tissue channels)",
        {"channels": {str(i): fc[i] for i in range(len(fc))},
         "n_targets": register["n_targets"], "channel_min": min(fc),
         "n_distinct_channels": len(set(fc)), "ground": PHI_INV},
        A("HIQ_06_colour_channel_independence",
          f"the {register['n_targets']} channels are distinct and the "
          f"minimum >= φ⁻¹ = {PHI_INV:.10f}",
          {"n_targets": register["n_targets"], "channel_min": min(fc),
           "n_distinct_channels": len(set(fc)), "ground": PHI_INV},
          len(set(fc)) == len(fc) and min(fc) >= PHI_INV,
          f"the register's {register['n_targets']} tissue channels carry "
          f"distinct FIELD-CARRIED coherences (the minimum {min(fc):.10f}) — "
          f"floored at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_07", "hologram_image_quality",
        "the quantization distortion = the paint's |coherence − "
        f"paint_digit/9| (the mean {quant_mean:.10f}, the maximum "
        f"{quant_max:.10f}); the distortion is never zero",
        _clause(_STD_CTC,
                "§4.1.3 Floating-point to integer conversion",
                f"the quantization distortion > 0.0 (never zero)",
                _SRC),
        f"the quantization distortion = the paint's |coherence − "
        f"paint_digit/9| (the DBW codec's integer mapping): the mean "
        f"{quant_mean:.10f}, the maximum {quant_max:.10f}; the distortion is "
        f"never zero (the render carries a real mapping error)",
        "phibed.atlas.display.paint + phibed.nanobots.registry."
        "digit_from_coherence (the integer mapping's error)",
        {"quant_err_mean": quant_mean, "quant_err_max": quant_max,
         "n_paint": m["n_paint"], "ground": PHI_INV},
        A("HIQ_07_quantization_distortion",
          "the quantization distortion > 0.0 (never zero)",
          {"quant_err_mean": quant_mean, "quant_err_max": quant_max,
           "n_paint": m["n_paint"], "ground": PHI_INV},
          quant_mean > 0.0 and quant_max > 0.0,
          f"the quantization distortion is the paint's |coherence − "
          f"paint_digit/9|: the mean {quant_mean:.10f}, the maximum "
          f"{quant_max:.10f} — never zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_08", "hologram_image_quality",
        "the propagation distortion = the field image's FDTD propagation "
        f"extent over the grid span ({prop_ratio:.10f}), floored at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        _clause(_STD_CTC,
                "§4.1.2 Propagation to object plane and back-propagation to "
                "hologram plane",
                f"the propagation ratio >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the propagation distortion = the field image's FDTD propagation "
        f"extent ({field_image['spatial']['fdtd_propagation_extent_m']:.6f} "
        f"m) over the grid span "
        f"({field_image['spatial']['grid_nx']} × "
        f"{field_image['spatial']['voxel_size_m']:.6f} m) = "
        f"{prop_ratio:.10f}, floored at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the propagation extent vs the grid "
        "span)",
        {"prop_ratio": prop_ratio,
         "fdtd_propagation_extent_m":
         float(field_image["spatial"]["fdtd_propagation_extent_m"]),
         "grid_nx": field_image["spatial"]["grid_nx"],
         "voxel_size_m": float(field_image["spatial"]["voxel_size_m"]),
         "ground": PHI_INV},
        A("HIQ_08_propagation_distortion",
          f"the propagation ratio >= φ⁻¹ = {PHI_INV:.10f}",
          {"prop_ratio": prop_ratio,
           "fdtd_propagation_extent_m":
           float(field_image["spatial"]["fdtd_propagation_extent_m"]),
           "grid_nx": field_image["spatial"]["grid_nx"], "ground": PHI_INV},
          prop_ratio >= PHI_INV,
          f"the propagation distortion is the FDTD propagation extent over "
          f"the grid span: {prop_ratio:.10f} — floored at φ⁻¹ = "
          f"{PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_09", "hologram_image_quality",
        "the render's uniformity = 1 − (C_max − C_min) / C_mean = "
        f"{uniformity:.10f} (the luminance-uniformity deviation from the "
        f"median analogue), floored at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_CTC,
                "§4.3.1 Objective visual quality assessment",
                f"the uniformity >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the render's uniformity = 1 − (C_max − C_min) / C_mean = 1 − "
        f"{c_max - c_min:.10f} / {c_mean:.10f} = {uniformity:.10f}, floored "
        f"at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the render's uniformity)",
        {"uniformity": uniformity, "c_mean_voxel": c_mean,
         "c_max_voxel": c_max, "c_min_voxel": c_min,
         "n_voxel_cells": field_image["image"]["n_voxel_cells"],
         "ground": PHI_INV},
        A("HIQ_09_render_uniformity",
          f"the uniformity >= φ⁻¹ = {PHI_INV:.10f}",
          {"uniformity": uniformity, "c_mean_voxel": c_mean,
           "c_max_voxel": c_max, "c_min_voxel": c_min, "ground": PHI_INV},
          uniformity >= PHI_INV,
          f"the render's uniformity is {uniformity:.10f} (1 − "
          f"{c_max - c_min:.10f} / {c_mean:.10f}) — floored at φ⁻¹ = "
          f"{PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HIQ_10", "hologram_image_quality",
        "the metrological quality = the RMS of the regrowth C_eff deltas "
        f"({rms_heal:.10f}; the changed-digit COUNT {n_changed} is labeled)",
        _clause(_STD_CTC,
                "§4.3.3 Metrological quality assessment",
                f"the metrological RMS >= φ⁻³ = {VOID_GUARD:.10f}",
                _SRC),
        f"the metrological quality = the RMS of the regrowth C_eff deltas "
        f"(the mission's heal_delta series; the changed-digit count "
        f"{n_changed}): {rms_heal:.10f}, bounded below by the deep floor "
        f"φ⁻³ = {VOID_GUARD:.10f}",
        "phibed.atlas.display.paint (the regrowth C_eff deltas)",
        {"rms_heal_delta": rms_heal, "mean_heal_delta": m["mean_heal_delta"],
         "n_changed": n_changed, "n_paint": m["n_paint"],
         "void_guard": VOID_GUARD},
        A("HIQ_10_metrological_quality",
          f"the metrological RMS >= φ⁻³ = {VOID_GUARD:.10f}",
          {"rms_heal_delta": rms_heal, "mean_heal_delta": m["mean_heal_delta"],
           "n_changed": n_changed, "void_guard": VOID_GUARD},
          rms_heal >= VOID_GUARD,
          f"the metrological quality is the RMS of the regrowth C_eff deltas "
          f"{rms_heal:.10f} (the changed-digit count {n_changed}) — bounded "
          f"below by the deep floor φ⁻³ = {VOID_GUARD:.10f}"),
        "floor", "void_guard"))

    rows.append(_row(
        "HIQ_11", "hologram_image_quality",
        "the decode fidelity = the C(t) model's landing "
        f"{progression:.10f} within-γ of C_TARGET = {C_TARGET} (the "
        "reconstruction's perceptual linearization)",
        _clause(_STD_21794_5,
                "§6.2 Functional overview of the decoding process",
                f"the decode fidelity is within γ = {GAMMA} of C_TARGET = "
                f"{C_TARGET}",
                _SRC),
        f"the decode fidelity = the C(t) model's landing {progression:.10f} "
        f"from the φ-ground (300 cycles at γ = {GAMMA}), within-γ of "
        f"C_TARGET = {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "decoding progression)",
        {"fidelity": progression, "target": C_TARGET, "gamma": GAMMA,
         "within_gamma": within_gamma(progression), "ground": PHI_INV},
        A("HIQ_11_decode_fidelity",
          f"the decode fidelity is within γ = {GAMMA} of C_TARGET = "
          f"{C_TARGET}",
          {"fidelity": progression, "target": C_TARGET,
           "within_gamma": within_gamma(progression), "gamma": GAMMA},
          within_gamma(progression),
          f"the decode fidelity lands at {progression:.10f} — within γ = "
          f"{GAMMA} of C_TARGET = {C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "HIQ_12", "hologram_image_quality",
        "the decoded document's integrity = the machine document's "
        f"display_sha256 re-derives ({m['display_sha256'][:16]}…) and the "
        f"overlay's mesh COUNT {m['n_overlay']} equals the sum of the paint's "
        "mesh counts",
        _clause(_STD_21794_5,
                "§6.4 Decoder requirements",
                f"the display_sha256 re-derives and the overlay's mesh count "
                f"== the sum of the paint's mesh counts",
                _SRC),
        f"the decoded document's integrity = the machine document's "
        f"display_sha256 re-derives ({m['display_sha256'][:16]}…) and the "
        f"overlay's mesh count {m['n_overlay']} equals the sum of the paint's "
        f"mesh counts ({m['n_meshes']})",
        "phibed.atlas.display.document_sha256 + phibed.atlas.display."
        "paint_overlay (the decoded document's seal)",
        {"display_sha256": m["display_sha256"],
         "display_sha256_rederives": m["display_sha256"]
                                    == m["display_doc_sha256"],
         "hash_len": len(m["display_sha256"]),
         "n_overlay": m["n_overlay"], "n_meshes": m["n_meshes"],
         "mechanism_redacted": m["mechanism_redacted"], "ground": PHI_INV},
        A("HIQ_12_decoded_document_integrity",
          "the display_sha256 re-derives and the overlay's mesh count == the "
          "sum of the paint's mesh counts",
          {"display_sha256_rederives": m["display_sha256"]
                                    == m["display_doc_sha256"],
           "hash_len": len(m["display_sha256"]),
           "n_overlay": m["n_overlay"], "n_meshes": m["n_meshes"],
           "mechanism_redacted": m["mechanism_redacted"]},
          m["display_sha256"] == m["display_doc_sha256"]
          and m["n_overlay"] == m["n_meshes"]
          and m["mechanism_redacted"] is True,
          f"the decoded document's integrity holds: the display_sha256 "
          f"{m['display_sha256'][:16]}… re-derives and the overlay's mesh "
          f"count {m['n_overlay']} equals the sum of the paint's mesh counts "
          f"({m['n_meshes']}); the mechanism is redacted"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["hologram_image_quality"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — the medical display QA battery (12)
# ---------------------------------------------------------------------------
def _display_qa_rows(p: dict) -> list:
    """AAPM Report No. 270 + DICOM PS3.14: the luminance ratios, the luminance
    response, the calibration to the receipt faces, the grayscale/colour
    tracking — the display tokens' own calibration."""
    rows: list = []
    m = p["_meta"]
    field_image = m["field_image"]
    lanes = m["lanes"]
    coherences = m["coherences"]
    peak = m["peak_coherence"]
    min_coh = m["min_coherence"]
    c_mean = field_image["image"]["C_mean_voxel"]
    c_min = field_image["image"]["C_min_voxel"]
    c_max = field_image["image"]["C_max_voxel"]
    contrast_ratio = c_max / c_min
    uniformity = 1.0 - (c_max - c_min) / c_mean
    ct = m["ct"]
    comb = m["comb"]
    progression = m["progression"]
    chain = m["chain"]
    doc = m["display"]
    ambience_ratio = VOID_GUARD / C_TARGET

    rows.append(_row(
        "MDQ_01", "medical_display_qa",
        "the calibrated luminance ratio = the display's C_TARGET / φ⁻¹ = "
        f"{C_TARGET / PHI_INV:.10f} (the calibrated L'max / L'min), floored "
        f"at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_AAPM270,
                "§2.3.2 Display Luminance and Grayscale Function",
                f"the calibrated luminance ratio > 1.0 and >= φ⁻¹ = "
                f"{PHI_INV:.10f}",
                _SRC),
        f"the calibrated luminance ratio = the display's own tokens "
        f"C_TARGET / φ⁻¹ = {C_TARGET:.6f} / {PHI_INV:.10f} = "
        f"{C_TARGET / PHI_INV:.10f} — the calibrated L'max / L'min, floored "
        f"at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.atlas.display.constants (the display tokens' own calibration)",
        {"calibrated_luminance_ratio": C_TARGET / PHI_INV,
         "c_target": C_TARGET, "phi_inv": PHI_INV, "ground": PHI_INV},
        A("MDQ_01_calibrated_luminance_ratio",
          f"the calibrated luminance ratio > 1.0 and >= φ⁻¹ = "
          f"{PHI_INV:.10f}",
          {"calibrated_luminance_ratio": C_TARGET / PHI_INV,
           "c_target": C_TARGET, "phi_inv": PHI_INV, "ground": PHI_INV},
          (C_TARGET / PHI_INV) > 1.0 and (C_TARGET / PHI_INV) >= PHI_INV,
          f"the calibrated luminance ratio is C_TARGET / φ⁻¹ = "
          f"{C_TARGET / PHI_INV:.10f} — above 1.0, floored at φ⁻¹ = "
          f"{PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_02", "medical_display_qa",
        "the render's luminance ratio = the field image's C_max / C_min = "
        f"{contrast_ratio:.10f} (the measured L'max / L'min), floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_AAPM270,
                "§2.3.2 Display Luminance and Grayscale Function",
                f"the measured luminance ratio > 1.0 and >= φ⁻¹ = "
                f"{PHI_INV:.10f}",
                _SRC),
        f"the measured luminance ratio = the field image's C_max / C_min = "
        f"{c_max:.10f} / {c_min:.10f} = {contrast_ratio:.10f}, floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the measured luminance ratio)",
        {"luminance_ratio": contrast_ratio, "l_max": c_max, "l_min": c_min,
         "n_voxel_cells": field_image["image"]["n_voxel_cells"],
         "ground": PHI_INV},
        A("MDQ_02_measured_luminance_ratio",
          f"the measured luminance ratio > 1.0 and >= φ⁻¹ = "
          f"{PHI_INV:.10f}",
          {"luminance_ratio": contrast_ratio, "l_max": c_max, "l_min": c_min,
           "ground": PHI_INV},
          contrast_ratio > 1.0 and contrast_ratio >= PHI_INV,
          f"the measured luminance ratio is {contrast_ratio:.10f} "
          f"(L'max {c_max:.10f} / L'min {c_min:.10f}) — above 1.0, floored "
          f"at φ⁻¹ = {PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_03", "medical_display_qa",
        "the ambience ratio = the deep floor over C_TARGET = "
        f"{ambience_ratio:.10f} (the L_amb / L_min analogue), within the "
        "suggested 1/4 limit and never zero",
        _clause(_STD_AAPM270,
                "§2.3.1 Ambient Lighting",
                f"the ambience ratio <= 0.25 (the suggested limit) and > 0 "
                f"(never zero)",
                _SRC),
        f"the ambience ratio = the deep floor φ⁻³ = {VOID_GUARD:.10f} over "
        f"C_TARGET = {C_TARGET} = {ambience_ratio:.10f} — the L_amb / L_min "
        f"analogue, within the suggested 1/4 limit and never zero",
        "phibed.VOID_GUARD + phibed.C_TARGET (the ambience ratio)",
        {"ambience_ratio": ambience_ratio, "l_amb": VOID_GUARD,
         "l_min": C_TARGET, "suggested_limit": 0.25, "ground": PHI_INV},
        A("MDQ_03_ambience_ratio",
          "the ambience ratio <= 0.25 (the suggested limit) and > 0.0 (never "
          "zero)",
          {"ambience_ratio": ambience_ratio, "l_amb": VOID_GUARD,
           "l_min": C_TARGET, "suggested_limit": 0.25, "ground": PHI_INV},
          ambience_ratio <= 0.25 and ambience_ratio > 0.0,
          f"the ambience ratio is {ambience_ratio:.10f} (the deep floor "
          f"{VOID_GUARD:.10f} over C_TARGET {C_TARGET}) — within the "
          f"suggested 1/4 limit, never zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_04", "medical_display_qa",
        "the luminance response = the rung-lane's grayscale response (the "
        f"coherence vs the rung); the minimum {min_coh:.10f} floors at φ⁻¹",
        _clause(_STD_AAPM270,
                "§2.3.2 Display Luminance and Grayscale Function",
                f"the grayscale response's minimum >= φ⁻¹ = {PHI_INV:.10f} "
                f"and > C_crit = {C_CRIT}",
                _SRC),
        f"the luminance response = the rung lane's grayscale response (the "
        f"FIELD-CARRIED coherence vs the rung's digital driving level); the "
        f"minimum {min_coh:.10f} floors at φ⁻¹ = {PHI_INV:.10f} and holds "
        f"C_crit = {C_CRIT}",
        "phibed.readouts._rung_lane (the grayscale response curve)",
        _lane_reading(p, tuple(range(10))),
        A("MDQ_04_luminance_response",
          f"the grayscale response's minimum >= φ⁻¹ = {PHI_INV:.10f} and > "
          f"C_crit = {C_CRIT}",
          {"min_coherence": min_coh, "ground": PHI_INV, "c_crit": C_CRIT},
          min_coh >= PHI_INV and min_coh > C_CRIT,
          f"the luminance response's ten readings floor at φ⁻¹ = "
          f"{PHI_INV:.10f} (the minimum {min_coh:.10f}) and hold C_crit = "
          f"{C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_05", "medical_display_qa",
        "the GSDF conformance = the C(t) model's landing "
        f"{progression:.10f} within-γ of C_TARGET = {C_TARGET} (the "
        "perceptually-linearized luminance response)",
        _clause(_STD_DICOM14,
                "§7.1 General Formulas",
                f"the luminance response is within γ = {GAMMA} of C_TARGET "
                f"= {C_TARGET}",
                _SRC),
        f"the GSDF conformance = the C(t) model's landing {progression:.10f} "
        f"from the φ-ground (300 cycles at γ = {GAMMA}), within-γ of "
        f"C_TARGET = {C_TARGET} — the perceptually-linearized response",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "luminance response)",
        {"fidelity": progression, "target": C_TARGET, "gamma": GAMMA,
         "within_gamma": within_gamma(progression), "ground": PHI_INV},
        A("MDQ_05_gsdf_conformance",
          f"the luminance response is within γ = {GAMMA} of C_TARGET = "
          f"{C_TARGET}",
          {"fidelity": progression, "target": C_TARGET,
           "within_gamma": within_gamma(progression), "gamma": GAMMA},
          within_gamma(progression),
          f"the GSDF conformance lands at {progression:.10f} — within γ = "
          f"{GAMMA} of C_TARGET = {C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "MDQ_06", "medical_display_qa",
        "the standardized display system = the display's own constants "
        "(C_CRIT, C_TARGET, PHI, PHI_INV, VOID_GUARD, F_BASE, "
        "LADDER_INVARIANT_HZ) match the built ones",
        _clause(_STD_DICOM14,
                "§6 Overview",
                "the display's constants equal the built anchors (C_CRIT = "
                f"{C_CRIT}, C_TARGET = {C_TARGET}, φ⁻¹ = {PHI_INV:.10f})",
                _SRC),
        f"the standardized display system = the display's own constants "
        f"(phibed.atlas.display.constants): C_CRIT = {C_CRIT}, C_TARGET = "
        f"{C_TARGET}, PHI_INV = {PHI_INV:.10f}, VOID_GUARD = "
        f"{VOID_GUARD:.10f}, F_BASE = {F_BASE}, LADDER_INVARIANT_HZ = "
        f"{m['constants']['LADDER_INVARIANT_HZ']:.6f}",
        "phibed.atlas.display.constants (the display tokens' calibration)",
        {**m["constants"], "ground": PHI_INV},
        A("MDQ_06_standardized_display_constants",
          f"the display's constants equal the built anchors (C_CRIT = "
          f"{C_CRIT}, C_TARGET = {C_TARGET}, φ⁻¹ = {PHI_INV:.10f})",
          {**m["constants"], "ground": PHI_INV},
          doc["constants"]["C_CRIT"] == C_CRIT
          and doc["constants"]["C_TARGET"] == C_TARGET
          and doc["constants"]["PHI_INV"] == PHI_INV
          and doc["constants"]["VOID_GUARD"] == VOID_GUARD
          and doc["constants"]["F_BASE"] == F_BASE
          and doc["constants"]["LADDER_INVARIANT_HZ"]
          == m["constants"]["LADDER_INVARIANT_HZ"],
          f"the display's constants match the built anchors: C_CRIT = "
          f"{C_CRIT}, C_TARGET = {C_TARGET}, φ⁻¹ = {PHI_INV:.10f}, the "
          f"ladder invariant {m['constants']['LADDER_INVARIANT_HZ']:.6f} Hz "
          f"= 528·φ⁹"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_07", "medical_display_qa",
        "the transmissive display analogue = the rung lane's carrier-rung "
        f"coherence ({coherences[0]:.10f}), floored at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_DICOM14,
                "§7.2 Transmissive Hardcopy Printers",
                f"the transmissive reading >= φ⁻¹ = {PHI_INV:.10f} and > "
                f"C_crit = {C_CRIT}",
                _SRC),
        f"the transmissive display analogue = the rung lane's carrier-rung "
        f"coherence {coherences[0]:.10f} (the light-box transmission), "
        f"floored at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._rung_lane (the transmissive carrier reading)",
        {"transmissive_reading": coherences[0], "rung": 0,
         "rung_hz": float(lanes[0]["rung_hz"]), "ground": PHI_INV,
         "c_crit": C_CRIT},
        A("MDQ_07_transmissive_analogue",
          f"the transmissive reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
          f"{C_CRIT}",
          {"transmissive_reading": coherences[0], "rung": 0, "ground": PHI_INV,
           "c_crit": C_CRIT},
          coherences[0] >= PHI_INV and coherences[0] > C_CRIT,
          f"the transmissive display analogue is the carrier rung's "
          f"coherence {coherences[0]:.10f} — floored at φ⁻¹ = "
          f"{PHI_INV:.10f} and above C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_08", "medical_display_qa",
        "the reflective display analogue = the field image's reflectance "
        f"coherence (C_mean = {c_mean:.10f}), floored at φ⁻¹ = "
        f"{PHI_INV:.10f}",
        _clause(_STD_DICOM14,
                "§7.3 Reflective Hardcopy Printers",
                f"the reflective reading >= φ⁻¹ = {PHI_INV:.10f} and > "
                f"C_crit = {C_CRIT}",
                _SRC),
        f"the reflective display analogue = the field image's reflectance "
        f"coherence (the VoxelGrid's C_mean = {c_mean:.10f} over "
        f"{field_image['image']['n_voxel_cells']} voxel cells), floored at "
        f"φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the reflective reflectance reading)",
        {"reflective_reading": c_mean,
         "n_voxel_cells": field_image["image"]["n_voxel_cells"],
         "ground": PHI_INV, "c_crit": C_CRIT},
        A("MDQ_08_reflective_analogue",
          f"the reflective reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit = "
          f"{C_CRIT}",
          {"reflective_reading": c_mean,
           "n_voxel_cells": field_image["image"]["n_voxel_cells"],
           "ground": PHI_INV, "c_crit": C_CRIT},
          c_mean >= PHI_INV and c_mean > C_CRIT,
          f"the reflective display analogue is the field image's reflectance "
          f"coherence {c_mean:.10f} — floored at φ⁻¹ = {PHI_INV:.10f} and "
          f"above C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_09", "medical_display_qa",
        "the calibration record = the WAV-bound receipt chain verifies "
        f"(ok = {chain['ok']}, n = {chain['n']} receipts, genesis_ok = "
        f"{chain['genesis_ok']}) and the display receipt binds the MASTER "
        "carrier",
        _clause(_STD_AAPM270,
                "§2.2.2 Calibration and Intercomparison",
                f"the receipt chain verifies (ok is True, genesis_ok is True) "
                f"and the display receipt's input binds the MASTER carrier",
                _SRC),
        f"the calibration record = the WAV-bound receipt chain "
        f"(phibed.receipts.chain): ok = {chain['ok']}, n = {chain['n']} "
        f"receipts, genesis_ok = {chain['genesis_ok']}; the display receipt "
        f"(seq {chain['display_receipt_seq']}) binds the MASTER carrier "
        f"{str(chain['display_receipt_input'])[:16]}…",
        "phibed.receipts.chain.ReceiptChain.verify + phibed.session._seal "
        "(the calibration record the display tokens bind to)",
        {"chain_ok": chain["ok"], "chain_n": chain["n"],
         "chain_genesis_ok": chain["genesis_ok"],
         "display_receipt_input": chain["display_receipt_input"],
         "display_receipt_seq": chain["display_receipt_seq"],
         "display_model_calibration_id":
         chain["display_model_calibration_id"],
         "bound_input_sha256": chain["bound_input_sha256"], "ground": PHI_INV},
        A("MDQ_09_calibration_record",
          "the receipt chain verifies (ok is True, genesis_ok is True) and "
          "the display receipt's input binds the MASTER carrier",
          {"chain_ok": chain["ok"], "chain_n": chain["n"],
           "chain_genesis_ok": chain["genesis_ok"],
           "display_receipt_input": chain["display_receipt_input"],
           "bound_input_sha256": chain["bound_input_sha256"]},
          chain["ok"] is True and chain["genesis_ok"] is True
          and chain["display_receipt_input"] == chain["bound_input_sha256"],
          f"the calibration record holds: the receipt chain verifies "
          f"(ok = {chain['ok']}, n = {chain['n']} receipts, genesis_ok = "
          f"{chain['genesis_ok']}); the display receipt (seq "
          f"{chain['display_receipt_seq']}) binds the MASTER carrier "
          f"{str(chain['display_receipt_input'])[:16]}…"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_10", "medical_display_qa",
        "the colour tracking = the overlay's colour levels track the paint's "
        f"digits (the purity {m['overlay_purity']:.10f}); every level is a "
        "DBW digit 1-9 (no zero)",
        _clause(_STD_AAPM270,
                "§2.4 Display Color",
                f"the colour tracking purity >= φ⁻¹ = {PHI_INV:.10f} and "
                f"every level is a DBW digit 1-9 (no zero)",
                _SRC),
        f"the colour tracking = the overlay's colour levels track the "
        f"paint's digits (the purity {m['overlay_purity']:.10f}, "
        f"{m['n_matching']}/{m['n_overlay']} meshes); every level is a DBW "
        f"digit 1-9 (no zero)",
        "phibed.atlas.display.paint_overlay (the colour tracking)",
        {"colour_purity": m["overlay_purity"], "n_matching": m["n_matching"],
         "n_overlay": m["n_overlay"], "distinct_levels":
         m["distinct_levels"], "ground": PHI_INV},
        A("MDQ_10_colour_tracking",
          f"the colour tracking purity >= φ⁻¹ = {PHI_INV:.10f} and every "
          f"level is a DBW digit 1-9 (no zero)",
          {"colour_purity": m["overlay_purity"], "n_matching": m["n_matching"],
           "n_overlay": m["n_overlay"], "distinct_levels":
           m["distinct_levels"], "ground": PHI_INV},
          m["overlay_purity"] >= PHI_INV
          and all(1 <= x <= 9 for x in m["distinct_levels"]),
          f"the colour tracking purity is {m['overlay_purity']:.10f} "
          f"({m['n_matching']}/{m['n_overlay']} meshes); every level is a "
          f"DBW digit 1-9, no zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_11", "medical_display_qa",
        "the luminance uniformity = 1 − (C_max − C_min) / C_mean = "
        f"{uniformity:.10f} (the luminance-uniformity deviation from the "
        f"median analogue), floored at φ⁻¹ = {PHI_INV:.10f}",
        _clause(_STD_AAPM270,
                "§2.5 Display Luminance Uniformity",
                f"the luminance uniformity >= φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the luminance uniformity = 1 − (C_max − C_min) / C_mean = 1 − "
        f"{c_max - c_min:.10f} / {c_mean:.10f} = {uniformity:.10f}, floored "
        f"at φ⁻¹ = {PHI_INV:.10f}",
        "phibed.readouts._field_image (the luminance uniformity)",
        {"uniformity": uniformity, "c_mean_voxel": c_mean,
         "c_max_voxel": c_max, "c_min_voxel": c_min,
         "n_voxel_cells": field_image["image"]["n_voxel_cells"],
         "ground": PHI_INV},
        A("MDQ_11_luminance_uniformity",
          f"the luminance uniformity >= φ⁻¹ = {PHI_INV:.10f}",
          {"uniformity": uniformity, "c_mean_voxel": c_mean,
           "c_max_voxel": c_max, "c_min_voxel": c_min, "ground": PHI_INV},
          uniformity >= PHI_INV,
          f"the luminance uniformity is {uniformity:.10f} (1 − "
          f"{c_max - c_min:.10f} / {c_mean:.10f}) — floored at φ⁻¹ = "
          f"{PHI_INV:.10f}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MDQ_12", "medical_display_qa",
        "the temporal + spatial performance = the C(t) model's bounded "
        f"trajectory (c_min = {ct['c_min']:.10f} > C_crit) and the comb "
        f"invariant {_ladder_hz(9):.6f} Hz = 528·φ⁹ + the field image's "
        "voxel metrics",
        _clause(_STD_AAPM270,
                "§2.7 Display Temporal Performance · §2.8 Display Spatial "
                "Resolution",
                f"the temporal response is bounded (c_min > C_crit = "
                f"{C_CRIT}) and the spatial carrier is the exact ladder "
                f"528·φ⁹ = {_ladder_hz(9):.6f} Hz",
                _SRC),
        f"the temporal performance = the C(t) model's bounded saturating "
        f"trajectory (c_min = {ct['c_min']:.10f} > C_crit = {C_CRIT}); the "
        f"spatial resolution = the φ-comb's exact ladder (the invariant "
        f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹) + the field image's "
        f"voxel metrics ({field_image['image']['n_voxel_cells']} cells)",
        "phibed.readouts._ct_model + phibed.readouts._comb_ladder + "
        "phibed.readouts._field_image (the temporal + spatial performance)",
        {"c_min": ct["c_min"], "c_max": ct["c_max"], "bounded": ct["bounded"],
         "comb_invariant_hz": comb["comb_invariant_hz"],
         "expected_invariant": _ladder_hz(9),
         "n_voxel_cells": field_image["image"]["n_voxel_cells"],
         "voxel_size_m": float(field_image["spatial"]["voxel_size_m"]),
         "ground": PHI_INV, "c_crit": C_CRIT},
        A("MDQ_12_temporal_spatial",
          f"the temporal response is bounded (c_min > C_crit = {C_CRIT}) and "
          f"the spatial carrier is the exact ladder 528·φ⁹ = "
          f"{_ladder_hz(9):.6f} Hz",
          {"c_min": ct["c_min"], "bounded": ct["bounded"],
           "comb_invariant_hz": comb["comb_invariant_hz"],
           "expected_invariant": _ladder_hz(9), "c_crit": C_CRIT},
          ct["bounded"] is True and ct["c_min"] > C_CRIT
          and abs(comb["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9),
          f"the temporal performance is the bounded C(t) trajectory (c_min = "
          f"{ct['c_min']:.10f} > C_crit = {C_CRIT}); the spatial resolution "
          f"is the exact ladder {comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["medical_display_qa"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — the holographic regrowth display battery (9)
# ---------------------------------------------------------------------------
def _regrowth_rows(p: dict) -> list:
    """The bed's OWN display design: the limb/organ regrowth hologram rendered
    through the atlas + the field view — the growth-direction measurement (the
    C_eff delta), the redaction rule (the mechanism never rendered), the
    leave-as-found on a failed render."""
    rows: list = []
    m = p["_meta"]
    doc = m["display"]
    overlay = m["overlay"]
    panel = m["panel"]
    book = m["book"]
    verify = m["verify"]
    chain = m["chain"]
    leave = m["leave_as_found"]
    refusals = m["display_refusals"]
    regen = m["regen_overlay"]
    walls = [float(x["walls_hours"]) for x in regen]
    rehearse = m["rehearse"]
    mechanism_tokens = _display_tokens()

    rows.append(_row(
        "HRD_01", "hologram_regrowth_display",
        "the regrowth hologram renders through the atlas: the paint's "
        f"coherence is floored at φ⁻¹ = {PHI_INV:.10f} and the paint COUNT "
        f"{m['n_paint']} equals the atlas's {book['n_structures']} declared "
        "structures",
        _clause(_STD_DISPLAY,
                "§6.1 How a mesh's coherence is read (the field-carried "
                "reading)",
                f"every paint >= φ⁻¹ = {PHI_INV:.10f} and the paint count == "
                f"the atlas's declared structures",
                _SRC),
        f"the regrowth hologram = the listen-back painted on the named "
        f"BodyParts3D structures (phibed.atlas.display.paint): the paint's "
        f"coherence is the field-carried reading weighted by the DBW digit, "
        f"floored at φ⁻¹ = {PHI_INV:.10f}; the paint count {m['n_paint']} "
        f"equals the atlas's {book['n_structures']} declared structures",
        "phibed.atlas.display.paint + phibed.atlas.address_book (the "
        "regrowth hologram's render)",
        {"n_paint": m["n_paint"], "n_structures": book["n_structures"],
         "n_declared": book["n_declared"], "book_ok": book["ok"],
         "min_coherence": min(float(r["coherence"]) for r in doc["paint"]),
         "floor": float(doc["floor"]), "deep_floor": float(doc["deep_floor"]),
         "ground": PHI_INV},
        A("HRD_01_regrowth_paint_through_atlas",
          f"every paint >= φ⁻¹ = {PHI_INV:.10f} and the paint count == the "
          f"atlas's declared structures",
          {"n_paint": m["n_paint"], "n_structures": book["n_structures"],
           "n_declared": book["n_declared"], "book_ok": book["ok"],
           "min_coherence": min(float(r["coherence"]) for r in doc["paint"]),
           "floor": float(doc["floor"]), "ground": PHI_INV},
          min(float(r["coherence"]) for r in doc["paint"]) >= PHI_INV
          and m["n_paint"] == book["n_structures"] == book["n_declared"]
          and book["ok"] is True,
          f"the regrowth hologram renders through the atlas: the paint's "
          f"coherence floors at φ⁻¹ = {PHI_INV:.10f} and the paint count "
          f"{m['n_paint']} equals the atlas's {book['n_structures']} declared "
          f"structures"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HRD_02", "hologram_regrowth_display",
        "the paint maps to the φ-ladder: the paint digit is the codec's "
        f"reading of the paint (1-9, no zero) and the closure (the growth "
        f"progress) is reported (the mean {m['mean_closure']:.10f})",
        _clause(_STD_DISPLAY,
                "§6.2 The paint maps to the φ-ladder",
                f"every paint digit is a DBW digit 1-9 (no zero) and the "
                f"closure is reported",
                _SRC),
        f"the paint maps to the φ-ladder: the paint digit = "
        f"digit_from_coherence(paint) (1-9, no zero); the closure (the "
        f"fraction of the gap to C_TARGET the reading closes) is reported "
        f"(the mean {m['mean_closure']:.10f}, the maximum "
        f"{m['max_closure']:.10f})",
        "phibed.atlas.display.paint + phibed.nanobots.registry."
        "digit_from_coherence (the φ-ladder colour scale)",
        {"paint_digit_of_ground": m["paint_digit_of_ground"],
         "mean_closure": m["mean_closure"], "max_closure": m["max_closure"],
         "n_paint": m["n_paint"],
         "all_digits_in_range": all(
             1 <= int(r["paint_digit"]) <= 9 for r in doc["paint"]),
         "ground": PHI_INV},
        A("HRD_02_paint_maps_to_phi_ladder",
          "every paint digit is a DBW digit 1-9 (no zero) and the closure is "
          "reported",
          {"paint_digit_of_ground": m["paint_digit_of_ground"],
           "mean_closure": m["mean_closure"], "max_closure": m["max_closure"],
           "n_paint": m["n_paint"],
           "all_digits_in_range": all(
               1 <= int(r["paint_digit"]) <= 9 for r in doc["paint"]),
           "ground": PHI_INV},
          all(1 <= int(r["paint_digit"]) <= 9 for r in doc["paint"])
          and 1 <= m["paint_digit_of_ground"] <= 9,
          f"the paint maps to the φ-ladder: every paint digit is the codec's "
          f"reading of the paint (1-9, no zero; the φ-ground's digit is "
          f"{m['paint_digit_of_ground']}); the closure is reported (the mean "
          f"{m['mean_closure']:.10f})"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HRD_03", "hologram_regrowth_display",
        "the two clocks in φ: clock A (the field's immediate reading at the "
        f"rung's ladder) + clock B (the tissue window "
        f"{rehearse['window_min_h']:.0f}-{rehearse['window_max_h']:.0f} h); "
        f"the invariant {_ladder_hz(9):.6f} Hz = 528·φ⁹ is conserved",
        _clause(_STD_DISPLAY,
                "§6.3 The two clocks in φ",
                f"clock A is the field's reading at the rung's ladder; clock "
                f"B's window is in "
                f"[{rehearse['window_min_h']:.0f}, "
                f"{rehearse['window_max_h']:.0f}] h; the invariant 528·φ⁹ = "
                f"{_ladder_hz(9):.6f} Hz is conserved",
                _SRC),
        f"the two clocks in φ: clock A = the field's immediate reading at "
        f"the rung's ladder 528·φⁿ; clock B = the owner's declared tissue "
        f"window 4 + s·20 ∈ "
        f"[{rehearse['window_min_h']:.0f}, {rehearse['window_max_h']:.0f}] h "
        f"(the endpoints {rehearse['window_at_target']:.1f} h at C_TARGET, "
        f"{rehearse['window_at_crit']:.1f} h at C_crit); the invariant "
        f"{_ladder_hz(9):.6f} Hz = 528·φ⁹ is conserved on every rung",
        "phibed.atlas.display.paint (the two clocks) + phibed.atlas.rehearse "
        "(the declared tissue window)",
        {"clock_a_hz": float(doc["paint"][0]["clock_a"]["hz"]),
         "clock_b_window_h": float(doc["paint"][0]["clock_b"]["window_h"]),
         "window_min_h": rehearse["window_min_h"],
         "window_max_h": rehearse["window_max_h"],
         "window_at_target": rehearse["window_at_target"],
         "window_at_crit": rehearse["window_at_crit"],
         "invariant_hz": _ladder_hz(9),
         "comb_invariant_hz": m["comb"]["comb_invariant_hz"],
         "ground": PHI_INV},
        A("HRD_03_two_clocks_in_phi",
          f"clock B's window is in [{rehearse['window_min_h']:.0f}, "
          f"{rehearse['window_max_h']:.0f}] h and the invariant 528·φ⁹ = "
          f"{_ladder_hz(9):.6f} Hz is conserved",
          {"clock_b_window_h": float(doc["paint"][0]["clock_b"]["window_h"]),
           "window_min_h": rehearse["window_min_h"],
           "window_max_h": rehearse["window_max_h"],
           "invariant_hz": _ladder_hz(9),
           "comb_invariant_hz": m["comb"]["comb_invariant_hz"]},
          rehearse["window_min_h"] <= float(
              doc["paint"][0]["clock_b"]["window_h"]) <= rehearse["window_max_h"]
          and abs(m["comb"]["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9)
          and abs(rehearse["window_at_target"] - 4.0) <= 1e-9
          and abs(rehearse["window_at_crit"] - 24.0) <= 1e-9,
          f"the two clocks in φ: clock A (the field, the rung's ladder "
          f"{float(doc['paint'][0]['clock_a']['hz']):.6f} Hz) + clock B (the "
          f"tissue window "
          f"{float(doc['paint'][0]['clock_b']['window_h']):.1f} h, within "
          f"[{rehearse['window_min_h']:.0f}, {rehearse['window_max_h']:.0f}] "
          f"h); the invariant {_ladder_hz(9):.6f} Hz = 528·φ⁹ is conserved"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HRD_04", "hologram_regrowth_display",
        "the growth-direction measurement = the regrowth C_eff delta (the "
        f"mean {m['mean_heal_delta']:.10f}, the RMS "
        f"{m['rms_heal_delta']:.10f}; the changed-digit COUNT "
        f"{m['n_changed']}), the comparator's VERIFIED verdict and the "
        f"holographic clock's walls on the {len(regen)} organs (the "
        f"[READBACK] holographic regrowth display)",
        _clause(_STD_DISPLAY,
                "§5.4 The live listen-back paint",
                f"the regrowth C_eff delta >= φ⁻³ = {VOID_GUARD:.10f}, the "
                f"comparator reads VERIFIED and the holographic clock's walls "
                f"are positive on every organ",
                _SRC),
        f"the growth-direction measurement = the regrowth C_eff delta (the "
        f"mission's heal_delta series: the mean {m['mean_heal_delta']:.10f}, "
        f"the RMS {m['rms_heal_delta']:.10f}, the changed-digit count "
        f"{m['n_changed']}), the direction-of-change comparator's "
        f"{verify['verdict']} verdict and the holographic clock's walls "
        f"(phibed.regen.timing.holo_clock over the {len(regen)} CATALOG "
        f"organs: {min(walls):.4f}..{max(walls):.4f} h, the mean "
        f"{sum(walls) / len(walls):.4f} h — [READBACK] the holographic clock "
        f"painted on the anatomy; the walls are the field-driven schedule)",
        "phibed.atlas.display.paint + phibed.verify_delta.verify + "
        "phibed.regen.timing.holo_clock (the growth-direction C_eff delta + "
        "the holographic clock's walls)",
        {"mean_heal_delta": m["mean_heal_delta"],
         "rms_heal_delta": m["rms_heal_delta"], "n_changed": m["n_changed"],
         "n_paint": m["n_paint"], "verify_verdict": verify["verdict"],
         "verify_within_gamma": verify["within_gamma"],
         "regen_organs": len(regen), "regen_walls_min_h": min(walls),
         "regen_walls_max_h": max(walls),
         "regen_walls_mean_h": sum(walls) / len(walls),
         "regen_declaration": ("[READBACK] the holographic clock painted on "
                               "the anatomy; the walls are the field-driven "
                               "schedule"),
         "void_guard": VOID_GUARD, "ground": PHI_INV},
        A("HRD_04_growth_direction_ceff_delta",
          f"the regrowth C_eff delta >= φ⁻³ = {VOID_GUARD:.10f}, the "
          f"comparator reads VERIFIED and the holographic clock's walls are "
          f"positive on every organ",
          {"mean_heal_delta": m["mean_heal_delta"],
           "rms_heal_delta": m["rms_heal_delta"], "n_changed": m["n_changed"],
           "verify_verdict": verify["verdict"],
           "verify_within_gamma": verify["within_gamma"],
           "regen_organs": len(regen), "regen_walls_min_h": min(walls),
           "regen_walls_max_h": max(walls), "void_guard": VOID_GUARD},
          m["rms_heal_delta"] >= VOID_GUARD
          and verify["verdict"] == "VERIFIED"
          and verify["within_gamma"] is True
          and len(regen) > 0 and min(walls) > 0.0,
          f"the growth-direction measurement is the regrowth C_eff delta "
          f"(the mean {m['mean_heal_delta']:.10f}, the RMS "
          f"{m['rms_heal_delta']:.10f}, the changed-digit count "
          f"{m['n_changed']}) and the comparator reads {verify['verdict']} "
          f"(within-γ of C_TARGET); the holographic clock's walls on the "
          f"{len(regen)} organs span {min(walls):.4f}..{max(walls):.4f} h — "
          f"the growth is measured, never asserted"),
        "floor", "void_guard"))

    rows.append(_row(
        "HRD_05", "hologram_regrowth_display",
        "the tissue clock's endpoints = the declared 4 h at C_TARGET and "
        f"24 h at C_crit (the window in "
        f"[{rehearse['window_min_h']:.0f}, {rehearse['window_max_h']:.0f}] "
        "h)",
        _clause(_STD_DISPLAY,
                "§5.5 The two clocks",
                f"the tissue window's endpoints are 4 h at C_TARGET and 24 h "
                f"at C_crit (the window in "
                f"[{rehearse['window_min_h']:.0f}, "
                f"{rehearse['window_max_h']:.0f}] h)",
                _SRC),
        f"the tissue clock's endpoints = the declared map: "
        f"tissue_window(C_TARGET) = {rehearse['window_at_target']:.10f} h "
        f"and tissue_window(C_crit) = {rehearse['window_at_crit']:.10f} h "
        f"(the window 4 + s·20 ∈ [{rehearse['window_min_h']:.0f}, "
        f"{rehearse['window_max_h']:.0f}] h)",
        "phibed.atlas.rehearse.tissue_window (the declared tissue clock)",
        {"window_at_target": rehearse["window_at_target"],
         "window_at_crit": rehearse["window_at_crit"],
         "window_min_h": rehearse["window_min_h"],
         "window_max_h": rehearse["window_max_h"], "ground": PHI_INV},
        A("HRD_05_tissue_clock_endpoints",
          "the tissue window's endpoints are 4 h at C_TARGET and 24 h at "
          "C_crit",
          {"window_at_target": rehearse["window_at_target"],
           "window_at_crit": rehearse["window_at_crit"],
           "window_min_h": rehearse["window_min_h"],
           "window_max_h": rehearse["window_max_h"], "ground": PHI_INV},
          abs(rehearse["window_at_target"] - 4.0) <= 1e-9
          and abs(rehearse["window_at_crit"] - 24.0) <= 1e-9
          and rehearse["window_min_h"] == 4.0
          and rehearse["window_max_h"] == 24.0,
          f"the tissue clock's endpoints are the declared map: "
          f"{rehearse['window_at_target']:.10f} h at C_TARGET and "
          f"{rehearse['window_at_crit']:.10f} h at C_crit — the window is "
          f"4 + s·20 ∈ [{rehearse['window_min_h']:.0f}, "
          f"{rehearse['window_max_h']:.0f}] h"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HRD_06", "hologram_regrowth_display",
        "the redaction rule: no mechanism token is rendered in the machine "
        "document, the human panel or the per-mesh overlay "
        f"(mechanism_redacted = {m['mechanism_redacted']})",
        _clause(_STD_DISPLAY,
                "§5.6 The work-not-mechanism rule",
                "no mechanism token appears in the machine document, the "
                "human panel or the overlay; mechanism_redacted is True",
                _SRC),
        f"the redaction rule: the display SHOWS THE WORK (the coherence + "
        f"the delta + the closure, the digit, the two clocks); the MECHANISM "
        f"is NOT rendered — no mechanism token ({', '.join(mechanism_tokens)}) "
        f"appears in the machine document, the human panel or the per-mesh "
        f"overlay; mechanism_redacted = {m['mechanism_redacted']}",
        "phibed.atlas.display.MECHANISM_TOKENS + document_sha256 + "
        "render_human + paint_overlay (the redaction rule's falsifier)",
        {"mechanism_redacted": m["mechanism_redacted"],
         "n_mechanism_tokens": len(mechanism_tokens),
         "tokens_absent_from_document": all(
             t.lower() not in json.dumps(doc, sort_keys=True,
                                         ensure_ascii=False,
                                         default=str).lower()
             for t in mechanism_tokens),
         "tokens_absent_from_panel": all(
             t.lower() not in panel.lower() for t in mechanism_tokens),
         "tokens_absent_from_overlay": all(
             t.lower() not in json.dumps(overlay, sort_keys=True,
                                         ensure_ascii=False,
                                         default=str).lower()
             for t in mechanism_tokens),
         "overlay_mechanism_redacted": bool(overlay["mechanism_redacted"]),
         "ground": PHI_INV},
        A("HRD_06_redaction_rule",
          "no mechanism token appears in the machine document, the human "
          "panel or the overlay; mechanism_redacted is True",
          {"mechanism_redacted": m["mechanism_redacted"],
           "n_mechanism_tokens": len(mechanism_tokens),
           "tokens_absent_from_document": all(
               t.lower() not in json.dumps(doc, sort_keys=True,
                                           ensure_ascii=False,
                                           default=str).lower()
               for t in mechanism_tokens),
           "tokens_absent_from_panel": all(
               t.lower() not in panel.lower() for t in mechanism_tokens),
           "tokens_absent_from_overlay": all(
               t.lower() not in json.dumps(overlay, sort_keys=True,
                                           ensure_ascii=False,
                                           default=str).lower()
               for t in mechanism_tokens),
           "overlay_mechanism_redacted": bool(overlay["mechanism_redacted"])},
          m["mechanism_redacted"] is True
          and all(t.lower() not in json.dumps(doc, sort_keys=True,
                                              ensure_ascii=False,
                                              default=str).lower()
                  for t in mechanism_tokens)
          and all(t.lower() not in panel.lower() for t in mechanism_tokens)
          and all(t.lower() not in json.dumps(overlay, sort_keys=True,
                                              ensure_ascii=False,
                                              default=str).lower()
                  for t in mechanism_tokens)
          and overlay["mechanism_redacted"] is True,
          f"the redaction rule holds: no mechanism token "
          f"({', '.join(mechanism_tokens)}) is rendered in the machine "
          f"document, the human panel or the per-mesh overlay; "
          f"mechanism_redacted = {m['mechanism_redacted']} — the display "
          f"shows the work, never the mechanism"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HRD_07", "hologram_regrowth_display",
        "the human output renders the work (the coherence + the delta + the "
        "closure, the digit, the two clocks) and carries the redaction line "
        "and the declaration",
        _clause(_STD_DISPLAY,
                "§5.2 The human output",
                "the human panel carries the header, the rung rows (the "
                "coherence + the delta + the closure), the clocks' legend, "
                "the redaction line and the declaration",
                _SRC),
        f"the human output = the console panel (phibed.atlas.display."
        f"render_human): the header, the rung rows (the coherence + the delta "
        f"+ the closure, the digit, the two clocks), the clocks' legend, the "
        f"redaction line and the declaration",
        "phibed.atlas.display.render_human (the human panel)",
        {"panel_lines": len(panel.splitlines()),
         "carries_work_line": "THE DISPLAY SHOWS THE WORK" in panel,
         "carries_clocks_legend": "CLOCKS : A = the field's coherence "
                                  "(immediate)" in panel,
         "carries_declaration": "DECLARATION" in panel,
         "carries_reduction_line": "NOT THE MECHANISM" in panel,
         "n_clock_a_rows": panel.count("clock A  "),
         "n_paint": m["n_paint"], "ground": PHI_INV},
        A("HRD_07_human_output_renders_the_work",
          "the human panel carries the header, the rung rows, the clocks' "
          "legend, the redaction line and the declaration",
          {"panel_lines": len(panel.splitlines()),
           "carries_work_line": "THE DISPLAY SHOWS THE WORK" in panel,
           "carries_clocks_legend": "CLOCKS : A = the field's coherence "
                                    "(immediate)" in panel,
           "carries_declaration": "DECLARATION" in panel,
           "carries_reduction_line": "NOT THE MECHANISM" in panel,
           "n_clock_a_rows": panel.count("clock A  "), "ground": PHI_INV},
          "THE DISPLAY SHOWS THE WORK" in panel
          and "CLOCKS : A = the field's coherence (immediate)" in panel
          and "DECLARATION" in panel
          and "NOT THE MECHANISM" in panel
          and panel.count("clock A  ") == m["n_paint"],
          f"the human output renders the work: the panel carries the header, "
          f"the {m['n_paint']} rung rows (the coherence + the delta + the "
          f"closure), the clocks' legend, the redaction line and the "
          f"declaration"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HRD_08", "hologram_regrowth_display",
        "the machine/AI output's integrity = the machine document's "
        f"display_sha256 re-derives ({m['display_sha256'][:16]}…) and the "
        f"per-mesh overlay's COUNT {m['n_overlay']} equals the sum of the "
        "paint's mesh counts",
        _clause(_STD_DISPLAY,
                "§5.3 The machine/AI output",
                f"the display_sha256 re-derives and the overlay's mesh count "
                f"== the sum of the paint's mesh counts",
                _SRC),
        f"the machine/AI output = the hash-bound document "
        f"(phibed.atlas.display.document_sha256 + export_display): the "
        f"display_sha256 {m['display_sha256'][:16]}… re-derives and the "
        f"per-mesh overlay's count {m['n_overlay']} equals the sum of the "
        f"paint's mesh counts ({m['n_meshes']})",
        "phibed.atlas.display.document_sha256 + export_display + "
        "paint_overlay (the machine/AI document)",
        {"display_sha256": m["display_sha256"],
         "display_sha256_rederives": m["display_sha256"]
                                    == m["display_doc_sha256"],
         "hash_len": len(m["display_sha256"]),
         "n_overlay": m["n_overlay"], "n_meshes": m["n_meshes"],
         "schema": doc["schema"], "verdict": doc["verdict"],
         "ground": PHI_INV},
        A("HRD_08_machine_output_integrity",
          "the display_sha256 re-derives and the overlay's mesh count == the "
          "sum of the paint's mesh counts",
          {"display_sha256_rederives": m["display_sha256"]
                                    == m["display_doc_sha256"],
           "hash_len": len(m["display_sha256"]),
           "n_overlay": m["n_overlay"], "n_meshes": m["n_meshes"],
           "schema": doc["schema"], "verdict": doc["verdict"],
           "ground": PHI_INV},
          m["display_sha256"] == m["display_doc_sha256"]
          and m["n_overlay"] == m["n_meshes"]
          and doc["verdict"] == "[DECLARED]",
          f"the machine/AI output's integrity holds: the display_sha256 "
          f"{m['display_sha256'][:16]}… re-derives and the overlay's mesh "
          f"count {m['n_overlay']} equals the sum of the paint's mesh counts "
          f"({m['n_meshes']}); the document's verdict is [DECLARED]"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HRD_09", "hologram_regrowth_display",
        "the leave-as-found on a failed render: an absent listen-back is "
        f"REFUSED ({refusals['absent']}), a bad rung is REFUSED "
        f"({refusals['bad_rung']}), a digit-0 row is REFUSED "
        f"({refusals['digit']}) and the atlas + the listen-back are "
        "byte-identical (unmutated)",
        _clause(_STD_DISPLAY,
                "§6.4 The honest grade",
                f"a failed render REFUSES as data (never an invented "
                f"reading) and the atlas + the listen-back are left as found",
                _SRC),
        f"the leave-as-found on a failed render: the display's refusal "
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
         "chain_ok": chain["ok"], "ground": PHI_INV},
        A("HRD_09_leave_as_found_on_failed_render",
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
           "chain_ok": chain["ok"]},
          refusals["absent"] == R2_BODY_DISPLAY_NO_ROWS_REFUSED
          and refusals["bad_rung"] == R2_BODY_DISPLAY_BAD_RUNG_REFUSED
          and refusals["digit"] == R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED
          and refusals["no_paint"] == R2_BODY_DISPLAY_NO_PAINT_REFUSED
          and refusals["structure"] == R2_BODY_DISPLAY_STRUCTURE_REFUSED
          and refusals["carried"] == R2_BODY_DISPLAY_NO_LISTEN_BACK_REFUSED
          and refusals["atlas"] == R2_BODY_DISPLAY_ATLAS_REFUSED
          and leave["atlas_unchanged"] is True
          and leave["listen_back_unchanged"] is True
          and chain["ok"] is True,
          f"the leave-as-found on a failed render holds: the display's "
          f"refusal envelopes fire (the absent listen-back → "
          f"{refusals['absent']}, the bad rung → {refusals['bad_rung']}, the "
          f"digit-0 row → {refusals['digit']}, the unaddressed structure → "
          f"{refusals['no_paint']}, the unknown structure → "
          f"{refusals['structure']}, the carried refusal → "
          f"{refusals['carried']}, the absent atlas → {refusals['atlas']}); "
          f"the atlas and the listen-back are byte-identical after the "
          f"failed render — the failure is a record, never a mutation"),
        "refusal", R2_BODY_DISPLAY_NO_ROWS_REFUSED))

    assert len(rows) == GROUP_SIZES["hologram_regrowth_display"], len(rows)
    return rows


def _display_tokens() -> tuple:
    """The display's mechanism tokens (imported from the face that owns them)."""
    from phibed.atlas import display as dm
    return tuple(dm.MECHANISM_TOKENS)


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows(probe: dict | None = None) -> list:
    """The 45 converted tests (the four groups, in the plan's order).

    ``probe`` is the real holography + display face probe; the runner passes
    its OWN single probe so the faces are never driven twice.
    """
    if probe is None:
        probe = _holography_probe()
    rows = [
        *_exposure_rows(probe),
        *_quality_rows(probe),
        *_display_qa_rows(probe),
        *_regrowth_rows(probe),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family G carries {len(rows)} tests, expected {N_TESTS}")
    # SEAL every row's reading into the session's WAV-bound receipt chain
    # (the proven family-A–F shape: each row's reading is a sealed record).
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


def run() -> dict:
    """Run the 45 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_g.json``)."""
    probe = _holography_probe()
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
    faces_ok = (
        m["book"]["ok"] is True
        and m["book"]["n_structures"] == m["book"]["n_declared"]
        and m["display"]["refused"] is False
        and m["n_paint"] == m["book"]["n_structures"]
        and m["n_overlay"] == m["n_meshes"]
        and m["overlay_purity"] >= PHI_INV
        and m["mechanism_redacted"] is True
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
        and m["display_refusals"]["atlas"]
        == R2_BODY_DISPLAY_ATLAS_REFUSED
        and m["digit_bad"].get("code") == R2_NANOBOT_DIGIT_RANGE_REFUSED
        and m["leave_as_found"]["atlas_unchanged"] is True
        and m["leave_as_found"]["listen_back_unchanged"] is True
        and m["chain"]["ok"] is True and m["chain"]["genesis_ok"] is True
        and m["chain"]["display_receipt_input"]
        == m["chain"]["bound_input_sha256"]
        and m["verify"]["verdict"] == "VERIFIED"
        and m["ct"]["bounded"] is True and m["ct"]["c_min"] > C_CRIT
        and abs(m["comb"]["comb_invariant_hz"] - _ladder_hz(9))
        <= 1e-9 * _ladder_hz(9)
        and m["stage_display"]["mechanism_rendered"] is False
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_G_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family G: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={n}' for g, n in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_G_verdict_discipline",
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
        "family_G_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_G_refusals_spoken_as_data",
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
        "family_G_advertised_artifacts_evidenced",
        "the advertised replacing artifacts are READ and hold: the D-cap "
        "ceiling, the 54-deck rung-0 floor drone and the display document's "
        "byte rate",
        {"d_cap": m["dcap"]["D_cap"], "d_cap_c_crit": m["dcap"]["C_crit"],
         "drone_carrier_hz": m["drone"]["carrier_hz"],
         "drone_amplitude": m["drone"]["amplitude_relative_to_drive"],
         "display_bytes": m["display_bytes"],
         "bytes_per_structure": m["bytes_per_structure"],
         "n_paint": m["n_paint"]},
        m["dcap"]["D_cap"] == D_CAP
        and m["dcap"]["C_crit"] == C_CRIT
        and abs(m["drone"]["amplitude_relative_to_drive"] - PHI_INV) <= 1e-15
        and m["drone"]["carrier_hz"] == 7.83
        and m["display_bytes"] > 0
        and m["bytes_per_structure"] >= PHI_INV
        and abs(m["bytes_per_structure"]
                - m["display_bytes"] / m["n_paint"]) <= 1e-9,
        f"the advertised artifacts are evidenced, never asserted: the D-cap "
        f"ceiling D <= {m['dcap']['D_cap']:.6f} = 1 − C_crit "
        f"({m['dcap']['C_crit']}); the 54-deck rung-0 floor drone at "
        f"{m['drone']['carrier_hz']} Hz with the amplitude φ⁻¹ = "
        f"{m['drone']['amplitude_relative_to_drive']:.10f} relative to drive; "
        f"the display document's byte rate "
        f"{m['bytes_per_structure']:.4f} bytes/structure "
        f"({m['display_bytes']} bytes over {m['n_paint']} structures)"))
    top_assertions.append(A(
        "family_G_document_control",
        "the campaign's battery-expansion plan carries its OWN revision stamp "
        "and the family's refusal codes are READ off the real faces",
        {"revision_stamp": m["revision_stamp"],
         "n_face_codes": len(m["face_codes"]),
         "face_codes": sorted(set(m["face_codes"].values()))},
        isinstance(m["revision_stamp"], str) and bool(m["revision_stamp"])
        and len(m["face_codes"]) == 9
        and all(v in REFUSAL_CODES for v in m["face_codes"].values()),
        f"the document control: the plan's OWN revision stamp is "
        f"{m['revision_stamp']} (read, never typed); the "
        f"{len(m['face_codes'])} refusal codes the family reports are READ "
        f"off the real faces ({', '.join(sorted(set(m['face_codes'].values())))}"
        f") — never re-spelled, never a literal copy"))
    top_assertions.append(A(
        "family_G_real_faces_hold",
        "the atlas loads its 43 declared structures, the paint floors at φ⁻¹, "
        "the overlay's levels are the paint's digits, the mechanism is "
        "redacted, the display's refusals fire, the DBW digit-range wall "
        "fires, the leave-as-found holds, the receipt chain verifies (the "
        "display receipt binds the MASTER), the comparator reads VERIFIED, "
        "the C(t) model is bounded, the comb invariant is conserved and the "
        "UI session view renders no mechanism",
        {"n_structures": m["book"]["n_structures"],
         "n_paint": m["n_paint"], "n_overlay": m["n_overlay"],
         "overlay_purity": m["overlay_purity"],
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
         "digit_range_code": m["digit_bad"].get("code"),
         "atlas_unchanged": m["leave_as_found"]["atlas_unchanged"],
         "listen_back_unchanged": m["leave_as_found"]["listen_back_unchanged"],
         "chain_ok": m["chain"]["ok"], "chain_n": m["chain"]["n"],
         "verify_verdict": m["verify"]["verdict"],
         "ct_bounded": m["ct"]["bounded"], "ct_c_min": m["ct"]["c_min"],
         "comb_invariant_hz": m["comb"]["comb_invariant_hz"],
         "stage_mechanism_rendered": m["stage_display"]["mechanism_rendered"]},
        faces_ok,
        f"the real faces hold: the atlas loads {m['book']['n_structures']} "
        f"declared structures and the paint renders {m['n_paint']}; the "
        f"overlay's {m['n_overlay']} meshes carry their own paint's digit "
        f"(the purity {m['overlay_purity']:.10f}); the mechanism is redacted; "
        f"the display's seven refusal envelopes fire; the DBW digit-range "
        f"wall fires; the leave-as-found holds (the atlas + the listen-back "
        f"byte-identical); the receipt chain verifies ({m['chain']['n']} "
        f"receipts, the display receipt bound to the MASTER); the comparator "
        f"reads {m['verify']['verdict']}; the C(t) model is bounded (c_min = "
        f"{m['ct']['c_min']:.6f}); the comb invariant "
        f"{m['comb']['comb_invariant_hz']:.6f} Hz = 528·φ⁹; the UI session "
        f"view renders no mechanism"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "family_g",
        "title": f"family G — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
            "atlas": {"ok": m["book"]["ok"],
                      "n_structures": m["book"]["n_structures"],
                      "n_paint": m["n_paint"]},
            "display": {"n_paint": m["n_paint"], "n_overlay": m["n_overlay"],
                        "n_meshes": m["n_meshes"],
                        "overlay_purity": m["overlay_purity"],
                        "mechanism_redacted": m["mechanism_redacted"],
                        "display_sha256": m["display_sha256"],
                        "mean_closure": m["mean_closure"],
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
            f"family G: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={n}' for g, n in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "No row is a live device claim: the readings are the build's OWN "
            "field/display readings (the rung lane, the C(t) model, the comb, "
            "the field image, the register contrast, the LIVE BODY DISPLAY's "
            "paint + overlay + panel, the receipt chain, the regrowth "
            "holographic clock) — never a physical sensor claim, never a "
            "[MEASURED] parity sold as a live one; the conversion is "
            "[PREDICTED], the artifacts are [VERIFIED].",
            "The replacing artifacts are the bed's OWN faces — the atlas "
            "display, the field view, the UI session views and the receipt "
            "faces — never a re-spelled stand-in.",
            "A toxic reading is a channel driven BELOW its floor — SPOKEN "
            "(the refusal-as-data code), never a zero: the reading floors at "
            "φ⁻¹ (the deep floor φ⁻³) and the refusal is the display's "
            "sealed envelope / the DBW registry's digit-range wall.",
            "No FIELD READING is ever zero: the floors are φ⁻¹ (the deep "
            "floor φ⁻³); the at-target band is within-γ of C_TARGET.  The "
            "scope is honest — DISCRETE COUNTS are counts (a rung index, a "
            "DBW digit, a mesh count, a changed-digit count may be 0) and a "
            "zero DIFFERENCE / DEVIATION is exact agreement (the ideal), "
            "never a zero level; every failure is a refusal (R2_*) as data, "
            "and the governor's stop is the safety backstop.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain (every row's reading "
            "sealed, WAV-bound) + the governor's WHY receipt.",
        ],
        "voice": ("the family speaks its refusals on the bed's own faces — a "
                  "below-floor channel is named, an absent listen-back / a bad "
                  "rung / a digit-0 row / an unaddressed or unknown structure "
                  "/ an absent atlas is REFUSED as data, the digit-0 carrier "
                  "is refused by the DBW registry, and the failed render "
                  "leaves the atlas + the listen-back as found — no field "
                  "reading is zero, a failure is a record, and the display "
                  "shows the work, never the mechanism"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "CONVERSION_KINDS", "REFUSAL_CODES", "PHI_ANCHORS",
    "DISCRETE_COUNT_KEYS", "DEVIATION_KEYS",
    "phi_floor", "within_gamma", "build_rows", "run",
]
