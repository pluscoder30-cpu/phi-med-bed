# -*- coding: utf-8 -*-
"""tests/test_live_harness_green.py — THE GREEN LIVE SESSION (P6's live gate).

THE GREEN PATH (the Judge's ruling): the live session's delta face is fed a
REAL before/after — a treatment applied between the two maps — and never the
field's arithmetic re-labeled as the subject's motion.

THE PROBE this file is built on (run 2026-12-09): the estate's body lane is
CAPTURE-INDEPENDENT.  Mapping the genuine ``datasets/live/heal_before.json`` /
``heal_after.json`` pair through the estate's own ``map`` lane moves the ROOM
(the two room halves differ) but 0 of 43 body readings change — the body face
is ``atlas-address-book + rung-lane`` (``cli._map_body_block``), a
deterministic stand-in that reads no capture.  So option (a) of the ruling (the
genuine pair moving the BODY) does not exist in this estate, and the motion the
delta face measures comes from option (b): the P5 treatment lane applied
between the two maps — its PASS modes (``decoherence_repair`` /
``digit_splice`` / ``scale_cascade``) are the estate's real motion, and its
OWN before/after ``session-map`` receipts are the two freshest maps the UI's
delta face compares.

Every claim carries its falsified-if:

 (a) the GREEN LIVE SESSION end-to-end: the lane derives PASS from the UI's
      read faces alone with REAL measured motion (>= 1 structure moving
      >= γ toward target, the aggregate lamp VERIFIED), the census balanced,
      the carried field-heal rising, the calibration ``[CALIBRATED]`` —
      FALSIFIED IF the verdict is FAIL, or NO structure moved >= γ;
 (b) the motion is the TREATMENT'S OWN measurement: the delta face's rows are
      the treatment's own before/after/heal_delta readings, read off the two
      freshest session-map receipts (the treatment's OWN before/after), and
      the treatment's ``plan-of-record`` is sealed AFTER the session's scan
      and BEFORE the after-map — FALSIFIED IF a face row differs from the
      treatment's readings, or the work is not between the maps, or the
      chain the two CLI instances appended to does not verify;
 (c) THE BAR IS UNCHANGED: the SAME capture with the SAME lanes and NO work
      between the maps still FAILs with a zero-motion body (every structure's
      delta 0.0) — FALSIFIED IF that control PASSES (the green would then be
      the LANE, not the work);
 (d) the verdict is derived from the read faces ALONE (T13): a BROKEN read
      path, the estate's OWN zero-motion delta face (the control's real
      reading) and an absent carried heal all FAIL the green session —
      FALSIFIED IF any of them yields PASS;
 (e) ``/api/ui-live``'s read face SERVES the green verdict READ-ONLY: it
      derives it from the chain and appends NOTHING — FALSIFIED IF the read
      seals a receipt or its verdict differs from the harness's own.

Nothing is mocked: every fixture is the build's own artefact (the recorded
LIVE capture + the estate's own map / diagnose / census / heal / treatment
lanes).  The stores are re-pointed at a temp tree (the five PHIBED_* overrides
``phibed/tests/test_dod.py`` uses) so a proving run never writes into the
campaign's ``datasets/live/`` lanes (UI_DESIGN §7.11).
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
CAMPAIGN_DIR = UI_DIR.parent
for _p in (str(UI_DIR), str(CAMPAIGN_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from server import ui_live_report                          # noqa: E402
from terminal_bridge import ConsoleRegistry                # noqa: E402
from battery.live_harness import (                         # noqa: E402
    LIVE_FACES, LIVE_SESSIONS, ReadPathGuard, _moved_toward_target,
    _spec, derive_live_verdict, read_live_verdict, run_live_through_ui,
)
from phibed import GAMMA                                   # noqa: E402
from phibed.atlas.calibration import CALIBRATED            # noqa: E402
from phibed.receipts.chain import ReceiptChain             # noqa: E402
from phibed.verify_delta import V_VERIFIED                 # noqa: E402

#: The green lane's declared work (the P5 registry's PASS mode the lane runs).
GREEN_WORK = "scale_cascade"


# ---------------------------------------------------------------------------
# The fixtures (the build's own artefacts; a temp chain + isolated stores)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module", autouse=True)
def isolated_green_stores(tmp_path_factory):
    """Re-point every store the session's lanes touch at a temp tree.

    The five PHIBED_* overrides are the isolation ``phibed/tests/test_dod.py``
    applies: the session-map store, the roster store, the plan ledger, the
    baseline registry and the field carry.  A proving run never writes into
    the campaign's live ``datasets/`` lanes (UI_DESIGN §7.11).
    """
    mp = pytest.MonkeyPatch()
    base = tmp_path_factory.mktemp("green-live-stores")
    mp.setenv("PHIBED_SESSION_MAP_DIR", str(base / "session_map"))
    mp.setenv("PHIBED_NANOID_ROSTER_DIR", str(base / "roster"))
    mp.setenv("PHIBED_BASELINE_STORE", str(base / "baselines.json"))
    mp.setenv("PHIBED_FIELD_STATE", str(base / "field_state.json"))
    mp.setenv("PHIBED_PLAN_LEDGER_DIR", str(base / "plan_ledger"))
    yield base
    mp.undo()


def _console(name: str, tmp: Path) -> object:
    """A console on its OWN temp chain (the campaign chain is never touched)."""
    registry = ConsoleRegistry()
    return registry.get(name, chain_path=tmp / "chain.jsonl",
                        chain_dir=tmp / "sessions")


def _receipts_of(console) -> list:
    """The console chain's receipts, in chain order (read-only)."""
    return ReceiptChain(console.chain_path)._receipts()


@pytest.fixture(scope="module")
def green_session():
    """THE GREEN SESSION: the live lane WITH the treatment's real work.

    Run once through the estate's own lanes (the scan -> the diagnosis -> the
    roster census -> the carried heal -> the treatment between the maps); every
    test reads the one run's verdict + faces.
    """
    base = Path(tempfile.mkdtemp(prefix="ui-live-green-"))
    console = _console("ui-live-green", base)
    out = run_live_through_ui(LIVE_SESSIONS["live_heal_work"], console=console,
                              run_direct=True)
    return {"out": out, "console": console, "base": base}


@pytest.fixture(scope="module")
def no_work_session():
    """THE CONTROL: the green lane's OWN capture with NO work between the maps.

    The same recorded capture and the same estate lanes, only the work step
    withheld — the bar must still FAIL it (the green comes from the work, not
    from the lane).
    """
    green = LIVE_SESSIONS["live_heal_work"]
    spec = _spec("live_heal_work_control",
                 "the green lane's capture with NO work between the maps",
                 green.capture, green.grade)
    base = Path(tempfile.mkdtemp(prefix="ui-live-nowork-"))
    console = _console("ui-live-nowork", base)
    out = run_live_through_ui(spec, console=console, run_direct=True)
    return {"out": out, "console": console, "spec": spec}


def _verdict_of(faces) -> tuple:
    """Derive a verdict from a face set through a REAL guard (T13)."""
    guard = ReadPathGuard()
    reads = {name: guard.read(name, lambda f=face: f)
             for name, face in faces.items()}
    return derive_live_verdict(reads, guard)


# ---------------------------------------------------------------------------
# (a) the green live session end-to-end: PASS with REAL measured motion
# ---------------------------------------------------------------------------
def test_the_green_live_session_passes_with_real_measured_motion(green_session):
    """The green lane's UI verdict under the UNCHANGED measured-motion bar.

    PASS iff the map face is ready with BOTH halves, the census balances
    ``out == in``, the delta face carries REAL motion (>= 1 structure moving
    >= γ toward target), the carried field-heal rose and the calibration is
    ``[CALIBRATED]`` — the verdict derived from the read faces ALONE.
    """
    out = green_session["out"]
    assert out.verdict == "PASS", out.spoken
    assert out.direct_pass is True          # the session's own stages ran
    assert out.match is True                # the direct run agrees with the bar
    assert out.guard_ok is True
    # the verdict's provenance is exactly the UI's read faces
    assert set(out.provenance) == set(LIVE_FACES)
    assert {"map", "census", "delta", "field-heal",
            "calibration"} <= set(out.provenance)
    # the session's own record: the stages ran AND the declared work applied
    assert out.record["ok"] is True
    assert out.record["absent"] is False
    work = out.record["work"]
    assert work["treatment"] == GREEN_WORK
    assert work["ok"] is True and work["refused"] is False
    assert work["steps"], work

    # the Stage-1 joint map (the room + the body it sits in)
    map_face = out.reads["map"]
    assert map_face["status"] == "ready"
    assert map_face["has_room"] is True and map_face["has_body"] is True
    assert map_face["body"]["n_structures"] >= 1

    # the application census balances (Law 7: out == in)
    census = out.reads["census"]
    assert census["status"] == "ready"
    assert census["balanced"] is True
    assert census["counts"]["out"] == census["counts"]["in"]

    # THE MOTION: a real measured before/after, >= 1 structure moving >= γ
    delta = out.reads["delta"]
    assert delta["status"] == "ready"
    assert delta["verdict"] == V_VERIFIED, delta["verdict"]
    rows = {name: row for name, row in (delta.get("structures") or {}).items()
            if isinstance(row, dict)}
    assert rows, "the delta face carries the per-structure rows"
    moved = [name for name, row in rows.items()
             if _moved_toward_target(row)]
    assert moved, [(name, row.get("delta")) for name, row in rows.items()]
    for name in moved:
        assert abs(rows[name]["delta"]) >= GAMMA, (name, rows[name])

    # the carried field measurably rose (the live session's own heal)
    heal = out.reads["field-heal"]
    assert heal["status"] == "ready"
    assert heal["delta"] > 0.0
    assert heal["C_after"] > heal["C_before"]

    # the calibration face is the UI's OWN rendered report
    assert out.reads["calibration"]["verdict"] == CALIBRATED
    assert "PASS" in out.spoken
    assert "moving" in out.spoken


# ---------------------------------------------------------------------------
# (b) the motion is the TREATMENT'S OWN measured before/after (never re-labeled)
# ---------------------------------------------------------------------------
def test_the_green_delta_is_the_treatments_own_measured_work(green_session):
    """The delta face's rows ARE the treatment's readings — and the work sits
    between the two maps the face reads.

    FALSIFIED IF a face row differs from the treatment's own before/after/
    heal_delta, IF the two maps the delta compares are not the treatment's own
    before/after receipts, IF the ``plan-of-record`` is not sealed after the
    scan and before the after-map, or IF the chain (two CLI instances appending
    to one file) does not verify.
    """
    out = green_session["out"]
    console = green_session["console"]
    work = out.record["work"]

    # (b1) every face row IS the treatment's own measured reading
    rows = out.reads["delta"]["structures"]
    readings = work["readings"]
    assert readings, work
    for rd in readings.values():
        row = rows[rd["structure"]]
        assert row["before"] == pytest.approx(rd["before"])
        assert row["after"] == pytest.approx(rd["after"])
        assert row["delta"] == pytest.approx(rd["heal_delta"])
        assert row["delta"] == pytest.approx(row["after"] - row["before"])
        assert abs(row["delta"]) >= GAMMA, (rd["structure"], row)
    # the treatment's OWN measurement (the recall lane's verify) is that table
    assert work["delta"]["verdict"] == out.reads["delta"]["verdict"]
    for name, row in work["delta"]["structures"].items():
        assert rows[name]["delta"] == pytest.approx(row["delta"])

    # (b2) the two maps the delta reads are the treatment's OWN before/after
    receipts = _receipts_of(console)
    maps = [r for r in receipts
            if (r.get("report") or {}).get("kind") == "session-map"]
    assert len(maps) >= 3, [r["seq"] for r in maps]   # the scan + the pair
    delta = out.reads["delta"]
    assert delta["map_seq"] == [maps[-2]["seq"], maps[-1]["seq"]]
    for side in (maps[-2], maps[-1]):
        assert "the treatment's OWN before/after readings" in \
            side["report"]["body_source"]

    # (b3) the work is applied AFTER the session's scan, BEFORE the after-map
    scan_seq = maps[0]["seq"]
    plan = next(r for r in receipts
                if (r.get("report") or {}).get("kind") == "plan-of-record")
    assert scan_seq < plan["seq"] < delta["map_seq"][1], (
        scan_seq, plan["seq"], delta["map_seq"])

    # (b4) the treatment's census closed balanced on the same chain (Law 7)
    censuses = [r for r in receipts
                if (r.get("report") or {}).get("kind") == "nanoid-census"]
    assert censuses, "the treatment sealed its census"
    last_census = censuses[-1]["report"]
    assert last_census["balanced"] is True
    assert last_census["counts"]["out"] == last_census["counts"]["in"]

    # (b5) the chain the two CLI instances appended to is intact
    verified = ReceiptChain(console.chain_path).verify()
    assert verified["ok"] is True, verified["errors"]
    assert verified["genesis_ok"] is True


# ---------------------------------------------------------------------------
# (c) THE BAR IS UNCHANGED: the same capture with no work still FAILs
# ---------------------------------------------------------------------------
def test_the_bar_is_unchanged_the_same_capture_without_work_still_fails(
        no_work_session):
    """The control: the green lane's OWN capture with NO work between the maps
    still FAILs — every structure's delta is 0.0 and the body moved ZERO.

    FALSIFIED IF this control PASSES: the green would then be the LANE (or a
    lowered bar), not the treatment's real motion.
    """
    out = no_work_session["out"]
    assert no_work_session["spec"].capture == LIVE_SESSIONS["live_heal_work"].capture
    assert LIVE_SESSIONS["live_heal_work"].work == GREEN_WORK
    assert no_work_session["spec"].work is None
    # the stages ran, the bar did not: the honest zero-motion FAIL
    assert out.direct_pass is True
    assert out.match is False
    assert out.verdict == "FAIL", out.spoken
    assert out.guard_ok is True
    delta = out.reads["delta"]
    assert delta["status"] == "ready"
    rows = [row for row in (delta.get("structures") or {}).values()
            if isinstance(row, dict)]
    assert rows, "the delta face carries the per-structure rows"
    assert all(row.get("delta") == 0.0 for row in rows), [
        (name, row.get("delta"))
        for name, row in (delta.get("structures") or {}).items()]
    assert not any(_moved_toward_target(row) for row in rows)
    assert "ZERO" in out.spoken or "zero-motion" in out.spoken


# ---------------------------------------------------------------------------
# (d) the verdict is derived from the read faces ALONE (T13) — falsifiers
# ---------------------------------------------------------------------------
def test_the_green_verdict_is_derived_from_the_read_faces_alone(
        green_session, no_work_session):
    """The green verdict clears the whole bar through a REAL guard, and every
    falsifier still FAILS it: a BROKEN read path, the estate's OWN zero-motion
    delta face (the control's real reading) and an absent carried heal."""
    green = green_session["out"].reads

    # the control: the green faces through a real guard clear the bar
    guard = ReadPathGuard()
    reads = {name: guard.read(name, lambda f=face: f)
             for name, face in green.items()}
    verdict, provenance, spoken = derive_live_verdict(reads, guard)
    assert verdict == "PASS", spoken
    assert provenance == list(LIVE_FACES)

    # (i) a BROKEN read path fails the green session (never re-derived)
    guard.broken.append({"face": "map",
                         "error": "ValueError: the read path is broken"})
    broken_verdict, _, broken_spoken = derive_live_verdict(reads, guard)
    assert broken_verdict == "FAIL"
    assert "BROKEN" in broken_spoken

    # (ii) the estate's OWN zero-motion delta face (the control's real
    #      reading) fails the green session — the bar is unchanged
    faces = dict(green)
    faces["delta"] = no_work_session["out"].reads["delta"]
    verdict2, _, spoken2 = _verdict_of(faces)
    assert verdict2 == "FAIL", spoken2
    assert "ZERO" in spoken2 or "zero-motion" in spoken2

    # (iii) an absent carried heal fails the green session
    faces = dict(green)
    faces["field-heal"] = {"status": "absent",
                           "spoken": "no field-heal receipt"}
    verdict3, _, _ = _verdict_of(faces)
    assert verdict3 == "FAIL"

    # (iv) an unbalanced census fails the green session (Law 7)
    faces = dict(green)
    faces["census"] = {**green["census"],
                       "counts": {"out": 5, "in": 4}}
    verdict4, _, _ = _verdict_of(faces)
    assert verdict4 == "FAIL"


# ---------------------------------------------------------------------------
# (e) the UI route SERVES the green verdict READ-ONLY (the T13 rule)
# ---------------------------------------------------------------------------
def test_the_ui_live_route_serves_the_green_verdict_read_only(green_session):
    """``/api/ui-live``'s read face derives the SAME green verdict from the
    console's receipts and appends NOTHING — it never runs a live lane."""
    console = green_session["console"]
    before = len(_receipts_of(console))
    body = ui_live_report(console, "live_heal_work")
    after = len(_receipts_of(console))
    assert before == after, "the read face sealed a receipt (it must READ)"
    assert body["verdict"] == "PASS", body["spoken"]
    assert body["live"] == "live_heal_work"
    assert body["guard"]["ok"] is True
    direct = read_live_verdict(console)
    assert body["verdict"] == direct["verdict"]
    assert body["provenance"] == direct["provenance"]
    assert body["guard"] == direct["guard"]
