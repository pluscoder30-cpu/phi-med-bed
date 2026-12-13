# -*- coding: utf-8 -*-
"""tests/test_anatomy_ui.py — the ANATOMY panel's proving test (the plan's P3a).

  1. the server's ``/api/anatomy`` serves the layered BodyParts3D render
     payload (``phibed.atlas.anatomy_render.render()``) — the schema, the
     shared state's draw order, the structures + their polygons;
  2. the payload PARSES in the UI's shape: every polygon is a ring of
     ``[x, z]`` number pairs, every structure carries the fields the renderer
     reads, and every polygon lies inside the payload's declared bounds;
  3. the draw order is the shared state's DECLARED ``LAYERS`` (skin -> muscle
     -> bone -> organ) and the structures are grouped in it;
  4. the panel's renderer is wired: ``index.html`` carries the canvas and
     ``app.js`` carries the renderer + the pointer-naming handler the payload
     feeds.

The client is the REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) — the test_manual_ui idiom, with a temp
chain per module (the campaign chain is never touched, UI_DESIGN §7.11).  The
first call builds the render (~15 s) or serves the results artefact; the
client's timeout is generous either way.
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
from plugins.shared_state import LAYERS                 # noqa: E402


@pytest.fixture(scope="module")
def anatomy_port(tmp_path_factory):
    """One console over a temp chain; the anatomy route reads the atlas, never
    the chain, so the chain stays empty."""
    tmp_path = tmp_path_factory.mktemp("anatomy-ui")
    state = srv.AppState(secrets.token_urlsafe(16))
    state.registry.get("anatomy-console", chain_path=tmp_path / "chain.jsonl",
                       chain_dir=tmp_path / "sessions")
    httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler, state,
                                 ws_port=0)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True,
                              name="anatomy-test-http")
    thread.start()
    yield port
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=10)


def _get(port: int, path: str) -> tuple:
    url = f"http://127.0.0.1:{port}{path}?console=anatomy-console"
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def test_api_anatomy_serves_the_render_payload(anatomy_port):
    status, body = _get(anatomy_port, "/api/anatomy")
    assert status == 200
    assert body["schema"] == "phibed/anatomy-render-v1"
    assert body["refused"] is not True
    assert body["draw_order"] == list(LAYERS)
    assert body["n_structures"] > 0
    assert body["n_polygons"] > 0
    assert body["verdict"] == "[DECLARED]"
    # the honest mesh accounting: the DISTINCT count + the separate draw count
    assert body["n_meshes"] == 1705
    assert body["n_mesh_draws"] == 2033
    assert body["n_shared_meshes"] == 277
    # the archive coverage is spoken (never a silent absence)
    cov = body["coverage"]
    assert cov["n_archive_meshes"] == 2234
    assert cov["n_drawn_distinct"] == 1705
    assert cov["n_undrawn"] == 529
    assert "row/layer" in cov["undrawn_reason"]
    # the layer summary is in the draw order
    assert [l["layer"] for l in body["layers"]] == list(LAYERS)


def test_the_render_payload_parses_in_the_ui_shape(anatomy_port):
    """Every field the renderer reads is present and well-typed."""
    _status, body = _get(anatomy_port, "/api/anatomy")
    b = body["bounds_mm"]
    assert len(b) == 2 and len(b[0]) == 2 and len(b[1]) == 2
    assert b[0][0] < b[1][0] and b[0][1] < b[1][1]
    seen_layers = []
    for s in body["structures"]:
        for key in ("concept_id", "name", "layer", "bounds_mm", "polygons"):
            assert key in s, key
        assert s["layer"] in LAYERS
        assert isinstance(s["polygons"], list) and s["polygons"]
        seen_layers.append(s["layer"])
        for poly in s["polygons"]:
            assert isinstance(poly, list) and len(poly) >= 3
            for pt in poly:
                assert isinstance(pt, list) and len(pt) == 2
                assert all(isinstance(v, (int, float)) for v in pt)
                # the point lies inside the payload's declared plate
                assert b[0][0] - 1 <= pt[0] <= b[1][0] + 1
                assert b[0][1] - 1 <= pt[1] <= b[1][1] + 1
    # the structures are grouped in the draw order
    idx = [list(LAYERS).index(l) for l in seen_layers]
    assert idx == sorted(idx)


def test_the_draw_order_is_the_shared_states_layers(anatomy_port):
    _status, body = _get(anatomy_port, "/api/anatomy")
    assert body["draw_order"] == ["skin", "muscle", "bone", "organ"]
    # the skin is painted first (the silhouette base), the organs last
    assert body["structures"][0]["layer"] == "skin"
    assert body["structures"][-1]["layer"] == "organ"


def test_the_panel_renderer_is_wired():
    """The canvas + the renderer + the pointer handler exist (the data
    contract the payload feeds)."""
    html = (UI_DIR / "index.html").read_text(encoding="utf-8")
    js = (UI_DIR / "app.js").read_text(encoding="utf-8")
    assert 'id="anatomy-canvas"' in html
    assert 'id="anatomy-structure"' in html
    assert 'id="panel-anatomy"' in html
    assert "function renderAnatomy" in js
    assert "function anatomyStructureAt" in js
    assert "function pollAnatomy" in js
    assert "/api/anatomy" in js
    assert "pointermove" in js


def test_the_caption_uses_the_distinct_mesh_count():
    """The caption surfaces the DISTINCT mesh count (the honest figure), not
    the 2,033 draw count (the P3a review: the caption was the draw count)."""
    js = (UI_DIR / "app.js").read_text(encoding="utf-8")
    assert "${data.n_meshes} distinct meshes" in js
    assert "${data.n_mesh_draws} draws" in js


def test_the_pointer_tie_break_mirrors_the_server_key():
    """The UI hit-test mirrors ``anatomy_render.structure_at``'s key
    ``(round(area, 6), -order)``: the smallest bounds wins and an exact tie
    goes to the DEEPER (later) draw — not the earlier one.

    P3b: the pure hit-test moved into the UI's geometry module
    (``anatomy_geom.mjs`` — imported by ``app.js`` so the canvas and the node
    proving test share ONE rule); the contract is unchanged.
    """
    js = (UI_DIR / "anatomy_geom.mjs").read_text(encoding="utf-8")
    assert "Math.round(area * 1e6) / 1e6" in js
    assert "-order" in js
    # the old key (`area < best.area`) let the earlier draw win the tie
    assert "area < best.area" not in js
