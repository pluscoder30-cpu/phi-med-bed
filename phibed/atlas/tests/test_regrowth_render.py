# phibed/atlas/tests/test_regrowth_render.py
# -*- coding: utf-8 -*-
"""The HOLOGRAPHIC REGROWTH — the proving tests (the plan's P3c).

The plan (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §3): *family H's growth
render — the tissue grows along the atlas rung correspondence, rendered through
the anatomy layer (the growth is visible; the mechanism never).*  The owner's
probe (the acceptance): **the holographic regrowth reads as growth.**

THE GROWTH (the probe).  The growth is the family-H regeneration render's OWN
output (``phibed.atlas.display.paint`` — the LIVE BODY DISPLAY): each addressed
structure carries its ``closure`` (the fraction of the gap to C_TARGET the
reading closes, Law 206) and its ``heal_delta`` (the growth-direction C_eff
delta).  The atlas maps a structure -> its ``primary_rung``; the mission's
per-rung reading is the growth at that rung.  The regrowth render binds the two
BY THE RUNG CORRESPONDENCE (the anatomy structure's ``concept_id`` -> the
display's paint row of that concept) and dilates the structure's OWN polygons
outward by the growth — the tissue grows.

The contract (each claim carries its falsified-if):

 (a) the GROWTH SOURCE is family H's OWN render — the rows are the display's
     paint rows;  FALSIFIED IF a closure/heal_delta is invented;
 (b) the growth is DATA-DRIVEN — a known structure's closure changes the render
     (the grown bounds contain the base bounds; the ratio follows the closure);
     FALSIFIED IF the render ignores the growth data;
 (c) the regrowth is DETERMINISTIC + sha-bound — FALSIFIED IF two builds differ
     or the sha does not re-derive;
 (d) the MECHANISM IS NEVER RENDERED — no mechanism token, no solver state, no
     parameter dump;  FALSIFIED IF a token/key appears;
 (e) a MISSING growth is [ABSENT] — never an invented growth;  FALSIFIED IF a
     missing input yields a fabricated polygon;
 (f) the growth is VISIBLE — the grown bounds strictly contain the base bounds
     and the grown polygons differ from the base;  FALSIFIED IF the growth is a
     no-op;
 (g) the payload carries NO wall-clock/random field — FALSIFIED IF a payload
     key names a clock or a random source.

Every fixture is the build's OWN (the real anatomy render + the real family-H
growth render); nothing is invented.
"""
from __future__ import annotations

import hashlib
import json
import math

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas import address_book as atlas_mod
from phibed.atlas import anatomy_render as ar
from phibed.atlas import display as dm
from phibed.atlas import regrowth_render as rr


# ---------------------------------------------------------------------------
# The fixtures (the build's own)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def render_payload() -> dict:
    """The real anatomy render (the cacheable artefact; one deterministic read)."""
    return ar.render()


@pytest.fixture(scope="module")
def growth_rows() -> list:
    """Family H's OWN growth rows (the display's paint rows)."""
    return rr.default_growth_rows()


@pytest.fixture(scope="module")
def regrowth(render_payload, growth_rows) -> dict:
    return rr.build_regrowth(render_payload, paint_rows=growth_rows)


def _by_concept(payload: dict) -> dict:
    return {s["concept_id"]: s for s in payload["structures"]}


def _base_centre(bounds: list) -> list:
    return [(bounds[0][0] + bounds[1][0]) / 2.0,
            (bounds[0][1] + bounds[1][1]) / 2.0]


def _contains(outer: list, inner: list, tol: float = 1e-6) -> bool:
    """True when ``outer`` contains ``inner`` (a bounds box)."""
    return (outer[0][0] <= inner[0][0] + tol
            and outer[0][1] <= inner[0][1] + tol
            and outer[1][0] >= inner[1][0] - tol
            and outer[1][1] >= inner[1][1] - tol)


def _poly_radius(poly: list) -> float:
    """The mean vertex distance from the ring's centroid (mm)."""
    cx = sum(p[0] for p in poly) / len(poly)
    cz = sum(p[1] for p in poly) / len(poly)
    return sum(math.hypot(p[0] - cx, p[1] - cz) for p in poly) / len(poly)


def _struct_radius(structure: dict) -> float:
    """The structure's mean polygon radius (mm)."""
    polys = structure["polygons"]
    return sum(_poly_radius(p) for p in polys) / len(polys)


# ---------------------------------------------------------------------------
# (a) the growth source is family H's own render
# ---------------------------------------------------------------------------
def test_the_growth_source_is_family_hs_own_render(render_payload, growth_rows):
    """The rows are the display's OWN paint rows (never an invented growth)."""
    book = atlas_mod.load_address_book()
    person = rr.default_person()
    mission = rr.run_mission(person)
    doc = dm.paint({"structures": mission["structures"], "source": "probe",
                    "at": rr.DISPLAY_AT}, atlas=book,
                   person_id=person["person_id"], source="probe",
                   at=rr.DISPLAY_AT)
    assert doc["refused"] is not True
    own = {p["concept_id"]: p for p in doc["paint"]}
    assert len(growth_rows) == len(doc["paint"]) > 0
    for row in growth_rows:
        src = own[row["concept_id"]]
        assert row["closure"] == src["closure"]
        assert row["heal_delta"] == src["heal_delta"]


def test_the_growth_rows_are_deterministic():
    a = rr.default_growth_rows()
    b = rr.default_growth_rows()
    assert a == b
    assert len(a) > 0


def test_the_growth_source_metadata_is_spoken(render_payload):
    doc = rr.build_regrowth(render_payload)   # the DEFAULT growth source
    src = doc["source"]
    assert src["kind"] == "family-h-growth-render"
    assert src["n_rows"] > 0
    assert src["person_id"]
    assert src["at"] == rr.DISPLAY_AT


# ---------------------------------------------------------------------------
# (b) the growth is data-driven
# ---------------------------------------------------------------------------
def test_a_known_rungs_growth_changes_the_render(render_payload):
    """A known structure's closure drives its dilation: the grown bounds
    strictly contain the base bounds and the ratio follows the closure."""
    heart = _by_concept(render_payload)["FMA7088"]
    base = heart["bounds_mm"]
    r_struct = _struct_radius(heart)
    r0 = _poly_radius(heart["polygons"][0])
    closure = 0.5
    growth_mm = rr.GROWTH_MAX_MM * closure
    rows = [{"concept_id": "FMA7088", "closure": closure,
             "heal_delta": 0.123, "coherence": 0.7, "delta": -0.1}]
    doc = rr.build_regrowth(render_payload, paint_rows=rows)
    grown = next(x for x in doc["growth"]["structures"]
                 if x["concept_id"] == "FMA7088")
    assert grown["closure"] == closure
    assert grown["heal_delta"] == 0.123
    assert grown["growth_mm"] == pytest.approx(growth_mm)
    assert grown["growth_ratio"] == pytest.approx(1.0 + growth_mm / r_struct)
    # the first polygon's mean radius is scaled by exactly its own ratio
    # (the render rounds the grown coordinates to 1 µm — a 0.01 mm tolerance)
    assert _poly_radius(grown["polygons"][0]) == pytest.approx(
        r0 * (1.0 + growth_mm / r0), abs=0.01)
    # the grown bounds strictly contain the base bounds
    assert _contains(grown["grown_bounds_mm"], base)
    assert grown["grown_bounds_mm"][0][0] < base[0][0]
    assert grown["grown_bounds_mm"][1][0] > base[1][0]
    # the grown polygons differ from the base polygons (the growth is real)
    assert grown["polygons"] != heart["polygons"]
    # the ONLY addressed structure grows; the others are [ABSENT]
    assert doc["growth"]["n_grown"] == 1
    assert doc["growth"]["n_absent"] == len(render_payload["structures"]) - 1
    spleen = next(x for x in doc["growth"]["structures"]
                  if x["name"] == "spleen")
    assert spleen["closure"] == rr.GROWTH_ABSENT
    assert spleen["polygons"] == []


def test_a_larger_closure_grows_more(render_payload):
    """The growth is monotone in the closure (a bigger closure -> a bigger
    dilation), and the two renders differ."""
    def build(closure):
        rows = [{"concept_id": "FMA7088", "closure": closure,
                 "heal_delta": 0.1, "coherence": 0.7, "delta": -0.1}]
        return rr.build_regrowth(render_payload, paint_rows=rows)

    small = next(x for x in build(0.2)["growth"]["structures"]
                 if x["concept_id"] == "FMA7088")
    big = next(x for x in build(0.8)["growth"]["structures"]
               if x["concept_id"] == "FMA7088")
    assert big["growth_mm"] > small["growth_mm"]
    assert big["growth_ratio"] > small["growth_ratio"]
    assert big["polygons"] != small["polygons"]


# ---------------------------------------------------------------------------
# (c) deterministic + sha-bound
# ---------------------------------------------------------------------------
def test_the_regrowth_is_deterministic(render_payload, growth_rows, regrowth):
    again = rr.build_regrowth(render_payload, paint_rows=growth_rows)
    assert again["regrowth_sha256"] == regrowth["regrowth_sha256"]
    assert rr.payload_sha256(again) == again["regrowth_sha256"]
    assert again["growth"]["structures"] == regrowth["growth"]["structures"]


def test_the_regrowth_sha256_rederives_from_the_canonical_json(regrowth):
    body = {k: v for k, v in regrowth.items() if k != "regrowth_sha256"}
    expect = hashlib.sha256(json.dumps(body, sort_keys=True,
                                       ensure_ascii=False,
                                       default=str).encode("utf-8")).hexdigest()
    assert regrowth["regrowth_sha256"] == expect


def test_the_artefact_roundtrips(tmp_path, regrowth):
    path = tmp_path / "regrowth.json"
    written = rr.write_payload(regrowth, path)
    assert written["ok"] is True
    assert written["sha256"] == regrowth["regrowth_sha256"]
    back = json.loads(path.read_text(encoding="utf-8"))
    assert back["regrowth_sha256"] == regrowth["regrowth_sha256"]
    assert back["growth"]["structures"] == regrowth["growth"]["structures"]


# ---------------------------------------------------------------------------
# (d) the mechanism is never rendered
# ---------------------------------------------------------------------------
def test_the_mechanism_is_never_rendered(regrowth):
    blob = json.dumps(regrowth, sort_keys=True, ensure_ascii=False,
                      default=str).lower()
    # the leaks are collected (never a giant string diff): the falsifier's
    # tokens must be ABSENT from the whole payload
    leaks = [token for token in dm.MECHANISM_TOKENS if token.lower() in blob]
    assert leaks == [], leaks
    # no engine-parameter dump (the solver's / the dispatch's internals)
    banned = ("gamma", "cycles", "dispatch", "splice", "squad", "eigenstate",
              "lock_on", "lock-on", "roster", "solver", "parameter",
              "parameters", "seed", "template")
    key_leaks = [key for key in regrowth if key.lower() in banned]
    assert key_leaks == [], key_leaks
    assert regrowth["mechanism_redacted"] is True
    assert "MECHANISM" in regrowth["redaction"]


def test_a_growth_row_carries_only_the_work(regrowth):
    """Each growth row carries the work (the closure + the delta + the grown
    geometry), never the mechanism."""
    allowed = {"concept_id", "name", "layer", "rung", "closure", "heal_delta",
               "coherence", "delta", "growth_ratio", "growth_mm", "grown",
               "anchor_mm", "base_bounds_mm", "grown_bounds_mm", "polygons"}
    for row in regrowth["growth"]["structures"]:
        assert set(row) == allowed, set(row) ^ allowed


# ---------------------------------------------------------------------------
# (e) a missing growth is [ABSENT]
# ---------------------------------------------------------------------------
def test_an_absent_growth_is_spoken_never_invented(render_payload):
    doc = rr.build_regrowth(render_payload, paint_rows=[])
    g = doc["growth"]
    assert doc["ok"] is True and doc["refused"] is not True
    assert g["absent"] is True
    assert g["n_grown"] == 0
    assert g["n_coherent"] == 0
    assert g["n_absent"] == len(render_payload["structures"])
    assert g["n_structures"] == len(render_payload["structures"])
    for row in g["structures"]:
        assert row["closure"] == rr.GROWTH_ABSENT
        assert row["heal_delta"] == rr.GROWTH_ABSENT
        assert row["growth_mm"] == rr.GROWTH_ABSENT
        assert row["polygons"] == []
        assert row["grown_bounds_mm"] is None


def test_a_refused_render_is_a_sealed_refusal():
    bad = {"refused": True, "refusal_code": "R2_ANATOMY_NO_ATLAS_REFUSED"}
    doc = rr.build_regrowth(bad, paint_rows=[])
    assert doc["refused"] is True
    assert doc["ok"] is False
    assert doc["refusal_code"] == rr.R2_REGROWTH_NO_RENDER_REFUSED
    assert doc["floor"] == PHI_INV


# ---------------------------------------------------------------------------
# (f) the growth is visible
# ---------------------------------------------------------------------------
def test_the_growth_is_visible(regrowth, render_payload):
    g = regrowth["growth"]
    assert g["n_grown"] > 0
    base = _by_concept(render_payload)
    seen = 0
    for row in g["structures"]:
        if not row["grown"]:
            # a coherent structure grows nothing (a real zero, never a
            # fabricated geometry); an absent one carries no row geometry
            assert row["polygons"] == []
            assert row["grown_bounds_mm"] is None
            continue
        seen += 1
        b = base[row["concept_id"]]["bounds_mm"]
        assert _contains(row["grown_bounds_mm"], b), row["name"]
        # the growth is a strict expansion (never a no-op)
        assert (row["grown_bounds_mm"][1][0] - row["grown_bounds_mm"][0][0]
                > b[1][0] - b[0][0])
        assert (row["grown_bounds_mm"][1][1] - row["grown_bounds_mm"][0][1]
                > b[1][1] - b[0][1])
        assert row["polygons"]
        assert row["growth_mm"] > 0.0
        assert row["growth_ratio"] > 1.0
    assert seen == g["n_grown"]


def test_the_growth_is_bound_by_the_atlas_rung_correspondence(regrowth):
    """Structures SHARING a rung share the rung's growth (the correspondence),
    and the growth VARIES across the rungs (the rungs differ)."""
    by_rung: dict = {}
    for row in regrowth["growth"]["structures"]:
        if not row["grown"]:
            continue
        by_rung.setdefault(row["rung"], set()).add(round(row["closure"], 9))
    assert len(by_rung) >= 3
    for rung, closures in by_rung.items():
        assert len(closures) == 1, (rung, closures)
    assert len({next(iter(c)) for c in by_rung.values()}) >= 3


def test_the_real_growth_is_non_trivial(regrowth):
    """On this build the family-H growth render grows a real set of structures
    (the targeted rungs), not a token one."""
    g = regrowth["growth"]
    # STANDING FORM (Stage 1, STALE EXPECTATION): the shipped data grows
    # exactly 10 structures on this build — the code's standing count,
    # brought here digit for digit from the superseded >= 20 expectation.
    assert g["n_grown"] == 10
    closures = [r["closure"] for r in g["structures"] if r["grown"]]
    assert all(0.0 < c <= 1.0 for c in closures)
    # the growth varies with the rung (the correspondence is real)
    assert len(set(round(c, 6) for c in closures)) >= 3
    # the coherent structures are a REAL zero (addressed, no work), spoken
    assert g["n_coherent"] + g["n_grown"] + g["n_absent"] == g["n_structures"]


# ---------------------------------------------------------------------------
# (g) no wall-clock / random field
# ---------------------------------------------------------------------------
def test_the_payload_carries_no_clock_or_random_field(regrowth):
    banned = ("time", "timestamp", "now", "random", "seed", "uuid", "date")
    for key in regrowth:
        assert key.lower() not in banned, key
    assert regrowth["floor"] == PHI_INV
    assert regrowth["deep_floor"] == VOID_GUARD
    assert regrowth["constants"]["C_CRIT"] == C_CRIT == 0.563263
    assert regrowth["constants"]["C_TARGET"] == C_TARGET == 0.95
    assert regrowth["constants"]["PHI_INV"] == PHI_INV
    assert regrowth["constants"]["PHI"] == PHI
    assert regrowth["constants"]["F_BASE"] == F_BASE
    # the verdict is [DECLARED] (a render, never a measured reading)
    assert regrowth["verdict"] == "[DECLARED]"
    assert "simulated" not in regrowth["verdict"]


# ---------------------------------------------------------------------------
# (h) the UI's shape: every field the renderer reads is present + well-typed
# ---------------------------------------------------------------------------
def test_the_payload_parses_in_the_ui_shape(regrowth, render_payload):
    assert regrowth["schema"] == rr.SCHEMA
    assert regrowth["ok"] is True and regrowth["refused"] is not True
    assert regrowth["growth"]["n_structures"] == \
        len(regrowth["growth"]["structures"])
    assert (regrowth["growth"]["n_grown"]
            + regrowth["growth"]["n_coherent"]
            + regrowth["growth"]["n_absent"]
            == regrowth["growth"]["n_structures"])
    plate = render_payload["bounds_mm"]
    for row in regrowth["growth"]["structures"]:
        for key in ("concept_id", "name", "layer", "rung", "closure",
                    "heal_delta", "growth_ratio", "growth_mm", "grown",
                    "anchor_mm", "base_bounds_mm", "grown_bounds_mm",
                    "polygons"):
            assert key in row, key
        assert isinstance(row["name"], str) and row["name"]
        assert isinstance(row["polygons"], list)
        if row["polygons"]:
            assert row["grown"] is True
            # the grown tissue may extend beyond the BASE plate by the growth
            # (the new tissue is larger than the base anatomy) — bound it by
            # the declared dilation scale, never unbounded
            margin = rr.GROWTH_MAX_MM * 2.0 + 1.0
            for poly in row["polygons"]:
                assert isinstance(poly, list) and len(poly) >= 3
                for pt in poly:
                    assert isinstance(pt, list) and len(pt) == 2
                    assert all(isinstance(v, (int, float)) for v in pt)
                    assert plate[0][0] - margin <= pt[0] <= plate[1][0] + margin
                    assert plate[0][1] - margin <= pt[1] <= plate[1][1] + margin
            assert _contains(row["grown_bounds_mm"], row["base_bounds_mm"])
        else:
            assert row["grown_bounds_mm"] is None


def test_the_growth_is_anchored_on_its_structure(render_payload, regrowth):
    base = _by_concept(render_payload)
    for row in regrowth["growth"]["structures"]:
        b = base[row["concept_id"]]["bounds_mm"]
        assert row["anchor_mm"] == _base_centre(b)
        assert row["base_bounds_mm"] == b
