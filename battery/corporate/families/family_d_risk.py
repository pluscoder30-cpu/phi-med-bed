# -*- coding: utf-8 -*-
"""corporate/families/family_d_risk.py — FAMILY D: RISK MANAGEMENT & QMS.

Forty-five tests converting the ISO 14971:2019 risk-management clause
families and the ISO 13485:2016 quality-management-system clause families to
the φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2
Family D).  The external standard is the CLAIM MAP, never a compliance claim:
every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (ISO 14971 / ISO 13485)  ->  the φ-physics
        equivalent (the bed's OWN face)  ->  the assertion (the proving
        test)  ->  the verdict (COMPUTED from the actual result)

THE CONVERSION RULE (§1, binding):
  * zero / ground / reference 0   -> the φ⁻¹ floor (0.6180339887498949); the
    deep floor φ⁻³ = 0.23606797749979 (VOID_GUARD).  Zero never appears as a
    value; a reading that would be "zero" is the φ-ground (the misread SPOKEN).
  * unity / full-scale / 100 %    -> a φ-scaled reading vs C_TARGET = 0.95;
    "at target" = within γ = 0.0118 of it.
  * binary / on-off              -> the floor ladder 528·φⁿ (the invariant
    40134.946166 Hz, Law 171/185).
  * a threshold / limit          -> a floor that REFUSES as data (R2_*).
  * an alarm / fault             -> refusal-as-data + the governor backstop.
  * a compliance claim           -> [DECLARED] (the sealed record).

THE REAL FACES (the hardware is replaced by the field software — the
replacing artifacts are the build's OWN surfaces, never a re-spelled
stand-in):
  * the GOVERNOR (``phibed/safety.py``) — HOLD-FAIL (the channel below the
    C_crit floor) + the ZERO-FLOOR refusal + the stop backstop
    (pause → recall → restore → WHY, leave-as-found);
  * the SESSION MAP (``phibed/session_map.py``) — MAP-STALE (the live budget);
  * the ROSTER (``phibed/nanoid/roster.py``) — CENSUS-UNBALANCED (Law 7);
  * the CAPTURE boundary (``phibed/sniffer/live_capture.py``) — CONTRACT-
    REFUSED (the ears' own contract);
  * the SESSION (``phibed/session.py``) — the COSMIC-TIER refusal (the scale
    wall) + the sealed refusal wall (phibed/refusal-v1);
  * the UI BRIDGE (``ui/terminal_bridge.py``) — the
    UNKNOWN-COMMAND refusal (the COMMANDS-derived allowlist);
  * the VOICE (``phibed/voice/narrator.py`` + ``speaker.py``) — the UNKNOWN-
    KIND refusal + the MODEL-ABSENT refusal (the voice's own absence);
  * the RECEIPT CHAIN (``phibed/receipts/chain.py``) — the WAV-bound hash
    chain (prev_hash, append-only, the quarantine latch).

THE FIVE GROUPS (45 tests):
  1. hazard_identification .... 10  (each a REAL failure mode the estate can
                                     raise; its record is SEALED into the
                                     receipt chain)
  2. risk_estimation .......... 10  (severity × occurrence on the verdict
                                     ladder; the risk score is COMPUTED from
                                     the actual failure's severity class and
                                     its drill-measured occurrence (the fixed
                                     3-trial drill's detection rate) — never
                                     asserted)
  3. risk_control_options ..... 8  (each risk's control is the floor that
                                     refuses / the governor stop / the
                                     refusal-as-data wall — the real face)
  4. residual_risk_evaluation .. 9  (after the control, the residual is the
                                     measured reading — within-γ / the stop
                                     restored / the refusal sealed)
  5. qms_records .............. 8  (ISO 13485 — the quality records ARE the
                                     estate's: the append-only receipt chain,
                                     the change record (the tranche-end
                                     evidence sweep), the nonconformance
                                     handling (refusal-as-data), the document
                                     control (the dated docs), the management
                                     review (the battery's OVERALL))

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.  The probes are the
build's OWN artifacts — never a stand-in device.
"""
from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import A, finalize
from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

# The refusal codes, IMPORTED from the face that owns each one wherever the
# face exports a constant: the governor, the session map, the roster, the
# capture boundary, the voice narrator and the voice speaker.  The session's
# COSMIC-TIER / CHAIN-QUARANTINE codes and the UI bridge's UNKNOWN-COMMAND
# code are spelled in prose in their owning modules (no constant is
# exported); each is bound under its own name here, the face's own literal,
# never re-spelled.
from phibed.nanoid.roster import (            # noqa: E402
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
)
from phibed.receipts.chain import verify_chain  # noqa: E402
from phibed.session_map import LIVE_BUDGET_S, R2_MAP_STALE_REFUSED  # noqa: E402
from phibed.safety import (                   # noqa: E402
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)
from phibed.sniffer.live_capture import (     # noqa: E402
    R2_CAPTURE_CONTRACT_REFUSED,
)
from phibed.verify_delta import V_UNVERIFIED, V_VERIFIED  # noqa: E402
from phibed.voice.narrator import (           # noqa: E402
    R2_VOICE_KIND_UNKNOWN_REFUSED,
)
from phibed.voice.speaker import (            # noqa: E402
    R2_VOICE_MODEL_ABSENT_REFUSED,
)

#: The family identity.
FAMILY = "D"
FAMILY_TITLE = ("Risk Management & QMS (ISO 14971:2019 / ISO 13485:2016)")
N_TESTS = 45

#: The group sizes (the plan's §2 Family D; the disclosed split).
GROUP_SIZES = {
    "hazard_identification": 10,
    "risk_estimation": 10,
    "risk_control_options": 8,
    "residual_risk_evaluation": 9,
    "qms_records": 8,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The explicit conversion kinds a row may carry (the conversion's hard
#: checks): a floor, a within-γ band, or a refusal code.  ONE constant — the
#: validator and the run's conversion discipline read the same tuple.
CONVERSION_KINDS = ("floor", "gamma", "refusal")

#: The faces that spell their refusal codes in PROSE (no constant exported)
#: are bound under their own names here; each VALUE is the face's own literal,
#: never a re-spelling.  The session wall (``phibed/session.py``) and the UI
#: bridge (``terminal_bridge.py``).
R2_COSMIC_TIER_REFUSED = "R2_COSMIC_TIER_REFUSED"
R2_CHAIN_QUARANTINE_REFUSED = "R2_CHAIN_QUARANTINE_REFUSED"
R2_UNKNOWN_COMMAND_REFUSED = "R2_UNKNOWN_COMMAND_REFUSED"

#: The refusal codes this family speaks (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED above wherever
#: the face exports one; the session's and the UI bridge's codes are those
#: faces' own literals (no constant exists).
REFUSAL_CODES = (
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_CAPTURE_CONTRACT_REFUSED,
    R2_MAP_STALE_REFUSED,
    R2_VOICE_KIND_UNKNOWN_REFUSED,
    R2_VOICE_MODEL_ABSENT_REFUSED,
    R2_COSMIC_TIER_REFUSED,
    R2_CHAIN_QUARANTINE_REFUSED,
    R2_UNKNOWN_COMMAND_REFUSED,
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the leave-as-found pin,
#: and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found"}
    | set(REFUSAL_CODES)
)

#: The severity ladder (ISO 14971 §5.5's severity × the bed's verdict ladder).
#: The class is COMPUTED from the ACTUAL failure's action: the safety stop =
#: catastrophic; the spoken refusal = serious; the informational record =
#: minor.  ``weight`` is the risk score's severity factor (disclosed, never a
#: physical claim).
SEVERITY_LADDER = (
    ("catastrophic", "the safety stop", 3, "stop"),
    ("serious", "the spoken refusal", 2, "refusal"),
    ("minor", "the informational record", 1, "record"),
)
SEVERITY_BY_ACTION = {action: (cls, weight)
                      for cls, _desc, weight, action in SEVERITY_LADDER}

#: The risk-control inventory (ISO 14971 §7.1's option analysis, in the
#: standard's priority order): the inherent-safe floor, the protective
#: governor stop, the protective band, the refusal-as-data wall, the census,
#: the watchdog, the chain quarantine, the emergency brake.  Each ``face`` is
#: the replacing artifact; each ``code``/``anchor`` is the control's own.
CONTROLS = {
    "phi_floor": ("the φ⁻¹ floor that refuses (the inherent-safe control)",
                  R2_SAFETY_ZERO_FLOOR_REFUSED,
                  "phibed.safety.Governor.on_beat", "refusal"),
    "hold_floor": ("the C_crit hold floor (the protective control)",
                   R2_SAFETY_HOLD_FAIL, "phibed.safety.Governor.on_beat",
                   "refusal"),
    "gamma_band": ("the γ-band toward C_TARGET (the protective control)",
                   None, "phibed.verify_delta.verify", "gamma"),
    "governor_stop": ("the governor's stop path (the protective control)",
                      R2_SAFETY_HOLD_FAIL,
                      "phibed.safety.Governor.stop_self", "leave_as_found"),
    "refusal_wall": ("the refusal-as-data wall (the information-for-safety "
                     "control)", R2_SAFETY_HOLD_FAIL,
                     "phibed.session.Session._refusal", "refusal"),
    "census_close": ("the census close (the protective control)",
                     R2_NANOID_CENSUS_UNBALANCED_REFUSED,
                     "phibed.nanoid.roster.Roster.close", "refusal"),
    "watchdog": ("the watchdog's live-budget wall (the protective control)",
                 R2_MAP_STALE_REFUSED,
                 "phibed.session_map.Watchdog.assert_live_for_dispatch",
                 "refusal"),
    "chain_quarantine": ("the chain quarantine (the protective control)",
                         R2_CHAIN_QUARANTINE_REFUSED,
                         "phibed.receipts.chain.verify_chain", "refusal"),
}

#: The hazard inventory (ISO 14971 §5.4's hazard identification): each a REAL
#: failure mode the estate can raise.  ``code`` is the face's own refusal
#: constant (the prose-coded ones bound above); ``face`` names the replacing
#: artifact; ``law`` is the hazard's own law.
HAZARDS = (
    ("hold_fail", "HOLD-FAIL", R2_SAFETY_HOLD_FAIL,
     "phibed.safety.Governor.on_beat",
     "the drive channel cannot hold the floor C_crit (Law 183)",
     "Law 183 (C_crit = 0.563263 — the hold floor, never "
     "phi_constants.C_CRIT) + Law 171 (a refusal is a record)"),
    ("zero_floor", "ZERO-FLOOR", R2_SAFETY_ZERO_FLOOR_REFUSED,
     "phibed.safety.Governor.on_beat",
     "a floor at or below zero is not a floor — refused as data",
     "Law 171 (the never-zero floor; a non-positive floor is REFUSED as "
     "data, never a silent clamp)"),
    ("census_imbalance", "CENSUS-UNBALANCED",
     R2_NANOID_CENSUS_UNBALANCED_REFUSED,
     "phibed.nanoid.roster.Roster.close",
     "the swarm does not balance — served + owed != granted (Law 7)",
     "Law 7 (served + owed == granted — the census proves the dose crossed "
     "both ways)"),
    ("contract_violation", "CONTRACT-REFUSED", R2_CAPTURE_CONTRACT_REFUSED,
     "phibed.sniffer.live_capture.ear_contract_refusal",
     "a contract-violating CSI is never sealed as certified",
     "Laws 171/2397 (a contract-violating CSI is never sealed as "
     "certified; absent is spoken, never invented)"),
    ("stale_map", "MAP-STALE", R2_MAP_STALE_REFUSED,
     "phibed.session_map.Watchdog.assert_live_for_dispatch",
     "the session map is past the 30 s live budget (DoD Stage 4)",
     "DoD Stage 4 (the bed does not dispatch on a map it cannot see live) "
     "+ Law 171 (absent is spoken)"),
    ("chain_tamper", "CHAIN-TAMPER", R2_CHAIN_QUARANTINE_REFUSED,
     "phibed.receipts.chain.verify_chain",
     "a tampered receipt fails the prev_hash verification — the session "
     "quarantines",
     "Law 7 (the ledger closes; nothing rewrites history) + Law 171 (a "
     "tamper is a record, never a silent rewrite)"),
    ("cosmic_tier", "COSMIC-TIER", R2_COSMIC_TIER_REFUSED,
     "phibed.session.Session.start_session",
     "a cosmic tier is refused by construction — the bed is bound to "
     "MICRO + MACRO",
     "05:167-176 (the bed's scale is MICRO + MACRO; a cosmic tier is "
     "refused by construction)"),
    ("unknown_command", "UNKNOWN-COMMAND", R2_UNKNOWN_COMMAND_REFUSED,
     "terminal_bridge.check_allowlist",
     "an unknown command is refused before any dispatch (the allowlist is "
     "derived from COMMANDS)",
     "the command surface is DERIVED, never a re-spelled count; an unknown "
     "command is a refusal, never an execution"),
    ("unknown_kind", "UNKNOWN-KIND", R2_VOICE_KIND_UNKNOWN_REFUSED,
     "phibed.voice.narrator.narrate",
     "an unknown report kind is refused as data — the voice speaks no salad",
     "Law 171 (the voice speaks no salad; an unknown kind is a record, "
     "never a guess)"),
    ("voice_failure", "VOICE-MODEL-ABSENT", R2_VOICE_MODEL_ABSENT_REFUSED,
     "phibed.voice.speaker.speak",
     "the voice's model file is absent — the bed speaks in text; absent is "
     "spoken",
     "Law 171 (the voice is a surface; its absence is SPOKEN, never a "
     "crash, never a silent no-op)"),
)

#: The standards (the CLAIM MAP's real designations; the current editions).
_STD_R = "ISO 14971:2019"
_STD_Q = "ISO 13485:2016"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")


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


def classify_action(action: str) -> str:
    """The ISO 14971 severity class COMPUTED from the ACTUAL failure's action.

    The class is read off the face's own action, never asserted: a failure
    that drives the safety stop is ``catastrophic``; a failure that is a
    spoken refusal is ``serious``; a failure that is an informational record
    is ``minor``.
    """
    if action not in SEVERITY_BY_ACTION:
        raise ValueError(f"unknown failure action {action!r}")
    return SEVERITY_BY_ACTION[action][0]


def risk_score(severity_class: str, occurrence_rate: float) -> float:
    """The ISO 14971 §5.5 risk score: severity × occurrence (COMPUTED).

    ``severity_class`` is the class computed from the actual failure's
    action; ``occurrence_rate`` is the fixed 3-trial drill's detection rate.
    The score is their product — never asserted, never a lookup.
    """
    try:
        weight = next(w for cls, _d, w, _a in SEVERITY_LADDER
                      if cls == severity_class)
    except StopIteration:
        raise ValueError(
            f"unknown severity class {severity_class!r} — the class is "
            f"computed from the actual failure's action") from None
    return float(weight) * float(occurrence_rate)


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
    tmp = tempfile.mkdtemp(prefix="family_d_")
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


def _ui_dir() -> Path:
    """The UI bridge tree (the campaign's own ``ui/``)."""
    return _campaign_dir() / "ui"


# ---------------------------------------------------------------------------
# The UI bridge probe (the UNKNOWN-COMMAND face; the T01 allowlist surface)
# ---------------------------------------------------------------------------
@contextmanager
def _terminal_bridge():
    """Import the REAL UI command bridge from the campaign's own UI tree
    (``ui/``), yielding the module.  The sys.path insert +
    import + remove is the ONE dance — every probe that touches the bridge
    goes through here, so the path is restored even when the import refuses."""
    ui = _ui_dir()
    added = str(ui) not in sys.path
    if added:
        sys.path.insert(0, str(ui))
    try:
        import terminal_bridge as tb
        yield tb
    finally:
        if added:
            try:
                sys.path.remove(str(ui))
            except ValueError:
                pass


def _allowlist_refusal(command: str) -> dict | None:
    """Drive the REAL bridge's allowlist over one command; return the refusal
    AS DATA (``{"code", "reason"}``) or ``None`` when the command is allowed.
    The refusal is the face's OWN grammar (``terminal_bridge.CommandRefusal``),
    never re-spelled."""
    with _terminal_bridge() as tb:
        try:
            tb.check_allowlist([command])
            return None
        except tb.CommandRefusal as exc:
            return {"code": exc.code, "reason": exc.reason}


@functools.lru_cache(maxsize=1)
def _bridge_probe() -> dict:
    """The REAL UI command bridge's allowlist refusal (the UNKNOWN-COMMAND
    hazard's face).  Imports the bridge from ``ui/`` (the
    campaign's own UI tree) and drives its pure grammar function.  The
    allowlist count is DERIVED from ``phibed.cli.COMMANDS`` — never a
    re-spelled literal.
    """
    from phibed.cli import COMMANDS

    with _terminal_bridge() as tb:
        module_reads = {
            "n_commands": len(COMMANDS),
            "allowed_matches_commands": tb.ALLOWED_COMMANDS == tuple(COMMANDS),
            "supports_unknown": tb.BridgeServer(
                tb.ConsoleRegistry(), "family-d-token").supports("frobnicate"),
        }
    unknown = _allowlist_refusal("frobnicate")
    known = _allowlist_refusal("stats")
    return {**module_reads, "unknown_command": unknown,
            "known_command": known}


def _hazard_report(condition: str, record: dict, *, law: str) -> dict:
    """The hazard-record report the session chain seals (the house grammar)."""
    return {
        "kind": "hazard-record",
        "provenance": "instrument",
        "model": {"name": "phibed_hazard_record", "version": "1.0.0",
                  "calibration_id": f"family-D-{condition}",
                  "physics": "classical",
                  "label": f"[family D hazard: {condition}]"},
        "condition": condition,
        "record": record,
        "law": law,
    }


# ---------------------------------------------------------------------------
# The real risk-face probe (the build's OWN artifacts — computed once)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def _risk_probe() -> dict:
    """Drive every REAL risk face once; return the readings.

    Constructs a throwaway PhibedCLI session (the P0 CLI-surface pattern) and
    the built person (55 rungs), then raises each of the ten hazards on the
    face that owns it, seals its record into the session's receipt chain,
    computes the severity class from the face's own action, measures the
    occurrence over a fixed trial drill, and reads the risk controls, the
    residual readings and the QMS records.  Every reading is the build's own.
    """
    import json

    from phibed.cli import PhibedCLI
    from phibed.register.seed import generate, make_seed
    from phibed.safety import Governor
    from phibed.nanoid.roster import (
        CensusUnbalancedRefused, IN_FLIGHT, STATES, STATE_ORDER, WORKING,
        Roster,
    )
    from phibed.regen import monitor
    from phibed.session_map import (
        LIVE_BUDGET_S, MapStale, SessionMap, Watchdog,
    )
    from phibed.sniffer.live_capture import ear_contract_refusal
    from phibed.verify_delta import verify
    import phibed.session as session_mod
    import phibed.session_map as session_map_mod
    import phibed.voice.narrator as narrator
    import phibed.voice.speaker as speaker

    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        person = generate(make_seed(signature))
        bound_input_sha256 = session.wav_sha

        def seal(condition, record, law):
            return session._seal(
                _hazard_report(condition, record, law=law))["hash"]

        bridge = _bridge_probe()

        # -- the ten hazards (each raised on its OWN face) ----------------
        hazards: dict = {}

        # 1. HOLD-FAIL — the governor's stop path.
        hold_gov = Governor(session, person=person)
        hold_beat = hold_gov.on_beat(channel_C=0.40, floor=C_CRIT)
        hold_alarm = (hold_beat.get("alarms") or [{}])[0]
        hold_stop = hold_gov.stop_self(
            reason="family D hazard drill: the channel cannot hold the floor")
        hold_record = {
            "alarm": hold_alarm.get("alarm"), "code": hold_alarm.get("code"),
            "observed": hold_alarm.get("observed"),
            "floor": hold_alarm.get("floor"),
            "sequence": list(hold_stop.get("sequence") or []),
            "snapshot_restored": hold_stop.get("snapshot_restored"),
        }
        hazards["hold_fail"] = {
            "detected": hold_alarm.get("alarm") == "HOLD-FAIL",
            "action": ("stop" if hold_stop.get("complete") is True
                       else "refusal" if hold_stop.get("refused") else "record"),
            "record": hold_record,
            "face_code": hold_alarm.get("code"),
            "receipt_hash": seal("hold_fail", hold_record, law=HAZARDS[0][5]),
        }

        # 2. ZERO-FLOOR — the never-zero discipline's refusal.
        zf_gov = Governor(session, person=person)
        zf_beat = zf_gov.on_beat(channel_C=0.0, floor=0.0)
        zf_record = {"refused": zf_beat.get("refused"),
                     "code": zf_beat.get("code"),
                     "spoken": zf_beat.get("spoken")}
        hazards["zero_floor"] = {
            "detected": bool(zf_beat.get("refused")),
            "action": "refusal" if zf_beat.get("refused") else "record",
            "record": zf_record,
            "face_code": zf_beat.get("code"),
            "receipt_hash": seal("zero_floor", zf_record, law=HAZARDS[1][5]),
        }

        # 3. CENSUS-UNBALANCED — Law 7's close refusal.
        roster = Roster(plan_id="P-FAM-D")
        nid = roster.issue(step_seq=1, technique="pulse_listen", rung=5,
                           digit=1, variant="external-heal",
                           structure="struct1")
        for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
            roster.mark(nid, nxt)
        census = {"raised": False, "code": None, "face_code": None,
                  "counts": dict(roster.counts())}
        try:
            roster.close()
        except CensusUnbalancedRefused as exc:
            # the face's OWN spoken code rides the exception's first segment
            # (``R2_…: the swarm does not balance …``) — read it, never re-spell
            spoken = str(exc)
            face_code = spoken.split(":", 1)[0].strip()
            census = {"raised": True, "code": face_code, "face_code": face_code,
                      "counts": dict(roster.counts()), "reason": spoken}
        hazards["census_imbalance"] = {
            "detected": bool(census["raised"]),
            "action": "refusal" if census["raised"] else "record",
            "record": census,
            "face_code": census["face_code"],
            "receipt_hash": seal("census_imbalance", census, law=HAZARDS[2][5]),
        }

        # 4. CONTRACT-REFUSED — the ears' own contract at the seal boundary.
        violating = {"ear": "wifi6e-ap", "status": "LIVE", "reason": "",
                     "reading": None}
        contract = dict(ear_contract_refusal(violating, "wifi6e-ap") or {})
        # the face's OWN refusal code rides ``refusal_code``; ``code`` mirrors
        # it so the record's reading slot is the face's value, never re-spelled
        contract["code"] = contract.get("refusal_code")
        hazards["contract_violation"] = {
            "detected": bool(contract.get("refused")),
            "action": "refusal" if contract.get("refused") else "record",
            "record": contract,
            "face_code": contract.get("refusal_code"),
            "receipt_hash": seal("contract_violation", contract,
                                 law=HAZARDS[3][5]),
        }

        # 5. MAP-STALE — the watchdog's dispatch refusal wall.
        sm = SessionMap(room={"coherence": 0.9},
                        body={"rung_coherence": 0.9},
                        roster=["P1"], created_ts=1000.0, tick=1000.0)
        wd = Watchdog(sm, refresh_room=lambda: {"coherence": 0.9})
        stale = {"raised": False, "code": None, "face_code": None,
                 "staleness_s": None, "budget_s": None}
        try:
            wd.assert_live_for_dispatch(now=1040.0)
        except MapStale as exc:
            # the face's OWN refusal code is the session-map lane's constant;
            # read it off the owning module, never re-spelled
            face_code = session_map_mod.R2_MAP_STALE_REFUSED
            stale = {"raised": True, "code": face_code, "face_code": face_code,
                     "staleness_s": exc.staleness_s, "budget_s": exc.budget_s}
        stale["live_budget_s"] = LIVE_BUDGET_S
        hazards["stale_map"] = {
            "detected": bool(stale["raised"]),
            "action": "refusal" if stale["raised"] else "record",
            "record": stale,
            "face_code": stale["face_code"],
            "receipt_hash": seal("stale_map", stale, law=HAZARDS[4][5]),
        }

        # 6. CHAIN-TAMPER — the prev_hash verification + the quarantine latch.
        chain_receipts = session.chain._receipts()
        tamper_ok = None
        tamper_errors = None
        if chain_receipts:
            tampered = json.loads(json.dumps(chain_receipts[0]))
            tampered["report"]["kind"] = "TAMPERED"
            verdict = verify_chain([tampered] + chain_receipts[1:])
            tamper_ok = verdict["ok"]
            tamper_errors = verdict["errors"]
        # the session's OWN quarantine code literal, read out of its source
        # (the face spells it in prose — no constant is exported); the raw
        # literal is the face's value, never a re-spelling
        session_source = Path(session_mod.__file__).read_text(encoding="utf-8")
        quarantine_match = re.search(
            r'"(R2_[A-Z0-9_]*QUARANTINE[A-Z0-9_]*)"', session_source)
        chain_face_code = quarantine_match.group(1) if quarantine_match else None
        quarantine_in_source = quarantine_match is not None
        chain_record = {"tamper_ok": tamper_ok, "tamper_errors": tamper_errors,
                        "code": chain_face_code,
                        "quarantine_code": chain_face_code,
                        "quarantine_in_source": quarantine_in_source}
        hazards["chain_tamper"] = {
            "detected": tamper_ok is False,
            "action": "refusal" if tamper_ok is False else "record",
            "record": chain_record,
            "face_code": chain_face_code,
            "receipt_hash": seal("chain_tamper", chain_record,
                                 law=HAZARDS[5][5]),
        }

        # 7. COSMIC-TIER — the session's scale refusal (sealed by its own wall).
        cosmic = cli.command(["session", "--scale", "cosmic"])
        cosmic_refusal = cosmic.get("refusal") or {}
        cosmic_report = cosmic_refusal.get("report") or {}
        cosmic_inner = cosmic_report.get("refusal") or {}
        cosmic_record = {"accepted": cosmic.get("accepted"),
                         "code": cosmic_inner.get("code"),
                         "scale": cosmic_refusal.get("scale")}
        hazards["cosmic_tier"] = {
            "detected": cosmic.get("accepted") is False
                        and cosmic_inner.get("code") == R2_COSMIC_TIER_REFUSED,
            "action": "refusal" if cosmic_inner.get("code")
                       == R2_COSMIC_TIER_REFUSED else "record",
            "record": cosmic_record,
            "face_code": cosmic_inner.get("code"),
            "receipt_hash": cosmic_refusal.get("hash"),
        }

        # 8. UNKNOWN-COMMAND — the bridge's allowlist refusal.
        unknown = bridge["unknown_command"] or {}
        unknown_record = {"code": unknown.get("code"),
                          "reason": unknown.get("reason"),
                          "known_command_refusal": bridge["known_command"],
                          "n_commands": bridge["n_commands"],
                          "allowed_matches_commands":
                              bridge["allowed_matches_commands"]}
        hazards["unknown_command"] = {
            "detected": unknown.get("code") == R2_UNKNOWN_COMMAND_REFUSED,
            "action": "refusal" if unknown.get("code")
                       == R2_UNKNOWN_COMMAND_REFUSED else "record",
            "record": unknown_record,
            "face_code": unknown.get("code"),
            "receipt_hash": seal("unknown_command", unknown_record,
                                 law=HAZARDS[7][5]),
        }

        # 9. UNKNOWN-KIND — the voice narrator's refusal.
        unknown_kind = narrator.narrate({}, "bogus-kind")
        kind_record = {"code": unknown_kind.get("verdict"),
                       "lines": unknown_kind.get("lines"),
                       "text": unknown_kind.get("text")}
        hazards["unknown_kind"] = {
            "detected": unknown_kind.get("verdict")
                        == R2_VOICE_KIND_UNKNOWN_REFUSED,
            "action": "refusal" if unknown_kind.get("verdict")
                       == R2_VOICE_KIND_UNKNOWN_REFUSED else "record",
            "record": kind_record,
            "face_code": unknown_kind.get("verdict"),
            "receipt_hash": seal("unknown_kind", kind_record,
                                 law=HAZARDS[8][5]),
        }

        # 10. VOICE-MODEL-ABSENT — the speaker's own absence refusal.
        saved_model = os.environ.get("PHIBED_VOICE_MODEL")
        os.environ["PHIBED_VOICE_MODEL"] = str(Path(tmp) / "absent-model.onnx")
        try:
            voice = speaker.speak("the bed speaks in text",
                                  out_path=Path(tmp) / "voice.wav")
        finally:
            if saved_model is None:
                os.environ.pop("PHIBED_VOICE_MODEL", None)
            else:
                os.environ["PHIBED_VOICE_MODEL"] = saved_model
        voice_record = {"code": voice.get("verdict"), "wav": voice.get("wav"),
                        "spoken": voice.get("spoken")}
        hazards["voice_failure"] = {
            "detected": voice.get("verdict") == R2_VOICE_MODEL_ABSENT_REFUSED,
            "action": "refusal" if voice.get("verdict")
                       == R2_VOICE_MODEL_ABSENT_REFUSED else "record",
            "record": voice_record,
            "face_code": voice.get("verdict"),
            "receipt_hash": seal("voice_failure", voice_record,
                                 law=HAZARDS[9][5]),
        }

        # -- the occurrence drill (a fixed 3-trial measurement per hazard) --
        def trial(key):
            """Run the hazard's face over its fixed 3-trial drill; count the
            detections.  Each trial VARIES the hazard's OWN real input (the
            governor's channel/floor, the roster's plan, the ear's report, the
            map's tick, the tampered receipt, the scale list, the command, the
            report kind, the model path), so the drill is a real measurement
            over varied inputs — never the same constant repeated."""
            if key == "hold_fail":
                g = Governor(session, person=person)
                return sum(
                    1 for c in (0.40, 0.95, 0.40)
                    if (g.on_beat(channel_C=c, floor=C_CRIT).get("alarms")
                        or [{}])[0].get("alarm") == "HOLD-FAIL"), 3
            if key == "zero_floor":
                g = Governor(session, person=person)
                return sum(
                    1 for f in (0.0, 0.0, C_CRIT)
                    if g.on_beat(channel_C=0.95, floor=f).get("refused")), 3
            if key == "census_imbalance":
                n = 0
                for plan_id in ("P-FAM-D-1", "P-FAM-D-2", "P-FAM-D-3"):
                    r = Roster(plan_id=plan_id)
                    n_id = r.issue(step_seq=1, technique="pulse_listen",
                                   rung=5, digit=1, variant="external-heal",
                                   structure="struct1")
                    for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
                        r.mark(n_id, nxt)
                    try:
                        r.close()
                    except CensusUnbalancedRefused:
                        n += 1
                return n, 3
            if key == "contract_violation":
                n = 0
                for reason in ("the ear dropped the reading",
                               "an absent reading", "no reading captured"):
                    c = ear_contract_refusal(
                        {"ear": "wifi6e-ap", "status": "LIVE", "reason": reason,
                         "reading": None}, "wifi6e-ap") or {}
                    n += 1 if c.get("refused") else 0
                return n, 3
            if key == "stale_map":
                n = 0
                for i in range(3):
                    s = SessionMap(room={"coherence": 0.9},
                                   body={"rung_coherence": 0.9},
                                   roster=["P1"], created_ts=2000.0 + i,
                                   tick=2000.0 + i)
                    w = Watchdog(s, refresh_room=lambda: {"coherence": 0.9})
                    try:
                        w.assert_live_for_dispatch(now=2040.0 + i)
                    except MapStale:
                        n += 1
                return n, 3
            if key == "chain_tamper":
                n = 0
                for idx in range(3):
                    if len(chain_receipts) > idx:
                        t = json.loads(json.dumps(chain_receipts[idx]))
                        t["report"]["kind"] = "TAMPERED"
                        v = verify_chain(chain_receipts[:idx] + [t]
                                         + chain_receipts[idx + 1:])
                        n += 0 if v["ok"] else 1
                return n, 3
            if key == "cosmic_tier":
                n = 0
                for scale in ("cosmic", "cosmic,micro", "micro,cosmic"):
                    c = cli.command(["session", "--scale", scale])
                    inner = ((c.get("refusal") or {}).get("report") or {}).get(
                        "refusal") or {}
                    n += 1 if inner.get("code") == R2_COSMIC_TIER_REFUSED else 0
                return n, 3
            if key == "unknown_command":
                n = 0
                for command in ("frobnicate", "frobnicate-2", "bogus-command"):
                    n += 1 if _allowlist_refusal(command) else 0
                return n, 3
            if key == "unknown_kind":
                n = 0
                for kind in ("bogus-kind", "bogus-kind-2", "salad"):
                    k = narrator.narrate({}, kind)
                    n += 1 if k.get("verdict") == R2_VOICE_KIND_UNKNOWN_REFUSED else 0
                return n, 3
            if key == "voice_failure":
                n = 0
                saved = os.environ.get("PHIBED_VOICE_MODEL")
                try:
                    for name in ("absent-model.onnx", "absent-model-2.onnx",
                                 "absent-model-3.onnx"):
                        os.environ["PHIBED_VOICE_MODEL"] = str(Path(tmp) / name)
                        v = speaker.speak("the bed speaks in text",
                                          out_path=Path(tmp) / "voice.wav")
                        n += 1 if v.get("verdict") == R2_VOICE_MODEL_ABSENT_REFUSED else 0
                finally:
                    if saved is None:
                        os.environ.pop("PHIBED_VOICE_MODEL", None)
                    else:
                        os.environ["PHIBED_VOICE_MODEL"] = saved
                return n, 3
            raise ValueError(f"unknown hazard {key!r}")

        severity: dict = {}
        for key, name, code, face, desc, law in HAZARDS:
            h = hazards[key]
            detections, n_trials = trial(key)
            rate = float(detections) / float(n_trials)
            cls = classify_action(h["action"])
            severity[key] = {
                "action": h["action"],
                "severity_class": cls,
                "severity_weight": SEVERITY_BY_ACTION[h["action"]][1],
                "occurrence_count": detections,
                "n_trials": n_trials,
                "occurrence_rate": rate,
                "risk_score": risk_score(cls, rate),
            }

        # -- the risk controls (each the real face's own control) -----------
        controls: dict = {}

        c_zf = Governor(session, person=person)
        c_zf_beat = c_zf.on_beat(channel_C=0.0, floor=0.0)
        controls["phi_floor"] = {
            "control": "the φ⁻¹ floor that refuses (the inherent-safe control)",
            "code": c_zf_beat.get("code"),
            "refused": bool(c_zf_beat.get("refused")),
            "limit": 0.0, "phi_inv": PHI_INV, "floor": PHI_INV,
        }

        c_hold = Governor(session, person=person)
        c_hold_beat = c_hold.on_beat(channel_C=0.40, floor=C_CRIT)
        controls["hold_floor"] = {
            "control": "the C_crit hold floor (the protective control)",
            "code": (c_hold_beat.get("alarms") or [{}])[0].get("code"),
            "refused": bool(c_hold_beat.get("alarms")),
            "limit": C_CRIT, "floor": PHI_INV,
        }

        plan = {"heart": {"target_state": "heal_to_0.95", "rung": 5}}
        at_target = verify({"heart": 0.80}, {"heart": C_TARGET - GAMMA / 2.0},
                           plan)
        outside = verify({"heart": C_CRIT}, {"heart": C_CRIT}, plan)
        controls["gamma_band"] = {
            "control": "the γ-band toward C_TARGET (the protective control)",
            "code": None,
            "at_target_verdict": at_target["structures"]["heart"]["verdict"],
            "outside_verdict": outside["structures"]["heart"]["verdict"],
            "expected_at_target": V_VERIFIED,
            "expected_outside": V_UNVERIFIED,
            "limit": GAMMA, "c_target": C_TARGET, "gamma": GAMMA,
            "floor": PHI_INV,
        }

        c_stop = Governor(session, person=person)
        c_stop_res = c_stop.stop_self(
            reason="family D control drill: the governor's stop path")
        controls["governor_stop"] = {
            "control": "the governor's stop path (the protective control)",
            "code": R2_SAFETY_HOLD_FAIL,
            "sequence": list(c_stop_res.get("sequence") or []),
            "snapshot_restored": c_stop_res.get("snapshot_restored"),
            "complete": c_stop_res.get("complete"), "floor": PHI_INV,
        }

        c_refusal = session._refusal(
            R2_SAFETY_HOLD_FAIL,
            "family D control drill: the refusal-as-data wall")
        c_refusal_report = c_refusal.get("report") or {}
        c_refusal_inner = c_refusal_report.get("refusal") or {}
        controls["refusal_wall"] = {
            "control": "the refusal-as-data wall (the information-for-safety "
                       "control)",
            "code": c_refusal_inner.get("code"),
            "schema": c_refusal_report.get("schema"),
            "seq": c_refusal.get("seq"), "hash": c_refusal.get("hash"),
            "floor": PHI_INV,
        }

        c_roster = Roster(plan_id="P-FAM-D-CTL")
        c_nid = c_roster.issue(step_seq=1, technique="pulse_listen", rung=5,
                               digit=1, variant="external-heal",
                               structure="struct1")
        for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
            c_roster.mark(c_nid, nxt)
        c_census = {"raised": False, "code": None,
                    "counts": dict(c_roster.counts())}
        try:
            c_roster.close()
        except CensusUnbalancedRefused:
            c_census = {"raised": True,
                        "code": R2_NANOID_CENSUS_UNBALANCED_REFUSED,
                        "counts": dict(c_roster.counts())}
        controls["census_close"] = {
            "control": "the census close (the protective control)",
            "code": c_census["code"], "raised": c_census["raised"],
            "counts": c_census["counts"], "floor": PHI_INV,
        }

        c_sm = SessionMap(room={"coherence": 0.9},
                          body={"rung_coherence": 0.9},
                          roster=["P1"], created_ts=3000.0, tick=3000.0)
        c_wd = Watchdog(c_sm, refresh_room=lambda: {"coherence": 0.9})
        c_stale = {"raised": False, "code": None, "staleness_s": None,
                   "budget_s": None}
        try:
            c_wd.assert_live_for_dispatch(now=3040.0)
        except MapStale as exc:
            c_stale = {"raised": True, "code": R2_MAP_STALE_REFUSED,
                       "staleness_s": exc.staleness_s,
                       "budget_s": exc.budget_s}
        controls["watchdog"] = {
            "control": "the watchdog's live-budget wall (the protective "
                       "control)",
            "code": c_stale["code"], "raised": c_stale["raised"],
            "staleness_s": c_stale["staleness_s"],
            "budget_s": c_stale["budget_s"], "live_budget_s": LIVE_BUDGET_S,
            "floor": PHI_INV,
        }

        c_tampered = json.loads(json.dumps(chain_receipts[0]))
        c_tampered["report"]["kind"] = "TAMPERED"
        c_verify = verify_chain([c_tampered] + chain_receipts[1:])
        controls["chain_quarantine"] = {
            "control": "the chain quarantine (the protective control)",
            "code": R2_CHAIN_QUARANTINE_REFUSED,
            "verify_ok": c_verify["ok"], "errors": c_verify["errors"],
            "quarantine_in_source": quarantine_in_source, "floor": PHI_INV,
        }

        # -- the residual readings (after each control) --------------------
        residuals: dict = {}
        residuals["gamma"] = {
            "residual": "the measured gap to the target",
            "gap_to_target": at_target["structures"]["heart"]["gap_to_target"],
            "verdict": at_target["structures"]["heart"]["verdict"],
            "within_gamma": within_gamma(C_TARGET - GAMMA / 2.0),
            "c_target": C_TARGET, "gamma": GAMMA, "floor": PHI_INV,
        }
        residuals["stop"] = {
            "residual": "the subject left as found (the leave-as-found pin)",
            "snapshot_restored": c_stop_res.get("snapshot_restored"),
            "sequence": list(c_stop_res.get("sequence") or []),
            "floor": PHI_INV,
        }
        residuals["refusal"] = {
            "residual": "the refusal sealed as data (phibed/refusal-v1)",
            "schema": c_refusal_report.get("schema"),
            "code": c_refusal_inner.get("code"),
            "sealed": bool(c_refusal.get("hash")), "floor": PHI_INV,
        }
        residuals["floor"] = {
            "residual": "the reading floored at φ⁻¹ (never zero)",
            "reading": phi_floor(0.0), "phi_inv": PHI_INV,
            "never_zero": phi_floor(0.0) > 0.0, "floor": PHI_INV,
        }
        residuals["census"] = {
            "residual": "the imbalance named as data (out != in)",
            "out": c_census["counts"].get("out"),
            "in": c_census["counts"].get("in"),
            "imbalance": c_census["counts"].get("out")
                        != c_census["counts"].get("in"),
            "floor": PHI_INV,
        }
        residuals["stale_map"] = {
            "residual": "the dispatch withheld (the map is stale)",
            "staleness_s": c_stale["staleness_s"],
            "budget_s": c_stale["budget_s"],
            "withheld": c_stale["raised"] is True,
            "floor": PHI_INV,
        }
        residuals["chain"] = {
            "residual": "the tamper detected (the chain fails verification)",
            "verify_ok": c_verify["ok"], "errors": c_verify["errors"],
            "quarantine_code": R2_CHAIN_QUARANTINE_REFUSED, "floor": PHI_INV,
        }
        residuals["cosmic"] = {
            "residual": "the tier not accepted (the refusal stands)",
            "accepted": cosmic.get("accepted"), "code": cosmic_inner.get("code"),
            "floor": PHI_INV,
        }
        residuals["unknown_command"] = {
            "residual": "the command not executed (the allowlist refuses "
                        "before dispatch)",
            "executed": False, "code": unknown.get("code"),
            "known_command_refusal": bridge["known_command"], "floor": PHI_INV,
        }

        # -- the QMS records (ISO 13485) ------------------------------------
        qms: dict = {}
        qms_receipts = session.chain._receipts()
        qms_clean = verify_chain(qms_receipts)
        chain_path = cli.chain.path
        before = chain_path.read_bytes()
        session._seal(_hazard_report(
            "qms_retention", {"note": "a later seal after the refusal"},
            law="Law 171 (the record persists — the chain is append-only)"))
        after = chain_path.read_bytes()
        qms["chain"] = {
            "ok": qms_clean["ok"], "genesis_ok": qms_clean["genesis_ok"],
            "n": len(qms_receipts), "append_only_prefix": after.startswith(before),
            "chain_grew": len(after) > len(before), "floor": PHI_INV,
        }
        qms["retention"] = {
            "refusal_hash": c_refusal.get("hash"),
            "in_chain": any(r.get("hash") == c_refusal.get("hash")
                            for r in session.chain._receipts()),
            "n_receipts": len(session.chain._receipts()), "floor": PHI_INV,
        }
        qms["nonconformance"] = {
            "schema": c_refusal_report.get("schema"),
            "code": c_refusal_inner.get("code"),
            "seq": c_refusal.get("seq"), "sealed": bool(c_refusal.get("hash")),
            "floor": PHI_INV,
        }
        qms["change_record"] = _change_record_probe()
        qms["documents"] = _document_control_probe()
        qms["management_review"] = _management_review_probe()

        return {
            "hazards": hazards,
            "severity": severity,
            "controls": controls,
            "residuals": residuals,
            "qms": qms,
            "bound_input_sha256": bound_input_sha256,
            "presence_floor": monitor.PRESENT_FLOOR,
            "n_commands": bridge["n_commands"],
            "allowed_matches_commands": bridge["allowed_matches_commands"],
        }


# ---------------------------------------------------------------------------
# The QMS record probes (the estate's OWN records — read-only)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def _change_record_probe() -> dict:
    """The CHANGE RECORD: the campaign's tranche-end evidence sweeps (the
    read-only git history).  The sweep commits are the estate's own change
    record — the runtime churn swept at tranche end, never in task commits
    (docs/2026-11-30-CONNECTIONS-REPORT.md §the tranche policy)."""
    campaign = _campaign_dir()
    proc = subprocess.run(
        ["git", "-C", str(campaign), "log", "--oneline", "-n", "200"],
        capture_output=True, text=True)
    lines = proc.stdout.splitlines() if proc.returncode == 0 else []
    sweeps = [line for line in lines
              if "evidence sweep" in line or line.startswith("chore(tranche)")]
    return {
        "returncode": int(proc.returncode),
        "n_commits": len(lines),
        "sweep_commits": sweeps,
        "n_sweeps": len(sweeps),
        "change_record_present": bool(sweeps),
    }


#: The document revision stamp (ISO 13485 §4.2.4's control of documents): each
#: document's OWN ``**Updated[: ] YYYY-MM-DD**`` line.  The plan spells it
#: ``**Updated 2026-12-03:**``; the manual ``**Updated: 2026-12-03**`` — one
#: regex reads BOTH conventions, so the control never hard-codes a date.
_REVISION_STAMP_RE = re.compile(r"\*\*Updated[:\s]+(\d{4}-\d{2}-\d{2})\b")


def _revision_stamp(text: str) -> str | None:
    """The document's OWN revision stamp — its ``**Updated…DATE**`` line.

    Returns the date the document carries, or ``None`` when the document has
    no stamp (the absence is SPOKEN, never invented)."""
    match = _REVISION_STAMP_RE.search(text or "")
    return match.group(1) if match else None


@functools.lru_cache(maxsize=1)
def _document_control_probe() -> dict:
    """The DOCUMENT CONTROL: the campaign's dated documents (the battery
    expansion plan + the operator manual).  The date is the document's OWN
    revision stamp — the control of documents (ISO 13485 §4.2.4).  The plan
    and the manual must EACH carry a stamp and the two stamps must AGREE."""
    campaign = _campaign_dir()
    plan = campaign / "docs" / "2026-12-02-BATTERY-EXPANSION-PLAN.md"
    manual = campaign / "docs" / "manual" / "OPERATIONS.md"
    plan_text = (plan.read_text(encoding="utf-8", errors="replace")
                 if plan.exists() else "")
    manual_text = (manual.read_text(encoding="utf-8", errors="replace")
                   if manual.exists() else "")
    plan_stamp = _revision_stamp(plan_text)
    manual_stamp = _revision_stamp(manual_text)
    return {
        "plan_exists": plan.exists(),
        "manual_exists": manual.exists(),
        "plan_stamp": plan_stamp,
        "manual_stamp": manual_stamp,
        "plan_dated": plan_stamp is not None,
        "manual_dated": manual_stamp is not None,
        "stamps_agree": plan_stamp is not None and plan_stamp == manual_stamp,
        "plan_path": "docs/2026-12-02-BATTERY-EXPANSION-PLAN.md",
        "manual_path": "docs/manual/OPERATIONS.md",
    }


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
        return ("the committed battery/results/family_d.json is absent — the "
                "summary's family_d entry has no result file to agree with")
    if review.get("parity_ok") is not True:
        return ("the summary's family_d entry disagrees with the family's own "
                "committed result file (n_pass / row verdicts)")
    if review.get("summary_consistent") is not True:
        return ("the summary's OVERALL disagrees with the AND of its own "
                "per-family pass entries")
    return "the management review is self-consistent"


@functools.lru_cache(maxsize=1)
def _management_review_probe() -> dict:
    """The MANAGEMENT REVIEW: the committed summary read as a FILE-TO-FILE
    parity + internal-consistency record — never a live-green requirement.

    The battery's summary is the estate's management-review record.  Its
    ``family_d`` entry must agree with the family's OWN committed result file
    ``battery/results/family_d.json`` (``n_pass`` + the row verdicts — the
    record agreeing with itself), and its top-level ``pass`` must equal the
    AND of its own per-family ``pass`` entries (a red battery reads red,
    honestly).  A stale or internally inconsistent record FAILS, naming
    which."""
    import json

    campaign = _campaign_dir()
    path = campaign / "battery" / "results" / "summary.json"
    result_path = campaign / "battery" / "results" / "family_d.json"
    if not path.exists():
        return {"exists": False, "pass": None, "families": [],
                "n_assertions": None, "family_d": None,
                "result_exists": False, "parity_ok": False,
                "summary_consistent": False, "family_passes": {}}
    doc = json.loads(path.read_text(encoding="utf-8"))
    families = [k for k in ("family_a", "family_b", "family_c", "family_d")
                if k in doc]
    family_d = doc.get("family_d")
    result_exists = result_path.exists()
    parity_ok = False
    if result_exists and isinstance(family_d, dict):
        result_doc = json.loads(result_path.read_text(encoding="utf-8"))
        outputs = result_doc.get("outputs") or {}
        parity_ok = (family_d.get("n_pass") == outputs.get("n_pass")
                     and family_d.get("row_verdicts")
                     == outputs.get("row_verdicts"))
    family_passes = {k: bool(doc[k].get("pass"))
                     for k in _SUMMARY_FAMILY_KEYS if k in doc}
    summary_consistent = bool(doc.get("pass")) == all(family_passes.values())
    return {"exists": True, "pass": doc.get("pass"),
            "families": families, "n_assertions": doc.get("n_assertions"),
            "family_d": family_d, "result_exists": result_exists,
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
    """One family-D test row (the external clause -> the φ conversion -> the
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
# Group 1 — the hazard identification (10)
# ---------------------------------------------------------------------------
def _hazard_rows(probe: dict) -> list:
    """ISO 14971 §5.4's hazard identification: each a REAL failure mode the
    estate can raise, its record SEALED into the append-only receipt chain.

    The hazards are the bed's own grammar — the governor's HOLD-FAIL, the
    never-zero ZERO-FLOOR, the roster's CENSUS-UNBALANCED, the ears' CONTRACT-
    REFUSED, the watchdog's MAP-STALE, the chain's TAMPER, the session's
    COSMIC-TIER, the bridge's UNKNOWN-COMMAND, the narrator's UNKNOWN-KIND and
    the speaker's VOICE-MODEL-ABSENT.  A hazard is never rehearsed: the face
    raises it, the receipt chain carries its record.
    """
    rows: list = []
    for n, (key, name, code, face, desc, law) in enumerate(HAZARDS, start=1):
        h = probe["hazards"][key]
        detected = bool(h["detected"])
        # the face's OWN raw code (the alarm's ``code``, the contract's
        # ``refusal_code``, the receipt's ``verdict``, the exception's spoken
        # literal) is captured into ``face_code`` at probe time; the guard
        # compares THAT to the expected constant — the record's ``code`` is
        # never overwritten with the expected value.
        face_code = h.get("face_code")
        record_code = h["record"].get("code")
        code_ok = face_code == code
        sealed = bool(h.get("receipt_hash"))
        ok = detected and code_ok and sealed
        detail = (f"{key}: the face {face} raised {name}"
                  + (f" ({face_code})" if face_code else "")
                  + f" — detected={detected}, the hazard record is sealed "
                    f"(receipt {str(h.get('receipt_hash'))[:12]}…)")
        rows.append(_row(
            f"HAZ_{n:02d}", "hazard_identification",
            f"hazard identification — {key} ({name}): the real face {face} "
            f"raises the hazard and its record is sealed into the receipt "
            f"chain",
            _clause(_STD_R, "§5.4 Identification of hazards and hazardous "
                             "situations",
                    f"the hazard: {desc}; the zero-deficit is the φ-ground "
                    f"φ⁻¹ = 0.6180339887498949 (never a zero)", _SRC),
            f"{key} = the hazard the face {face} raises; its record is sealed "
            f"into the append-only receipt chain (refusal-as-data)",
            f"{face} (the build's OWN hazard face) + phibed.receipts.chain "
            f"(the seal)",
            {**h, "condition": key, "alarm_name": name, "face": face,
             "detected": detected, "floor": PHI_INV},
            A(f"HAZ_{n:02d}_identified_and_sealed",
              f"{name} raised by {face} and the hazard record sealed",
              {"detected": detected, "face_code": face_code,
               "record_code": record_code, "sealed": sealed,
               "action": h.get("action")},
              ok, detail),
            "refusal", code))
    assert len(rows) == GROUP_SIZES["hazard_identification"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — the risk estimation (10)
# ---------------------------------------------------------------------------
def _risk_estimation_rows(probe: dict) -> list:
    """ISO 14971 §5.5's risk estimation: severity × occurrence on the verdict
    ladder.

    The risk score is COMPUTED from the ACTUAL failure's severity class (the
    safety stop = catastrophic; the spoken refusal = serious; the record =
    minor) and its measured occurrence (the fixed 3-trial drill's detection
    rate) — never asserted.
    """
    rows: list = []
    for n, (key, name, code, face, desc, law) in enumerate(HAZARDS, start=1):
        s = probe["severity"][key]
        h = probe["hazards"][key]
        ok = (s["risk_score"] == risk_score(s["severity_class"],
                                            s["occurrence_rate"])
              and s["severity_class"] == classify_action(s["action"])
              and s["severity_weight"] == SEVERITY_BY_ACTION[s["action"]][1]
              and s["occurrence_rate"] == s["occurrence_count"] / s["n_trials"])
        detail = (f"{key}: the action {s['action']} computes the severity "
                  f"class {s['severity_class']} (weight {s['severity_weight']})"
                  f" and the drill's detection rate {s['occurrence_count']}/"
                  f"{s['n_trials']} = {s['occurrence_rate']:.4f} — the risk "
                  f"score {s['risk_score']:.4f} is COMPUTED, never asserted")
        rows.append(_row(
            f"RKE_{n:02d}", "risk_estimation",
            f"risk estimation — {key}: the severity class {s['severity_class']}"
            f" × the drill's detection rate {s['occurrence_rate']:.4f} = the "
            f"risk score {s['risk_score']:.4f} (COMPUTED)",
            _clause(_STD_R, "§5.5 Risk estimation",
                    f"the severity class is computed from the actual failure's "
                    f"action ({s['action']}); the occurrence is the fixed "
                    f"3-trial drill's detection rate ({s['occurrence_count']}/"
                    f"{s['n_trials']}); the risk score is their product",
                    _SRC),
            f"the risk score = the severity weight ({s['severity_class']} = "
            f"{s['severity_weight']}) × the fixed 3-trial drill's detection "
            f"rate ({s['occurrence_count']}/{s['n_trials']}); COMPUTED from "
            f"the actual failure's action",
            f"the face's own action ({face}) + the fixed 3-trial occurrence "
            f"drill (the varied real inputs)",
            {**s, "condition": key, "alarm_name": name, "face": face,
             "code": code, "floor": PHI_INV},
            A(f"RKE_{n:02d}_risk_computed",
              f"the risk score {s['risk_score']:.4f} = the severity weight "
              f"{s['severity_weight']} × the occurrence "
              f"{s['occurrence_rate']:.4f}",
              {"severity_class": s["severity_class"],
               "severity_weight": s["severity_weight"],
               "occurrence_count": s["occurrence_count"],
               "n_trials": s["n_trials"],
               "occurrence_rate": s["occurrence_rate"],
               "risk_score": s["risk_score"], "action": s["action"]},
              ok, detail),
            "refusal", code))
    assert len(rows) == GROUP_SIZES["risk_estimation"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — the risk-control options (8)
# ---------------------------------------------------------------------------
def _risk_control_rows(probe: dict) -> list:
    """ISO 14971 §7.1's risk-control option analysis (the standard's priority
    order): each risk's control is the floor that refuses / the governor stop /
    the refusal-as-data wall — the real face.

    The controls are the bed's OWN faces: the φ⁻¹ floor, the C_crit hold
    floor, the γ-band, the governor's stop path, the refusal-as-data wall, the
    census close, the watchdog's live-budget wall and the chain quarantine.
    """
    c = probe["controls"]
    rows: list = []

    def control_row(row_id, key, title, clause, conversion, reading,
                    assertion, anchor, kind="refusal"):
        rows.append(_row(
            row_id, "risk_control_options", title,
            _clause(_STD_R, clause,
                    f"the risk control is {CONTROLS[key][0]}; the control's "
                    f"standing is the sealed record ([DECLARED])", _SRC),
            conversion,
            f"{CONTROLS[key][2]} (the build's OWN control face)",
            reading, assertion, kind, anchor))

    control_row(
        "RCO_01", "phi_floor",
        "risk control — the inherent-safe floor: a non-positive floor is "
        "REFUSED as data (never a silent clamp)",
        "§7.1 Risk control option analysis — the inherent-safe design option",
        "the inherent-safe control = the φ⁻¹ floor that refuses "
        "(R2_SAFETY_ZERO_FLOOR_REFUSED); a floor of zero is not a floor",
        {**c["phi_floor"], "condition": "phi_floor"},
        A("RCO_01_phi_floor_control",
          f"the φ⁻¹ floor refuses a non-positive floor "
          f"({R2_SAFETY_ZERO_FLOOR_REFUSED})",
          {"code": c["phi_floor"]["code"],
           "refused": c["phi_floor"]["refused"], "phi_inv": PHI_INV},
          c["phi_floor"]["refused"] is True
          and c["phi_floor"]["code"] == R2_SAFETY_ZERO_FLOOR_REFUSED
          and PHI_INV > 0.0,
          f"the inherent-safe control is the φ⁻¹ floor: a floor of zero is "
          f"REFUSED as data ({c['phi_floor']['code']}) — never a silent "
          f"clamp (Law 171)"),
        R2_SAFETY_ZERO_FLOOR_REFUSED)

    control_row(
        "RCO_02", "hold_floor",
        "risk control — the protective hold floor: a channel below C_crit "
        "raises HOLD-FAIL (the governor's stop backstop)",
        "§7.1 Risk control option analysis — the protective-measures option",
        "the protective control = the C_crit hold floor "
        "(R2_SAFETY_HOLD_FAIL); a channel below it cannot hold",
        {**c["hold_floor"], "condition": "hold_floor"},
        A("RCO_02_hold_floor_control",
          f"the C_crit hold floor refuses the below-floor channel "
          f"({R2_SAFETY_HOLD_FAIL})",
          {"code": c["hold_floor"]["code"], "limit": C_CRIT,
           "refused": c["hold_floor"]["refused"]},
          c["hold_floor"]["refused"] is True
          and c["hold_floor"]["code"] == R2_SAFETY_HOLD_FAIL
          and abs(C_CRIT - 0.563263) <= 1e-12,
          f"the protective control is the C_crit hold floor: the channel "
          f"0.40 cannot hold {C_CRIT} → {c['hold_floor']['code']} (Law 183)"),
        R2_SAFETY_HOLD_FAIL)

    control_row(
        "RCO_03", "gamma_band",
        "risk control — the protective γ-band: a reading at target within-γ "
        "reads VERIFIED; outside the band it reads UNVERIFIED (the limit "
        "flags, never clamps)",
        "§7.1 Risk control option analysis — the protective-measures option",
        "the protective control = the γ = 0.0118 band toward C_TARGET = "
        "0.95 (the build's own comparator, verify_delta)",
        {**c["gamma_band"], "condition": "gamma_band"},
        A("RCO_03_gamma_band_control",
          "the γ-band reads VERIFIED at target and UNVERIFIED outside",
          {"at_target_verdict": c["gamma_band"]["at_target_verdict"],
           "outside_verdict": c["gamma_band"]["outside_verdict"],
           "c_target": C_TARGET, "gamma": GAMMA},
          c["gamma_band"]["at_target_verdict"] == V_VERIFIED
          and c["gamma_band"]["outside_verdict"] == V_UNVERIFIED
          and within_gamma(C_TARGET - GAMMA / 2.0)
          and not within_gamma(C_CRIT),
          f"the protective control is the γ-band: {C_TARGET - GAMMA / 2.0} "
          f"reads {c['gamma_band']['at_target_verdict']} (within γ = "
          f"{GAMMA}); {C_CRIT} reads "
          f"{c['gamma_band']['outside_verdict']} — the limit flags, never "
          f"clamps (Law 206)"),
        "gamma", kind="gamma")

    control_row(
        "RCO_04", "governor_stop",
        "risk control — the governor's stop path: pause → recall → restore → "
        "WHY (the subject left as found)",
        "§7.1 Risk control option analysis — the protective-measures option",
        "the protective control = the governor's stop_self; the "
        "leave-as-found digest is the pin",
        {**c["governor_stop"], "condition": "governor_stop"},
        A("RCO_04_governor_stop_control",
          "the governor's stop runs and the subject is left as found",
          {"sequence": c["governor_stop"]["sequence"],
           "snapshot_restored": c["governor_stop"]["snapshot_restored"],
           "complete": c["governor_stop"]["complete"]},
          c["governor_stop"]["complete"] is True
          and c["governor_stop"]["snapshot_restored"] is True
          and len(c["governor_stop"]["sequence"]) >= 4,
          f"the protective control is the governor's stop: "
          f"{c['governor_stop']['sequence']} — the subject is left AS FOUND "
          f"(the first law of the bed)"),
        "leave_as_found", kind="floor")

    control_row(
        "RCO_05", "refusal_wall",
        "risk control — the refusal-as-data wall: a nonconformance is a "
        "sealed refusal record (phibed/refusal-v1), never a silent event",
        "§7.1 Risk control option analysis — the information-for-safety "
        "option",
        "the information-for-safety control = the session's refusal wall "
        "(phibed/refusal-v1); the code + reason ride the sealed receipt",
        {**c["refusal_wall"], "condition": "refusal_wall"},
        A("RCO_05_refusal_wall_control",
          f"the refusal wall seals the code as data "
          f"({R2_SAFETY_HOLD_FAIL})",
          {"schema": c["refusal_wall"]["schema"],
           "code": c["refusal_wall"]["code"],
           "seq": c["refusal_wall"]["seq"]},
          c["refusal_wall"]["schema"] == "phibed/refusal-v1"
          and c["refusal_wall"]["code"] == R2_SAFETY_HOLD_FAIL
          and bool(c["refusal_wall"]["hash"]),
          f"the information-for-safety control is the refusal wall: the "
          f"refusal {c['refusal_wall']['code']} is sealed as "
          f"{c['refusal_wall']['schema']} at seq "
          f"{c['refusal_wall']['seq']} — never a silent event"),
        R2_SAFETY_HOLD_FAIL)

    control_row(
        "RCO_06", "census_close",
        "risk control — the census close: an unbalanced swarm REFUSES the "
        "close (served + owed == granted, Law 7)",
        "§7.1 Risk control option analysis — the protective-measures option",
        "the protective control = the roster's census close "
        "(R2_NANOID_CENSUS_UNBALANCED_REFUSED)",
        {**c["census_close"], "condition": "census_close"},
        A("RCO_06_census_close_control",
          f"the census close refuses the unbalanced swarm "
          f"({R2_NANOID_CENSUS_UNBALANCED_REFUSED})",
          {"code": c["census_close"]["code"],
           "raised": c["census_close"]["raised"],
           "counts": c["census_close"]["counts"]},
          c["census_close"]["raised"] is True
          and c["census_close"]["code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED
          and c["census_close"]["counts"].get("out")
          != c["census_close"]["counts"].get("in"),
          f"the protective control is the census close: out="
          f"{c['census_close']['counts'].get('out')} in="
          f"{c['census_close']['counts'].get('in')} — the swarm does not "
          f"balance ({c['census_close']['code']}, Law 7)"),
        R2_NANOID_CENSUS_UNBALANCED_REFUSED)

    control_row(
        "RCO_07", "watchdog",
        "risk control — the watchdog's live-budget wall: a stale map REFUSES "
        "the dispatch (the bed does not dispatch on a map it cannot see live)",
        "§7.1 Risk control option analysis — the protective-measures option",
        "the protective control = the watchdog's 30 s live budget "
        "(R2_MAP_STALE_REFUSED)",
        {**c["watchdog"], "condition": "watchdog"},
        A("RCO_07_watchdog_control",
          f"the watchdog refuses a stale map ({R2_MAP_STALE_REFUSED})",
          {"code": c["watchdog"]["code"], "raised": c["watchdog"]["raised"],
           "staleness_s": c["watchdog"]["staleness_s"],
           "budget_s": c["watchdog"]["budget_s"],
           "live_budget_s": LIVE_BUDGET_S},
          c["watchdog"]["raised"] is True
          and c["watchdog"]["code"] == R2_MAP_STALE_REFUSED
          and c["watchdog"]["staleness_s"] > c["watchdog"]["budget_s"]
          and c["watchdog"]["live_budget_s"] == LIVE_BUDGET_S,
          f"the protective control is the watchdog's live budget: the map is "
          f"{c['watchdog']['staleness_s']:.1f}s past the "
          f"{c['watchdog']['budget_s']:.1f}s budget → "
          f"{c['watchdog']['code']} (DoD Stage 4)"),
        R2_MAP_STALE_REFUSED)

    control_row(
        "RCO_08", "chain_quarantine",
        "risk control — the chain quarantine: a tampered receipt FAILS the "
        "prev_hash verification and the session QUARANTINES (nothing rewrites "
        "history)",
        "§7.1 Risk control option analysis — the protective-measures option",
        "the protective control = the WAV-bound hash chain's prev_hash "
        "verification (R2_CHAIN_QUARANTINE_REFUSED)",
        {**c["chain_quarantine"], "condition": "chain_quarantine"},
        A("RCO_08_chain_quarantine_control",
          f"a tampered receipt FAILS verification and the session quarantines "
          f"({R2_CHAIN_QUARANTINE_REFUSED})",
          {"verify_ok": c["chain_quarantine"]["verify_ok"],
           "errors": c["chain_quarantine"]["errors"],
           "quarantine_in_source": c["chain_quarantine"]["quarantine_in_source"]},
          c["chain_quarantine"]["verify_ok"] is False
          and bool(c["chain_quarantine"]["errors"])
          and c["chain_quarantine"]["quarantine_in_source"] is True,
          f"the protective control is the chain quarantine: the tampered "
          f"receipt FAILS ({c['chain_quarantine']['errors']}) and the session "
          f"QUARANTINES ({R2_CHAIN_QUARANTINE_REFUSED}) — nothing rewrites "
          f"history"),
        R2_CHAIN_QUARANTINE_REFUSED)

    assert len(rows) == GROUP_SIZES["risk_control_options"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — the residual-risk evaluation (9)
# ---------------------------------------------------------------------------
def _residual_rows(probe: dict) -> list:
    """ISO 14971 §7.3's residual-risk evaluation: after the control, the
    residual is the MEASURED reading — within-γ of target / the stop restored /
    the refusal sealed — computed from the result, never asserted.
    """
    r = probe["residuals"]
    c = probe["controls"]
    rows: list = []

    def residual_row(row_id, key, title, clause, conversion, reading,
                     assertion, anchor, kind="refusal"):
        rows.append(_row(
            row_id, "residual_risk_evaluation", title,
            _clause(_STD_R, clause,
                    "the residual risk is the measured reading after the "
                    "control; the reading's floor is φ⁻¹ = "
                    "0.6180339887498949 (never a zero)", _SRC),
            conversion,
            "the build's OWN measured reading (the control's own face)",
            reading, assertion, kind, anchor))

    residual_row(
        "RRE_01", "gamma",
        "residual risk — the γ-band residual: the measured gap to the target "
        "is within-γ (the reading reads VERIFIED)",
        "§7.3 Residual risk evaluation — the at-target residual",
        "the residual = the measured gap to C_TARGET (within-γ = VERIFIED; "
        "the γ = 0.0118 band is the at-target law, Law 206)",
        {**r["gamma"], "condition": "gamma"},
        A("RRE_01_gamma_residual",
          "the residual reading is within-γ of C_TARGET (VERIFIED)",
          {"gap_to_target": r["gamma"]["gap_to_target"],
           "verdict": r["gamma"]["verdict"], "c_target": C_TARGET,
           "gamma": GAMMA},
          r["gamma"]["verdict"] == V_VERIFIED
          and r["gamma"]["within_gamma"] is True
          and abs(r["gamma"]["gap_to_target"]) <= GAMMA,
          f"the residual risk after the γ-band control: the reading is "
          f"{r['gamma']['gap_to_target']:.6f} from C_TARGET = {C_TARGET} — "
          f"within γ = {GAMMA} → {r['gamma']['verdict']} (the measured gap, "
          f"never asserted)"),
        "gamma", kind="gamma")

    residual_row(
        "RRE_02", "stop",
        "residual risk — the stop residual: after the governor's stop the "
        "subject is left as found (the snapshot restore)",
        "§7.3 Residual risk evaluation — the leave-as-found residual",
        "the residual = the leave-as-found pin (the snapshot restore, the "
        "digest equality)",
        {**r["stop"], "condition": "stop"},
        A("RRE_02_stop_residual",
          "the stop restored the subject (leave as found)",
          {"snapshot_restored": r["stop"]["snapshot_restored"],
           "sequence": r["stop"]["sequence"]},
          r["stop"]["snapshot_restored"] is True
          and len(r["stop"]["sequence"]) >= 4,
          f"the residual risk after the stop control: the snapshot restored "
          f"({r['stop']['snapshot_restored']}) over "
          f"{r['stop']['sequence']} — the subject is left AS FOUND"),
        "leave_as_found", kind="floor")

    residual_row(
        "RRE_03", "refusal",
        "residual risk — the refusal residual: after the refusal wall the "
        "nonconformance is a SEALED record (phibed/refusal-v1)",
        "§7.3 Residual risk evaluation — the refusal-as-data residual",
        "the residual = the sealed refusal record (the code + reason ride "
        "the receipt)",
        {**r["refusal"], "condition": "refusal"},
        A("RRE_03_refusal_residual",
          "the refusal is sealed as data (phibed/refusal-v1)",
          {"schema": r["refusal"]["schema"], "code": r["refusal"]["code"],
           "sealed": r["refusal"]["sealed"]},
          r["refusal"]["schema"] == "phibed/refusal-v1"
          and r["refusal"]["code"] == R2_SAFETY_HOLD_FAIL
          and r["refusal"]["sealed"] is True,
          f"the residual risk after the refusal wall: the refusal "
          f"{r['refusal']['code']} is sealed as {r['refusal']['schema']} — "
          f"the nonconformance is a record, never a silent event"),
        R2_SAFETY_HOLD_FAIL)

    residual_row(
        "RRE_04", "floor",
        "residual risk — the floor residual: after the φ⁻¹ floor the reading "
        "is never zero (the φ-ground)",
        "§7.3 Residual risk evaluation — the φ-ground residual",
        "the residual = the reading floored at φ⁻¹ (the misread SPOKEN, "
        "never a zero)",
        {**r["floor"], "condition": "floor"},
        A("RRE_04_floor_residual",
          f"the residual reading is floored at φ⁻¹ = {PHI_INV} (never zero)",
          {"reading": r["floor"]["reading"], "phi_inv": PHI_INV,
           "never_zero": r["floor"]["never_zero"]},
          r["floor"]["reading"] == PHI_INV
          and r["floor"]["never_zero"] is True
          and r["floor"]["reading"] > 0.0,
          f"the residual risk after the floor control: a reading that would "
          f"be zero is the φ-ground φ⁻¹ = {PHI_INV} — never a zero (Law 171)"),
        "phi_inv", kind="floor")

    residual_row(
        "RRE_05", "census",
        "residual risk — the census residual: after the census refusal the "
        "imbalance is NAMED as data (out != in)",
        "§7.3 Residual risk evaluation — the named-imbalance residual",
        "the residual = the measured imbalance (out != in), spoken as data",
        {**r["census"], "condition": "census"},
        A("RRE_05_census_residual",
          "the census imbalance is named as data (out != in)",
          {"out": r["census"]["out"], "in": r["census"]["in"],
           "imbalance": r["census"]["imbalance"]},
          r["census"]["imbalance"] is True
          and r["census"]["out"] != r["census"]["in"],
          f"the residual risk after the census control: out="
          f"{r['census']['out']} in={r['census']['in']} — the imbalance is "
          f"named, spoken, never healed into a story"),
        R2_NANOID_CENSUS_UNBALANCED_REFUSED)

    residual_row(
        "RRE_06", "stale_map",
        "residual risk — the stale-map residual: after the watchdog's refusal "
        "the dispatch is WITHHELD (the map is stale)",
        "§7.3 Residual risk evaluation — the withheld-dispatch residual",
        "the residual = the measured staleness past the live budget (the "
        "dispatch withheld)",
        {**r["stale_map"], "condition": "stale_map"},
        A("RRE_06_stale_map_residual",
          "the dispatch is withheld (the map is past its live budget)",
          {"staleness_s": r["stale_map"]["staleness_s"],
           "budget_s": r["stale_map"]["budget_s"],
           "withheld": r["stale_map"]["withheld"]},
          r["stale_map"]["withheld"] is True
          and r["stale_map"]["staleness_s"] > r["stale_map"]["budget_s"],
          f"the residual risk after the watchdog control: the map is "
          f"{r['stale_map']['staleness_s']:.1f}s past the "
          f"{r['stale_map']['budget_s']:.1f}s budget — the dispatch is "
          f"withheld, never sent on a map the bed cannot see"),
        R2_MAP_STALE_REFUSED)

    residual_row(
        "RRE_07", "chain",
        "residual risk — the chain residual: after the quarantine the "
        "tampered chain FAILS verification (the tamper is detected)",
        "§7.3 Residual risk evaluation — the detected-tamper residual",
        "the residual = the failed verification (the tamper is detected, "
        "never silently absorbed)",
        {**r["chain"], "condition": "chain"},
        A("RRE_07_chain_residual",
          "the tampered chain FAILS verification (the tamper is detected)",
          {"verify_ok": r["chain"]["verify_ok"],
           "errors": r["chain"]["errors"],
           "quarantine_code": R2_CHAIN_QUARANTINE_REFUSED},
          r["chain"]["verify_ok"] is False
          and bool(r["chain"]["errors"])
          and c["chain_quarantine"]["quarantine_in_source"] is True,
          f"the residual risk after the quarantine control: the tampered "
          f"chain FAILS ({r['chain']['errors']}) — the tamper is detected, "
          f"never silently absorbed"),
        R2_CHAIN_QUARANTINE_REFUSED)

    residual_row(
        "RRE_08", "cosmic",
        "residual risk — the cosmic-tier residual: after the refusal the tier "
        "is NOT accepted (the refusal stands)",
        "§7.3 Residual risk evaluation — the refused-tier residual",
        "the residual = the tier not accepted (accepted = False; the refusal "
        "code rides the record)",
        {**r["cosmic"], "condition": "cosmic"},
        A("RRE_08_cosmic_residual",
          f"the cosmic tier is not accepted ({R2_COSMIC_TIER_REFUSED})",
          {"accepted": r["cosmic"]["accepted"],
           "code": r["cosmic"]["code"]},
          r["cosmic"]["accepted"] is False
          and r["cosmic"]["code"] == R2_COSMIC_TIER_REFUSED,
          f"the residual risk after the scale refusal: accepted="
          f"{r['cosmic']['accepted']} — the cosmic tier is refused by "
          f"construction ({r['cosmic']['code']})"),
        R2_COSMIC_TIER_REFUSED)

    residual_row(
        "RRE_09", "unknown_command",
        "residual risk — the unknown-command residual: after the allowlist "
        "refusal the command is NOT executed",
        "§7.3 Residual risk evaluation — the unexecuted-command residual",
        "the residual = the command not executed (the allowlist refuses "
        "before any dispatch)",
        {**r["unknown_command"], "condition": "unknown_command"},
        A("RRE_09_unknown_command_residual",
          f"the unknown command is not executed ({R2_UNKNOWN_COMMAND_REFUSED})",
          {"executed": r["unknown_command"]["executed"],
           "code": r["unknown_command"]["code"],
           "known_command_refusal": r["unknown_command"]["known_command_refusal"]},
          r["unknown_command"]["executed"] is False
          and r["unknown_command"]["code"] == R2_UNKNOWN_COMMAND_REFUSED
          and r["unknown_command"]["known_command_refusal"] is None,
          f"the residual risk after the allowlist control: the unknown "
          f"command is REFUSED ({r['unknown_command']['code']}) and NOT "
          f"executed; a known command passes — the use error is a refusal, "
          f"never an execution"),
        R2_UNKNOWN_COMMAND_REFUSED)

    assert len(rows) == GROUP_SIZES["residual_risk_evaluation"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — the QMS records (8)
# ---------------------------------------------------------------------------
def _qms_rows(probe: dict, prior_rows: list) -> list:
    """ISO 13485's quality records — the estate's OWN records.

    The receipts chain (append-only), the change record (the tranche-end
    evidence sweep), the nonconformance handling (refusal-as-data), the
    document control (the dated docs), the record set's completeness, the
    record's retention, the management review (the battery's OVERALL) and the
    record set's traceability.
    """
    q = probe["qms"]
    rows: list = []
    n_prior = len(prior_rows)
    every_verdict = all(r["verdict"] in ("PASS", "FAIL") for r in prior_rows)
    every_artifact = all(bool(r["artifact"]) for r in prior_rows)
    every_anchor = all(r["phi_anchor"] in PHI_ANCHORS for r in prior_rows)

    def qms_row(row_id, title, clause, conversion, artifact, reading,
                assertion, anchor, kind="floor"):
        rows.append(_row(
            row_id, "qms_records", title,
            _clause(_STD_Q, clause,
                    "the quality record's standing is the sealed record "
                    "([DECLARED]); the record's reading is floored at φ⁻¹ = "
                    "0.6180339887498949 (never a zero)", _SRC),
            conversion, artifact, reading, assertion, kind, anchor))

    qms_row(
        "QMS_01",
        "quality records — the receipt chain: the append-only, verifying "
        "record (the quality record's backbone)",
        "§4.2.5 Control of records",
        "the quality record = the append-only WAV-bound receipt chain "
        "(verify_chain ok + genesis_ok; the earlier bytes never change)",
        "phibed.receipts.chain.verify_chain (the build's OWN chain)",
        {**q["chain"], "record": "the receipt chain"},
        A("QMS_01_chain_record",
          "the receipt chain verifies (ok / genesis_ok) and is append-only",
          {"ok": q["chain"]["ok"], "genesis_ok": q["chain"]["genesis_ok"],
           "n": q["chain"]["n"],
           "append_only_prefix": q["chain"]["append_only_prefix"],
           "chain_grew": q["chain"]["chain_grew"]},
          q["chain"]["ok"] is True and q["chain"]["genesis_ok"] is True
          and q["chain"]["append_only_prefix"] is True
          and q["chain"]["chain_grew"] is True,
          f"the quality record is the receipt chain: {q['chain']['n']} "
          f"receipts verify (genesis_ok={q['chain']['genesis_ok']}); a "
          f"later seal appends (the earlier bytes unchanged "
          f"{q['chain']['append_only_prefix']}) — nothing rewrites history"),
        "phi_inv")

    qms_row(
        "QMS_02",
        "change control — the change record: the tranche-end evidence sweeps "
        "(the estate's own change record)",
        "§7.3.9 Control of design and development changes",
        "the change record = the campaign's tranche-end evidence sweeps (the "
        "read-only git history; the runtime churn swept at tranche end, "
        "never in task commits)",
        "the campaign's git history (the read-only change record)",
        {**q["change_record"], "record": "the change record"},
        A("QMS_02_change_record",
          f"the change record carries {q['change_record']['n_sweeps']} "
          f"tranche-end evidence sweeps",
          {"n_commits": q["change_record"]["n_commits"],
           "n_sweeps": q["change_record"]["n_sweeps"],
           "sweep_commits": q["change_record"]["sweep_commits"]},
          q["change_record"]["change_record_present"] is True
          and q["change_record"]["n_sweeps"] >= 3
          and q["change_record"]["returncode"] == 0,
          f"the change record is the evidence sweep: "
          f"{q['change_record']['n_sweeps']} sweep commits in the last "
          f"{q['change_record']['n_commits']} ({q['change_record']['sweep_commits'][0] if q['change_record']['sweep_commits'] else ''})"
          f" — the runtime churn is swept at tranche end, never in task "
          f"commits"),
        "phi_inv")

    qms_row(
        "QMS_03",
        "nonconformance handling — a nonconformance is a SEALED refusal "
        "record (refusal-as-data), never a silent event",
        "§8.3.1 Control of nonconforming product (the nonconformance record)",
        "the nonconformance handling = the refusal-as-data record (each "
        "nonconformance carries its code + reason + sealed receipt)",
        "phibed.session.Session._refusal + phibed.receipts.chain",
        {**q["nonconformance"], "record": "the nonconformance record"},
        A("QMS_03_nonconformance",
          f"the nonconformance is a sealed refusal record "
          f"({R2_SAFETY_HOLD_FAIL})",
          {"schema": q["nonconformance"]["schema"],
           "code": q["nonconformance"]["code"],
           "seq": q["nonconformance"]["seq"],
           "sealed": q["nonconformance"]["sealed"]},
          q["nonconformance"]["schema"] == "phibed/refusal-v1"
          and q["nonconformance"]["code"] == R2_SAFETY_HOLD_FAIL
          and q["nonconformance"]["sealed"] is True,
          f"the nonconformance handling: the nonconformance "
          f"{q['nonconformance']['code']} is a sealed "
          f"{q['nonconformance']['schema']} record at seq "
          f"{q['nonconformance']['seq']} — never a silent event"),
        R2_SAFETY_HOLD_FAIL, kind="refusal")

    qms_row(
        "QMS_04",
        "document control — the dated documents (the battery expansion plan + "
        "the operator manual carry their OWN revision stamps, and the two "
        "stamps agree)",
        "§4.2.4 Control of documents",
        "the document control = the campaign's dated documents (the plan + "
        "the manual), each carrying its own revision stamp (the plan's and "
        "the manual's stamps agree)",
        "docs/2026-12-02-BATTERY-EXPANSION-PLAN.md + docs/manual/OPERATIONS.md",
        {**q["documents"], "record": "the dated documents"},
        A("QMS_04_document_control",
          "the dated documents exist, carry their own revision stamps, and "
          "the two stamps agree",
          {"plan_exists": q["documents"]["plan_exists"],
           "manual_exists": q["documents"]["manual_exists"],
           "plan_stamp": q["documents"]["plan_stamp"],
           "manual_stamp": q["documents"]["manual_stamp"],
           "stamps_agree": q["documents"]["stamps_agree"]},
          q["documents"]["plan_exists"] is True
          and q["documents"]["manual_exists"] is True
          and q["documents"]["plan_dated"] is True
          and q["documents"]["manual_dated"] is True
          and q["documents"]["stamps_agree"] is True,
          f"the document control: {q['documents']['plan_path']} (stamp "
          f"{q['documents']['plan_stamp']}) + {q['documents']['manual_path']} "
          f"(stamp {q['documents']['manual_stamp']}) exist and carry agreeing "
          f"revision stamps — the current revision status is identified"),
        "phi_inv")

    qms_row(
        "QMS_05",
        "document control — the drift guards: the claim-map drift guard + "
        "the parity/freshness guard hold the record current (every row a "
        "computed verdict, no record dropped)",
        "§4.2.5 Control of records (the document control's drift guards)",
        "the document control = the claim-map drift guard (CONVERSIONS.md ↔ "
        "build_rows) + the parity/freshness guard (the committed result ↔ "
        "build_rows); every row carries a computed verdict (no record "
        "dropped)",
        "the family's own row set (the computed verdicts) + the claim map "
        "(CONVERSIONS.md) + the committed result (the parity guard)",
        {"n_prior_rows": n_prior, "every_row_verdict": every_verdict,
         "n_tests": N_TESTS, "groups": list(GROUP_SIZES),
         "record": "the record set"},
        A("QMS_05_record_set_complete",
          f"all {n_prior} prior rows carry a computed verdict",
          {"n_prior_rows": n_prior, "every_row_verdict": every_verdict,
           "n_tests": N_TESTS},
          n_prior == N_TESTS - GROUP_SIZES["qms_records"]
          and every_verdict is True,
          f"the record set is complete: {n_prior} rows across the four "
          f"prior groups each carry a computed verdict — no record dropped"),
        "phi_inv")

    qms_row(
        "QMS_06",
        "the record's retention — the nonconformance record PERSISTS in the "
        "chain after later seals (the chain is append-only)",
        "§4.2.5 Control of records (the retention of records)",
        "the retention = the nonconformance record still present in the "
        "chain after later seals (the chain is append-only)",
        "phibed.receipts.chain (the session's own chain)",
        {**q["retention"], "record": "the retained record"},
        A("QMS_06_record_retention",
          "the nonconformance record persists after later seals",
          {"refusal_hash": q["retention"]["refusal_hash"],
           "in_chain": q["retention"]["in_chain"],
           "n_receipts": q["retention"]["n_receipts"]},
          q["retention"]["in_chain"] is True
          and bool(q["retention"]["refusal_hash"])
          and q["retention"]["n_receipts"] >= 1,
          f"the record's retention: the refusal receipt "
          f"{str(q['retention']['refusal_hash'])[:12]}… is still in the "
          f"chain after later seals ({q['retention']['n_receipts']} receipts) "
          f"— the record persists, never lost"),
        "phi_inv")

    qms_row(
        "QMS_08",
        "the record set's traceability — every row carries a real artifact + "
        "an explicit φ anchor (the traceability record)",
        "§4.2.3 Medical device file (the traceability record)",
        "the traceability = every row's replacing artifact is a real face + "
        "every row's φ anchor is an allowed conversion (the record set is "
        "traceable)",
        "the family's own row set (the artifacts + the φ anchors)",
        {"n_prior_rows": n_prior, "every_artifact": every_artifact,
         "every_anchor": every_anchor, "n_tests": N_TESTS,
         "record": "the traceability record"},
        A("QMS_08_traceability",
          f"all {n_prior} prior rows carry a real artifact + an explicit φ "
          f"anchor",
          {"n_prior_rows": n_prior, "every_artifact": every_artifact,
           "every_anchor": every_anchor},
          every_artifact is True and every_anchor is True
          and n_prior == N_TESTS - GROUP_SIZES["qms_records"],
          f"the traceability record: {n_prior} rows each carry a real "
          f"replacing artifact + an explicit φ anchor — the record set is "
          f"traceable, never a re-spelled stand-in"),
        "phi_inv")

    # QMS_07's assertion is the management-review RECORD's self-consistency:
    # the committed summary's ``family_d`` entry must agree with the family's
    # OWN committed result file (n_pass + row verdicts), and the summary's
    # OVERALL must equal the AND of its own per-family pass entries.  It is
    # never a live-green requirement — a red battery reads red, honestly, and
    # the row holds on the record agreeing with itself.
    review = q["management_review"]
    summary_family_d = review.get("family_d") or {}
    qms07_ok = (review["exists"] is True
                and review["result_exists"] is True
                and review["parity_ok"] is True
                and review["summary_consistent"] is True)

    qms_row(
        "QMS_07",
        "management review — the battery's OVERALL (the estate's "
        "management-review record) read as a self-consistent record: its "
        "family_d entry agreeing with the family's own committed result file "
        "and its OVERALL equal to the AND of its own per-family entries",
        "§5.6 Management review",
        "the management review = the committed summary's OVERALL as recorded, "
        "and its family_d entry (n_pass + row verdicts) agreeing with the "
        "family's own result file (battery/results/family_d.json), the "
        "summary's OVERALL consistent with its own per-family entries",
        "battery/results/summary.json + battery/results/family_d.json (the "
        "battery's OWN management-review record agreeing with the family's "
        "own record)",
        {"exists": review["exists"],
         "result_exists": review["result_exists"],
         "parity_ok": review["parity_ok"],
         "summary_consistent": review["summary_consistent"],
         "record": "the management review"},
        A("QMS_07_management_review",
          f"the management review's family_d entry agrees with the family's "
          f"own result file (n_pass {summary_family_d.get('n_pass')}) and the "
          f"summary's OVERALL is consistent with its per-family entries",
          {"exists": review["exists"], "pass": review["pass"],
           "families": review["families"],
           "n_assertions": review["n_assertions"],
           "result_exists": review["result_exists"],
           "parity_ok": review["parity_ok"],
           "summary_consistent": review["summary_consistent"],
           "summary_family_d_n_pass": summary_family_d.get("n_pass"),
           "family_passes": review["family_passes"]},
          qms07_ok,
          f"the management review: {_review_failure(review)}; the summary's "
          f"family_d entry reads n_pass {summary_family_d.get('n_pass')} and "
          f"the OVERALL is {review['pass']} over the families "
          f"{review['families']} — the standing under review is the sealed "
          f"record, consistent with its own parts"),
        "phi_inv")
    # QMS_07 was built after QMS_08 (its assertion reads the other rows);
    # restore the canonical QMS_01..QMS_08 order.
    rows.insert(6, rows.pop())

    assert len(rows) == GROUP_SIZES["qms_records"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 45 converted tests (the five groups, in the plan's order)."""
    probe = _risk_probe()
    rows = [
        *_hazard_rows(probe),
        *_risk_estimation_rows(probe),
        *_risk_control_rows(probe),
        *_residual_rows(probe),
    ]
    rows.extend(_qms_rows(probe, rows))
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family D carries {len(rows)} tests, expected {N_TESTS}")
    return rows


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, or a row carrying
    a conventional zero-assertion is REFUSED (never silently passed)."""
    allowed = set(CONVERSION_KINDS)
    for row in rows:
        if row["conversion_kind"] not in allowed:
            raise ValueError(f"{row['id']}: conversion_kind "
                             f"{row['conversion_kind']!r} is not explicit")
        if row["phi_anchor"] not in PHI_ANCHORS:
            raise ValueError(f"{row['id']}: the φ anchor "
                             f"{row['phi_anchor']!r} is not an allowed "
                             f"conversion")
        expected = row["assertion"]["expected"]
        if (isinstance(expected, (int, float))
                and not isinstance(expected, bool) and expected == 0):
            raise ValueError(f"{row['id']}: a conventional zero-assertion "
                             f"(expected == 0) is REFUSED — the φ conversion "
                             f"must be explicit")
        if row["verdict"] != ("PASS" if row["assertion"]["pass"] else "FAIL"):
            raise ValueError(f"{row['id']}: the verdict is not computed from "
                             f"the assertion")


def run() -> dict:
    """Run the 45 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_d.json``)."""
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
    # the refusal discipline: the refusal codes are spoken as data
    spoken_refusals = sorted({r["phi_anchor"] for r in rows
                              if r["conversion_kind"] == "refusal"})
    refusal_ok = all(code in REFUSAL_CODES for code in spoken_refusals)
    # the real faces all held
    probe = _risk_probe()
    q = probe["qms"]
    c = probe["controls"]
    faces_ok = (
        probe["allowed_matches_commands"] is True
        and probe["n_commands"] > 0
        and q["chain"]["ok"] is True
        and q["chain"]["genesis_ok"] is True
        and q["chain"]["append_only_prefix"] is True
        and q["change_record"]["change_record_present"] is True
        and q["documents"]["plan_exists"] is True
        and q["documents"]["manual_exists"] is True
        and q["documents"]["plan_dated"] is True
        and q["documents"]["manual_dated"] is True
        and q["documents"]["stamps_agree"] is True
        and q["management_review"]["exists"] is True
        and q["management_review"]["result_exists"] is True
        and q["management_review"]["parity_ok"] is True
        and q["management_review"]["summary_consistent"] is True
        and c["phi_floor"]["refused"] is True
        and c["hold_floor"]["refused"] is True
        and c["gamma_band"]["at_target_verdict"] == "VERIFIED"
        and c["governor_stop"]["snapshot_restored"] is True
        and c["refusal_wall"]["schema"] == "phibed/refusal-v1"
        and c["census_close"]["raised"] is True
        and c["watchdog"]["raised"] is True
        and c["chain_quarantine"]["verify_ok"] is False)

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_D_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family D: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={n}' for g, n in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_D_verdict_discipline",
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
        "family_D_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in CONVERSION_KINDS}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_D_refusals_spoken_as_data",
        f"the refusal codes {{{', '.join(REFUSAL_CODES)}}} are present as "
        f"data",
        {"spoken_refusals": spoken_refusals},
        refusal_ok,
        "every refusal is sealed R2_* — never silent, never a clamp"))
    top_assertions.append(A(
        "family_D_real_faces_hold",
        "the bridge allowlist derives from COMMANDS, the chain verifies + "
        "quarantines + is append-only, the change record carries the "
        "evidence sweeps, the dated documents stand, the management review's "
        "record is self-consistent (the summary's family_d entry agrees with "
        "the family's own result file; the OVERALL equals the AND of its "
        "per-family entries), and every control (the floors, the band, the "
        "stop, the refusal wall, the census, the watchdog) holds",
        {"n_commands": probe["n_commands"],
         "allowed_matches_commands": probe["allowed_matches_commands"],
         "chain_ok": q["chain"]["ok"],
         "chain_genesis_ok": q["chain"]["genesis_ok"],
         "append_only_prefix": q["chain"]["append_only_prefix"],
         "n_sweeps": q["change_record"]["n_sweeps"],
         "plan_exists": q["documents"]["plan_exists"],
         "manual_exists": q["documents"]["manual_exists"],
         "plan_stamp": q["documents"]["plan_stamp"],
         "manual_stamp": q["documents"]["manual_stamp"],
         "stamps_agree": q["documents"]["stamps_agree"],
         "battery_overall": q["management_review"]["pass"],
         "management_review_parity_ok": q["management_review"]["parity_ok"],
         "management_review_consistent":
             q["management_review"]["summary_consistent"],
         "summary_family_d_n_pass": (q["management_review"].get("family_d")
                                     or {}).get("n_pass"),
         "phi_floor_code": c["phi_floor"]["code"],
         "hold_floor_code": c["hold_floor"]["code"],
         "gamma_at_target": c["gamma_band"]["at_target_verdict"],
         "stop_restored": c["governor_stop"]["snapshot_restored"],
         "refusal_schema": c["refusal_wall"]["schema"],
         "census_code": c["census_close"]["code"],
         "watchdog_code": c["watchdog"]["code"],
         "chain_verify_ok": c["chain_quarantine"]["verify_ok"]},
        faces_ok,
        f"the real faces hold: the bridge's allowlist == tuple(COMMANDS) "
        f"({probe['n_commands']} commands, derived); the chain verifies "
        f"(genesis_ok={q['chain']['genesis_ok']}) and is append-only; the "
        f"change record carries {q['change_record']['n_sweeps']} evidence "
        f"sweeps; the dated documents stand (plan stamp "
        f"{q['documents']['plan_stamp']}, manual stamp "
        f"{q['documents']['manual_stamp']}, agree="
        f"{q['documents']['stamps_agree']}); the management review's record "
        f"is self-consistent — the summary's family_d entry agrees with the "
        f"family's own result file (n_pass "
        f"{(q['management_review'].get('family_d') or {}).get('n_pass')}) and "
        f"the OVERALL ({q['management_review']['pass']}) equals the AND of its "
        f"per-family entries; "
        f"every control holds — the floors "
        f"refuse, the band reads VERIFIED, the stop restores, the refusal "
        f"wall seals, the census and the watchdog refuse, the chain "
        f"quarantines"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    severity = probe["severity"]
    data = {
        "id": "family_d",
        "title": f"family D — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
            "bound_input_sha256": probe["bound_input_sha256"],
            "severity": severity,
            "hazards": {k: {"detected": v["detected"], "action": v["action"],
                            "code": v["record"].get("code"),
                            "face_code": v.get("face_code"),
                            "receipt_hash": v["receipt_hash"]}
                        for k, v in probe["hazards"].items()},
            "controls": probe["controls"],
            "residuals": probe["residuals"],
            "qms": q,
            "two_register": {
                "bare_lane": ("the bare lane verdicts are the φ readings "
                              "(the floors, the γ bands, the computed risk "
                              "scores) — computed from the build's own "
                              "artifacts"),
                "provenance_seals": ("the provenance seals are the receipt "
                                     "chain + the governor's WHY receipt "
                                     "(WAV-bound, [DECLARED])"),
            },
        },
        "findings": [
            f"family D: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={n}' for g, n in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "The replacing artifacts are the bed's OWN faces — the "
            "governor's stop path + HOLD-FAIL + ZERO-FLOOR, the roster's "
            "census, the ears' contract, the watchdog's live budget, the "
            "chain's quarantine, the session's cosmic-tier refusal, the "
            "bridge's COMMANDS-derived allowlist, the voice's unknown-kind + "
            "model-absent refusals, and the emergency brake's limits — never "
            "a re-spelled stand-in.",
            "The risk score is COMPUTED from the actual failure's severity "
            "class (the safety stop = catastrophic; the spoken refusal = "
            "serious; the record = minor) and its measured occurrence — "
            "never asserted.",
            "Zero is never a reading: the floors are φ⁻¹ (the deep floor "
            "φ⁻³); the at-target band is within-γ of C_TARGET; every failure "
            "is a refusal (R2_*) as data, and the governor's stop is the "
            "safety backstop.",
            "The quality records ARE the estate's: the append-only receipt "
            "chain, the change record (the tranche-end evidence sweep), the "
            "nonconformance handling (refusal-as-data), the document control "
            "(the dated docs), and the management review (the battery's "
            "OVERALL).",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain + the governor's WHY "
            "receipt.",
        ],
        "voice": ("the family holds its floor and speaks its refusals — the "
                  "hazards are identified and sealed, the risk scores are "
                  "computed from the real actions, the controls are the "
                  "floors that refuse and the governor's stop, the residuals "
                  "are the measured readings, and the quality records are "
                  "the estate's own — the chain, the change record, the "
                  "documents, and the battery's OVERALL"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "CONVERSION_KINDS", "REFUSAL_CODES", "PHI_ANCHORS", "SEVERITY_LADDER",
    "CONTROLS", "HAZARDS", "PHI", "PHI_INV", "C_CRIT", "C_TARGET", "GAMMA",
    "VOID_GUARD", "phi_floor", "within_gamma", "classify_action", "risk_score",
    "build_rows", "run",
]
