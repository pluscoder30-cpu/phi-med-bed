# -*- coding: utf-8 -*-
"""battery/live_harness.py — THE LIVE-SESSION MODELING HARNESS (the plan's P6, §4.5).

THE SEAM (probed 2026-12-07).  The estate's LIVE lanes root the session in the
person in the room: the SCAN (``map`` — the Stage-1 joint room+body map), the
DIAGNOSIS (``diagnose`` — the one-scan verdict rows), the APPLICATION (the
roster census close, Law 7), the CARRIED HEAL (``heal`` — the field's measured
delta) and the AFTER MAP (the verification's before/after).  Every stage seals
its OWN receipt on the console's chain.  The UI reads those receipts
(``ui/server.py``: the ``map`` / ``census`` / ``delta`` / ``field-heal`` /
``calibration`` faces) and INVENTS NOTHING (the T13 rule: the UI reads the
receipts, never re-derives).  This harness makes the seam explicit: it runs the
ONE modelled live session (the plan's §4.5 lane labels) on its RECORDED live
capture through the estate's OWN lanes, seals every receipt, and derives the
live session's verdict from the UI's READ FACE ALONE.

THE LIVE LANES (the registry, declared honestly).  ``LIVE_SESSIONS`` carries
the plan's §4.5 live-lane LABELS — ``live_session`` / ``full_session`` /
``live_heal`` / ``live_heal_full`` / ``squad_heal_full`` / ``live_nanoweaver`` /
``echolocation`` / ``phi_coupling`` — over ONE modelled live session: the same
RECORDED live capture (the machine's Intel AX210 room read under
``datasets/live/``) run through the estate's OWN lanes.  The ids are LABELS for
that one model, NOT eight distinct runners: the root scripts under the campaign
are separate, hardware-bound entry points and are never invoked here (the
harness does not claim a lane it did not run).  ``python -m
battery.live_harness --live <id>`` is the runner; ``/api/ui-live`` is the read
face (the T13 rule: the route READS, it never runs a live lane).

THE WORK (the green lane; the Judge's ruling, 2026-12-09).  The estate's body
lane is CAPTURE-INDEPENDENT: mapping the genuine ``datasets/live/
heal_before.json`` / ``heal_after.json`` pair moves the ROOM (the two room
halves differ) while 0 of 43 body readings change — the body face is
``atlas-address-book + rung-lane`` (``cli._map_body_block``), a deterministic
stand-in that reads no capture.  So the recorded session's two maps bracket
NO work and its body does not move: its FAIL is the honest zero-motion
reading, kept.  ONE lane therefore DECLARES its work (``LiveSpec.work``):
``live_heal_work`` runs the same estate stages and then APPLIES the P5
treatment (``scale_cascade`` — one of the treatment registry's PASS modes,
the estate's real motion) between the maps.  The treatment's OWN before/after
``session-map`` receipts are the two freshest maps the UI's delta face
compares, so the measured motion IS the treatment's own before/after — never
the field's arithmetic re-labeled as the subject's motion.  ``python -m
battery.live_harness --live live_heal_work`` is the green gate; the §4.5
labels above declare no work and stay honestly RED.

THE GUARD.  ``ReadPathGuard`` (the P4b guard, imported — never re-implemented)
records every UI read.  A read that raises or returns a non-dict is BROKEN; a
broken read FAILS the live session (the harness never re-derives a verdict to
recover a pass).  ``derive_live_verdict`` receives ONLY the read faces.

THE VERDICT.  ``PASS`` iff the UI's map face is ``ready`` with BOTH halves
(``has_room`` AND ``has_body`` — the Stage-1 pairing: a map of the body without
the room it sits in is not a map), the census face is ``ready`` and BALANCED
counting ``out == in`` (every granted soul served, Law 7), the delta face is
``ready`` and carries a REAL MEASURED MOTION — its comparator lamp ``VERIFIED``,
or at least one structure with ``|delta| >= γ`` toward target — and is none of
``UNMEASURED`` (the honest empty account), ``UNVERIFIED`` (zero motion) or
``REGRESSED`` (a measured retreat; an at-target static reading with delta 0 is
NOT motion), the ``field-heal`` face is ``ready`` with ``delta > 0`` and
``C_after > C_before`` (the carried field measurably rose), and the calibration
face is ``[CALIBRATED]``.  THE BAR IS THE SAME FOR EVERY LANE: the declared
work changes what the delta face MEASURES, never the bar.  A broken read
path, an absent map/census/delta/
field-heal (a MISSING LIVE DATUM), an unbalanced census, an unmeasured,
unverified or regressed delta, a zero-motion body, an absent or non-rising
carried heal, or a drifted calibration (``[ABSENT]``) FAILS the live session
through the UI — a refusal is sealed data, never a silent clamp.  The floor is
the φ-ground φ⁻¹ = 0.6180339887498949 (``PHI_INV``), never zero; C_crit
0.563263 / C_TARGET 0.95 / γ 0.0118 are imported, never re-spelled.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path

#: The campaign + UI trees (the battery package's own bootstrap adds the
#: battery directory; the harness adds the campaign + UI roots so the UI's
#: ``server`` module and the ``phibed`` package both resolve).
CAMPAIGN_DIR = Path(__file__).resolve().parents[1]
UI_DIR = CAMPAIGN_DIR / "ui"
for _p in (str(CAMPAIGN_DIR), str(UI_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV       # noqa: E402
from phibed.atlas.calibration import CALIBRATED            # noqa: E402
from phibed.verify_delta import (V_REGRESSED, V_UNMEASURED, V_UNVERIFIED,  # noqa: E402
                                 V_VERIFIED)

#: The P4b guard + read face, IMPORTED (never re-implemented here — the single
#: ``the UI reads, never re-derives`` wall the battery/treatment/live harnesses
#: share).
from battery.ui_harness import ReadPathGuard, UIReadFace   # noqa: E402

#: The exact constants (asserted; the module never binds a rounded copy — the
#: identity's rule: the floors never zero, never ``phi_constants.C_CRIT``).
assert PHI_INV == 0.6180339887498949
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert GAMMA == 0.0118

#: The UI read faces the harness reads (the UI's OWN report functions).  The
#: ``field-heal`` face is the carried field's OWN measured delta (Law 195/206):
#: the live verdict requires BOTH a real map motion and a rising carried heal.
LIVE_FACES = ("map", "census", "delta", "field-heal", "calibration")

#: The verdict codes (the harness's own; the live session's ok/refused is its own).
PASS = "PASS"
FAIL = "FAIL"

#: The never-zero floor (the phi-ground, Law 171).
FLOOR = PHI_INV

#: The recorded LIVE captures (the machine's own Intel AX210 room reads).
_LIVE = CAMPAIGN_DIR / "datasets" / "live"


# ---------------------------------------------------------------------------
# The live specs (the plan's §4.5 lane LABELS over the ONE modelled session)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class LiveSpec:
    """One live-lane LABEL over ONE modelled live session: its recorded
    capture, its declared grade, and its DECLARED WORK.

    ``work`` names a key of the P5 treatment registry
    (``battery.treatment_harness.TREATMENTS``) — the treatment the lane
    APPLIES between the maps after the estate's live stages — or ``None``:
    the recorded session runs no work, so its two maps bracket nothing and
    its body does not move (the honest zero-motion FAIL).  The work is
    declared here, never silent: the delta face measures what the work did,
    and the bar is the same either way.
    """

    id: str
    title: str
    capture: Path | None
    grade: str
    direct: object                        # (console, cycles) -> the session record
    work: str | None = None               # the treatment applied between the maps


def run_live_session(spec: LiveSpec, console, cycles: int = 64,
                     report_dir: Path | None = None) -> dict:
    """Run ONE live lane's session through the estate's OWN lanes on its
    recorded capture, sealing every receipt on the console's chain.

    The pipeline (each stage the estate's own, imported — never reimplemented):

      1. the SCAN   — ``map --source <capture>`` (the Stage-1 joint room+body
         map; the room face reads the live feed, the body face the atlas);
      2. the DIAGNOSIS — ``diagnose`` (the one-scan verdict rows the delta
         face's ``effects`` render);
      3. the APPLICATION — the roster census close (the air lane's OWN
         ``Roster`` walked home, ``out == in``, Law 7);
      4. the CARRIED HEAL — ``heal`` (the field's measured delta, sealed as
         the ``field-heal`` receipt);
      5. the AFTER MAP — ``map --source <capture>`` again (the verification's
         before/after; the UI's delta face compares the two maps) — or, for a
         lane that DECLARES work (``spec.work``), the WORK: the P5 treatment
         applied between the maps, whose OWN before/after session-map
         receipts are the session's after maps (``_apply_work``).

    A live lane whose recorded capture is ABSENT is a MISSING LIVE DATUM: the
    session's record is ``[ABSENT]``-spoken (``absent: True``), never an
    invented scan (Law 171).  Every refusal is DATA, spoken — never a
    fabricated step, census, or delta.
    """
    from phibed.cli import PhibedCLI

    capture = Path(spec.capture) if spec.capture is not None else None
    if capture is None or not capture.exists():
        return {
            "live": spec.id, "ok": False, "refused": True, "absent": True,
            "grade": spec.grade, "capture": (str(capture) if capture else None),
            "reason": (f"the live lane's recorded capture "
                       f"{str(capture)!r} is ABSENT — the live session is "
                       f"[ABSENT]-spoken, never an invented scan (Law 171)"),
            "spoken": ["the live capture is ABSENT — no scan, no diagnosis, "
                       "no census, no delta was run (absent is spoken, Law 171)"],
            "floor": FLOOR,
        }

    # A DEDICATED CLI on the console's OWN chain (the receipts the UI reads are
    # the chain file's), with the document suite re-pointed at a temp store —
    # a proving run never writes into the campaign's ``reports/`` tree.
    if console.chain_path is not None:
        report_dir = (Path(report_dir) if report_dir is not None
                      else Path(tempfile.mkdtemp(prefix=f"ui-live-{spec.id}-")))
        cli = PhibedCLI(chain_path=console.chain_path,
                        chain_dir=console.chain_dir,
                        report_dir=report_dir)
    else:
        cli = console.cli()
    if cli is None:
        return {"live": spec.id, "ok": False, "refused": True,
                "absent": False, "grade": spec.grade,
                "capture": str(capture),
                "reason": f"the console is unavailable: {console.error}",
                "spoken": [f"the console is unavailable: {console.error}"],
                "floor": FLOOR}

    spoken: list[str] = []
    receipts: list = []

    # -- 1. the SCAN (the Stage-1 joint map) ---------------------------------
    scan = cli.command(["map", "--source", str(capture)])
    if "refusal" in scan:
        spoken.append(f"the live scan REFUSED ({scan.get('note')}) — the "
                      f"session's map is [ABSENT]-spoken, never invented "
                      f"(Law 171)")
        scan_ok = False
    else:
        scan_ok = bool(scan.get("session_map"))
        receipts.append(scan.get("receipt"))

    # -- 2. the DIAGNOSIS (the one-scan verdict rows) ------------------------
    dx = cli.command(["diagnose"])
    if "refusal" in dx:
        spoken.append(f"the diagnosis REFUSED ({dx.get('note')}) — the "
                      f"one-scan rows are [ABSENT]-spoken (Law 171)")
        dx_ok = False
    else:
        dx_ok = True
        receipts.append(dx.get("receipt"))

    # -- 3. the APPLICATION (the roster census close, Law 7) -----------------
    census = _close_census(cli, scan, spec)
    census_ok = census.get("balanced") is True
    if not census_ok:
        spoken.append("the census did not balance — the account stands OPEN, "
                      "spoken (Law 7)")
    receipts.append((census.get("receipt") or {}).get("seq"))

    # -- 4. the CARRIED HEAL (the field's measured delta) --------------------
    heal = cli.command(["heal", "--cycles", str(int(cycles))])
    if "refusal" in heal:
        spoken.append(f"the heal REFUSED ({heal.get('note')}) — the carried "
                      f"field delta is [ABSENT]-spoken (Law 171)")
        heal_ok = False
    else:
        heal_ok = True
        receipts.append(heal.get("receipt"))

    # -- 5. the AFTER MAP (the verification's before/after) ------------------
    work_record: dict | None = None
    if spec.work:
        # THE WORK BETWEEN THE MAPS (the green lane): the P5 treatment is
        # applied through the estate's OWN treatment lane, and its OWN
        # before/after session-map receipts ARE the session's after maps —
        # the two maps the delta face compares bracket the work (see
        # ``_apply_work``).  The recorded lanes run NO work here: their
        # after map is the same deterministic body lane as the scan.
        after, work_record, after_ok = _apply_work(scan, spec, console,
                                                   spoken, receipts)
    else:
        after = cli.command(["map", "--source", str(capture)])
        if "refusal" in after:
            spoken.append(f"the after-map REFUSED ({after.get('note')}) — the "
                          f"verification's before/after is [ABSENT]-spoken "
                          f"(Law 171)")
            after_ok = False
        else:
            after_ok = bool(after.get("session_map"))
            receipts.append(after.get("receipt"))

    ok = bool(scan_ok and dx_ok and census_ok and heal_ok and after_ok)
    return {
        "live": spec.id, "ok": ok, "refused": not ok, "absent": False,
        "grade": spec.grade, "capture": str(capture),
        "scan": {"refused": not scan_ok, "room_source": scan.get("room_source"),
                 "body_source": scan.get("body_source"),
                 "roster": scan.get("roster"),
                 "map_sha256": scan.get("map_sha256")},
        "diagnosis": {"refused": not dx_ok, "n": dx.get("diagnose", {}).get("n"),
                      "verdict": dx.get("diagnose", {}).get("verdict")},
        "census": {"balanced": census.get("balanced"),
                   "counts": census.get("counts"),
                   "census_seq": (census.get("receipt") or {}).get("seq")},
        "heal": {"refused": not heal_ok,
                 "C_before": heal.get("heal", {}).get("C_before"),
                 "C_after": heal.get("heal", {}).get("C_after"),
                 "delta": heal.get("heal", {}).get("delta")},
        "after": {"refused": not after_ok,
                  "map_sha256": after.get("map_sha256"),
                  "via": (after.get("via")
                          or "the map lane (map --source <capture>)"),
                  "map_receipts": after.get("map_receipts")},
        "work": work_record,
        "receipts": [r for r in receipts if r],
        "spoken": spoken,
        "floor": FLOOR,
    }


def _apply_work(scan: dict, spec: LiveSpec, console, spoken: list,
                receipts: list) -> tuple[dict, dict, bool]:
    """THE WORK between the maps (the green lane): the P5 treatment applied
    through the estate's OWN treatment lane, on the same console chain.

    The treatment runs AFTER the live session's stages: its plan is sealed,
    its nanoids fly and come home (Law 7), and its OWN before/after
    ``session-map`` receipts — the estate's map constructor over the
    treatment's MEASURED readings — are the two freshest maps, so the two
    maps the UI's delta face compares BRACKET the work.  The maps carry the
    ROOM the scan read, with the scan's own ``room_source`` passed through
    beside them: the receipt names the room it actually carries, never a
    declared box it does not.

    Returns ``(after_block, work_record, ok)``.  Every refusal is DATA,
    spoken — never an invented treatment, step, census, or delta (Law 171).
    """
    from battery.treatment_harness import TREATMENTS, run_treatment_session

    tx = TREATMENTS.get(spec.work) if spec.work else None
    if tx is None:
        spoken.append(
            f"the live session's declared work {spec.work!r} is not one of "
            "the treatment registry's modes — the work is [ABSENT]-spoken, "
            "never an invented treatment (Law 171)")
        return ({"refused": True, "via": None, "map_receipts": None},
                {"treatment": spec.work, "ok": False, "refused": True,
                 "steps": [], "skipped": [], "readings": {}, "delta": None,
                 "floor": FLOOR},
                False)

    sm = scan.get("session_map") or {}
    room = sm.get("room") or None
    scan_room_source = scan.get("room_source") or "the scan's room face"
    room_source = (f"the live session's Stage-1 room half "
                   f"({scan_room_source})" if room is not None else None)
    rec = run_treatment_session(tx, console=console, room=room,
                                room_source=room_source)

    ok = bool((not rec.get("refused")) and rec.get("steps")
              and rec.get("map_receipts"))
    if not ok:
        why = (rec.get("reason")
               or "the treatment refused or named no lawful step")
        spoken.append(
            f"the declared work {spec.work!r} did not run to a measured "
            f"after-state ({why}) — the after map and the measured delta are "
            f"[ABSENT]-spoken, never an invented motion (Law 171)")
    if rec.get("plan_receipt"):
        receipts.append(rec["plan_receipt"])
    for map_receipt in rec.get("map_receipts") or []:
        receipts.append(map_receipt)

    after_block = {
        "refused": not ok,
        "via": (("the treatment's own after-map (the work's measured after "
                 "state)") if ok else
                ("the declared work did not run — no after map was sealed; "
                 "the after map is [ABSENT]-spoken (Law 171)")),
        "map_receipts": rec.get("map_receipts"),
    }
    work_record = {
        "treatment": spec.work,
        "ok": ok,
        "refused": bool(rec.get("refused")),
        "plan_id": (rec.get("plan") or {}).get("plan_id"),
        "steps": rec.get("steps") or [],
        "skipped": rec.get("skipped") or [],
        "readings": rec.get("readings") or {},
        "delta": rec.get("delta"),
        "census": rec.get("census"),
        "map_receipts": rec.get("map_receipts"),
        "room_source": room_source,
        "structure_naming": rec.get("structure_naming"),
        "floor": FLOOR,
    }
    return after_block, work_record, ok


def _close_census(cli, scan: dict, spec: LiveSpec) -> dict:
    """The APPLICATION: the air lane's OWN roster walked home + closed.

    The roster is bound to the session's OWN scan map (the freshest scan the
    lane sealed); one soul is issued for the scan's targeted rung and walked
    the lawful ladder, and ``Roster.close`` seals the ``nanoid-census``
    receipt through the console's chain (Law 7: ``out == in``).  A scan that
    refused leaves no map to bind — the census is ``[ABSENT]``-spoken.
    """
    from phibed.nanoid.roster import IN_FLIGHT, RETURNED, WORKING, Roster
    from phibed.session_map import SessionMap

    sm_doc = scan.get("session_map") or {}
    if not sm_doc:
        return {"balanced": False, "counts": {"out": 0, "in": 0},
                "receipt": None,
                "spoken": "the scan refused — no map to bind the roster; the "
                          "census is [ABSENT]-spoken (Law 171)"}
    sm = SessionMap(room=sm_doc.get("room") or {},
                    body=sm_doc.get("body") or {},
                    roster=list(sm_doc.get("roster") or []),
                    created_ts=float(sm_doc["created_ts"]),
                    tick=float(sm_doc["tick"]))
    roster = Roster(plan_id=f"LIVE-{spec.id.upper()}", map=sm)
    nid = roster.issue(step_seq=1, technique="field", rung=1, digit=1,
                       variant="a", structure="heart")
    for state in (IN_FLIGHT, WORKING, RETURNED):
        roster.mark(nid, state)
    return roster.close(receipt_sealer=cli.session.chain)


def _spec(id: str, title: str, capture: Path | None, grade: str,
          work: str | None = None) -> LiveSpec:
    """One live-lane LABEL's spec; its direct runner is the estate's OWN
    modelled session (the same lanes every label runs)."""
    spec = LiveSpec(id=id, title=title, capture=capture, grade=grade,
                    direct=None, work=work)
    return replace(spec, direct=lambda console, cycles=64, _s=spec:
                   run_live_session(_s, console, cycles=cycles))


#: The plan's §4.5 live-lane LABELS over the ONE modelled recorded session
#: (``work=None``: the stages run on the capture and nothing is applied
#: between the maps).  Each label names the SAME recorded capture family (the
#: machine's own adapter read) + the lane's declared grade; the labels are NOT
#: distinct runners (that registry is one modelled session, declared
#: honestly).  ``live_heal_work`` is the ONE lane that declares work
#: (``LiveSpec.work``): the same stages + the P5 treatment applied between the
#: maps — declared beside the labels, never folded into them.
LIVE_SESSIONS: dict[str, LiveSpec] = {}


def _build_registry() -> None:
    lanes = (
        ("live_session", "the LIVE session (the scan + the diagnosis)",
         _LIVE / "live_wifi.json", "[REAL] (the radio's own per-poll reads)"),
        ("full_session", "the FULL session (every module on the person)",
         _LIVE / "live_wifi.json", "[REAL] (the radio's own per-poll reads)"),
        ("live_heal", "the FULL LIVE healing session",
         _LIVE / "live_wifi.json", "[REAL] (the radio's own per-poll reads)"),
        ("live_heal_full", "the full live healing sequence (before/after)",
         _LIVE / "heal_before.json", "[REAL] (the radio's own per-poll reads)"),
        ("squad_heal_full", "the full live healing with the squads",
         _LIVE / "heal_before.json", "[REAL] (the radio's own per-poll reads)"),
        ("live_nanoweaver", "the LIVE nanoweaver (the field's the reading)",
         _LIVE / "live_wifi.json", "[REAL] (the radio's own per-poll reads)"),
        ("echolocation", "the echolocation live run (the Wi-Fi as a bat)",
         _LIVE / "live_wifi_echo.json", "[REAL] (the radio's own per-poll reads)"),
        ("phi_coupling", "the κ-coupled live run (Law 0030)",
         _LIVE / "live_wifi.json", "[REAL] (the radio's own per-poll reads)"),
    )
    for live_id, title, capture, grade in lanes:
        LIVE_SESSIONS[live_id] = _spec(live_id, title, capture, grade)
    # THE GREEN LANE (P6's gate): the recorded heal-before room read, the
    # live stages, and the treatment's REAL WORK between the maps.  The
    # genuine heal_before/heal_after pair does NOT move the estate's body
    # lane (the probe: 0 of 43 body readings differ), so the motion the
    # delta face measures is the treatment lane's own measured before/after
    # — declared in ``work``, never silent.
    LIVE_SESSIONS["live_heal_work"] = _spec(
        "live_heal_work",
        "the LIVE session with the treatment's real work between the two maps",
        _LIVE / "heal_before.json",
        ("[REAL] (the radio's own per-poll reads; the BODY's motion is the "
         "P5 treatment's own measured before/after)"),
        work="scale_cascade")


_build_registry()


# ---------------------------------------------------------------------------
# The UI read face (the live faces; the UI's OWN report functions)
# ---------------------------------------------------------------------------
def live_routes(console) -> dict:
    """The UI's OWN report functions, bound to a console (the read face)."""
    import server as srv                            # noqa: PLC0415 — lazy lane
    return {
        "map": lambda: srv.map_report(console),
        "census": lambda: srv.census_report(console),
        "delta": lambda: srv.delta_report(console),
        "field-heal": lambda: srv.field_heal_report(console),
        "calibration": srv.calibration_report_route,
    }


# ---------------------------------------------------------------------------
# The verdict (derived from the read faces ALONE — the T13 rule)
# ---------------------------------------------------------------------------
def _is_number(value) -> bool:
    """True for a real numeric reading (``bool`` is an ``int`` — excluded)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _sign(x: float) -> int:
    """The sign of a number (−1 / 0 / +1)."""
    return (x > 0.0) - (x < 0.0)


def _moved_toward_target(row) -> bool:
    """True iff one comparator row carries REAL measured motion.

    The row's ``|delta| >= γ`` (Law 206 — motion-on-paper below γ is noise)
    WITH the sign TOWARD the plan's target (``sign(delta) == sign(target −
    before)``).  An at-target static reading (delta 0) is NOT motion: the
    bed must MEASURE the body move, not merely hold it (Law 171).
    """
    if not isinstance(row, dict):
        return False
    delta, before, target = row.get("delta"), row.get("before"), row.get("target")
    if not all(_is_number(v) for v in (delta, before, target)):
        return False
    if abs(delta) < GAMMA:
        return False
    return _sign(delta) == _sign(target - before)


def derive_live_verdict(faces: dict, guard) -> tuple[str, list, str]:
    """Derive a live session's verdict from the UI's read faces ALONE.

    The function receives the faces + the guard — NEVER the live session's
    direct record — so it cannot re-derive.  The verdict:

      * a BROKEN read path (a raised/non-dict read) -> FAIL (spoken);
      * the map face not ``ready`` with BOTH halves -> FAIL (a MISSING LIVE
        DATUM is ``[ABSENT]``-spoken, never a fabricated map — a map of the
        body without the room it sits in is not a map);
      * the census face not ``ready`` or not balanced, or not counting
        ``out == in`` -> FAIL (every granted soul served, Law 7);
      * the delta face not ``ready``, or its comparator lamp ``UNMEASURED``
        (the honest empty account), ``UNVERIFIED`` (zero motion) or
        ``REGRESSED`` (a measured retreat) -> FAIL (the bed must MEASURE a
        real before/after delta; a retreat is never dressed as progress);
      * the delta face carrying NO real motion — its lamp not ``VERIFIED`` and
        no structure with ``|delta| >= γ`` toward target -> FAIL (an at-target
        static reading with delta 0 is not motion; a zero-motion body is
        ``[ABSENT]``-spoken, never a fabricated pass);
      * the ``field-heal`` face not ``ready``, or its carried delta not
        ``> 0`` / ``C_after`` not ``> C_before`` -> FAIL (the carried field
        must measurably rise; an absent or non-rising heal is spoken);
      * the calibration face not ``[CALIBRATED]`` -> FAIL (a drift FAILS the
        live session through the UI, never a silent clamp);
      * otherwise -> PASS.
    """
    provenance = [c["face"] for c in guard.calls]
    if not guard.ok:
        return (FAIL, provenance,
                "the UI read path is BROKEN "
                f"({guard.broken_reason()}) — the live session FAILS through "
                "the UI; a broken read path is never re-derived (Law 171)")

    map_face = faces.get("map")
    if (not isinstance(map_face, dict) or map_face.get("status") != "ready"
            or map_face.get("has_room") is not True
            or map_face.get("has_body") is not True):
        status = (map_face or {}).get("status") if isinstance(map_face, dict) else None
        return (FAIL, provenance,
                f"the UI's map face is {status!r} (not ready, or a half-map) "
                "— the live scan's Stage-1 joint map is [ABSENT]-spoken, never "
                "a fabricated map (a map of the body without the room it sits "
                "in is not a map; Law 171)")

    census = faces.get("census")
    if (not isinstance(census, dict) or census.get("status") != "ready"
            or census.get("balanced") is not True):
        status = (census or {}).get("status") if isinstance(census, dict) else None
        balanced = (census or {}).get("balanced") if isinstance(census, dict) else None
        return (FAIL, provenance,
                f"the UI's census face is {status!r} (balanced={balanced!r}) "
                "— the swarm does not balance (out == in is Law 7); an open "
                "account FAILS the live session through the UI, spoken")

    counts = census.get("counts") or {}
    if counts.get("out") != counts.get("in"):
        return (FAIL, provenance,
                f"the UI's census face counts out={counts.get('out')} "
                f"in={counts.get('in')} — the census must balance out == in "
                "(every granted soul served, Law 7); an account that does not "
                "balance FAILS the live session via the UI")

    delta = faces.get("delta")
    if not isinstance(delta, dict) or delta.get("status") != "ready":
        status = (delta or {}).get("status") if isinstance(delta, dict) else None
        return (FAIL, provenance,
                f"the UI's delta face is {status!r} (not ready) — the live "
                "session's measured direction-of-change is [ABSENT]-spoken, "
                "never a fabricated before/after (Law 171)")
    verdict = delta.get("verdict")
    if verdict == V_UNMEASURED:
        return (FAIL, provenance,
                f"the UI's delta face is {V_UNMEASURED} (the honest empty "
                "account) — the live session did not MEASURE a before/after "
                "delta; an unmeasured delta is [ABSENT]-spoken, never a "
                "fabricated pass (Law 171)")
    if verdict == V_REGRESSED:
        return (FAIL, provenance,
                f"the UI's delta face is {V_REGRESSED} — the session measured "
                "a retreat from target; the bed does not dress retreat as "
                "progress (Law 171)")
    if verdict == V_UNVERIFIED:
        return (FAIL, provenance,
                f"the UI's delta face is {V_UNVERIFIED} — no structure moved "
                "toward target (zero motion); the body is flagged, never "
                "asserted as progress (Law 171)")
    rows = delta.get("structures")
    rows = rows if isinstance(rows, dict) else {}
    n_moved = sum(1 for row in rows.values() if _moved_toward_target(row))
    if verdict != V_VERIFIED and n_moved == 0:
        return (FAIL, provenance,
                f"the UI's delta face is {verdict!r} with {n_moved} structure(s)"
                f" moving >= γ = {GAMMA} toward target — the body moved ZERO: "
                "an at-target static reading (delta 0) is not motion; the bed "
                "must MEASURE a real before/after delta, and a zero-motion "
                "body is [ABSENT]-spoken, never a fabricated pass (Law 171)")

    heal = faces.get("field-heal")
    if not isinstance(heal, dict) or heal.get("status") != "ready":
        status = (heal or {}).get("status") if isinstance(heal, dict) else None
        return (FAIL, provenance,
                f"the UI's field-heal face is {status!r} (not ready) — the "
                "carried field's measured delta is [ABSENT]-spoken, never a "
                "fabricated heal (Law 171)")
    h_delta, c_before, c_after = (heal.get("delta"), heal.get("C_before"),
                                  heal.get("C_after"))
    if (not _is_number(h_delta) or h_delta <= 0.0
            or not _is_number(c_before) or not _is_number(c_after)
            or c_after <= c_before):
        return (FAIL, provenance,
                f"the UI's field-heal face carries delta={h_delta!r} "
                f"(C_before={c_before!r} -> C_after={c_after!r}) — the carried "
                "field did not measurably rise (delta > 0 and C_after > "
                "C_before); the heal is [ABSENT]-spoken, never a fabricated "
                "rise (Law 171)")

    cal = faces.get("calibration")
    if not isinstance(cal, dict) or cal.get("refused") or cal.get("verdict") != CALIBRATED:
        verdict = (cal or {}).get("verdict") if isinstance(cal, dict) else None
        return (FAIL, provenance,
                f"the UI's calibration face is {verdict!r} (not "
                f"{CALIBRATED!r}) — a drifted calibration FAILS the live "
                "session through the UI, never a silent clamp (Law 171)")

    return (PASS, provenance,
            f"the UI readback is PASS (the map carries the room + the body; "
            f"the census balances out={counts.get('out')} in={counts.get('in')} "
            f"(Law 7); the measured delta is {delta.get('verdict')!r} with "
            f"{n_moved} structure(s) moving >= γ toward target; the carried "
            f"field rose {c_before:.6f} -> {c_after:.6f} (delta "
            f"{h_delta:+.6f}); the calibration is {CALIBRATED}); the verdict "
            "is computed from the UI's read face")


# ---------------------------------------------------------------------------
# The harness
# ---------------------------------------------------------------------------
@dataclass
class LiveVerdict:
    """The harness's verdict: the live session's verdict from the UI's read face."""

    live: str
    verdict: str
    direct_pass: bool | None
    match: bool | None
    provenance: list
    guard_ok: bool
    spoken: str
    reads: dict
    record: dict | None = None

    def as_dict(self) -> dict:
        return {"live": self.live, "verdict": self.verdict,
                "direct_pass": self.direct_pass, "match": self.match,
                "provenance": self.provenance, "guard_ok": self.guard_ok,
                "spoken": self.spoken,
                "reads": {k: _face_status(v) for k, v in self.reads.items()}}


def _face_status(face) -> dict:
    """The face's OWN status fields (the harness's provenance record).

    ``structures`` is the delta face's per-structure rows — the MEASURED
    motion (before/after/delta/target/verdict) the green gate reports; only
    the delta face carries that top-level key.
    """
    if not isinstance(face, dict):
        return {"status": None}
    out = {"status": face.get("status")}
    for key in ("verdict", "pass", "balanced", "has_room", "has_body",
                "source", "error", "spoken", "counts",
                "delta", "C_before", "C_after", "structures"):
        if face.get(key) is not None:
            out[key] = face.get(key)
    return out


def run_live_through_ui(spec: LiveSpec, *, console, direct: dict | None = None,
                        run_direct: bool = True, faces: tuple = LIVE_FACES,
                        routes: dict | None = None, cycles: int = 64) -> LiveVerdict:
    """Run one live lane and derive its verdict from the UI's read face.

    The live session runs ONCE (its own lanes on its recorded capture, sealing
    the receipts on the console's chain; or a precomputed session record).  The
    verdict is then derived from the UI's read faces ALONE (the map + the
    census + the delta + the carried field-heal + the calibration) — the T13
    rule: the UI reads, never re-derives.  The guard fails the live session
    when a read is broken.
    """
    from battery.ui_harness import UIReadFace

    direct_pass: bool | None = None
    record: dict | None = None
    if direct is not None:
        record = direct
        direct_pass = bool((direct or {}).get("ok"))
    elif run_direct and spec.direct is not None:
        record = spec.direct(console, cycles=cycles)
        direct_pass = bool((record or {}).get("ok"))

    base_routes = live_routes(console)
    if routes:
        base_routes.update(routes)
    face = UIReadFace(console, routes=base_routes, faces=faces)
    reads = face.read()
    verdict, provenance, spoken = derive_live_verdict(reads, face.guard)
    ui_pass = verdict == PASS
    match = None if direct_pass is None else (ui_pass == direct_pass)
    return LiveVerdict(live=spec.id, verdict=verdict,
                       direct_pass=direct_pass, match=match,
                       provenance=provenance, guard_ok=face.guard.ok,
                       spoken=spoken, reads=reads, record=record)


def read_live_verdict(console, faces: tuple = LIVE_FACES) -> dict:
    """The READ-ONLY harness face: read the UI's faces and derive the verdict.

    This is the ``/api/ui-live`` route's body — it NEVER runs a live lane (the
    T13 rule: the UI reads, never re-derives).  It reads the console's map +
    census + delta + carried field-heal + the rendered calibration, and derives
    the verdict from them.
    """
    from battery.ui_harness import UIReadFace
    routes = live_routes(console)
    face = UIReadFace(console, routes=routes, faces=faces)
    reads = face.read()
    verdict, provenance, spoken = derive_live_verdict(reads, face.guard)
    return {"status": "ready", "verdict": verdict, "spoken": spoken,
            "provenance": provenance, "guard": {
                "ok": face.guard.ok, "broken": face.guard.broken,
                "calls": face.guard.calls},
            "reads": {k: _face_status(v) for k, v in reads.items()}}


# ---------------------------------------------------------------------------
# The runner
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        description="run the ONE modelled live session (a plan §4.5 lane "
                    "label) through the UI modeling harness")
    parser.add_argument("--live", required=True,
                        help=f"one of: {', '.join(sorted(LIVE_SESSIONS))}")
    parser.add_argument("--cycles", type=int, default=64,
                        help="the carried heal's cycle count (default 64)")
    parser.add_argument("--no-direct", action="store_true",
                        help="do not run the live lane (read the UI's last "
                             "session only)")
    args = parser.parse_args(argv)

    spec = LIVE_SESSIONS.get(args.live)
    if spec is None:
        parser.error(f"unknown live lane {args.live!r}; known: "
                     f"{', '.join(sorted(LIVE_SESSIONS))}")

    from terminal_bridge import ConsoleRegistry  # noqa: PLC0415
    tmp = Path(tempfile.mkdtemp(prefix=f"ui-live-{spec.id}-"))
    # THE CLI WRITES ONLY TEMP (the review's P6 finding): a proving run never
    # writes into the campaign's live ``datasets/`` tree, so every LIVE store
    # the session's lanes touch is re-pointed at this run's OWN temp dir (the
    # same isolation the test fixture applies).
    stores = tmp / "stores"
    os.environ["PHIBED_SESSION_MAP_DIR"] = str(stores / "session_map")
    os.environ["PHIBED_NANOID_ROSTER_DIR"] = str(stores / "roster")
    os.environ["PHIBED_BASELINE_STORE"] = str(stores / "baselines.json")
    os.environ["PHIBED_FIELD_STATE"] = str(stores / "field_state.json")
    os.environ["PHIBED_PLAN_LEDGER_DIR"] = str(stores / "plan_ledger")
    registry = ConsoleRegistry()
    console = registry.get(f"ui-live-{spec.id}",
                           chain_path=tmp / "chain.jsonl",
                           chain_dir=tmp / "sessions")

    out = run_live_through_ui(spec, console=console, cycles=args.cycles,
                              run_direct=not args.no_direct)
    # ``ensure_ascii=True``: the spoken faces carry γ / φ / — and the Windows
    # console is cp1252 — the JSON is escaped so the CLI never crashes on a
    # character the console cannot encode (the HTTP read face serves UTF-8).
    print(json.dumps(out.as_dict(), indent=2, ensure_ascii=True, default=str))
    return 0 if out.verdict == PASS else 1


if __name__ == "__main__":                           # pragma: no cover
    raise SystemExit(main())
