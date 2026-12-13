# -*- coding: utf-8 -*-
"""tests/test_manual_ui.py — T21: the ``/api/manual`` route serves the SAME
rendered face the CLI's ``manual`` command serves (``phibed.manual.render()``),
with the provenance SPOKEN: the route is a view of the operator manual freshly
rendered from the campaign tree's three sources — it invents nothing, adds no
chain receipt (the receipt is the CLI command's seal, not the panel's poll),
and any unreadable source speaks the route's error face (Law 171).

The client is the REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) — the test_session_views idiom, with a
temp chain per module (the campaign chain is never touched, UI_DESIGN §7.11).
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


@pytest.fixture()
def manual_port(tmp_path):
    """One console over a temp chain; the manual route reads the campaign
    tree's manual sources, never the chain, so the chain stays empty."""
    state = srv.AppState(secrets.token_urlsafe(16))
    state.registry.get("manual-console", chain_path=tmp_path / "chain.jsonl",
                       chain_dir=tmp_path / "sessions")
    httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler, state,
                                 ws_port=0)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True,
                              name="manual-test-http")
    thread.start()
    yield port
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=10)


def _get(port: int, path: str) -> tuple:
    url = f"http://127.0.0.1:{port}{path}?console=manual-console"
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_api_manual_serves_the_same_rendered_face(manual_port):
    from phibed import manual as manual_mod
    face = manual_mod.render()
    status, body = _get(manual_port, "/api/manual")
    assert status == 200
    assert body["status"] == "ready"
    assert body["text"] == face["text"]
    assert body["sha256"] == face["sha256"]
    assert body["receipt_kind"] == "manual-view"
    # the provenance is SPOKEN: a UI view of the manual, not a chain receipt
    assert "view" in body["provenance"].lower()


def test_api_manual_marks_the_source_provenance(manual_port):
    """The route names the three sources it rendered (the UI shows the work's
    provenance; nothing is invented)."""
    _, body = _get(manual_port, "/api/manual")
    roles = {s["role"] for s in body["sources"]}
    assert roles == {"operator_quickstart", "public_overview",
                     "patient_letter"}
