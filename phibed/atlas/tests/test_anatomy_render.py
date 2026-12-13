# phibed/atlas/tests/test_anatomy_render.py
# -*- coding: utf-8 -*-
"""The LAYERED ANATOMY RENDER — the proving tests (the plan's P3a).

The contract (each claim carries its falsified-if):

 (a) the DRAW ORDER is the shared state's DECLARED layer order
     (skin -> muscle -> bone -> organ) and the structures are GROUPED in it —
     FALSIFIED IF the payload's draw order differs or a structure is out of
     place;
 (b) the projected bounds of a KNOWN structure match the OBJ headers' OWN
     (femur = the union of FJ3259/FJ3365's header bounds, projected to (x, z))
     — FALSIFIED IF a bound differs from the header;
 (c) the structure-under-the-pointer NAMING resolves (the femur's own polygon
     names the femur; the heart's names the heart) — FALSIFIED IF the naming
     returns another structure or None;
 (d) the render is DETERMINISTIC (two renders are byte-equal; the sha256
     re-derives) — FALSIFIED IF two renders differ or the hash does not
     re-derive;
 (e) the SKIN layer is the body's OUTER SILHOUETTE (its polygon spans the
     body's bounds) — FALSIFIED IF the skin polygon is a small blob;
 (f) the whole-body row is NOT drawn (it is the union of all meshes; drawing it
     would double-draw every mesh) — FALSIFIED IF a structure with concept_id
     '*' appears;
 (g) the render carries NO wall-clock/random field — FALSIFIED IF a payload
     key names a clock or a random source.

Every fixture is the build's own (the archive / the address book); nothing is
invented.
"""
from __future__ import annotations

import math

import pytest

from phibed import PHI_INV
from phibed.atlas import address_book as atlas_mod
from phibed.atlas import anatomy_render as ar
from plugins.shared_state import LAYERS


# ---------------------------------------------------------------------------
# The fixtures (the build's own)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def book():
    """The address book (the module-scoped cache; the archive is read once)."""
    return atlas_mod.load_address_book()


@pytest.fixture(scope="module")
def payload(book):
    """The full render (one deterministic build, ~15 s)."""
    return ar.render(atlas=book)


def _header_bounds_projected(book, concept_id: str) -> list:
    """The structure's projected (x, z) bounds, read from the OBJ headers."""
    row = book.row(concept_id)
    assert row is not None, concept_id
    lo = [math.inf, math.inf]
    hi = [-math.inf, -math.inf]
    for fid in row["file_ids"]:
        m = book.mesh_header(fid)
        assert m is not None and m.bounds is not None, fid
        (x0, _y0, z0), (x1, _y1, z1) = m.bounds
        lo[0] = min(lo[0], float(x0))
        lo[1] = min(lo[1], float(z0))
        hi[0] = max(hi[0], float(x1))
        hi[1] = max(hi[1], float(z1))
    return [[lo[0], lo[1]], [hi[0], hi[1]]]


def _first_polygon_centre(payload: dict, name: str):
    """The centroid of a named structure's first polygon (a point inside it)."""
    for s in payload["structures"]:
        if s["name"] == name:
            poly = s["polygons"][0]
            xs = [p[0] for p in poly]
            zs = [p[1] for p in poly]
            return (sum(xs) / len(xs), sum(zs) / len(zs))
    raise AssertionError(f"the structure {name!r} is absent from the render")


# ---------------------------------------------------------------------------
# (a) the draw order
# ---------------------------------------------------------------------------
def test_draw_order_is_the_shared_states_layer_order(payload):
    assert payload["draw_order"] == list(LAYERS)
    assert payload["draw_order"] == ["skin", "muscle", "bone", "organ"]
    # the layer summary is in the same order
    assert [l["layer"] for l in payload["layers"]] == list(LAYERS)


def test_structures_are_grouped_in_draw_order(payload):
    seq = [s["layer"] for s in payload["structures"]]
    # the sequence is non-decreasing in the draw-order index (grouped)
    idx = [payload["draw_order"].index(l) for l in seq]
    assert idx == sorted(idx)
    # the first structure is skin; the last is organ (the outside-in stack)
    assert seq[0] == "skin"
    assert seq[-1] == "organ"
    # every structure's layer is its declared bucket
    for s in payload["structures"]:
        assert s["layer"] in LAYERS


# ---------------------------------------------------------------------------
# (b) the projected bounds match the OBJ headers
# ---------------------------------------------------------------------------
def test_known_structure_projected_bounds_match_the_obj_header(book, payload):
    by_concept = {s["concept_id"]: s for s in payload["structures"]}
    for cid in ("FMA9611", "FMA7088", "FMA50801"):   # femur, heart, brain
        expected = _header_bounds_projected(book, cid)
        got = by_concept[cid]["bounds_mm"]
        assert got == expected, (cid, got, expected)


def test_render_structure_bounds_match_the_header(book):
    got = ar.render_structure("FMA9611", atlas=book)
    assert got["ok"] is True
    assert got["structure"]["bounds_mm"] == _header_bounds_projected(book, "FMA9611")
    # the femur's mesh ids are the archive's OWN
    assert got["structure"]["file_ids"] == ["FJ3259", "FJ3365"]


# ---------------------------------------------------------------------------
# (c) the structure-under-the-pointer naming
# ---------------------------------------------------------------------------
def test_structure_under_the_pointer_names(payload):
    for name in ("femur", "heart", "brain", "left testis"):
        x, z = _first_polygon_centre(payload, name)
        hit = ar.structure_at(payload, x, z)
        assert hit is not None, name
        assert hit["name"] == name, (name, hit)


def test_structure_at_a_skin_only_point_names_the_skin(payload):
    # a point on the outer lower leg (the probe's scan of the deterministic
    # payload): the skin silhouette covers it and no deeper polygon does
    hit = ar.structure_at(payload, -130.0, 210.0)
    assert hit is not None
    assert hit["name"] == "skin"


def test_structure_at_empty_space_is_none(payload):
    assert ar.structure_at(payload, 500.0, 500.0) is None


# ---------------------------------------------------------------------------
# (d) determinism
# ---------------------------------------------------------------------------
def test_render_is_deterministic(book, payload):
    again = ar.render(atlas=book)
    assert again["render_sha256"] == payload["render_sha256"]
    assert ar.payload_sha256(again) == again["render_sha256"]


def test_render_sha256_rederives_from_the_canonical_json(payload):
    body = {k: v for k, v in payload.items() if k != "render_sha256"}
    import hashlib, json
    expect = hashlib.sha256(json.dumps(body, sort_keys=True,
                                       ensure_ascii=False,
                                       default=str).encode("utf-8")).hexdigest()
    assert payload["render_sha256"] == expect


# ---------------------------------------------------------------------------
# (e) the skin is the outer silhouette
# ---------------------------------------------------------------------------
def test_skin_layer_is_the_body_silhouette(payload):
    skin = next(s for s in payload["structures"] if s["name"] == "skin")
    bx = payload["bounds_mm"]
    body_w = bx[1][0] - bx[0][0]
    body_h = bx[1][1] - bx[0][1]
    sb = skin["bounds_mm"]
    skin_w = sb[1][0] - sb[0][0]
    skin_h = sb[1][1] - sb[0][1]
    # the silhouette spans (almost) the whole body — it is not a small blob
    assert skin_w > 0.9 * body_w
    assert skin_h > 0.9 * body_h
    # and its polygon is a CONCAVE ring (the neck/leg split), not a convex box:
    # a convex ring's vertex count is far smaller than a contoured outline
    assert len(skin["polygons"][0]) > 60


# ---------------------------------------------------------------------------
# (f) the whole-body row is not drawn
# ---------------------------------------------------------------------------
def test_the_whole_body_row_is_not_drawn(payload):
    assert all(s["concept_id"] != "*" for s in payload["structures"])
    assert all(s["name"] != "whole body" for s in payload["structures"])


# ---------------------------------------------------------------------------
# (g) no wall-clock / random field
# ---------------------------------------------------------------------------
def test_the_payload_carries_no_clock_or_random_field(payload):
    banned = ("time", "timestamp", "now", "random", "seed", "uuid", "date")
    for key in payload:
        assert key.lower() not in banned, key
    assert payload["floor"] == PHI_INV
    assert payload["verdict"] == "[DECLARED]"
    # the constants are the estate's OWN (never a rounded copy)
    assert payload["constants"]["C_CRIT"] == 0.563263
    assert payload["constants"]["PHI_INV"] == PHI_INV


# ---------------------------------------------------------------------------
# (h) the honest mesh accounting (the P3a review: the count was the draw count)
# ---------------------------------------------------------------------------
def test_n_meshes_is_the_distinct_count_and_draws_are_separate(book, payload):
    """``n_meshes`` is the DISTINCT mesh count; ``n_mesh_draws`` counts a mesh
    once per structure that draws it (a mesh shared by a parent and its child is
    drawn twice).  FALSIFIED IF the two collapse to the 2,033 draw count."""
    _layers, items = ar._collect(book)
    distinct = len({fid for row, _ in items for fid in row.file_ids})
    draws = sum(len(row.file_ids) for row, _ in items)
    assert payload["n_meshes"] == distinct == 1705
    assert payload["n_mesh_draws"] == draws == 2033
    assert payload["n_shared_meshes"] == 277
    assert payload["n_mesh_draws"] - payload["n_meshes"] == 328
    # the per-layer distinct counts sum to the top-level distinct count
    assert sum(l["n_meshes"] for l in payload["layers"]) == payload["n_meshes"]
    # the per-layer draw counts sum to the top-level draw count
    assert sum(l["n_mesh_draws"] for l in payload["layers"]) == \
        payload["n_mesh_draws"]


def test_the_coverage_block_speaks_archive_drawn_undrawn(book, payload):
    """The archive coverage is SPOKEN: 2,234 archive meshes, 1,705 drawn
    distinct, 529 undrawn (no declared row/layer).  FALSIFIED IF a figure is
    absent or the undrawn meshes are left silent."""
    cov = payload["coverage"]
    assert cov["n_archive_meshes"] == len(book.mesh_index) == 2234
    assert cov["n_drawn_distinct"] == 1705
    assert cov["n_undrawn"] == 529
    assert cov["n_archive_meshes"] - cov["n_drawn_distinct"] == cov["n_undrawn"]
    assert "row/layer" in cov["undrawn_reason"]


# ---------------------------------------------------------------------------
# (i) the parent-hull rule (the never-double-draw rule beyond ``*``)
# ---------------------------------------------------------------------------
def test_the_parent_hull_rule_and_overlap_are_spoken(book, payload):
    """A parent hull fully covered by its children's draws is suppressed; here
    none qualifies, so the residual overlap is spoken — never silent."""
    ph = payload["parent_hulls"]
    assert ph["rule"] == ("suppress a parent hull whose meshes are all "
                          "covered by its children's draws")
    assert ph["n_suppressed"] == 0
    assert ph["suppressed"] == []
    overlap = {o["name"]: o for o in ph["overlap"]}
    assert set(overlap) == {"bone organ", "artery", "muscle organ"}
    assert overlap["bone organ"]["n_also_drawn_by_children"] == 31
    assert overlap["bone organ"]["children"] == \
        ["femur", "humerus", "mandible", "rib", "tibia"]
    assert overlap["artery"]["n_also_drawn_by_children"] == 56
    assert overlap["artery"]["children"] == ["coronary artery"]
    assert overlap["muscle organ"]["n_also_drawn_by_children"] == 1
    assert overlap["muscle organ"]["children"] == ["diaphragm"]
    # the declaration speaks the rule + the overlap (never a silent double-draw)
    assert "parent-hull rule" in payload["declaration"]
    assert "bone organ" in payload["declaration"]
    assert "0 suppressed" in payload["declaration"]


def test_a_parent_hull_fully_covered_by_its_children_is_suppressed():
    """The suppression rule is REAL (not dead): a synthetic hierarchy whose
    parent meshes are all drawn by its descendant rows drops the parent."""
    class _Row:
        def __init__(self, cid, name, fids):
            self.concept_id = cid
            self.name = name
            self.file_ids = tuple(fids)
            self.tissue_class = "cell"

    class _Book:
        def __init__(self, children):
            self._children = children

        def children(self, cid):
            return list(self._children.get(cid, []))

    book = _Book({"P": ["C1", "C2"]})
    items = [(_Row("P", "parent", ["a", "b"]), "organ"),
             (_Row("C1", "child one", ["a"]), "organ"),
             (_Row("C2", "child two", ["b"]), "organ"),
             (_Row("X", "standalone", ["c"]), "organ")]
    suppressed, overlap = ar._parent_analysis(book, items)
    assert suppressed == ["P"]
    assert overlap == []


def test_structure_at_equal_area_tie_prefers_the_deeper_draw():
    """The pointer tie-break: equal bounds -> the LATER (deeper) draw wins
    (the server key ``(round(area, 6), -order)`` the UI mirrors)."""
    payload = {"structures": [
        {"concept_id": "A", "name": "shallow", "layer": "skin",
         "bounds_mm": [[0.0, 0.0], [10.0, 10.0]],
         "polygons": [[[0.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]]]},
        {"concept_id": "B", "name": "deep", "layer": "organ",
         "bounds_mm": [[0.0, 0.0], [10.0, 10.0]],
         "polygons": [[[0.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]]]},
    ]}
    hit = ar.structure_at(payload, 5.0, 5.0)
    assert hit is not None
    assert hit["name"] == "deep"
    # a strictly smaller bounds box wins even when it is drawn EARLIER
    payload["structures"][0]["bounds_mm"] = [[0.0, 0.0], [2.0, 2.0]]
    payload["structures"][0]["polygons"] = \
        [[[0.0, 0.0], [2.0, 0.0], [2.0, 2.0], [0.0, 2.0]]]
    hit = ar.structure_at(payload, 1.0, 1.0)
    assert hit is not None
    assert hit["name"] == "shallow"
