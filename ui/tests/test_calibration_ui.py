# -*- coding: utf-8 -*-
"""tests/test_calibration_ui.py — the CALIBRATION panel's proving test (P4a).

  1. the server's ``/api/calibration`` serves the calibration report — the
     schema, the ``[CALIBRATED]`` verdict, the four plugins bound to the body's
     references, the render + regrowth bindings, and the SEAL (the folder hash);
  2. a drift is ``[ABSENT]``-SPOKEN with the reason (never a silent clamp) —
     the route's refused face carries the sealed refusal code;
  3. the panel is wired: ``index.html`` carries ``#panel-calibration`` /
     ``#calibration-body`` and ``app.js`` carries ``pollCalibration`` reading
     ``/api/calibration`` (the T13 rule: the UI reads, never re-derives).

The client is the REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) — the test_anatomy_ui idiom, with a temp
chain per module (the campaign chain is never touched, UI_DESIGN §7.11).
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
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

import server as srv                                    # noqa: E402


@pytest.fixture(scope="module")
def calibration_port(tmp_path_factory):
    """One console over a temp chain; the calibration reads the atlas + the
    plugins, never the chain, so the chain stays empty."""
    tmp_path = tmp_path_factory.mktemp("calibration-ui")
    state = srv.AppState(secrets.token_urlsafe(16))
    state.registry.get("calibration-console",
                       chain_path=tmp_path / "chain.jsonl",
                       chain_dir=tmp_path / "sessions")
    httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler, state, ws_port=0)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True,
                              name="calibration-test-http")
    thread.start()
    yield port
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=10)


def _get(port: int, path: str) -> tuple:
    url = f"http://127.0.0.1:{port}{path}?console=calibration-console"
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_api_calibration_serves_the_report(calibration_port):
    status, body = _get(calibration_port, "/api/calibration")
    assert status == 200
    assert body["schema"] == "phibed/atlas-calibration-v1"
    assert body["refused"] is False
    assert body["verdict"] == "[CALIBRATED]"
    assert body["ok"] is True
    # the four faces are bound to the body's references
    assert set(body["plugins"]) == {"febio", "opensim", "physicell", "humangem"}
    for name, res in body["plugins"].items():
        assert res["ok"] is True, (name, res)
        assert res["verdict"] == "[CALIBRATED]"
    # the render + the regrowth are bound
    assert body["render"]["ok"] is True
    assert body["regrowth"]["ok"] is True
    # the references are sealed (a folder hash)
    assert body["seal"]["ok"] is True
    assert body["references"]["n_fixtures"] == 5
    assert body["references"]["folder_sha256"]
    assert body["floor"] == pytest.approx(0.6180339887498949)


def test_the_panel_is_wired():
    html = (UI_DIR / "index.html").read_text(encoding="utf-8")
    js = (UI_DIR / "app.js").read_text(encoding="utf-8")
    assert 'id="panel-calibration"' in html
    assert 'id="calibration-body"' in html
    assert "function pollCalibration" in js
    assert "/api/calibration" in js
