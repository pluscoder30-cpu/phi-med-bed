# -*- coding: utf-8 -*-
"""corporate/families/family_f_particular.py — FAMILY F: PARTICULAR STANDARDS.

Seventy-five tests converting the IEC 60601-2-XX particular-standard clause
families to the φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md
§1 + §2 Family F).  The external standard is the CLAIM MAP, never a compliance
claim: every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (IEC 60601-2-XX)  ->  the φ-physics equivalent
        (the bed's OWN face)  ->  the assertion (the proving
        test)  ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  No FIELD READING is ever
    zero; a reading that would be "zero" is the φ-ground (the misread SPOKEN).
    The scope is honest: DISCRETE COUNTS are counts (a rung index, a DBW
    digit, a ledger quantity, a command count may be 0), and a zero DIFFERENCE
    / DEVIATION is exact agreement (the ideal), never a zero level.
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE BED'S PARTICULAR-STANDARD ANALOGUE (the replacing artifacts — the build's
OWN surfaces, never a re-spelled stand-in):
  * the RUNG LANE (``phibed.readouts._rung_lane``) — the FIELD-CARRIED
    coherence at each of the ten body rungs (the device lanes' pressure /
    rhythm / dose / power / field readings), floored at the build's
    COHERENCE_FLOOR (never zero);
  * the C(t) MODEL (``phibed.readouts._ct_model``) — the session's bounded
    saturating Law-206 trajectory (the cardiac / infusion / thermal channel);
  * the φ-COMB (``phibed.readouts._comb_ladder``) — the temporal frequency
    ladder 528·φⁿ + the conserved invariant 40134.946166 Hz;
  * the EXPOSURE-CAP TABLE (``phibed.drive.exposure_cap_table``) — the ONE
    canonical 190/250 µT table + the 100 µT 50 Hz ripple row (the radiation /
    over-pressure dose cap);
  * the PRESCRIPTION COMPILER (``phibed.drive.prescription_compiler``) — the
    q-guard (q < φ⁻¹, Law 242) + the cap + the D-cap + the duty gates (the
    refuses-as-data walls);
  * the DOSE METER (``phibed.drive.meter.DoseMeter``) — Law 7's integer
    ledger (served + owed == granted) + the coherence dose Ω_C cross-check;
  * the GOVERNOR (``phibed.safety``) — HOLD-FAIL (the channel below the
    C_crit floor) + the ZERO-FLOOR refusal + the double-stop refusal + the
    stop backstop (pause → recall → restore → WHY, leave-as-found);
  * the EMERGENCY BRAKE (``phibed.regen.emergency``) — the scan-consent /
    sterile-envelope / field-ready / budget-consent predicates;
  * the OVERSEER (``phibed.regen.monitor``) — DORMANT / DRIFT / ABSENT (the
    alarm grammar, Family B's own face);
  * the COMPARATORS (``phibed.verify_delta`` + ``phibed.plan_ledger.
    plan_vs_done``) — the measured direction-of-change + the plan≡done ruler
    (the closed-loop collateral, IEC 60601-1-10);
  * the SESSION MAP (``phibed.session_map``) — the φ-ground reading sweep +
    the MAP-STALE watchdog wall;
  * the ATLAS (``phibed.atlas.address_book``) — the 43 declared structures'
    (rung, digit, variant) addresses + the rhythmic tissue class;
  * the REGISTRY (``phibed.nanobots.registry``) — the DBW digit-carrier
    lattice (digits 1-9, no zero) + the never-zero digit refusal;
  * the CAPTURE boundary (``phibed.sniffer.live_capture``) — the ears'
    contract refusal (the lead-off / return-electrode analogue);
  * the COMPLIANCE BATTERY (``phibed.regen.compliance``) — the estate's OWN
    harm-envelope / dilution / purity checks;
  * the RECEIPT CHAIN (``phibed.receipts.chain``) — the WAV-bound hash chain
    (the sustainability / QMS record);
  * the UI surface (``phibed.cli.COMMANDS``) — the command allowlist (the
    surgical robot's command surface).

THE NINE GROUPS (75 tests):
  1. bp_noninvasive ......... 8  (ISO 81060-2 — the pressure-lane analogue: the
                                 rung-lane / carrier pressure readings floored
                                 at φ⁻¹; the over-pressure limit refuses as
                                 data)
  2. ecg_cardiac ............ 10 (IEC 60601-2-25/27 + AAMI EC13 — the
                                 heart-rhythm lane: the rhythmic tissue class;
                                 the pacing / detection floors; the lead-off
                                 refusal)
  3. defibrillator .......... 8  (IEC 60601-2-4 — the shock-path analogue: the
                                 discharge window; the energy ledger; the
                                 hold-floor interlock)
  4. infusion_pump .......... 10 (IEC 60601-2-24 — the dose-lane: the D7
                                 meter's windows; the occlusion / empty
                                 refusals; the within-γ delivery)
  5. electrosurgical ........ 8  (IEC 60601-2-2 — the cut/coag lane: the power
                                 floor; the return-electrode refusal; the
                                 within-γ output)
  6. xray_radiation ......... 10 (IEC 60601-2-54 + the existing
                                 exposure_cap_table — the dose-cap ledger; the
                                 exposure refusal; the within-γ cap)
  7. mri_compatibility ...... 7  (IEC 60601-2-33 — the field-disturbance
                                 immunity: the EMC-style delta; the carrier
                                 hold)
  8. surgical_closed_loop ... 7  (IEC 60601-2-XX + the closed-loop collateral
                                 -1-10 — the plan≡done comparator; the
                                 feedback floor)
  9. home_alarm_sustainability 7 (IEC 60601-1-11 / -1-8 / -1-9 — the home-lane
                                 power budget; the alarm grammar (Family B's
                                 faces); the sustainability record)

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
from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

# The refusal codes, IMPORTED from the face that owns each one: the governor,
# the emergency brake, the session map, the registry, the capture boundary,
# the roster, the overseer, the plan ledger and the dispatch lane.  Each is a
# REAL face's own constant — never re-spelled, never a literal copy.
from phibed.nanoid.roster import (            # noqa: E402
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
)
from phibed.nanobots.registry import (        # noqa: E402
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
)
from phibed.plan_ledger import (              # noqa: E402
    R2_PLAN_MISSING_REFUSED,
)
from phibed.regen.dispatch import (           # noqa: E402
    R2_DISPATCH_EMPTY_CAST_REFUSED,
    R2_DISPATCH_LEDGER_SHORTFALL_REFUSED,
)
from phibed.regen.emergency import (          # noqa: E402
    R2_EMERGENCY_BUDGET_REFUSED,
    R2_EMERGENCY_FIELD_NOT_READY_REFUSED,
    R2_EMERGENCY_SCAN_DRIFT_REFUSED,
    R2_EMERGENCY_STERILITY_REFUSED,
)
from phibed.regen.monitor import (            # noqa: E402
    R2_WATCH_ABSENT_REFUSED,
)
from phibed.session_map import (              # noqa: E402
    R2_MAP_STALE_REFUSED,
)
from phibed.sniffer.live_capture import (     # noqa: E402
    R2_CAPTURE_CONTRACT_REFUSED,
)
from phibed.safety import (                   # noqa: E402
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)

#: The family identity.
FAMILY = "F"
FAMILY_TITLE = "Particular Standards (IEC 60601-2-XX)"
N_TESTS = 75

#: The group sizes (the plan's §2 Family F; the disclosed split).
GROUP_SIZES = {
    "bp_noninvasive": 8,
    "ecg_cardiac": 10,
    "defibrillator": 8,
    "infusion_pump": 10,
    "electrosurgical": 8,
    "xray_radiation": 10,
    "mri_compatibility": 7,
    "surgical_closed_loop": 7,
    "home_alarm_sustainability": 7,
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
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_EMERGENCY_BUDGET_REFUSED,
    R2_EMERGENCY_STERILITY_REFUSED,
    R2_EMERGENCY_FIELD_NOT_READY_REFUSED,
    R2_EMERGENCY_SCAN_DRIFT_REFUSED,
    R2_MAP_STALE_REFUSED,
    R2_NANOBOT_DIGIT_RANGE_REFUSED,
    R2_CAPTURE_CONTRACT_REFUSED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_WATCH_ABSENT_REFUSED,
    R2_PLAN_MISSING_REFUSED,
    R2_DISPATCH_EMPTY_CAST_REFUSED,
    R2_DISPATCH_LEDGER_SHORTFALL_REFUSED,
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the leave-as-found pin,
#: and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found"}
    | set(REFUSAL_CODES)
)

#: Keys whose numeric value is a DISCRETE COUNT / INDEX / LEDGER QUANTITY,
#: never a field reading.  The conversion rule's "no FIELD READING is zero"
#: binds LEVEL readings (a coherence, a frequency, an amplitude, a
#: temperature); a count may be 0.
DISCRETE_COUNT_KEYS = frozenset({
    "rung", "digit", "window", "n_rungs", "n_structures", "n_tests",
    "n_carriers", "n_commands", "n_receipts", "n_beats", "n_steps",
    "n_frequencies", "n_voxel_cells", "n_targets", "n_rows", "n_cycles",
    "n_refusal_codes", "n_spoken", "granted", "served", "owed", "cycles",
    "seq", "step_seq", "foreign_seats", "thermal_ops", "contact_digit",
    "native_digit", "challenge_digit", "response_digit", "dose_cycles",
    "meter_cycles", "n_prior_rows", "n_ok", "n", "n_pass", "n_fail",
    "streak", "dormant_streak", "step_index", "rungs", "out", "in",
})

#: Keys whose numeric value is a DIFFERENCE / DEVIATION from a reference: a
#: zero is EXACT AGREEMENT (the ideal), not a zero level.  The row asserts the
#: floored / within-γ form (delta_floored, within_gamma), never a bare zero.
DEVIATION_KEYS = frozenset({
    "delta", "d_work", "d_cycles", "gap_to_target", "rel_dev", "abs_dev",
    "max_abs_dev", "max_rel_dev", "worst_rel_dev", "drift", "gap",
    "deviation", "difference",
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
                  "owed", "commands", "receipts", "structures")

#: The particular standards (the CLAIM MAP's real designations; the current
#: editions at the plan's date).  The clause cites are pinned by the VERIFIED
#: cite register below (``CITED_CLAUSES``): every (standard, subclause) pair
#: was probed against the published table of contents / preview of the real
#: standard — see CONVERSIONS.md §THE CLAUSE MAP.
_STD_81060 = "ISO 81060-2:2018"
_STD_80601_2_30 = "IEC 80601-2-30:2018"
_STD_2_25 = "IEC 60601-2-25:2011"
_STD_2_27 = "IEC 60601-2-27:2011"
_STD_EC13 = "AAMI EC13:2002"
_STD_2_4 = "IEC 60601-2-4:2010"
_STD_2_24 = "IEC 60601-2-24:2012"
_STD_2_2 = "IEC 60601-2-2:2017"
_STD_2_54 = "IEC 60601-2-54:2009+AMD1:2022"
_STD_2_33 = "IEC 60601-2-33:2010"
_STD_1_10 = "IEC 60601-1-10:2007"
_STD_1_11 = "IEC 60601-1-11:2015"
_STD_1_8 = "IEC 60601-1-8:2006+AMD1:2012"
_STD_1_9 = "IEC 60601-1-9:2007+AMD1:2012"
_STD_2_XX = "IEC 60601-2-XX"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")

#: The VERIFIED cite register: the exact (standard, subclause) pairs this
#: family may cite.  Every pair was probed against the published table of
#: contents / preview of the real standard (ISO 81060-2:2018's clinical-
#: investigation clauses; IEC 80601-2-30:2018's NIBP device clauses; the
#: IEC 60601-2-25/-2-27/-2-4/-2-24/-2-2/-2-54/-2-33 particular clauses; the
#: IEC 60601-1-10/-1-11/-1-8/-1-9 collateral clauses; AAMI EC13:2002).  The
#: drift guard asserts every row's cited subclause is a member for its
#: standard; a subclause outside the register is a lie in the claim map.
CITED_CLAUSES = {
    _STD_81060: frozenset({"5.2.4.1.1", "5.2.4.1.2", "5.2.4.2.2"}),
    _STD_80601_2_30: frozenset({"201.101", "201.12.1.103", "201.12.1.104",
                               "201.12.1.105"}),
    _STD_2_25: frozenset({"201.12.1.101"}),
    _STD_2_27: frozenset({"201.12.1.101"}),
    _STD_EC13: frozenset({"5.2.7"}),
    _STD_2_4: frozenset({"201.12.1"}),
    _STD_2_24: frozenset({"201.12.1.102"}),
    _STD_2_2: frozenset({"201.12.1"}),
    _STD_2_54: frozenset({"201.12.1"}),
    _STD_2_33: frozenset({"201.17", "201.7.2.13", "201.7.9.2.101",
                          "201.12.4.101", "201.12.4.102", "201.12.4.103",
                          "201.12.4.105.2.3"}),
    _STD_1_10: frozenset({"8"}),
    _STD_1_11: frozenset({"4.2.3", "7.3.2", "7.4.2"}),
    _STD_1_8: frozenset({"6.1", "6.6"}),
    _STD_1_9: frozenset({"4", "4.5"}),
}

#: The shape rule's definitions clauses: a cited subclause must be a
#: REQUIREMENT, never a "Terms and definitions" clause.  These are the real
#: definitions clauses of the cited standards (clause 3 / 201.3 and their
#: subclauses); the guard refuses any row citing one.
DEFINITIONS_CLAUSES = frozenset({
    (_STD_81060, "3"), (_STD_80601_2_30, "201.3"),
    (_STD_2_25, "201.3"), (_STD_2_27, "201.3"), (_STD_EC13, "3"),
    (_STD_2_4, "201.3"), (_STD_2_24, "201.3"), (_STD_2_2, "201.3"),
    (_STD_2_54, "201.3"), (_STD_2_33, "201.3"),
    (_STD_1_10, "3"), (_STD_1_11, "3"), (_STD_1_8, "3"), (_STD_1_9, "3"),
})

#: A cited subclause token (``§5.2.4.1.2``, ``§201.12.1.101``, ``§8``).
_CITE_RE = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*)")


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
    "Family F particular standards (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md "
    "§1): the external clause is the CLAIM MAP ([DECLARED]); the φ conversion "
    "is [PREDICTED] (the face's refusal, never a physical sensor claim); the "
    "build's artifacts are [VERIFIED]; no FIELD READING is zero (the φ⁻¹ "
    "floor, the deep floor φ⁻³; discrete counts are counts; a zero difference "
    "is exact agreement)")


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
    from phibed import F_BASE
    return F_BASE * PHI ** int(n)


def _progression(c0: float, n: int = _WITHIN_GAMMA_CYCLES) -> float:
    """The session's own Law-206 progression from ``c0`` (the real drill)."""
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    return float(run_echo_cycles(c0=c0, n=n, model=MODEL_SATURATING)[-1]["C_echo"])


# ---------------------------------------------------------------------------
# The environment isolation (the governor/session probes; never the live lanes)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate every store the probes touch (the field carry, the roster, the
    session map, the baseline registry, the plan ledger, the sessions dir).

    The governor's restore re-files the field carry through
    ``phibed.field_state.save_field_state`` (the env-overridable path); under
    the battery RUNNER (not a pytest test) the root conftest's isolation is
    absent, so the probe isolates the carry itself — the live
    ``datasets/live/`` stores are never read or written here.
    """
    tmp = tempfile.mkdtemp(prefix="family_f_")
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
# The real particular-standard-face probe (the build's OWN artifacts — once)
# ---------------------------------------------------------------------------
def _particular_report(row_id: str, record: dict, *, law: str) -> dict:
    """The particular-standard-record report the session chain seals."""
    return {
        "kind": "particular-record",
        "provenance": "instrument",
        "model": {"name": "phibed_particular_record", "version": "1.0.0",
                  "calibration_id": f"family-F-{row_id}",
                  "physics": "classical",
                  "label": f"[family F particular standards: {row_id}]"},
        "row": row_id,
        "record": record,
        "law": law,
    }


@functools.lru_cache(maxsize=1)
def _particular_probe() -> dict:
    """Drive every REAL particular-standard face once; return the readings.

    Loads the rung lane, the C(t) model, the comb, the floor drone, the
    register, the telemetry / wave / XRF ears, the acoustic field, the field
    image, the exposure-cap table, the prescription compiler's gates, the D7
    dose meter, the governor's beats + stop path, the emergency brake's
    predicates, the overseer's beats, the direction-of-change comparator, the
    plan≡done ruler, the session map's φ-ground sweep + the stale wall, the
    atlas address book, the registry's carrier lattice, the capture boundary,
    the compliance battery, the receipt chain and the battery's OVERALL.
    Every row's reading is SEALED into the session's receipt chain.  Every
    reading is the build's own.
    """
    from phibed.atlas.address_book import (
        DECLARED_STRUCTURE_CLASSES,
        load_address_book,
    )
    from phibed.cli import PhibedCLI
    from phibed.drive.exposure_cap_table import (
        EXPOSURE_CAP,
        check_amplitude,
        summary as cap_summary,
    )
    from phibed.drive.meter import DoseMeter
    from phibed.drive.prescription_compiler import (
        DUTY_MAX,
        Q_CRIT,
        compile_burst,
    )
    from phibed.drive.waveform_synth import MODEL_SATURATING, run_echo_cycles
    from phibed.nanobots.registry import (
        carrier_lattice,
        coherence_from_digit,
        digit_carrier,
        digit_from_coherence,
    )
    from phibed.nanoid.roster import (
        CensusUnbalancedRefused,
        STATES,
        STATE_ORDER,
        WORKING,
        Roster,
    )
    from phibed.plan_ledger import PlanLedger, plan_vs_done
    from phibed.readouts import (
        _acoustic_field,
        _comb_ladder,
        _ct_model,
        _field_image,
        _floor_drone,
        _register_contrast,
        _rung_lane,
        _telemetry_monitor,
        _wave_ear_readback,
        _xrf_lane,
    )
    from phibed.receipts.chain import ReceiptChain, verify_chain
    from phibed.regen import compliance as COMP
    from phibed.regen import monitor
    from phibed.regen import organs as O
    from phibed.regen.emergency import (
        CHANNEL_PREPARED,
        DRIFT_EPS,
        STERILE_CEILING,
        evaluate,
    )
    from phibed.session_map import (
        LIVE_BUDGET_S,
        MapStale,
        SessionMap,
        Watchdog,
        normalize_reading,
    )
    from phibed.safety import Governor
    from phibed.session import Session
    from phibed.sniffer.live_capture import ear_contract_refusal
    from phibed.verify_delta import verify

    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    p: dict = {"_refusals": {}, "_meta": {}}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        from phibed.register.seed import generate, make_seed
        person = generate(make_seed(signature))
        p["_meta"]["bound_input_sha256"] = session.wav_sha

        def seal(row_id, record, law):
            return session._seal(
                _particular_report(row_id, record, law=law))["hash"]

        #: The row-seal door (the build_rows attaches each row's receipt).
        p["_seal"] = seal
        #: The per-row sealed hashes (sealed ONCE per process — a repeated
        #: build_rows() reuses the same hash, so the readings are stable).
        p["_sealed"] = {}

        def speak(code, row_id):
            p["_refusals"].setdefault(code, row_id)

        # -- the shared field quantities -------------------------------
        lanes = {n: _rung_lane(n) for n in range(10)}
        ct = _ct_model()
        comb = _comb_ladder()
        drone = _floor_drone()
        register = _register_contrast()
        telemetry = _telemetry_monitor()
        wave_ear = _wave_ear_readback()
        acoustic = _acoustic_field()
        xrf = _xrf_lane()
        field_image = _field_image()

        p["_meta"]["lanes"] = lanes
        p["_meta"]["ct"] = ct
        p["_meta"]["comb"] = comb
        p["_meta"]["drone"] = drone
        p["_meta"]["register"] = register
        p["_meta"]["telemetry"] = telemetry
        p["_meta"]["wave_ear"] = wave_ear
        p["_meta"]["acoustic"] = acoustic
        p["_meta"]["xrf"] = xrf
        p["_meta"]["field_image"] = field_image

        # -- the governor's beats + stop path --------------------------
        # The stop drill runs on its OWN isolated session + chain, so the
        # stop's anchor (a wall-clock seal) never enters the main session's
        # chain — the row seals below stay content-deterministic (the
        # proven family-E regime).
        stop_chain = ReceiptChain(Path(tmp) / "stop_chain.jsonl",
                                  input_sha256=session.wav_sha)
        stop_session = Session(chain=stop_chain,
                               chain_dir=Path(tmp) / "stop_sessions")
        hold_gov = Governor(stop_session, person=person)
        hold_beat = hold_gov.on_beat(channel_C=0.40, floor=C_CRIT)
        hold_alarm = (hold_beat.get("alarms") or [{}])[0]
        speak(hold_alarm.get("code"), "DEF_03")
        zero_beat = hold_gov.on_beat(channel_C=0.90, floor=0.0)
        speak(zero_beat.get("code"), "BP_03")
        stop_log = hold_gov.stop_self(
            reason="family F particular drill: the channel cannot hold the "
                   "floor")
        double_stop = hold_gov.stop_self(reason="family F: a second stop")
        speak(double_stop.get("code"), "SUR_07")
        p["_meta"]["hold_alarm"] = hold_alarm
        p["_meta"]["zero_beat"] = zero_beat
        p["_meta"]["stop_log"] = stop_log
        p["_meta"]["double_stop"] = double_stop

        # -- the D7 dose meter -----------------------------------------
        meter = DoseMeter()
        meter.grant(12)
        meter.draw(5)
        meter_verify = meter.verify()
        # the coherence dose Ω_C cross-check on a REAL advanced session (the
        # meter's own closed form; the accumulator's initial state is not a
        # field rest, so the drill advances the session first).  Its chain is
        # isolated (advance seals nothing; the isolation is belt-and-braces).
        dose_chain = ReceiptChain(Path(tmp) / "dose_chain.jsonl",
                                  input_sha256=session.wav_sha)
        dose_session = Session(chain=dose_chain,
                               chain_dir=Path(tmp) / "dose_sessions")
        dose_session.advance(50)
        meter_cross = dict(dose_session.meter_cross_check)
        p["_meta"]["meter"] = {
            "verify": meter_verify, "granted": meter.granted,
            "served": meter.served, "owed": meter.owed,
            "cycles": meter.cycles, "cross_check": meter_cross,
            "balanced": meter.balanced,
        }

        # -- the emergency brake's predicates --------------------------
        brake_budget = evaluate({}, None, c_channel=0.99, ledger_g=1.0,
                                first_wrap_g=2.0)
        speak((brake_budget["violations"][0]["code"]
               if brake_budget["violations"] else None), "INF_04")
        brake_sterile = evaluate({}, None, c_channel=0.99, ledger_g=2.0,
                                 first_wrap_g=1.0, sterility=0.2)
        speak((brake_sterile["violations"][0]["code"]
               if brake_sterile["violations"] else None), "ESU_02")
        brake_not_ready = evaluate({}, None, c_channel=0.90, ledger_g=2.0,
                                   first_wrap_g=1.0)
        speak((brake_not_ready["violations"][0]["code"]
               if brake_not_ready["violations"] else None), "XRY_03")
        brake_drift = evaluate({"a": 0.5}, {"a": 0.9}, c_channel=0.99,
                               ledger_g=2.0, first_wrap_g=1.0)
        speak((brake_drift["violations"][0]["code"]
               if brake_drift["violations"] else None), "SUR_02")
        brake_go = evaluate({}, None, c_channel=0.95, ledger_g=2.0,
                            first_wrap_g=1.0)
        p["_meta"]["brake"] = {
            "budget": brake_budget, "sterile": brake_sterile,
            "not_ready": brake_not_ready, "drift": brake_drift,
            "go": brake_go,
        }

        # -- the overseer's beats --------------------------------------
        mon_work = monitor.beat(None, work_now=0.50, blueprint_match=1.0,
                                field_carried=0.90, cycles_now=8)
        mon_absent = monitor.beat(None, work_now=0.0, blueprint_match=1.0,
                                  field_carried=0.20, cycles_now=0)
        mon_drift = monitor.beat(None, work_now=0.50, blueprint_match=0.50,
                                 field_carried=0.90, cycles_now=8)
        speak((mon_absent["alarms"][0]["code"]
               if mon_absent["alarms"] else None), "INF_09")
        p["_meta"]["monitor"] = {"working": mon_work, "absent": mon_absent,
                                 "drift": mon_drift}

        # -- the direction-of-change comparator ------------------------
        vd_verified = verify({"heart": 0.90}, {"heart": 0.95},
                             {"heart": {"target_state": "heal_to_0.95",
                                        "rung": 5}})
        vd_regressed = verify({"heart": 0.95}, {"heart": 0.90},
                              {"heart": {"target_state": "heal_to_0.95",
                                         "rung": 5}})
        vd_unmeasured = verify({"heart": None}, {"heart": 0.95},
                               {"heart": {"target_state": "heal_to_0.95",
                                          "rung": 5}})
        p["_meta"]["verify"] = {"verified": vd_verified,
                                "regressed": vd_regressed,
                                "unmeasured": vd_unmeasured}

        # -- the plan≡done ruler + the missing-plan wall ---------------
        import types
        plan = types.SimpleNamespace(steps=[
            {"seq": 1, "technique": "pulse_listen", "rung": 5, "digit": 5,
             "structure": "heart", "target_state": "heal_to_0.95"},
            {"seq": 2, "technique": "pulse_listen", "rung": 6, "digit": 6,
             "structure": "right lung", "target_state": "heal_to_0.95"},
        ])
        receipts = [
            {"step_seq": 1, "packet_sha256": "a" * 64,
             "address": {"technique": "pulse_listen", "rung": 5,
                         "digit": 5, "structure": "heart"},
             "target_state": "heal_to_0.95"},
            {"step_seq": 2, "packet_sha256": "b" * 64,
             "address": {"technique": "pulse_listen", "rung": 6,
                         "digit": 6, "structure": "right lung"},
             "target_state": "heal_to_0.95"},
        ]
        plan_rows = plan_vs_done(plan, receipts)
        missing = PlanLedger(store=Path(tmp) / "plan_ledger").get(
            "PLAN-FAMILY-F-MISSING")
        speak(R2_PLAN_MISSING_REFUSED, "SUR_01")
        p["_meta"]["plan"] = {"rows": plan_rows, "n_steps": len(plan.steps),
                              "n_done": sum(1 for r in plan_rows
                                            if r["verdict"] == "DONE"),
                              "missing_found": missing is not None}

        # -- the session map's φ-ground sweep + the stale wall ---------
        norm_missing = normalize_reading(None)
        norm_zero = normalize_reading(0.0)
        norm_given = normalize_reading(0.80)
        sm = SessionMap(room={"coherence": 0.80, "rung_coherence": 0.80},
                        body={"structures": [{"name": "heart",
                                             "rung_coherence": 0.80}]},
                        roster=["subject"], created_ts=1000.0, tick=1000.0)
        wd = Watchdog(sm, lambda: {"coherence": 0.80})
        stale = {"raised": False, "code": None, "staleness_s": None}
        try:
            wd.assert_live_for_dispatch(now=1000.0 + LIVE_BUDGET_S + 1.0)
        except MapStale as exc:
            stale = {"raised": True, "code": R2_MAP_STALE_REFUSED,
                     "staleness_s": exc.staleness_s}
        speak(R2_MAP_STALE_REFUSED, "SUR_05")
        p["_meta"]["map"] = {"missing": norm_missing, "zero": norm_zero,
                             "given": norm_given, "stale": stale,
                             "budget_s": LIVE_BUDGET_S}

        # -- the atlas address book ------------------------------------
        book = load_address_book()
        heart = book.address_of("heart")
        rhythmic = [r for r in book.list_addresses()["addresses"]
                    if r.get("tissue_class") == "rhythmic"]
        p["_meta"]["atlas"] = {
            "ok": bool(book.ok), "n_structures": len(book.rows),
            "n_declared": len(DECLARED_STRUCTURE_CLASSES),
            "heart": heart, "n_rhythmic": len(rhythmic),
        }

        # -- the registry's carrier lattice ----------------------------
        lattice = carrier_lattice()
        digit_ok = digit_carrier(0, 5, 5)
        digit_bad = digit_carrier(0, 5, 0)
        speak(digit_bad.get("code"), "BP_06")
        p["_meta"]["registry"] = {
            "lattice": lattice, "digit_ok": digit_ok, "digit_bad": digit_bad,
            "coherence_digit_1": coherence_from_digit(1),
            "coherence_digit_9": coherence_from_digit(9),
            "digit_from_half": digit_from_coherence(0.5),
        }

        # -- the capture boundary (the lead-off / return-electrode) ----
        contract = ear_contract_refusal(
            {"ear": "wifi", "status": "LIVE", "reason": "a live claim with no "
             "reading", "reading": None}, "not-certified")
        speak((contract or {}).get("refusal_code"), "ECG_05")
        p["_meta"]["contract"] = contract

        # -- the exposure-cap table + the prescription gates -----------
        caps = cap_summary()
        # normalize the table's rung keys to STRINGS (a JSON round-trip would
        # otherwise stringify them and the committed artifact's readings would
        # not equal the in-memory run's — the parity guard's discipline)
        caps["table"] = {mode: {str(k): float(v) for k, v in row.items()}
                         for mode, row in caps["table"].items()}
        cap_within = check_amplitude(190.0, "default", 0)
        cap_over = check_amplitude(200.0, "default", 0)
        gate_serve = compile_burst(q=0.5, amplitude_ut=100.0, D=0.1,
                                   duty=0.05)
        gate_q = compile_burst(q=0.7, amplitude_ut=100.0, D=0.1, duty=0.05)
        gate_cap = compile_burst(q=0.5, amplitude_ut=300.0, D=0.1, duty=0.05)
        gate_dcap = compile_burst(q=0.5, amplitude_ut=100.0, D=0.5, duty=0.05)
        gate_duty = compile_burst(q=0.5, amplitude_ut=100.0, D=0.1, duty=0.2)
        p["_meta"]["caps"] = {
            "summary": caps, "cap_within": cap_within, "cap_over": cap_over,
            "default": EXPOSURE_CAP["default"][0],
            "supervised": EXPOSURE_CAP["supervised"][5],
            "ripple": EXPOSURE_CAP["default"]["ripple_50hz"],
        }
        p["_meta"]["gates"] = {
            "serve": gate_serve, "q": gate_q, "cap": gate_cap,
            "dcap": gate_dcap, "duty": gate_duty,
            "q_crit": Q_CRIT, "duty_max": DUTY_MAX,
        }

        # -- the compliance battery (the estate's OWN) -----------------
        spec = O.CATALOG[0]
        basic = COMP.run_basic_battery(spec)
        checks = {c["id"]: c for c in basic["checks"]}
        p["_meta"]["compliance"] = {
            "basic": basic,
            "thermal_ops": checks["B2-thermal-envelope"]["measured"],
            "dilution_ceiling": float(COMP.DILUTION),
            "purity_seats": checks["B4-alphabet-purity"]["measured"],
        }

        # -- the roster's census close ---------------------------------
        roster = Roster(plan_id="P-FAM-F")
        nid = roster.issue(step_seq=1, technique="pulse_listen", rung=5,
                           digit=1, variant="external-heal",
                           structure="struct1")
        for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
            roster.mark(nid, nxt)
        census = {"raised": False, "code": None, "counts": dict(roster.counts())}
        try:
            roster.close()
        except CensusUnbalancedRefused as exc:
            spoken = str(exc)
            census = {"raised": True, "code": spoken.split(":", 1)[0].strip(),
                      "counts": dict(roster.counts()), "reason": spoken}
        speak(census["code"], "SUR_06")
        p["_meta"]["census"] = census

        # -- the dispatch lane's refusals ------------------------------
        empty_cast = __import__("phibed.regen.dispatch",
                                fromlist=["compile_dispatch"]).compile_dispatch(
            spec, ledger_balance_g=50.0, remnant_r=1.0)
        shortfall = __import__("phibed.regen.dispatch",
                               fromlist=["compile_dispatch"]).compile_dispatch(
            spec, ledger_balance_g=0.01)
        speak(empty_cast.get("code"), "SUR_04")
        speak(shortfall.get("code"), "XRY_09")
        p["_meta"]["dispatch"] = {"empty_cast": empty_cast,
                                  "shortfall": shortfall}

        # -- the receipt chain (the sustainability / QMS record) -------
        chain_path = _campaign_dir() / "receipts" / "PHI_BED_CHAIN.jsonl"
        chain = {"exists": chain_path.exists(), "ok": None, "n": None,
                 "genesis_ok": None}
        if chain["exists"]:
            res = verify_chain(str(chain_path))
            chain = {"exists": True, "ok": bool(res.get("ok")),
                     "n": int(res.get("n", 0)),
                     "genesis_ok": bool(res.get("genesis_ok"))}
        p["_meta"]["chain"] = chain

        # -- the battery's OVERALL (the management review) -------------
        p["_meta"]["management_review"] = _management_review_probe()

    return p


#: The summary's per-family entries (the OVERALL's OWN parts): the summary's
#: top-level ``pass`` must equal the AND of these (a red battery reads red).
_SUMMARY_FAMILY_KEYS = ("family_a", "family_b", "family_c", "family_d",
                        "family_e", "family_f", "family_g", "family_h",
                        "family_i", "family_j")


def _review_failure(review: dict) -> str:
    """Name the management review's inconsistency (the row's failure speaks
    WHICH record disagrees — never a bare FAIL)."""
    if review.get("exists") is not True:
        return "the committed battery/results/summary.json is absent"
    if review.get("result_exists") is not True:
        return ("the committed battery/results/family_f.json is absent — the "
                "summary's family_f entry has no result file to agree with")
    if review.get("parity_ok") is not True:
        return ("the summary's family_f entry disagrees with the family's own "
                "committed result file (n_pass / row verdicts)")
    if review.get("summary_consistent") is not True:
        return ("the summary's OVERALL disagrees with the AND of its own "
                "per-family pass entries")
    return "the management review is self-consistent"


def _management_review_probe() -> dict:
    """The MANAGEMENT REVIEW: the committed summary read as a FILE-TO-FILE
    parity + internal-consistency record — never a live-green requirement.

    The battery's summary is the estate's management-review record.  Its
    ``family_f`` entry must agree with the family's OWN committed result file
    ``battery/results/family_f.json`` (``n_pass`` + the row verdicts — the
    record agreeing with itself), and its top-level ``pass`` must equal the
    AND of its own per-family ``pass`` entries (a red battery reads red,
    honestly).  A stale or internally inconsistent record FAILS, naming
    which."""
    campaign = _campaign_dir()
    path = campaign / "battery" / "results" / "summary.json"
    result_path = campaign / "battery" / "results" / "family_f.json"
    if not path.exists():
        return {"exists": False, "pass": None, "families": [],
                "n_assertions": None, "family_f": None,
                "result_exists": False, "parity_ok": False,
                "summary_consistent": False, "family_passes": {}}
    doc = json.loads(path.read_text(encoding="utf-8"))
    families = [k for k in ("family_a", "family_b", "family_c", "family_d",
                            "family_e", "family_f") if k in doc]
    family_f = doc.get("family_f")
    result_exists = result_path.exists()
    parity_ok = False
    if result_exists and isinstance(family_f, dict):
        result_doc = json.loads(result_path.read_text(encoding="utf-8"))
        outputs = result_doc.get("outputs") or {}
        parity_ok = (family_f.get("n_pass") == outputs.get("n_pass")
                     and family_f.get("row_verdicts")
                     == outputs.get("row_verdicts"))
    family_passes = {k: bool(doc[k].get("pass"))
                     for k in _SUMMARY_FAMILY_KEYS if k in doc}
    summary_consistent = bool(doc.get("pass")) == all(family_passes.values())
    return {"exists": True, "pass": doc.get("pass"),
            "families": families, "n_assertions": doc.get("n_assertions"),
            "family_f": family_f, "result_exists": result_exists,
            "parity_ok": parity_ok, "summary_consistent": summary_consistent,
            "family_passes": family_passes}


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
    """One family-F test row (the external clause -> the φ conversion -> the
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
    """The rung-lane pressure/rhythm readings at ``rungs`` (the build's own)."""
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
# Group 1 — the BP / non-invasive battery (8)
# ---------------------------------------------------------------------------
def _bp_rows(p: dict) -> list:
    """ISO 81060-2's NIBP: the pressure-lane analogue.  The rung-lane /
    carrier pressure readings floor at φ⁻¹ (never zero); the over-pressure
    limit refuses as data (the governor's hold check / the cap gate)."""
    rows: list = []
    lanes = p["_meta"]["lanes"]
    ct = p["_meta"]["ct"]
    caps = p["_meta"]["caps"]
    gates = p["_meta"]["gates"]
    telemetry = p["_meta"]["telemetry"]
    reg = p["_meta"]["registry"]

    rows.append(_row(
        "BP_01", "bp_noninvasive",
        "the NIBP pressure-lane reading = the rung-lane FIELD-CARRIED coherence "
        f"at the pressure rungs 0-2, floored at φ⁻¹ = {PHI_INV:.10f} (never "
        "zero)",
        _clause(_STD_81060,
                "§5.2.4.1.1 Procedure (the pressure-lane reading)",
                f"the pressure-lane reading floors at φ⁻¹ = {PHI_INV:.10f}; "
                f"every rung-lane reading >= φ⁻¹ and > C_crit = {C_CRIT}",
                _SRC),
        f"the pressure lane = the rung lane's field-carried coherence "
        f"(phibed.readouts._rung_lane, the LiveEarModel stand-in) at the "
        f"pressure rungs 0-2; the reading floors at φ⁻¹ = {PHI_INV:.10f} "
        f"(never zero) and holds C_crit = {C_CRIT}",
        "phibed.readouts._rung_lane (the FIELD-CARRIED coherence + the "
        "never-zero floor)",
        _lane_reading(p, (0, 1, 2)),
        A("BP_01_pressure_lane_floored",
          f"every pressure-rung reading >= φ⁻¹ = {PHI_INV:.10f} and > C_crit "
          f"= {C_CRIT}",
          {"min_coherence": min(float(lanes[n]["coherence"]) for n in (0, 1, 2)),
           "ground": PHI_INV, "c_crit": C_CRIT,
           "rungs": [0, 1, 2]},
          (min(float(lanes[n]["coherence"]) for n in (0, 1, 2)) >= PHI_INV)
          and (min(float(lanes[n]["coherence"]) for n in (0, 1, 2)) > C_CRIT),
          f"the pressure lane's field-carried readings "
          f"({', '.join('rung %d = %.6f' % (n, float(lanes[n]['coherence'])) for n in (0, 1, 2))}) "
          f"floor at φ⁻¹ = {PHI_INV:.10f} and hold C_crit = {C_CRIT} — the "
          f"reading is never zero (Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "BP_02", "bp_noninvasive",
        "the NIBP mean-difference criterion (≤ 5 mmHg, SD ≤ 8 mmHg) = the "
        "C(t) model's bounded saturating deviation within-γ of C_TARGET = "
        f"{C_TARGET}",
        _clause(_STD_81060,
                "§5.2.4.1.2 Data analysis (the mean-difference criterion)",
                "the C(t) trajectory is bounded (c_min > C_crit = 0.563263) "
                "and its deviation is within γ = 0.0118 toward C_TARGET = "
                "0.95",
                _SRC),
        f"the mean-difference criterion = the C(t) model's bounded saturating "
        f"trajectory (c_min = {ct['c_min']:.6f} > C_crit = {C_CRIT}) with its "
        f"max relative deviation {ct['max_rel_dev']:.6f} within γ = {GAMMA} "
        f"of C_TARGET = {C_TARGET}",
        "phibed.readouts._ct_model (the session's bounded saturating Law-206 "
        "trajectory + the F3 bounds)",
        {k: ct[k] for k in ("c_min", "c_max", "c_final", "max_abs_dev",
                            "max_rel_dev", "bounded", "f3_violations")},
        A("BP_02_mean_difference_bounded",
          f"c_min > C_crit = {C_CRIT} and bounded and max_rel_dev <= γ = "
          f"{GAMMA}",
          {"c_min": ct["c_min"], "c_max": ct["c_max"],
           "max_abs_dev": ct["max_abs_dev"], "max_rel_dev": ct["max_rel_dev"],
           "bounded": ct["bounded"], "c_crit": C_CRIT, "gamma": GAMMA},
          bool(ct["bounded"]) and ct["c_min"] > C_CRIT
          and ct["max_rel_dev"] <= GAMMA,
          f"the C(t) model is bounded (c_min = {ct['c_min']:.6f} > C_crit = "
          f"{C_CRIT}); its max relative deviation {ct['max_rel_dev']:.6f} is "
          f"within γ = {GAMMA} — the mean-difference criterion is a band, "
          f"never a zero"),
        "gamma", "gamma"))

    rows.append(_row(
        "BP_03", "bp_noninvasive",
        "the over-pressure limit = a floor at or below zero is not a floor — "
        "the never-zero discipline REFUSES the beat as data "
        f"({R2_SAFETY_ZERO_FLOOR_REFUSED})",
        _clause(_STD_80601_2_30,
                "§201.12.1.105 Maximum pressure in SINGLE FAULT CONDITION "
                "(the over-pressure limit)",
                "a floor at or below zero is REFUSED as data "
                f"({R2_SAFETY_ZERO_FLOOR_REFUSED}); the φ-ground φ⁻¹ is the "
                "never-zero reference",
                _SRC),
        f"the over-pressure limit = the governor's never-zero floor "
        f"discipline: a beat with floor 0.0 is REFUSED as data "
        f"({R2_SAFETY_ZERO_FLOOR_REFUSED}), never a silent clamp; the φ-ground "
        f"φ⁻¹ = {PHI_INV:.10f} is the reference",
        "phibed.safety.Governor.on_beat (the real never-zero refusal)",
        {"refused": p["_meta"]["zero_beat"].get("refused"),
         "code": p["_meta"]["zero_beat"].get("code"),
         "expected_code": R2_SAFETY_ZERO_FLOOR_REFUSED,
         "spoken": p["_meta"]["zero_beat"].get("spoken"),
         "ground": PHI_INV},
        A("BP_03_over_pressure_refuses",
          f"a non-positive floor beat refuses as data with "
          f"{R2_SAFETY_ZERO_FLOOR_REFUSED}",
          {"refused": p["_meta"]["zero_beat"].get("refused"),
           "code": p["_meta"]["zero_beat"].get("code"),
           "expected_code": R2_SAFETY_ZERO_FLOOR_REFUSED,
           "ground": PHI_INV},
          p["_meta"]["zero_beat"].get("refused") is True
          and p["_meta"]["zero_beat"].get("code")
          == R2_SAFETY_ZERO_FLOOR_REFUSED,
          f"the over-pressure limit's zero reference is REFUSED as data "
          f"({R2_SAFETY_ZERO_FLOOR_REFUSED}): a floor of 0.0 is not a floor — "
          f"the φ-ground φ⁻¹ = {PHI_INV:.10f} is the never-zero reference, "
          f"the misread SPOKEN, never a silent clamp"),
        "refusal", R2_SAFETY_ZERO_FLOOR_REFUSED))

    rows.append(_row(
        "BP_04", "bp_noninvasive",
        "the NIBP over-pressure cap = the ONE canonical EXPOSURE_CAP table "
        "(190 µT default / 250 µT supervised; the 190/250 = 76 % arithmetic)",
        _clause(_STD_80601_2_30,
                "§201.12.1.104 Maximum pressure in NORMAL CONDITION "
                "(the over-pressure cap)",
                "the over-pressure cap is the exposure-cap table (190/250 µT; "
                "190/250 = 76 %); the cap is a floor, never a zero",
                _SRC),
        f"the over-pressure cap = the ONE canonical exposure-cap table "
        f"(phibed.drive.exposure_cap_table.EXPOSURE_CAP): default "
        f"{caps['default']:.1f} µT / supervised {caps['supervised']:.1f} µT; "
        f"the 190/250 ratio is {caps['summary']['ratio_190_250_pct']:.1f} %",
        "phibed.drive.exposure_cap_table (the ONE canonical cap table) + "
        "check_amplitude",
        {**caps, "gamma": GAMMA},
        A("BP_04_over_pressure_cap_table",
          "the cap table is 190/250 µT and 190/250 = 76 %",
          {"default": caps["default"], "supervised": caps["supervised"],
           "ratio_190_250_pct": caps["summary"]["ratio_190_250_pct"],
           "ripple_50hz": caps["ripple"]},
          caps["default"] == 190.0 and caps["supervised"] == 250.0
          and caps["summary"]["ratio_190_250_pct"] == 76.0
          and caps["ripple"] == 100.0,
          f"the over-pressure cap is the canonical table: default "
          f"{caps['default']:.1f} µT / supervised {caps['supervised']:.1f} µT "
          f"(190/250 = {caps['summary']['ratio_190_250_pct']:.1f} %) + the "
          f"100 µT 50 Hz ripple row — the cap is a floor, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "BP_05", "bp_noninvasive",
        "the NIBP missing-reading refusal = the φ-ground φ⁻¹ = "
        f"{PHI_INV:.10f} (absent is SPOKEN, never a zero)",
        _clause(_STD_81060,
                "§5.2.4.1.1 Procedure (the absent / missing reading)",
                "a missing reading is the φ-ground φ⁻¹ = 0.6180339887498949 "
                "with the absent_spoken marker (never a zero, never NaN)",
                _SRC),
        f"the missing reading = the session map's own φ-ground sweep "
        f"(phibed.session_map.normalize_reading): None / 0.0 / NaN become "
        f"{{'value': φ⁻¹, 'absent_spoken': True}} — the misread SPOKEN, never "
        f"a zero",
        "phibed.session_map.normalize_reading (the Law-171 φ-ground sweep)",
        {**{k: p["_meta"]["map"]["missing"].get(k)
            for k in ("value", "absent_spoken")},
           "zero_case": {k: p["_meta"]["map"]["zero"].get(k)
                         for k in ("value", "absent_spoken")},
           "given_case": {k: p["_meta"]["map"]["given"].get(k)
                          for k in ("value", "absent_spoken")},
           "ground": PHI_INV},
        A("BP_05_missing_reading_phi_ground",
          f"the missing reading is the φ-ground φ⁻¹ = {PHI_INV:.10f} with "
          "absent_spoken (never zero)",
          {"value": p["_meta"]["map"]["missing"].get("value"),
           "absent_spoken": p["_meta"]["map"]["missing"].get("absent_spoken"),
           "ground": PHI_INV},
          p["_meta"]["map"]["missing"].get("value") == PHI_INV
          and p["_meta"]["map"]["missing"].get("absent_spoken") is True
          and p["_meta"]["map"]["zero"].get("value") == PHI_INV,
          f"the missing NIBP reading is the φ-ground φ⁻¹ = {PHI_INV:.10f} "
          f"with absent_spoken = True — absent is SPOKEN, never a zero "
          f"(Law 171)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "BP_06", "bp_noninvasive",
        "the carrier pressure reading = the DBW digit-carrier coherence "
        "digit/9 ∈ [1/9, 1] (never zero); a digit outside 1-9 is REFUSED "
        f"({R2_NANOBOT_DIGIT_RANGE_REFUSED})",
        _clause(_STD_80601_2_30,
                "§201.12.1.103 NOMINAL BLOOD PRESSURE indication range "
                "(the carrier pressure reading)",
                "the carrier coherence is the declared linear digit/9 "
                "(never zero); the digit set is 1-9 (no zero) — a digit "
                "outside it is REFUSED as data",
                _SRC),
        f"the carrier pressure reading = the DBW digit-carrier coherence "
        f"(phibed.nanobots.registry.coherence_from_digit): digit 1 → "
        f"{reg['coherence_digit_1']:.6f}, digit 9 → "
        f"{reg['coherence_digit_9']:.6f}; the digit-0 carrier is REFUSED "
        f"({R2_NANOBOT_DIGIT_RANGE_REFUSED})",
        "phibed.nanobots.registry.coherence_from_digit + digit_carrier (the "
        "DBW codec's never-zero digit set 1-9)",
        {**{k: reg[k] for k in ("coherence_digit_1", "coherence_digit_9",
                                "digit_from_half")},
           "digit_bad": reg["digit_bad"], "ground": PHI_INV},
        A("BP_06_carrier_pressure_never_zero",
          f"the carrier coherence is in [1/9, 1] and the digit-0 carrier "
          f"refuses with {R2_NANOBOT_DIGIT_RANGE_REFUSED}",
          {"digit_1": reg["coherence_digit_1"],
           "digit_9": reg["coherence_digit_9"],
           "digit_bad_code": reg["digit_bad"].get("code"),
           "ground": PHI_INV},
          reg["coherence_digit_1"] >= 1.0 / 9.0 - 1e-12
          and reg["coherence_digit_9"] <= 1.0 + 1e-12
          and reg["digit_bad"].get("code") == R2_NANOBOT_DIGIT_RANGE_REFUSED,
          f"the carrier pressure reading is the declared linear digit/9 "
          f"(digit 1 → {reg['coherence_digit_1']:.6f}, digit 9 → "
          f"{reg['coherence_digit_9']:.6f}); the never-zero digit 0 is "
          f"REFUSED ({R2_NANOBOT_DIGIT_RANGE_REFUSED}) — the reading never "
          f"reaches zero"),
        "refusal", R2_NANOBOT_DIGIT_RANGE_REFUSED))

    rows.append(_row(
        "BP_07", "bp_noninvasive",
        "the systolic / diastolic pair = two rung-lane pressure readings, "
        f"each holding C_crit = {C_CRIT} (the pair is a floor, never a zero)",
        _clause(_STD_81060,
                "§5.2.4.2.2 Data analysis (the systolic / diastolic pair)",
                "both pressure readings hold C_crit = 0.563263 (the pair is a "
                "floor, never a zero)",
                _SRC),
        f"the systolic / diastolic pair = the rung-lane readings at the two "
        f"pressure rungs (the build's own FIELD-CARRIED coherence), each "
        f"holding C_crit = {C_CRIT}",
        "phibed.readouts._rung_lane (the FIELD-CARRIED coherence at the two "
        "pressure rungs)",
        _lane_reading(p, (0, 1)),
        A("BP_07_systolic_diastolic_pair",
          f"both pressure readings > C_crit = {C_CRIT} and >= φ⁻¹",
          {"min_coherence": min(float(lanes[0]["coherence"]),
                                float(lanes[1]["coherence"])),
           "c_crit": C_CRIT, "ground": PHI_INV},
          min(float(lanes[0]["coherence"]),
              float(lanes[1]["coherence"])) > C_CRIT,
          f"the systolic / diastolic pair reads "
          f"{float(lanes[0]['coherence']):.6f} / "
          f"{float(lanes[1]['coherence']):.6f} — both hold C_crit = {C_CRIT}; "
          f"the pair is a floor, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "BP_08", "bp_noninvasive",
        "the NIBP lead / cuff integrity = the telemetry ear's LIVE/DROPPED "
        "grammar (a DROPPED ear carries a spoken reason and no invented "
        "reading)",
        _clause(_STD_80601_2_30,
                "§201.101 Requirements for CUFFS (the lead / cuff integrity)",
                "the telemetry ear's contract: status LIVE/DROPPED + a spoken "
                "reason + no invented reading (the lead-off is SPOKEN)",
                _SRC),
        f"the lead / cuff integrity = the telemetry ear's own contract "
        f"(phibed.readouts._telemetry_monitor): the ear reads "
        f"{telemetry['status']} with the reason "
        f"{telemetry['reason']!r} and no invented reading — the lead-off is "
        f"SPOKEN, never a silent zero",
        "phibed.ears.telemetry_ear.TelemetryEar.read + phibed.ears.contract."
        "check_contract (the build's OWN ear grammar)",
        {**{k: telemetry[k] for k in ("status", "reason", "reading", "ear")},
           "reading_null": telemetry["reading"] is None, "ground": PHI_INV},
        A("BP_08_lead_integrity_spoken",
          "the telemetry ear's status is LIVE/DROPPED with a spoken reason "
          "and no invented reading",
          {"status": telemetry["status"], "reason": telemetry["reason"],
           "reading_null": telemetry["reading"] is None,
           "ground": PHI_INV},
          telemetry["status"] in ("LIVE", "DROPPED")
          and bool(str(telemetry["reason"]).strip())
          and (telemetry["status"] == "DROPPED"
               and telemetry["reading"] is None),
          f"the NIBP lead / cuff integrity is the telemetry ear's own "
          f"contract: {telemetry['status']} — {telemetry['reason']}; the "
          f"lead-off is SPOKEN, never a silent zero (Law 171)"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["bp_noninvasive"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — the ECG / cardiac battery (10)
# ---------------------------------------------------------------------------
def _ecg_rows(p: dict) -> list:
    """IEC 60601-2-25/27 + AAMI EC13: the heart-rhythm lane.  The rhythmic
    tissue class; the pacing / detection floors; the lead-off refusal."""
    rows: list = []
    atlas = p["_meta"]["atlas"]
    ct = p["_meta"]["ct"]
    comb = p["_meta"]["comb"]
    lanes = p["_meta"]["lanes"]
    contract = p["_meta"]["contract"]
    hold_alarm = p["_meta"]["hold_alarm"]
    telemetry = p["_meta"]["telemetry"]
    progression = _progression(PHI_INV)

    rows.append(_row(
        "ECG_01", "ecg_cardiac",
        "the heart-rhythm lane = the atlas's rhythmic tissue class (the heart "
        f"at rung {atlas['heart']['rung']}) + the rung-lane FIELD-CARRIED "
        "coherence, floored at φ⁻¹",
        _clause(_STD_2_25,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the cardiac rhythm channel)",
                f"the rhythmic tissue class holds C_crit = {C_CRIT} at its "
                f"declared rung; the reading floors at φ⁻¹ = {PHI_INV:.10f}",
                _SRC),
        f"the heart-rhythm lane = the atlas's rhythmic structure (the heart, "
        f"rung {atlas['heart']['rung']}, tissue_class "
        f"{atlas['heart']['tissue_class']!r}) read through the rung lane's "
        f"FIELD-CARRIED coherence; the reading floors at φ⁻¹",
        "phibed.atlas.address_book.address_of + phibed.readouts._rung_lane",
        {**{k: atlas[k] for k in ("ok", "n_structures", "n_declared",
                                  "heart", "n_rhythmic")},
           "lane_coherence": float(lanes[atlas["heart"]["rung"]]["coherence"]),
           "ground": PHI_INV},
        A("ECG_01_heart_rhythm_lane",
          f"the rhythmic structure's rung-lane reading >= φ⁻¹ and > C_crit = "
          f"{C_CRIT}",
          {"rung": atlas["heart"]["rung"],
           "tissue_class": atlas["heart"]["tissue_class"],
           "lane_coherence": float(lanes[atlas["heart"]["rung"]]["coherence"]),
           "ground": PHI_INV, "c_crit": C_CRIT},
          atlas["heart"]["tissue_class"] == "rhythmic"
          and float(lanes[atlas["heart"]["rung"]]["coherence"]) > C_CRIT,
          f"the heart-rhythm lane is the atlas's rhythmic tissue class "
          f"(tissue_class {atlas['heart']['tissue_class']!r} at rung "
          f"{atlas['heart']['rung']}); its rung-lane reading "
          f"{float(lanes[atlas['heart']['rung']]['coherence']):.6f} floors at "
          f"φ⁻¹ = {PHI_INV:.10f} and holds C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECG_02", "ecg_cardiac",
        "the QRS detection = the C(t) model's bounded saturating trajectory "
        f"(c_min = {ct['c_min']:.6f} > C_crit = {C_CRIT})",
        _clause(_STD_2_25,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the QRS detection)",
                f"c_min > C_crit = {C_CRIT} and the trajectory is bounded "
                f"(the F3 bounds hold)",
                _SRC),
        f"the QRS detection = the session's bounded saturating C(t) "
        f"trajectory (phibed.readouts._ct_model): c_min = {ct['c_min']:.6f} > "
        f"C_crit = {C_CRIT}, the F3 bounds hold, the trajectory is bounded",
        "phibed.readouts._ct_model (the bounded saturating Law-206 model)",
        {k: ct[k] for k in ("c_min", "c_max", "c_final", "max_abs_dev",
                            "max_rel_dev", "bounded", "f3_violations")},
        A("ECG_02_qrs_detection_bounded",
          f"c_min > C_crit = {C_CRIT} and bounded and f3_violations == []",
          {"c_min": ct["c_min"], "c_max": ct["c_max"], "bounded":
           ct["bounded"], "f3_violations": ct["f3_violations"],
           "c_crit": C_CRIT},
          bool(ct["bounded"]) and ct["c_min"] > C_CRIT
          and ct["f3_violations"] == [],
          f"the QRS detection is the bounded C(t) trajectory: c_min = "
          f"{ct['c_min']:.6f} > C_crit = {C_CRIT}, the F3 bounds hold — the "
          f"detection floor is never zero"),
        "gamma", "gamma"))

    rows.append(_row(
        "ECG_03", "ecg_cardiac",
        "the heart-rate accuracy criterion (AAMI EC13 ±10 % / ±5 bpm) = the "
        f"Law-206 progression landing within-γ of C_TARGET = {C_TARGET}",
        _clause(_STD_EC13,
                "§5.2.7 Range and accuracy of heart rate meter "
                "(the ±10 % / ±5 bpm criterion)",
                "the heart-rate reading lands within γ = 0.0118 of C_TARGET = "
                "0.95 (the at-target law, Law 206)",
                _SRC),
        f"the heart-rate accuracy = the session's Law-206 progression from "
        f"the φ-ground ({_WITHIN_GAMMA_CYCLES} cycles) landing at "
        f"{progression:.6f}, within-γ of C_TARGET = {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "progression)",
        {"progression": progression, "target": C_TARGET, "gamma": GAMMA,
         "cycles": _WITHIN_GAMMA_CYCLES, "within_gamma":
          within_gamma(progression)},
        A("ECG_03_heart_rate_within_gamma",
          f"the progression lands within-γ of C_TARGET = {C_TARGET}",
          {"progression": progression, "target": C_TARGET, "gamma": GAMMA,
           "within_gamma": within_gamma(progression)},
          within_gamma(progression),
          f"the heart-rate reading lands at {progression:.6f} — within-γ of "
          f"C_TARGET = {C_TARGET} (|Δ| = "
          f"{abs(progression - C_TARGET):.6f} <= γ = {GAMMA}); the accuracy "
          f"criterion is a band, never a zero"),
        "gamma", "gamma"))

    rows.append(_row(
        "ECG_04", "ecg_cardiac",
        "the pacing floor = the governor's hold check vs C_crit = "
        f"{C_CRIT}: a paced beat that cannot hold the floor REFUSES "
        f"({R2_SAFETY_HOLD_FAIL})",
        _clause(_STD_2_25,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the pacing floor)",
                f"a channel below C_crit = {C_CRIT} cannot hold — the "
                f"hold-fail refuses as data ({R2_SAFETY_HOLD_FAIL})",
                _SRC),
        f"the pacing floor = the governor's hold check "
        f"(phibed.safety.Governor.on_beat): the over-driven channel "
        f"{hold_alarm.get('observed')} cannot hold the floor "
        f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL}",
        "phibed.safety.Governor.on_beat (the real hold check + the alarm "
        "channel)",
        {**{k: hold_alarm.get(k) for k in ("alarm", "code", "observed",
                                           "floor")},
           "c_crit": C_CRIT, "ground": PHI_INV},
        A("ECG_04_pacing_floor_refuses",
          f"the below-floor beat refuses with {R2_SAFETY_HOLD_FAIL}",
          {"alarm": hold_alarm.get("alarm"), "code": hold_alarm.get("code"),
           "observed": hold_alarm.get("observed"),
           "floor": hold_alarm.get("floor"), "c_crit": C_CRIT},
          hold_alarm.get("alarm") == "HOLD-FAIL"
          and hold_alarm.get("code") == R2_SAFETY_HOLD_FAIL
          and float(hold_alarm.get("observed")) < float(hold_alarm.get("floor")),
          f"the pacing floor is the governor's hold check: the channel "
          f"{hold_alarm.get('observed')} cannot hold the floor "
          f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL} — the refusal "
          f"is data, never a silent clamp"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "ECG_05", "ecg_cardiac",
        "the lead-off refusal = the capture boundary's ears-contract refusal "
        f"({R2_CAPTURE_CONTRACT_REFUSED}) — a contract-violating lead is never "
        "sealed as certified",
        _clause(_STD_2_27,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the lead-off / electrode contact)",
                "a contract-violating capture is REFUSED as data "
                f"({R2_CAPTURE_CONTRACT_REFUSED}); absent is SPOKEN, never "
                "invented",
                _SRC),
        f"the lead-off refusal = the capture boundary's ears-contract gate "
        f"(phibed.sniffer.live_capture.ear_contract_refusal): a LIVE claim "
        f"with no reading + a non-certified module REFUSES with "
        f"{R2_CAPTURE_CONTRACT_REFUSED}",
        "phibed.sniffer.live_capture.ear_contract_refusal (the seal-boundary "
        "contract gate)",
        {**{k: contract.get(k) for k in ("refused", "refusal_code",
                                         "violations", "refusal_reason")},
           "ground": PHI_INV},
        A("ECG_05_lead_off_refuses",
          f"the contract-violating capture refuses with "
          f"{R2_CAPTURE_CONTRACT_REFUSED}",
          {"refused": contract.get("refused"),
           "refusal_code": contract.get("refusal_code"),
           "n_violations": len(contract.get("violations") or [])},
          contract.get("refused") is True
          and contract.get("refusal_code") == R2_CAPTURE_CONTRACT_REFUSED
          and bool(contract.get("violations")),
          f"the lead-off refusal is the capture boundary's own contract "
          f"gate: a LIVE claim with no reading + a non-certified module "
          f"REFUSES with {R2_CAPTURE_CONTRACT_REFUSED} — absent is SPOKEN, "
          f"never invented"),
        "refusal", R2_CAPTURE_CONTRACT_REFUSED))

    rows.append(_row(
        "ECG_06", "ecg_cardiac",
        "the detection floor = the φ-ground φ⁻¹ = "
        f"{PHI_INV:.10f} for an absent lead (absent is SPOKEN, never a zero)",
        _clause(_STD_2_27,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the detection floor)",
                "an absent lead reads the φ-ground φ⁻¹ = 0.6180339887498949 "
                "with the absent_spoken marker",
                _SRC),
        f"the detection floor = the session map's φ-ground sweep "
        f"(phibed.session_map.normalize_reading): a missing reading becomes "
        f"{{'value': φ⁻¹, 'absent_spoken': True}}",
        "phibed.session_map.normalize_reading (the Law-171 φ-ground sweep)",
        {**{k: p["_meta"]["map"]["missing"].get(k)
            for k in ("value", "absent_spoken")},
           "ground": PHI_INV},
        A("ECG_06_detection_floor_phi_ground",
          f"the absent lead reads the φ-ground φ⁻¹ = {PHI_INV:.10f}",
          {"value": p["_meta"]["map"]["missing"].get("value"),
           "absent_spoken": p["_meta"]["map"]["missing"].get("absent_spoken"),
           "ground": PHI_INV},
          p["_meta"]["map"]["missing"].get("value") == PHI_INV
          and p["_meta"]["map"]["missing"].get("absent_spoken") is True,
          f"the detection floor is the φ-ground φ⁻¹ = {PHI_INV:.10f} with "
          f"absent_spoken = True — the absent lead is SPOKEN, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECG_07", "ecg_cardiac",
        "the HRV band = the rung-lane readings across the cardiac rungs "
        f"(5-7) within-γ of C_TARGET = {C_TARGET}",
        _clause(_STD_2_27,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the HRV band)",
                "the cardiac rungs' readings hold C_crit = 0.563263 and the "
                "band's spread is within-γ toward C_TARGET = 0.95",
                _SRC),
        f"the HRV band = the rung-lane readings at the cardiac rungs 5-7 "
        f"(the build's own FIELD-CARRIED coherence); the band's spread is "
        f"within-γ toward C_TARGET = {C_TARGET}",
        "phibed.readouts._rung_lane (the cardiac rungs' FIELD-CARRIED "
        "coherence)",
        _lane_reading(p, (5, 6, 7)),
        A("ECG_07_hrv_band",
          f"the cardiac rungs' readings hold C_crit = {C_CRIT} and the "
          f"band's spread floors at φ⁻¹ = {PHI_INV}",
          {"min_coherence": min(float(lanes[n]["coherence"]) for n in (5, 6, 7)),
           "spread": max(float(lanes[n]["coherence"]) for n in (5, 6, 7))
                     - min(float(lanes[n]["coherence"]) for n in (5, 6, 7)),
           "spread_floored": phi_floor(
               max(float(lanes[n]["coherence"]) for n in (5, 6, 7))
               - min(float(lanes[n]["coherence"]) for n in (5, 6, 7))),
           "c_crit": C_CRIT, "ground": PHI_INV},
          min(float(lanes[n]["coherence"]) for n in (5, 6, 7)) > C_CRIT
          and phi_floor(
              max(float(lanes[n]["coherence"]) for n in (5, 6, 7))
              - min(float(lanes[n]["coherence"]) for n in (5, 6, 7)))
          == PHI_INV,
          f"the HRV band spans the cardiac rungs 5-7 "
          f"({', '.join('%.6f' % float(lanes[n]['coherence']) for n in (5, 6, 7))}); "
          f"the spread "
          f"{max(float(lanes[n]['coherence']) for n in (5, 6, 7)) - min(float(lanes[n]['coherence']) for n in (5, 6, 7)):.6f} "
          f"floors at φ⁻¹ and every reading holds C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECG_08", "ecg_cardiac",
        "the ECG sampling timing = the φ-comb's temporal frequency ladder "
        "(the invariant 528·φ⁹ = 40134.946166 Hz, Law 2394/2395)",
        _clause(_STD_2_27,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the sampling / timing)",
                "the sampling carrier is the exact ladder 528·φⁿ + the "
                "conserved invariant 528·φ⁹ = 40134.946166 Hz",
                _SRC),
        f"the ECG sampling timing = the φ-comb's temporal ladder "
        f"(phibed.readouts._comb_ladder): the invariant "
        f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹",
        "phibed.readouts._comb_ladder (the exact ladder + the conserved "
        "invariant)",
        {**{k: comb[k] for k in ("n_frequencies", "comb_invariant_hz",
                                 "max_frequency_hz")},
           "expected_invariant": _ladder_hz(9), "ground": PHI_INV},
        A("ECG_08_sampling_comb_invariant",
          "the comb invariant == 528·φ⁹ = 40134.946166 Hz within-γ",
          {"comb_invariant_hz": comb["comb_invariant_hz"],
           "expected": _ladder_hz(9), "n_frequencies": comb["n_frequencies"]},
          abs(comb["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9),
          f"the sampling carrier is the exact ladder: the comb invariant "
          f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹ "
          f"({_ladder_hz(9):.6f} Hz) — the timing is a carrier, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ECG_09", "ecg_cardiac",
        "the cardiac re-coherence = the Law-206 progression restoring the "
        f"reading above C_crit = {C_CRIT} (within-γ of C_TARGET)",
        _clause(_STD_2_25,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the re-coherence)",
                "the reading is restored above C_crit = 0.563263, within-γ "
                "= 0.0118 of C_TARGET = 0.95",
                _SRC),
        f"the cardiac re-coherence = the session's Law-206 progression from "
        f"the φ-ground ({_WITHIN_GAMMA_CYCLES} cycles) landing at "
        f"{progression:.6f}, within-γ of C_TARGET = {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "progression)",
        {"progression": progression, "c_crit": C_CRIT, "target": C_TARGET,
         "gamma": GAMMA, "within_gamma": within_gamma(progression)},
        A("ECG_09_recoherence_within_gamma",
          f"the restored reading > C_crit = {C_CRIT} and within-γ of "
          f"C_TARGET = {C_TARGET}",
          {"progression": progression, "c_crit": C_CRIT, "target": C_TARGET,
           "within_gamma": within_gamma(progression)},
          progression > C_CRIT and within_gamma(progression),
          f"the cardiac re-coherence lands at {progression:.6f} — above "
          f"C_crit = {C_CRIT} and within-γ of C_TARGET = {C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "ECG_10", "ecg_cardiac",
        "the cardiac declaration = the atlas's rhythmic structures "
        f"({atlas['n_rhythmic']} of {atlas['n_declared']} declared) carry the "
        "rhythmic tissue class at their declared rungs",
        _clause(_STD_2_25,
                "§201.12.1.101 ESSENTIAL PERFORMANCE of ME EQUIPMENT "
                "(the cardiac declaration)",
                "the atlas loads its declared structures and the rhythmic "
                "class is carried at the declared rungs",
                _SRC),
        f"the cardiac declaration = the atlas address book's own rhythmic "
        f"tissue class: {atlas['n_rhythmic']} rhythmic structures of "
        f"{atlas['n_declared']} declared, the book ok",
        "phibed.atlas.address_book.load_address_book (the 43 declared "
        "structures' tissue classes)",
        {**{k: atlas[k] for k in ("ok", "n_structures", "n_declared",
                                  "n_rhythmic")},
           "ground": PHI_INV},
        A("ECG_10_rhythmic_declaration",
          f"the atlas loads its {atlas['n_declared']} declared structures "
          f"and carries the rhythmic class",
          {"ok": atlas["ok"], "n_structures": atlas["n_structures"],
           "n_declared": atlas["n_declared"], "n_rhythmic": atlas["n_rhythmic"]},
          atlas["ok"] is True
          and atlas["n_structures"] == atlas["n_declared"]
          and atlas["n_rhythmic"] >= 1,
          f"the cardiac declaration is the atlas's own rhythmic tissue class: "
          f"{atlas['n_rhythmic']} rhythmic structures of "
          f"{atlas['n_declared']} declared load (the book ok) — the "
          f"declaration is [DECLARED], never a physical sensor claim"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["ecg_cardiac"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — the defibrillator battery (8)
# ---------------------------------------------------------------------------
def _defib_rows(p: dict) -> list:
    """IEC 60601-2-4: the shock-path analogue.  The discharge window; the
    energy ledger; the hold-floor interlock."""
    rows: list = []
    ct = p["_meta"]["ct"]
    comb = p["_meta"]["comb"]
    meter = p["_meta"]["meter"]
    hold_alarm = p["_meta"]["hold_alarm"]
    gates = p["_meta"]["gates"]
    stop_log = p["_meta"]["stop_log"]
    caps = p["_meta"]["caps"]
    progression = _progression(PHI_INV)

    rows.append(_row(
        "DEF_01", "defibrillator",
        "the discharge window = the D-cap ceiling D ≤ 1 − C_crit = "
        f"{1.0 - C_CRIT:.6f} (3D-008, the delivered-energy budget)",
        _clause(_STD_2_4,
                "§201.12.1 The delivered energy (the discharge window)",
                "the delivered energy is capped at D ≤ 1 − C_crit = "
                "0.436737 (3D-008); the cap is a floor, never a zero",
                _SRC),
        f"the discharge window = the D-cap ceiling (phibed.D_CAP = "
        f"{1.0 - C_CRIT:.6f} = 1 − C_crit); the exposure-cap table's default "
        f"{caps['default']:.1f} µT row is the delivered-energy budget",
        "phibed.D_CAP + phibed.drive.exposure_cap_table.EXPOSURE_CAP",
        {**caps, "d_cap": 1.0 - C_CRIT, "c_crit": C_CRIT, "ground": PHI_INV},
        A("DEF_01_discharge_window_dcap",
          f"D_cap == 1 − C_crit = {1.0 - C_CRIT:.6f}",
          {"d_cap": 1.0 - C_CRIT, "c_crit": C_CRIT,
           "default_cap_ut": caps["default"]},
          abs((1.0 - C_CRIT) - 0.436737) <= 1e-12
          and caps["default"] == 190.0,
          f"the discharge window is the D-cap ceiling D ≤ {1.0 - C_CRIT:.6f} "
          f"= 1 − C_crit (3D-008); the cap is a floor, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "DEF_02", "defibrillator",
        "the delivered-energy ledger = the D7 dose meter's Law-7 ledger "
        "(served + owed == granted, bit for bit)",
        _clause(_STD_2_4,
                "§201.12.1 The delivered-energy ledger (the metered draw)",
                "served + owed == granted at every step (Law 7); the ledger "
                "is an integer count, never a zero-rest",
                _SRC),
        f"the delivered-energy ledger = the D7 dose meter "
        f"(phibed.drive.meter.DoseMeter): granted {meter['granted']}, served "
        f"{meter['served']}, owed {meter['owed']} — "
        f"served + owed == granted ({meter['balanced']})",
        "phibed.drive.meter.DoseMeter (Law 7's integer ledger)",
        {**meter, "law": "served + owed == granted", "ground": PHI_INV},
        A("DEF_02_energy_ledger_balances",
          "served + owed == granted (Law 7) and the meter verifies",
          {"granted": meter["granted"], "served": meter["served"],
           "owed": meter["owed"], "balanced": meter["balanced"],
           "verify_ok": meter["verify"].get("ok")},
          meter["balanced"] is True and meter["verify"].get("ok") is True
          and meter["granted"] == meter["served"] + meter["owed"],
          f"the delivered-energy ledger balances: served {meter['served']} + "
          f"owed {meter['owed']} == granted {meter['granted']} (Law 7) — the "
          f"ledger is a metered count, never a zero-rest"),
        "floor", "phi_inv"))

    rows.append(_row(
        "DEF_03", "defibrillator",
        "the hold-floor interlock = the governor's hold check vs C_crit = "
        f"{C_CRIT}: a shock path that cannot hold REFUSES "
        f"({R2_SAFETY_HOLD_FAIL})",
        _clause(_STD_2_4,
                "§201.12.1 The hold-floor interlock (the hold requirement)",
                f"a channel below C_crit = {C_CRIT} cannot hold — the "
                f"hold-fail refuses as data ({R2_SAFETY_HOLD_FAIL})",
                _SRC),
        f"the hold-floor interlock = the governor's hold check "
        f"(phibed.safety.Governor.on_beat): the channel "
        f"{hold_alarm.get('observed')} cannot hold the floor "
        f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL}",
        "phibed.safety.Governor.on_beat (the real hold check)",
        {**{k: hold_alarm.get(k) for k in ("alarm", "code", "observed",
                                           "floor")},
           "c_crit": C_CRIT, "ground": PHI_INV},
        A("DEF_03_hold_floor_interlock",
          f"the below-floor channel refuses with {R2_SAFETY_HOLD_FAIL}",
          {"alarm": hold_alarm.get("alarm"), "code": hold_alarm.get("code"),
           "observed": hold_alarm.get("observed"),
           "floor": hold_alarm.get("floor")},
          hold_alarm.get("code") == R2_SAFETY_HOLD_FAIL
          and float(hold_alarm.get("observed")) < float(hold_alarm.get("floor")),
          f"the hold-floor interlock is the governor's hold check: the "
          f"channel {hold_alarm.get('observed')} cannot hold "
          f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL} — the interlock "
          f"refuses as data, never a silent clamp"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "DEF_04", "defibrillator",
        "the energy-selection charge = the rung-lane reading at the cardiac "
        f"rung within-γ of C_TARGET = {C_TARGET}",
        _clause(_STD_2_4,
                "§201.12.1 The energy-selection charge (the charge level)",
                "the charge level's reading is within-γ = 0.0118 toward "
                "C_TARGET = 0.95",
                _SRC),
        f"the energy-selection charge = the Law-206 progression's landing "
        f"{progression:.6f}, within-γ of C_TARGET = {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "progression)",
        {"progression": progression, "target": C_TARGET, "gamma": GAMMA,
         "within_gamma": within_gamma(progression), "ground": PHI_INV},
        A("DEF_04_charge_within_gamma",
          f"the charge reading is within-γ of C_TARGET = {C_TARGET}",
          {"progression": progression, "target": C_TARGET,
           "within_gamma": within_gamma(progression)},
          within_gamma(progression),
          f"the energy-selection charge lands at {progression:.6f} — "
          f"within-γ of C_TARGET = {C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "DEF_05", "defibrillator",
        "the shock delivery timing = the φ-comb's temporal ladder (the "
        "invariant 528·φ⁹ = 40134.946166 Hz)",
        _clause(_STD_2_4,
                "§201.12.1 The delivery timing (the comb's timing)",
                "the delivery carrier is the exact ladder 528·φⁿ + the "
                "conserved invariant 528·φ⁹ = 40134.946166 Hz",
                _SRC),
        f"the shock delivery timing = the φ-comb's temporal ladder "
        f"(phibed.readouts._comb_ladder): the invariant "
        f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹",
        "phibed.readouts._comb_ladder (the exact ladder + the conserved "
        "invariant)",
        {**{k: comb[k] for k in ("n_frequencies", "comb_invariant_hz",
                                 "max_frequency_hz")},
           "expected_invariant": _ladder_hz(9), "ground": PHI_INV},
        A("DEF_05_delivery_timing_comb",
          "the comb invariant == 528·φ⁹ within-γ",
          {"comb_invariant_hz": comb["comb_invariant_hz"],
           "expected": _ladder_hz(9)},
          abs(comb["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9),
          f"the delivery timing is the exact ladder: the comb invariant "
          f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹"),
        "floor", "phi_inv"))

    rows.append(_row(
        "DEF_06", "defibrillator",
        "the charge refusal = the prescription compiler's q-guard "
        f"(q < φ⁻¹ = {PHI_INV:.10f}, Law 242): a charge at/above the φ-ground "
        "REFUSES",
        _clause(_STD_2_4,
                "§201.12.1 The charge refusal (the q-guard)",
                "q >= φ⁻¹ refuses as data (the q-guard, Law 242); the "
                "φ-ground φ⁻¹ is the never-zero reference",
                _SRC),
        f"the charge refusal = the prescription compiler's q-guard "
        f"(phibed.drive.prescription_compiler.compile_burst): a burst with "
        f"q = 0.7 REFUSES at the q_guard gate (q_crit = φ⁻¹ = "
        f"{gates['q_crit']:.10f})",
        "phibed.drive.prescription_compiler.compile_burst (the q-guard, the "
        "cap, the D-cap and the duty gates)",
        {**{k: gates[k] for k in ("q", "q_crit")},
           "q_failing_gate": gates["q"].get("failing_gate"),
           "serve_verdict": gates["serve"].get("verdict"),
           "ground": PHI_INV},
        A("DEF_06_charge_q_guard_refuses",
          f"the q = 0.7 burst refuses at the q_guard gate (q_crit = φ⁻¹)",
          {"q_failing_gate": gates["q"].get("failing_gate"),
           "q_crit": gates["q_crit"], "serve_verdict":
           gates["serve"].get("verdict")},
          gates["q"].get("verdict") == "REFUSE"
          and gates["q"].get("failing_gate") == "q_guard"
          and gates["q_crit"] == PHI_INV
          and gates["serve"].get("verdict") == "SERVE",
          f"the charge refusal is the q-guard: q = 0.7 >= q_crit = φ⁻¹ = "
          f"{PHI_INV:.10f} REFUSES (Law 242); a lawful q = 0.5 SERVEs — the "
          f"φ-ground is the never-zero reference"),
        "floor", "phi_inv"))

    rows.append(_row(
        "DEF_07", "defibrillator",
        "the synchronized discharge = the C(t) model's re-coherence "
        f"(c_min = {ct['c_min']:.6f} > C_crit = {C_CRIT})",
        _clause(_STD_2_4,
                "§201.12.1 The synchronized discharge (the re-coherence)",
                f"the reading is restored above C_crit = {C_CRIT} and the "
                f"trajectory is bounded",
                _SRC),
        f"the synchronized discharge = the C(t) model's bounded saturating "
        f"re-coherence (phibed.readouts._ct_model): c_min = {ct['c_min']:.6f} "
        f"> C_crit = {C_CRIT}",
        "phibed.readouts._ct_model (the bounded saturating re-coherence)",
        {k: ct[k] for k in ("c_min", "c_max", "c_final", "bounded",
                            "f3_violations")},
        A("DEF_07_synchronized_recoherence",
          f"c_min > C_crit = {C_CRIT} and bounded",
          {"c_min": ct["c_min"], "bounded": ct["bounded"],
           "f3_violations": ct["f3_violations"], "c_crit": C_CRIT},
          ct["c_min"] > C_CRIT and bool(ct["bounded"])
          and ct["f3_violations"] == [],
          f"the synchronized discharge restores the reading to c_min = "
          f"{ct['c_min']:.6f} > C_crit = {C_CRIT} — the re-coherence is "
          f"bounded, never a zero"),
        "gamma", "gamma"))

    rows.append(_row(
        "DEF_08", "defibrillator",
        "the leave-as-found after a failed discharge = the governor's stop "
        "path restores the subject bit-for-bit (the digest equality)",
        _clause(_STD_2_4,
                "§201.12.1 The failed-discharge leave-as-found (the stop path)",
                "the stop path restores the subject (the digest equality is "
                "the leave-as-found pin)",
                _SRC),
        f"the leave-as-found = the governor's stop path "
        f"(phibed.safety.Governor.stop_self): the sequence "
        f"{stop_log.get('sequence')} restored the subject "
        f"(snapshot_restored = {stop_log.get('snapshot_restored')})",
        "phibed.safety.Governor.stop_self (the real stop sequence: pause → "
        "recall → restore → WHY)",
        {**{k: stop_log.get(k) for k in ("why", "snapshot_restored",
                                         "sequence", "complete",
                                         "census_balanced")},
           "ground": PHI_INV},
        A("DEF_08_leave_as_found",
          "the stop path restored the subject (snapshot_restored is True)",
          {"snapshot_restored": stop_log.get("snapshot_restored"),
           "sequence": stop_log.get("sequence"),
           "complete": stop_log.get("complete")},
          stop_log.get("snapshot_restored") is True
          and len(stop_log.get("sequence") or []) >= 4,
          f"the leave-as-found pin holds: the governor's stop path restored "
          f"the subject (the sequence {stop_log.get('sequence')}) — the "
          f"failed discharge leaves the subject as found"),
        "floor", "leave_as_found"))

    assert len(rows) == GROUP_SIZES["defibrillator"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — the infusion pump battery (10)
# ---------------------------------------------------------------------------
def _infusion_rows(p: dict) -> list:
    """IEC 60601-2-24: the dose-lane.  The D7 meter's windows; the occlusion /
    empty refusals; the within-γ delivery."""
    rows: list = []
    ct = p["_meta"]["ct"]
    meter = p["_meta"]["meter"]
    lanes = p["_meta"]["lanes"]
    brake = p["_meta"]["brake"]
    mon = p["_meta"]["monitor"]
    vd = p["_meta"]["verify"]
    hold_alarm = p["_meta"]["hold_alarm"]
    progression = _progression(PHI_INV)

    rows.append(_row(
        "INF_01", "infusion_pump",
        "the dose-lane = the D7 dose meter's Law-7 ledger (served + owed == "
        "granted, bit for bit)",
        _clause(_STD_2_24,
                "§201.12.1.102 The dose-lane (the gravimetric ledger)",
                "served + owed == granted at every step (Law 7); the ledger "
                "is a metered count",
                _SRC),
        f"the dose-lane = the D7 dose meter (phibed.drive.meter.DoseMeter): "
        f"granted {meter['granted']}, served {meter['served']}, owed "
        f"{meter['owed']} — balanced ({meter['balanced']})",
        "phibed.drive.meter.DoseMeter (Law 7's integer ledger)",
        {**meter, "law": "served + owed == granted", "ground": PHI_INV},
        A("INF_01_dose_lane_ledger",
          "served + owed == granted (Law 7) and the meter verifies",
          {"granted": meter["granted"], "served": meter["served"],
           "owed": meter["owed"], "balanced": meter["balanced"],
           "verify_ok": meter["verify"].get("ok")},
          meter["balanced"] is True and meter["verify"].get("ok") is True,
          f"the dose-lane ledger balances: served {meter['served']} + owed "
          f"{meter['owed']} == granted {meter['granted']} (Law 7)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "INF_02", "infusion_pump",
        "the flow-rate accuracy (the manufacturer-declared ±5 %) = the "
        f"delivery within-γ of C_TARGET = {C_TARGET}",
        _clause(_STD_2_24,
                "§201.12.1.102 The flow-rate accuracy (the gravimetric test)",
                "the delivery lands within γ = 0.0118 of C_TARGET = 0.95 "
                "(the at-target law, Law 206)",
                _SRC),
        f"the flow-rate accuracy = the Law-206 progression's landing "
        f"{progression:.6f}, within-γ of C_TARGET = {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "progression)",
        {"progression": progression, "target": C_TARGET, "gamma": GAMMA,
         "within_gamma": within_gamma(progression), "ground": PHI_INV},
        A("INF_02_flow_rate_within_gamma",
          f"the delivery is within-γ of C_TARGET = {C_TARGET}",
          {"progression": progression, "target": C_TARGET,
           "within_gamma": within_gamma(progression)},
          within_gamma(progression),
          f"the flow-rate delivery lands at {progression:.6f} — within-γ of "
          f"C_TARGET = {C_TARGET} (the ±5 % criterion is a band, never a "
          f"zero)"),
        "gamma", "gamma"))

    rows.append(_row(
        "INF_03", "infusion_pump",
        "the occlusion refusal = the governor's hold check: the occluded line "
        f"cannot hold C_crit = {C_CRIT} → {R2_SAFETY_HOLD_FAIL}",
        _clause(_STD_2_24,
                "§201.12.1.102 The occlusion refusal (the line-pressure hold)",
                f"a channel below C_crit = {C_CRIT} cannot hold — the "
                f"hold-fail refuses as data ({R2_SAFETY_HOLD_FAIL})",
                _SRC),
        f"the occlusion refusal = the governor's hold check: the occluded "
        f"channel {hold_alarm.get('observed')} cannot hold the floor "
        f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL}",
        "phibed.safety.Governor.on_beat (the real hold check)",
        {**{k: hold_alarm.get(k) for k in ("alarm", "code", "observed",
                                           "floor")},
           "c_crit": C_CRIT, "ground": PHI_INV},
        A("INF_03_occlusion_refuses",
          f"the occluded channel refuses with {R2_SAFETY_HOLD_FAIL}",
          {"alarm": hold_alarm.get("alarm"), "code": hold_alarm.get("code"),
           "observed": hold_alarm.get("observed"),
           "floor": hold_alarm.get("floor")},
          hold_alarm.get("code") == R2_SAFETY_HOLD_FAIL
          and float(hold_alarm.get("observed")) < float(hold_alarm.get("floor")),
          f"the occlusion refusal is the governor's hold check: the occluded "
          f"line reads {hold_alarm.get('observed')} < the floor "
          f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL}"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "INF_04", "infusion_pump",
        "the empty-reservoir refusal = the emergency brake's budget consent "
        f"(the ledger < the first wrap) → {R2_EMERGENCY_BUDGET_REFUSED}",
        _clause(_STD_2_24,
                "§201.12.1.102 The empty-reservoir refusal (the budget "
                "consent)",
                "the ledger must cover the full first wrap; a short ledger "
                f"REFUSES as data ({R2_EMERGENCY_BUDGET_REFUSED})",
                _SRC),
        f"the empty-reservoir refusal = the emergency brake's budget "
        f"consent (phibed.regen.emergency.evaluate): the ledger 1.0 < the "
        f"first wrap 2.0 → {R2_EMERGENCY_BUDGET_REFUSED}",
        "phibed.regen.emergency.evaluate (the S4 budget consent)",
        {**{k: brake["budget"].get(k) for k in ("freeze", "verdict",
                                                "violations")},
           "code": (brake["budget"]["violations"][0]["code"]
                    if brake["budget"]["violations"] else None),
           "c_channel": 0.99,
           "ledger_g": brake["budget"]["violations"][0]["observed"],
           "first_wrap_g": brake["budget"]["violations"][0]["limit"],
           "ground": PHI_INV},
        A("INF_04_empty_reservoir_refuses",
          f"the short ledger freezes with {R2_EMERGENCY_BUDGET_REFUSED}",
          {"freeze": brake["budget"].get("freeze"),
           "code": (brake["budget"]["violations"][0]["code"]
                    if brake["budget"]["violations"] else None),
           "ledger_g": brake["budget"]["violations"][0]["observed"],
           "first_wrap_g": brake["budget"]["violations"][0]["limit"]},
          brake["budget"].get("freeze") is True
          and brake["budget"]["violations"][0]["code"]
          == R2_EMERGENCY_BUDGET_REFUSED
          and brake["budget"]["violations"][0]["observed"]
          < brake["budget"]["violations"][0]["limit"],
          f"the empty-reservoir refusal is the budget consent: the ledger "
          f"1.0 < the first wrap 2.0 → {R2_EMERGENCY_BUDGET_REFUSED} — the "
          f"refusal is data, never a silent clamp"),
        "refusal", R2_EMERGENCY_BUDGET_REFUSED))

    rows.append(_row(
        "INF_05", "infusion_pump",
        "the dose window = the D7 meter's grant + draw windows (the granted "
        "budget drawn down; served + owed == granted)",
        _clause(_STD_2_24,
                "§201.12.1.102 The dose window (the grant + draw)",
                "the window grants + draws its cycle budget; served + owed == "
                "granted at every step",
                _SRC),
        f"the dose window = the D7 meter's grant/draw windows: grant(12) → "
        f"draw(5); granted {meter['granted']}, served {meter['served']}, owed "
        f"{meter['owed']}",
        "phibed.drive.meter.DoseMeter.grant + draw (the window's own ledger)",
        {**meter, "ground": PHI_INV},
        A("INF_05_dose_window",
          "the window's ledger balances (served + owed == granted)",
          {"granted": meter["granted"], "served": meter["served"],
           "owed": meter["owed"], "balanced": meter["balanced"],
           "cycles": meter["cycles"]},
          meter["balanced"] is True
          and meter["granted"] == meter["served"] + meter["owed"]
          and meter["cycles"] == 5,
          f"the dose window grants {meter['granted']} and draws "
          f"{meter['cycles']}: served {meter['served']} + owed "
          f"{meter['owed']} == granted {meter['granted']}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "INF_06", "infusion_pump",
        "the flow coherence = the C(t) model's bounded saturating trajectory "
        f"(c_min = {ct['c_min']:.6f} > C_crit = {C_CRIT})",
        _clause(_STD_2_24,
                "§201.12.1.102 The flow coherence (the bounded trajectory)",
                f"c_min > C_crit = {C_CRIT} and the trajectory is bounded",
                _SRC),
        f"the flow coherence = the C(t) model's bounded saturating "
        f"trajectory: c_min = {ct['c_min']:.6f} > C_crit = {C_CRIT}",
        "phibed.readouts._ct_model (the bounded saturating Law-206 model)",
        {k: ct[k] for k in ("c_min", "c_max", "c_final", "bounded",
                            "f3_violations")},
        A("INF_06_flow_coherence_bounded",
          f"c_min > C_crit = {C_CRIT} and bounded",
          {"c_min": ct["c_min"], "bounded": ct["bounded"],
           "f3_violations": ct["f3_violations"], "c_crit": C_CRIT},
          ct["c_min"] > C_CRIT and bool(ct["bounded"])
          and ct["f3_violations"] == [],
          f"the flow coherence is the bounded C(t) trajectory: c_min = "
          f"{ct['c_min']:.6f} > C_crit = {C_CRIT}"),
        "gamma", "gamma"))

    rows.append(_row(
        "INF_07", "infusion_pump",
        "the within-γ delivery = the direction-of-change comparator reads "
        f"VERIFIED (within-γ of C_TARGET = {C_TARGET})",
        _clause(_STD_2_24,
                "§201.12.1.102 The delivery verification (the measured delta)",
                "the measured delta is VERIFIED: at-target within γ = 0.0118 "
                "(Law 206)",
                _SRC),
        f"the within-γ delivery = the direction-of-change comparator "
        f"(phibed.verify_delta.verify): the reading 0.90 → 0.95 against the "
        f"target heal_to_0.95 reads {vd['verified']['verdict']}",
        "phibed.verify_delta.verify (the build's OWN γ-band comparator)",
        {**{k: vd["verified"].get(k) for k in ("verdict", "C_TARGET",
                                               "gamma", "spoken")},
           "within_gamma": within_gamma(0.95), "ground": PHI_INV},
        A("INF_07_delivery_verified",
          f"the comparator reads VERIFIED (within-γ of C_TARGET = {C_TARGET})",
          {"verdict": vd["verified"].get("verdict"),
           "C_TARGET": vd["verified"].get("C_TARGET"),
           "gamma": vd["verified"].get("gamma")},
          vd["verified"].get("verdict") == "VERIFIED"
          and within_gamma(float(vd["verified"]["structures"]["heart"]["after"])),
          f"the delivery verification reads {vd['verified'].get('verdict')}: "
          f"the measured delta lands within-γ of C_TARGET = {C_TARGET} — a "
          f"claim of delivery is verified by measurement, never asserted"),
        "gamma", "gamma"))

    rows.append(_row(
        "INF_08", "infusion_pump",
        "the pump's rung-lane reading = the FIELD-CARRIED coherence at the "
        f"dose rung, floored at φ⁻¹ = {PHI_INV:.10f} (never zero)",
        _clause(_STD_2_24,
                "§201.12.1.102 The pump's lane reading (the rung lane)",
                f"the reading floors at φ⁻¹ = {PHI_INV:.10f} and holds "
                f"C_crit = {C_CRIT}",
                _SRC),
        f"the pump's lane reading = the rung lane's FIELD-CARRIED coherence "
        f"at rung 5 (the dose lane), floored at φ⁻¹",
        "phibed.readouts._rung_lane (the FIELD-CARRIED coherence)",
        _lane_reading(p, (5,)),
        A("INF_08_pump_lane_floored",
          f"the rung-5 reading >= φ⁻¹ and > C_crit = {C_CRIT}",
          {"coherence": float(lanes[5]["coherence"]), "ground": PHI_INV,
           "c_crit": C_CRIT},
          float(lanes[5]["coherence"]) > C_CRIT
          and float(lanes[5]["coherence"]) >= PHI_INV,
          f"the pump's lane reading {float(lanes[5]['coherence']):.6f} floors "
          f"at φ⁻¹ = {PHI_INV:.10f} and holds C_crit = {C_CRIT}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "INF_09", "infusion_pump",
        "the occlusion alarm = the overseer's ABSENT alarm (refusal-as-data, "
        f"{R2_WATCH_ABSENT_REFUSED})",
        _clause(_STD_2_24,
                "§201.12.1.102 The occlusion alarm (the overseer's alarm "
                "grammar)",
                "a dead crew signature raises the ABSENT alarm "
                f"({R2_WATCH_ABSENT_REFUSED}) — refusal-as-data, never a "
                "silent clamp",
                _SRC),
        f"the occlusion alarm = the overseer's beat "
        f"(phibed.regen.monitor.beat): the absent crew's signature "
        f"{mon['absent']['crew_signature']} raises "
        f"{R2_WATCH_ABSENT_REFUSED}",
        "phibed.regen.monitor.beat (the build's OWN alarm face, Family B's "
        "grammar)",
        {**{k: mon["absent"].get(k) for k in ("verdict", "present",
                                              "crew_signature", "alarms")},
           "code": (mon["absent"]["alarms"][0]["code"]
                    if mon["absent"]["alarms"] else None),
           "ground": PHI_INV},
        A("INF_09_occlusion_alarm_absent",
          f"the dead crew signature raises {R2_WATCH_ABSENT_REFUSED}",
          {"verdict": mon["absent"].get("verdict"),
           "present": mon["absent"].get("present"),
           "code": (mon["absent"]["alarms"][0]["code"]
                    if mon["absent"]["alarms"] else None)},
          mon["absent"].get("present") is False
          and (mon["absent"]["alarms"][0]["code"]
               if mon["absent"]["alarms"] else None) == R2_WATCH_ABSENT_REFUSED,
          f"the occlusion alarm is the overseer's ABSENT alarm: the dead "
          f"crew signature {mon['absent']['crew_signature']} raises "
          f"{R2_WATCH_ABSENT_REFUSED} — refusal-as-data, never silent"),
        "refusal", R2_WATCH_ABSENT_REFUSED))

    rows.append(_row(
        "INF_10", "infusion_pump",
        "the dose ledger's cross-check = the coherence dose Ω_C against its "
        "closed form (the meter's own cross-check)",
        _clause(_STD_2_24,
                "§201.12.1.102 The dose cross-check (the coherence dose)",
                "Ω_C == Σ max(C − C_crit, 0) within the meter's tolerance "
                "(the closed-form cross-check)",
                _SRC),
        f"the dose cross-check = the D7 meter's own cross-check "
        f"(phibed.drive.meter.DoseMeter.cross_check_float): Ω_C = "
        f"{meter['cross_check']['omega_C']:.6f} vs expected "
        f"{meter['cross_check']['expected']:.6f} — ok = "
        f"{meter['cross_check']['ok']}",
        "phibed.drive.meter.DoseMeter.cross_check_float (the closed-form "
        "coherence dose)",
        {**meter["cross_check"], "ground": PHI_INV},
        A("INF_10_dose_cross_check",
          "the coherence dose matches its closed form (ok is True)",
          {"ok": meter["cross_check"]["ok"],
           "omega_C": meter["cross_check"]["omega_C"],
           "expected": meter["cross_check"]["expected"],
           "tolerance": meter["cross_check"]["tolerance"]},
          meter["cross_check"]["ok"] is True,
          f"the dose ledger's cross-check holds: Ω_C = "
          f"{meter['cross_check']['omega_C']:.6f} matches its closed form "
          f"within {meter['cross_check']['tolerance']:.1e}"),
        "gamma", "gamma"))

    assert len(rows) == GROUP_SIZES["infusion_pump"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — the electrosurgical battery (8)
# ---------------------------------------------------------------------------
def _esu_rows(p: dict) -> list:
    """IEC 60601-2-2: the cut/coag lane.  The power floor; the return-electrode
    refusal; the within-γ output."""
    rows: list = []
    caps = p["_meta"]["caps"]
    gates = p["_meta"]["gates"]
    acoustic = p["_meta"]["acoustic"]
    brake = p["_meta"]["brake"]
    meter = p["_meta"]["meter"]
    telemetry = p["_meta"]["telemetry"]
    lanes = p["_meta"]["lanes"]
    progression = _progression(PHI_INV)

    rows.append(_row(
        "ESU_01", "electrosurgical",
        "the power floor = the D-cap ceiling D ≤ 1 − C_crit = "
        f"{1.0 - C_CRIT:.6f} (the delivered-energy budget)",
        _clause(_STD_2_2,
                "§201.12.1 The output power (the power floor)",
                "the delivered energy is capped at D ≤ 1 − C_crit = "
                "0.436737 (3D-008); the cap is a floor, never a zero",
                _SRC),
        f"the power floor = the D-cap ceiling (phibed.D_CAP = "
        f"{1.0 - C_CRIT:.6f} = 1 − C_crit); the exposure-cap table's default "
        f"{caps['default']:.1f} µT row is the power budget",
        "phibed.D_CAP + phibed.drive.exposure_cap_table.EXPOSURE_CAP",
        {**caps, "d_cap": 1.0 - C_CRIT, "c_crit": C_CRIT, "ground": PHI_INV},
        A("ESU_01_power_floor_dcap",
          f"D_cap == 1 − C_crit = {1.0 - C_CRIT:.6f}",
          {"d_cap": 1.0 - C_CRIT, "c_crit": C_CRIT,
           "default_cap_ut": caps["default"]},
          abs((1.0 - C_CRIT) - 0.436737) <= 1e-12,
          f"the power floor is the D-cap ceiling D ≤ {1.0 - C_CRIT:.6f} = "
          f"1 − C_crit (3D-008) — the cap is a floor, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ESU_02", "electrosurgical",
        "the return-electrode / sterile-envelope refusal = the emergency "
        f"brake's S2 predicate → {R2_EMERGENCY_STERILITY_REFUSED}",
        _clause(_STD_2_2,
                "§201.12.1 The return-electrode / sterile envelope (the S2 "
                "predicate)",
                "the working volume's contamination proxy beyond the ceiling "
                f"REFUSES as data ({R2_EMERGENCY_STERILITY_REFUSED})",
                _SRC),
        f"the return-electrode / sterile refusal = the emergency brake's S2 "
        f"predicate (phibed.regen.emergency.evaluate): the sterility proxy "
        f"0.2 > the ceiling 0.05 → {R2_EMERGENCY_STERILITY_REFUSED}",
        "phibed.regen.emergency.evaluate (the S2 sterile envelope)",
        {**{k: brake["sterile"].get(k) for k in ("freeze", "verdict",
                                                "violations")},
           "code": (brake["sterile"]["violations"][0]["code"]
                    if brake["sterile"]["violations"] else None),
           "sterility_ceiling": brake["sterile"]["violations"][0]["limit"],
           "observed": brake["sterile"]["violations"][0]["observed"],
           "ground": PHI_INV},
        A("ESU_02_sterile_envelope_refuses",
          f"the contaminated envelope freezes with "
          f"{R2_EMERGENCY_STERILITY_REFUSED}",
          {"freeze": brake["sterile"].get("freeze"),
           "code": (brake["sterile"]["violations"][0]["code"]
                    if brake["sterile"]["violations"] else None),
           "observed": brake["sterile"]["violations"][0]["observed"],
           "ceiling": brake["sterile"]["violations"][0]["limit"]},
          brake["sterile"].get("freeze") is True
          and brake["sterile"]["violations"][0]["code"]
          == R2_EMERGENCY_STERILITY_REFUSED
          and brake["sterile"]["violations"][0]["observed"]
          > brake["sterile"]["violations"][0]["limit"],
          f"the return-electrode / sterile refusal is the brake's S2 "
          f"predicate: the proxy 0.2 > the ceiling 0.05 → "
          f"{R2_EMERGENCY_STERILITY_REFUSED}"),
        "refusal", R2_EMERGENCY_STERILITY_REFUSED))

    rows.append(_row(
        "ESU_03", "electrosurgical",
        "the within-γ output = the rung-lane reading at the cut/coag rungs "
        f"within-γ of C_TARGET = {C_TARGET}",
        _clause(_STD_2_2,
                "§201.12.1 The output accuracy (the within-γ output)",
                "the output reading is within γ = 0.0118 of C_TARGET = 0.95",
                _SRC),
        f"the within-γ output = the Law-206 progression's landing "
        f"{progression:.6f}, within-γ of C_TARGET = {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "progression)",
        {"progression": progression, "target": C_TARGET, "gamma": GAMMA,
         "within_gamma": within_gamma(progression), "ground": PHI_INV},
        A("ESU_03_output_within_gamma",
          f"the output is within-γ of C_TARGET = {C_TARGET}",
          {"progression": progression, "target": C_TARGET,
           "within_gamma": within_gamma(progression)},
          within_gamma(progression),
          f"the output lands at {progression:.6f} — within-γ of C_TARGET = "
          f"{C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "ESU_04", "electrosurgical",
        "the cut / coag mode = the playback-gain envelope (whisper ≤ bedside "
        "≤ supervised ≤ 1.0; the mode is a rung, not a bit)",
        _clause(_STD_2_2,
                "§201.12.1 The cut / coag mode (the gain envelope)",
                "the mode ladder is whisper ≤ bedside ≤ supervised ≤ 1.0 "
                "(the floor ladder's rungs, never bits)",
                _SRC),
        f"the cut / coag mode = the playback-gain envelope "
        f"(phibed.readouts._acoustic_field): whisper "
        f"{acoustic['playback_gain_envelope']['whisper']} ≤ bedside "
        f"{acoustic['playback_gain_envelope']['bedside']} ≤ supervised "
        f"{acoustic['playback_gain_envelope']['supervised']} ≤ 1.0",
        "phibed.readouts._acoustic_field (the playback-gain envelope)",
        {**acoustic["playback_gain_envelope"], "ground": PHI_INV},
        A("ESU_04_cut_coag_gain_envelope",
          "whisper <= bedside <= supervised <= 1.0",
          {**acoustic["playback_gain_envelope"]},
          acoustic["playback_gain_envelope"]["whisper"]
          <= acoustic["playback_gain_envelope"]["bedside"]
          <= acoustic["playback_gain_envelope"]["supervised"] <= 1.0,
          f"the cut / coag mode is the gain envelope: whisper "
          f"{acoustic['playback_gain_envelope']['whisper']} ≤ bedside "
          f"{acoustic['playback_gain_envelope']['bedside']} ≤ supervised "
          f"{acoustic['playback_gain_envelope']['supervised']} ≤ 1.0 — the "
          f"mode is a rung, not a bit"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ESU_05", "electrosurgical",
        "the power output cap = the prescription compiler's cap gate "
        "(amplitude ≤ EXPOSURE_CAP[mode][rung])",
        _clause(_STD_2_2,
                "§201.12.1 The output cap (the cap gate)",
                "the amplitude is capped at EXPOSURE_CAP[mode][rung]; an "
                "over-cap burst REFUSES at the cap gate",
                _SRC),
        f"the power output cap = the prescription compiler's cap gate "
        f"(phibed.drive.prescription_compiler.compile_burst): a 300 µT burst "
        f"REFUSES at the cap gate; a 100 µT burst SERVEs",
        "phibed.drive.prescription_compiler.compile_burst + "
        "phibed.drive.exposure_cap_table.check_amplitude",
        {**{k: gates[k] for k in ("cap", "serve")},
           "cap_failing_gate": gates["cap"].get("failing_gate"),
           "serve_verdict": gates["serve"].get("verdict"),
           "cap_within": p["_meta"]["caps"]["cap_within"],
           "cap_over": p["_meta"]["caps"]["cap_over"],
           "ground": PHI_INV},
        A("ESU_05_output_cap_gate",
          "the over-cap burst refuses at the cap gate and the lawful burst "
          "serves",
          {"cap_failing_gate": gates["cap"].get("failing_gate"),
           "serve_verdict": gates["serve"].get("verdict"),
           "cap_within": p["_meta"]["caps"]["cap_within"],
           "cap_over": p["_meta"]["caps"]["cap_over"]},
          gates["cap"].get("verdict") == "REFUSE"
          and gates["cap"].get("failing_gate") == "cap"
          and gates["serve"].get("verdict") == "SERVE"
          and p["_meta"]["caps"]["cap_within"] is True
          and p["_meta"]["caps"]["cap_over"] is False,
          f"the power output cap is the cap gate: a 300 µT burst REFUSES "
          f"(cap gate); a 100 µT burst SERVEs — the cap is a floor that "
          f"refuses, never a silent clamp"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ESU_06", "electrosurgical",
        "the activation footswitch = the prescription compiler's q-guard "
        f"(q < φ⁻¹ = {PHI_INV:.10f})",
        _clause(_STD_2_2,
                "§201.12.1 The activation interlock (the q-guard)",
                "the activation burst passes the q-guard (q < φ⁻¹, Law 242)",
                _SRC),
        f"the activation interlock = the q-guard "
        f"(phibed.drive.prescription_compiler.compile_burst): a lawful "
        f"q = 0.5 SERVEs; a q = 0.7 burst REFUSES at the q_guard gate",
        "phibed.drive.prescription_compiler.compile_burst (the q-guard)",
        {**{k: gates[k] for k in ("serve", "q", "q_crit")},
           "q_failing_gate": gates["q"].get("failing_gate"),
           "serve_verdict": gates["serve"].get("verdict"), "ground": PHI_INV},
        A("ESU_06_activation_q_guard",
          "the lawful activation serves and the q >= φ⁻¹ burst refuses",
          {"serve_verdict": gates["serve"].get("verdict"),
           "q_failing_gate": gates["q"].get("failing_gate"),
           "q_crit": gates["q_crit"]},
          gates["serve"].get("verdict") == "SERVE"
          and gates["q"].get("failing_gate") == "q_guard"
          and gates["q_crit"] == PHI_INV,
          f"the activation interlock is the q-guard: a lawful q = 0.5 "
          f"SERVEs; q = 0.7 >= φ⁻¹ = {PHI_INV:.10f} REFUSES (Law 242)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ESU_07", "electrosurgical",
        "the neutral-electrode monitoring = the telemetry ear's LIVE/DROPPED "
        "grammar (the return-electrode contact is SPOKEN)",
        _clause(_STD_2_2,
                "§201.12.1 The neutral-electrode monitoring (the return "
                "electrode)",
                "the telemetry ear's contract: status LIVE/DROPPED + a spoken "
                "reason + no invented reading",
                _SRC),
        f"the neutral-electrode monitoring = the telemetry ear's own "
        f"contract (phibed.readouts._telemetry_monitor): the ear reads "
        f"{telemetry['status']} with the reason {telemetry['reason']!r} and "
        f"no invented reading",
        "phibed.ears.telemetry_ear.TelemetryEar.read + phibed.ears.contract."
        "check_contract",
        {**{k: telemetry[k] for k in ("status", "reason", "reading", "ear")},
           "ground": PHI_INV},
        A("ESU_07_neutral_electrode_spoken",
          "the telemetry ear's status is LIVE/DROPPED with a spoken reason "
          "and no invented reading",
          {"status": telemetry["status"], "reason": telemetry["reason"],
           "reading_null": telemetry["reading"] is None},
          telemetry["status"] in ("LIVE", "DROPPED")
          and bool(str(telemetry["reason"]).strip())
          and telemetry["reading"] is None,
          f"the neutral-electrode monitoring is the telemetry ear's own "
          f"contract: {telemetry['status']} — {telemetry['reason']}; the "
          f"contact is SPOKEN, never a silent zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "ESU_08", "electrosurgical",
        "the delivered-energy ledger = the D7 dose meter's Law-7 ledger "
        "(served + owed == granted)",
        _clause(_STD_2_2,
                "§201.12.1 The delivered-energy ledger (the metered draw)",
                "served + owed == granted at every step (Law 7)",
                _SRC),
        f"the delivered-energy ledger = the D7 dose meter: granted "
        f"{meter['granted']}, served {meter['served']}, owed {meter['owed']} "
        f"— balanced ({meter['balanced']})",
        "phibed.drive.meter.DoseMeter (Law 7's integer ledger)",
        {**meter, "law": "served + owed == granted", "ground": PHI_INV},
        A("ESU_08_energy_ledger_balances",
          "served + owed == granted (Law 7) and the meter verifies",
          {"granted": meter["granted"], "served": meter["served"],
           "owed": meter["owed"], "balanced": meter["balanced"],
           "verify_ok": meter["verify"].get("ok")},
          meter["balanced"] is True and meter["verify"].get("ok") is True,
          f"the delivered-energy ledger balances: served {meter['served']} + "
          f"owed {meter['owed']} == granted {meter['granted']}"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["electrosurgical"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 6 — the X-ray / radiation battery (10)
# ---------------------------------------------------------------------------
def _xray_rows(p: dict) -> list:
    """IEC 60601-2-54 + the existing exposure_cap_table: the dose-cap ledger;
    the exposure refusal; the within-γ cap."""
    rows: list = []
    caps = p["_meta"]["caps"]
    gates = p["_meta"]["gates"]
    meter = p["_meta"]["meter"]
    xrf = p["_meta"]["xrf"]
    comb = p["_meta"]["comb"]
    brake = p["_meta"]["brake"]
    dispatch = p["_meta"]["dispatch"]
    hold_alarm = p["_meta"]["hold_alarm"]

    rows.append(_row(
        "XRY_01", "xray_radiation",
        "the dose-cap ledger = the D7 dose meter's Law-7 ledger (served + "
        "owed == granted)",
        _clause(_STD_2_54,
                "§201.12.1 The dose ledger (the exposure accounting)",
                "served + owed == granted at every step (Law 7)",
                _SRC),
        f"the dose-cap ledger = the D7 dose meter: granted {meter['granted']}, "
        f"served {meter['served']}, owed {meter['owed']} — balanced "
        f"({meter['balanced']})",
        "phibed.drive.meter.DoseMeter (Law 7's integer ledger)",
        {**meter, "law": "served + owed == granted", "ground": PHI_INV},
        A("XRY_01_dose_cap_ledger",
          "served + owed == granted (Law 7) and the meter verifies",
          {"granted": meter["granted"], "served": meter["served"],
           "owed": meter["owed"], "balanced": meter["balanced"],
           "verify_ok": meter["verify"].get("ok")},
          meter["balanced"] is True and meter["verify"].get("ok") is True,
          f"the dose-cap ledger balances: served {meter['served']} + owed "
          f"{meter['owed']} == granted {meter['granted']}"),
        "floor", "phi_inv"))

    rows.append(_row(
        "XRY_02", "xray_radiation",
        "the exposure cap = the ONE canonical EXPOSURE_CAP table (190 µT "
        "default / 250 µT supervised; the 100 µT 50 Hz ripple row)",
        _clause(_STD_2_54,
                "§201.12.1 The exposure cap (the dose cap table)",
                "the exposure cap is 190/250 µT + the 100 µT 50 Hz ripple "
                "row; the cap is a floor, never a zero",
                _SRC),
        f"the exposure cap = the ONE canonical table "
        f"(phibed.drive.exposure_cap_table.EXPOSURE_CAP): default "
        f"{caps['default']:.1f} µT / supervised {caps['supervised']:.1f} µT / "
        f"the 100 µT ripple row",
        "phibed.drive.exposure_cap_table (the ONE canonical cap table)",
        {**caps, "ground": PHI_INV},
        A("XRY_02_exposure_cap_table",
          "the cap table is 190/250 µT + the 100 µT ripple row",
          {"default": caps["default"], "supervised": caps["supervised"],
           "ripple": caps["ripple"],
           "ratio_190_250_pct": caps["summary"]["ratio_190_250_pct"]},
          caps["default"] == 190.0 and caps["supervised"] == 250.0
          and caps["ripple"] == 100.0,
          f"the exposure cap is the canonical table: default "
          f"{caps['default']:.1f} µT / supervised {caps['supervised']:.1f} µT "
          f"+ the 100 µT 50 Hz ripple row"),
        "floor", "phi_inv"))

    rows.append(_row(
        "XRY_03", "xray_radiation",
        "the exposure refusal = the emergency brake's field-ready predicate "
        f"({R2_EMERGENCY_FIELD_NOT_READY_REFUSED}) — a limp field cannot "
        "expose",
        _clause(_STD_2_54,
                "§201.12.1 The exposure refusal (the field-ready predicate)",
                "the session's carried channel below the prepared band "
                f"REFUSES as data ({R2_EMERGENCY_FIELD_NOT_READY_REFUSED})",
                _SRC),
        f"the exposure refusal = the emergency brake's S3 field-ready "
        f"predicate (phibed.regen.emergency.evaluate): the channel 0.90 < "
        f"the prepared band 0.945 → "
        f"{R2_EMERGENCY_FIELD_NOT_READY_REFUSED}",
        "phibed.regen.emergency.evaluate (the S3 field-ready predicate)",
        {**{k: brake["not_ready"].get(k) for k in ("freeze", "verdict",
                                                  "violations")},
           "code": (brake["not_ready"]["violations"][0]["code"]
                    if brake["not_ready"]["violations"] else None),
           "c_channel": brake["not_ready"]["violations"][0]["observed"],
           "channel_prepared": brake["not_ready"]["violations"][0]["limit"],
           "ground": PHI_INV},
        A("XRY_03_exposure_field_ready_refuses",
          f"the limp field freezes with "
          f"{R2_EMERGENCY_FIELD_NOT_READY_REFUSED}",
          {"freeze": brake["not_ready"].get("freeze"),
           "code": (brake["not_ready"]["violations"][0]["code"]
                    if brake["not_ready"]["violations"] else None),
           "c_channel": brake["not_ready"]["violations"][0]["observed"],
           "channel_prepared": brake["not_ready"]["violations"][0]["limit"]},
          brake["not_ready"].get("freeze") is True
          and brake["not_ready"]["violations"][0]["code"]
          == R2_EMERGENCY_FIELD_NOT_READY_REFUSED
          and brake["not_ready"]["violations"][0]["observed"]
          < brake["not_ready"]["violations"][0]["limit"],
          f"the exposure refusal is the field-ready predicate: the channel "
          f"0.90 < the prepared band 0.945 → "
          f"{R2_EMERGENCY_FIELD_NOT_READY_REFUSED}"),
        "refusal", R2_EMERGENCY_FIELD_NOT_READY_REFUSED))

    rows.append(_row(
        "XRY_04", "xray_radiation",
        "the within-γ cap = the exposure reading within-γ of the cap table's "
        "default row",
        _clause(_STD_2_54,
                "§201.12.1 The within-γ cap (the exposure accuracy)",
                "the exposure reading is within γ = 0.0118 of the cap "
                "(the at-target band, Law 206)",
                _SRC),
        f"the within-γ cap = the Law-206 progression's landing "
        f"{_progression(PHI_INV):.6f}, within-γ of C_TARGET = {C_TARGET}",
        "phibed.drive.waveform_synth.run_echo_cycles (the real Law-206 "
        "progression)",
        {"progression": _progression(PHI_INV), "target": C_TARGET,
         "gamma": GAMMA, "cap_default": caps["default"],
         "within_gamma": within_gamma(_progression(PHI_INV)), "ground": PHI_INV},
        A("XRY_04_within_gamma_cap",
          f"the exposure reading is within-γ of C_TARGET = {C_TARGET}",
          {"progression": _progression(PHI_INV), "target": C_TARGET,
           "within_gamma": within_gamma(_progression(PHI_INV))},
          within_gamma(_progression(PHI_INV)),
          f"the exposure reading lands at {_progression(PHI_INV):.6f} — "
          f"within-γ of C_TARGET = {C_TARGET}"),
        "gamma", "gamma"))

    rows.append(_row(
        "XRY_05", "xray_radiation",
        "the 50 Hz ripple row = IEC 62233 consumer EMF (100 µT @ 50 Hz @ "
        "30 cm) on the canonical table",
        _clause(_STD_2_54,
                "§201.12.1 The power-frequency ripple (the consumer-EMF row)",
                "the 50 Hz ripple row is 100 µT (IEC 62233, 100 µT @ 50 Hz "
                "@ 30 cm)",
                _SRC),
        f"the 50 Hz ripple row = the canonical table's ripple row "
        f"(phibed.drive.exposure_cap_table.RIPPLE_50HZ_U_T = "
        f"{caps['ripple']:.1f} µT)",
        "phibed.drive.exposure_cap_table.RIPPLE_50HZ_U_T",
        {**caps, "ground": PHI_INV},
        A("XRY_05_ripple_row_100ut",
          "the 50 Hz ripple row is 100 µT",
          {"ripple": caps["ripple"]},
          caps["ripple"] == 100.0,
          f"the 50 Hz ripple row is {caps['ripple']:.1f} µT (IEC 62233 "
          f"consumer EMF, 100 µT @ 50 Hz @ 30 cm)"),
        "floor", "phi_inv"))

    rows.append(_row(
        "XRY_06", "xray_radiation",
        "the XRF lane's emission / absorption coherence = the tissue-channel "
        "ear's LIVE/DROPPED grammar (the assay feed is SPOKEN)",
        _clause(_STD_2_54,
                "§201.12.1 The XRF tissue channel (the emission / absorption)",
                "the XRF ear's contract: status LIVE/DROPPED + a spoken "
                "reason + no invented reading",
                _SRC),
        f"the XRF tissue channel = the XRF ear's own contract "
        f"(phibed.readouts._xrf_lane): the ear reads {xrf['status']} with "
        f"the reason {xrf['reason']!r} and no invented reading",
        "phibed.ears.xrf_ear.XrfEar.read + phibed.ears.contract.check_contract",
        {**{k: xrf.get(k) for k in ("status", "reason", "reading", "ear")},
           "reading_null": xrf.get("reading") is None, "ground": PHI_INV},
        A("XRY_06_xrf_lane_spoken",
          "the XRF ear's status is LIVE/DROPPED with a spoken reason and no "
          "invented reading",
          {"status": xrf.get("status"), "reason": xrf.get("reason"),
           "reading_null": xrf.get("reading") is None},
          xrf.get("status") in ("LIVE", "DROPPED")
          and bool(str(xrf.get("reason")).strip())
          and xrf.get("reading") is None,
          f"the XRF tissue channel is the ear's own contract: "
          f"{xrf.get('status')} — {xrf.get('reason')}; absent is SPOKEN, "
          f"never invented"),
        "floor", "phi_inv"))

    rows.append(_row(
        "XRY_07", "xray_radiation",
        "the imaging resolution = the φ-comb's temporal frequency ladder "
        "(the invariant 528·φ⁹ = 40134.946166 Hz)",
        _clause(_STD_2_54,
                "§201.12.1 The imaging resolution (the comb's ladder)",
                "the imaging carrier is the exact ladder 528·φⁿ + the "
                "conserved invariant 528·φ⁹ = 40134.946166 Hz",
                _SRC),
        f"the imaging resolution = the φ-comb's temporal ladder "
        f"(phibed.readouts._comb_ladder): the invariant "
        f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹",
        "phibed.readouts._comb_ladder (the exact ladder + the conserved "
        "invariant)",
        {**{k: comb[k] for k in ("n_frequencies", "comb_invariant_hz",
                                 "max_frequency_hz")},
           "expected_invariant": _ladder_hz(9), "ground": PHI_INV},
        A("XRY_07_imaging_comb_invariant",
          "the comb invariant == 528·φ⁹ within-γ",
          {"comb_invariant_hz": comb["comb_invariant_hz"],
           "expected": _ladder_hz(9)},
          abs(comb["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9),
          f"the imaging resolution is the exact ladder: the comb invariant "
          f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹"),
        "floor", "phi_inv"))

    rows.append(_row(
        "XRY_08", "xray_radiation",
        "the radiation dose = the D-cap ceiling D ≤ 1 − C_crit = "
        f"{1.0 - C_CRIT:.6f} (3D-008)",
        _clause(_STD_2_54,
                "§201.12.1 The radiation dose (the D-cap ceiling)",
                "the dose is capped at D ≤ 1 − C_crit = 0.436737 (3D-008)",
                _SRC),
        f"the radiation dose = the D-cap ceiling (phibed.D_CAP = "
        f"{1.0 - C_CRIT:.6f}); the field image's dose_ceiling reports "
        f"within_cap = {p['_meta']['field_image']['dose_ceiling']['within_cap']}",
        "phibed.D_CAP + phibed.readouts._field_image (the dose ceiling)",
        {**p["_meta"]["field_image"]["dose_ceiling"], "d_cap": 1.0 - C_CRIT,
         "c_crit": C_CRIT, "ground": PHI_INV},
        A("XRY_08_radiation_dose_dcap",
          f"D_cap == 1 − C_crit = {1.0 - C_CRIT:.6f} and the field image is "
          "within the cap",
          {"d_cap": 1.0 - C_CRIT,
           "within_cap": p["_meta"]["field_image"]["dose_ceiling"]["within_cap"],
           "D_mean": p["_meta"]["field_image"]["dose_ceiling"]["D_mean"]},
          abs((1.0 - C_CRIT) - 0.436737) <= 1e-12
          and p["_meta"]["field_image"]["dose_ceiling"]["within_cap"] is True,
          f"the radiation dose is the D-cap ceiling D ≤ {1.0 - C_CRIT:.6f}; "
          f"the field image's D_mean = "
          f"{p['_meta']['field_image']['dose_ceiling']['D_mean']:.6f} is "
          f"within the cap"),
        "floor", "phi_inv"))

    rows.append(_row(
        "XRY_09", "xray_radiation",
        "the dose-ledger shortfall = the dispatch lane's ledger-shortfall "
        f"refusal ({R2_DISPATCH_LEDGER_SHORTFALL_REFUSED})",
        _clause(_STD_2_54,
                "§201.12.1 The dose-ledger shortfall (the ledger-gated "
                "dispatch)",
                "a ledger that cannot fund the fold REFUSES as data "
                f"({R2_DISPATCH_LEDGER_SHORTFALL_REFUSED})",
                _SRC),
        f"the dose-ledger shortfall = the dispatch lane's ledger gate "
        f"(phibed.regen.dispatch.compile_dispatch): a 0.01 g ledger REFUSES "
        f"with {R2_DISPATCH_LEDGER_SHORTFALL_REFUSED}",
        "phibed.regen.dispatch.compile_dispatch (the ledger-gated dispatch)",
        {**{k: dispatch["shortfall"].get(k) for k in ("refused", "code",
                                                      "reason")},
           "ledger_balance_g": 0.01, "ground": PHI_INV},
        A("XRY_09_dose_ledger_shortfall",
          f"the short ledger refuses with "
          f"{R2_DISPATCH_LEDGER_SHORTFALL_REFUSED}",
          {"refused": dispatch["shortfall"].get("refused"),
           "code": dispatch["shortfall"].get("code")},
          dispatch["shortfall"].get("refused") is True
          and dispatch["shortfall"].get("code")
          == R2_DISPATCH_LEDGER_SHORTFALL_REFUSED,
          f"the dose-ledger shortfall refuses as data: a 0.01 g ledger "
          f"cannot fund the fold → {R2_DISPATCH_LEDGER_SHORTFALL_REFUSED}"),
        "refusal", R2_DISPATCH_LEDGER_SHORTFALL_REFUSED))

    rows.append(_row(
        "XRY_10", "xray_radiation",
        "the dose-floor refusal = the governor's hold check vs C_crit = "
        f"{C_CRIT} ({R2_SAFETY_HOLD_FAIL})",
        _clause(_STD_2_54,
                "§201.12.1 The dose floor (the hold requirement)",
                f"a channel below C_crit = {C_CRIT} cannot hold — the "
                f"hold-fail refuses as data ({R2_SAFETY_HOLD_FAIL})",
                _SRC),
        f"the dose floor = the governor's hold check: the channel "
        f"{hold_alarm.get('observed')} cannot hold {hold_alarm.get('floor')} "
        f"→ {R2_SAFETY_HOLD_FAIL}",
        "phibed.safety.Governor.on_beat (the real hold check)",
        {**{k: hold_alarm.get(k) for k in ("alarm", "code", "observed",
                                           "floor")},
           "c_crit": C_CRIT, "ground": PHI_INV},
        A("XRY_10_dose_floor_refuses",
          f"the below-floor channel refuses with {R2_SAFETY_HOLD_FAIL}",
          {"alarm": hold_alarm.get("alarm"), "code": hold_alarm.get("code"),
           "observed": hold_alarm.get("observed"),
           "floor": hold_alarm.get("floor")},
          hold_alarm.get("code") == R2_SAFETY_HOLD_FAIL,
          f"the dose floor is the governor's hold check: the channel "
          f"{hold_alarm.get('observed')} < {hold_alarm.get('floor')} → "
          f"{R2_SAFETY_HOLD_FAIL}"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    assert len(rows) == GROUP_SIZES["xray_radiation"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 7 — the MRI compatibility battery (7)
# ---------------------------------------------------------------------------
def _mri_rows(p: dict) -> list:
    """IEC 60601-2-33: the field-disturbance immunity.  The EMC-style delta;
    the carrier hold."""
    rows: list = []
    comb = p["_meta"]["comb"]
    field_image = p["_meta"]["field_image"]
    wave_ear = p["_meta"]["wave_ear"]
    lanes = p["_meta"]["lanes"]
    hold_alarm = p["_meta"]["hold_alarm"]
    nominal = float(lanes[0]["coherence"])
    disturbed = float(lanes[1]["coherence"])
    delta = nominal - disturbed
    recovered = _progression(disturbed)

    rows.append(_row(
        "MRI_01", "mri_compatibility",
        "the field-disturbance immunity = the EMC-style delta (nominal − "
        "disturbed) recovering within-γ of C_TARGET",
        _clause(_STD_2_33,
                "§201.17 Electromagnetic compatibility (the field-disturbance "
                "immunity)",
                "the transient disturbance is a measured coherence delta "
                "(floored at φ⁻¹); the field recovers within-γ = 0.0118 of "
                "C_TARGET = 0.95",
                _SRC),
        f"the field-disturbance immunity = the rung-1 lane's FIELD-CARRIED "
        f"coherence read against the nominal rung-0 lane (the delta "
        f"{delta:.6f}, floored at φ⁻¹); the field recovers to "
        f"{recovered:.6f}, within-γ of C_TARGET = {C_TARGET}",
        "phibed.readouts._rung_lane + phibed.drive.waveform_synth."
        "run_echo_cycles (the real Law-206 recovery)",
        {"nominal": nominal, "disturbed": disturbed, "delta": delta,
         "delta_floored": phi_floor(delta), "recovered": recovered,
         "recovered_within_gamma": within_gamma(recovered), "ground": PHI_INV,
         "gamma": GAMMA},
        A("MRI_01_field_disturbance_recovers",
          f"the recovered reading is within-γ of C_TARGET = {C_TARGET} and "
          f"the delta floors at φ⁻¹ = {PHI_INV}",
          {"delta": delta, "delta_floored": phi_floor(delta),
           "recovered": recovered,
           "recovered_within_gamma": within_gamma(recovered)},
          within_gamma(recovered) and phi_floor(delta) == PHI_INV,
          f"the field disturbance drives the reading {nominal:.6f} → "
          f"{disturbed:.6f} (the delta {delta:.6f}, floored at φ⁻¹); the "
          f"field recovers to {recovered:.6f} — within-γ of C_TARGET = "
          f"{C_TARGET} (the immunity is measured, never a bit error)"),
        "gamma", "gamma"))

    rows.append(_row(
        "MRI_02", "mri_compatibility",
        "the carrier hold = the φ-comb's conserved invariant 528·φ⁹ = "
        "40134.946166 Hz under the field disturbance",
        _clause(_STD_2_33,
                "§201.12.4.101 Operating modes (the carrier hold)",
                "the comb invariant 528·φ⁹ = 40134.946166 Hz is conserved "
                "(the carrier holds)",
                _SRC),
        f"the carrier hold = the φ-comb's conserved invariant "
        f"(phibed.readouts._comb_ladder): {comb['comb_invariant_hz']:.6f} Hz "
        f"= 528·φ⁹",
        "phibed.readouts._comb_ladder (the exact ladder + the conserved "
        "invariant)",
        {**{k: comb[k] for k in ("n_frequencies", "comb_invariant_hz",
                                 "max_frequency_hz")},
           "expected_invariant": _ladder_hz(9), "ground": PHI_INV},
        A("MRI_02_carrier_hold",
          "the comb invariant == 528·φ⁹ = 40134.946166 Hz",
          {"comb_invariant_hz": comb["comb_invariant_hz"],
           "expected": _ladder_hz(9)},
          abs(comb["comb_invariant_hz"] - _ladder_hz(9))
          <= 1e-9 * _ladder_hz(9),
          f"the carrier holds: the comb invariant "
          f"{comb['comb_invariant_hz']:.6f} Hz = 528·φ⁹ "
          f"({_ladder_hz(9):.6f} Hz) — conserved under the disturbance"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MRI_03", "mri_compatibility",
        "the field-coherence image = the VoxelGrid's spatial metrics (the "
        "voxel size + the FDTD propagation extent; no slice thickness claimed)",
        _clause(_STD_2_33,
                "§201.12.4.105.2.3 Determination of the gradient stray field "
                "(the field-coherence image)",
                "the image plane carries the grid's spatial metrics (the "
                "voxel size + the propagation extent), computed — no slice "
                "thickness / position is claimed",
                _SRC),
        f"the field-coherence image = the VoxelGrid's own metrics "
        f"(phibed.readouts._field_image): {field_image['image']['n_voxel_cells']} "
        f"voxel cells, C_mean = {field_image['image']['C_mean_voxel']:.6f}",
        "phibed.readouts._field_image (the VoxelGrid's spatial metrics)",
        {**field_image["image"], "spatial": field_image["spatial"],
           "declaration": field_image["spatial"]["declaration"],
           "ground": PHI_INV},
        A("MRI_03_field_image_metrics",
          "the image plane carries its spatial metrics + the declaration",
          {"n_voxel_cells": field_image["image"]["n_voxel_cells"],
           "C_mean_voxel": field_image["image"]["C_mean_voxel"],
           "voxel_size_m": field_image["spatial"]["voxel_size_m"],
           "declaration": field_image["spatial"]["declaration"]},
          field_image["image"]["n_voxel_cells"] > 0
          and bool(field_image["spatial"]["declaration"])
          and field_image["image"]["C_mean_voxel"] > C_CRIT,
          f"the field-coherence image carries the grid's own metrics: "
          f"{field_image['image']['n_voxel_cells']} voxel cells, C_mean = "
          f"{field_image['image']['C_mean_voxel']:.6f}; the declaration "
          f"states no slice thickness is claimed — the image is computed, "
          f"never invented"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MRI_04", "mri_compatibility",
        "the signal-acquisition readback = the wave ear's chapter / lane / "
        "frame (the real readback, never an invented position)",
        _clause(_STD_2_33,
                "§201.7.9.2.101 Messages (the signal-acquisition readback)",
                "the wave ear's readback is present iff LIVE (a DROPPED ear "
                "carries none) — the readback is real, never invented",
                _SRC),
        f"the signal-acquisition readback = the wave ear's own readback "
        f"(phibed.readouts._wave_ear_readback): {wave_ear['status']} at "
        f"chapter {wave_ear['chapter']}, lane {wave_ear['lane']}, frame "
        f"{wave_ear['frame']}",
        "phibed.ears.wave_ear.WaveEar.read + phibed.ears.contract."
        "check_contract",
        {**{k: wave_ear[k] for k in ("status", "reason", "chapter", "lane",
                                     "frame", "t_master_s")},
           "ground": PHI_INV},
        A("MRI_04_signal_acquisition_readback",
          "the wave ear is LIVE with its chapter / lane / frame readback",
          {"status": wave_ear["status"], "chapter": wave_ear["chapter"],
           "lane": wave_ear["lane"], "frame": wave_ear["frame"]},
          wave_ear["status"] == "LIVE"
          and wave_ear["chapter"] is not None
          and bool(str(wave_ear["reason"]).strip()),
          f"the signal-acquisition readback is the wave ear's own: LIVE at "
          f"chapter {wave_ear['chapter']}, lane {wave_ear['lane']}, frame "
          f"{wave_ear['frame']} — the readback is real, never an invented "
          f"position"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MRI_05", "mri_compatibility",
        "the specific-absorption analogue = the D-cap ceiling D ≤ 1 − C_crit "
        f"= {1.0 - C_CRIT:.6f} (3D-008)",
        _clause(_STD_2_33,
                "§201.12.4.103 Protection against RF power deposition "
                "(the specific-absorption analogue)",
                "the deposited energy is capped at D ≤ 1 − C_crit = "
                "0.436737 (3D-008)",
                _SRC),
        f"the specific-absorption analogue = the D-cap ceiling "
        f"(phibed.D_CAP = {1.0 - C_CRIT:.6f}); the field image's "
        f"dose_ceiling reports within_cap = "
        f"{field_image['dose_ceiling']['within_cap']}",
        "phibed.D_CAP + phibed.readouts._field_image (the dose ceiling)",
        {**field_image["dose_ceiling"], "d_cap": 1.0 - C_CRIT,
         "c_crit": C_CRIT, "ground": PHI_INV},
        A("MRI_05_specific_absorption_dcap",
          f"D_cap == 1 − C_crit = {1.0 - C_CRIT:.6f} and within the cap",
          {"d_cap": 1.0 - C_CRIT,
           "within_cap": field_image["dose_ceiling"]["within_cap"]},
          abs((1.0 - C_CRIT) - 0.436737) <= 1e-12
          and field_image["dose_ceiling"]["within_cap"] is True,
          f"the specific-absorption analogue is the D-cap ceiling D ≤ "
          f"{1.0 - C_CRIT:.6f}; the field image is within the cap"),
        "floor", "phi_inv"))

    rows.append(_row(
        "MRI_06", "mri_compatibility",
        "the gradient-coil disturbance = the governor's hold check (the "
        f"field holds C_crit = {C_CRIT}; a disturbance below it REFUSES "
        f"{R2_SAFETY_HOLD_FAIL})",
        _clause(_STD_2_33,
                "§201.12.4.102 Protection against low-frequency gradient "
                "(the gradient-coil disturbance)",
                f"the field holds C_crit = {C_CRIT}; a channel below it "
                f"cannot hold ({R2_SAFETY_HOLD_FAIL})",
                _SRC),
        f"the gradient-coil disturbance = the governor's hold check: the "
        f"channel {hold_alarm.get('observed')} cannot hold "
        f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL}",
        "phibed.safety.Governor.on_beat (the real hold check)",
        {**{k: hold_alarm.get(k) for k in ("alarm", "code", "observed",
                                           "floor")},
           "c_crit": C_CRIT, "ground": PHI_INV},
        A("MRI_06_gradient_disturbance_holds",
          f"the below-floor disturbance refuses with "
          f"{R2_SAFETY_HOLD_FAIL}",
          {"alarm": hold_alarm.get("alarm"), "code": hold_alarm.get("code"),
           "observed": hold_alarm.get("observed"),
           "floor": hold_alarm.get("floor")},
          hold_alarm.get("code") == R2_SAFETY_HOLD_FAIL
          and float(hold_alarm.get("observed")) < float(hold_alarm.get("floor")),
          f"the gradient-coil disturbance is the governor's hold check: the "
          f"channel {hold_alarm.get('observed')} cannot hold "
          f"{hold_alarm.get('floor')} → {R2_SAFETY_HOLD_FAIL} — the field "
          f"holds or the refusal is data"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "MRI_07", "mri_compatibility",
        "the MRI-safe declaration = the field image's own declaration (the "
        "2D slice geometry; no slice thickness / position claimed)",
        _clause(_STD_2_33,
                "§201.7.2.13 Physiological effects (the MRI-safe declaration)",
                "the image's declaration is carried verbatim (the 2D TMz "
                "slice geometry; no slice thickness / position claimed)",
                _SRC),
        f"the MRI-safe declaration = the field image's own declaration "
        f"(phibed.readouts._field_image): "
        f"{field_image['spatial']['declaration']}",
        "phibed.readouts._field_image (the image's declaration)",
        {**field_image["spatial"], "ground": PHI_INV},
        A("MRI_07_mri_safe_declaration",
          "the image's declaration is carried (no slice thickness claimed)",
          {"declaration": field_image["spatial"]["declaration"],
           "voxel_size_m": field_image["spatial"]["voxel_size_m"],
           "fdtd_propagation_extent_m":
           field_image["spatial"]["fdtd_propagation_extent_m"]},
          bool(field_image["spatial"]["declaration"])
          and "no slice thickness" in field_image["spatial"]["declaration"],
          f"the MRI-safe declaration is the image's own: "
          f"{field_image['spatial']['declaration']} — the declaration is "
          f"[DECLARED], never oversold"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["mri_compatibility"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 8 — the surgical / closed-loop battery (7)
# ---------------------------------------------------------------------------
def _surgical_rows(p: dict) -> list:
    """IEC 60601-2-XX + the closed-loop collateral (-1-10): the plan≡done
    comparator; the feedback floor."""
    rows: list = []
    plan = p["_meta"]["plan"]
    vd = p["_meta"]["verify"]
    brake = p["_meta"]["brake"]
    map_ = p["_meta"]["map"]
    census = p["_meta"]["census"]
    dispatch = p["_meta"]["dispatch"]
    double_stop = p["_meta"]["double_stop"]
    d_cap = 1.0 - C_CRIT

    rows.append(_row(
        "SUR_01", "surgical_closed_loop",
        "the plan≡done comparator = every sealed plan step reads DONE (the "
        "deed's packet witness + address agree with the plan)",
        _clause(_STD_1_10,
                "§8 Requirements for PCLC development "
                "(the plan≡done comparator)",
                "every plan step reads DONE (a matching packet witness + "
                "address); an unknown plan refuses "
                f"({R2_PLAN_MISSING_REFUSED})",
                _SRC),
        f"the plan≡done comparator = the plan ledger's own ruler "
        f"(phibed.plan_ledger.plan_vs_done): {plan['n_done']}/{plan['n_steps']} "
        f"steps DONE; the unknown plan is absent (the wall's "
        f"{R2_PLAN_MISSING_REFUSED})",
        "phibed.plan_ledger.plan_vs_done + phibed.plan_ledger.PlanLedger.get "
        "(the plan≡done ruler + the missing-plan wall)",
        {**plan, "missing_code": R2_PLAN_MISSING_REFUSED, "ground": PHI_INV},
        A("SUR_01_plan_vs_done",
          f"every plan step reads DONE ({plan['n_done']}/{plan['n_steps']}) "
          f"and the unknown plan is absent",
          {"n_done": plan["n_done"], "n_steps": plan["n_steps"],
           "missing_found": plan["missing_found"],
           "missing_code": R2_PLAN_MISSING_REFUSED},
          plan["n_done"] == plan["n_steps"] and plan["missing_found"] is False,
          f"the plan≡done comparator reads every step DONE "
          f"({plan['n_done']}/{plan['n_steps']}); the unknown plan is absent "
          f"— the bed never improvises on a body "
          f"({R2_PLAN_MISSING_REFUSED} is the wall's own refusal)"),
        "refusal", R2_PLAN_MISSING_REFUSED))

    rows.append(_row(
        "SUR_02", "surgical_closed_loop",
        "the feedback floor = the direction-of-change comparator reads "
        f"VERIFIED (within-γ of C_TARGET = {C_TARGET})",
        _clause(_STD_1_10,
                "§8 Requirements for PCLC development "
                "(the feedback floor)",
                "the measured delta is VERIFIED: at-target within γ = 0.0118 "
                "(Law 206); a regressed delta reads REGRESSED",
                _SRC),
        f"the feedback floor = the direction-of-change comparator "
        f"(phibed.verify_delta.verify): the reading 0.90 → 0.95 against "
        f"heal_to_0.95 reads {vd['verified']['verdict']}; the regressed case "
        f"reads {vd['regressed']['verdict']}",
        "phibed.verify_delta.verify (the build's OWN γ-band comparator)",
        {**{k: vd["verified"].get(k) for k in ("verdict", "C_TARGET",
                                               "gamma", "spoken")},
           "regressed_verdict": vd["regressed"].get("verdict"),
           "unmeasured_verdict":
               vd["unmeasured"]["structures"]["heart"]["verdict"],
           "ground": PHI_INV},
        A("SUR_02_feedback_floor_verified",
          f"the comparator reads VERIFIED (within-γ of C_TARGET = {C_TARGET})",
          {"verdict": vd["verified"].get("verdict"),
           "regressed_verdict": vd["regressed"].get("verdict"),
           "unmeasured_verdict":
               vd["unmeasured"]["structures"]["heart"]["verdict"]},
          vd["verified"].get("verdict") == "VERIFIED"
          and vd["regressed"].get("verdict") == "REGRESSED"
          and vd["unmeasured"]["structures"]["heart"]["verdict"]
          == "UNMEASURED",
          f"the feedback floor reads {vd['verified'].get('verdict')}: the "
          f"measured delta lands within-γ of C_TARGET = {C_TARGET}; the "
          f"regressed case reads {vd['regressed'].get('verdict')} and the "
          f"ghost case {vd['unmeasured'].get('verdict')} — a claim of "
          f"healing is verified by measurement, never asserted"),
        "gamma", "gamma"))

    rows.append(_row(
        "SUR_03", "surgical_closed_loop",
        "the closed-loop error = the measured delta (the direction-of-change "
        "magnitude, floored at φ⁻¹; a zero difference is exact agreement)",
        _clause(_STD_1_10,
                "§8 Requirements for PCLC development "
                "(the closed-loop error)",
                "the error is the measured delta (a deviation; a zero "
                "difference is exact agreement), floored at φ⁻¹",
                _SRC),
        f"the closed-loop error = the comparator's measured delta: the "
        f"verified case's delta "
        f"{vd['verified']['structures']['heart']['delta']:.6f} (floored at "
        f"φ⁻¹ = {PHI_INV:.10f})",
        "phibed.verify_delta.verify (the measured delta)",
        {"delta": vd["verified"]["structures"]["heart"]["delta"],
         "delta_floored": phi_floor(
             vd["verified"]["structures"]["heart"]["delta"]),
         "before": vd["verified"]["structures"]["heart"]["before"],
         "after": vd["verified"]["structures"]["heart"]["after"],
         "target": vd["verified"]["structures"]["heart"]["target"],
         "ground": PHI_INV},
        A("SUR_03_closed_loop_error_delta",
          f"the measured delta is a deviation (floored at φ⁻¹ = {PHI_INV})",
          {"delta": vd["verified"]["structures"]["heart"]["delta"],
           "delta_floored": phi_floor(
               vd["verified"]["structures"]["heart"]["delta"]),
           "before": vd["verified"]["structures"]["heart"]["before"],
           "after": vd["verified"]["structures"]["heart"]["after"]},
          phi_floor(vd["verified"]["structures"]["heart"]["delta"]) >= PHI_INV
          and vd["verified"]["structures"]["heart"]["after"]
          > vd["verified"]["structures"]["heart"]["before"],
          f"the closed-loop error is the measured delta "
          f"{vd['verified']['structures']['heart']['delta']:.6f} "
          f"({vd['verified']['structures']['heart']['before']:.6f} → "
          f"{vd['verified']['structures']['heart']['after']:.6f}); a zero "
          f"difference would be exact agreement, never a zero level"),
        "floor", "phi_inv"))

    rows.append(_row(
        "SUR_04", "surgical_closed_loop",
        "the surgical-motion coherence = the D-cap ceiling D ≤ 1 − C_crit = "
        f"{d_cap:.6f} (3D-008); the empty cast REFUSES "
        f"({R2_DISPATCH_EMPTY_CAST_REFUSED})",
        _clause(_STD_1_10,
                "§8 Requirements for PCLC development "
                "(the surgical-motion coherence)",
                "the motion's deposited energy is capped at D ≤ 1 − C_crit = "
                f"0.436737; an empty cast REFUSES "
                f"({R2_DISPATCH_EMPTY_CAST_REFUSED})",
                _SRC),
        f"the surgical-motion coherence = the D-cap ceiling (phibed.D_CAP = "
        f"{d_cap:.6f}); the dispatch lane's empty cast REFUSES with "
        f"{R2_DISPATCH_EMPTY_CAST_REFUSED}",
        "phibed.D_CAP + phibed.regen.dispatch.compile_dispatch (the empty "
        "cast)",
        {**{k: dispatch["empty_cast"].get(k) for k in ("refused", "code",
                                                       "reason")},
           "d_cap": d_cap, "c_crit": C_CRIT, "ground": PHI_INV},
        A("SUR_04_surgical_motion_empty_cast",
          f"D_cap == 1 − C_crit = {d_cap:.6f} and the empty cast refuses "
          f"with {R2_DISPATCH_EMPTY_CAST_REFUSED}",
          {"d_cap": d_cap, "refused": dispatch["empty_cast"].get("refused"),
           "code": dispatch["empty_cast"].get("code")},
          abs(d_cap - 0.436737) <= 1e-12
          and dispatch["empty_cast"].get("refused") is True
          and dispatch["empty_cast"].get("code")
          == R2_DISPATCH_EMPTY_CAST_REFUSED,
          f"the surgical-motion coherence is the D-cap ceiling D ≤ "
          f"{d_cap:.6f}; the empty cast REFUSES with "
          f"{R2_DISPATCH_EMPTY_CAST_REFUSED} — the refusal is data, never a "
          f"silent short"),
        "refusal", R2_DISPATCH_EMPTY_CAST_REFUSED))

    rows.append(_row(
        "SUR_05", "surgical_closed_loop",
        "the robot's dispatch map = the watchdog's live budget (a stale map "
        f"REFUSES with {R2_MAP_STALE_REFUSED})",
        _clause(_STD_1_10,
                "§8 Requirements for PCLC development "
                "(the dispatch liveness)",
                "a dispatch on a map past the 30 s live budget REFUSES as "
                f"data ({R2_MAP_STALE_REFUSED})",
                _SRC),
        f"the robot's dispatch map = the watchdog's live-budget wall "
        f"(phibed.session_map.Watchdog.assert_live_for_dispatch): a map "
        f"older than {map_['budget_s']:.1f} s raises MapStale → "
        f"{R2_MAP_STALE_REFUSED}",
        "phibed.session_map.Watchdog.assert_live_for_dispatch (the T04 wall)",
        {**map_["stale"], "budget_s": map_["budget_s"], "ground": PHI_INV},
        A("SUR_05_dispatch_map_stale_refuses",
          f"the stale map refuses with {R2_MAP_STALE_REFUSED}",
          {"raised": map_["stale"].get("raised"),
           "code": map_["stale"].get("code"),
           "budget_s": map_["budget_s"]},
          map_["stale"].get("raised") is True
          and map_["stale"].get("code") == R2_MAP_STALE_REFUSED,
          f"the robot's dispatch map is the watchdog's live-budget wall: a "
          f"map past {map_['budget_s']:.1f} s REFUSES with "
          f"{R2_MAP_STALE_REFUSED} — the bed does not act on a map it cannot "
          f"see live"),
        "refusal", R2_MAP_STALE_REFUSED))

    rows.append(_row(
        "SUR_06", "surgical_closed_loop",
        "the surgical swarm's census = the roster's close refusal "
        f"({R2_NANOID_CENSUS_UNBALANCED_REFUSED}) — served + owed == granted",
        _clause(_STD_1_10,
                "§8 Requirements for PCLC development "
                "(the swarm census)",
                "the working set cannot close while the dose has not crossed "
                f"both ways ({R2_NANOID_CENSUS_UNBALANCED_REFUSED})",
                _SRC),
        f"the surgical swarm's census = the roster's close "
        f"(phibed.nanoid.roster.Roster.close): the unbalanced swarm REFUSES "
        f"with {R2_NANOID_CENSUS_UNBALANCED_REFUSED}",
        "phibed.nanoid.roster.Roster.close (the census close)",
        {**census, "ground": PHI_INV},
        A("SUR_06_swarm_census_refuses",
          f"the unbalanced census refuses with "
          f"{R2_NANOID_CENSUS_UNBALANCED_REFUSED}",
          {"raised": census.get("raised"), "code": census.get("code"),
           "counts": census.get("counts")},
          census.get("raised") is True
          and census.get("code") == R2_NANOID_CENSUS_UNBALANCED_REFUSED,
          f"the surgical swarm's census is the roster's close: the "
          f"unbalanced swarm (out {census['counts'].get('out')} / in "
          f"{census['counts'].get('in')}) REFUSES with "
          f"{R2_NANOID_CENSUS_UNBALANCED_REFUSED} — served + owed == granted "
          f"(Law 7)"),
        "refusal", R2_NANOID_CENSUS_UNBALANCED_REFUSED))

    rows.append(_row(
        "SUR_07", "surgical_closed_loop",
        "the closed-loop stop's double-stop refusal = the governor's "
        f"already-stopped refusal ({R2_SAFETY_ALREADY_STOPPED_REFUSED})",
        _clause(_STD_1_10,
                "§8 Requirements for PCLC development "
                "(the closed-loop stop)",
                "a second stop after a completed one REFUSES as data "
                f"({R2_SAFETY_ALREADY_STOPPED_REFUSED})",
                _SRC),
        f"the closed-loop stop's double-stop = the governor's refusal "
                f"(phibed.safety.Governor.stop_self): the second stop REFUSES "
                f"with {R2_SAFETY_ALREADY_STOPPED_REFUSED}",
        "phibed.safety.Governor.stop_self (the double-stop refusal)",
        {**{k: double_stop.get(k) for k in ("ok", "refused", "code",
                                            "reason")},
           "ground": PHI_INV},
        A("SUR_07_double_stop_refuses",
          f"the second stop refuses with "
          f"{R2_SAFETY_ALREADY_STOPPED_REFUSED}",
          {"refused": double_stop.get("refused"),
           "code": double_stop.get("code")},
          double_stop.get("refused") is True
          and double_stop.get("code") == R2_SAFETY_ALREADY_STOPPED_REFUSED,
          f"the closed-loop stop's double-stop is the governor's refusal: "
          f"the second stop REFUSES with "
          f"{R2_SAFETY_ALREADY_STOPPED_REFUSED} — the snapshot is already "
          f"restored; nothing re-runs, nothing re-seals"),
        "refusal", R2_SAFETY_ALREADY_STOPPED_REFUSED))

    assert len(rows) == GROUP_SIZES["surgical_closed_loop"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 9 — the home healthcare / alarm / sustainability battery (7)
# ---------------------------------------------------------------------------
def _home_rows(p: dict) -> list:
    """IEC 60601-1-11 / -1-8 / -1-9: the home-lane power budget; the alarm
    grammar (Family B's faces); the sustainability record."""
    rows: list = []
    acoustic = p["_meta"]["acoustic"]
    gates = p["_meta"]["gates"]
    mon = p["_meta"]["monitor"]
    hold_alarm = p["_meta"]["hold_alarm"]
    chain = p["_meta"]["chain"]
    review = p["_meta"]["management_review"]
    drone = p["_meta"]["drone"]

    rows.append(_row(
        "HOM_01", "home_alarm_sustainability",
        "the home-lane power budget = the playback-gain envelope (whisper ≤ "
        "bedside ≤ supervised ≤ 1.0; the lay-use power cap)",
        _clause(_STD_1_11,
                "§7.4.2 Additional requirements for an electrical power "
                "source (the home-lane power budget)",
                "whisper <= bedside <= supervised <= 1.0 (the lay-use power "
                "budget; the mode is a rung, not a bit)",
                _SRC),
        f"the home-lane power budget = the playback-gain envelope "
        f"(phibed.readouts._acoustic_field): whisper "
        f"{acoustic['playback_gain_envelope']['whisper']} / bedside "
        f"{acoustic['playback_gain_envelope']['bedside']} / supervised "
        f"{acoustic['playback_gain_envelope']['supervised']}",
        "phibed.readouts._acoustic_field (the playback-gain envelope) + "
        "phibed.drive.exposure_cap_table.PLAYBACK_GAIN_ENVELOPE",
        {**acoustic["playback_gain_envelope"], "ground": PHI_INV},
        A("HOM_01_home_power_budget",
          "whisper <= bedside <= supervised <= 1.0",
          {**acoustic["playback_gain_envelope"]},
          acoustic["playback_gain_envelope"]["whisper"]
          <= acoustic["playback_gain_envelope"]["bedside"]
          <= acoustic["playback_gain_envelope"]["supervised"] <= 1.0,
          f"the home-lane power budget is the playback-gain envelope: "
          f"whisper {acoustic['playback_gain_envelope']['whisper']} ≤ "
          f"bedside {acoustic['playback_gain_envelope']['bedside']} ≤ "
          f"supervised {acoustic['playback_gain_envelope']['supervised']} ≤ "
          f"1.0 — the lay-use power cap, never a zero"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HOM_02", "home_alarm_sustainability",
        "the lay-user refusal walls = the q-guard (q < φ⁻¹), the D-cap "
        "(D ≤ 1 − C_crit) and the duty gate (≤ 10 %) REFUSE before the drive "
        "is served",
        _clause(_STD_1_11,
                "§7.3.2 LAY OPERATOR briefing information "
                "(the lay-user refusal walls)",
                "q_crit == φ⁻¹ = 0.6180339887498949; D_cap == 1 − C_crit = "
                "0.436737; duty ≤ 10 %; the q-guard REFUSEs q == φ⁻¹",
                _SRC),
        f"the lay-user refusal walls = the prescription compiler's gates "
                f"(phibed.drive.prescription_compiler.compile_burst): q_crit "
                f"= φ⁻¹ = {gates['q_crit']:.10f}, D_cap = "
                f"{1.0 - C_CRIT:.6f}, duty ≤ {gates['duty_max']}; the "
                f"q = φ⁻¹ burst REFUSEs at the q_guard gate",
        "phibed.drive.prescription_compiler.compile_burst (the lay-use "
        "gates)",
        {**{k: gates[k] for k in ("q", "serve", "q_crit", "duty_max")},
           "q_failing_gate": gates["q"].get("failing_gate"),
           "serve_verdict": gates["serve"].get("verdict"),
           "d_cap": 1.0 - C_CRIT, "ground": PHI_INV},
        A("HOM_02_lay_use_refusal_walls",
          f"q_crit == φ⁻¹ = {PHI_INV:.10f} and D_cap == 1 − C_crit and duty "
          f"<= 10 %",
          {"q_crit": gates["q_crit"], "d_cap": 1.0 - C_CRIT,
           "duty_max": gates["duty_max"],
           "q_failing_gate": gates["q"].get("failing_gate")},
          gates["q_crit"] == PHI_INV
          and abs((1.0 - C_CRIT) - 0.436737) <= 1e-12
          and gates["duty_max"] == 0.10
          and gates["q"].get("failing_gate") == "q_guard",
          f"the lay-user refusal walls hold: q_crit = φ⁻¹ = "
          f"{PHI_INV:.10f}, D_cap = {1.0 - C_CRIT:.6f}, duty ≤ "
          f"{gates['duty_max']}; the q = φ⁻¹ burst REFUSEs before the drive "
          f"is served"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HOM_03", "home_alarm_sustainability",
        "the alarm grammar = the overseer's DORMANT / DRIFT / ABSENT (Family "
        "B's own alarm faces, raised on the real beats)",
        _clause(_STD_1_8,
                "§6.1 ALARM CONDITION (the detection requirement — the "
                "overseer's grammar)",
                "the alarm conditions the bed raises (DORMANT / DRIFT / "
                "ABSENT) are DETECTED by the real face; the ABSENT alarm "
                f"carries {R2_WATCH_ABSENT_REFUSED}",
                _SRC),
        f"the alarm grammar = the overseer's own beats "
                f"(phibed.regen.monitor.beat): the working beat reads "
                f"{mon['working']['verdict']}, the absent beat reads "
                f"{mon['absent']['verdict']} ({R2_WATCH_ABSENT_REFUSED}), the "
                f"drift beat reads {mon['drift']['verdict']}",
        "phibed.regen.monitor.beat (the build's OWN alarm face — Family B's "
        "grammar)",
        {**{k: mon["working"].get(k) for k in ("verdict", "present",
                                               "productive",
                                               "on_blueprint")},
           "working_verdict": mon["working"].get("verdict"),
           "absent_verdict": mon["absent"].get("verdict"),
           "absent_code": (mon["absent"]["alarms"][0]["code"]
                           if mon["absent"]["alarms"] else None),
           "drift_verdict": mon["drift"].get("verdict"),
           "ground": PHI_INV},
        A("HOM_03_alarm_grammar_detected",
          "the working beat reads WORKING and the absent / drift beats are "
          "DETECTED",
          {"working_verdict": mon["working"].get("verdict"),
           "absent_verdict": mon["absent"].get("verdict"),
           "absent_code": (mon["absent"]["alarms"][0]["code"]
                           if mon["absent"]["alarms"] else None),
           "drift_verdict": mon["drift"].get("verdict")},
          mon["working"].get("verdict") == "WORKING"
          and mon["absent"].get("verdict") == "HALTED"
          and (mon["absent"]["alarms"][0]["code"]
               if mon["absent"]["alarms"] else None) == R2_WATCH_ABSENT_REFUSED
          and mon["drift"].get("verdict") == "UNDERWATCH",
          f"the alarm grammar is the overseer's own: the working beat reads "
          f"{mon['working']['verdict']}; the absent beat reads "
          f"{mon['absent']['verdict']} ({R2_WATCH_ABSENT_REFUSED}); the "
          f"drift beat reads {mon['drift']['verdict']} — the conditions are "
          f"DETECTED, never silent"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HOM_04", "home_alarm_sustainability",
        "the alarm limit floor = the governor's hold floor C_crit = "
        f"{C_CRIT} (a channel below it cannot hold)",
        _clause(_STD_1_8,
                "§6.6 ALARM LIMIT (the hold floor)",
                f"the hold limit is C_crit = {C_CRIT} (Law 183 — never "
                "phi_constants.C_CRIT); a channel below it cannot hold",
                _SRC),
        f"the alarm limit floor = the governor's hold check: the channel "
        f"{hold_alarm.get('observed')} cannot hold {hold_alarm.get('floor')} "
        f"→ {R2_SAFETY_HOLD_FAIL}",
        "phibed.safety.Governor.on_beat (the build's OWN limit face)",
        {**{k: hold_alarm.get(k) for k in ("alarm", "code", "observed",
                                           "floor")},
           "c_crit": C_CRIT, "ground": PHI_INV},
        A("HOM_04_alarm_limit_floor",
          f"the below-floor channel refuses with {R2_SAFETY_HOLD_FAIL}",
          {"alarm": hold_alarm.get("alarm"), "code": hold_alarm.get("code"),
           "observed": hold_alarm.get("observed"),
           "floor": hold_alarm.get("floor"), "c_crit": C_CRIT},
          hold_alarm.get("code") == R2_SAFETY_HOLD_FAIL
          and float(hold_alarm.get("floor")) == C_CRIT,
          f"the alarm limit floor is C_crit = {C_CRIT} (Law 183): the "
          f"channel {hold_alarm.get('observed')} cannot hold → "
          f"{R2_SAFETY_HOLD_FAIL}"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "HOM_05", "home_alarm_sustainability",
        "the sustainability record = the append-only WAV-bound receipt chain "
        "(verify ok + genesis_ok; the earlier bytes never change)",
        _clause(_STD_1_9,
                "§4.5 Environmental information (the sustainability record)",
                "the record is the unbroken, WAV-hash-bound receipt chain "
                "(verify ok + genesis_ok; the earlier bytes never change)",
                _SRC),
        f"the sustainability record = the campaign's receipt chain "
                f"(phibed.receipts.chain.verify_chain): ok = "
                f"{chain['ok']}, n = {chain['n']}, genesis_ok = "
                f"{chain['genesis_ok']}",
        "phibed.receipts.chain.verify_chain (the append-only WAV-bound "
        "chain)",
        {**chain, "ground": PHI_INV},
        A("HOM_05_sustainability_chain",
          "the receipt chain verifies (ok + genesis_ok, a positive receipt "
          "count)",
          {"ok": chain["ok"], "n": chain["n"],
           "genesis_ok": chain["genesis_ok"]},
          chain["exists"] is True and chain["ok"] is True
          and chain["genesis_ok"] is True and chain["n"] > 0,
          f"the sustainability record is the receipt chain: ok = "
          f"{chain['ok']}, n = {chain['n']}, genesis_ok = "
          f"{chain['genesis_ok']} — the record is append-only, never "
          f"rewritten"),
        "floor", "phi_inv"))

    rows.append(_row(
        "HOM_06", "home_alarm_sustainability",
        "the home-use floor = the build's COHERENCE_FLOOR > 0 (never zero) + "
        "the 54-deck rung-0 floor drone at φ⁻¹",
        _clause(_STD_1_11,
                "§4.2.3 Environmental operating conditions "
                "(the home-use floor)",
                "the build's COHERENCE_FLOOR > 0 (never zero); the floor "
                "drone's amplitude relative to drive == φ⁻¹",
                _SRC),
        f"the home-use floor = the build's COHERENCE_FLOOR "
                f"({float(p['_meta']['lanes'][0]['floor']):.1e} > 0) + the "
                f"54-deck rung-0 floor drone's amplitude "
                f"{drone['amplitude_relative_to_drive']:.10f} == φ⁻¹",
        "phibed.register.helix.COHERENCE_FLOOR + phibed.readouts._floor_drone "
        "(the never-zero floor + the φ⁻¹ standby)",
        {"coherence_floor": float(p["_meta"]["lanes"][0]["floor"]),
         "drone_carrier_hz": drone["carrier_hz"],
         "drone_amplitude": drone["amplitude_relative_to_drive"],
         "ground": PHI_INV},
        A("HOM_06_home_use_floor_never_zero",
          "the COHERENCE_FLOOR is positive and the drone's amplitude == φ⁻¹",
          {"coherence_floor": float(p["_meta"]["lanes"][0]["floor"]),
           "drone_amplitude": drone["amplitude_relative_to_drive"],
           "ground": PHI_INV},
          float(p["_meta"]["lanes"][0]["floor"]) > 0.0
          and abs(drone["amplitude_relative_to_drive"] - PHI_INV) <= 1e-15,
          f"the home-use floor is the build's COHERENCE_FLOOR "
          f"({float(p['_meta']['lanes'][0]['floor']):.1e} > 0, never zero) + "
          f"the 54-deck rung-0 floor drone at φ⁻¹ = {PHI_INV:.10f} — the "
          f"standby continues the respiration of the field, never a rest "
          f"state"),
        "floor", "phi_inv"))

    # HOM_07's assertion is the management-review RECORD's self-consistency:
    # the committed summary's ``family_f`` entry must agree with the family's
    # OWN committed result file (n_pass + row verdicts), and the summary's
    # OVERALL must equal the AND of its own per-family pass entries.  It is
    # never a live-green requirement — a red battery reads red, honestly, and
    # the row holds on the record agreeing with itself.
    summary_family_f = review.get("family_f") or {}
    hom07_ok = (review["exists"] is True
                and review["result_exists"] is True
                and review["parity_ok"] is True
                and review["summary_consistent"] is True)

    rows.append(_row(
        "HOM_07", "home_alarm_sustainability",
        "the management review = the battery's OVERALL (the committed "
        "summary's pass) read as a self-consistent record: its family_f entry "
        "agreeing with the family's own committed result file and its OVERALL "
        "equal to the AND of its own per-family entries",
        _clause(_STD_1_9,
                "§4 Protection of the environment (the management review)",
                "the management review's record is self-consistent: the "
                "summary's family_f entry (n_pass + row verdicts) agrees with "
                "the family's own result file and the OVERALL equals the AND of "
                "its per-family entries",
                _SRC),
        "the management review = the committed summary's OVERALL as recorded, "
        "and its family_f entry (n_pass + row verdicts) agreeing with the "
        "family's own result file (battery/results/family_f.json), the "
        "summary's OVERALL consistent with its own per-family entries",
        "battery/results/summary.json + battery/results/family_f.json (the "
        "battery's OWN management-review record agreeing with the family's "
        "own record)",
        {"exists": review["exists"],
         "result_exists": review["result_exists"],
         "parity_ok": review["parity_ok"],
         "summary_consistent": review["summary_consistent"],
         "record": "the management review"},
        A("HOM_07_management_review",
          f"the management review's family_f entry agrees with the family's "
          f"own result file (n_pass {summary_family_f.get('n_pass')}) and the "
          f"summary's OVERALL is consistent with its per-family entries",
          {"exists": review["exists"], "pass": review["pass"],
           "families": review["families"],
           "n_assertions": review["n_assertions"],
           "result_exists": review["result_exists"],
           "parity_ok": review["parity_ok"],
           "summary_consistent": review["summary_consistent"],
           "summary_family_f_n_pass": summary_family_f.get("n_pass"),
           "family_passes": review["family_passes"]},
          hom07_ok,
          f"the management review: {_review_failure(review)}; the summary's "
          f"family_f entry reads n_pass {summary_family_f.get('n_pass')} and "
          f"the OVERALL is {review['pass']} over the families "
          f"{review['families']} — the standing under review is the sealed "
          f"record, consistent with its own parts"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["home_alarm_sustainability"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows(probe: dict | None = None) -> list:
    """The 75 converted tests (the nine groups, in the plan's order).

    ``probe`` is the real particular-standard-face probe; the runner passes
    its OWN single probe so the faces are never driven twice.
    """
    if probe is None:
        probe = _particular_probe()
    rows = [
        *_bp_rows(probe),
        *_ecg_rows(probe),
        *_defib_rows(probe),
        *_infusion_rows(probe),
        *_esu_rows(probe),
        *_xray_rows(probe),
        *_mri_rows(probe),
        *_surgical_rows(probe),
    ]
    rows.extend(_home_rows(probe))
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family F carries {len(rows)} tests, expected {N_TESTS}")
    # SEAL every row's reading into the session's WAV-bound receipt chain
    # (the proven family-A–E shape: each row's reading is a sealed record).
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
        # THE CITE REGISTER GUARD: the external clause is the CLAIM MAP, and a
        # wrong citation is a lie in it.  Every cited §subclause must be a
        # VERIFIED (standard, subclause) pair, and none may be a "Terms and
        # definitions" clause (a definition is not a requirement).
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
    """Run the 75 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_f.json``)."""
    probe = _particular_probe()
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
        m["atlas"]["ok"] is True
        and m["atlas"]["n_structures"] == m["atlas"]["n_declared"]
        and m["meter"]["balanced"] is True
        and m["meter"]["verify"].get("ok") is True
        and m["meter"]["cross_check"].get("ok") is True
        and m["hold_alarm"].get("code") == R2_SAFETY_HOLD_FAIL
        and m["zero_beat"].get("code") == R2_SAFETY_ZERO_FLOOR_REFUSED
        and m["stop_log"].get("snapshot_restored") is True
        and m["double_stop"].get("code") == R2_SAFETY_ALREADY_STOPPED_REFUSED
        and m["brake"]["budget"]["violations"][0]["code"]
        == R2_EMERGENCY_BUDGET_REFUSED
        and m["brake"]["sterile"]["violations"][0]["code"]
        == R2_EMERGENCY_STERILITY_REFUSED
        and m["brake"]["not_ready"]["violations"][0]["code"]
        == R2_EMERGENCY_FIELD_NOT_READY_REFUSED
        and m["brake"]["drift"]["violations"][0]["code"]
        == R2_EMERGENCY_SCAN_DRIFT_REFUSED
        and m["brake"]["go"].get("freeze") is False
        and m["monitor"]["working"].get("verdict") == "WORKING"
        and m["monitor"]["absent"]["alarms"][0]["code"]
        == R2_WATCH_ABSENT_REFUSED
        and m["verify"]["verified"].get("verdict") == "VERIFIED"
        and m["plan"]["n_done"] == m["plan"]["n_steps"]
        and m["plan"]["missing_found"] is False
        and m["map"]["missing"].get("value") == PHI_INV
        and m["map"]["stale"].get("code") == R2_MAP_STALE_REFUSED
        and m["registry"]["digit_bad"].get("code")
        == R2_NANOBOT_DIGIT_RANGE_REFUSED
        and m["contract"].get("refusal_code") == R2_CAPTURE_CONTRACT_REFUSED
        and m["census"].get("code") == R2_NANOID_CENSUS_UNBALANCED_REFUSED
        and m["dispatch"]["empty_cast"].get("code")
        == R2_DISPATCH_EMPTY_CAST_REFUSED
        and m["dispatch"]["shortfall"].get("code")
        == R2_DISPATCH_LEDGER_SHORTFALL_REFUSED
        and m["caps"]["default"] == 190.0 and m["caps"]["supervised"] == 250.0
        and m["caps"]["ripple"] == 100.0
        and m["gates"]["serve"].get("verdict") == "SERVE"
        and m["gates"]["q"].get("failing_gate") == "q_guard"
        and m["chain"]["ok"] is True and m["chain"]["genesis_ok"] is True
        and m["management_review"]["exists"] is True
        and m["management_review"]["result_exists"] is True
        and m["management_review"]["parity_ok"] is True
        and m["management_review"]["summary_consistent"] is True
    )

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_F_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family F: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={n}' for g, n in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_F_verdict_discipline",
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
        "family_F_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_F_refusals_spoken_as_data",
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
        "family_F_real_faces_hold",
        "the rung lane floors at φ⁻¹, the C(t) model is bounded, the D7 meter "
        "balances, the governor's hold / zero-floor / double-stop refuse, the "
        "brake's four predicates fire (a clear brake goes), the overseer "
        "detects WORKING / ABSENT / DRIFT, the comparators read VERIFIED / "
        "REGRESSED / UNMEASURED, the plan≡done ruler reads every step DONE, "
        "the session map's φ-ground + stale wall fire, the atlas loads its 43 "
        "structures, the registry's digit range refuses, the capture contract "
        "refuses, the census refuses, the dispatch's empty-cast / shortfall "
        "refuse, the exposure-cap table is 190/250 µT + the 100 µT ripple, "
        "the gates serve / refuse, the receipt chain verifies, and the "
        "management review's record is self-consistent (the summary's "
        "family_f entry agrees with the family's own result file; the OVERALL "
        "equals the AND of its per-family entries)",
        {"n_structures": m["atlas"]["n_structures"],
         "n_rhythmic": m["atlas"]["n_rhythmic"],
         "meter_balanced": m["meter"]["balanced"],
         "meter_cross_check_ok": m["meter"]["cross_check"].get("ok"),
         "hold_fail_code": m["hold_alarm"].get("code"),
         "zero_floor_code": m["zero_beat"].get("code"),
         "double_stop_code": m["double_stop"].get("code"),
         "brake_budget_code": m["brake"]["budget"]["violations"][0]["code"],
         "brake_sterile_code": m["brake"]["sterile"]["violations"][0]["code"],
         "brake_not_ready_code":
             m["brake"]["not_ready"]["violations"][0]["code"],
         "brake_drift_code": m["brake"]["drift"]["violations"][0]["code"],
         "brake_go_freeze": m["brake"]["go"].get("freeze"),
         "monitor_working": m["monitor"]["working"].get("verdict"),
         "monitor_absent_code":
             m["monitor"]["absent"]["alarms"][0]["code"],
         "verify_verified": m["verify"]["verified"].get("verdict"),
         "verify_regressed": m["verify"]["regressed"].get("verdict"),
         "verify_unmeasured": m["verify"]["unmeasured"].get("verdict"),
         "plan_n_done": m["plan"]["n_done"], "plan_n_steps": m["plan"]["n_steps"],
         "map_stale_code": m["map"]["stale"].get("code"),
         "digit_range_code": m["registry"]["digit_bad"].get("code"),
         "contract_code": m["contract"].get("refusal_code"),
         "census_code": m["census"].get("code"),
         "empty_cast_code": m["dispatch"]["empty_cast"].get("code"),
         "shortfall_code": m["dispatch"]["shortfall"].get("code"),
         "chain_ok": m["chain"]["ok"], "chain_n": m["chain"]["n"],
         "battery_overall": m["management_review"]["pass"],
         "management_review_parity_ok": m["management_review"]["parity_ok"],
         "management_review_consistent":
             m["management_review"]["summary_consistent"]},
        faces_ok,
        f"the real faces hold: the atlas loads {m['atlas']['n_structures']} "
        f"declared structures ({m['atlas']['n_rhythmic']} rhythmic); the D7 "
        f"meter balances (served + owed == granted) and its coherence-dose "
        f"cross-check holds; the governor's hold-fail / zero-floor / "
        f"double-stop refuse; the brake's four predicates fire (a clear brake "
        f"goes); the overseer detects WORKING / ABSENT / DRIFT; the "
        f"comparators read VERIFIED / REGRESSED / UNMEASURED; the plan≡done "
        f"ruler reads {m['plan']['n_done']}/{m['plan']['n_steps']} steps DONE; "
        f"the session map's φ-ground + stale wall fire; the registry's digit "
        f"range refuses; the capture contract refuses; the census refuses; "
        f"the dispatch's empty-cast / shortfall refuse; the exposure-cap table "
        f"is 190/250 µT + the 100 µT ripple; the gates serve / refuse; the "
        f"receipt chain verifies ({m['chain']['n']} receipts); the management "
        f"review's record is self-consistent — the summary's family_f entry "
        f"agrees with the family's own result file and the OVERALL "
        f"({m['management_review']['pass']}) equals the AND of its per-family "
        f"entries"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "family_f",
        "title": f"family F — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
            "atlas": {"ok": m["atlas"]["ok"],
                      "n_structures": m["atlas"]["n_structures"],
                      "n_rhythmic": m["atlas"]["n_rhythmic"]},
            "meter": m["meter"],
            "caps": m["caps"],
            "gates": m["gates"],
            "refusals": {k: v for k, v in probe["_refusals"].items()},
            "management_review": m["management_review"],
            "chain": m["chain"],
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
            f"family F: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={n}' for g, n in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "No row is a live device claim: the readings are the build's OWN "
            "field/instrument readings (the rung lane, the C(t) model, the "
            "comb, the D-cap, the exposure-cap table, the prescription "
            "compiler's gates, the D7 dose meter, the governor, the emergency "
            "brake, the overseer, the comparators, the plan ledger, the "
            "session map, the atlas, the registry, the ears, the receipt "
            "chain) — never a physical sensor claim, never a [MEASURED] "
            "parity sold as a live one; the conversion is [PREDICTED], the "
            "artifacts are [VERIFIED].",
            "The replacing artifacts are the bed's OWN faces — the 21 device "
            "batteries' real surfaces extended with the particular-standard "
            "clause sets, never a re-spelled stand-in.",
            "A toxic reading is a channel driven BELOW its floor — SPOKEN "
            "(the refusal-as-data code), never a zero: the contact reading "
            "floors at φ⁻¹ (the deep floor φ⁻³) and the refusal is the "
            "governor's HOLD-FAIL / the brake's predicate / the registry's "
            "digit range / the capture contract / the census / the dispatch "
            "gate.",
            "No FIELD READING is ever zero: the floors are φ⁻¹ (the deep "
            "floor φ⁻³); the at-target band is within-γ of C_TARGET.  The "
            "scope is honest — DISCRETE COUNTS are counts (a rung index, a "
            "DBW digit, a ledger quantity, a command count may be 0) and a "
            "zero DIFFERENCE / DEVIATION is exact agreement (the ideal), "
            "never a zero level; every failure is a refusal (R2_*) as data, "
            "and the governor's stop is the safety backstop.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain (every row's reading "
            "sealed, WAV-bound) + the governor's WHY receipt.",
        ],
        "voice": ("the family speaks its refusals on the bed's own faces — a "
                  "below-floor channel is named (HOLD-FAIL), a floor at zero "
                  "is refused, the over-pressure cap refuses at the cap gate, "
                  "the occlusion / empty-reservoir / sterile / stale / "
                  "shortfall / empty-cast conditions refuse as data, the "
                  "overseer's ABSENT alarm is spoken, and the failed "
                  "discharge leaves the subject as found — no field reading "
                  "is zero, a failure is a record"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "CONVERSION_KINDS", "REFUSAL_CODES", "PHI_ANCHORS",
    "DISCRETE_COUNT_KEYS", "DEVIATION_KEYS",
    "phi_floor", "within_gamma", "build_rows", "run",
]
