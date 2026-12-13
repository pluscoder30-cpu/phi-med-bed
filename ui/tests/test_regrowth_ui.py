# -*- coding: utf-8 -*-
"""tests/test_regrowth_ui.py — the HOLOGRAPHIC REGROWTH proving test (P3c).

  1. the server's ``/api/anatomy/regrowth`` serves the holographic regrowth
     payload (the family-H growth render bound to the anatomy by the rung
     correspondence — the growth is visible; the mechanism never);
  2. the payload PARSES in the UI's shape: every growth row carries the fields
     the renderer reads, the grown bounds strictly contain the base bounds, and
     every grown polygon lies inside the anatomy plate;
  3. the growth is DRIVEN BY THE REAL DATA: the served row's closure + heal
     delta are the family-H display's OWN paint rows;
  4. the panel's regrowth renderer is wired: ``index.html`` carries the growth
     caption, ``app.js`` fetches the route + draws the growth through the SAME
     ``anatomyTransform`` (so it zooms + names with the plate);
  5. the pure geometry module passes its node proving test (the growth row +
     the detail [ABSENT], the visible grown ring, the zoom-scaled growth).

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
    """One console over a temp chain; the regrowth route reads the atlas + the
    deterministic growth render, never the chain, so the chain stays empty."""
    tmp_path = tmp_path_factory.mktemp("regrowth-ui")
    state = srv.AppState(secrets.token_urlsafe(16))
    state.registry.get("regrowth-console",
                       chain_path=tmp_path / "chain.jsonl",
                       chain_dir=tmp_path / "sessions")
    httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler, state,
                                 ws_port=0)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True,
                              name="regrowth-test-http")
    thread.start()
    yield port
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=10)


def _get(port: int, path: str) -> tuple:
    url = f"http://127.0.0.1:{port}{path}?console=regrowth-console"
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_api_anatomy_regrowth_serves_the_payload(anatomy_port):
    status, body = _get(anatomy_port, "/api/anatomy/regrowth")
    assert status == 200
    assert body["schema"] == "phibed/holographic-regrowth-v1"
    assert body["refused"] is not True
    assert body["ok"] is True
    g = body["growth"]
    assert g["n_structures"] > 0
    assert g["n_grown"] > 0
    assert (g["n_grown"] + g["n_coherent"] + g["n_absent"]
            == g["n_structures"])
    # the growth source is the family-H render; the mechanism is redacted
    assert body["source"]["kind"] == "family-h-growth-render"
    assert body["mechanism_redacted"] is True
    # the verdict is [DECLARED] (a render, never a measured reading)
    assert body["verdict"] == "[DECLARED]"
    assert "simulated" not in body["verdict"]
    # the sha re-derives
    from phibed.atlas import regrowth_render as rr
    assert body["regrowth_sha256"] == rr.payload_sha256(body)


def test_the_regrowth_payload_parses_in_the_ui_shape(anatomy_port):
    _status, body = _get(anatomy_port, "/api/anatomy/regrowth")
    _status, render = _get(anatomy_port, "/api/anatomy")
    plate = render["bounds_mm"]
    base = {s["concept_id"]: s for s in render["structures"]}
    grown_rows = 0
    for row in body["growth"]["structures"]:
        for key in ("concept_id", "name", "layer", "rung", "closure",
                    "heal_delta", "growth_ratio", "growth_mm", "anchor_mm",
                    "base_bounds_mm", "grown_bounds_mm", "polygons"):
            assert key in row, key
        assert isinstance(row["name"], str) and row["name"]
        assert isinstance(row["polygons"], list)
        if not row["polygons"]:
            assert row["grown"] is False
            assert row["closure"] == "[ABSENT]" or row["closure"] == 0.0
            assert row["grown_bounds_mm"] is None
            continue
        grown_rows += 1
        assert row["grown"] is True
        b = base[row["concept_id"]]["bounds_mm"]
        assert row["base_bounds_mm"] == b
        gb = row["grown_bounds_mm"]
        assert gb[0][0] < b[0][0] and gb[0][1] < b[0][1]
        assert gb[1][0] > b[1][0] and gb[1][1] > b[1][1]
        assert row["growth_ratio"] > 1.0
        # the grown tissue may extend beyond the BASE plate by the growth
        from phibed.atlas import regrowth_render as rr
        margin = rr.GROWTH_MAX_MM * 2.0 + 1.0
        for poly in row["polygons"]:
            assert isinstance(poly, list) and len(poly) >= 3
            for pt in poly:
                assert isinstance(pt, list) and len(pt) == 2
                assert all(isinstance(v, (int, float)) for v in pt)
                assert plate[0][0] - margin <= pt[0] <= plate[1][0] + margin
                assert plate[0][1] - margin <= pt[1] <= plate[1][1] + margin
    assert grown_rows == body["growth"]["n_grown"]


def test_the_growth_is_driven_by_the_real_family_h_data(anatomy_port):
    """The served row's closure + heal_delta are the family-H display's OWN
    paint rows (never an invented growth)."""
    from phibed.atlas import regrowth_render as rr
    _status, body = _get(anatomy_port, "/api/anatomy/regrowth")
    own = {r["concept_id"]: r for r in rr.default_growth_rows()}
    checked = 0
    for row in body["growth"]["structures"]:
        if row["closure"] == "[ABSENT]":
            continue
        src = own[row["concept_id"]]
        assert row["closure"] == src["closure"]
        assert row["heal_delta"] == src["heal_delta"]
        checked += 1
    assert checked == (body["growth"]["n_grown"]
                       + body["growth"]["n_coherent"]) > 0


def test_the_regrowth_renderer_is_wired():
    """The canvas + the growth caption + the regrowth renderer exist (the data
    contract the payload feeds), and the growth is drawn through the SAME
    transform as the plate."""
    html = (UI_DIR / "index.html").read_text(encoding="utf-8")
    js = (UI_DIR / "app.js").read_text(encoding="utf-8")
    geom = (UI_DIR / "anatomy_geom.mjs").read_text(encoding="utf-8")
    assert 'id="anatomy-canvas"' in html
    assert 'id="anatomy-growth"' in html
    assert 'id="panel-anatomy"' in html
    assert "function pollAnatomyRegrowth" in js
    assert "function drawAnatomyRegrowth" in js
    assert "/api/anatomy/regrowth" in js
    # the growth rides the SAME transform as the plate (the zoom integration)
    assert "drawAnatomyRegrowth(ctx, dpr)" in js
    assert "anatomyTransform" in js
    # the pure geometry helpers the renderer + the node test share
    assert "export function growthAtStructure" in geom
    assert "export function growthDetail" in geom
    assert "export function scaleRing" in geom
    assert "export function growthRingPolys" in geom
    assert "export const GROWTH_COLOUR" in geom


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_the_regrowth_geometry_passes_in_node():
    """The pure growth geometry/zoom module is exercised in node."""
    proc = subprocess.run(
        ["node", str(UI_DIR / "tests" / "test_regrowth_zoom.mjs")],
        capture_output=True, text=True, cwd=str(UI_DIR))
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "PASS" in proc.stdout
