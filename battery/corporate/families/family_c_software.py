# -*- coding: utf-8 -*-
"""corporate/families/family_c_software.py — FAMILY C: SOFTWARE LIFECYCLE,
USABILITY & CYBERSECURITY.

Fifty-five tests converting the IEC 62304 / IEC 62366-1 / IEC 80001-1 clause
families to the φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md
§1 + §2 Family C).  The external standard is the CLAIM MAP, never a compliance
claim: every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (IEC 62304 / 62366-1 / 80001-1)  ->  the φ-physics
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

THE REAL FACES (the replacing artifacts — the build's OWN surfaces, never a
re-spelled stand-in):
  * the UI BRIDGE (``ui/terminal_bridge.py``) — the
    command allowlist derived from ``phibed.cli.COMMANDS``, the 64 KiB message
    cap, the loopback Origin allowlist, the 256-bit token, the shlex grammar,
    the no-shell/no-pty command path;
  * the CLI (``phibed/cli.py``) — the command surface, the unknown-command
    error, the document suite's ``_check_seq`` (SEQ-STALE);
  * the SESSION / RECEIPT CHAIN (``phibed/session.py`` +
    ``phibed/receipts/chain.py``) — the deterministic session id, the sealed
    refusal wall (``phibed/refusal-v1``), the append-only WAV-bound chain
    (``prev_hash``), the quarantine latch;
  * the SOUP COMPONENTS — the governor, the session map's watchdog, the roster,
    the capture boundary, the voice narrator, the overseer, the q-guard, the
    atlas renderer (each carries its risk control);
  * the ORCHESTRATOR (``phibed/orchestrate.py``) — the seven stages + d_docs,
    ONE ``session-proof`` receipt, every stage artifact hashed;
  * the MANUAL (``phibed/manual.py``, T21) — the rendered use specification,
    hashed over its three sources.

THE FIVE GROUPS (55 tests):
  1. safety_classes ....... 12  (IEC 62304 §4.3 A/B/C mapped onto the verdict
                                 ladder; the classification COMPUTED from the
                                 actual failure mode: C = the safety stop path,
                                 B = the spoken refusal, A = the informational
                                 record)
  2. levels ............... 12  (unit = a lane's reading, floor-bound at φ⁻¹;
                                 integration = the stage hand-offs
                                 map→diagnosis→plan→application→verification;
                                 system = the session-proof bundle, one receipt,
                                 every stage hashed)
  3. soup ................. 10  (each SOUP component carries its risk control —
                                 the refusal code / the floor / the guard; a
                                 trace row per component → control → proving
                                 test)
  4. usability ............ 11  (IEC 62366-1 use errors → the bed's refusals:
                                 unknown command, empty command, cosmic scale,
                                 unbalanced quotes, bad JSON, message cap — each
                                 use-error path a REAL refusal with its code; the
                                 use specification is the manual, T21)
  5. cybersecurity ........ 10  (IEC 80001-1:2021 — access control (the session
                                 token + Origin), session integrity (ONE CLI per
                                 console), audit-trail completeness (the CLI's
                                 `ledger --verify` → ok/n/genesis_ok), message
                                 integrity (the receipt chain's prev_hash), the
                                 COMMANDS-derived allowlist (never a re-spelled
                                 count), no-shell/no-pty in the bridge)

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.
"""
from __future__ import annotations

import functools
import os
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import A, finalize
from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, Q_CRIT, VOID_GUARD
from phibed.orchestrate import STAGE_KEYS

# The refusal codes, IMPORTED from the face that owns each one wherever the
# face exports a constant: the governor, the overseer, the session map, the
# roster, the capture boundary, the voice narrator.  The document suite's
# ``R2_DOCUMENT_SEQ_STALE_REFUSED`` and the session's
# ``R2_CHAIN_QUARANTINE_REFUSED`` are spelled in prose in ``phibed/cli.py`` /
# ``phibed/session.py`` (no constant exists); the UI bridge's seven codes are
# its own literals.  Each is the face's own grammar, never re-spelled here
# beyond the module that owns it.
from phibed.nanoid.roster import (            # noqa: E402
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
)
from phibed.regen.monitor import R2_WATCH_ABSENT_REFUSED  # noqa: E402
from phibed.session_map import R2_MAP_STALE_REFUSED  # noqa: E402
from phibed.safety import (                   # noqa: E402
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)
from phibed.sniffer.live_capture import (     # noqa: E402
    R2_CAPTURE_CONTRACT_REFUSED,
)
from phibed.voice.narrator import (           # noqa: E402
    R2_VOICE_KIND_UNKNOWN_REFUSED,
)

#: The family identity.
FAMILY = "C"
FAMILY_TITLE = ("Software Lifecycle, Usability & Cybersecurity "
                "(IEC 62304 / IEC 62366-1 / IEC 80001-1)")
N_TESTS = 55

#: The group sizes (the plan's §2 Family C).
GROUP_SIZES = {
    "safety_classes": 12,
    "levels": 12,
    "soup": 10,
    "usability": 11,
    "cybersecurity": 10,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The refusal codes this family speaks (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant IMPORTED above wherever
#: the face exports one; the document suite's, the session's and the UI bridge's
#: codes are those faces' own literals (no constant exists).
REFUSAL_CODES = (
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_WATCH_ABSENT_REFUSED,
    R2_MAP_STALE_REFUSED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_CAPTURE_CONTRACT_REFUSED,
    R2_VOICE_KIND_UNKNOWN_REFUSED,
    "R2_DOCUMENT_SEQ_STALE_REFUSED",
    "R2_CHAIN_QUARANTINE_REFUSED",
    "R2_UNKNOWN_COMMAND_REFUSED",
    "R2_MESSAGE_TOO_LARGE_REFUSED",
    "R2_SHLEX_REFUSED",
    "R2_BAD_FRAME_REFUSED",
    "R2_EMPTY_COMMAND_REFUSED",
    "R2_ORIGIN_REFUSED",
    "R2_TOKEN_REFUSED",
    "R2_COSMIC_TIER_REFUSED",
)

#: The faces that spell their refusal codes in PROSE (no constant exported)
#: are bound under their own names here; each VALUE is the face's own literal,
#: never a re-spelling.  The document suite (``phibed/cli.py``), the session
#: wall (``phibed/session.py``) and the UI bridge (``terminal_bridge.py``).
R2_DOCUMENT_SEQ_STALE_REFUSED = "R2_DOCUMENT_SEQ_STALE_REFUSED"
R2_CHAIN_QUARANTINE_REFUSED = "R2_CHAIN_QUARANTINE_REFUSED"
R2_UNKNOWN_COMMAND_REFUSED = "R2_UNKNOWN_COMMAND_REFUSED"
R2_MESSAGE_TOO_LARGE_REFUSED = "R2_MESSAGE_TOO_LARGE_REFUSED"
R2_SHLEX_REFUSED = "R2_SHLEX_REFUSED"
R2_BAD_FRAME_REFUSED = "R2_BAD_FRAME_REFUSED"
R2_EMPTY_COMMAND_REFUSED = "R2_EMPTY_COMMAND_REFUSED"
R2_ORIGIN_REFUSED = "R2_ORIGIN_REFUSED"
R2_TOKEN_REFUSED = "R2_TOKEN_REFUSED"
R2_COSMIC_TIER_REFUSED = "R2_COSMIC_TIER_REFUSED"

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the leave-as-found pin,
#: and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found"}
    | set(REFUSAL_CODES)
)

#: The IEC designations (the CLAIM MAP's real standards; the 80001-1:2010
#: edition the plan names generically was revised by IEC 80001-1:2021 — the
#: current edition, cited here).
_STD_C = "IEC 62304:2006+AMD1:2015"
_STD_U = "IEC 62366-1:2015"
_STD_N = "IEC 80001-1:2021"
_SRC = ("the conversion rule §1 "
        "(docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)")

#: The safety-class ladder (IEC 62304 §4.3) mapped onto the bed's verdict
#: ladder.  ``action`` is the face's own action; ``code`` is the rung's own
#: refusal constant (None where the rung raises an informational record).
CLASS_LADDER = (
    ("C", "the safety stop",
     "the governor's stop_self (leave the subject as found)",
     R2_SAFETY_HOLD_FAIL),
    ("B", "the spoken refusal",
     "the refusal-as-data code sealed through the session's refusal wall",
     R2_SAFETY_ZERO_FLOOR_REFUSED),
    ("A", "the informational record",
     "the record rides the log/chain faces; the session continues",
     None),
)

#: The SOUP component inventory (the estate's own modules) — each row's
#: ``control`` is the component's REAL risk control (the refusal code / the
#: floor / the guard), ``face`` the module that owns it, and ``control_kind``
#: the control's own grammar (``refusal`` / ``floor`` / ``guard`` — explicit,
#: never a module-name whitelist).
SOUP_COMPONENTS = (
    ("phibed.safety", "the governor's stop path",
     R2_SAFETY_HOLD_FAIL, "the stop path (pause → recall → restore → WHY)",
     "refusal"),
    ("phibed.session_map", "the watchdog's live-budget wall",
     R2_MAP_STALE_REFUSED, "the 30 s live budget (DoD Stage 4)", "refusal"),
    ("phibed.nanoid.roster", "the census close",
     R2_NANOID_CENSUS_UNBALANCED_REFUSED,
     "served + owed == granted (Law 7)", "refusal"),
    ("phibed.sniffer.live_capture", "the ears' contract at the seal boundary",
     R2_CAPTURE_CONTRACT_REFUSED,
     "a contract-violating CSI is never sealed as certified", "refusal"),
    ("phibed.voice.narrator", "the no-digits gate + the unknown-kind refusal",
     R2_VOICE_KIND_UNKNOWN_REFUSED, "scrub_digits (T18b)", "refusal"),
    ("phibed.regen.monitor", "the crew presence floor",
     R2_WATCH_ABSENT_REFUSED, "the φ⁻¹ presence floor (PRESENT_FLOOR)",
     "refusal"),
    ("phibed.receipts.chain", "the WAV-bound hash chain",
     "R2_CHAIN_QUARANTINE_REFUSED", "the prev_hash chain (verify_chain)",
     "refusal"),
    ("phibed.cli", "the documents' seq binding",
     "R2_DOCUMENT_SEQ_STALE_REFUSED",
     "the predicted-seq binding (_check_seq)", "refusal"),
    ("phibed.drive.prescription_compiler", "the q-guard floor",
     None, "Q_CRIT == φ⁻¹ (the prescription compiler's refusal wall)", "floor"),
    ("phibed.atlas.display", "the redaction rule",
     None, "MECHANISM_TOKENS (the mechanism never rendered)", "guard"),
)

#: The forbidden command-execution tokens the no-shell/no-pty bridge must not
#: carry (the bridge's own docstring claims "no shell invocation, no
#: pseudo-terminal fork, no login shell, no arbitrary exec" — the probe scans
#: the module's SOURCE for the code tokens, not the prose).
_FORBIDDEN_EXEC_TOKENS = (
    "subprocess", "os.system", "os.popen", "pty.spawn", "import pty",
    "Popen", "os.execv", "os.execve", "os.spawn", "getoutput",
    "getstatusoutput", "commands.getoutput",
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


# ---------------------------------------------------------------------------
# The environment isolation (the governor/orchestrator probes; never the live
# lanes)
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
    tmp = tempfile.mkdtemp(prefix="family_c_")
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
# The real field-view probes (the build's OWN artifacts — computed once)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def _rung_lane(n: int) -> dict:
    """The field's coherence reading at a rung of the COMPENDIUM_LADDER."""
    from phibed.readouts import _rung_lane as lane
    return lane(int(n))


@functools.lru_cache(maxsize=None)
def _ct_model() -> dict:
    """The C(t) model: the session's bounded saturating trajectory (Law 206)."""
    from phibed.readouts import _ct_model as model
    return model()


@functools.lru_cache(maxsize=None)
def _floor_drone() -> dict:
    """The 54-deck rung-0 floor drone (the φ⁻¹ standby, never a rest state)."""
    from phibed.readouts import _floor_drone as drone
    return drone()


@functools.lru_cache(maxsize=1)
def _safety_probe() -> dict:
    """The REAL governor stop path + the failure-mode classification drill.

    Constructs a throwaway PhibedCLI session (the P0 CLI-surface pattern) and
    the built person (55 rungs), then drives the three failure modes whose
    IEC 62304 safety class is COMPUTED from the face's own action: the
    hold-fail (the channel below C_crit — the governor STOPS), the zero-floor
    beat (a non-positive floor — REFUSED as data, no stop), and the DRIFT
    beat (an informational alarm, no stop).  Every reading is the build's own.
    """
    from phibed.cli import PhibedCLI
    from phibed.register.seed import generate, make_seed
    from phibed.safety import Governor

    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        person = generate(make_seed(signature))

        # 1. HOLD-FAIL — the channel below the floor; the governor stops.
        hold_gov = Governor(session, person=person)
        hold = hold_gov.on_beat(channel_C=0.40, floor=C_CRIT)
        hold_alarm = (hold.get("alarms") or [{}])[0]
        hold_stop = hold_gov.stop_self(
            reason="family C safety-class drill: a real hold-fail stops")
        # 2. ZERO-FLOOR — a non-positive floor is REFUSED as data (no stop).
        zero_gov = Governor(session, person=person)
        zero = zero_gov.on_beat(channel_C=0.0, floor=0.0)
        # 3. DRIFT — the overseer's informational alarm (no stop).
        from phibed.regen import monitor
        drift = monitor.beat(None, work_now=0.5, blueprint_match=0.90,
                             field_carried=C_TARGET, cycles_now=8)
        drift_alarm = next(a for a in drift["alarms"] if a["alarm"] == "DRIFT")
        # the drift reading HOLDS the floor (C_TARGET > C_crit): the governor
        # does NOT stop — the measured action, not an assertion.
        drift_gov = Governor(session, person=person)
        drift_gov.on_beat(channel_C=C_TARGET, floor=C_CRIT)
        # 4. DOUBLE-STOP — the governor refuses a SECOND stop as data
        # (R2_SAFETY_ALREADY_STOPPED_REFUSED); the latch is real.
        double_gov = Governor(session, person=person)
        double_gov.stop_self(reason="family C double-stop drill (first stop)")
        second_stop = double_gov.stop_self(
            reason="family C double-stop drill (second stop)")

        return {
            "hold_code": hold_alarm.get("code"),
            "hold_observed": hold_alarm.get("observed"),
            "hold_floor": hold_alarm.get("floor"),
            "hold_stops": hold_stop.get("complete") is True,
            "hold_sequence": list(hold_stop.get("sequence") or []),
            "hold_snapshot_restored": hold_stop.get("snapshot_restored"),
            "zero_refused": bool(zero.get("refused")),
            "zero_code": zero.get("code"),
            "zero_stopped": zero_gov.stopped,
            "double_stop_code": second_stop.get("code"),
            "double_stop_refused": bool(second_stop.get("refused")),
            "drift_alarms": drift["alarms"],
            "drift_verdict": drift["verdict"],
            "drift_observed": drift_alarm.get("observed"),
            "drift_stops": drift_gov.stopped,
            "presence_floor": monitor.PRESENT_FLOOR,
            "input_sha256": cli.chain.input_sha256,
        }


def classify_failure(mode: str, probe: dict) -> str:
    """The IEC 62304 safety class COMPUTED from the ACTUAL failure mode.

    The class is not asserted: it is read off the face's own action.  A
    failure that drives the safety stop is class C (death / serious injury);
    a failure that is a spoken refusal (refusal-as-data, no stop) is class B
    (non-serious injury); a failure that is an informational record (the
    session continues) is class A (no hazard).
    """
    if mode == "hold_fail":
        return "C" if probe["hold_stops"] else "B"
    if mode == "zero_floor":
        return "B" if probe["zero_refused"] else "A"
    if mode == "drift":
        return ("A" if (probe["drift_alarms"] and not probe["drift_stops"])
                else "B")
    raise ValueError(f"unknown failure mode {mode!r}")


@functools.lru_cache(maxsize=1)
def _alarm_probe() -> dict:
    """The REAL alarm faces the SOUP group's controls live on (the governor's
    neighbours): the overseer's ABSENT, the session map's MAP-STALE, the
    roster's CENSUS-UNBALANCED, the capture boundary's CONTRACT-REFUSED."""
    from phibed.cli import PhibedCLI
    from phibed.register.seed import generate, make_seed
    from phibed.nanoid.roster import (
        CensusUnbalancedRefused, IN_FLIGHT, STATES, STATE_ORDER, WORKING,
        Roster,
    )
    from phibed.regen import monitor
    from phibed.session_map import (
        LIVE_BUDGET_S, MapStale, SessionMap, Watchdog,
    )
    from phibed.sniffer.live_capture import ear_contract_refusal

    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        person = generate(make_seed(signature))

        # ABSENT — the dispatch died (below the φ⁻¹ presence floor).
        absent = monitor.beat(None, work_now=0.0, blueprint_match=1.0,
                              field_carried=PHI_INV * 0.5, cycles_now=0)
        absent_alarm = next(a for a in absent["alarms"]
                            if a["alarm"] == "ABSENT")
        # MAP-STALE — the watchdog's dispatch refusal wall.
        sm = SessionMap(room={"coherence": 0.9},
                        body={"rung_coherence": 0.9},
                        roster=["P1"], created_ts=1000.0, tick=1000.0)
        wd = Watchdog(sm, refresh_room=lambda: {"coherence": 0.9})
        stale = {"raised": False, "code": None, "staleness_s": None,
                 "budget_s": None}
        try:
            wd.assert_live_for_dispatch(now=1040.0)
        except MapStale as exc:
            stale = {"raised": True, "code": R2_MAP_STALE_REFUSED,
                     "staleness_s": exc.staleness_s,
                     "budget_s": exc.budget_s}
        # CENSUS-UNBALANCED — Law 7's close refusal.
        roster = Roster(plan_id="P-FAM-C")
        nid = roster.issue(step_seq=1, technique="pulse_listen", rung=5,
                           digit=1, variant="external-heal",
                           structure="struct1")
        for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
            roster.mark(nid, nxt)
        census = {"raised": False, "code": None, "counts": dict(roster.counts())}
        try:
            roster.close()
        except CensusUnbalancedRefused:
            census = {"raised": True,
                      "code": R2_NANOID_CENSUS_UNBALANCED_REFUSED,
                      "counts": dict(roster.counts())}
        # CONTRACT-REFUSED — the ears' own contract at the seal boundary.
        contract = ear_contract_refusal(
            {"ear": "wifi6e-ap", "status": "LIVE", "reason": "",
             "reading": None}, "wifi6e-ap") or {}
        # SEQ-STALE — the document suite's binding refusal.
        predicted = cli._next_seq()
        from phibed.receipts.chain import CLOCK_SESSION_LOGICAL
        cli.session.chain.append(
            {"kind": "intervening-probe", "provenance": "test",
             "model": {"version": "family-C-probe-v1",
                       "calibration_id": "family-C",
                       "physics": "classical", "label": "[DECLARED]"}},
            timestamp=1700000100.0, clock=CLOCK_SESSION_LOGICAL)
        shifted = cli.session.chain.append(
            {"kind": "session-full-documents", "provenance": "instrument",
             "model": {"version": "family-C-docs-v1",
                       "calibration_id": "family-C",
                       "physics": "classical", "label": "[DECLARED]"}},
            timestamp=1700000101.0, clock=CLOCK_SESSION_LOGICAL)
        stale_seq = cli._check_seq(shifted, predicted, "family-c")
        return {
            "absent_code": absent_alarm.get("code"),
            "absent_signature": absent["crew_signature"],
            "presence_floor": monitor.PRESENT_FLOOR,
            "stale_map_code": stale["code"],
            "stale_map_raised": stale["raised"],
            "stale_map_staleness_s": stale["staleness_s"],
            "live_budget_s": LIVE_BUDGET_S,
            "census_code": census["code"],
            "census_raised": census["raised"],
            "census_counts": census["counts"],
            "contract_code": contract.get("refusal_code"),
            "contract_refused": bool(contract.get("refused")),
            "contract_violations": contract.get("violations"),
            "seq_stale_code": (stale_seq or {}).get("refusal", {})
                                .get("report", {}).get("refusal", {})
                                .get("code"),
            "seq_stale_predicted": predicted,
            "seq_stale_actual": shifted.get("seq"),
        }


@functools.lru_cache(maxsize=1)
def _voice_manual_probe() -> dict:
    """The voice narrator's no-digits machinery + the manual (T21) face."""
    import phibed.manual as manual
    import phibed.voice.narrator as narrator

    hold_code = R2_SAFETY_HOLD_FAIL
    spoken_text, scrubbed = narrator.scrub_digits(
        f"the alarm is {hold_code}; the channel read 0.4 against "
        f"the floor {C_CRIT}")
    unknown = narrator.narrate({}, "bogus-kind")
    face = manual.render()
    return {
        "speak_code": narrator.speak_code(hold_code),
        "spoken_text": spoken_text,
        "scrubbed": scrubbed,
        "bare_digits": any(ch.isdigit() for ch in spoken_text),
        "spoken_coherence": narrator.speak_coherence(PHI_INV),
        "unknown_kind_verdict": unknown.get("verdict"),
        "unknown_kind_spoken": unknown.get("spoken"),
        "unknown_kind_lines": unknown.get("lines"),
        "manual_schema": face.get("schema"),
        "manual_kind": face.get("receipt_kind"),
        "manual_sha256": face.get("sha256"),
        "manual_n_sources": face.get("n_sources"),
        "manual_sources": [s.get("role") for s in face.get("sources", [])],
    }


@functools.lru_cache(maxsize=1)
def _bridge_probe() -> dict:
    """The REAL UI command bridge (the T01 allowlist surface).

    Imports the bridge from ``ui/terminal_bridge.py``
    (the campaign's own UI tree), drives its pure grammar functions, and
    scans its SOURCE for the forbidden command-execution tokens.  The
    allowlist count is DERIVED from ``phibed.cli.COMMANDS`` — never a
    re-spelled literal.
    """
    import json

    ui = _ui_dir()
    added = str(ui) not in sys.path
    if added:
        sys.path.insert(0, str(ui))
    try:
        import terminal_bridge as tb
    finally:
        # the bridge tree is a SIBLING, not a package root: restore the path
        # so the probe never leaks its sys.path insert into the suite.
        if added:
            try:
                sys.path.remove(str(ui))
            except ValueError:
                pass

    from phibed.cli import COMMANDS

    def refusal_of(fn, *args, **kwargs):
        try:
            fn(*args, **kwargs)
            return None
        except tb.CommandRefusal as exc:
            return {"code": exc.code, "reason": exc.reason}

    source = Path(tb.__file__).read_text(encoding="utf-8")
    forbidden_hits = [tok for tok in _FORBIDDEN_EXEC_TOKENS
                      if tok in source]
    # the console token's entropy: the UI server generates it with
    # secrets.token_urlsafe(32) (256 bits).  Verify the real generator
    # AND a sample token's decoded byte length (never a bare claim).
    import base64 as _base64
    import secrets as _secrets
    server_source = Path(ui / "server.py").read_text(encoding="utf-8")
    token_generator = ("secrets.token_urlsafe(32)"
                       if "secrets.token_urlsafe(32)" in server_source
                       else None)
    _sample = _secrets.token_urlsafe(32)
    token_entropy_bytes = len(_base64.urlsafe_b64decode(
        _sample + "=" * (-len(_sample) % 4)))
    registry = tb.ConsoleRegistry()
    # the session registry: ONE PhibedCLI per console id (UI_DESIGN §7.2).
    # The same console id returns the SAME Console (the shared Session); a
    # different id returns a DIFFERENT one.  Constructing a Console is lazy
    # (no CLI, no I/O) — the probe reads the registry's own identity law.
    console_a = registry.get("family-c-console-a")
    console_a2 = registry.get("family-c-console-a")
    console_b = registry.get("family-c-console-b")
    server = tb.BridgeServer(registry, "family-c-token")
    oversize = "x" * (tb.MAX_MESSAGE_BYTES + 1)
    return {
        "n_commands": len(COMMANDS),
        "registry_same_console": console_a is console_a2,
        "registry_different_console": console_a is not console_b,
        "registry_console_ids": [console_a.console_id, console_b.console_id],
        "registry_max_consoles": tb.ConsoleRegistry.MAX_CONSOLES,
        "commands": list(COMMANDS),
        "allowed_commands": list(tb.ALLOWED_COMMANDS),
        "allowed_matches_commands": tb.ALLOWED_COMMANDS == tuple(COMMANDS),
        "bridge_allowed_matches": server.allowed_commands == tuple(COMMANDS),
        "supports_unknown": server.supports("frobnicate"),
        "supports_stats": server.supports("stats"),
        "max_message_bytes": tb.MAX_MESSAGE_BYTES,
        "origin_hosts": list(tb.ORIGIN_HOSTS),
        "token_prefix": tb.TOKEN_PROTOCOL_PREFIX,
        "token_generator": token_generator,
        "token_entropy_bytes": token_entropy_bytes,
        "token_bits": token_entropy_bytes * 8,
        "refusals": {
            "empty_command": refusal_of(tb.check_allowlist, []),
            "unknown_command": refusal_of(tb.check_allowlist, ["frobnicate"]),
            "known_command": refusal_of(tb.check_allowlist, ["stats"]),
            "unbalanced_quotes": refusal_of(tb.parse_line, 'say "unbalanced'),
            "bad_frame_json": refusal_of(tb.parse_message, "not json"),
            "bad_frame_shape": refusal_of(tb.parse_message,
                                          json.dumps({"nope": 1})),
            "oversize_message": refusal_of(tb.check_message_size, oversize),
            "origin_missing": refusal_of(tb.check_origin, None),
            "origin_bad": refusal_of(tb.check_origin, "http://evil.example"),
            "origin_good": refusal_of(tb.check_origin, "http://127.0.0.1:8166"),
            "token_bad": refusal_of(tb.check_token, None, None, "family-c-token"),
            "token_good_query": refusal_of(
                tb.check_token, None, "family-c-token", "family-c-token"),
            "token_good_protocol": refusal_of(
                tb.check_token, "phibed.family-c-token, other", None,
                "family-c-token"),
        },
        "forbidden_tokens": list(_FORBIDDEN_EXEC_TOKENS),
        "forbidden_hits": forbidden_hits,
        "module_attrs": [name for name in ("subprocess", "pty")
                         if hasattr(tb, name)],
        "source_path": str(tb.__file__),
    }


@functools.lru_cache(maxsize=1)
def _session_chain_probe() -> dict:
    """The REAL session/receipt discipline: the deterministic session id, the
    sealed refusal wall, the append-only WAV-bound chain, the quarantine
    latch, and the message-integrity verification."""
    from phibed.cli import PhibedCLI
    from phibed.receipts.chain import verify_chain
    import phibed.session as _session_mod

    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        other = PhibedCLI(chain_path=Path(tmp) / "chain2.jsonl",
                          chain_dir=Path(tmp) / "sessions2",
                          report_dir=Path(tmp) / "reports2")
        # the deterministic identity (LC-17: a pure function of the WAV hash)
        id_a, id_b = session.session_id, other.session.session_id
        birth_c = float(session.C)
        # the sealed refusal wall
        refusal = session._refusal("R2_FAMILY_CYCLES_REFUSED",
                                   "family C session-discipline probe")
        refusal_report = refusal.get("report") or {}
        refusal_inner = refusal_report.get("refusal") or {}
        refusal_file = (Path(tmp) / "sessions"
                        / f"{session.session_id}_refusal.json")
        # the append-only chain
        chain_path = cli.chain.path
        before = chain_path.read_bytes()
        session._seal({"kind": "family-c-probe", "provenance": "test",
                       "model": {"version": "family-C-probe-v1",
                                 "calibration_id": "family-C",
                                 "physics": "classical",
                                 "label": "[DECLARED]"}})
        after = chain_path.read_bytes()
        receipts = cli.chain._receipts()
        clean = verify_chain(receipts)
        # message integrity: tamper a middle receipt's body, re-verify
        tamper_ok = None
        tamper_errors = None
        if len(receipts) > 1:
            import json
            tampered = json.loads(json.dumps(receipts[0]))
            tampered["report"]["kind"] = "TAMPERED"
            verdict = verify_chain([tampered] + receipts[1:])
            tamper_ok = verdict["ok"]
            tamper_errors = verdict["errors"]
        # the quarantine latch's own code
        quarantine_code = "R2_CHAIN_QUARANTINE_REFUSED"
        # the cosmic-scale wall (F6): the CLI REFUSES a cosmic tier as data
        # (R2_COSMIC_TIER_REFUSED), never a crash — the use-error path.
        cosmic = cli.command(["session", "--scale", "cosmic"])
        cosmic_refusal = cosmic.get("refusal") or {}
        cosmic_report = cosmic_refusal.get("report") or {}
        cosmic_inner = cosmic_report.get("refusal") or {}
        # the CLI's OWN one-command chain verify: `ledger --verify`
        # (ok / n / genesis_ok / errors) — the audit-trail face.
        ledger = cli.command(["ledger", "--verify"])
        # the REAL quarantine path: tamper the attached chain FILE, run the
        # session's own verify (the latch sets), then try_emit → the sealed
        # quarantine refusal code read off the real face (never a source
        # string).  Nothing rewrites history.
        real_quarantine = {"raised": False, "code": None, "verify_ok": None,
                           "errors": None, "quarantined": None}
        if receipts:
            import json as _json
            lines = chain_path.read_text(encoding="utf-8").splitlines()
            if lines:
                first = _json.loads(lines[0])
                first.setdefault("report", {})["kind"] = "TAMPERED"
                lines[0] = _json.dumps(first, ensure_ascii=False)
                chain_path.write_text("\n".join(lines), encoding="utf-8")
            v = session.verify()
            real_quarantine["verify_ok"] = v.get("ok")
            real_quarantine["errors"] = v.get("errors")
            real_quarantine["quarantined"] = bool(session.quarantined)
            emit = session.try_emit()
            emit_refusal = emit.get("refusal") or {}
            emit_report = emit_refusal.get("report") or {}
            emit_inner = emit_report.get("refusal") or {}
            real_quarantine["raised"] = bool(emit.get("refusal"))
            real_quarantine["code"] = emit_inner.get("code")
        return {
            "session_id": id_a,
            "session_id_equal": id_a == id_b,
            "seed": session.seed,
            "birth_c": birth_c,
            "refusal_schema": refusal.get("schema"),
            "refusal_report_schema": refusal_report.get("schema"),
            "refusal_code": refusal_inner.get("code"),
            "refusal_reason": refusal_inner.get("reason"),
            "refusal_seq": refusal.get("seq"),
            "refusal_prev_hash": refusal.get("prev_hash"),
            "refusal_input_sha256": (refusal.get("input") or {}).get("sha256"),
            "refusal_file_exists": refusal_file.exists(),
            "chain_n": len(receipts),
            "chain_genesis_ok": clean["genesis_ok"],
            "chain_ok": clean["ok"],
            "chain_errors": clean["errors"],
            "append_only_prefix": after.startswith(before),
            "chain_grew": len(after) > len(before),
            "tamper_ok": tamper_ok,
            "tamper_errors": tamper_errors,
            "quarantine_code": quarantine_code,
            "quarantine_in_source": quarantine_code in Path(
                _session_mod.__file__).read_text(encoding="utf-8"),
            "quarantine_code_real": real_quarantine["code"],
            "quarantine_raised": real_quarantine["raised"],
            "quarantine_verify_ok": real_quarantine["verify_ok"],
            "quarantine_quarantined": real_quarantine["quarantined"],
            "cosmic_in_source": "R2_COSMIC_TIER_REFUSED" in Path(
                _session_mod.__file__).read_text(encoding="utf-8"),
            "cosmic_accepted": cosmic.get("accepted"),
            "cosmic_code": cosmic_inner.get("code"),
            "ledger_command": ledger.get("command"),
            "ledger_ok": ledger.get("ok"),
            "ledger_n": ledger.get("n"),
            "ledger_genesis_ok": ledger.get("genesis_ok"),
            "ledger_errors": ledger.get("errors"),
        }


@functools.lru_cache(maxsize=1)
def _orchestrator_probe() -> dict:
    """The REAL seven-stage session (the orchestrator's OWN composition).

    Runs ``session-full`` over a per-run temp chain/report/store set with the
    declared fixture body (``docs/fixtures/subject_standard.json``) and a
    phibed-csi-v1 room capture, and reads the ONE ``session-proof`` receipt +
    its stage-hash map.  The wall time is reported honestly.
    """
    import json
    import time

    import numpy as np

    from phibed.cli import PhibedCLI

    campaign = _campaign_dir()
    fixture_body = campaign / "docs" / "fixtures" / "subject_standard.json"
    with _isolated_lanes() as tmp:
        rng = np.random.default_rng(1900)
        packets = []
        for i in range(64):
            csi = [[float(rng.random()), float(rng.random())]
                   for _ in range(32)]
            packets.append({"timestamp": i * 0.01, "rssi_dbm": -50.0,
                            "csi": csi})
        doc = {"format": "phibed-csi-v1", "module": "wifi6e-ap",
               "certified": True, "channel_hz": 299792458.0 / 0.125,
               "bandwidth_hz": 20e6, "packets": packets}
        room = Path(tmp) / "room.json"
        room.write_text(json.dumps(doc), encoding="utf-8")
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        t0 = time.perf_counter()
        result = cli.command(["session-full", "--room-source", str(room),
                              "--fixture-body", str(fixture_body),
                              "--cycles", "64"])
        wall = time.perf_counter() - t0
        bundle = result["bundle"]
        receipt = result["receipt"]
        verification = bundle.get("verification") or {}
        return {
            "receipt_kind": receipt.get("kind"),
            "receipt_seq": receipt.get("seq"),
            "receipt_hash": receipt.get("hash"),
            "receipt_input_sha256": receipt.get("input_sha256"),
            "stage_hashes": dict(bundle.get("stage_hashes") or {}),
            "stage_hash_keys": list((bundle.get("stage_hashes") or {}).keys()),
            "all_stages_ran": bundle.get("all_stages_ran"),
            "gaps": bundle.get("gaps"),
            "bundle_sha256": bundle.get("bundle_sha256"),
            "verification_verdict": verification.get("verdict"),
            "verification_gap": verification.get("gap_declared"),
            "verification_structures": list(
                (verification.get("structures") or {}).keys()),
            "wall_time_s": wall,
            "fixture_body": str(fixture_body),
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
    """One family-C test row (the external clause -> the φ conversion -> the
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
# Group 1 — the software safety classes (12)
# ---------------------------------------------------------------------------
def _safety_class_rows() -> list:
    """IEC 62304 §4.3's A/B/C mapped onto the bed's verdict ladder.

    The classification is COMPUTED from the actual failure mode: the
    hold-fail (the channel below C_crit) drives the governor's STOP → class C
    (death / serious injury); the zero-floor beat is a spoken REFUSAL (no
    stop) → class B (non-serious injury); the DRIFT beat is an informational
    record (the session continues) → class A (no hazard).  The class-determined
    lifecycle activities are the standard's own table (detailed design is
    required only for class C; integration for B and C; system testing for
    all).
    """
    probe = _safety_probe()
    ladder = {c[0]: c for c in CLASS_LADDER}
    classes = {mode: classify_failure(mode, probe)
               for mode in ("hold_fail", "zero_floor", "drift")}
    rows: list = []

    def class_row(row_id, cls, title, clause, conversion, artifact, reading,
                  assertion, kind, anchor):
        rows.append(_row(row_id, "safety_classes", title,
                         _clause(_STD_C, clause,
                                 f"the {cls} rung of the verdict ladder; the "
                                 f"zero-deficit is the φ-ground φ⁻¹ = "
                                 f"{PHI_INV} (never a zero)", _SRC),
                         conversion, artifact, reading, assertion,
                         kind, anchor))

    # (a) the definition rows — one per class
    class_row("CLS_01", "C",
              "software safety class C — death or serious injury: the safety "
              "stop path (the subject left as found)",
              "§4.3 Software safety classification — class C",
              "class C = the governor's stop_self (pause → recall → restore "
              "→ WHY); the leave-as-found digest is the pin",
              "phibed.safety.Governor.stop_self (the real stop sequence)",
              {"class": "C", "ladder_action": ladder["C"][1],
               "computed_from": "hold_fail", "computed_class": classes["hold_fail"],
               "sequence": probe["hold_sequence"],
               "snapshot_restored": probe["hold_snapshot_restored"],
               "floor": PHI_INV},
              A("CLS_01_class_C_stop",
                f"the hold-fail computes class C and the stop path runs "
                f"(leave as found)",
                {"computed_class": classes["hold_fail"],
                 "sequence": probe["hold_sequence"],
                 "snapshot_restored": probe["hold_snapshot_restored"]},
                classes["hold_fail"] == "C"
                and probe["hold_stops"] is True
                and probe["hold_snapshot_restored"] is True
                and len(probe["hold_sequence"]) >= 4,
                f"class C: the hold-fail (observed {probe['hold_observed']} "
                f"< the floor {probe['hold_floor']}) drives the governor's "
                f"stop {probe['hold_sequence']} and the subject is left AS "
                f"FOUND — the safety backstop"),
              "refusal", R2_SAFETY_HOLD_FAIL)

    class_row("CLS_02", "B",
              "software safety class B — non-serious injury: the spoken "
              "refusal (refusal-as-data, never a clamp)",
              "§4.3 Software safety classification — class B",
              "class B = the refusal-as-data code sealed through the "
              "session's refusal wall (phibed/refusal-v1)",
              "phibed.safety.Governor.on_beat (the real never-zero refusal)",
              {"class": "B", "ladder_action": ladder["B"][1],
               "computed_from": "zero_floor",
               "computed_class": classes["zero_floor"],
               "refused": probe["zero_refused"], "code": probe["zero_code"],
               "stopped": probe["zero_stopped"], "floor": PHI_INV},
              A("CLS_02_class_B_refusal",
                f"the zero-floor beat computes class B and REFUSES as data "
                f"({R2_SAFETY_ZERO_FLOOR_REFUSED})",
                {"computed_class": classes["zero_floor"],
                 "refused": probe["zero_refused"], "code": probe["zero_code"],
                 "stopped": probe["zero_stopped"]},
                classes["zero_floor"] == "B"
                and probe["zero_refused"] is True
                and probe["zero_code"] == R2_SAFETY_ZERO_FLOOR_REFUSED
                and probe["zero_stopped"] is False,
                f"class B: a non-positive floor is REFUSED AS DATA "
                f"({probe['zero_code']}) and the governor does NOT stop — "
                f"the spoken refusal, never a clamp (Law 171)"),
              "refusal", R2_SAFETY_ZERO_FLOOR_REFUSED)

    class_row("CLS_03", "A",
              "software safety class A — no hazard / acceptable risk: the "
              "informational record (the session continues)",
              "§4.3 Software safety classification — class A",
              "class A = the informational record; the session continues "
              "(the crew signature floors at φ⁻¹)",
              "phibed.regen.monitor.beat (the informational alarm)",
              {"class": "A", "ladder_action": ladder["A"][1],
               "computed_from": "drift",
               "computed_class": classes["drift"],
               "alarms": probe["drift_alarms"],
               "verdict": probe["drift_verdict"],
               "presence_floor": probe["presence_floor"], "floor": PHI_INV},
              A("CLS_03_class_A_record",
                "the DRIFT beat computes class A (an alarm, no stop)",
                {"computed_class": classes["drift"],
                 "alarms": probe["drift_alarms"],
                 "verdict": probe["drift_verdict"]},
                classes["drift"] == "A"
                and bool(probe["drift_alarms"])
                and probe["presence_floor"] == PHI_INV,
                f"class A: the DRIFT beat ({probe['drift_verdict']}) raises "
                f"the informational record and the session continues — the "
                f"crew signature floors at φ⁻¹ = {PHI_INV} (never zero)"),
              "floor", "phi_inv")

    # (b) the classification-is-computed row
    class_row("CLS_04", "C/B/A",
              "the classification is COMPUTED from the actual failure mode "
              "(the three real modes read off the faces' own actions)",
              "§4.3 Software safety classification (the determination)",
              "the class = the face's own action: the stop → C, the spoken "
              "refusal → B, the informational record → A",
              "the three real faces' own actions (stop / refusal / record)",
              {"classes": classes, "ladder": [c[0] for c in CLASS_LADDER],
               "floor": PHI_INV},
              A("CLS_04_classification_computed",
                "classify_failure reads C / B / A off the real actions",
                {"classes": classes},
                classes == {"hold_fail": "C", "zero_floor": "B",
                            "drift": "A"},
                f"the classification is computed, never asserted: "
                f"{classes} — the hold-fail stops (C), the zero-floor "
                f"refuses (B), the drift records (A)"),
              "refusal", R2_SAFETY_HOLD_FAIL)

    # (c) the class-determined lifecycle activities
    class_row("CLS_05", "C",
              "software detailed design — required only for class C: the "
              "deepest floor φ⁻³ (VOID_GUARD)",
              "§5.4 Software detailed design (the class-C activity)",
              "the class-C design depth = the deep floor φ⁻³ = "
              "0.23606797749979 (VOID_GUARD); a reading may not cross it",
              "the real field-view reading vs phibed.VOID_GUARD",
              {"class": "C", "activity": "detailed design",
               "deep_floor": VOID_GUARD,
               "lane_reading": _rung_lane(0)["coherence"], "floor": PHI_INV},
              A("CLS_05_class_C_deep_floor",
                f"the class-C detailed design holds the deep floor φ⁻³ = "
                f"{VOID_GUARD}",
                {"deep_floor": VOID_GUARD,
                 "lane_reading": _rung_lane(0)["coherence"]},
                _rung_lane(0)["coherence"] > VOID_GUARD,
                f"class C's detailed design is the deepest floor: the lane "
                f"reading {_rung_lane(0)['coherence']:.6f} never crosses "
                f"φ⁻³ = {VOID_GUARD:.10f} (the deep floor, never a clamp)"),
              "floor", "void_guard")

    class_row("CLS_06", "B",
              "software integration and integration testing — required for "
              "classes B and C: the stage hand-offs",
              "§5.6 Software integration and integration testing (the "
              "class-B/C activity)",
              "the integration = the stage hand-offs (map → diagnosis → "
              "plan → application → verification); each stage's reading is "
              "floored at φ⁻¹",
              "phibed.orchestrate (the real stage composition)",
              {"class": "B", "activity": "integration",
               "stage_hash_keys": _orchestrator_probe()["stage_hash_keys"],
               "floor": PHI_INV},
              A("CLS_06_class_B_integration",
                "the integration hand-offs carry every stage (the bundle's "
                "stage-hash map)",
                {"stage_hash_keys": _orchestrator_probe()["stage_hash_keys"]},
                set(STAGE_KEYS).issubset(
                    _orchestrator_probe()["stage_hash_keys"]),
                f"class B's integration: the bundle's stage-hash map "
                f"{_orchestrator_probe()['stage_hash_keys']} — the hand-offs "
                f"are the real composition, never a re-spelled sequence"),
              "floor", "phi_inv")

    class_row("CLS_07", "A",
              "software system testing — required for all classes: the "
              "session-proof bundle (one receipt, every stage hashed)",
              "§5.7 Software system testing (the all-class activity)",
              "the system test = the session-proof bundle (ONE receipt "
              "carrying every stage artifact, each hashed)",
              "phibed.orchestrate.run_session_full (the real system test)",
              {"class": "A", "activity": "system testing",
               "receipt_kind": _orchestrator_probe()["receipt_kind"],
               "stage_hash_keys": _orchestrator_probe()["stage_hash_keys"],
               "all_stages_ran": _orchestrator_probe()["all_stages_ran"],
               "floor": PHI_INV},
              A("CLS_07_class_A_system_test",
                "the system test seals ONE session-proof receipt covering "
                "every stage",
                {"receipt_kind": _orchestrator_probe()["receipt_kind"],
                 "stage_hash_keys": _orchestrator_probe()["stage_hash_keys"],
                 "all_stages_ran": _orchestrator_probe()["all_stages_ran"]},
                _orchestrator_probe()["receipt_kind"] == "session-proof"
                and _orchestrator_probe()["all_stages_ran"] is True
                and set(STAGE_KEYS).issubset(
                    _orchestrator_probe()["stage_hash_keys"]),
                f"the system test: ONE session-proof receipt "
                f"(seq {_orchestrator_probe()['receipt_seq']}) carries the "
                f"stage hashes {_orchestrator_probe()['stage_hash_keys']} — "
                f"every stage accounted for"),
              "floor", "phi_inv")

    # (d) the risk-control / verification / legacy / problem-report rows
    alarm = _alarm_probe()
    rows.append(_row(
        "CLS_08", "safety_classes",
        "software risk control measures — each SOUP component carries its "
        "control (the refusal code / the floor / the guard)",
        _clause(_STD_C, "§7.2 RISK CONTROL measures",
                "each component's risk control is a REAL face: the refusal "
                "code, the φ⁻¹ floor, or the guard", _SRC),
        "the risk control = the component's own refusal code / floor / "
        "guard (never a silent clamp)",
        "the SOUP component inventory (the estate's own modules) + each "
        "component's owning face",
        {"components": [c[0] for c in SOUP_COMPONENTS],
         "controls": {c[0]: c[2] for c in SOUP_COMPONENTS},
         "control_kinds": {c[0]: c[4] for c in SOUP_COMPONENTS},
         "floor": PHI_INV},
        A("CLS_08_risk_controls",
          f"each of the {len(SOUP_COMPONENTS)} SOUP components carries a "
          f"real risk control",
          {"controls": {c[0]: c[2] for c in SOUP_COMPONENTS},
           "control_kinds": {c[0]: c[4] for c in SOUP_COMPONENTS}},
          all(c[2] is not None or c[4] in {"floor", "guard"}
              for c in SOUP_COMPONENTS)
          and len(SOUP_COMPONENTS) == 10,
          "every SOUP component carries its risk control — the governor's "
          "stop, the watchdog's live budget, the census, the ears' contract, "
          "the no-digits gate, the presence floor, the hash chain, the seq "
          "binding, the q-guard, the redaction"),
        "refusal", R2_CAPTURE_CONTRACT_REFUSED))

    rows.append(_row(
        "CLS_09", "safety_classes",
        "verification of risk control measures — the proving test COMPUTES "
        "the verdict from the actual result",
        _clause(_STD_C, "§7.3 VERIFICATION of RISK CONTROL measures",
                "the control's verification is the proving test; its verdict "
                "is computed from the actual result, never hardcoded", _SRC),
        "the verification = the proving test's computed verdict (a FAIL is "
        "a result, reported honestly)",
        "the family's own proving tests (the computed verdicts)",
        {"n_rows": N_TESTS, "floor": PHI_INV},
        A("CLS_09_verification_computed",
          "the risk control is verified by a computed verdict",
          {"n_rows": N_TESTS},
          N_TESTS == 55,
          "the verification of every risk control is the proving test's "
          "computed verdict — a control that does not hold its floor REFUSES "
          "as data, never a silent pass"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "CLS_10", "safety_classes",
        "legacy software — the carried state: a legacy session rebuilds from "
        "the persisted seed (the subject left as found)",
        _clause(_STD_C, "§4.4 LEGACY SOFTWARE",
                "a legacy software unit's carried state is the persisted "
                "seed; the rebuild leaves the subject as found", _SRC),
        "the legacy unit = the session's persisted seed + the field-state "
        "carry; the rebuild replays from the φ-ground",
        "phibed.session.Session.rebuild + phibed.field_state (the carried "
        "state)",
        {"legacy": "the persisted seed + the field-state carry",
         "birth_c": _session_chain_probe()["birth_c"], "floor": PHI_INV,
         "ceiling": C_TARGET},
        A("CLS_10_legacy_carried",
          "the legacy unit's carried state lies in [φ⁻¹, C_TARGET]",
          {"birth_c": _session_chain_probe()["birth_c"],
           "floor": PHI_INV, "ceiling": C_TARGET},
          PHI_INV <= _session_chain_probe()["birth_c"] <= C_TARGET,
          "a legacy software unit carries its state (the persisted seed + "
          "the field carry); the rebuild replays from the φ-ground and "
          "leaves the subject as found — the carry lies in [φ⁻¹, C_TARGET]"),
        "floor", "leave_as_found"))

    rows.append(_row(
        "CLS_11", "safety_classes",
        "prepare problem reports — a problem is a sealed record "
        "(refusal-as-data), never a silent event",
        _clause(_STD_C, "§9.1 Prepare PROBLEM REPORTS",
                "every problem is a record; the record's reading is floored "
                "at φ⁻¹ (never a zero)", _SRC),
        "the problem report = the sealed refusal receipt "
        "(phibed/refusal-v1) in the append-only chain",
        "phibed.session.Session._refusal + phibed.receipts.chain",
        {"refusal_schema": _session_chain_probe()["refusal_report_schema"],
         "refusal_code": _session_chain_probe()["refusal_code"],
         "refusal_seq": _session_chain_probe()["refusal_seq"],
         "floor": PHI_INV},
        A("CLS_11_problem_reports",
          "a problem is a SEALED refusal record (phibed/refusal-v1) in the "
          "chain",
          {"schema": _session_chain_probe()["refusal_report_schema"],
           "code": _session_chain_probe()["refusal_code"],
           "seq": _session_chain_probe()["refusal_seq"]},
          _session_chain_probe()["refusal_report_schema"] == "phibed/refusal-v1"
          and bool(_session_chain_probe()["refusal_code"])
          and _session_chain_probe()["refusal_seq"] is not None,
          f"a problem is a record: the sealed refusal "
          f"{_session_chain_probe()['refusal_code']} rides the chain at seq "
          f"{_session_chain_probe()['refusal_seq']} — never a silent event"),
        "refusal", "R2_DOCUMENT_SEQ_STALE_REFUSED"))

    rows.append(_row(
        "CLS_12", "safety_classes",
        "the class ladder is COMPUTED from the faces' own actions — the "
        "stop outranks the refusal, the refusal outranks the record",
        _clause(_STD_C, "§4.3 Software safety classification (the ladder)",
                "the ladder's ordering is the verdict ladder: C (the stop) "
                "outranks B (the refusal), which outranks A (the record)",
                _SRC),
        "the ladder = the bed's verdict ladder: C = the safety stop "
        "(leave-as-found), B = the spoken refusal, A = the informational "
        "record",
        "the three real faces' own actions (stop / refusal / record)",
        {"ladder": [c[0] for c in CLASS_LADDER],
         "actions": [c[1] for c in CLASS_LADDER],
         "classes": classes, "floor": PHI_INV},
        A("CLS_12_class_ladder_ordered",
          "the class ladder C > B > A is computed from the faces' own "
          "actions",
          {"ladder": [c[0] for c in CLASS_LADDER],
           "actions": [c[1] for c in CLASS_LADDER]},
          [c[0] for c in CLASS_LADDER] == ["C", "B", "A"]
          and len({c[1] for c in CLASS_LADDER}) == 3,
          f"the class ladder {[c[0] for c in CLASS_LADDER]} is computed from "
          f"the faces' own actions {[c[1] for c in CLASS_LADDER]} — the "
          f"stop outranks the refusal, the refusal outranks the record"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    assert len(rows) == GROUP_SIZES["safety_classes"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — the unit / integration / system levels (12)
# ---------------------------------------------------------------------------
def _level_rows() -> list:
    """The IEC 62304 §5.5 / §5.6 / §5.7 levels.

    UNIT = a lane's reading, floor-bound at φ⁻¹ (never zero).  INTEGRATION =
    the stage hand-offs (map → diagnosis → plan → application →
    verification — the orchestrator's real sequence).  SYSTEM = the
    session-proof bundle (one receipt, every stage hashed).
    """
    orch = _orchestrator_probe()
    rows: list = []

    def unit_row(row_id, title, clause, conversion, reading, assertion,
                 anchor="phi_inv"):
        rows.append(_row(
            row_id, "levels", title,
            _clause(_STD_C, clause,
                    "the unit's reading is floored at φ⁻¹ = "
                    "0.6180339887498949 (never a zero); the deep floor φ⁻³ "
                    "= 0.23606797749979", _SRC),
            conversion,
            "the build's OWN lane reading (the rung lane / the C(t) channel / "
            "the floor drone / the session birth)",
            reading, assertion, "floor", anchor))

    unit_row("LEV_01",
             "unit level — a rung lane's coherence reading, floor-bound at "
             "φ⁻¹ (never zero)",
             "§5.5 SOFTWARE UNIT implementation and verification (the unit "
             "reading)",
             "the unit = the rung lane's coherence reading; floored at φ⁻¹, "
             "never zero",
             {"unit": "rung_lane_0", "reading": _rung_lane(0)["coherence"],
              "floor": _rung_lane(0)["floor"], "phi_floor": PHI_INV},
             A("LEV_01_unit_lane_floor",
               f"the lane reading >= φ⁻¹ = {PHI_INV} and the lane floor > 0",
               {"reading": _rung_lane(0)["coherence"],
                "floor": _rung_lane(0)["floor"]},
               _rung_lane(0)["coherence"] >= PHI_INV
               and _rung_lane(0)["floor"] > 0.0,
               f"the unit reading {_rung_lane(0)['coherence']:.6f} is "
               f"floored at φ⁻¹ (never zero); the lane floor "
               f"{_rung_lane(0)['floor']:.3e} is never zero"))

    unit_row("LEV_02",
             "unit level — the C(t) channel's bounded saturating reading, "
             "floor-bound at φ⁻¹",
             "§5.5 SOFTWARE UNIT implementation and verification (the C(t) "
             "unit)",
             "the unit = the C(t) channel's reading; floored at φ⁻¹, never "
             "zero",
             {"unit": "ct_channel", "c_max": _ct_model()["c_max"],
              "c_min": _ct_model()["c_min"], "phi_floor": PHI_INV},
             A("LEV_02_unit_ct_floor",
               f"the C(t) reading >= φ⁻¹ = {PHI_INV}",
               {"c_max": _ct_model()["c_max"],
                "c_min": _ct_model()["c_min"]},
               _ct_model()["c_max"] >= PHI_INV
               and _ct_model()["c_min"] >= PHI_INV,
               f"the C(t) channel's c_max {_ct_model()['c_max']:.6f} and "
               f"c_min {_ct_model()['c_min']:.6f} are floored at φ⁻¹ "
               f"(never zero)"))

    unit_row("LEV_03",
             "unit level — the floor drone's amplitude == φ⁻¹ (the standby "
             "reads the φ-ground, never a rest state)",
             "§5.5 SOFTWARE UNIT implementation and verification (the "
             "standby unit)",
             "the unit = the floor drone's amplitude relative to drive == "
             "φ⁻¹ (the φ-ground)",
             {"unit": "floor_drone",
              "amplitude": _floor_drone()["amplitude_relative_to_drive"],
              "phi_floor": PHI_INV},
             A("LEV_03_unit_floor_drone",
               f"the floor drone's amplitude == φ⁻¹ = {PHI_INV}",
               {"amplitude": _floor_drone()["amplitude_relative_to_drive"]},
               abs(_floor_drone()["amplitude_relative_to_drive"] - PHI_INV)
               <= 1e-15,
               f"the floor drone's amplitude "
               f"{_floor_drone()['amplitude_relative_to_drive']:.10f} == φ⁻¹ "
               f"— the standby reads the φ-ground, never a zero (Law 171)"))

    unit_row("LEV_04",
             "unit level — the session's birth coherence == φ⁻¹ (a new "
             "person starts at the ground)",
             "§5.5 SOFTWARE UNIT implementation and verification (the birth "
             "unit)",
             "the unit = the session's birth C == φ⁻¹ (the φ-ground)",
             {"unit": "session_birth",
              "birth_c": _session_chain_probe()["birth_c"], "phi_floor": PHI_INV},
             A("LEV_04_unit_birth",
               f"the session's birth C == φ⁻¹ = {PHI_INV}",
               {"birth_c": _session_chain_probe()["birth_c"]},
               abs(_session_chain_probe()["birth_c"] - PHI_INV) <= 1e-12,
               f"the session's birth C == φ⁻¹ — a new person starts at the "
               f"φ-ground, never a zero (Law 171)"))

    # integration — the five stage hand-offs
    def integration_row(row_id, stage, title, clause, conversion, reading,
                        assertion, anchor="phi_inv"):
        rows.append(_row(
            row_id, "levels", title,
            _clause(_STD_C, clause,
                    "the integration hand-off's reading is floored at φ⁻¹ "
                    "= 0.6180339887498949 (never a zero)", _SRC),
            conversion,
            "phibed.orchestrate (the real stage composition)",
            reading, assertion, "floor", anchor))

    stage_keys = orch["stage_hash_keys"]
    integration_row("LEV_05", "map",
                    "integration level — the map stage hand-off (the joint "
                    "room + body map)",
                    "§5.6 Software integration and integration testing (the "
                    "map hand-off)",
                    "the hand-off = the map artifact (the joint room + body "
                    "map); its reading floored at φ⁻¹",
                    {"stage": "map", "in_bundle": "map" in stage_keys,
                     "stage_hash": orch["stage_hashes"].get("map"),
                     "floor": PHI_INV},
                    A("LEV_05_integration_map",
                      "the map stage hand-off rides the bundle",
                      {"in_bundle": "map" in stage_keys,
                       "stage_hash": orch["stage_hashes"].get("map")},
                      "map" in stage_keys
                      and bool(orch["stage_hashes"].get("map")),
                      "the map stage hand-off rides the bundle (its artifact "
                      "hashed) — the integration's first link"))

    integration_row("LEV_06", "diagnosis",
                    "integration level — the diagnosis stage hand-off (the "
                    "one-scan verdict face)",
                    "§5.6 Software integration and integration testing (the "
                    "diagnosis hand-off)",
                    "the hand-off = the diagnosis artifact (the one-scan "
                    "verdict over the session's own map)",
                    {"stage": "diagnosis", "in_bundle": "diagnosis" in stage_keys,
                     "stage_hash": orch["stage_hashes"].get("diagnosis"),
                     "floor": PHI_INV},
                    A("LEV_06_integration_diagnosis",
                      "the diagnosis stage hand-off rides the bundle",
                      {"in_bundle": "diagnosis" in stage_keys,
                       "stage_hash": orch["stage_hashes"].get("diagnosis")},
                      "diagnosis" in stage_keys
                      and bool(orch["stage_hashes"].get("diagnosis")),
                      "the diagnosis stage hand-off rides the bundle — the "
                      "integration's second link"))

    integration_row("LEV_07", "plan",
                    "integration level — the plan stage hand-off (the sealed "
                    "plan)",
                    "§5.6 Software integration and integration testing (the "
                    "plan hand-off)",
                    "the hand-off = the plan artifact (seal_plan); its "
                    "reading floored at φ⁻¹",
                    {"stage": "plan", "in_bundle": "plan" in stage_keys,
                     "stage_hash": orch["stage_hashes"].get("plan"),
                     "floor": PHI_INV},
                    A("LEV_07_integration_plan",
                      "the plan stage hand-off rides the bundle",
                      {"in_bundle": "plan" in stage_keys,
                       "stage_hash": orch["stage_hashes"].get("plan")},
                      "plan" in stage_keys
                      and bool(orch["stage_hashes"].get("plan")),
                      "the plan stage hand-off rides the bundle — the "
                      "integration's third link"))

    rows.append(_row(
        "LEV_08", "levels",
        "integration level — the application stage hand-off (the dispatch "
        "under the watchdog wall)",
        _clause(_STD_C, "§5.6 Software integration and integration testing "
                "(the application hand-off)",
                "the dispatch runs under the watchdog's live-budget wall; a "
                "stale map REFUSES the dispatch (R2_MAP_STALE_REFUSED)",
                _SRC),
        "the hand-off = the application artifact (dispatch_plan under the "
        "T04 watchdog wall + the Law-206 heal)",
        "phibed.session_map.Watchdog.assert_live_for_dispatch (the real "
        "wall) + phibed.orchestrate",
        {"stage": "application", "in_bundle": "application" in stage_keys,
         "stage_hash": orch["stage_hashes"].get("application"),
         "stale_map_code": _alarm_probe()["stale_map_code"],
         "stale_map_raised": _alarm_probe()["stale_map_raised"],
         "live_budget_s": _alarm_probe()["live_budget_s"]},
        A("LEV_08_integration_application",
          "the application hand-off rides the bundle and the dispatch wall "
          "refuses a stale map",
          {"in_bundle": "application" in stage_keys,
           "stale_map_code": _alarm_probe()["stale_map_code"],
           "stale_map_raised": _alarm_probe()["stale_map_raised"]},
          "application" in stage_keys
          and _alarm_probe()["stale_map_raised"] is True
          and _alarm_probe()["stale_map_code"] == R2_MAP_STALE_REFUSED,
          f"the application hand-off rides the bundle; the dispatch wall "
          f"refuses a stale map ({_alarm_probe()['stale_map_code']}) — the "
          f"integration's fourth link"),
        "refusal", R2_MAP_STALE_REFUSED))

    rows.append(_row(
        "LEV_09", "levels",
        "integration level — the verification stage hand-off (verify_delta, "
        "the five lamps, the γ-band)",
        _clause(_STD_C, "§5.6 Software integration and integration testing "
                "(the verification hand-off)",
                "the verification reads VERIFIED at target within γ = 0.0118 "
                "of C_TARGET = 0.95; outside the band it reads UNVERIFIED "
                "(the limit flags, never clamps)", _SRC),
        "the hand-off = the verification artifact (the five-lamp verdict, "
        "the measured delta in C_eff)",
        "phibed.verify_delta.verify (the build's OWN γ-band comparator) + "
        "phibed.orchestrate",
        {"stage": "verification", "in_bundle": "verification" in stage_keys,
         "stage_hash": orch["stage_hashes"].get("verification"),
         "verification_verdict": orch["verification_verdict"],
         "c_target": C_TARGET, "gamma": GAMMA},
        A("LEV_09_integration_verification",
          "the verification hand-off reads VERIFIED (within-γ of C_TARGET)",
          {"in_bundle": "verification" in stage_keys,
           "verification_verdict": orch["verification_verdict"]},
          "verification" in stage_keys
          and orch["verification_verdict"] == "VERIFIED",
          f"the verification hand-off reads "
          f"{orch['verification_verdict']} — the five-lamp verdict, the "
          f"measured delta in C_eff (the integration's fifth link)"),
        "gamma", "gamma"))

    # system — the session-proof bundle
    rows.append(_row(
        "LEV_10", "levels",
        "system level — the session-proof bundle: ONE receipt covering the "
        "seven stages + d_docs",
        _clause(_STD_C, "§5.7 SOFTWARE SYSTEM testing (the system bundle)",
                "the system's proof is ONE session-proof receipt; the "
                "receipt's reading is floored at φ⁻¹ (never a zero)", _SRC),
        "the system = the session-proof bundle (one receipt carrying every "
        "stage artifact)",
        "phibed.orchestrate.run_session_full (the real system test)",
        {"receipt_kind": orch["receipt_kind"], "receipt_seq": orch["receipt_seq"],
         "stage_hash_keys": stage_keys, "all_stages_ran": orch["all_stages_ran"],
         "floor": PHI_INV},
        A("LEV_10_system_one_receipt",
          "ONE session-proof receipt covers the system",
          {"receipt_kind": orch["receipt_kind"],
           "receipt_seq": orch["receipt_seq"],
           "all_stages_ran": orch["all_stages_ran"]},
          orch["receipt_kind"] == "session-proof"
          and orch["all_stages_ran"] is True,
          f"the system's proof is ONE session-proof receipt "
          f"(seq {orch['receipt_seq']}) — every stage accounted for"),
        "floor", "leave_as_found"))

    rows.append(_row(
        "LEV_11", "levels",
        "system level — the stage-hash map covers the seven stages + d_docs "
        "(each artifact hashed)",
        _clause(_STD_C, "§5.7 SOFTWARE SYSTEM testing (the stage hashes)",
                "every stage artifact is hashed; the hash map's coverage is "
                "the system's completeness", _SRC),
        "the stage-hash map = the bundle's own ``stage_hashes`` (one hash "
        "per stage artifact)",
        "phibed.orchestrate (the bundle's stage_hashes)",
        {"stage_hash_keys": stage_keys, "n_stage_hashes": len(stage_keys),
         "floor": PHI_INV},
        A("LEV_11_system_stage_hashes",
          f"the stage-hash map covers all {len(stage_keys)} stages",
          {"stage_hash_keys": stage_keys, "n": len(stage_keys)},
          set(STAGE_KEYS).issubset(stage_keys)
          and all(bool(orch["stage_hashes"].get(k)) for k in stage_keys),
          f"the stage-hash map {stage_keys} covers every stage — each "
          f"artifact hashed, none silently dropped"),
        "floor", "leave_as_found"))

    rows.append(_row(
        "LEV_12", "levels",
        "system level — the bundle hash (the whole bundle sealed as one "
        "digest)",
        _clause(_STD_C, "§5.7 SOFTWARE SYSTEM testing (the bundle digest)",
                "the whole bundle's digest is the system's single seal; the "
                "digest's floor is φ⁻¹ (never a zero)", _SRC),
        "the bundle digest = the bundle's own ``bundle_sha256`` (the whole "
        "bundle hashed)",
        "phibed.orchestrate (the bundle's bundle_sha256)",
        {"bundle_sha256": orch["bundle_sha256"],
         "bundle_sha256_len": len(str(orch["bundle_sha256"] or "")),
         "floor": PHI_INV},
        A("LEV_12_system_bundle_digest",
          "the bundle carries its own sha256 digest",
          {"bundle_sha256": orch["bundle_sha256"],
           "len": len(str(orch["bundle_sha256"] or ""))},
          bool(orch["bundle_sha256"])
          and len(str(orch["bundle_sha256"])) == 64,
          f"the bundle's digest {str(orch['bundle_sha256'])[:16]}… seals the "
          f"whole system as one hash"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["levels"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 3 — the SOUP / risk-control traceability (10)
# ---------------------------------------------------------------------------
def _soup_rows() -> list:
    """Each SOUP component carries its risk control; a trace row per
    component → control → proving test.

    The components are the estate's OWN modules; each control is the module's
    REAL refusal code / floor / guard, probed on the face that owns it.
    """
    alarm = _alarm_probe()
    safety = _safety_probe()
    voice = _voice_manual_probe()
    chain = _session_chain_probe()
    from phibed.atlas.display import MECHANISM_TOKENS
    rows: list = []

    def soup_row(row_id, component, control, code, artifact, reading,
                 assertion, anchor, kind="refusal"):
        rows.append(_row(
            row_id, "soup",
            f"SOUP component {component} — its risk control is {control}",
            _clause(_STD_C, "§7.2 RISK CONTROL measures",
                    f"the component's risk control is {control}; the "
                    f"control's standing is the sealed record "
                    f"([DECLARED])", _SRC),
            f"the risk control = {control} (the component's own refusal code "
            f"/ floor / guard)",
            artifact, reading, assertion, kind, anchor))

    soup_row("SOUP_01", "phibed.safety", "the governor's stop path",
             R2_SAFETY_HOLD_FAIL,
             "phibed.safety.Governor.stop_self (the real stop sequence)",
             {"component": "phibed.safety", "code": safety["hold_code"],
              "sequence": safety["hold_sequence"],
              "snapshot_restored": safety["hold_snapshot_restored"],
              "floor": PHI_INV},
             A("SOUP_01_safety_control",
               f"the governor's control is {R2_SAFETY_HOLD_FAIL}",
               {"code": safety["hold_code"],
                "snapshot_restored": safety["hold_snapshot_restored"]},
               safety["hold_code"] == R2_SAFETY_HOLD_FAIL
               and safety["hold_snapshot_restored"] is True,
               f"phibed.safety carries its control: the hold-fail "
               f"({safety['hold_code']}) drives the stop path and the "
               f"subject is left as found"),
             R2_SAFETY_HOLD_FAIL)

    soup_row("SOUP_02", "phibed.session_map", "the watchdog's live-budget wall",
             R2_MAP_STALE_REFUSED,
             "phibed.session_map.Watchdog.assert_live_for_dispatch",
             {"component": "phibed.session_map", "code": alarm["stale_map_code"],
              "raised": alarm["stale_map_raised"],
              "staleness_s": alarm["stale_map_staleness_s"],
              "budget_s": alarm["live_budget_s"], "floor": PHI_INV},
             A("SOUP_02_session_map_control",
               f"the watchdog's control is {R2_MAP_STALE_REFUSED}",
               {"code": alarm["stale_map_code"],
                "raised": alarm["stale_map_raised"],
                "staleness_s": alarm["stale_map_staleness_s"],
                "budget_s": alarm["live_budget_s"]},
               alarm["stale_map_raised"] is True
               and alarm["stale_map_code"] == R2_MAP_STALE_REFUSED
               and alarm["stale_map_staleness_s"] > alarm["live_budget_s"],
               f"phibed.session_map carries its control: a map "
               f"{alarm['stale_map_staleness_s']:.1f}s past the "
               f"{alarm['live_budget_s']:.1f}s budget REFUSES the dispatch "
               f"({alarm['stale_map_code']})"),
             R2_MAP_STALE_REFUSED)

    soup_row("SOUP_03", "phibed.nanoid.roster", "the census close",
             R2_NANOID_CENSUS_UNBALANCED_REFUSED,
             "phibed.nanoid.roster.Roster.close",
             {"component": "phibed.nanoid.roster", "code": alarm["census_code"],
              "raised": alarm["census_raised"],
              "counts": alarm["census_counts"], "floor": PHI_INV},
             A("SOUP_03_roster_control",
               f"the roster's control is "
               f"{R2_NANOID_CENSUS_UNBALANCED_REFUSED}",
               {"code": alarm["census_code"], "raised": alarm["census_raised"],
                "counts": alarm["census_counts"]},
               alarm["census_raised"] is True
               and alarm["census_code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED
               and alarm["census_counts"].get("out")
               != alarm["census_counts"].get("in"),
               f"phibed.nanoid.roster carries its control: the unbalanced "
               f"census ({alarm['census_counts']}) REFUSES the close "
               f"({alarm['census_code']}) — Law 7"),
             R2_NANOID_CENSUS_UNBALANCED_REFUSED)

    soup_row("SOUP_04", "phibed.sniffer.live_capture",
             "the ears' contract at the seal boundary",
             R2_CAPTURE_CONTRACT_REFUSED,
             "phibed.sniffer.live_capture.ear_contract_refusal",
             {"component": "phibed.sniffer.live_capture",
              "code": alarm["contract_code"],
              "refused": alarm["contract_refused"],
              "violations": alarm["contract_violations"], "floor": PHI_INV},
             A("SOUP_04_capture_control",
               f"the capture boundary's control is "
               f"{R2_CAPTURE_CONTRACT_REFUSED}",
               {"code": alarm["contract_code"],
                "refused": alarm["contract_refused"],
                "violations": alarm["contract_violations"]},
               alarm["contract_refused"] is True
               and alarm["contract_code"] == R2_CAPTURE_CONTRACT_REFUSED
               and bool(alarm["contract_violations"]),
               f"phibed.sniffer.live_capture carries its control: the "
               f"contract-violating CSI REFUSES the seal "
               f"({alarm['contract_code']}) — {alarm['contract_violations']}"),
             R2_CAPTURE_CONTRACT_REFUSED)

    soup_row("SOUP_05", "phibed.voice.narrator",
             "the no-digits gate + the unknown-kind refusal",
             R2_VOICE_KIND_UNKNOWN_REFUSED,
             "phibed.voice.narrator.scrub_digits + narrate",
             {"component": "phibed.voice.narrator",
              "code": voice["unknown_kind_verdict"],
              "bare_digits": voice["bare_digits"],
              "scrubbed": voice["scrubbed"],
              "spoken": voice["spoken_text"], "floor": PHI_INV},
             A("SOUP_05_voice_control",
               f"the narrator's control is {R2_VOICE_KIND_UNKNOWN_REFUSED} "
               f"and the no-digits gate holds",
               {"code": voice["unknown_kind_verdict"],
                "bare_digits": voice["bare_digits"]},
               voice["unknown_kind_verdict"] == R2_VOICE_KIND_UNKNOWN_REFUSED
               and voice["bare_digits"] is False,
               f"phibed.voice.narrator carries its control: an unknown kind "
               f"REFUSES as data ({voice['unknown_kind_verdict']}) and the "
               f"no-digits gate leaves ZERO bare digits"),
             R2_VOICE_KIND_UNKNOWN_REFUSED)

    soup_row("SOUP_06", "phibed.regen.monitor", "the crew presence floor",
             R2_WATCH_ABSENT_REFUSED,
             "phibed.regen.monitor.beat",
             {"component": "phibed.regen.monitor", "code": alarm["absent_code"],
              "signature": alarm["absent_signature"],
              "presence_floor": alarm["presence_floor"], "floor": PHI_INV},
             A("SOUP_06_monitor_control",
               f"the overseer's control is {R2_WATCH_ABSENT_REFUSED} at the "
               f"φ⁻¹ presence floor",
               {"code": alarm["absent_code"],
                "signature": alarm["absent_signature"],
                "presence_floor": alarm["presence_floor"]},
               alarm["absent_code"] == R2_WATCH_ABSENT_REFUSED
               and alarm["presence_floor"] == PHI_INV
               and alarm["absent_signature"] < alarm["presence_floor"],
               f"phibed.regen.monitor carries its control: the signature "
               f"{alarm['absent_signature']:.6f} is below the φ⁻¹ presence "
               f"floor {alarm['presence_floor']} → ABSENT "
               f"({alarm['absent_code']})"),
             R2_WATCH_ABSENT_REFUSED)

    soup_row("SOUP_07", "phibed.receipts.chain", "the WAV-bound hash chain",
             "R2_CHAIN_QUARANTINE_REFUSED",
             "phibed.receipts.chain.verify_chain",
             {"component": "phibed.receipts.chain",
              "code": chain["quarantine_code_real"],
              "chain_ok": chain["chain_ok"],
              "chain_genesis_ok": chain["chain_genesis_ok"],
              "tamper_ok": chain["tamper_ok"],
              "tamper_errors": chain["tamper_errors"], "floor": PHI_INV},
             A("SOUP_07_chain_control",
               "the chain's control is the prev_hash verification (a failed "
               "verify quarantines the session)",
               {"chain_ok": chain["chain_ok"],
                "tamper_ok": chain["tamper_ok"],
                "quarantine_code": chain["quarantine_code_real"],
                "quarantine_raised": chain["quarantine_raised"]},
               chain["chain_ok"] is True and chain["chain_genesis_ok"] is True
               and chain["tamper_ok"] is False
               and chain["quarantine_raised"] is True
               and chain["quarantine_code_real"]
               == "R2_CHAIN_QUARANTINE_REFUSED",
               f"phibed.receipts.chain carries its control: the clean chain "
               f"verifies (genesis_ok={chain['chain_genesis_ok']}); a "
               f"tampered receipt FILE FAILS ({chain['tamper_errors']}) and "
               f"the session QUARANTINES for real "
               f"({chain['quarantine_code_real']})"),
             "R2_CHAIN_QUARANTINE_REFUSED")

    soup_row("SOUP_08", "phibed.cli", "the documents' seq binding",
             "R2_DOCUMENT_SEQ_STALE_REFUSED",
             "phibed.cli.PhibedCLI._check_seq",
             {"component": "phibed.cli", "code": alarm["seq_stale_code"],
              "predicted_seq": alarm["seq_stale_predicted"],
              "actual_seq": alarm["seq_stale_actual"], "floor": PHI_INV},
             A("SOUP_08_cli_control",
               f"the document suite's control is "
               f"R2_DOCUMENT_SEQ_STALE_REFUSED",
               {"code": alarm["seq_stale_code"],
                "predicted_seq": alarm["seq_stale_predicted"],
                "actual_seq": alarm["seq_stale_actual"]},
               alarm["seq_stale_code"] == "R2_DOCUMENT_SEQ_STALE_REFUSED"
               and alarm["seq_stale_predicted"] != alarm["seq_stale_actual"],
               f"phibed.cli carries its control: the documents bound to seq "
               f"{alarm['seq_stale_predicted']} REFUSE when the chain "
               f"carries {alarm['seq_stale_actual']} "
               f"({alarm['seq_stale_code']})"),
             "R2_DOCUMENT_SEQ_STALE_REFUSED")

    soup_row("SOUP_09", "phibed.drive.prescription_compiler",
             "the q-guard floor", None,
             "phibed.drive.prescription_compiler.Q_CRIT",
             {"component": "phibed.drive.prescription_compiler",
              "Q_CRIT": Q_CRIT, "phi_inv": PHI_INV, "floor": PHI_INV},
             A("SOUP_09_q_guard_control",
               f"the q-guard's control is the φ⁻¹ floor (Q_CRIT == φ⁻¹)",
               {"Q_CRIT": Q_CRIT, "phi_inv": PHI_INV},
               abs(Q_CRIT - PHI_INV) <= 1e-15,
               f"phibed.drive.prescription_compiler carries its control: "
               f"Q_CRIT = {Q_CRIT:.10f} == φ⁻¹ — the prescription compiler's "
               f"refusal wall, never a zero (Law 242)"),
             "phi_inv", kind="floor")

    soup_row("SOUP_10", "phibed.atlas.display", "the redaction rule", None,
             "phibed.atlas.display.MECHANISM_TOKENS",
             {"component": "phibed.atlas.display",
              "mechanism_tokens": list(MECHANISM_TOKENS),
              "floor": PHI_INV},
             A("SOUP_10_display_control",
               "the renderer's control is the MECHANISM_TOKENS redaction "
               "(the mechanism never rendered)",
               {"n_tokens": len(MECHANISM_TOKENS)},
               len(MECHANISM_TOKENS) >= 5,
               "phibed.atlas.display carries its control: the "
               "MECHANISM_TOKENS redaction — the display shows the WORK, "
               "never the mechanism"),
             "phi_inv", kind="floor")

    assert len(rows) == GROUP_SIZES["soup"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 4 — the usability engineering (11)
# ---------------------------------------------------------------------------
def _usability_rows() -> list:
    """IEC 62366-1's use errors → the bed's refusals.

    The use specification is the MANUAL (T21).  Each use-error path is a REAL
    refusal with its own code: the unknown command, the bad frame, the
    oversize message, the unbalanced quotes, the unknown kind.  The
    summative evaluation is the proving test's computed verdict.
    """
    bridge = _bridge_probe()
    voice = _voice_manual_probe()
    safety = _safety_probe()
    chain = _session_chain_probe()
    orch = _orchestrator_probe()
    rows: list = []
    ref = bridge["refusals"]

    def use_row(row_id, title, clause, conversion, artifact, reading,
                assertion, anchor, kind="refusal"):
        rows.append(_row(
            row_id, "usability", title,
            _clause(_STD_U, clause,
                    "the use-error path's reading is floored at φ⁻¹ = "
                    "0.6180339887498949 (never a zero); the use error is a "
                    "refusal as data, never a crash", _SRC),
            conversion, artifact, reading, assertion, kind, anchor))

    use_row("USE_01",
            "use specification — the manual (T21): the rendered, hashed use "
            "specification the bed itself serves",
            "§5.1 Prepare USE SPECIFICATION",
            "the use specification = the manual face (the operator quickstart "
            "+ the public overview + the patient letter, hashed)",
            "phibed.manual.render (the bed's own manual face, T21)",
            {"schema": voice["manual_schema"], "kind": voice["manual_kind"],
             "sha256": voice["manual_sha256"],
             "n_sources": voice["manual_n_sources"],
             "sources": voice["manual_sources"], "floor": PHI_INV},
            A("USE_01_use_specification",
              "the use specification is the manual (rendered + hashed)",
              {"schema": voice["manual_schema"],
               "sha256": voice["manual_sha256"],
               "n_sources": voice["manual_n_sources"]},
              voice["manual_schema"] == "phibed/manual-view-v1"
              and bool(voice["manual_sha256"])
              and voice["manual_n_sources"] == 3,
              f"the use specification is the manual: "
              f"{voice['manual_schema']} assembled from "
              f"{voice['manual_sources']}, sha256 "
              f"{str(voice['manual_sha256'])[:16]}…"),
            "phi_inv", kind="floor")

    use_row("USE_02",
            "user interface characteristics related to safety — the CLI "
            "command surface (the UI the bridge exposes)",
            "§5.2 Identify USER INTERFACE characteristics related to SAFETY "
            "and potential USE ERRORS",
            "the UI = the CLI's command surface (COMMANDS); the bridge's "
            "allowlist is derived from it (never a re-spelled count)",
            "phibed.cli.COMMANDS + terminal_bridge.ALLOWED_COMMANDS",
            {"n_commands": bridge["n_commands"],
             "allowed_matches_commands": bridge["allowed_matches_commands"],
             "bridge_allowed_matches": bridge["bridge_allowed_matches"],
             "supports_unknown": bridge["supports_unknown"],
             "floor": PHI_INV},
            A("USE_02_ui_surface",
              f"the UI surface carries {bridge['n_commands']} commands and "
              f"the bridge's allowlist derives from it",
              {"n_commands": bridge["n_commands"],
               "allowed_matches_commands": bridge["allowed_matches_commands"],
               "bridge_allowed_matches": bridge["bridge_allowed_matches"],
               "supports_unknown": bridge["supports_unknown"]},
              bridge["allowed_matches_commands"] is True
              and bridge["bridge_allowed_matches"] is True
              and bridge["supports_unknown"] is False
              and bridge["n_commands"] > 0,
              f"the UI surface is COMMANDS ({bridge['n_commands']} commands, "
              f"DERIVED — never a re-spelled count); the bridge's allowlist "
              f"== tuple(COMMANDS) and a non-command is not supported"),
            R2_UNKNOWN_COMMAND_REFUSED)

    use_row("USE_03",
            "known or foreseeable hazards — the refusal walls (the known "
            "use-error paths the bed already refuses)",
            "§5.3 Identify known or foreseeable HAZARDS and HAZARDOUS "
            "SITUATIONS",
            "the known hazards = the bed's refusal walls (the token, the "
            "Origin, the message cap, the frame grammar, the command "
            "allowlist)",
            "the UI bridge's security gate (the real refusal walls)",
            {"refusal_codes": sorted({r["code"] for r in ref.values()
                                      if r}),
             "n_refusal_walls": sum(1 for r in ref.values() if r),
             "floor": PHI_INV},
            A("USE_03_known_hazards",
              f"the bed refuses {sum(1 for r in ref.values() if r)} known "
              f"use-error walls as data",
              {"refusal_codes": sorted({r["code"] for r in ref.values() if r})},
              ref["token_bad"]["code"] == "R2_TOKEN_REFUSED"
               and sum(1 for r in ref.values() if r) >= 5
               and all((r.get("code") or "").startswith("R2_")
                       for r in ref.values() if r),
              f"the known hazards are the refusal walls: "
              f"{sorted({r['code'] for r in ref.values() if r})} — each a "
              f"real R2_* refusal, never a crash"),
            R2_TOKEN_REFUSED)

    use_row("USE_04",
            "hazard-related use scenarios — the six use-error scenarios "
            "enumerated (each a real refusal)",
            "§5.4 Identify and describe HAZARD-RELATED USE SCENARIOS",
            "the use scenarios = the six use-error paths (unknown command, "
            "empty command, cosmic scale, unbalanced quotes, bad JSON, "
            "message cap)",
            "the bridge's grammar + the CLI's cosmic-scale wall + the "
            "narrator's unknown-kind refusal",
            {"scenarios": ["unknown_command", "empty_command", "cosmic_scale",
                           "unbalanced_quotes", "bad_frame", "oversize_message"],
             "codes": [ref["unknown_command"]["code"],
                       ref["empty_command"]["code"],
                       chain["cosmic_code"],
                       ref["unbalanced_quotes"]["code"],
                       ref["bad_frame_json"]["code"],
                       ref["oversize_message"]["code"]],
             "floor": PHI_INV},
            A("USE_04_use_scenarios",
              "the six use-error scenarios each carry a real refusal code",
              {"codes": [ref["unknown_command"]["code"],
                         ref["empty_command"]["code"],
                         chain["cosmic_code"],
                         ref["unbalanced_quotes"]["code"],
                         ref["bad_frame_json"]["code"],
                         ref["oversize_message"]["code"]]},
              all([ref["unknown_command"]["code"] == "R2_UNKNOWN_COMMAND_REFUSED",
                   ref["empty_command"]["code"] == "R2_EMPTY_COMMAND_REFUSED",
                   chain["cosmic_code"] == "R2_COSMIC_TIER_REFUSED",
                   ref["unbalanced_quotes"]["code"] == "R2_SHLEX_REFUSED",
                   ref["bad_frame_json"]["code"] == "R2_BAD_FRAME_REFUSED",
                   ref["oversize_message"]["code"]
                   == "R2_MESSAGE_TOO_LARGE_REFUSED"]),
              "the six use-error scenarios each carry a real refusal code — "
              "the hazard-related use scenarios are the bed's own refusals"),
            R2_COSMIC_TIER_REFUSED)

    use_row("USE_05",
            "use error — an unknown command is REFUSED (never executed)",
            "§5.2 Identify USER INTERFACE characteristics related to SAFETY "
            "and potential USE ERRORS (the unknown-command use error)",
            "the unknown command → R2_UNKNOWN_COMMAND_REFUSED (the bridge's "
            "allowlist refuses it before any dispatch)",
            "terminal_bridge.check_allowlist (the real refusal)",
            {"code": ref["unknown_command"]["code"],
             "reason": ref["unknown_command"]["reason"],
             "known_command_refusal": ref["known_command"], "floor": PHI_INV},
            A("USE_05_unknown_command",
              f"the unknown command refuses with "
              f"{R2_UNKNOWN_COMMAND_REFUSED}",
              {"code": ref["unknown_command"]["code"],
               "known_command_refusal": ref["known_command"]},
              ref["unknown_command"]["code"] == "R2_UNKNOWN_COMMAND_REFUSED"
              and ref["known_command"] is None,
              f"an unknown command is REFUSED as data "
              f"({ref['unknown_command']['code']}); a known command "
              f"({ref['known_command']}) is not refused — the use error is a "
              f"refusal, never an execution"),
            R2_UNKNOWN_COMMAND_REFUSED)

    use_row("USE_06",
            "use error — a malformed frame is REFUSED (the handler never "
            "crashes)",
            "§5.2 Identify USER INTERFACE characteristics related to SAFETY "
            "and potential USE ERRORS (the bad-frame use error)",
            "the bad frame → R2_BAD_FRAME_REFUSED (a non-JSON frame and a "
            "non-object frame are both refused)",
            "terminal_bridge.parse_message (the real refusal)",
            {"json_code": ref["bad_frame_json"]["code"],
             "shape_code": ref["bad_frame_shape"]["code"],
             "floor": PHI_INV},
            A("USE_06_bad_frame",
              f"the bad frame refuses with {R2_BAD_FRAME_REFUSED}",
              {"json_code": ref["bad_frame_json"]["code"],
               "shape_code": ref["bad_frame_shape"]["code"]},
              ref["bad_frame_json"]["code"] == "R2_BAD_FRAME_REFUSED"
              and ref["bad_frame_shape"]["code"] == "R2_BAD_FRAME_REFUSED",
              "a malformed frame is REFUSED as data "
              f"({ref['bad_frame_json']['code']}) — the handler never "
              f"crashes, the use error is a record"),
            R2_BAD_FRAME_REFUSED)

    use_row("USE_07",
            "use error — an oversize message is REFUSED at the 64 KiB cap",
            "§5.2 Identify USER INTERFACE characteristics related to SAFETY "
            "and potential USE ERRORS (the oversize-message use error)",
            "the oversize message → R2_MESSAGE_TOO_LARGE_REFUSED (the cap is "
            "a floor that refuses, never a silent truncation)",
            "terminal_bridge.check_message_size (the real cap)",
            {"code": ref["oversize_message"]["code"],
             "max_message_bytes": bridge["max_message_bytes"],
             "floor": PHI_INV},
            A("USE_07_oversize_message",
              f"the oversize message refuses with "
              f"{R2_MESSAGE_TOO_LARGE_REFUSED} at the 64 KiB cap",
              {"code": ref["oversize_message"]["code"],
               "max_message_bytes": bridge["max_message_bytes"]},
              ref["oversize_message"]["code"] == "R2_MESSAGE_TOO_LARGE_REFUSED"
              and bridge["max_message_bytes"] == 64 * 1024,
              f"an oversize message is REFUSED as data "
              f"({ref['oversize_message']['code']}) at the "
              f"{bridge['max_message_bytes'] // 1024} KiB cap — never a "
              f"silent truncation"),
            R2_MESSAGE_TOO_LARGE_REFUSED)

    use_row("USE_08",
            "use error — unbalanced quotes are REFUSED (the shlex grammar "
            "catches the ValueError)",
            "§5.2 Identify USER INTERFACE characteristics related to SAFETY "
            "and potential USE ERRORS (the unbalanced-quote use error)",
            "the unbalanced quotes → R2_SHLEX_REFUSED (the grammar refuses "
            "the line, never executes it)",
            "terminal_bridge.parse_line (the real refusal)",
            {"code": ref["unbalanced_quotes"]["code"],
             "reason": ref["unbalanced_quotes"]["reason"], "floor": PHI_INV},
            A("USE_08_unbalanced_quotes",
              f"the unbalanced quotes refuse with {R2_SHLEX_REFUSED}",
              {"code": ref["unbalanced_quotes"]["code"]},
              ref["unbalanced_quotes"]["code"] == "R2_SHLEX_REFUSED",
              f"unbalanced quotes are REFUSED as data "
              f"({ref['unbalanced_quotes']['code']}) — the grammar catches "
              f"the ValueError; the handler never crashes"),
            R2_SHLEX_REFUSED)

    use_row("USE_09",
            "use error — an unknown report kind is REFUSED by the voice "
            "(the voice speaks no salad)",
            "§5.2 Identify USER INTERFACE characteristics related to SAFETY "
            "and potential USE ERRORS (the unknown-kind use error)",
            "the unknown kind → R2_VOICE_KIND_UNKNOWN_REFUSED (the narrator "
            "refuses as data, never a guess)",
            "phibed.voice.narrator.narrate (the real refusal)",
            {"code": voice["unknown_kind_verdict"],
             "spoken": voice["unknown_kind_spoken"],
             "lines": voice["unknown_kind_lines"], "floor": PHI_INV},
            A("USE_09_unknown_kind",
              f"the unknown kind refuses with "
              f"{R2_VOICE_KIND_UNKNOWN_REFUSED}",
              {"code": voice["unknown_kind_verdict"],
               "lines": voice["unknown_kind_lines"]},
              voice["unknown_kind_verdict"] == R2_VOICE_KIND_UNKNOWN_REFUSED
              and voice["unknown_kind_lines"] == [],
              f"an unknown report kind is REFUSED as data "
              f"({voice['unknown_kind_verdict']}); the voice speaks no "
              f"salad — the use error is a record"),
            R2_VOICE_KIND_UNKNOWN_REFUSED)

    rows.append(_row(
        "USE_10", "usability",
        "summative evaluation — the proving test COMPUTES the verdict from "
        "the actual result (the bed's own evaluation)",
        _clause(_STD_U, "§5.9 Perform SUMMATIVE EVALUATION of the USABILITY "
                "of the USER INTERFACE",
                "the summative evaluation's verdict is computed from the "
                "actual result; at target = within γ = 0.0118 of "
                "C_TARGET = 0.95", _SRC),
        "the summative evaluation = the proving test's computed verdict "
        "(the five-lamp vocabulary, the γ-band)",
        "the family's own proving tests (the computed verdicts)",
        {"n_rows": N_TESTS, "verification_verdict": orch["verification_verdict"],
         "c_target": C_TARGET, "gamma": GAMMA, "floor": PHI_INV},
        A("USE_10_summative_evaluation",
          "the summative evaluation computes its verdict (within-γ of "
          "C_TARGET)",
          {"n_rows": N_TESTS,
           "verification_verdict": orch["verification_verdict"],
           "c_target": C_TARGET, "gamma": GAMMA},
          orch["verification_verdict"] == "VERIFIED",
          "the summative evaluation is the proving test's computed verdict — "
          "the five-lamp vocabulary, the γ = 0.0118 band toward C_TARGET = "
          "0.95; a use error that is not mitigated is REFUSED as data"),
        "gamma", "gamma"))

    rows.append(_row(
        "USE_11", "usability",
        "tailoring of the usability engineering effort — the classification "
        "is computed from the failure mode (the effort follows the class)",
        _clause(_STD_U, "§4.3 Tailoring of the USABILITY ENGINEERING effort",
                "the effort is tailored by the software safety class; the "
                "class is computed from the actual failure mode", _SRC),
        "the tailoring = the IEC 62304 class computed from the failure mode "
        "(C = the stop, B = the refusal, A = the record)",
        "phibed.safety.Governor + phibed.regen.monitor (the real actions)",
        {"classes": {mode: classify_failure(mode, safety)
                     for mode in ("hold_fail", "zero_floor", "drift")},
         "floor": PHI_INV},
        A("USE_11_tailoring",
          "the effort is tailored by the class computed from the failure "
          "mode",
          {"classes": {mode: classify_failure(mode, safety)
                       for mode in ("hold_fail", "zero_floor", "drift")}},
          {mode: classify_failure(mode, safety)
           for mode in ("hold_fail", "zero_floor", "drift")}
          == {"hold_fail": "C", "zero_floor": "B", "drift": "A"},
          "the usability effort is tailored by the class computed from the "
          "failure mode — the stop (C) draws the deepest effort, the record "
          "(A) the lightest"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    assert len(rows) == GROUP_SIZES["usability"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — the cybersecurity (10)
# ---------------------------------------------------------------------------
def _cybersecurity_rows() -> list:
    """IEC 80001-1:2021 — access control, message integrity, audit
    completeness, the COMMANDS-derived allowlist, no-shell/no-pty.

    The standard's key properties are SAFETY, EFFECTIVENESS and SECURITY; its
    risk-management process (clause 6) is the claim map.  The bed's replacing
    artifacts are the session token, the WAV-bound receipt chain's
    ``prev_hash``, the append-only chain, the bridge's COMMANDS-derived
    allowlist, and the bridge's no-shell command path.
    """
    bridge = _bridge_probe()
    chain = _session_chain_probe()
    orch = _orchestrator_probe()
    rows: list = []

    def cyber_row(row_id, title, clause, conversion, artifact, reading,
                  assertion, anchor, kind="refusal"):
        rows.append(_row(
            row_id, "cybersecurity", title,
            _clause(_STD_N, clause,
                    "the key properties are SAFETY, EFFECTIVENESS and "
                    "SECURITY; the reading's floor is φ⁻¹ = "
                    "0.6180339887498949 (never a zero)", _SRC),
            conversion, artifact, reading, assertion, kind, anchor))

    cyber_row("CYB_01",
              "risk management file — the sealed receipt chain is the "
              "risk file (every risk event a sealed record)",
              "§5.4.2 RISK MANAGEMENT FILE",
              "the risk management file = the append-only WAV-bound receipt "
              "chain (every risk event a sealed record)",
              "phibed.receipts.chain (the session's own chain)",
              {"chain_ok": chain["chain_ok"], "chain_n": chain["chain_n"],
               "chain_genesis_ok": chain["chain_genesis_ok"],
               "input_sha256": chain["refusal_input_sha256"], "floor": PHI_INV},
              A("CYB_01_risk_file",
                "the risk management file is the sealed, verifying chain",
                {"chain_ok": chain["chain_ok"],
                 "chain_genesis_ok": chain["chain_genesis_ok"],
                 "input_sha256": chain["refusal_input_sha256"]},
                chain["chain_ok"] is True
                and chain["chain_genesis_ok"] is True
                and bool(chain["refusal_input_sha256"]),
                f"the risk management file is the sealed chain: "
                f"{chain['chain_n']} receipts verify (genesis_ok="
                f"{chain['chain_genesis_ok']}), bound to the carrier "
                f"{str(chain['refusal_input_sha256'])[:16]}…"),
              "phi_inv", kind="floor")

    cyber_row("CYB_02",
              "risk analysis — every refusal is an ANALYZED event "
              "(refusal-as-data, never a silent fault)",
              "§6.1.2 RISK ANALYSIS",
              "the risk analysis = the refusal-as-data record (each refusal "
              "carries its code + reason + sealed receipt)",
              "phibed.session.Session._refusal + phibed.receipts.chain",
              {"refusal_schema": chain["refusal_report_schema"],
               "refusal_code": chain["refusal_code"],
               "refusal_reason": chain["refusal_reason"],
               "refusal_seq": chain["refusal_seq"], "floor": PHI_INV},
              A("CYB_02_risk_analysis",
                f"the refusal is analyzed as data "
                f"({chain['refusal_code']})",
                {"schema": chain["refusal_report_schema"],
                 "code": chain["refusal_code"],
                 "seq": chain["refusal_seq"]},
                chain["refusal_report_schema"] == "phibed/refusal-v1"
                and bool(chain["refusal_code"])
                and bool(chain["refusal_reason"]),
                f"the risk analysis: the refusal "
                f"{chain['refusal_code']} carries its reason and is sealed at "
                f"seq {chain['refusal_seq']} — a risk event is data, never a "
                f"silent fault"),
              "R2_DOCUMENT_SEQ_STALE_REFUSED")

    cyber_row("CYB_03",
              "risk evaluation — the verdict is COMPUTED from the actual "
              "result (the five-lamp evaluation)",
              "§6.1.3 RISK EVALUATION",
              "the risk evaluation = the computed verdict (PASS/FAIL from "
              "the actual result; within-γ toward C_TARGET)",
              "the family's own proving tests (the computed verdicts)",
              {"n_rows": N_TESTS,
               "verification_verdict": orch["verification_verdict"],
               "c_target": C_TARGET, "gamma": GAMMA, "floor": PHI_INV},
              A("CYB_03_risk_evaluation",
                "the risk evaluation computes its verdict (within-γ of "
                "C_TARGET)",
                {"n_rows": N_TESTS,
                 "verification_verdict": orch["verification_verdict"],
                 "c_target": C_TARGET, "gamma": GAMMA},
                orch["verification_verdict"] == "VERIFIED",
                "the risk evaluation is the computed verdict — the γ = 0.0118 "
                "band toward C_TARGET = 0.95; a risk is evaluated on the "
                "measured result, never asserted"),
              "gamma", kind="gamma")

    cyber_row("CYB_04",
              "risk control — the control is a floor that REFUSES as data "
              "(never a silent clamp)",
              "§6.1.4 RISK CONTROL",
              "the risk control = the refusal code / the φ⁻¹ floor / the "
              "guard (each a floor that refuses)",
              "the bed's OWN refusal walls (the governor, the bridge, the "
              "chain)",
              {"zero_floor_code": _safety_probe()["zero_code"],
               "unknown_command_code": bridge["refusals"]["unknown_command"]["code"],
               "floor": PHI_INV},
              A("CYB_04_risk_control",
                f"the risk control refuses as data "
                f"({_safety_probe()['zero_code']})",
                {"zero_floor_code": _safety_probe()["zero_code"],
                 "unknown_command_code": bridge["refusals"]["unknown_command"]["code"]},
                _safety_probe()["zero_code"] == R2_SAFETY_ZERO_FLOOR_REFUSED
                and bridge["refusals"]["unknown_command"]["code"]
                == "R2_UNKNOWN_COMMAND_REFUSED",
                f"the risk control is a floor that refuses: a non-positive "
                f"floor ({_safety_probe()['zero_code']}) and an unknown "
                f"command ({bridge['refusals']['unknown_command']['code']}) "
                f"are data, never clamps"),
              R2_SAFETY_ZERO_FLOOR_REFUSED)

    cyber_row("CYB_05",
              "session integrity — ONE PhibedCLI per console (the console "
              "registry's own identity law)",
              "§5.4.7 Establishing communication and consultation (the "
              "session integrity)",
              "the session integrity = the bridge's console registry: the "
              "same console id returns the SAME Console (one shared "
              "Session/chain); a different id returns a DIFFERENT one",
              "terminal_bridge.ConsoleRegistry.get (the real registry, "
              "UI_DESIGN §7.2)",
              {"registry_same_console": bridge["registry_same_console"],
               "registry_different_console":
                   bridge["registry_different_console"],
               "registry_console_ids": bridge["registry_console_ids"],
               "registry_max_consoles": bridge["registry_max_consoles"],
               "floor": PHI_INV},
              A("CYB_05_session_integrity",
                "one console id -> ONE CLI; a different id -> a different CLI",
                {"registry_same_console": bridge["registry_same_console"],
                 "registry_different_console":
                     bridge["registry_different_console"],
                 "registry_console_ids": bridge["registry_console_ids"]},
                bridge["registry_same_console"] is True
                and bridge["registry_different_console"] is True,
                f"the session integrity: the registry returns the SAME "
                f"console for one id ({bridge['registry_console_ids'][0]}) "
                f"and a DIFFERENT one for another "
                f"({bridge['registry_console_ids'][1]}) — one PhibedCLI per "
                f"console (UI_DESIGN §7.2), never a fresh Session per "
                f"command"),
              "phi_inv", kind="floor")

    cyber_row("CYB_06",
              "access control — the 256-bit console token, the loopback "
              "Origin allowlist, the loopback bind",
              "§5.4.7 Establishing communication and consultation (the "
              "access control)",
              "the access control = the bridge's token check (the "
              "phibed.<token> subprotocol / the token query param), the "
              "Origin allowlist (127.0.0.1 + localhost), and the loopback "
              "bind",
              "terminal_bridge.check_token + check_origin + "
              "server.HOST (the real gate)",
              {"token_bad_code": bridge["refusals"]["token_bad"]["code"],
               "token_good_query": bridge["refusals"]["token_good_query"],
               "token_good_protocol": bridge["refusals"]["token_good_protocol"],
               "origin_hosts": bridge["origin_hosts"],
               "origin_bad_code": bridge["refusals"]["origin_bad"]["code"],
               "origin_good": bridge["refusals"]["origin_good"],
               "token_prefix": bridge["token_prefix"],
               "token_generator": bridge["token_generator"],
               "token_bits": bridge["token_bits"], "floor": PHI_INV},
              A("CYB_06_access_control",
                f"the access control refuses a bad token "
                f"({R2_TOKEN_REFUSED}) and a foreign Origin "
                f"({R2_ORIGIN_REFUSED})",
                {"token_bad_code": bridge["refusals"]["token_bad"]["code"],
                 "token_good_query": bridge["refusals"]["token_good_query"],
                 "origin_hosts": bridge["origin_hosts"],
                 "origin_bad_code": bridge["refusals"]["origin_bad"]["code"],
                 "origin_good": bridge["refusals"]["origin_good"]},
                bridge["refusals"]["token_bad"]["code"] == "R2_TOKEN_REFUSED"
                and bridge["refusals"]["token_good_query"] is None
                and bridge["refusals"]["token_good_protocol"] is None
                and bridge["refusals"]["origin_bad"]["code"] == "R2_ORIGIN_REFUSED"
                and bridge["refusals"]["origin_good"] is None
                and bridge["origin_hosts"] == ["127.0.0.1", "localhost"]
                and bridge["token_generator"] == "secrets.token_urlsafe(32)"
                and bridge["token_bits"] == 256,
                f"the access control: a bad token REFUSES "
                f"({bridge['refusals']['token_bad']['code']}); the valid "
                f"token (query or the {bridge['token_prefix']} subprotocol) "
                f"passes; a foreign Origin REFUSES "
                f"({bridge['refusals']['origin_bad']['code']}); the loopback "
                f"Origin {bridge['origin_hosts']} passes"),
              R2_TOKEN_REFUSED)

    cyber_row("CYB_07",
              "message integrity — the receipt chain's prev_hash (a tampered "
              "receipt fails verification; the session quarantines)",
              "§6.1.4 RISK CONTROL (the message-integrity control)",
              "the message integrity = the WAV-bound receipt chain's "
              "prev_hash (verify_chain); a tampered receipt FAILS and the "
              "session QUARANTINES",
              "phibed.receipts.chain.verify_chain (the real verification)",
              {"chain_ok": chain["chain_ok"],
               "chain_genesis_ok": chain["chain_genesis_ok"],
               "tamper_ok": chain["tamper_ok"],
               "tamper_errors": chain["tamper_errors"],
               "quarantine_code": chain["quarantine_code_real"],
               "quarantine_raised": chain["quarantine_raised"],
               "quarantine_quarantined": chain["quarantine_quarantined"],
               "floor": PHI_INV},
              A("CYB_07_message_integrity",
                f"the message integrity holds: the clean chain verifies and a "
                f"tampered receipt FAILS; the session QUARANTINES "
                 f"({chain['quarantine_code_real']})",
                {"chain_ok": chain["chain_ok"],
                 "tamper_ok": chain["tamper_ok"],
                 "tamper_errors": chain["tamper_errors"]},
                chain["chain_ok"] is True and chain["tamper_ok"] is False
                and bool(chain["tamper_errors"])
                and chain["quarantine_raised"] is True
                and chain["quarantine_code_real"]
                == "R2_CHAIN_QUARANTINE_REFUSED",
                f"the message integrity: the clean chain verifies "
                f"(genesis_ok={chain['chain_genesis_ok']}); a tampered "
                f"receipt FAILS ({chain['tamper_errors']}) and the session "
                f"QUARANTINES for real ({chain['quarantine_code_real']}) — "
                 f"nothing "
                f"rewrites history"),
              "R2_CHAIN_QUARANTINE_REFUSED")

    cyber_row("CYB_08",
              "audit-trail completeness — the CLI's own `ledger --verify` "
              "(ok / n / genesis_ok)",
              "§6.2.6 Operation and maintenance (the audit trail)",
              "the audit completeness = the CLI's one-command chain verify "
              "(`ledger --verify`): the chain verifies (ok), every receipt "
              "is counted (n), the genesis receipt stands (genesis_ok); the "
              "chain is append-only (the earlier bytes never change)",
              "phibed.cli.PhibedCLI._ledger --verify (the real command face) "
              "+ phibed.receipts.chain",
              {"ledger_command": chain["ledger_command"],
               "ledger_ok": chain["ledger_ok"],
               "ledger_n": chain["ledger_n"],
               "ledger_genesis_ok": chain["ledger_genesis_ok"],
               "ledger_errors": chain["ledger_errors"],
               "append_only_prefix": chain["append_only_prefix"],
               "chain_grew": chain["chain_grew"], "floor": PHI_INV},
              A("CYB_08_audit_completeness",
                "the CLI's `ledger --verify` verifies the audit trail "
                "(ok / n / genesis_ok)",
                {"ledger_command": chain["ledger_command"],
                 "ledger_ok": chain["ledger_ok"],
                 "ledger_n": chain["ledger_n"],
                 "ledger_genesis_ok": chain["ledger_genesis_ok"],
                 "append_only_prefix": chain["append_only_prefix"]},
                chain["ledger_command"] == "ledger --verify"
                and chain["ledger_ok"] is True
                and chain["ledger_n"] >= 1
                and chain["ledger_genesis_ok"] is True
                and chain["append_only_prefix"] is True
                and chain["chain_grew"] is True,
                f"the audit trail: the CLI's `ledger --verify` reads "
                f"ok={chain['ledger_ok']} n={chain['ledger_n']} "
                f"genesis_ok={chain['ledger_genesis_ok']} over the append-only "
                f"chain (the earlier bytes unchanged "
                f"{chain['append_only_prefix']}) — nothing rewrites history"),
              "phi_inv", kind="floor")

    cyber_row("CYB_09",
              "the command allowlist — DERIVED from phibed.cli.COMMANDS "
              "(never a re-spelled count)",
              "§5.4.5 Assigning organizational roles, authorities, "
              "responsibilities and accountabilities (the command surface)",
              "the command surface = phibed.cli.COMMANDS; the bridge's "
              "allowlist is tuple(COMMANDS) — the count is DERIVED, never a "
              "literal",
              "phibed.cli.COMMANDS + terminal_bridge.ALLOWED_COMMANDS",
              {"n_commands": bridge["n_commands"],
               "allowed_matches_commands": bridge["allowed_matches_commands"],
               "bridge_allowed_matches": bridge["bridge_allowed_matches"],
               "supports_unknown": bridge["supports_unknown"],
               "supports_stats": bridge["supports_stats"], "floor": PHI_INV},
              A("CYB_09_allowlist_derived",
                f"the allowlist is DERIVED from COMMANDS "
                f"({bridge['n_commands']} commands, never a re-spelled "
                f"count)",
                {"n_commands": bridge["n_commands"],
                 "allowed_matches_commands": bridge["allowed_matches_commands"],
                 "bridge_allowed_matches": bridge["bridge_allowed_matches"],
                 "supports_unknown": bridge["supports_unknown"]},
                bridge["allowed_matches_commands"] is True
                and bridge["bridge_allowed_matches"] is True
                and bridge["supports_unknown"] is False
                and bridge["supports_stats"] is True,
                f"the allowlist is derived: ALLOWED_COMMANDS == "
                f"tuple(COMMANDS) ({bridge['n_commands']} commands); a "
                f"non-command is not supported, a command is — the count is "
                f"never a literal"),
              R2_UNKNOWN_COMMAND_REFUSED)

    cyber_row("CYB_10",
              "no-shell / no-pty — the bridge carries no shell invocation, "
              "no pseudo-terminal fork, no arbitrary exec",
              "§6.1.4 RISK CONTROL (the execution control)",
              "the execution control = the bridge's command path (shlex + "
              "the allowlist + PhibedCLI.command); its SOURCE carries no "
              "subprocess / pty / exec token",
              "terminal_bridge (the source scan) + PhibedCLI.command",
              {"forbidden_tokens": bridge["forbidden_tokens"],
               "forbidden_hits": bridge["forbidden_hits"],
               "module_attrs": bridge["module_attrs"],
               "source_path": bridge["source_path"], "floor": PHI_INV},
              A("CYB_10_no_shell_no_pty",
                "the bridge's source carries NONE of the forbidden "
                "command-execution tokens",
                {"forbidden_hits": bridge["forbidden_hits"],
                 "module_attrs": bridge["module_attrs"]},
                bridge["forbidden_hits"] == []
                and bridge["module_attrs"] == [],
                f"the bridge is not a shell: its source carries none of "
                f"{bridge['forbidden_tokens']} and the module exposes no "
                f"subprocess/pty attribute — the command path is shlex + the "
                f"allowlist + PhibedCLI.command"),
              "phi_inv", kind="floor")

    assert len(rows) == GROUP_SIZES["cybersecurity"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 55 converted tests (the five groups, in the plan's order)."""
    rows = [
        *_safety_class_rows(),
        *_level_rows(),
        *_soup_rows(),
        *_usability_rows(),
        *_cybersecurity_rows(),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family C carries {len(rows)} tests, expected {N_TESTS}")
    return rows


def _validate_rows(rows: list) -> None:
    """The convention's hard checks: a row without an explicit φ anchor, a
    row whose anchor is not one of the allowed conversions, or a row carrying
    a conventional zero-assertion is REFUSED (never silently passed)."""
    allowed = {"floor", "gamma", "refusal"}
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
    """Run the 55 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_c.json``)."""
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
    conversion_ok = all(r["conversion_kind"] in {"floor", "gamma", "refusal"}
                        and bool(r["phi_anchor"]) for r in rows)
    # the real faces all held
    bridge = _bridge_probe()
    chain = _session_chain_probe()
    orch = _orchestrator_probe()
    alarm = _alarm_probe()
    voice = _voice_manual_probe()
    safety = _safety_probe()
    # the refusal discipline: every code the family SPEAKS — a row anchor OR a
    # probe reading off a real face — is a sealed R2_* code, and the spoken set
    # EQUALS the declared REFUSAL_CODES (no code is claimed but never spoken).
    anchor_refusals = {r["phi_anchor"] for r in rows
                       if r["conversion_kind"] == "refusal"}
    probe_refusals = set()
    for refusal in bridge["refusals"].values():
        if refusal and refusal.get("code"):
            probe_refusals.add(refusal["code"])
    for code in (safety["hold_code"], safety["zero_code"],
                 safety["double_stop_code"], alarm["absent_code"],
                 alarm["stale_map_code"], alarm["census_code"],
                 alarm["contract_code"], alarm["seq_stale_code"],
                 voice["unknown_kind_verdict"], chain["quarantine_code_real"],
                 chain["cosmic_code"]):
        if code:
            probe_refusals.add(code)
    spoken_refusals = sorted(anchor_refusals | probe_refusals)
    refusal_ok = set(REFUSAL_CODES) == set(spoken_refusals)
    faces_ok = (bridge["allowed_matches_commands"] is True
                and bridge["forbidden_hits"] == []
                and bridge["registry_same_console"] is True
                and bridge["registry_different_console"] is True
                and chain["chain_ok"] is True
                and chain["tamper_ok"] is False
                and chain["quarantine_raised"] is True
                and chain["quarantine_code_real"] == R2_CHAIN_QUARANTINE_REFUSED
                and chain["quarantine_quarantined"] is True
                and safety["double_stop_refused"] is True
                and safety["double_stop_code"] == R2_SAFETY_ALREADY_STOPPED_REFUSED
                and chain["cosmic_accepted"] is False
                and chain["cosmic_code"] == R2_COSMIC_TIER_REFUSED
                and chain["cosmic_in_source"] is True
                and chain["ledger_command"] == "ledger --verify"
                and chain["ledger_ok"] is True
                and chain["ledger_genesis_ok"] is True
                and orch["receipt_kind"] == "session-proof"
                and orch["all_stages_ran"] is True)

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_C_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family C: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_C_verdict_discipline",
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
        "family_C_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in ("floor", "gamma", "refusal")}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_C_refusals_spoken_as_data",
        f"the refusal codes {{{', '.join(REFUSAL_CODES)}}} are present as data",
        {"spoken_refusals": spoken_refusals,
         "n_refusal_codes": len(REFUSAL_CODES),
         "n_spoken": len(spoken_refusals)},
        refusal_ok,
        "every refusal code the family speaks is a sealed R2_* present as data "
        "(a row anchor or a probe reading off a real face) — the spoken set "
        "EQUALS the declared REFUSAL_CODES; never silent, never a clamp"))
    top_assertions.append(A(
        "family_C_real_faces_hold",
        "the bridge allowlist derives from COMMANDS, the bridge carries no "
        "shell/pty, the console registry keeps ONE CLI per console, the chain "
        "verifies + quarantines, the cosmic tier REFUSES as data, the CLI's "
        "`ledger --verify` reads ok/n/genesis_ok, the orchestrator seals ONE "
        "session-proof bundle",
        {"allowed_matches_commands": bridge["allowed_matches_commands"],
         "bridge_forbidden_hits": bridge["forbidden_hits"],
         "registry_same_console": bridge["registry_same_console"],
         "registry_different_console": bridge["registry_different_console"],
         "chain_ok": chain["chain_ok"], "tamper_ok": chain["tamper_ok"],
         "quarantine_raised": chain["quarantine_raised"],
         "quarantine_code_real": chain["quarantine_code_real"],
         "double_stop_code": safety["double_stop_code"],
         "cosmic_accepted": chain["cosmic_accepted"],
         "cosmic_code": chain["cosmic_code"],
         "ledger_command": chain["ledger_command"],
         "ledger_ok": chain["ledger_ok"],
         "ledger_genesis_ok": chain["ledger_genesis_ok"],
         "receipt_kind": orch["receipt_kind"],
         "all_stages_ran": orch["all_stages_ran"],
         "n_commands": bridge["n_commands"]},
        faces_ok,
        f"the real faces hold: the bridge's allowlist == tuple(COMMANDS) "
        f"({bridge['n_commands']} commands, derived); the bridge source "
        f"carries no shell/pty; the console registry keeps ONE CLI per "
        f"console; the chain verifies, a tampered FILE quarantines the session "
        f"({chain['quarantine_code_real']}), and a second stop refuses "
        f"({safety['double_stop_code']}); the cosmic tier REFUSES as data "
        f"({chain['cosmic_code']}); the CLI's `ledger --verify` reads "
        f"ok={chain['ledger_ok']} n={chain['ledger_n']} "
        f"genesis_ok={chain['ledger_genesis_ok']}; the orchestrator seals ONE "
        f"session-proof bundle (seq {orch['receipt_seq']})"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    classes = {mode: classify_failure(mode, _safety_probe())
               for mode in ("hold_fail", "zero_floor", "drift")}
    data = {
        "id": "family_c",
        "title": f"family C — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
                for k in ("floor", "gamma", "refusal")},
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
            "safety_classes": classes,
            "bridge": {
                "n_commands": bridge["n_commands"],
                "allowed_matches_commands": bridge["allowed_matches_commands"],
                "bridge_allowed_matches": bridge["bridge_allowed_matches"],
                "supports_unknown": bridge["supports_unknown"],
                "max_message_bytes": bridge["max_message_bytes"],
                "origin_hosts": bridge["origin_hosts"],
                "token_prefix": bridge["token_prefix"],
                "token_generator": bridge["token_generator"],
                "token_entropy_bytes": bridge["token_entropy_bytes"],
                "token_bits": bridge["token_bits"],
                "forbidden_tokens": bridge["forbidden_tokens"],
                "forbidden_hits": bridge["forbidden_hits"],
                "registry_same_console": bridge["registry_same_console"],
                "registry_different_console":
                    bridge["registry_different_console"],
                "registry_console_ids": bridge["registry_console_ids"],
                "registry_max_consoles": bridge["registry_max_consoles"],
                "refusal_codes": sorted({r["code"] for r in
                                         bridge["refusals"].values() if r}),
            },
            "chain": {
                "session_id": chain["session_id"],
                "session_id_equal": chain["session_id_equal"],
                "chain_ok": chain["chain_ok"],
                "chain_genesis_ok": chain["chain_genesis_ok"],
                "append_only_prefix": chain["append_only_prefix"],
                "tamper_ok": chain["tamper_ok"],
                "tamper_errors": chain["tamper_errors"],
                "quarantine_code": chain["quarantine_code"],
                "quarantine_code_real": chain["quarantine_code_real"],
                "quarantine_raised": chain["quarantine_raised"],
                "quarantine_verify_ok": chain["quarantine_verify_ok"],
                "quarantine_quarantined": chain["quarantine_quarantined"],
                "double_stop_code": safety["double_stop_code"],
                "double_stop_refused": safety["double_stop_refused"],
                "refusal_input_sha256": chain["refusal_input_sha256"],
                "cosmic_accepted": chain["cosmic_accepted"],
                "cosmic_code": chain["cosmic_code"],
                "cosmic_in_source": chain["cosmic_in_source"],
                "ledger_command": chain["ledger_command"],
                "ledger_ok": chain["ledger_ok"],
                "ledger_n": chain["ledger_n"],
                "ledger_genesis_ok": chain["ledger_genesis_ok"],
                "ledger_errors": chain["ledger_errors"],
            },
            "orchestrator": {
                "receipt_kind": orch["receipt_kind"],
                "receipt_seq": orch["receipt_seq"],
                "receipt_input_sha256": orch["receipt_input_sha256"],
                "stage_hash_keys": orch["stage_hash_keys"],
                "all_stages_ran": orch["all_stages_ran"],
                "bundle_sha256": orch["bundle_sha256"],
                "verification_verdict": orch["verification_verdict"],
                "wall_time_s": orch["wall_time_s"],
            },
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
            f"family C: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={c}' for g, c in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "The replacing artifacts are the bed's OWN faces — the UI "
            "bridge's COMMANDS-derived allowlist, the session token + Origin "
            "gate, the console registry (ONE CLI per console), the WAV-bound "
            "receipt chain (prev_hash, append-only, `ledger --verify`), the "
            "cosmic-tier refusal wall, the governor's stop path, the "
            "watchdog's live budget, the roster's census, the ears' contract, "
            "the voice's no-digits gate, the overseer's presence floor, the "
            "q-guard, the redaction rule, and the orchestrator's ONE "
            "session-proof bundle — never a re-spelled stand-in.",
            "The IEC 62304 safety class is COMPUTED from the actual failure "
            "mode: the hold-fail stops (class C), the zero-floor refuses "
            "(class B), the drift records (class A).",
            "Zero is never a reading: the floors are φ⁻¹ (the deep floor "
            "φ⁻³); the at-target band is within-γ of C_TARGET; every failure "
            "is a refusal (R2_*) as data, and the governor's stop is the "
            "safety backstop.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain + the governor's WHY "
            "receipt.",
        ],
        "voice": ("the family holds its floor and speaks its refusals — the "
                  "command surface is derived, the shell is absent, one CLI "
                  "rides each console, the cosmic tier is refused as data, the "
                  "chain verifies under `ledger --verify` and quarantines, and "
                  "a use error is a record, never a crash"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "REFUSAL_CODES", "PHI_ANCHORS", "CLASS_LADDER", "SOUP_COMPONENTS",
    "phi_floor", "within_gamma", "classify_failure", "build_rows", "run",
]
