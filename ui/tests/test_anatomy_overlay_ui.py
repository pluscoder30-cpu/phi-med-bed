# -*- coding: utf-8 -*-
"""tests/test_anatomy_overlay_ui.py — the ANATOMY overlay + zoom proving test
(the plan's P3b).

  1. the server's ``/api/anatomy/overlay`` serves the nanobot overlay payload
     (the real roster's nanoids mapped to the anatomy's mm anchors, colored by
     the roster's own verdicts, carrying the session map's own readings);
  2. the payload PARSES in the UI's shape: every nanobot carries the fields the
     renderer reads, and every anchor lies inside the anatomy plate;
  3. the panel's overlay + zoom renderer is wired: ``index.html`` carries the
     detail element, ``app.js`` imports the pure geometry module and binds the
     wheel zoom + the pointer naming/detail;
  4. the pure geometry module passes its node proving test (the pointer-
     anchored zoom invariant, the verdict colours, the detail's [ABSENT] path).

The client is the REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) — the test_anatomy_ui idiom, with a temp
chain per module (the campaign chain is never touched, UI_DESIGN §7.11).
"""
from __future__ import annotations

import json
import secrets
import shutil
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

import server as srv                                    # noqa: E402


@pytest.fixture(scope="module")
def anatomy_port(tmp_path_factory):
    """One console over a temp chain; the anatomy routes read the atlas + the
    roster/session-map stores, never the chain, so the chain stays empty."""
    tmp_path = tmp_path_factory.mktemp("anatomy-overlay-ui")
    state = srv.AppState(secrets.token_urlsafe(16))
    state.registry.get("anatomy-overlay-console",
                       chain_path=tmp_path / "chain.jsonl",
                       chain_dir=tmp_path / "sessions")
    httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler, state,
                                 ws_port=0)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True,
                              name="anatomy-overlay-test-http")
    thread.start()
    yield port
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=10)


def _get(port: int, path: str) -> tuple:
    url = f"http://127.0.0.1:{port}{path}?console=anatomy-overlay-console"
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_api_anatomy_overlay_serves_the_overlay_payload(anatomy_port):
    status, body = _get(anatomy_port, "/api/anatomy/overlay")
    assert status == 200
    assert body["schema"] == "phibed/nanobot-overlay-v1"
    assert body["refused"] is not True
    assert body["ok"] is True
    assert body["n_nanobots"] > 0
    assert body["n_nanobots"] == len(body["nanobots"])
    # the position source is the real roster; the reading source the real map
    assert body["source"]["kind"] == "nanoid-roster"
    assert body["source"]["n_rows"] == body["n_nanobots"]
    assert body["reading_source"]["kind"] == "session-map"
    # the mm mapping is spoken
    assert body["mapping"]["anchor"] == "bounds_mm centre"
    assert body["mapping"]["n_mapped"] + body["mapping"]["n_unmapped"] == \
        body["n_nanobots"]
    # the verdict is [MEASURED] (never "simulated")
    assert body["verdict"] == "[MEASURED]"
    assert "simulated" not in body["verdict"]
    # the sha re-derives
    from phibed.atlas import nanobot_overlay as no
    assert body["overlay_sha256"] == no.payload_sha256(body)


def test_the_overlay_payload_parses_in_the_ui_shape(anatomy_port):
    _status, body = _get(anatomy_port, "/api/anatomy/overlay")
    for n in body["nanobots"]:
        for key in ("nanoid_id", "structure", "anchor_mm", "state", "verdict",
                    "technique", "rung", "reading", "reading_kind"):
            assert key in n, key
        assert isinstance(n["nanoid_id"], str) and n["nanoid_id"]
        assert isinstance(n["structure"], str) and n["structure"]
        assert n["verdict"] in ("WORKING", "IN_FLIGHT", "RETURNED", "ISSUED")
        if n["anchor_mm"] is not None:
            assert len(n["anchor_mm"]) == 2
            assert all(isinstance(v, (int, float)) for v in n["anchor_mm"])
        assert isinstance(n["reading"], (float, int, str))


def test_the_overlay_anchors_lie_inside_the_anatomy_plate(anatomy_port):
    """Every anchor is a real anatomy coordinate (inside the render plate)."""
    _status, render = _get(anatomy_port, "/api/anatomy")
    _status, overlay = _get(anatomy_port, "/api/anatomy/overlay")
    b = render["bounds_mm"]
    anchored = [n for n in overlay["nanobots"] if n["anchor_mm"] is not None]
    assert anchored, "no nanobot carries an anchor"
    for n in anchored:
        assert b[0][0] - 1 <= n["anchor_mm"][0] <= b[1][0] + 1
        assert b[0][1] - 1 <= n["anchor_mm"][1] <= b[1][1] + 1


def test_the_overlay_and_zoom_renderer_is_wired():
    """The canvas + the detail element + the overlay/zoom renderer exist (the
    data contract the two payloads feed)."""
    html = (UI_DIR / "index.html").read_text(encoding="utf-8")
    js = (UI_DIR / "app.js").read_text(encoding="utf-8")
    assert 'id="anatomy-canvas"' in html
    assert 'id="anatomy-detail"' in html
    assert 'id="panel-anatomy"' in html
    assert "function renderAnatomy" in js
    assert "function anatomyStructureAt" in js
    assert "from './anatomy_geom.mjs'" in js
    assert "/api/anatomy/overlay" in js
    assert "wheel" in js
    assert "zoomAbout" in js
    assert "nanobotsAtStructure" in js
    assert "nanobotDetail" in js
    assert "verdictColour" in js
    # the pointer naming + the detail follow the zoom transform
    assert "pointermove" in js


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_the_geometry_module_passes_in_node():
    """The pure geometry/zoom/verdict/detail module is exercised in node."""
    proc = subprocess.run(
        ["node", str(UI_DIR / "tests" / "test_anatomy_zoom.mjs")],
        capture_output=True, text=True, cwd=str(UI_DIR))
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "PASS" in proc.stdout
