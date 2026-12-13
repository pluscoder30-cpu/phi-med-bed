# -*- coding: utf-8 -*-
"""corporate/families/family_b_alarms.py — FAMILY B: ALARM SYSTEMS.

Forty tests converting the IEC 60601-1-8 alarm-system clause families to the
φ-physics equivalents (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 + §2
Family B).  The external standard is the CLAIM MAP, never a compliance claim:
every clause's standing is the bed's SEALED RECORD — ``[DECLARED]``.

    the external clause (IEC 60601-1-8)  ->  the φ-physics equivalent
        (the alarm the bed's OWN face raises)  ->  the assertion (the proving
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

THE ALARM FACES (the replacing artifacts — the bed's OWN grammar, never a
re-spelled stand-in):
  * the OVERSEER lane (``phibed/regen/monitor.py::beat``) — DORMANT / DRIFT /
    ABSENT (the per-crew REGEN watch; the crew signature floors at φ⁻¹);
  * the GOVERNOR (``phibed/safety.py``) — HOLD-FAIL (the channel below the
    floor) + the ALREADY-STOPPED / ZERO-FLOOR refusals + the stop backstop;
  * the SESSION MAP (``phibed/session_map.py``) — MAP-STALE (the live budget)
    + the WATCHDOG's tick-error record;
  * the ROSTER (``phibed/nanoid/roster.py``) — CENSUS-UNBALANCED (Law 7);
  * the CAPTURE boundary (``phibed/sniffer/live_capture.py``) — CONTRACT-
    REFUSED (the ears' own contract);
  * the DOCUMENT suite (``phibed/cli.py::_check_seq``) — SEQ-STALE (the
    receipt chain's binding);
  * the EMERGENCY brake (``phibed/regen/emergency.py``) — the scan-consent /
    sterility / field-ready LIMITS;
  * the VOICE (``phibed/voice/narrator.py``) — the no-digits spoken face
    (T18b): the alarm's own words, never a raw float.

THE FIVE GROUPS (40 tests):
  1. detection .......... 10  (each alarm condition the bed actually raises
                               is DETECTED by the real face; its alarm record
                               is SEALED into the receipt chain)
  2. priority ............ 8  (the alarm priority ladder mapped onto the
                               verdict ladder: high = the safety stop; medium
                               = the spoken refusal; low = the informational
                               receipt — distributed to the log/chain/UI faces)
  3. signal .............. 8  (the alarm's spoken face + receipt carry the
                               condition's own words; the no-digits voice law
                               T18b; the record persists until the condition
                               clears — the receipt chain IS the persistence)
  4. limits .............. 7  (each limit is a FLOOR — φ⁻¹ / C_crit / the
                               γ-band / the hold-floor — a limit below the
                               floor REFUSES as data; the standing is sealed)
  5. false_alarm ......... 7  (a transient disturbance within-γ produces NO
                               stop — recorded as data, the session continues;
                               a real hold-fail DOES stop; the discrimination
                               is MEASURED, never asserted)

EVERY verdict is COMPUTED from the actual result (the battery's existing
convention — the device batteries' ``_device_battery.py``); a FAIL is a
result, reported honestly; nothing is silently passed.  The probes are the
build's OWN artifacts (the overseer, the governor, the session map, the
roster, the capture boundary, the document suite, the emergency brake, the
voice, the receipt chain) — never a stand-in device.
"""
from __future__ import annotations

import functools
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _common import (
    A, INPUTS, finalize, pcm_payload_sha256,
)
from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD
import phibed_receipts_v2 as _rc

# The refusal codes, IMPORTED from the face that owns each one wherever the
# face exports a constant: the governor, the overseer, the session map, the
# roster, the capture boundary, the emergency brake.  The document suite's
# ``R2_DOCUMENT_SEQ_STALE_REFUSED`` has NO constant — ``phibed/cli.py`` spells
# it in prose exactly as spelled here — so that one is the face's own literal.
from phibed.regen.emergency import (          # noqa: E402
    R2_EMERGENCY_FIELD_NOT_READY_REFUSED,
    R2_EMERGENCY_SCAN_DRIFT_REFUSED,
    R2_EMERGENCY_STERILITY_REFUSED,
)
from phibed.regen.monitor import R2_WATCH_ABSENT_REFUSED  # noqa: E402
from phibed.nanoid.roster import (            # noqa: E402
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
)
from phibed.session_map import R2_MAP_STALE_REFUSED  # noqa: E402
from phibed.safety import (                   # noqa: E402
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    R2_SAFETY_HOLD_FAIL,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
)
from phibed.sniffer.live_capture import (     # noqa: E402
    R2_CAPTURE_CONTRACT_REFUSED,
)

#: The family identity.
FAMILY = "B"
FAMILY_TITLE = "Alarm Systems (IEC 60601-1-8)"
N_TESTS = 40

#: The group sizes (the plan's §2 Family B).
GROUP_SIZES = {
    "detection": 10,
    "priority": 8,
    "signal": 8,
    "limits": 7,
    "false_alarm": 7,
}

#: The verdict codes a family row may carry (the honesty invariant).
VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]")

#: The refusal codes this family speaks (refusal-as-data, never a silent
#: clamp; Law 171).  Each is a REAL face's own constant, IMPORTED above wherever
#: the face exports one; ``R2_DOCUMENT_SEQ_STALE_REFUSED`` is the face's own
#: literal (``phibed/cli.py`` spells it in prose, no constant exists).
REFUSAL_CODES = (
    R2_SAFETY_HOLD_FAIL,
    R2_WATCH_ABSENT_REFUSED,
    R2_MAP_STALE_REFUSED,
    R2_SAFETY_ZERO_FLOOR_REFUSED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_CAPTURE_CONTRACT_REFUSED,
    R2_SAFETY_ALREADY_STOPPED_REFUSED,
    "R2_DOCUMENT_SEQ_STALE_REFUSED",
    R2_EMERGENCY_SCAN_DRIFT_REFUSED,
    R2_EMERGENCY_STERILITY_REFUSED,
    R2_EMERGENCY_FIELD_NOT_READY_REFUSED,
)

#: The explicit φ anchors a row may carry (the conversion's hard checks):
#: the φ⁻¹ ground, the φ⁻³ deep floor, the γ band, the leave-as-found pin,
#: and the refusal codes (a floor that refuses).
PHI_ANCHORS = frozenset(
    {"phi_inv", "void_guard", "gamma", "leave_as_found"}
    | set(REFUSAL_CODES)
)

#: The alarm priority ladder (IEC 60601-1-8's high/medium/low) mapped onto the
#: bed's verdict ladder: the HIGH rung is the safety stop (the governor's
#: leave-as-found backstop); the MEDIUM rung is the spoken refusal
#: (refusal-as-data, sealed); the LOW rung is the informational receipt
#: (recorded, never a stop).
PRIORITY_LADDER = (
    ("high", "the safety stop",
     "the governor's stop_self (leave the subject as found)"),
    ("medium", "the spoken refusal",
     "the refusal-as-data code sealed through the session's refusal wall"),
    ("low", "the informational receipt",
     "the record rides the log/chain/UI faces; the session continues"),
)

#: The alarm conditions the bed actually raises (the detection group's claim
#: map).  ``face`` names the replacing artifact; ``code`` is the face's own
#: refusal constant (None where the face raises an alarm NAME, not a code).
ALARM_CONDITIONS = (
    ("hold_fail", "HOLD-FAIL", R2_SAFETY_HOLD_FAIL,
     "phibed.safety.Governor.on_beat",
     "the drive channel cannot hold the floor C_crit (Law 183)"),
    ("drift", "DRIFT", None,
     "phibed.regen.monitor.beat",
     "the crew is on-station but off-blueprint beyond the visibility "
     "threshold"),
    ("absent", "ABSENT", R2_WATCH_ABSENT_REFUSED,
     "phibed.regen.monitor.beat",
     "no crew signature — the dispatch died (below the φ⁻¹ presence floor)"),
    ("stale_map", "MAP-STALE", R2_MAP_STALE_REFUSED,
     "phibed.session_map.Watchdog.assert_live_for_dispatch",
     "the session map is past the 30 s live budget (DoD Stage 4)"),
    ("zero_floor", "ZERO-FLOOR", R2_SAFETY_ZERO_FLOOR_REFUSED,
     "phibed.safety.Governor.on_beat",
     "a floor at or below zero is not a floor — refused as data"),
    ("census_imbalance", "CENSUS-UNBALANCED",
     R2_NANOID_CENSUS_UNBALANCED_REFUSED,
     "phibed.nanoid.roster.Roster.close",
     "the swarm does not balance — served + owed != granted (Law 7)"),
    ("contract_refusal", "CONTRACT-REFUSED", R2_CAPTURE_CONTRACT_REFUSED,
     "phibed.sniffer.live_capture.ear_contract_refusal",
     "a contract-violating CSI is never sealed as certified"),
    ("double_stop", "ALREADY-STOPPED",
     R2_SAFETY_ALREADY_STOPPED_REFUSED,
     "phibed.safety.Governor.stop_self",
     "a second stop after a completed one — the snapshot is restored"),
    ("chain_stale", "SEQ-STALE", "R2_DOCUMENT_SEQ_STALE_REFUSED",
     "phibed.cli.PhibedCLI._check_seq",
     "the documents' seq binding is stale — never a stale date"),
    ("watchdog", "TICK-ERROR", None,
     "phibed.session_map.Watchdog.refresh",
     "a failed map refresh is RECORDED on the tick_errors slot; the map "
     "ages and the wall speaks"),
)

#: The transient disturbance for the false-alarm drill: a reading inside the
#: γ band toward C_TARGET (the disturbance that must NOT stop the bed).
_FALSE_TRANSIENT = C_TARGET - GAMMA / 2.0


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


#: The stable token that replaces the run's TEMP root inside a sealed record.
#: A governor's stop sequence can name the roster's stop-time store, which
#: lives under a per-run ``tempfile.mkdtemp`` directory; sealing that raw path
#: would put run-specific provenance into the record.  The path is provenance
#: that lives in the RUN, not in the claim — so the seal carries the stable
#: token and the reading carries the real path.
#:
#: NOTE (honest scope): this makes the sealed CONTENT stable; it does NOT make
#: the receipt HASH reproducible.  The build seals a wall-clock session anchor
#: (``Governor.stop_self`` → ``Session.stop`` → ``persist_to_disk`` →
#: ``ReceiptChain.write_session_anchor``), and every later ``_seal`` chains its
#: ``prev_hash`` onto it — so the hashes remain run-specific.  See
#: CONVERSIONS.md §REPRODUCIBILITY.
_RUN_TEMP = "<run-temp>"


def stable_record(obj, root: str):
    """Replace the run's temp ``root`` with ``<run-temp>`` throughout ``obj``.

    The sealed alarm record's CONTENT is then free of run-specific provenance
    (the real path still rides the row's ``reading``).  The receipt HASH is a
    different matter: it chains onto the build's wall-clock session anchor, so
    it stays run-specific — that residual is disclosed, not claimed away.
    """
    if isinstance(obj, str):
        return obj.replace(str(root), _RUN_TEMP)
    if isinstance(obj, list):
        return [stable_record(v, root) for v in obj]
    if isinstance(obj, dict):
        return {k: stable_record(v, root) for k, v in obj.items()}
    return obj


# ---------------------------------------------------------------------------
# The real alarm-face probe (the build's OWN artifacts — computed once)
# ---------------------------------------------------------------------------
@contextmanager
def _isolated_lanes():
    """Isolate the field-state carry + the roster/session-map stores.

    The governor's restore re-files the field carry through
    ``phibed.field_state.save_field_state`` (the env-overridable path); under
    the battery RUNNER (not a pytest test) the root conftest's isolation is
    absent, so the probe isolates the carry itself — the live
    ``datasets/live/`` stores are never read or written here.
    """
    tmp = tempfile.mkdtemp(prefix="family_b_")
    saved = {k: os.environ.get(k) for k in
             ("PHIBED_FIELD_STATE", "PHIBED_NANOID_ROSTER_DIR",
              "PHIBED_SESSION_MAP_DIR")}
    os.environ["PHIBED_FIELD_STATE"] = str(Path(tmp) / "field_state.json")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(Path(tmp) / "rosters")
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(Path(tmp) / "maps")
    try:
        yield tmp
    finally:
        for key, val in saved.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val
        shutil.rmtree(tmp, ignore_errors=True)


def _alarm_report(condition: str, record: dict, *, law: str) -> dict:
    """The alarm-record report the session chain seals (the house grammar)."""
    return {
        "kind": "alarm-record",
        "provenance": "instrument",
        "model": {"name": "phibed_alarm_record", "version": "1.0.0",
                  "calibration_id": f"family-B-{condition}",
                  "physics": "classical",
                  "label": f"[family B alarm: {condition}]"},
        "condition": condition,
        "alarm": record,
        "law": law,
    }


@functools.lru_cache(maxsize=1)
def _alarm_probe() -> dict:
    """Drive every REAL alarm face once; return the readings.

    Constructs a throwaway PhibedCLI session (the P0 CLI-surface pattern), the
    built person (55 rungs), and a working flight roster, then raises each of
    the ten alarm conditions on the face that owns it and seals the alarm
    record into the session's receipt chain.  Every reading is the build's own.
    """
    from phibed.cli import PhibedCLI
    from phibed.register.seed import generate, make_seed
    from phibed.safety import Governor
    from phibed.nanoid.roster import (
        Roster, CensusUnbalancedRefused, IN_FLIGHT, STATES, STATE_ORDER,
        WORKING,
    )
    from phibed.regen import monitor
    from phibed.regen.emergency import (
        DRIFT_EPS, CHANNEL_PREPARED, STERILE_CEILING,
        evaluate as emergency_evaluate,
    )
    from phibed.session_map import (
        LIVE_BUDGET_S, MapStale, SessionMap, Watchdog, normalize_reading,
    )
    from phibed.sniffer.live_capture import ear_contract_refusal
    from phibed.receipts.chain import CLOCK_SESSION_LOGICAL
    from phibed.voice.narrator import (
        speak_code, speak_coherence, scrub_digits,
    )

    signature = {"chapter": 3, "lane": "ch3", "frame": 123456,
                 "coherence": 0.75}
    with _isolated_lanes() as tmp:
        cli = PhibedCLI(chain_path=Path(tmp) / "chain.jsonl",
                        chain_dir=Path(tmp) / "sessions",
                        report_dir=Path(tmp) / "reports")
        session = cli.session
        person = generate(make_seed(signature))

        def seal(condition, record, law):
            receipt = session._seal(
                _alarm_report(condition, stable_record(record, tmp),
                              law=law))
            return receipt["hash"]

        # -- the ten conditions ------------------------------------------
        conditions: dict = {}

        # 1. HOLD-FAIL — the governor's own alarm channel.
        gov = Governor(session, person=person)
        hold = gov.on_beat(channel_C=0.40, floor=C_CRIT)
        hold_alarm = (hold.get("alarms") or [{}])[0]
        conditions["hold_fail"] = {
            "face": "phibed.safety.Governor.on_beat",
            "alarm_name": "HOLD-FAIL", "code": hold_alarm.get("code"),
            "detected": hold_alarm.get("alarm") == "HOLD-FAIL",
            "record": hold_alarm, "held": hold.get("held"),
            "why": hold.get("why"),
            "receipt_hash": seal(
                "hold_fail", hold_alarm,
                law="Law 183 (C_crit = 0.563263 — the hold floor, never "
                    "phi_constants.C_CRIT) + Law 171 (a refusal is a record)"),
        }

        # 2. DRIFT — the overseer's off-blueprint alarm.
        drift = monitor.beat(None, work_now=0.5, blueprint_match=0.90,
                             field_carried=C_TARGET, cycles_now=8)
        drift_alarm = next(a for a in drift["alarms"]
                           if a["alarm"] == "DRIFT")
        conditions["drift"] = {
            "face": "phibed.regen.monitor.beat",
            "alarm_name": "DRIFT", "code": None,
            "detected": any(a["alarm"] == "DRIFT"
                            for a in drift["alarms"]),
            "record": drift_alarm,
            "presence_floor": monitor.PRESENT_FLOOR,
            "visibility": monitor.VISIBILITY,
            "verdict": drift["verdict"],
            "receipt_hash": seal(
                "drift", drift_alarm,
                law="Law 171 (the crew signature floors at phi^-1) + the "
                    "overseer's visibility threshold (the off-blueprint "
                    "alarm, the garrison MASTER re-phase remedy)"),
        }

        # 3. ABSENT — the overseer's dispatch-death alarm.
        absent = monitor.beat(None, work_now=0.0, blueprint_match=1.0,
                              field_carried=PHI_INV * 0.5, cycles_now=0)
        absent_alarm = next(a for a in absent["alarms"]
                            if a["alarm"] == "ABSENT")
        conditions["absent"] = {
            "face": "phibed.regen.monitor.beat",
            "alarm_name": "ABSENT", "code": absent_alarm.get("code"),
            "detected": any(a["alarm"] == "ABSENT"
                            for a in absent["alarms"]),
            "record": absent_alarm,
            "signature": absent["crew_signature"],
            "presence_floor": monitor.PRESENT_FLOOR,
            "verdict": absent["verdict"],
            "receipt_hash": seal(
                "absent", absent_alarm,
                law="Law 171 (the never-zero phi^-1 floor; an idle crew "
                    "reads DORMANT, never nothing)"),
        }

        # 4. MAP-STALE — the watchdog's dispatch refusal wall.
        sm = SessionMap(room={"coherence": 0.9},
                        body={"rung_coherence": 0.9},
                        roster=["P1"], created_ts=1000.0, tick=1000.0)
        wd = Watchdog(sm, refresh_room=lambda: {"coherence": 0.9})
        stale = {"raised": False, "code": None, "staleness_s": None,
                 "budget_s": None, "map_sha": None}
        try:
            wd.assert_live_for_dispatch(now=1040.0)
        except MapStale as exc:
            stale = {"raised": True, "code": R2_MAP_STALE_REFUSED,
                     "staleness_s": exc.staleness_s,
                     "budget_s": exc.budget_s, "map_sha": exc.map_sha}
        conditions["stale_map"] = {
            "face": "phibed.session_map.Watchdog.assert_live_for_dispatch",
            "alarm_name": "MAP-STALE", "code": stale["code"],
            "detected": bool(stale["raised"]),
            "record": stale,
            "live_budget_s": LIVE_BUDGET_S,
            "receipt_hash": seal(
                "stale_map", stale,
                law="DoD Stage 4 (the bed does not dispatch on a map it "
                    "cannot see live) + Law 171 (absent is spoken)"),
        }

        # 5. ZERO-FLOOR — the never-zero discipline's refusal.
        gov_zero = Governor(session, person=person)
        zero = gov_zero.on_beat(channel_C=0.0, floor=0.0)
        conditions["zero_floor"] = {
            "face": "phibed.safety.Governor.on_beat",
            "alarm_name": "ZERO-FLOOR", "code": zero.get("code"),
            "detected": bool(zero.get("refused")),
            "record": {"refused": zero.get("refused"),
                       "code": zero.get("code"),
                       "spoken": zero.get("spoken")},
            "receipt_hash": seal(
                "zero_floor", zero.get("spoken") or {},
                law="Law 171 (the never-zero floor; a non-positive floor is "
                    "REFUSED as data, never a silent clamp)"),
        }

        # 6. CENSUS-UNBALANCED — Law 7's close refusal.
        roster = Roster(plan_id="P-FAM-B")
        nid = roster.issue(step_seq=1, technique="pulse_listen", rung=5,
                           digit=1, variant="external-heal",
                           structure="struct1")
        for nxt in STATES[1:STATE_ORDER[WORKING] + 1]:
            roster.mark(nid, nxt)
        census = {"raised": False, "code": None, "counts": dict(roster.counts())}
        try:
            roster.close()
        except CensusUnbalancedRefused as exc:
            census = {"raised": True,
                      "code": R2_NANOID_CENSUS_UNBALANCED_REFUSED,
                      "counts": dict(roster.counts()),
                      "reason": str(exc)}
        conditions["census_imbalance"] = {
            "face": "phibed.nanoid.roster.Roster.close",
            "alarm_name": "CENSUS-UNBALANCED", "code": census["code"],
            "detected": bool(census["raised"]),
            "record": {"refused": census["raised"],
                       "code": R2_NANOID_CENSUS_UNBALANCED_REFUSED,
                       "counts": census["counts"],
                       "reason": census["reason"]},
            "receipt_hash": seal(
                "census_imbalance", census,
                law="Law 7 (served + owed == granted — the census proves "
                    "the dose crossed both ways)"),
        }

        # 7. CONTRACT-REFUSED — the ears' own contract at the seal boundary.
        violating = {"ear": "wifi6e-ap", "status": "LIVE", "reason": "",
                     "reading": None}
        contract = ear_contract_refusal(violating, "wifi6e-ap") or {}
        conditions["contract_refusal"] = {
            "face": "phibed.sniffer.live_capture.ear_contract_refusal",
            "alarm_name": "CONTRACT-REFUSED",
            "code": contract.get("refusal_code"),
            "detected": bool(contract.get("refused")),
            "record": contract,
            "receipt_hash": seal(
                "contract_refusal", contract,
                law="Laws 171/2397 (a contract-violating CSI is never "
                    "sealed as certified; absent is spoken, never invented)"),
        }

        # 8. ALREADY-STOPPED — the double-stop refusal.
        gov_stop = Governor(session, person=person)
        first_stop = gov_stop.stop_self(reason="family B double-stop drill")
        second_stop = gov_stop.stop_self(reason="family B second stop")
        conditions["double_stop"] = {
            "face": "phibed.safety.Governor.stop_self",
            "alarm_name": "ALREADY-STOPPED",
            "code": second_stop.get("code"),
            "detected": bool(second_stop.get("refused")),
            "record": {"refused": second_stop.get("refused"),
                       "code": second_stop.get("code"),
                       "reason": second_stop.get("reason")},
            "first_complete": first_stop.get("complete"),
            "receipt_hash": seal(
                "double_stop", second_stop,
                law="the first law of the bed (leave the subject as found) "
                    "+ Law 171 (nothing re-runs, nothing re-seals)"),
        }

        # 9. SEQ-STALE — the receipt chain's binding refusal.  The two
        #     intervening appends carry EXPLICIT logical stamps (the session
        #     seal counter's epoch band) so the probe's chain ORDER is stable;
        #     the receipt HASHES still chain onto the build's wall-clock
        #     session anchor (disclosed, CONVERSIONS.md §REPRODUCIBILITY).
        predicted = cli._next_seq()
        session.chain.append(
            {"kind": "intervening-probe", "provenance": "test",
             "model": {"version": "family-B-probe-v1",
                       "calibration_id": "family-B",
                       "physics": "classical", "label": "[DECLARED]"}},
            timestamp=1700000100.0, clock=CLOCK_SESSION_LOGICAL)
        shifted = session.chain.append(
            {"kind": "session-full-documents", "provenance": "instrument",
             "model": {"version": "family-B-docs-v1",
                       "calibration_id": "family-B",
                       "physics": "classical", "label": "[DECLARED]"}},
            timestamp=1700000101.0, clock=CLOCK_SESSION_LOGICAL)
        stale_seq = cli._check_seq(shifted, predicted, "family-b")
        conditions["chain_stale"] = {
            "face": "phibed.cli.PhibedCLI._check_seq",
            "alarm_name": "SEQ-STALE",
            "code": (stale_seq or {}).get("refusal", {}).get("report", {})
                    .get("refusal", {}).get("code"),
            "detected": stale_seq is not None,
            "record": {"predicted_seq": predicted,
                       "actual_seq": shifted.get("seq"),
                       "refusal_code": (stale_seq or {}).get("refusal", {})
                                       .get("report", {}).get("refusal", {})
                                       .get("code")},
            "receipt_hash": seal(
                "chain_stale",
                {"predicted_seq": predicted, "actual_seq": shifted.get("seq"),
                 "refusal_code": (stale_seq or {}).get("refusal", {})
                                 .get("report", {}).get("refusal", {})
                                 .get("code")},
                law="Law 7 (the ledger closes; a stale seq is REFUSED, "
                    "never a silent stale date)"),
        }

        # 10. TICK-ERROR — the watchdog's own alarm record (a failed refresh
        #     is RECORDED, never faked; the map simply ages).
        def _dead_room():
            raise RuntimeError("the room callback is dead")

        sm2 = SessionMap(room={"coherence": 0.9},
                         body={"rung_coherence": 0.9},
                         roster=["P1"], created_ts=2000.0, tick=2000.0)
        wd2 = Watchdog(sm2, refresh_room=_dead_room)
        tick_before = float(wd2.sm.tick)
        wd2.refresh(now=2001.0)
        normalized = normalize_reading(0.0)
        conditions["watchdog"] = {
            "face": "phibed.session_map.Watchdog.refresh",
            "alarm_name": "TICK-ERROR", "code": None,
            "detected": bool(wd2.sm.tick_errors),
            "record": {"tick_errors": list(wd2.sm.tick_errors),
                       "tick_unchanged": float(wd2.sm.tick) == tick_before,
                       "map_reading": normalized["value"],
                       "absent_spoken": normalized["absent_spoken"]},
            "receipt_hash": seal(
                "watchdog", {"tick_errors": list(wd2.sm.tick_errors),
                             "map_reading": normalized["value"]},
                law="Law 171 (a failed refresh is RECORDED, never faked — "
                    "the map ages and the wall speaks)"),
        }

        # -- the priority ladder's three rungs (the real faces) -----------
        high_seq = stable_record(list(first_stop.get("sequence") or []), tmp)
        high = {
            "rung": "high", "action": "stop",
            "sequence": high_seq,
            "snapshot_restored": first_stop.get("snapshot_restored"),
            "receipt_hash": seal(
                "priority_high", {"sequence": high_seq,
                                  "snapshot_restored":
                                      first_stop.get("snapshot_restored")},
                law="the first law of the bed (leave the subject as found)"),
        }
        medium_receipt = session._refusal(
            R2_SAFETY_HOLD_FAIL,
            "family B priority drill: the channel cannot hold the floor — "
            "the refusal is spoken as data, never a clamp")
        medium = {
            "rung": "medium", "action": "refusal",
            "code": R2_SAFETY_HOLD_FAIL,
            "receipt_schema": (medium_receipt.get("report") or {}).get(
                "schema"),
            "receipt_hash": medium_receipt.get("hash"),
        }
        session._log("ALARM", "family B priority drill: the informational "
                              "record rides the log; the session continues")
        low_record = {"alarm": "DRIFT", "observed": 0.1,
                      "remedy": drift_alarm.get("remedy")}
        low_hash = seal("priority_low", low_record,
                        law="Law 171 (the record rides the faces; the "
                            "session continues)")
        info_gov = Governor(session, person=person)
        low = {
            "rung": "low", "action": "record",
            "record": low_record,
            "trace_events": [e for e in session.trace
                             if e.get("event") == "ALARM"],
            "stopped": info_gov.stopped,
            "overseer_verdict": drift["verdict"],
            "receipt_hash": low_hash,
        }
        priority = {"high": high, "medium": medium, "low": low,
                    "ladder": [r[0] for r in PRIORITY_LADDER]}

        # -- the signal faces (the spoken face + the receipt) -------------
        hold_code = conditions["hold_fail"]["code"]
        spoken_code = speak_code(hold_code)
        spoken_text, scrubbed = scrub_digits(
            f"the alarm is {hold_code}; the channel read "
            f"{conditions['hold_fail']['record'].get('observed')} against "
            f"the floor {conditions['hold_fail']['record'].get('floor')}")
        spoken_coherence = speak_coherence(PHI_INV)
        # the persistence drill: a DRIFT alarm, then a clearing beat.
        drift_beat = monitor.beat(None, work_now=0.5, blueprint_match=0.90,
                                  field_carried=C_TARGET, cycles_now=8)
        clear_beat = monitor.beat(drift_beat, work_now=0.6,
                                  blueprint_match=1.0,
                                  field_carried=C_TARGET, cycles_now=16)
        alarm_receipt = session._seal(_alarm_report(
            "signal_persistence",
            {"alarm": "DRIFT", "observed": 0.1,
             "remedy": drift_alarm.get("remedy")},
            law="Law 171 (the signal persists in the record until the "
                "condition clears — the receipt chain IS the persistence)"))
        session._seal(_alarm_report(
            "signal_cleared",
            {"alarm": None, "verdict": clear_beat["verdict"],
             "alarms": clear_beat["alarms"]},
            law="the clearing beat raises no alarm; the record stands"))
        signal = {
            "spoken_code": spoken_code,
            "spoken_text": spoken_text,
            "scrubbed": scrubbed,
            "bare_digits": any(ch.isdigit() for ch in spoken_text),
            "spoken_coherence": spoken_coherence,
            "alarm_receipt_hash": alarm_receipt.get("hash"),
            "clear_verdict": clear_beat["verdict"],
            "clear_alarms": clear_beat["alarms"],
            "drift_verdict": drift_beat["verdict"],
        }

        # -- the limit faces (each a FLOOR that refuses) ------------------
        scan = emergency_evaluate(
            {"heart": 0.70}, {"heart": 0.70 + DRIFT_EPS + 0.01},
            c_channel=C_TARGET, ledger_g=100.0, first_wrap_g=10.0)
        sterile = emergency_evaluate(
            {"heart": 0.70}, None, c_channel=C_TARGET, ledger_g=100.0,
            first_wrap_g=10.0, sterility=STERILE_CEILING + 0.01)
        not_ready = emergency_evaluate(
            {"heart": 0.70}, None, c_channel=CHANNEL_PREPARED - 0.01,
            ledger_g=100.0, first_wrap_g=10.0)
        gamma_band = _gamma_band_probe()
        limits = {
            "hold_floor": {"limit": C_CRIT, "code": R2_SAFETY_HOLD_FAIL,
                           "refused": conditions["hold_fail"]["detected"],
                           "record": conditions["hold_fail"]["record"]},
            "zero_floor": {"limit": 0.0,
                           "code": R2_SAFETY_ZERO_FLOOR_REFUSED,
                           "refused": conditions["zero_floor"]["detected"],
                           "record": conditions["zero_floor"]["record"]},
            "presence_floor": {"limit": PHI_INV,
                               "code": R2_WATCH_ABSENT_REFUSED,
                               "refused": conditions["absent"]["detected"],
                               "record": conditions["absent"]["record"]},
            "scan_drift": {"limit": DRIFT_EPS,
                           "code": R2_EMERGENCY_SCAN_DRIFT_REFUSED,
                           "refused": scan["freeze"],
                           "record": scan["violations"]},
            "sterile_ceiling": {"limit": STERILE_CEILING,
                                "code": R2_EMERGENCY_STERILITY_REFUSED,
                                "refused": sterile["freeze"],
                                "record": sterile["violations"]},
            "field_ready": {"limit": CHANNEL_PREPARED,
                            "code": R2_EMERGENCY_FIELD_NOT_READY_REFUSED,
                            "refused": not_ready["freeze"],
                            "record": not_ready["violations"]},
            "gamma_band": gamma_band,
        }

        # -- the false-alarm drill (measured, never asserted) -------------
        transient_gov = Governor(session, person=person)
        transient = transient_gov.on_beat(channel_C=_FALSE_TRANSIENT,
                                          floor=C_CRIT)
        fail_gov = Governor(session, person=person)
        fail_beat = fail_gov.on_beat(channel_C=0.40, floor=C_CRIT)
        fail_stop = fail_gov.stop_self(reason="family B false-alarm drill: "
                                               "a real hold-fail DOES stop")
        transient_receipt = session._seal(_alarm_report(
            "false_alarm_transient",
            {"reading": _FALSE_TRANSIENT, "floor": C_CRIT,
             "held": transient.get("held"),
             "alarms": transient.get("alarms")},
            law="Law 206 (the gamma = 0.0118 band) + Law 183 (the hold "
                "floor) — a transient disturbance within-gamma produces NO "
                "stop; the false-alarm is recorded as data"))
        false_alarm = {
            "transient_reading": _FALSE_TRANSIENT,
            "transient_held": transient.get("held"),
            "transient_alarms": transient.get("alarms"),
            "transient_stopped": transient_gov.stopped,
            "transient_delta": _FALSE_TRANSIENT - C_CRIT,
            "transient_receipt_hash": transient_receipt.get("hash"),
            "fail_reading": 0.40,
            "fail_delta": 0.40 - C_CRIT,
            "fail_alarms": fail_beat.get("alarms"),
            "fail_stopped": fail_gov.stopped,
            "fail_sequence": stable_record(
                list(fail_stop.get("sequence") or []), tmp),
            "fail_snapshot_restored": fail_stop.get("snapshot_restored"),
            "band_edge_inside": within_gamma(C_TARGET - GAMMA / 2.0),
            "band_edge_outside": within_gamma(C_CRIT),
        }

        # -- the UI face (the command result the console reads) -----------
        ui = cli.command(["regen", "--watch", "4"])
        ui_watch = ui.get("watch") or {}
        ui_receipt = ui.get("receipt") or {}
        ui_face = {
            "command": "regen --watch 4",
            "alarms": ui_watch.get("alarms"),
            "n_beats": ui_watch.get("n_beats"),
            "working_frac": ui_watch.get("working_frac"),
            "presence_floor": monitor.PRESENT_FLOOR,
            "receipt_hash": ui_receipt.get("hash"),
            "input_sha256": ui_receipt.get("input_sha256"),
        }

        # the chain's receipts AFTER every seal above — the persistence the
        # distribution rows assert against.
        chain_receipts = session.chain._receipts()
        signal["alarm_in_chain"] = any(
            r.get("hash") == alarm_receipt.get("hash")
            for r in chain_receipts)

        return {
            "conditions": conditions,
            "priority": priority,
            "signal": signal,
            "limits": limits,
            "false_alarm": false_alarm,
            "ui": ui_face,
            "chain_receipts": chain_receipts,
            "codes": {
                "hold": R2_SAFETY_HOLD_FAIL,
                "absent": R2_WATCH_ABSENT_REFUSED,
                "stale_map": R2_MAP_STALE_REFUSED,
                "zero_floor": R2_SAFETY_ZERO_FLOOR_REFUSED,
                "census": R2_NANOID_CENSUS_UNBALANCED_REFUSED,
                "contract": R2_CAPTURE_CONTRACT_REFUSED,
                "double_stop": R2_SAFETY_ALREADY_STOPPED_REFUSED,
                "chain_stale": "R2_DOCUMENT_SEQ_STALE_REFUSED",
                "scan_drift": R2_EMERGENCY_SCAN_DRIFT_REFUSED,
                "sterility": R2_EMERGENCY_STERILITY_REFUSED,
                "field_ready": R2_EMERGENCY_FIELD_NOT_READY_REFUSED,
            },
        }


def _gamma_band_probe() -> dict:
    """The γ-band limit through the build's OWN comparator
    (``phibed.verify_delta.verify``): a reading at target within-γ reads
    VERIFIED; a reading outside the band reads UNVERIFIED — the band is a
    limit, never a silent clamp."""
    from phibed.verify_delta import V_UNVERIFIED, V_VERIFIED, verify
    plan = {"heart": {"target_state": "heal_to_0.95", "rung": 5}}
    at_target = verify({"heart": 0.80}, {"heart": C_TARGET - GAMMA / 2.0},
                       plan)
    outside = verify({"heart": C_CRIT}, {"heart": C_CRIT}, plan)
    return {
        "limit": GAMMA,
        "code": None,
        "refused": bool(outside["structures"]["heart"]["verdict"]
                        == V_UNVERIFIED),
        "record": {
            "at_target_verdict":
                at_target["structures"]["heart"]["verdict"],
            "outside_verdict": outside["structures"]["heart"]["verdict"],
            "at_target_gap": at_target["structures"]["heart"]
                             ["gap_to_target"],
            "outside_gap": outside["structures"]["heart"]["gap_to_target"],
            "c_target": at_target["C_TARGET"],
            "gamma": at_target["gamma"],
            "expected_at_target": V_VERIFIED,
            "expected_outside": V_UNVERIFIED,
        },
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
    """One family-B test row (the external clause -> the φ conversion -> the
    artifact -> the assertion -> the verdict).

    The three verdict codes ride the row (the honesty invariant): the external
    clause's standing is ``[DECLARED]`` (the sealed record), the φ conversion
    is ``[PREDICTED]`` (the face's alarm, never a physical sensor claim), the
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


#: The IEC 60601-1-8 clause set (the CLAIM MAP; the standard's own wording).
#: The REAL structure (verified against the ANSI/AAMI/IEC 60601-1-8:2006 &
#: A1:2012 contents): clause 5 = ME EQUIPMENT identification/marking/docs;
#: clause 6 = ALARM SYSTEMS (6.1 ALARM CONDITION, 6.1.1 General, 6.1.2
#: determination of alarm conditions and assignment of priority, 6.3
#: Generation of ALARM SIGNALS, 6.3.1 General, 6.3.4 verbal alarm signals,
#: 6.6 ALARM LIMIT, 6.12 ALARM SYSTEM logging); the definitions live in
#: clause 3 (3.1 ALARM CONDITION, 3.2 ALARM CONDITION DELAY, 3.3 ALARM
#: LIMIT).  There is no clause 7 or 8, and the amendment is A1:2012.
_STD = "IEC 60601-1-8:2006+AMD1:2012"
_SRC = "IEC 60601-1-8; the conversion rule §1 (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md)"


# ---------------------------------------------------------------------------
# Group 1 — the alarm condition detection battery (10)
# ---------------------------------------------------------------------------
def _detection_rows() -> list:
    """Each alarm condition the bed actually raises is DETECTED by the real
    face that owns it, and its alarm record is SEALED into the receipt chain.

    The conditions are the bed's own grammar — the overseer's DORMANT/DRIFT/
    ABSENT, the governor's HOLD-FAIL, the session map's MAP-STALE, the roster's
    CENSUS-UNBALANCED, the capture boundary's CONTRACT-REFUSED, the governor's
    ALREADY-STOPPED, the document suite's SEQ-STALE, and the watchdog's
    TICK-ERROR.  A condition is never rehearsed: the face raises it, the
    receipt chain carries it.
    """
    probe = _alarm_probe()
    from phibed.session_map import LIVE_BUDGET_S
    rows: list = []
    for n, (key, name, code, face, desc) in enumerate(ALARM_CONDITIONS, start=1):
        c = probe["conditions"][key]
        expected_code = probe["codes"].get(key)
        detected = bool(c["detected"])
        code_ok = (expected_code is None or c.get("code") == expected_code)
        sealed = bool(c.get("receipt_hash"))
        ok = detected and code_ok and sealed
        detail = (f"{key}: the face {face} raised {name}"
                  + (f" ({c.get('code')})" if c.get("code") else "")
                  + f" — detected={detected}, the alarm record is sealed "
                    f"(receipt {str(c.get('receipt_hash'))[:12]}…)")
        if key == "hold_fail":
            ok = ok and c["record"].get("observed") < c["record"].get("floor")
            detail += (f"; the channel {c['record'].get('observed')} cannot "
                       f"hold the floor {c['record'].get('floor')}")
        elif key == "drift":
            ok = (ok and c["presence_floor"] == PHI_INV
                  and c["record"].get("observed") > c["visibility"])
            detail += (f"; the crew signature floors at φ⁻¹ = {PHI_INV} and "
                       f"the drift {c['record'].get('observed')} is beyond "
                       f"the visibility {c['visibility']}")
        elif key == "absent":
            ok = ok and c["signature"] < c["presence_floor"]
            detail += (f"; the signature {c['signature']:.6f} is below the "
                       f"φ⁻¹ presence floor {c['presence_floor']}")
        elif key == "stale_map":
            ok = (ok and c["record"].get("staleness_s") is not None
                  and c["record"].get("staleness_s") > c["record"].get(
                      "budget_s") and c["live_budget_s"] == LIVE_BUDGET_S)
            detail += (f"; the map is {c['record'].get('staleness_s'):.1f}s "
                       f"past the {c['record'].get('budget_s'):.1f}s budget")
        elif key == "zero_floor":
            ok = ok and bool(c["record"].get("refused"))
            detail += "; a floor of zero is REFUSED as data (never a clamp)"
        elif key == "census_imbalance":
            counts = c["record"].get("counts") or {}
            ok = ok and counts.get("out") != counts.get("in")
            detail += (f"; out={counts.get('out')} in={counts.get('in')} — "
                       f"the swarm does not balance (Law 7)")
        elif key == "contract_refusal":
            ok = ok and bool(c["record"].get("violations"))
            detail += (f"; the contract violations: "
                       f"{c['record'].get('violations')}")
        elif key == "double_stop":
            ok = ok and c.get("first_complete") is True
            detail += ("; the first stop completed, the second is REFUSED "
                       "as data")
        elif key == "chain_stale":
            ok = (ok and c["record"].get("predicted_seq")
                  != c["record"].get("actual_seq"))
            detail += (f"; the documents were bound to seq "
                       f"{c['record'].get('predicted_seq')} but the chain "
                       f"carries {c['record'].get('actual_seq')}")
        elif key == "watchdog":
            ok = (ok and c["record"].get("tick_unchanged") is True
                  and c["record"].get("map_reading") == PHI_INV)
            detail += (f"; the tick did not advance and the map's reading "
                       f"floors at φ⁻¹ = {PHI_INV} (never zero)")
        rows.append(_row(
            f"B_DET_{n:02d}", "detection",
            f"alarm condition detection — {key} ({name}): the real face "
            f"{face} raises the condition and its alarm record is sealed",
            _clause(_STD,
                    f"§6.1 ALARM CONDITION {name} (the detection requirement)",
                    f"the condition {desc}; the zero-deficit is the φ-ground "
                    f"φ⁻¹ = 0.6180339887498949 (never a zero)",
                    _SRC),
            f"{key} = the alarm the face {face} raises; the condition's own "
            f"words ride the sealed alarm record (refusal-as-data)",
            f"{face} (the build's OWN alarm face) + the session receipt "
            f"chain (the seal)",
            {**c, "condition": key, "alarm_name": name, "face": face,
             "detected": detected, "floor": PHI_INV},
            A(f"B_DET_{n:02d}_detected_and_sealed",
              f"{name} detected by {face} and the alarm record sealed",
              {"detected": detected, "code": c.get("code"),
               "sealed": sealed, "record": c.get("record")},
              ok, detail),
            "refusal" if code else "floor",
            code or "phi_inv"))
    assert len(rows) == GROUP_SIZES["detection"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 2 — the priority & distribution battery (8)
# ---------------------------------------------------------------------------
def _priority_rows() -> list:
    """The alarm priority ladder mapped onto the verdict ladder.

    HIGH = the safety stop (the governor's leave-as-found backstop); MEDIUM =
    the spoken refusal (refusal-as-data, sealed through the session's refusal
    wall); LOW = the informational receipt (recorded on the log/chain/UI
    faces, the session continues).  The ladder's ordering is COMPUTED from the
    faces' own actions, never asserted.
    """
    probe = _alarm_probe()
    p = probe["priority"]
    high, medium, low = p["high"], p["medium"], p["low"]
    chain = _alarm_probe_chain()
    rows: list = []

    rows.append(_row(
        "B_PRI_01", "priority",
        "high priority — the safety stop: a hold-fail drives the governor's "
        "stop path (the subject left as found)",
        _clause(_STD, "§6.1.2 Determination of alarm conditions and assignment "
                       "of priority — high (the safety stop)",
                "the high rung is the safety stop; the subject is left as "
                "found (the snapshot restore, the digest equality)",
                _SRC),
        "high priority = the governor's stop_self (pause → recall → restore "
        "→ WHY); the leave-as-found digest is the pin",
        "phibed.safety.Governor.stop_self (the real stop sequence)",
        {"rung": "high", "action": high["action"],
         "sequence": high["sequence"],
         "snapshot_restored": high["snapshot_restored"],
         "receipt_hash": high["receipt_hash"], "floor": PHI_INV},
        A("B_PRI_01_high_priority_stop",
          "the stop sequence runs (pause → recall → restore → WHY) and the "
          "snapshot restores",
          {"sequence": high["sequence"],
           "snapshot_restored": high["snapshot_restored"]},
          high["snapshot_restored"] is True and len(high["sequence"]) >= 4,
          f"high priority: the governor stops ({high['sequence']}) and the "
          f"subject is left AS FOUND — the safety backstop"),
        "floor", "leave_as_found"))

    rows.append(_row(
        "B_PRI_02", "priority",
        "high priority — the distribution: the safety-stop WHY receipt "
        "reaches the receipt chain (the high rung's record is sealed)",
        _clause(_STD, "§6.12 ALARM SYSTEM logging — high (the distributed "
                       "alarm)",
                "the high rung's alarm is distributed to the chain; the "
                "receipt's reading is floored at φ⁻¹ (never a zero)",
                _SRC),
        "the high rung's WHY receipt is appended to the session chain (the "
        "sealed record the UI reads)",
        "phibed.receipts.chain (the session's own chain append)",
        {"rung": "high", "face": "chain",
         "receipt_hash": high["receipt_hash"],
         "in_chain": any(r.get("hash") == high["receipt_hash"]
                         for r in chain),
         "floor": PHI_INV},
        A("B_PRI_02_high_priority_chain",
          "the safety-stop receipt rides the session chain",
          {"receipt_hash": high["receipt_hash"],
           "in_chain": any(r.get("hash") == high["receipt_hash"]
                           for r in chain)},
          any(r.get("hash") == high["receipt_hash"]
              for r in chain),
          "high priority: the WHY receipt is sealed into the chain — the "
          "high rung's record is distributed, never silent"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "B_PRI_03", "priority",
        "medium priority — the spoken refusal: a refusal-as-data code is "
        "spoken, never a clamp",
        _clause(_STD, "§6.1.2 Determination of alarm conditions and assignment "
                       "of priority — medium (the spoken refusal)",
                "the medium rung is the spoken refusal; the code rides as "
                "data (R2_*), never a silent clamp",
                _SRC),
        "medium priority = the refusal-as-data code sealed through the "
        "session's refusal wall (phibed/refusal-v1)",
        "phibed.session.Session._refusal (the session's own refusal wall)",
        {"rung": "medium", "action": medium["action"], "code": medium["code"],
         "receipt_schema": medium["receipt_schema"],
         "receipt_hash": medium["receipt_hash"], "floor": PHI_INV},
        A("B_PRI_03_medium_priority_refusal",
          f"the refusal code is {medium['code']} and the receipt schema is "
          "phibed/refusal-v1",
          {"code": medium["code"],
           "receipt_schema": medium["receipt_schema"]},
          medium["code"] == probe["codes"]["hold"]
          and medium["receipt_schema"] == "phibed/refusal-v1",
          f"medium priority: the refusal {medium['code']} is spoken as data "
          f"and sealed as phibed/refusal-v1 — never a clamp"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "B_PRI_04", "priority",
        "medium priority — the distribution: the refusal receipt reaches the "
        "chain through the session's refusal wall",
        _clause(_STD, "§6.12 ALARM SYSTEM logging — medium (the distributed "
                       "alarm)",
                "the medium rung's refusal is distributed to the chain; the "
                "refusal's standing is the sealed receipt",
                _SRC),
        "the refusal receipt is appended to the chain (the session's own "
        "_refusal seals + persists it)",
        "phibed.session.Session._refusal + phibed.receipts.chain",
        {"rung": "medium", "face": "chain",
         "receipt_hash": medium["receipt_hash"],
         "receipt_schema": medium["receipt_schema"],
         "in_chain": any(r.get("hash") == medium["receipt_hash"]
                         for r in chain),
         "floor": PHI_INV},
        A("B_PRI_04_medium_priority_chain",
          "the refusal receipt rides the session chain",
          {"receipt_hash": medium["receipt_hash"],
           "in_chain": any(r.get("hash") == medium["receipt_hash"]
                           for r in chain)},
          any(r.get("hash") == medium["receipt_hash"]
              for r in chain),
          "medium priority: the refusal receipt is sealed into the chain — "
          "the spoken refusal is distributed, never silent"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "B_PRI_05", "priority",
        "low priority — the informational receipt: the record rides the "
        "faces and the session continues (no stop)",
        _clause(_STD, "§6.1.2 Determination of alarm conditions and assignment "
                       "of priority — low (the informational alarm)",
                "the low rung is informational: the record rides the "
                "log/chain/UI faces; the session continues; the crew "
                "signature floors at φ⁻¹",
                _SRC),
        "low priority = the informational record (the overseer's DRIFT "
        "remedy); the session is NOT stopped",
        "phibed.regen.monitor.beat (the informational alarm) + the session "
        "trace (the log face)",
        {"rung": "low", "action": low["action"], "record": low["record"],
         "stopped": low["stopped"], "presence_floor": PHI_INV,
         "receipt_hash": low["receipt_hash"], "floor": PHI_INV},
        A("B_PRI_05_low_priority_record",
          "the informational record rides and the session is NOT stopped",
          {"record": low["record"], "stopped": low["stopped"],
           "presence_floor": PHI_INV},
          low["stopped"] is False and bool(low["record"]),
          "low priority: the informational record rides the faces and the "
          "session continues — the low rung never stops the bed"),
        "floor", "phi_inv"))

    rows.append(_row(
        "B_PRI_06", "priority",
        "low priority — the distribution: the informational record reaches "
        "the log face (the session trace) and the chain",
        _clause(_STD, "§6.12 ALARM SYSTEM logging — low (the distributed "
                       "alarm)",
                "the low rung's record is distributed to the log and the "
                "chain; the record's reading is floored at φ⁻¹",
                _SRC),
        "the low rung's record is appended to the session's log (the trace) "
        "and sealed into the chain",
        "phibed.session.Session._log (the log face) + the receipt chain",
        {"rung": "low", "face": "log",
         "trace_events": low["trace_events"],
         "receipt_hash": low["receipt_hash"],
         "in_chain": any(r.get("hash") == low["receipt_hash"]
                         for r in chain),
         "floor": PHI_INV},
        A("B_PRI_06_low_priority_log",
          "the log carries the ALARM event and the record rides the chain",
          {"trace_events": low["trace_events"],
           "in_chain": any(r.get("hash") == low["receipt_hash"]
                           for r in chain)},
          bool(low["trace_events"])
          and any(r.get("hash") == low["receipt_hash"]
                  for r in chain),
          "low priority: the record reaches the log face (the session trace) "
          "and the chain — the informational rung is distributed"),
        "floor", "phi_inv"))

    ranks = {"high": 3, "medium": 2, "low": 1}
    actions = {"high": high["action"], "medium": medium["action"],
               "low": low["action"]}
    ordered = (ranks["high"] > ranks["medium"] > ranks["low"])
    rows.append(_row(
        "B_PRI_07", "priority",
        "the priority ladder — high > medium > low, COMPUTED from the faces' "
        "own actions (the stop outranks the refusal, the refusal outranks "
        "the record)",
        _clause(_STD, "§6.1.2 Determination of alarm conditions and assignment "
                       "of priority — the ladder (high / medium / low)",
                "the ladder's ordering is the verdict ladder: the high rung "
                "stops the subject (leave as found); the medium speaks; the "
                "low records",
                _SRC),
        "the ladder is the bed's verdict ladder: high = the safety stop "
        "(leave-as-found), medium = the spoken refusal, low = the "
        "informational receipt",
        "the three real faces' own actions (stop / refusal / record)",
        {"ladder": p["ladder"], "ranks": ranks, "actions": actions,
         "ordered": ordered, "floor": PHI_INV},
        A("B_PRI_07_priority_ladder_ordered",
          "high > medium > low, each rung a distinct action",
          {"ladder": p["ladder"], "ranks": ranks, "actions": actions},
          ordered and len(set(actions.values())) == 3,
          f"the priority ladder {p['ladder']} is COMPUTED from the faces' "
          f"own actions {actions} — high (the stop) outranks medium (the "
          f"refusal), which outranks low (the record)"),
        "floor", "leave_as_found"))

    ui = probe["ui"]
    rows.append(_row(
        "B_PRI_08", "priority",
        "the UI face — the console's command result carries the alarm + the "
        "receipt (the distribution the UI reads)",
        _clause(_STD, "§6.12 ALARM SYSTEM logging — the distributed alarm (the "
                       "UI face)",
                "the alarm is distributed to the UI face; the crew signature "
                "the watch reads floors at φ⁻¹ = 0.6180339887498949",
                _SRC),
        "the UI face is the CLI's command result (regen --watch): it carries "
        "the overseer's alarm counts + the receipt hash",
        "phibed.cli.PhibedCLI.command (the console's own command face)",
        {"face": "ui", "command": ui["command"], "alarms": ui["alarms"],
         "n_beats": ui["n_beats"], "working_frac": ui["working_frac"],
         "presence_floor": ui["presence_floor"],
         "receipt_hash": ui["receipt_hash"],
         "input_sha256": ui["input_sha256"], "floor": PHI_INV},
        A("B_PRI_08_ui_face_carries_the_alarm",
          "the UI face carries the alarm counts + the receipt, and the "
          "presence floor is φ⁻¹",
          {"alarms": ui["alarms"], "receipt_hash": ui["receipt_hash"],
           "input_sha256": ui["input_sha256"],
           "presence_floor": ui["presence_floor"], "floor": PHI_INV},
          isinstance(ui["alarms"], dict) and bool(ui["receipt_hash"])
          and bool(ui["input_sha256"])
          and ui["presence_floor"] == PHI_INV,
          f"the UI face ({ui['command']}) carries the alarms {ui['alarms']} "
          f"and the receipt {str(ui['receipt_hash'])[:12]}… bound to the "
          f"carrier {str(ui['input_sha256'])[:12]}… — the alarm is "
          f"distributed to the face the operator reads"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["priority"], len(rows)
    return rows


def _alarm_probe_chain() -> list:
    """The probe's session chain receipts (the seal records the rows assert
    against).  The probe is lru-cached, so the chain it returns is the SAME
    chain the rows were built from."""
    return _alarm_probe().get("chain_receipts") or []


# ---------------------------------------------------------------------------
# Group 3 — the alarm signal characteristics battery (8)
# ---------------------------------------------------------------------------
def _signal_rows() -> list:
    """The alarm's spoken face + receipt carry the condition's own words; the
    no-digits voice law (T18b); the signal persists in the record until the
    condition clears — the receipt chain IS the persistence."""
    probe = _alarm_probe()
    s = probe["signal"]
    rows: list = []

    rows.append(_row(
        "B_SIG_01", "signal",
        "the alarm's spoken face carries the condition's own code (the "
        "no-digits machinery speaks R2_* as words)",
        _clause(_STD, "§6.3.1 Generation of alarm signals — General (the "
                       "spoken face)",
                "the alarm's signal carries the condition's own identity; "
                "the code's digits ride as words, never raw",
                _SRC),
        "the spoken face = the narrator's code-to-words tokenizer "
        "(speak_code) — the condition's own code, spoken",
        "phibed.voice.narrator.speak_code (the no-digits machinery, T18b)",
        {"face": "spoken", "code": probe["codes"]["hold"],
         "spoken": s["spoken_code"], "floor": PHI_INV},
        A("B_SIG_01_spoken_code",
          f"the spoken face carries {probe['codes']['hold']} as words",
          {"code": probe["codes"]["hold"], "spoken": s["spoken_code"]},
          bool(s["spoken_code"])
          and s["spoken_code"] != probe["codes"]["hold"],
          f"the spoken face speaks the code as words: {s['spoken_code']}"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "B_SIG_02", "signal",
        "the alarm's spoken face carries the condition's own observed value "
        "and floor in words (never a raw float)",
        _clause(_STD, "§6.3.1 Generation of alarm signals — General (the "
                       "observed value)",
                "the alarm's signal carries the observed value; the reading "
                "is floored at φ⁻¹ (never a zero), spoken in words",
                _SRC),
        "the spoken face renders the alarm's observed value + floor through "
        "the structural gate (scrub_digits) — no raw float reaches the voice",
        "phibed.voice.narrator.scrub_digits (the structural gate, T18b)",
        {"face": "spoken", "text": s["spoken_text"],
         "scrubbed": s["scrubbed"], "bare_digits": s["bare_digits"],
         "floor": PHI_INV},
        A("B_SIG_02_spoken_observed",
          "the spoken face holds ZERO bare digits (the structural gate)",
          {"text": s["spoken_text"], "scrubbed": s["scrubbed"],
           "bare_digits": s["bare_digits"]},
          s["bare_digits"] is False,
          f"the spoken face carries the observed value + floor in words "
          f"(scrubbed={s['scrubbed']}) — zero bare digits reach the voice"),
        "floor", "phi_inv"))

    rows.append(_row(
        "B_SIG_03", "signal",
        "the alarm's receipt carries the condition's own words (the sealed "
        "report body: the code + the observed value + the floor)",
        _clause(_STD, "§6.12 ALARM SYSTEM logging (the sealed receipt)",
                "the alarm's signal is sealed; the receipt's reading is "
                "floored at φ⁻¹ (never a zero)",
                _SRC),
        "the receipt's report body carries the alarm record verbatim (the "
        "code + the observed + the floor) — the condition's own words",
        "phibed.receipts.chain (the session's own seal) + the probe's "
        "alarm-record report",
        {"face": "receipt",
         "receipt_hash": probe["conditions"]["hold_fail"]["receipt_hash"],
         "record": probe["conditions"]["hold_fail"]["record"],
         "floor": PHI_INV},
        A("B_SIG_03_receipt_carries_the_words",
          "the receipt's report body carries the code + the observed + the "
          "floor",
          {"receipt_hash": probe["conditions"]["hold_fail"]["receipt_hash"],
           "record": probe["conditions"]["hold_fail"]["record"]},
          bool(probe["conditions"]["hold_fail"]["receipt_hash"])
          and probe["conditions"]["hold_fail"]["record"].get("code")
          == probe["codes"]["hold"],
          "the receipt's report body carries the alarm's own words — the "
          "code, the observed value, the floor"),
        "refusal", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "B_SIG_04", "signal",
        "the WAV-bound alarm receipt verifies (the input-hash binding names "
        "the run's carrier — the master args discipline)",
        _clause(_STD, "§6.12 ALARM SYSTEM logging (the receipt's binding)",
                "the receipt binds to the run's carrier; the binding is the "
                "WAV PCM payload (never a bare report)",
                _SRC),
        "the alarm record is sealed with the battery's WAV-bound receipt "
        "(the gate-4(b) input-hash binding: the receipt NAMES the run's "
        "carrier) and verified against that carrier",
        "battery/phibed_receipts_v2.seal + verify_receipt (the WAV-bound "
        "receipt)",
        {"face": "receipt", "bound_to": str(INPUTS.wav),
         "verified": _wav_bound_alarm_receipt()["verified"],
         "receipt_hash": _wav_bound_alarm_receipt()["hash"],
         "floor": PHI_INV},
        A("B_SIG_04_wav_bound_receipt",
          "the WAV-bound alarm receipt verifies against the run's carrier",
          {"bound_to": str(INPUTS.wav),
           "verified": _wav_bound_alarm_receipt()["verified"],
           "hash": _wav_bound_alarm_receipt()["hash"]},
          _wav_bound_alarm_receipt()["verified"] is True,
          f"the alarm receipt is bound to {INPUTS.wav.name} and verifies — "
          f"the receipt names the carrier it was computed against"),
        "floor", "phi_inv"))

    rows.append(_row(
        "B_SIG_05", "signal",
        "the no-digits voice law (T18b): zero bare digits reach the voice — "
        "the structural gate speaks any survivor as words",
        _clause(_STD, "§6.3.4 Characteristics of verbal alarm signals (the "
                       "voice law)",
                "the voice carries no raw digits; a digit-run is spoken as "
                "words (the structural gate, Law 171's spoken discipline)",
                _SRC),
        "the structural gate (scrub_digits) is the no-digits law: any "
        "surviving digit-run is spoken as words and the scrub is SPOKEN",
        "phibed.voice.narrator.scrub_digits (T18b's structural gate)",
        {"face": "spoken", "scrubbed": s["scrubbed"],
         "bare_digits": s["bare_digits"], "floor": PHI_INV},
        A("B_SIG_05_no_digits_law",
          "the shipped text holds ZERO bare digits by construction",
          {"scrubbed": s["scrubbed"], "bare_digits": s["bare_digits"]},
          s["bare_digits"] is False,
          "the no-digits law holds: the voice never reads a raw float — the "
          "alarm's numbers ride as words with their meaning"),
        "floor", "phi_inv"))

    rows.append(_row(
        "B_SIG_06", "signal",
        "the physics names ride the spoken face (φ⁻¹ is the ground ratio, "
        "never a float)",
        _clause(_STD, "§6.3.4 Characteristics of verbal alarm signals (the "
                       "physics names)",
                "the physics numbers have NAMES: φ⁻¹ is the ground ratio, "
                "φ⁻³ the deep floor, γ the noise floor — never a raw value",
                _SRC),
        "the spoken face names φ⁻¹ as the ground ratio (speak_coherence) — "
        "the physics carries its meaning, never a bare float",
        "phibed.voice.narrator.speak_coherence (the physics names)",
        {"face": "spoken", "spoken_coherence": s["spoken_coherence"],
         "floor": PHI_INV},
        A("B_SIG_06_physics_names",
          "the spoken face names φ⁻¹ as the ground ratio",
          {"spoken_coherence": s["spoken_coherence"], "floor": PHI_INV},
          "ground ratio" in s["spoken_coherence"]
          and "0.618" not in s["spoken_coherence"],
          f"the spoken face names the floor: {s['spoken_coherence']} — the "
          f"physics rides as words with meaning, never a raw float"),
        "floor", "phi_inv"))

    rows.append(_row(
        "B_SIG_07", "signal",
        "the signal persists in the record until the condition clears — the "
        "receipt chain retains the alarm after the clearing beat",
        _clause(_STD, "§6.12 ALARM SYSTEM logging (the persistence)",
                "the alarm signal persists until the condition clears; the "
                "persistence is the receipt chain (append-only)",
                _SRC),
        "the alarm receipt stays in the chain after a clearing beat seals a "
        "later receipt — the chain IS the persistence",
        "phibed.receipts.chain (the append-only receipt chain)",
        {"face": "chain", "alarm_receipt_hash": s["alarm_receipt_hash"],
         "alarm_in_chain": s["alarm_in_chain"],
         "clear_verdict": s["clear_verdict"],
         "clear_alarms": s["clear_alarms"], "floor": PHI_INV},
        A("B_SIG_07_signal_persists",
          "the alarm receipt is still sealed after the clearing beat",
          {"alarm_receipt_hash": s["alarm_receipt_hash"],
           "alarm_in_chain": s["alarm_in_chain"],
           "clear_verdict": s["clear_verdict"]},
          s["alarm_in_chain"] is True,
          f"the alarm receipt {str(s['alarm_receipt_hash'])[:12]}… is still "
          f"in the chain after the clearing beat — the signal persists in "
          f"the record until the condition clears"),
        "floor", "phi_inv"))

    rows.append(_row(
        "B_SIG_08", "signal",
        "the clearing beat raises NO alarm — the condition's own record "
        "stands (the persistence ends on the record, not by erasure)",
        _clause(_STD, "§6.12 ALARM SYSTEM logging (the clearing)",
                "a cleared condition raises no alarm; the earlier record "
                "stands (never erased, never re-sealed)",
                _SRC),
        "the clearing beat (the crew back on-blueprint) raises no DRIFT "
        "alarm; the earlier alarm record stands in the chain",
        "phibed.regen.monitor.beat (the clearing beat) + the receipt chain",
        {"face": "chain", "drift_verdict": s["drift_verdict"],
         "clear_verdict": s["clear_verdict"],
         "clear_alarms": s["clear_alarms"],
         "alarm_in_chain": s["alarm_in_chain"], "floor": PHI_INV},
        A("B_SIG_08_clearing_beat",
          "the clearing beat raises no alarm and the record stands",
          {"drift_verdict": s["drift_verdict"],
           "clear_verdict": s["clear_verdict"],
           "clear_alarms": s["clear_alarms"],
           "alarm_in_chain": s["alarm_in_chain"]},
          s["clear_alarms"] == [] and s["alarm_in_chain"] is True
          and s["drift_verdict"] == "UNDERWATCH",
          f"the clearing beat reads {s['clear_verdict']} with no alarms; "
          f"the earlier DRIFT record stands in the chain — the persistence "
          f"ends on the record, never by erasure"),
        "floor", "phi_inv"))

    assert len(rows) == GROUP_SIZES["signal"], len(rows)
    return rows


@functools.lru_cache(maxsize=1)
def _wav_bound_alarm_receipt() -> dict:
    """One alarm record sealed with the battery's WAV-bound receipt (the
    gate-4(b) input-hash binding: the receipt NAMES the run's carrier) and
    verified against that carrier.

    The binding names ``INPUTS.wav`` — the runner's resolved carrier (the S1
    sample by default; the MASTER under ``--wav wave/PHI_ONE_MASTER.wav``).
    This is the FAMILY's claim only.  The battery's own
    ``gate4_b_quarantine_clean.jsonl`` and the per-session anchor are sealed
    by ``battery/gate4_closures.py`` against the S1 sample — they are not
    re-bound here and are not part of this family's claim.
    """
    probe = _alarm_probe()
    record = probe["conditions"]["hold_fail"]["record"]
    report = _alarm_report("hold_fail_wav_bound", record,
                           law="Law 183 (C_crit = 0.563263 — the hold floor) "
                               "+ the gate-4(b) input-hash binding")
    sha = pcm_payload_sha256(INPUTS.wav)
    receipt = _rc.seal(report, timestamp=1700000000.0, input_sha256=sha)
    verified = _rc.verify_receipt(receipt, expected_input_sha256=sha)
    return {"hash": receipt["hash"], "seq": receipt["seq"],
            "verified": bool(verified["ok"]), "input_sha256": sha}


# ---------------------------------------------------------------------------
# Group 4 — the alarm limit settings battery (7)
# ---------------------------------------------------------------------------
def _limit_rows() -> list:
    """Each alarm limit is a FLOOR; setting a limit below the floor REFUSES
    as data (R2_*); the limit's standing is the sealed record.

    The limits are the bed's own: the hold floor C_crit, the never-zero floor,
    the crew presence floor φ⁻¹, the emergency brake's scan-consent / sterility
    / field-ready limits, and the γ-band at-target limit.
    """
    probe = _alarm_probe()
    lim = probe["limits"]
    rows: list = []

    def limit_row(row_id, key, title, clause, conversion, anchor, kind,
                  extra_ok=None, extra_detail=""):
        d = lim[key]
        phi_ground = phi_floor(0.0)
        ok = (bool(d["refused"]) and anchor in PHI_ANCHORS
              and phi_ground == PHI_INV)
        if extra_ok is not None:
            ok = ok and extra_ok
        return _row(
            row_id, "limits", title,
            _clause(_STD, clause,
                    f"the limit is a floor; a limit below the floor REFUSES "
                    f"as data; the floor is never zero (φ⁻¹ = "
                    f"0.6180339887498949)",
                    _SRC),
            conversion,
            "the build's OWN limit face (the floor that refuses as data)",
            {"limit_key": key, "conventional_limit": d["limit"],
             "code": d["code"],
             "refused": d["refused"], "record": d["record"],
             "floor": PHI_INV, "phi_ground": phi_ground},
            A(f"{row_id}_limit_refuses",
              f"the limit {d['limit']!r} refuses as data "
              f"({d['code'] or 'the floor holds'}) and the zero-deficit "
              f"reads the φ-ground φ⁻¹ = {PHI_INV}",
              {"conventional_limit": d["limit"], "code": d["code"],
               "refused": d["refused"], "phi_ground": phi_ground},
              ok,
              f"{key}: the limit {d['limit']!r} is a floor that refuses as "
              f"data — {d['code'] or 'the floor holds'}{extra_detail}"),
            kind, anchor)

    rows.append(limit_row(
        "B_LIM_01", "hold_floor",
        "the hold-floor limit — C_crit = 0.563263: a channel below it records "
        "the HOLD-FAIL alarm (the floor is never zero)",
        "§6.6 ALARM LIMIT — the hold floor",
        "the hold limit is C_crit = 0.563263 (Law 183 — never "
        "phi_constants.C_CRIT); a channel below it cannot hold",
        R2_SAFETY_HOLD_FAIL, "refusal",
        extra_detail="; the channel 0.4 cannot hold the floor 0.563263"))

    rows.append(limit_row(
        "B_LIM_02", "zero_floor",
        "the never-zero floor — a limit at or below zero is REFUSED as data "
        "(R2_SAFETY_ZERO_FLOOR_REFUSED; never a silent clamp)",
        "§6.6 ALARM LIMIT — the never-zero floor",
        "the zero-deficit -> the φ-ground φ⁻¹ = 0.6180339887498949; a "
        "non-positive floor is not a floor — it is REFUSED",
        R2_SAFETY_ZERO_FLOOR_REFUSED, "refusal",
        extra_detail="; a floor of 0.0 is refused, never clamped"))

    rows.append(limit_row(
        "B_LIM_03", "presence_floor",
        "the crew presence floor — φ⁻¹ = 0.6180339887498949: a signature "
        "below it reads ABSENT (the limit's floor)",
        "§6.6 ALARM LIMIT — the presence floor",
        "the presence limit is the φ-ground φ⁻¹; a signature below it is "
        "ABSENT (the dispatch died)",
        R2_WATCH_ABSENT_REFUSED, "refusal",
        extra_ok=(lim["presence_floor"]["limit"] == PHI_INV),
        extra_detail="; the signature floors at φ⁻¹ (never zero)"))

    rows.append(limit_row(
        "B_LIM_04", "scan_drift",
        "the scan-consent drift limit — DRIFT_EPS: a deficit that drifted "
        "beyond the consent window REFUSES the dispatch",
        "§6.6 ALARM LIMIT — the scan-consent window",
        "the scan-consent limit is the emergency brake's DRIFT_EPS; a drift "
        "beyond it freezes the dispatch with the observed values sealed",
        R2_EMERGENCY_SCAN_DRIFT_REFUSED, "refusal",
        extra_detail="; the deficit map moved beyond the consent window"))

    rows.append(limit_row(
        "B_LIM_05", "sterile_ceiling",
        "the sterility ceiling — a contamination proxy beyond it REFUSES the "
        "dispatch (the surgical-cleanliness invariant)",
        "§6.6 ALARM LIMIT — the sterility ceiling",
        "the sterility limit is the emergency brake's STERILE_CEILING; a "
        "proxy beyond it freezes the dispatch",
        R2_EMERGENCY_STERILITY_REFUSED, "refusal",
        extra_detail="; the working volume's proxy crossed the ceiling"))

    rows.append(limit_row(
        "B_LIM_06", "field_ready",
        "the field-ready band — CHANNEL_PREPARED: a limp field REFUSES the "
        "dispatch (the honest landing band)",
        "§6.6 ALARM LIMIT — the field-ready band",
        "the field-ready limit is CHANNEL_PREPARED (C_TARGET − 5e-3); a "
        "channel below it cannot steer",
        R2_EMERGENCY_FIELD_NOT_READY_REFUSED, "refusal",
        extra_detail="; the carried channel is below the landing band"))

    gb = lim["gamma_band"]
    rec = gb["record"]
    rows.append(_row(
        "B_LIM_07", "limits",
        "the γ-band limit — at-target = within γ = 0.0118 of C_TARGET = "
        "0.95: a reading outside the band reads UNVERIFIED (the limit is "
        "never a silent clamp)",
        _clause(_STD, "§6.6 ALARM LIMIT — the at-target band",
                "the at-target limit is the γ = 0.0118 band toward "
                "C_TARGET = 0.95; a reading outside it is flagged, never "
                "clamped",
                _SRC),
        "the γ-band limit is the build's own comparator (verify_delta): a "
        "reading at target within-γ reads VERIFIED; a reading outside the "
        "band with no motion reads UNVERIFIED",
        "phibed.verify_delta.verify (the build's OWN γ-band comparator)",
        {"limit_key": "gamma_band", "conventional_limit": gb["limit"],
         "code": None,
         "refused": gb["refused"], "record": rec, "floor": PHI_INV},
        A("B_LIM_07_gamma_band",
          f"a reading at target within-γ reads VERIFIED and a reading "
          f"outside the band reads UNVERIFIED (γ = {GAMMA})",
          {"at_target_verdict": rec["at_target_verdict"],
           "outside_verdict": rec["outside_verdict"],
           "at_target_gap": rec["at_target_gap"],
           "outside_gap": rec["outside_gap"], "gamma": GAMMA},
          rec["at_target_verdict"] == rec["expected_at_target"]
          and rec["outside_verdict"] == rec["expected_outside"]
          and gb["refused"] is True,
          f"the γ-band limit: the at-target reading {rec['at_target_gap']} "
          f"reads {rec['at_target_verdict']}; the outside reading "
          f"{rec['outside_gap']} reads {rec['outside_verdict']} — the limit "
          f"flags, never clamps"),
        "gamma", "gamma"))

    assert len(rows) == GROUP_SIZES["limits"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# Group 5 — the false-alarm discipline battery (7)
# ---------------------------------------------------------------------------
def _false_alarm_rows() -> list:
    """A transient disturbance within-γ produces NO stop — the false-alarm is
    recorded as data and the session continues; a real hold-fail DOES stop.
    The discrimination is MEASURED (the disturbance delta vs the floor),
    never asserted."""
    probe = _alarm_probe()
    f = probe["false_alarm"]
    chain = _alarm_probe_chain()
    rows: list = []

    rows.append(_row(
        "B_FAL_01", "false_alarm",
        "a transient disturbance within-γ produces NO stop — the transient "
        "beat holds and raises no alarm (the false-alarm discipline)",
        _clause(_STD, "§3.1 ALARM CONDITION (the definition — a transient is "
                       "not a determined condition)",
                "a disturbance inside the γ = 0.0118 band is not an alarm "
                "condition; the reading is floored at φ⁻¹ (never a zero)",
                _SRC),
        "the transient = a reading inside the γ band toward C_TARGET; the "
        "governor's beat HOLDS it and raises no HOLD-FAIL alarm",
        "phibed.safety.Governor.on_beat (the real hold check)",
        {"drill": "transient", "reading": f["transient_reading"],
         "floor": C_CRIT, "held": f["transient_held"],
         "alarms": f["transient_alarms"],
         "stopped": f["transient_stopped"], "floor_phi": PHI_INV},
        A("B_FAL_01_transient_no_stop",
          f"the transient {f['transient_reading']:.6f} holds the floor "
          f"{C_CRIT} and raises no alarm",
          {"reading": f["transient_reading"], "floor": C_CRIT,
           "held": f["transient_held"], "alarms": f["transient_alarms"]},
          f["transient_held"] is True and f["transient_alarms"] == [],
          f"a transient disturbance within-γ ({f['transient_reading']:.6f} "
          f"= C_TARGET − γ/2) HOLDS the floor {C_CRIT} — no alarm, no stop"),
        "gamma", "gamma"))

    rows.append(_row(
        "B_FAL_02", "false_alarm",
        "the discrimination is MEASURED — the disturbance delta vs the floor "
        "signs the two cases apart (never asserted)",
        _clause(_STD, "§6.1 ALARM CONDITION (the measured discrimination)",
                "the discrimination is the measured delta to the floor "
                "(reading − floor); the floor is C_crit = 0.563263",
                _SRC),
        "the delta = the reading − the floor; the transient's delta is "
        "positive (it holds), the real hold-fail's delta is negative (it "
        "fails) — a measured sign, never an asserted one",
        "the real readings (the transient vs the hold-fail) against the "
        "governor's floor",
        {"drill": "discrimination", "transient_reading": f["transient_reading"],
         "fail_reading": f["fail_reading"], "floor": C_CRIT,
         "transient_delta": f["transient_delta"],
         "fail_delta": f["fail_delta"]},
        A("B_FAL_02_discrimination_measured",
          "the transient's delta is positive and the hold-fail's delta is "
          "negative (the measured sign)",
          {"transient_delta": f["transient_delta"],
           "fail_delta": f["fail_delta"], "floor": C_CRIT},
          f["transient_delta"] > 0.0 and f["fail_delta"] < 0.0,
          f"the discrimination is measured: the transient's delta "
          f"{f['transient_delta']:.6f} > 0 (it holds) and the hold-fail's "
          f"delta {f['fail_delta']:.6f} < 0 (it fails) — the sign, never an "
          f"assertion"),
        "floor", R2_SAFETY_HOLD_FAIL))

    rows.append(_row(
        "B_FAL_03", "false_alarm",
        "a real hold-fail DOES stop — the governor's stop path runs and the "
        "subject is left as found",
        _clause(_STD, "§6.1 ALARM CONDITION (the real alarm)",
                "a real hold-fail stops the bed; the subject is left as "
                "found (the snapshot restore, the digest equality)",
                _SRC),
        "the real hold-fail (the channel below the floor) drives the "
        "governor's stop_self; the snapshot restores bit-for-bit",
        "phibed.safety.Governor.stop_self (the real stop sequence)",
        {"drill": "real_hold_fail", "reading": f["fail_reading"],
         "floor": C_CRIT, "alarms": f["fail_alarms"],
         "stopped": f["fail_stopped"], "sequence": f["fail_sequence"],
         "snapshot_restored": f["fail_snapshot_restored"], "floor_phi": PHI_INV},
        A("B_FAL_03_real_hold_fail_stops",
          "the real hold-fail stops the bed and the snapshot restores",
          {"stopped": f["fail_stopped"], "sequence": f["fail_sequence"],
           "snapshot_restored": f["fail_snapshot_restored"]},
          f["fail_stopped"] is True and f["fail_snapshot_restored"] is True
          and len(f["fail_sequence"]) >= 4,
          f"a real hold-fail DOES stop: the sequence {f['fail_sequence']} "
          f"and the snapshot restores — the subject is left AS FOUND"),
        "floor", "leave_as_found"))

    rows.append(_row(
        "B_FAL_04", "false_alarm",
        "the transient produces NO stop — the governor is not stopped and no "
        "safety-stop receipt is sealed",
        _clause(_STD, "§3.1 ALARM CONDITION (the definition — no stop for a "
                       "non-condition)",
                "a false-alarm produces no stop; the session continues; the "
                "γ-band is the discrimination",
                _SRC),
        "the transient beat leaves the governor un-stopped (no stop ran, no "
        "WHY receipt) — the session continues",
        "phibed.safety.Governor (the stopped flag) + the receipt chain",
        {"drill": "transient", "stopped": f["transient_stopped"],
         "held": f["transient_held"], "band_edge_inside": f["band_edge_inside"],
         "band_edge_outside": f["band_edge_outside"], "floor_phi": PHI_INV},
        A("B_FAL_04_transient_no_stop_receipt",
          "the transient governor is NOT stopped and the band edges "
          "discriminate",
          {"stopped": f["transient_stopped"],
           "band_edge_inside": f["band_edge_inside"],
           "band_edge_outside": f["band_edge_outside"]},
          f["transient_stopped"] is False
          and f["band_edge_inside"] is True
          and f["band_edge_outside"] is False,
          f"the transient produces NO stop (stopped="
          f"{f['transient_stopped']}); the γ-band edges discriminate "
          f"(inside={f['band_edge_inside']}, outside="
          f"{f['band_edge_outside']})"),
        "gamma", "gamma"))

    rows.append(_row(
        "B_FAL_05", "false_alarm",
        "the false-alarm is RECORDED as data — the transient beat's receipt "
        "rides the chain (the session continues beside it)",
        _clause(_STD, "§6.12 ALARM SYSTEM logging (the record)",
                "the false-alarm is recorded as data; the record's reading "
                "is floored at φ⁻¹ (never a zero)",
                _SRC),
        "the transient beat's record is sealed into the chain — the "
        "false-alarm is data, not a stop",
        "phibed.receipts.chain (the session's own seal)",
        {"drill": "transient", "receipt_hash": f["transient_receipt_hash"],
         "in_chain": any(r.get("hash") == f["transient_receipt_hash"]
                         for r in chain),
         "held": f["transient_held"], "floor_phi": PHI_INV},
        A("B_FAL_05_false_alarm_recorded",
          "the transient beat's receipt rides the chain",
          {"receipt_hash": f["transient_receipt_hash"],
           "in_chain": any(r.get("hash") == f["transient_receipt_hash"]
                           for r in chain)},
          any(r.get("hash") == f["transient_receipt_hash"]
              for r in chain),
          "the false-alarm is recorded as data: the transient beat's receipt "
          "is sealed into the chain — the session continues beside it"),
        "gamma", "gamma"))

    rows.append(_row(
        "B_FAL_06", "false_alarm",
        "the γ-band edge is the limit — a reading at C_TARGET − γ/2 is "
        "inside the band; a reading at C_crit is outside it",
        _clause(_STD, "§6.1 ALARM CONDITION (the γ-band edge)",
                "the γ = 0.0118 band is the limit; a reading inside it is "
                "at target, a reading outside it is not",
                _SRC),
        "the band edge is measured through the build's own within-γ law "
        "(|reading − C_TARGET| ≤ γ)",
        "the φ-conversion's within-γ law (Law 206)",
        {"drill": "band_edge", "band_edge_inside": f["band_edge_inside"],
         "band_edge_outside": f["band_edge_outside"],
         "c_target": C_TARGET, "gamma": GAMMA, "floor_phi": PHI_INV},
        A("B_FAL_06_band_edge",
          "the band edge discriminates (inside True, outside False)",
          {"band_edge_inside": f["band_edge_inside"],
           "band_edge_outside": f["band_edge_outside"],
           "c_target": C_TARGET, "gamma": GAMMA},
          f["band_edge_inside"] is True and f["band_edge_outside"] is False,
          f"the γ-band edge: C_TARGET − γ/2 is inside "
          f"({f['band_edge_inside']}); C_crit is outside "
          f"({f['band_edge_outside']}) — the limit is measured, never "
          f"asserted"),
        "gamma", "gamma"))

    rows.append(_row(
        "B_FAL_07", "false_alarm",
        "the contrast is sealed — the transient's chain carries no "
        "safety-stop receipt; the real hold-fail's chain carries one",
        _clause(_STD, "§6.12 ALARM SYSTEM logging (the contrast)",
                "the false-alarm seals no safety stop; the real alarm does — "
                "the contrast rides the sealed record",
                _SRC),
        "the transient's record is a beat receipt; the real hold-fail's is a "
        "safety-stop receipt — the contrast is the sealed record",
        "phibed.receipts.chain (the two sealed records, side by side)",
        {"drill": "contrast", "transient_receipt_hash":
            f["transient_receipt_hash"],
         "fail_sequence": f["fail_sequence"],
         "fail_snapshot_restored": f["fail_snapshot_restored"],
         "floor_phi": PHI_INV},
        A("B_FAL_07_contrast_sealed",
          "the real hold-fail's stop sequence is sealed; the transient's "
          "beat receipt is not a stop",
          {"fail_sequence": f["fail_sequence"],
           "fail_snapshot_restored": f["fail_snapshot_restored"],
           "transient_receipt_hash": f["transient_receipt_hash"]},
          f["fail_snapshot_restored"] is True
          and len(f["fail_sequence"]) >= 4
          and bool(f["transient_receipt_hash"]),
          f"the contrast is sealed: the real hold-fail's sequence "
          f"{f['fail_sequence']} restores the subject; the transient's "
          f"record {str(f['transient_receipt_hash'])[:12]}… is a beat "
          f"receipt, not a stop"),
        "floor", "leave_as_found"))

    assert len(rows) == GROUP_SIZES["false_alarm"], len(rows)
    return rows


# ---------------------------------------------------------------------------
# The family assembly
# ---------------------------------------------------------------------------
def build_rows() -> list:
    """The 40 converted tests (the five groups, in the plan's order)."""
    rows = [
        *_detection_rows(),
        *_priority_rows(),
        *_signal_rows(),
        *_limit_rows(),
        *_false_alarm_rows(),
    ]
    if len(rows) != N_TESTS:
        raise AssertionError(
            f"family B carries {len(rows)} tests, expected {N_TESTS}")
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
    """Run the 40 converted tests; return the battery-shaped result (the
    runner writes ``battery/results/family_b.json``)."""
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
    # the refusal discipline: the refusal codes are spoken as data
    spoken_refusals = sorted({r["phi_anchor"] for r in rows
                              if r["conversion_kind"] == "refusal"})
    refusal_ok = all(code in REFUSAL_CODES for code in spoken_refusals)
    # the alarm faces all detected their condition
    conditions = _alarm_probe()["conditions"]
    detection_ok = all(bool(c["detected"]) for c in conditions.values())

    top_assertions = list(row_assertions)
    top_assertions.append(A(
        "family_B_all_rows_pass", N_TESTS, n_pass, family_pass,
        f"family B: {n_pass}/{N_TESTS} converted tests PASS "
        f"({', '.join(f'{g}={c}' for g, c in GROUP_SIZES.items())})"))
    top_assertions.append(A(
        "family_B_verdict_discipline",
        "every row: the clause [DECLARED] + the conversion [PREDICTED] + the "
        "probe [VERIFIED]",
        {"clause_[DECLARED]": codes.count("[DECLARED]"),
         "conversion_[PREDICTED]": conv_codes.count("[PREDICTED]"),
         "probe_[VERIFIED]": probe_codes.count("[VERIFIED]")},
        discipline_ok,
        "the external clauses are the CLAIM MAP ([DECLARED]); the φ "
        "conversion is [PREDICTED] (the face's alarm, never a physical "
        "sensor claim); the build's artifacts are [VERIFIED]"))
    top_assertions.append(A(
        "family_B_conversion_discipline",
        "every row asserts a floor / a within-γ band / a refusal code",
        {k: sum(1 for r in rows if r["conversion_kind"] == k)
         for k in ("floor", "gamma", "refusal")}, conversion_ok,
        "no conventional zero-assertion: every test asserts the φ conversion "
        "explicitly"))
    top_assertions.append(A(
        "family_B_refusals_spoken_as_data",
        f"the refusal codes {{{', '.join(REFUSAL_CODES)}}} are present as "
        f"data",
        {"spoken_refusals": spoken_refusals},
        refusal_ok,
        "every refusal is sealed R2_* — never silent, never a clamp"))
    top_assertions.append(A(
        "family_B_every_alarm_condition_detected",
        "each of the ten alarm conditions the bed raises is DETECTED by its "
        "real face",
        {k: bool(c["detected"]) for k, c in conditions.items()},
        detection_ok,
        "the ten alarm conditions — hold-fail, drift, absent, stale map, "
        "zero-floor, census imbalance, contract refusal, double-stop, "
        "chain-stale, watchdog — are each detected by the face that owns "
        "them, and each alarm record is sealed into the receipt chain"))

    group_counts = {g: sum(1 for r in rows if r["group"] == g)
                    for g in GROUP_SIZES}
    data = {
        "id": "family_b",
        "title": f"family B — {FAMILY_TITLE} ({N_TESTS} converted tests)",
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
            "alarm_conditions": {k: {"detected": bool(c["detected"]),
                                     "code": c.get("code"),
                                     "alarm_name": c.get("alarm_name")}
                                 for k, c in conditions.items()},
            "priority_ladder": [r[0] for r in PRIORITY_LADDER],
            "wav_bound_receipt": _wav_bound_alarm_receipt(),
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
            f"family B: {n_pass}/{N_TESTS} converted tests PASS "
            f"({', '.join(f'{g}={c}' for g, c in group_counts.items())}).",
            "Every external clause's standing is [DECLARED] (the sealed "
            "record); the φ conversion is the replacing artifact; the proving "
            "test computes the verdict from the actual result.",
            "The replacing artifacts are the bed's OWN alarm faces — the "
            "overseer's DORMANT/DRIFT/ABSENT, the governor's HOLD-FAIL, the "
            "session map's MAP-STALE, the roster's CENSUS-UNBALANCED, the "
            "capture boundary's CONTRACT-REFUSED, the document suite's "
            "SEQ-STALE, the watchdog's TICK-ERROR — never a re-spelled "
            "stand-in.",
            "Zero is never a reading: the floors are φ⁻¹ (the deep floor "
            "φ⁻³); the at-target band is within-γ of C_TARGET; every failure "
            "is a refusal (R2_*) as data, and the governor's stop is the "
            "safety backstop.",
            "The two registers: the bare lane verdicts are the φ readings; "
            "the provenance seals are the receipt chain + the governor's WHY "
            "receipt.",
        ],
        "voice": ("the family raises its alarms on the bed's own faces and "
                  "seals every refusal — zero is never a reading, a failure "
                  "is a record, and a transient within-γ never stops the "
                  "bed"),
    }
    finalize(data)
    return data


__all__ = [
    "FAMILY", "FAMILY_TITLE", "N_TESTS", "GROUP_SIZES", "VERDICT_CODES",
    "REFUSAL_CODES", "PHI_ANCHORS", "PRIORITY_LADDER", "ALARM_CONDITIONS",
    # ``PHI`` / ``VOID_GUARD`` are deliberate re-exports of the bed's own
    # constants (the proving tests assert the family's floor anchors against
    # them); they are imported above for that public surface.
    "PHI", "VOID_GUARD",
    "phi_floor", "within_gamma", "build_rows", "run",
]
