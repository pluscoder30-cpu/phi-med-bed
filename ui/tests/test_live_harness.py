# -*- coding: utf-8 -*-
"""tests/test_live_harness.py — THE LIVE-SESSION MODELING HARNESS (the plan's P6, §4.5).

The harness runs the ONE modelled live session (the plan's §4.5 live-lane
LABELS — one recorded capture through the estate's OWN lanes) — the SCAN
(``map``: the Stage-1 joint room+body map) → the DIAGNOSIS (``diagnose``: the
one-scan verdict rows) → the APPLICATION (the roster census close, Law 7) →
the CARRIED HEAL (``heal``: the field's measured delta) → the AFTER MAP (the
verification's before/after) — sealing every receipt on the console's chain,
and derives the live session's verdict from the UI's READ FACE ALONE (the T13
rule: the UI reads the receipts, never re-derives).

Every claim carries its falsified-if:

 (a) the FIRST LIVE SESSION end-to-end: its UI verdict is derived from the UI's
      read faces alone, and the honest bar is reported — the recorded live
      capture's two maps are IDENTICAL (the body lane is a deterministic
      stand-in), so the delta carries ZERO motion and the session FAILs the
      measured-motion bar (the carried field-heal DID rise) — FALSIFIED IF the
      verdict is PASS (a zero-motion body would then be dressed as progress);
 (b) the harness READS, never re-derives: a CORRUPT live receipt (a read that
      surfaces the ERROR face) and a BROKEN read path (a read that raises) both
      FAIL the live session even though the direct run PASSES — FALSIFIED IF a
      broken read path still yields PASS (the harness would then be re-deriving);
 (c) a MISSING LIVE DATUM is ``[ABSENT]``-spoken and FAILS — an idle console (no
      live receipts) never yields a fabricated pass;
 (d) a DRIFTED calibration (``[ABSENT]``) FAILS the live session through the UI
      — FALSIFIED IF a drift passes, is clamped, or is dressed as a real
      calibration.  The drift fixture is REAL: the calibration lane's OWN
      ``calibrate_structure`` over a PERTURBED reference tree, never a
      fabricated dict;
 (e) the ``/api/ui-live`` route is READ-ONLY: it derives the verdict from the
      console's receipts and NEVER runs a live lane — FALSIFIED IF an idle
      console yields a PASS;
 (f) the MEASURED-MOTION bar: a ``REGRESSED`` or ``UNVERIFIED`` delta lamp, a
      ``PARTIAL`` lamp with no structure moving >= γ toward target (a
      zero-motion body), and an absent or non-rising ``field-heal`` all FAIL —
      FALSIFIED IF any of them yields PASS.

The client is a REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) with a temp chain per module (the campaign
chain is never touched, UI_DESIGN §7.11).  Nothing is mocked: every fixture is
the build's own artefact (the recorded LIVE capture + the estate's own lanes);
the synthetic face sets are the verdict function's OWN unit fixtures (they
carry the comparator's REAL row shapes, never a re-derived verdict).
"""
from __future__ import annotations

import json
import secrets
import sys
import tempfile
import threading
import urllib.request
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
CAMPAIGN_DIR = UI_DIR.parent
for _p in (str(UI_DIR), str(CAMPAIGN_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import server as srv                                     # noqa: E402
from terminal_bridge import ConsoleRegistry  # noqa: E402
from battery.live_harness import (                        # noqa: E402
    LIVE_FACES, LIVE_SESSIONS, ReadPathGuard, UIReadFace,
    _spec, derive_live_verdict, read_live_verdict, run_live_through_ui,
)
from phibed.verify_delta import (                          # noqa: E402
    AGG_PARTIAL, V_REGRESSED, V_UNVERIFIED, V_VERIFIED,
)

#: The plan's §4.5 verdict codes (the calibration's OWN marks, imported).
CALIBRATED = "[CALIBRATED]"
ABSENT = "[ABSENT]"


def _passing_faces():
    """A synthetic face set that clears the harness's WHOLE bar.

    This is the verdict function's OWN unit fixture: the faces carry the
    comparator's REAL row shapes (a delta row with ``|delta| >= γ`` toward
    target, a carried ``field-heal`` with ``delta > 0``), never a re-derived
    verdict.  It lets a falsifier isolate ONE face's branch without the real
    session's (deterministic, zero-motion) map delta.
    """
    return {
        "map": {"status": "ready", "has_room": True, "has_body": True,
                "body": {"n_structures": 43}},
        "census": {"status": "ready", "balanced": True,
                   "counts": {"out": 1, "in": 1}},
        "delta": {"status": "ready", "verdict": V_VERIFIED,
                  "structures": {"heart": {"before": 0.5, "after": 0.52,
                                           "delta": 0.02, "target": 0.95,
                                           "verdict": V_VERIFIED}},
                  "effects": [{}]},
        "field-heal": {"status": "ready", "delta": 0.1767,
                       "C_before": 0.6180339887498949, "C_after": 0.7947,
                       "C_target": 0.95},
        "calibration": {"status": None, "verdict": CALIBRATED,
                        "refused": False},
    }


def _routes_from(faces, skip=()):
    """Bound UI routes for a synthetic face set (the read-face seam)."""
    return {name: (lambda f=face: f) for name, face in faces.items()
            if name not in skip}


# ---------------------------------------------------------------------------
# The fixtures (the build's own artefacts; a temp chain + isolated stores)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module", autouse=True)
def isolated_live_stores(tmp_path_factory):
    """Re-point every LIVE store the session's lanes touch at a temp tree.

    A proving run never writes into the campaign's live ``datasets/`` lanes
    (UI_DESIGN §7.11): the session-map store, the roster store, the baseline
    registry and the field carry all live under ``tmp_path_factory``.
    """
    mp = pytest.MonkeyPatch()
    base = tmp_path_factory.mktemp("live-harness-stores")
    mp.setenv("PHIBED_SESSION_MAP_DIR", str(base / "session_map"))
    mp.setenv("PHIBED_NANOID_ROSTER_DIR", str(base / "roster"))
    mp.setenv("PHIBED_BASELINE_STORE", str(base / "baselines.json"))
    mp.setenv("PHIBED_FIELD_STATE", str(base / "field_state.json"))
    yield base
    mp.undo()


@pytest.fixture()
def live_env(tmp_path):
    """A console on a temp chain (the idle/empty-chain probe target)."""
    registry = ConsoleRegistry()
    console = registry.get("ui-live-console",
                           chain_path=tmp_path / "chain.jsonl",
                           chain_dir=tmp_path / "sessions")
    return {"console": console, "tmp": tmp_path}


@pytest.fixture(scope="module")
def drifted_calibration():
    """A REAL drifted calibration face: the calibration lane's OWN
    ``calibrate_structure`` over a PERTURBED reference tree (the atlas
    calibration test's ``_perturb`` technique).

    The drift is computed by the real lane (``R2_CALIBRATION_DRIFT_REFUSED``),
    never a fabricated ``[ABSENT]`` dict.
    """
    from phibed.atlas import calibration as cal

    refs = cal._reference_tree_impl()
    bad = json.loads(json.dumps(refs))
    # perturb the femur's longest bounding-box edge so the OpenSim scale and
    # the render bounds drift from the references
    bad["mesh_reference.json"]["structures"]["FMA9611"]["bounds_mm"][1][2] += 1.0
    rep = cal.calibrate_structure("femur", refs=bad, check_seal=False)
    assert rep["verdict"] == cal.ABSENT, rep
    assert rep["refused"] is True
    assert rep["refusal_code"] == cal.R2_CALIBRATION_DRIFT_REFUSED
    return rep


class _ApiClient:
    """A REAL loopback HTTP client over the UI's own HTTP server (port 0)."""

    def __init__(self, chain_path, chain_dir):
        state = srv.AppState(secrets.token_urlsafe(16))
        state.registry.get("ui-live-route", chain_path=Path(chain_path),
                           chain_dir=Path(chain_dir))
        self._httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler,
                                           state, ws_port=0)
        self._port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever,
                                        daemon=True, name="ui-live-http")
        self._thread.start()

    def get(self, path: str):
        sep = "&" if "?" in path else "?"
        url = (f"http://127.0.0.1:{self._port}{path}{sep}"
               "console=ui-live-route")
        with urllib.request.urlopen(url, timeout=180) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def close(self):
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=10)


@pytest.fixture()
def route_client(tmp_path):
    client = _ApiClient(tmp_path / "chain.jsonl", tmp_path / "sessions")
    yield client
    client.close()


@pytest.fixture(scope="module")
def ran_live_session():
    """ONE module-scoped live session, run through the estate's OWN lanes on
    the recorded LIVE capture (the end-to-end proof the route later reads)."""
    registry = ConsoleRegistry()
    base = Path(tempfile.mkdtemp(prefix="ui-live-session-"))
    console = registry.get("ui-live-session",
                           chain_path=base / "chain.jsonl",
                           chain_dir=base / "sessions")
    out = run_live_through_ui(LIVE_SESSIONS["live_session"], console=console,
                              run_direct=True)
    return {"out": out, "console": console, "base": base}


# ---------------------------------------------------------------------------
# (a) the first live session end-to-end: the honest measured-motion verdict
# ---------------------------------------------------------------------------
def test_the_first_live_session_is_the_honest_zero_motion_fail(ran_live_session):
    """The first live session's UI verdict under the measured-motion bar.

    The recorded live capture's two maps are IDENTICAL (the body lane is a
    deterministic stand-in), so the delta carries ZERO motion: the lamp is
    PARTIAL (one at-target static reading, the rest UNVERIFIED) and every
    structure's delta is 0.0.  The carried field-heal DID rise, but the body
    did not move — so the honest verdict is FAIL, and the direct "stages ran"
    ok (True) does NOT match the stricter UI bar (the seam the P6 review found:
    a zero-motion body was dressed as a live green pass).
    """
    out = ran_live_session["out"]
    assert out.verdict == "FAIL", out.spoken
    assert out.direct_pass is True
    assert out.match is False          # the direct "stages ran" != the UI's bar
    assert out.guard_ok is True
    # the verdict's provenance is exactly the UI's read faces
    assert set(out.provenance) <= set(LIVE_FACES)
    assert {"map", "census", "delta", "field-heal",
            "calibration"} <= set(out.provenance)
    # the live scan's Stage-1 joint map (the room + the body it sits in)
    map_face = out.reads["map"]
    assert map_face["status"] == "ready"
    assert map_face["has_room"] is True and map_face["has_body"] is True
    assert map_face["body"]["n_structures"] >= 1
    # the application census balances (Law 7: out == in)
    census = out.reads["census"]
    assert census["status"] == "ready"
    assert census["balanced"] is True
    assert census["counts"]["out"] == census["counts"]["in"]
    # the delta is a REAL lamp but carries ZERO motion: PARTIAL, every
    # structure's delta 0.0; the VERIFIED rows are at-target static readings
    # (|target − after| <= γ), NOT motion
    delta = out.reads["delta"]
    assert delta["status"] == "ready"
    assert delta["verdict"] == AGG_PARTIAL, delta["verdict"]
    rows = [r for r in (delta.get("structures") or {}).values()
            if isinstance(r, dict)]
    assert rows, "the delta face carries the per-structure rows"
    assert all(row.get("delta") == 0.0 for row in rows), [
        (name, row.get("delta"))
        for name, row in (delta.get("structures") or {}).items()]
    verified = [row for row in rows if row.get("verdict") == V_VERIFIED]
    assert verified and all(row.get("delta") == 0.0 for row in verified), verified
    assert delta["effects"], "the diagnosis one-scan rows ride the delta face"
    # the carried field's OWN measured delta DID rise (the field-heal face)
    heal = out.reads["field-heal"]
    assert heal["status"] == "ready"
    assert heal["delta"] > 0.0
    assert heal["C_after"] > heal["C_before"]
    # the calibration face is the UI's OWN rendered report
    assert out.reads["calibration"]["verdict"] == CALIBRATED
    # the spoken names the zero-motion bar
    assert "ZERO" in out.spoken or "zero-motion" in out.spoken


def test_the_live_session_receipts_are_read_from_the_chain(ran_live_session):
    """The live receipts the verdict reads are the chain's OWN seals — the
    session-map (the scan), the diagnosis-suite (the one-scan rows), the
    nanoid-census (the application) and the field-heal (the carried delta)."""
    from phibed.receipts.chain import ReceiptChain
    chain = ReceiptChain(ran_live_session["console"].chain_path)
    receipts = [r.get("report") or {} for r in chain._receipts()]
    kinds = [r.get("kind") for r in receipts]
    assert kinds.count("session-map") >= 2, kinds       # the scan + the after
    assert "diagnosis-suite" in kinds, kinds
    assert "nanoid-census" in kinds, kinds
    assert "field-heal" in kinds, kinds
    # the carried field's OWN measured delta moved TOWARD C_TARGET (the live
    # session's real measurement, sealed as the field-heal receipt)
    heal = next(r["heal"] for r in receipts if r.get("kind") == "field-heal")
    assert heal["delta"] > 0.0
    assert heal["C_after"] > heal["C_before"]
    assert heal["C_target"] == 0.95
    assert heal["floor"] == 0.6180339887498949


# ---------------------------------------------------------------------------
# (b) the falsifier: a broken read path FAILS — the harness never re-derives
# ---------------------------------------------------------------------------
def test_the_live_verdict_is_derived_from_the_read_faces_alone():
    """The verdict function receives the faces + the guard — never the live
    session's direct result — so it cannot re-derive; a broken guard fails a
    session whose faces all pass."""
    guard = ReadPathGuard()
    payloads = {
        "map": {"status": "ready", "has_room": True, "has_body": True,
                "body": {"n_structures": 43}},
        "census": {"status": "ready", "balanced": True,
                   "counts": {"out": 1, "in": 1}},
        "delta": {"status": "ready", "verdict": "VERIFIED",
                  "structures": {"heart": {"before": 0.5, "after": 0.52,
                                           "delta": 0.02, "target": 0.95}},
                  "effects": [{}]},
        "field-heal": {"status": "ready", "delta": 0.1767,
                       "C_before": 0.6180339887498949, "C_after": 0.7947},
        "calibration": {"status": None, "verdict": CALIBRATED, "refused": False},
    }
    faces = {name: guard.read(name, lambda p=p: p) for name, p in payloads.items()}
    verdict, provenance, spoken = derive_live_verdict(faces, guard)
    assert verdict == "PASS"
    assert provenance == list(payloads)
    assert "UI readback is PASS" in spoken

    # the falsifier: a broken read path FAILS even though every face passes
    guard.broken.append({"face": "calibration",
                         "error": "ValueError: the read path is broken"})
    verdict2, _, spoken2 = derive_live_verdict(faces, guard)
    assert verdict2 == "FAIL"
    assert "BROKEN" in spoken2


# ---------------------------------------------------------------------------
# (f) the MEASURED-MOTION bar: the delta lamp + the carried field-heal
# ---------------------------------------------------------------------------
def _verdict_of(faces):
    """Derive a verdict from a synthetic face set through a REAL guard."""
    guard = ReadPathGuard()
    reads = {name: guard.read(name, lambda p=face: face)
             for name, face in faces.items()}
    return derive_live_verdict(reads, guard)


def test_the_delta_lamp_falsifiers_fail_a_passing_face():
    """``REGRESSED`` and ``UNVERIFIED`` delta lamps FAIL even when every other
    face passes — a measured retreat and a zero-motion body are never dressed
    as progress."""
    base = _passing_faces()
    for lamp in (V_REGRESSED, V_UNVERIFIED):
        faces = dict(base)
        faces["delta"] = {"status": "ready", "verdict": lamp,
                          "structures": {"heart": {"before": 0.5, "after": 0.5,
                                                   "delta": 0.0,
                                                   "target": 0.95}},
                          "effects": [{}]}
        verdict, _, spoken = _verdict_of(faces)
        assert verdict == "FAIL", (lamp, spoken)
        assert lamp in spoken


def test_the_zero_motion_body_fails_even_with_a_real_lamp():
    """A ``PARTIAL`` lamp with no structure moving >= γ toward target FAILs —
    an at-target static reading (delta 0) is not motion (the P6 critical)."""
    faces = _passing_faces()
    faces["delta"] = {
        "status": "ready", "verdict": AGG_PARTIAL,
        "structures": {
            "heart": {"before": 0.95, "after": 0.95, "delta": 0.0,
                      "target": 0.95, "verdict": V_VERIFIED},
            "lung": {"before": 0.5, "after": 0.5, "delta": 0.0,
                     "target": 0.95, "verdict": V_UNVERIFIED},
        },
        "effects": [{}]}
    verdict, _, spoken = _verdict_of(faces)
    assert verdict == "FAIL", spoken
    assert "ZERO" in spoken or "zero-motion" in spoken


def test_a_real_motion_row_passes_even_under_a_partial_lamp():
    """The control for the OR branch: a ``PARTIAL`` lamp with >= 1 structure
    moving >= γ toward target PASSES (the bar is real motion, not the
    aggregate label)."""
    faces = _passing_faces()
    faces["delta"] = {
        "status": "ready", "verdict": AGG_PARTIAL,
        "structures": {
            "heart": {"before": 0.5, "after": 0.52, "delta": 0.02,
                      "target": 0.95, "verdict": V_VERIFIED},
            "lung": {"before": 0.5, "after": 0.5, "delta": 0.0,
                     "target": 0.95, "verdict": V_UNVERIFIED},
        },
        "effects": [{}]}
    verdict, _, spoken = _verdict_of(faces)
    assert verdict == "PASS", spoken


def test_the_field_heal_falsifiers_fail_a_passing_face():
    """An absent, non-positive or non-rising carried heal FAILs — the carried
    field must measurably rise (``delta > 0`` AND ``C_after > C_before``)."""
    base = _passing_faces()
    bad_heals = (
        {"status": "absent", "spoken": "no field-heal receipt"},
        {"status": "ready", "delta": 0.0, "C_before": 0.7947, "C_after": 0.7947},
        {"status": "ready", "delta": -0.01, "C_before": 0.7947,
         "C_after": 0.7847},
        {"status": "ready", "delta": 0.1767, "C_before": 0.7947,
         "C_after": 0.618},
        {"status": "ready", "delta": 0.1767, "C_before": 0.7947,
         "C_after": 0.7947},
    )
    for heal in bad_heals:
        faces = dict(base)
        faces["field-heal"] = heal
        verdict, _, spoken = _verdict_of(faces)
        assert verdict == "FAIL", (heal, spoken)


def test_a_missing_delta_or_census_or_map_still_fails():
    """The pre-existing bars hold beside the new one: a missing map, census or
    delta is [ABSENT]-spoken and FAILs."""
    for missing in ("map", "census", "delta"):
        faces = _passing_faces()
        faces[missing] = {"status": "absent"}
        verdict, _, spoken = _verdict_of(faces)
        assert verdict == "FAIL", (missing, spoken)


def test_a_raising_live_read_breaks_the_guard(ran_live_session):
    """A UI read that RAISES is recorded by the guard as BROKEN and FAILS the
    live session — never re-derived to a pass.  The other faces are a synthetic
    set that clears the whole bar, so the broken read is the ONLY fault."""

    def _boom():
        raise ValueError("the live read path is broken")

    out = run_live_through_ui(
        LIVE_SESSIONS["live_session"], console=ran_live_session["console"],
        direct=ran_live_session["out"].record,
        routes={**_routes_from(_passing_faces()), "map": _boom})
    assert out.direct_pass is True
    assert out.guard_ok is False
    assert out.verdict == "FAIL"
    assert "BROKEN" in out.spoken
    assert out.reads["map"] is None               # the raised read is data


def test_a_corrupt_live_receipt_fails_the_live_session(ran_live_session,
                                                       tmp_path):
    """A parseable-but-CORRUPT ``session-map`` receipt (the freshest scan's
    room half a string + its epoch MISSING) surfaces the UI's ERROR face and
    FAILS the live session — the harness READS the receipt, never re-derives a
    clean one.  The corrupt receipt is appended to a COPY of the session's
    chain (the module's live-session chain stays clean)."""
    from phibed.receipts.chain import ReceiptChain

    base = ran_live_session["base"]
    copy_dir = tmp_path / "corrupt-chain"
    copy_dir.mkdir()
    chain_path = copy_dir / "chain.jsonl"
    chain_path.write_text((base / "chain.jsonl").read_text(encoding="utf-8"),
                          encoding="utf-8")
    registry = ConsoleRegistry()
    console = registry.get("ui-live-corrupt", chain_path=chain_path,
                           chain_dir=copy_dir / "sessions")

    out = run_live_through_ui(
        LIVE_SESSIONS["live_session"], console=console,
        direct=ran_live_session["out"].record,
        routes=_routes_from(_passing_faces(), skip=("map",)))
    assert out.verdict == "PASS", out.spoken   # the clean chain's map is ready

    # append a REAL corrupt receipt through the REAL chain (the freshest map)
    chain = ReceiptChain(chain_path)
    good = {"kind": "session-map", "provenance": "instrument",
            "model": {"version": "phibed-session-map-v1",
                      "calibration_id": "phi-bed-2026-11",
                      "physics": "classical", "label": "[DECLARED]"},
            "session_map": {"schema": "phibed/session-map-v1",
                            "room": "corrupt-not-a-dict",
                            "body": {"n_structures": 1,
                                     "structures": [{"name": "probe"}]},
                            "roster": ["operator"]}}
    chain.append(good)

    out2 = run_live_through_ui(
        LIVE_SESSIONS["live_session"], console=console,
        direct=ran_live_session["out"].record, run_direct=False,
        routes=_routes_from(_passing_faces(), skip=("map",)))
    assert out2.verdict == "FAIL"
    assert out2.reads["map"]["status"] == "error"   # the receipt is unreadable
    assert "error" in out2.spoken.lower() or "not ready" in out2.spoken


# ---------------------------------------------------------------------------
# (c) a missing live datum is [ABSENT]-spoken and FAILS
# ---------------------------------------------------------------------------
def test_an_idle_console_is_absent_spoken_never_a_fabricated_pass(live_env):
    """No live receipts on the chain -> the UI's faces are ABSENT and the live
    session FAILS with [ABSENT] spoken — never a fabricated pass (Law 171)."""
    out = run_live_through_ui(LIVE_SESSIONS["live_session"],
                              console=live_env["console"], run_direct=False)
    assert out.verdict == "FAIL"
    assert out.guard_ok is True                    # the read path is healthy
    assert out.reads["map"]["status"] == "absent"
    assert out.reads["census"]["status"] == "absent"
    assert out.reads["delta"]["status"] == "absent"
    assert out.reads["field-heal"]["status"] == "absent"
    assert "[ABSENT]" in out.spoken or "absent" in out.spoken.lower()


def test_a_live_lane_whose_capture_is_absent_is_absent_spoken():
    """A live lane with no recorded capture is a MISSING LIVE DATUM: the
    session's OWN record is [ABSENT]-spoken (never an invented scan).  The
    REAL ``run_live_session`` absent branch runs — no stub record."""
    spec = _spec("live_absent", "a live lane with no capture", None, "[ABSENT]")
    registry = ConsoleRegistry()
    base = Path(tempfile.mkdtemp(prefix="ui-live-absent-"))
    console = registry.get("ui-live-absent",
                           chain_path=base / "chain.jsonl",
                           chain_dir=base / "sessions")
    out = run_live_through_ui(spec, console=console, run_direct=True)
    assert out.direct_pass is False
    assert out.verdict == "FAIL"
    assert out.record.get("absent") is True
    assert out.record.get("refused") is True


# ---------------------------------------------------------------------------
# (d) a drifted calibration FAILS the live session through the UI
# ---------------------------------------------------------------------------
def test_a_drifted_calibration_fails_the_live_session_through_the_ui(
        ran_live_session, drifted_calibration):
    """The calibration face is a REAL drift (``[ABSENT]``): the live session
    FAILS through the UI even though every other face clears the whole bar — a
    drift is never silently clamped and never dressed as a real calibration."""
    assert drifted_calibration["verdict"] == ABSENT
    out = run_live_through_ui(
        LIVE_SESSIONS["live_session"], console=ran_live_session["console"],
        direct=ran_live_session["out"].record,
        routes={**_routes_from(_passing_faces()),
                "calibration": lambda: drifted_calibration})
    assert out.direct_pass is True               # the live session itself runs
    assert out.verdict == "FAIL"                 # the drift fails it via the UI
    assert ABSENT in out.spoken
    assert out.reads["calibration"]["verdict"] == ABSENT


def test_the_green_calibration_does_not_fail_the_live_session(ran_live_session):
    """The control for the drift falsifier: the UI's OWN green calibration face
    leaves a bar-clearing live session PASS (a drift fails; a green does not)."""
    out = run_live_through_ui(
        LIVE_SESSIONS["live_session"], console=ran_live_session["console"],
        direct=ran_live_session["out"].record,
        routes=_routes_from(_passing_faces()))
    assert out.verdict == "PASS", out.spoken
    assert out.reads["calibration"]["verdict"] == CALIBRATED


# ---------------------------------------------------------------------------
# (e) the route is READ-ONLY: it derives, it never runs a live lane
# ---------------------------------------------------------------------------
def test_the_ui_live_route_is_read_only(route_client):
    """An idle console (no live session has run) -> the route derives FAIL from
    the idle read faces — it NEVER runs a live lane to manufacture a pass."""
    status, body = route_client.get("/api/ui-live?live=live_session")
    assert status == 200
    assert body["verdict"] == "FAIL"
    assert body["guard"]["ok"] is True            # the read path is healthy
    assert body["reads"]["map"]["status"] == "absent"
    assert body["reads"]["field-heal"]["status"] == "absent"
    assert "absent" in body["spoken"].lower()


def test_the_ui_live_route_reads_a_real_live_session(ran_live_session, tmp_path):
    """The route reads the SAME derived verdict the harness's read-only face
    serves (the route is the harness's read face) — the honest zero-motion FAIL
    under the measured-motion bar."""
    base = ran_live_session["base"]
    client = _ApiClient(base / "chain.jsonl", base / "sessions")
    try:
        status, body = client.get("/api/ui-live?live=live_session")
        status_heal, heal = client.get("/api/field-heal")
    finally:
        client.close()
    assert status == 200
    assert body["verdict"] == "FAIL", body["spoken"]
    assert body["reads"]["field-heal"]["status"] == "ready"
    # the carried-heal endpoint serves the SAME receipt the harness reads
    assert status_heal == 200
    assert heal["status"] == "ready"
    assert heal["delta"] > 0.0
    assert heal["C_after"] > heal["C_before"]
    console = ran_live_session["console"]
    direct = read_live_verdict(console)
    assert body["verdict"] == direct["verdict"]
    assert body["provenance"] == direct["provenance"]
    assert body["guard"] == direct["guard"]


# ---------------------------------------------------------------------------
# The registry (ONE modelled live session, labelled — declared honestly)
# ---------------------------------------------------------------------------
def test_the_live_registry_is_one_modelled_session_with_labels():
    """The registry carries the plan's §4.5 live-lane LABELS over ONE modelled
    live session: every label names a recorded live capture and runs the same
    estate lanes (the ids are labels, not eight distinct runners).

    It ALSO carries ``live_heal_work`` — the ONE lane that DECLARES work
    (``LiveSpec.work``, the green gate): the same estate stages with the P5
    treatment applied between the maps.  The §4.5 labels above declare NO
    work (their two maps bracket nothing; their body does not move — the
    honest zero-motion FAIL), and that split is declared in the registry,
    never silent.  The assertions below cover the §4.5 labels.
    """
    expected = ("live_session", "full_session", "live_heal", "live_heal_full",
                "squad_heal_full", "live_nanoweaver", "echolocation",
                "phi_coupling")
    for live_id in expected:
        assert live_id in LIVE_SESSIONS, live_id
        assert LIVE_SESSIONS[live_id].capture is not None
    # the harness's read faces are the UI's OWN report faces (the carried
    # field-heal rides beside the map/census/delta/calibration)
    assert set(LIVE_FACES) == {"map", "census", "delta", "field-heal",
                               "calibration"}
    assert UIReadFace is not None
