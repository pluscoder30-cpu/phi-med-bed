# -*- coding: utf-8 -*-
"""tests/test_ui_harness.py — THE UI MODELING HARNESS (the plan's P4b, §4.2).

The harness runs an estate battery and derives its verdict from the UI's READ
FACE — the battery's WRITTEN result receipt + the rendered calibration + the
receipt-chain views (the T13 rule: the UI reads the receipts, never re-derives).
Every claim carries its falsified-if:

 (a) the FIRST BATTERY (F2) end-to-end: its UI verdict == its direct verdict
     (green), and the verdict's provenance is exactly the UI read faces —
     FALSIFIED IF they differ, or the provenance is not the UI's read face;
 (b) the harness READS, never re-derives: a CORRUPT written receipt (a read
     that raises) and an ABSENT receipt (a face that is not ready) both FAIL
     the battery even though the direct run PASSES — FALSIFIED IF a broken
     read path still yields PASS (the harness would then be re-deriving);
 (c) a DRIFTED calibration (``[ABSENT]``) FAILS the battery through the UI —
     FALSIFIED IF a drift passes, is clamped, or is dressed as a real
     calibration.  The drift fixture is REAL: the calibration lane's OWN
     ``calibrate_structure`` over a PERTURBED reference tree (the atlas
     calibration test's ``_perturb`` technique), never a fabricated dict;
 (d) the ``/api/ui-battery`` route is READ-ONLY: it derives the verdict from
     the console's last run + the calibration + the receipts and NEVER runs a
     battery — FALSIFIED IF an idle console yields a PASS;
 (e) the CORPORATE battery runs through the UI's OWN command surface (the
     WebSocket bridge + the ``battery --corporate`` CLI command) and its UI
     readback matches the direct run — FALSIFIED IF the bridge path and the
     direct path disagree.

The client is a REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) with a temp chain per module (the campaign
chain is never touched, UI_DESIGN §7.11).  Nothing is mocked: every fixture is
the build's own artefact.
"""
from __future__ import annotations

import json
import secrets
import sys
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
from terminal_bridge import BridgeServer, ConsoleRegistry  # noqa: E402
from battery.ui_harness import (                         # noqa: E402
    ALL_FACES, BATTERIES, CORE_FACES, ReadPathGuard, UIReadFace,
    battery_readback, derive_verdict, read_verdict, run_through_ui,
    result_readback,
)

#: The plan's §4.2 verdict codes (the calibration's OWN marks, imported).
CALIBRATED = "[CALIBRATED]"
ABSENT = "[ABSENT]"


# ---------------------------------------------------------------------------
# The fixtures (the build's own artefacts; a temp chain per module)
# ---------------------------------------------------------------------------
@pytest.fixture()
def harness_env(tmp_path):
    """A console on a temp chain + the UI's bridge (the command surface)."""
    registry = ConsoleRegistry()
    console = registry.get("ui-harness-console",
                           chain_path=tmp_path / "chain.jsonl",
                           chain_dir=tmp_path / "sessions")
    bridge = BridgeServer(registry, "ui-harness-token", port=0)
    return {"console": console, "bridge": bridge, "tmp": tmp_path}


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
        state.registry.get("ui-harness-route", chain_path=Path(chain_path),
                           chain_dir=Path(chain_dir))
        self._httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler,
                                           state, ws_port=0)
        self._port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever,
                                        daemon=True, name="ui-harness-http")
        self._thread.start()

    def get(self, path: str):
        sep = "&" if "?" in path else "?"
        url = (f"http://127.0.0.1:{self._port}{path}{sep}"
               "console=ui-harness-route")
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


# ---------------------------------------------------------------------------
# (a) the first battery end-to-end: the UI verdict == the direct verdict
# ---------------------------------------------------------------------------
def test_the_first_battery_ui_verdict_matches_its_direct_run(harness_env):
    spec = BATTERIES["f2"]
    assert spec.result_id == "f2"
    out = run_through_ui(spec, console=harness_env["console"],
                         bridge=harness_env["bridge"], run_direct=True)

    assert out.verdict == "PASS", out.spoken
    assert out.direct_pass is True
    assert out.match is True                     # the UI readback == the direct run
    assert out.guard_ok is True
    # the verdict's provenance is exactly the UI's read faces
    assert set(out.provenance) <= set(CORE_FACES)
    assert {"result", "calibration"} <= set(out.provenance)
    # the face the verdict was computed from is the battery's OWN written
    # receipt (its result JSON), read as written
    result_face = out.reads["result"]
    assert result_face["status"] == "ready"
    assert result_face["result"]["id"] == "f2"
    assert result_face["result"]["pass"] is True
    assert result_face["source"] == "written-result"
    # the calibration face is the UI's OWN rendered report
    assert out.reads["calibration"]["verdict"] == CALIBRATED


def test_the_verdict_is_derived_from_the_read_faces_alone():
    """The verdict function receives the faces + the guard — never the
    battery's direct result — so it cannot re-derive; a broken guard fails a
    battery whose faces all pass."""
    guard = ReadPathGuard()
    payloads = {
        "battery": {"status": "ready", "source": "last run",
                    "result": {"pass": True, "n_pass_rows": 25,
                               "n_rows": 25}},
        "calibration": {"status": None, "verdict": CALIBRATED,
                        "refused": False},
        "map": {"status": "absent", "spoken": "absent"},
        "census": {"status": "absent", "spoken": "absent"},
        "delta": {"status": "absent", "verdict": "UNMEASURED"},
    }
    faces = {name: guard.read(name, lambda p=p: p)
             for name, p in payloads.items()}
    verdict, provenance, spoken = derive_verdict(faces, guard, battery_readback)
    assert verdict == "PASS"
    assert provenance == list(payloads)
    assert "UI readback is PASS" in spoken

    # the falsifier: a broken read path FAILS even though every face passes
    guard.broken.append({"face": "calibration",
                         "error": "ValueError: the read path is broken"})
    verdict2, _, spoken2 = derive_verdict(faces, guard, battery_readback)
    assert verdict2 == "FAIL"
    assert "BROKEN" in spoken2


# ---------------------------------------------------------------------------
# (b) the falsifier: a broken read path FAILS — the harness never re-derives
# ---------------------------------------------------------------------------
def test_a_corrupt_receipt_fails_the_battery_even_though_the_direct_run_passes(
        harness_env, tmp_path):
    """The read path is BROKEN (the written receipt is corrupt): the UI's
    receipt read returns its ERROR face and the battery FAILS — while the
    direct run PASSES.  A harness that re-derived would PASS here; this is the
    falsifier.
    """
    corrupt = tmp_path / "corrupt-results"
    corrupt.mkdir()
    (corrupt / "f2.json").write_text("{not json", encoding="utf-8")

    out = run_through_ui(BATTERIES["f2"], console=harness_env["console"],
                         bridge=harness_env["bridge"], run_direct=True,
                         results_dir=corrupt)
    assert out.direct_pass is True               # the battery itself passes
    assert out.verdict == "FAIL"
    assert out.reads["result"]["status"] == "error"   # the receipt is unreadable
    assert "not ready" in out.spoken


def test_a_raising_read_breaks_the_guard(harness_env):
    """The falsifier's sharp edge: a UI read that RAISES is recorded by the
    guard as BROKEN and FAILS the battery — never re-derived to a pass."""

    def _boom():
        raise ValueError("the read path is broken")

    out = run_through_ui(BATTERIES["f2"], console=harness_env["console"],
                         bridge=harness_env["bridge"], run_direct=True,
                         routes={"result": _boom})
    assert out.direct_pass is True
    assert out.guard_ok is False
    assert out.verdict == "FAIL"
    assert "BROKEN" in out.spoken
    assert out.reads["result"] is None           # the raised read is data


def test_an_absent_receipt_fails_the_battery_never_a_fabricated_pass(
        harness_env, tmp_path):
    """An ABSENT written receipt (the battery's result artefact is not there)
    is ABSENT-spoken and FAILS the battery — never a fabricated pass."""
    absent = tmp_path / "absent-results"          # no f2.json under here
    absent.mkdir()
    out = run_through_ui(BATTERIES["f2"], console=harness_env["console"],
                         bridge=harness_env["bridge"], run_direct=True,
                         results_dir=absent)
    assert out.direct_pass is True
    assert out.verdict == "FAIL"
    assert out.reads["result"]["status"] == "absent"
    assert "not ready" in out.spoken


# ---------------------------------------------------------------------------
# (c) a drifted calibration FAILS the battery through the UI
# ---------------------------------------------------------------------------
def test_a_drifted_calibration_fails_the_battery_through_the_ui(
        harness_env, drifted_calibration):
    """The calibration face is a REAL drift (``[ABSENT]``): the battery FAILS
    through the UI even though its own direct run PASSES — a drift is never
    silently clamped and never dressed as a real calibration."""
    assert drifted_calibration["verdict"] == ABSENT
    out = run_through_ui(BATTERIES["f2"], console=harness_env["console"],
                         bridge=harness_env["bridge"], run_direct=True,
                         routes={"calibration": lambda: drifted_calibration})
    assert out.direct_pass is True               # the battery itself passes
    assert out.verdict == "FAIL"                 # the drift fails it via the UI
    assert ABSENT in out.spoken
    assert out.reads["calibration"]["verdict"] == ABSENT


def test_the_green_calibration_does_not_fail_the_battery(harness_env):
    """The control for the drift falsifier: the UI's OWN green calibration
    face leaves the passing battery PASS (a drift fails; a green does not)."""
    out = run_through_ui(BATTERIES["f2"], console=harness_env["console"],
                         bridge=harness_env["bridge"], run_direct=True)
    assert out.verdict == "PASS"
    assert out.reads["calibration"]["verdict"] == CALIBRATED


# ---------------------------------------------------------------------------
# (d) the route is READ-ONLY: it derives, it never runs a battery
# ---------------------------------------------------------------------------
def test_the_ui_battery_route_is_read_only(route_client):
    """An idle console (no battery has run) -> the route derives FAIL from the
    idle read face — it NEVER runs a battery to manufacture a pass."""
    status, body = route_client.get("/api/ui-battery?battery=f2")
    assert status == 200
    assert body["verdict"] == "FAIL"
    assert body["guard"]["ok"] is True            # the read path is healthy
    assert body["reads"]["battery"]["status"] == "idle"
    assert "not ready" in body["spoken"]


def test_the_battery_result_route_reads_the_written_receipt(route_client):
    """``/api/battery/result?id=f2`` reads the battery's OWN written result
    JSON (its receipt) as written; an absent id is ABSENT-spoken."""
    # the f2 receipt is written by the battery's own run (the harness above
    # ran it); read it through the UI's read face
    assert (CAMPAIGN_DIR / "battery" / "results" / "f2.json").exists()
    status, body = route_client.get("/api/battery/result?id=f2")
    assert status == 200
    assert body["status"] == "ready"
    assert body["source"] == "written-result"
    assert body["result"]["id"] == "f2"
    assert body["result"]["pass"] is True

    status, absent = route_client.get("/api/battery/result?id=no_such_battery")
    assert status == 200
    assert absent["status"] == "absent"
    assert absent["spoken"].strip()


def test_read_verdict_matches_the_route_body(route_client):
    """The harness's read-only ``read_verdict`` and the route serve the same
    derived verdict (the route is the harness's read face)."""
    _, route_body = route_client.get("/api/ui-battery?battery=f2")
    console = route_client._httpd.state.registry.get("ui-harness-route")
    direct = read_verdict(console)
    assert route_body["verdict"] == direct["verdict"]
    assert route_body["provenance"] == direct["provenance"]
    assert route_body["guard"] == direct["guard"]


# ---------------------------------------------------------------------------
# (e) the corporate battery through the UI's OWN command surface
# ---------------------------------------------------------------------------
def test_the_corporate_battery_runs_through_the_ui_command_surface(harness_env):
    """The estate's core battery runs through the WebSocket bridge + the
    ``battery --corporate`` CLI command; the UI's ``/api/battery`` readback
    (the console's last run) matches the direct run."""
    spec = BATTERIES["corporate"]
    assert spec.argv == ("battery", "--corporate")
    out = run_through_ui(spec, console=harness_env["console"],
                         bridge=harness_env["bridge"], run_direct=False)
    assert out.verdict == "PASS", out.spoken
    assert out.direct_pass is True
    assert out.match is True
    # the UI's battery panel read the bridge's run (the console's last run)
    assert out.reads["battery"]["status"] == "ready"
    assert out.reads["battery"]["source"] == "last run"
    assert out.reads["battery"]["result"]["mode"] == "corporate"
    # and the written receipt the harness read is the same run's result
    assert out.reads["result"]["result"]["pass"] is True
    assert out.reads["result"]["source"] == "written-result"


def test_the_harness_registry_spans_the_estate():
    """The scaling registry names the plan's §4.2 estate (F1-F8 · corporate ·
    gate-4 · SW-replaces-HW · DoD · families A-J · quotas Q1-Q4 · devices)."""
    expected = (["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "full",
                 "corporate", "gate4", "sw_replaces_hw", "dod", "devices"]
                + [f"family_{c}" for c in "abcdefghij"]
                + ["q1", "q2", "q3", "q4"])
    for battery_id in expected:
        assert battery_id in BATTERIES, battery_id
        assert BATTERIES[battery_id].direct is not None
    # the first battery's faces are the harness's core read faces
    assert set(CORE_FACES) <= set(ALL_FACES)
    assert UIReadFace is not None
