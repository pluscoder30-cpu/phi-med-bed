# phibed/atlas/tests/test_nanobot_overlay.py
# -*- coding: utf-8 -*-
"""The NANOBOT OVERLAY — the proving tests (the plan's P3b).

The overlay (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §3): the nanoids ride
the structure coordinates; the UI draws them at their true positions, colored
by verdict (WORKING lit, others dim).  The POSITION SOURCE is the air lane's
real roster store (``phibed/nanoid/roster.py`` — the ladder
ISSUED -> IN_FLIGHT -> WORKING -> RETURNED); the MM MAPPING is a structure ->
its mesh-bounds centre ``(x, z)`` (the anatomy render's OWN ``bounds_mm``).

The contract (each claim carries its falsified-if):

 (a) the POSITION SOURCE is the real roster — the overlay's nanoid ids +
     states are the store's OWN;  FALSIFIED IF an id/state is invented;
 (b) the MM MAPPING is a structure -> its mesh-bounds CENTRE — FALSIFIED IF
     an anchor is not the bounds centre of the named structure;
 (c) every roster nanoid is mapped, and an unmapped structure is SPOKEN
     (never an invented anchor);  FALSIFIED IF an anchor is fabricated or an
     unmapped structure is silent;
 (d) the VERDICTS are the roster's OWN states — FALSIFIED IF a verdict is
     invented or a state is dropped;
 (e) the MEASURED READING is the freshest session map's OWN ``rung_coherence``
     for the structure, or ``[ABSENT]`` when the map has none — FALSIFIED IF
     a reading is invented or a present reading is dropped;
 (f) the overlay is DETERMINISTIC + sha-bound — FALSIFIED IF two builds
     differ or the sha does not re-derive;
 (g) the overlay carries NO wall-clock/random field — FALSIFIED IF a payload
     key names a clock or a random source.

Every fixture is the build's OWN (the real roster store + the real session map
+ the real anatomy render); nothing is invented.
"""
from __future__ import annotations

import json
import math

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas import anatomy_render as ar
from phibed.atlas import nanobot_overlay as no


# ---------------------------------------------------------------------------
# The fixtures (the build's own)
# ---------------------------------------------------------------------------
def _load_render() -> dict:
    """The real anatomy render payload (the artefact when it is valid)."""
    art = ar.DEFAULT_ARTIFACT
    if art.exists():
        try:
            cached = json.loads(art.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cached = None
        if (isinstance(cached, dict)
                and cached.get("schema") == ar.SCHEMA
                and cached.get("render_sha256") == ar.payload_sha256(cached)):
            return cached
    return ar.render()


@pytest.fixture(scope="module")
def render_payload() -> dict:
    return _load_render()


@pytest.fixture(scope="module")
def overlay(render_payload) -> dict:
    return no.build_overlay(render_payload)


def _roster_rows(overlay: dict) -> dict:
    """The overlay's nanobots by nanoid id."""
    return {n["nanoid_id"]: n for n in overlay["nanobots"]}


def _structure(payload: dict, name: str) -> dict:
    return next(s for s in payload["structures"] if s["name"] == name)


def _centre(bounds: list) -> list:
    return [(bounds[0][0] + bounds[1][0]) / 2.0,
            (bounds[0][1] + bounds[1][1]) / 2.0]


# ---------------------------------------------------------------------------
# (a) the position source is the real roster
# ---------------------------------------------------------------------------
def test_the_position_source_is_the_real_roster_store(overlay):
    src = overlay["source"]
    assert src["kind"] == "nanoid-roster"
    assert src["n_rows"] == overlay["n_nanobots"] > 0
    assert src["plan_id"]
    # the ids are the roster's OWN (a real store file, never a placeholder)
    from phibed.nanoid import roster as roster_mod
    store = roster_mod.store_dir()
    files = sorted(store.glob("nanoid_roster_*.json"))
    assert files, "the real roster store is absent"
    real = roster_mod.Roster.load(files[-1])
    real_rows = {r["nanoid_id"]: r for r in real.rows()}
    assert set(real_rows) == set(_roster_rows(overlay))


def test_every_nanobots_state_is_the_roster_rows_own(overlay):
    from phibed.nanoid import roster as roster_mod
    files = sorted(roster_mod.store_dir().glob("nanoid_roster_*.json"))
    real = {r["nanoid_id"]: r for r in roster_mod.Roster.load(files[-1]).rows()}
    for n in overlay["nanobots"]:
        assert n["state"] == real[n["nanoid_id"]]["state"]
        assert n["verdict"] == n["state"]


# ---------------------------------------------------------------------------
# (b) the mm mapping is a structure -> its mesh-bounds centre
# ---------------------------------------------------------------------------
def test_a_known_structure_maps_to_its_bounds_centre(render_payload, overlay):
    """A known roster structure -> the CENTRE of its OWN bounds_mm."""
    name = overlay["nanobots"][0]["structure"]
    expected = _centre(_structure(render_payload, name)["bounds_mm"])
    assert no.structure_anchor(render_payload, name) == expected
    got = next(n for n in overlay["nanobots"] if n["structure"] == name)
    assert got["anchor_mm"] == expected


def test_every_anchor_is_the_centre_of_its_named_structure(render_payload,
                                                           overlay):
    for n in overlay["nanobots"]:
        st = _structure(render_payload, n["structure"])
        assert n["anchor_mm"] == _centre(st["bounds_mm"])
        # the anchor lies inside its OWN structure's bounds (never outside)
        b = st["bounds_mm"]
        assert b[0][0] <= n["anchor_mm"][0] <= b[1][0]
        assert b[0][1] <= n["anchor_mm"][1] <= b[1][1]
        assert n["concept_id"] == st["concept_id"]
        assert n["layer"] == st["layer"]


def test_anchors_are_distinct_per_structure(render_payload, overlay):
    """Two nanoids on the same structure share its ONE anchor (the honest
    mapping — a structure is one coordinate, not a per-nanoid invention)."""
    by_struct: dict = {}
    for n in overlay["nanobots"]:
        by_struct.setdefault(n["structure"], set()).add(
            tuple(n["anchor_mm"]))
    for name, anchors in by_struct.items():
        assert len(anchors) == 1, name


# ---------------------------------------------------------------------------
# (c) unmapped structures are spoken, never invented
# ---------------------------------------------------------------------------
def test_an_unmapped_structure_is_spoken_not_invented(render_payload):
    rows = [{"nanoid_id": "N-TEST0001",
             "address": {"technique": "internal-heal", "rung": 1, "digit": 1,
                         "variant": "internal-heal",
                         "structure": "a structure that is not in the atlas"},
             "state": "WORKING"}]
    doc = no.build_overlay(render_payload, roster_rows=rows, readings={})
    assert doc["mapping"]["n_mapped"] == 0
    assert doc["mapping"]["n_unmapped"] == 1
    assert doc["mapping"]["unmapped"] == [
        {"nanoid_id": "N-TEST0001",
         "structure": "a structure that is not in the atlas"}]
    n = doc["nanobots"][0]
    assert n["anchor_mm"] is None
    assert n["concept_id"] is None
    # the id + verdict are still the roster's OWN (the mapping is absent, the
    # row is not dropped)
    assert n["nanoid_id"] == "N-TEST0001"
    assert n["verdict"] == "WORKING"


# ---------------------------------------------------------------------------
# (d) the verdicts are the roster's own states
# ---------------------------------------------------------------------------
def test_the_verdict_counts_are_the_roster_states(overlay):
    counts = overlay["verdicts"]["counts"]
    assert set(counts) == {"WORKING", "IN_FLIGHT", "RETURNED", "ISSUED"}
    assert sum(counts.values()) == overlay["n_nanobots"]
    real_counts: dict = {}
    for n in overlay["nanobots"]:
        real_counts[n["verdict"]] = real_counts.get(n["verdict"], 0) + 1
    for state in counts:
        assert counts[state] == real_counts.get(state, 0)
    # the rule is the renderWatchDots discipline, spoken
    assert "WORKING lit" in overlay["verdicts"]["rule"]
    assert "dim" in overlay["verdicts"]["rule"]


# ---------------------------------------------------------------------------
# (e) the measured reading is the session map's OWN rung_coherence / [ABSENT]
# ---------------------------------------------------------------------------
def test_readings_are_the_freshest_session_maps_own(render_payload, overlay):
    from phibed.session_map import store_dir
    files = sorted(store_dir().glob("session_map_*.json"))
    assert files, "the real session-map store is absent"
    sm = json.loads(files[-1].read_text(encoding="utf-8"))
    readings = {s["name"]: s.get("rung_coherence")
                for s in sm["body"]["structures"]}
    assert overlay["reading_source"]["kind"] == "session-map"
    assert overlay["reading_source"]["path"] == str(files[-1])
    for n in overlay["nanobots"]:
        expect = readings.get(n["structure"])
        if isinstance(expect, (int, float)) and not isinstance(expect, bool):
            assert n["reading"] == float(expect)
            assert n["reading_kind"] == "rung_coherence"
            assert n["reading_source"] == "session-map"
        else:
            assert n["reading"] == "[ABSENT]"
            assert n["reading_kind"] == "[ABSENT]"


def test_at_least_one_reading_is_a_real_number(overlay):
    """The real session map carries rung_coherence for the roster structures,
    so the overlay is not all-[ABSENT] on this build."""
    assert any(isinstance(n["reading"], float) for n in overlay["nanobots"])


def test_a_missing_reading_is_absent_never_invented(render_payload, overlay):
    """With NO session map bound, every reading is [ABSENT] — never a made-up
    number, never a silent drop."""
    doc = no.build_overlay(render_payload, readings={})
    assert doc["reading_source"]["kind"] == "session-map"
    assert doc["reading_source"]["n_structures"] == 0
    assert doc["n_nanobots"] == overlay["n_nanobots"]
    for n in doc["nanobots"]:
        assert n["reading"] == "[ABSENT]"
        assert n["reading_kind"] == "[ABSENT]"
        assert n["reading_source"] == "[ABSENT]"


# ---------------------------------------------------------------------------
# (f) deterministic + sha-bound
# ---------------------------------------------------------------------------
def test_the_overlay_is_deterministic(render_payload, overlay):
    again = no.build_overlay(render_payload)
    assert again["overlay_sha256"] == overlay["overlay_sha256"]
    assert no.payload_sha256(again) == again["overlay_sha256"]


def test_the_overlay_sha256_rederives_from_the_canonical_json(overlay):
    body = {k: v for k, v in overlay.items() if k != "overlay_sha256"}
    import hashlib
    expect = hashlib.sha256(json.dumps(body, sort_keys=True,
                                       ensure_ascii=False,
                                       default=str).encode("utf-8")).hexdigest()
    assert overlay["overlay_sha256"] == expect


def test_the_artefact_roundtrips(tmp_path, render_payload, overlay):
    path = tmp_path / "overlay.json"
    written = no.write_payload(overlay, path)
    assert written["ok"] is True
    assert written["sha256"] == overlay["overlay_sha256"]
    back = json.loads(path.read_text(encoding="utf-8"))
    assert back["overlay_sha256"] == overlay["overlay_sha256"]
    assert back["nanobots"] == overlay["nanobots"]


def test_the_artefact_freshness_rebuilds_a_stale_cache(tmp_path, render_payload):
    """The overlay's sources are LIVE files: a cache older than its newest
    source is STALE (the route rebuilds), never a stale swarm served as
    current.  The payload itself carries no clock (the mtime is cache
    invalidation only)."""
    import os
    src = tmp_path / "roster.json"
    src.write_text("{}", encoding="utf-8")
    doc = no.build_overlay(
        render_payload, roster_rows=[{"nanoid_id": "N-FRESH001",
                                      "address": {"technique": "internal-heal",
                                                  "rung": 1, "digit": 1,
                                                  "variant": "internal-heal",
                                                  "structure": "heart"},
                                      "state": "WORKING"}],
        readings={},
        roster_source={"kind": "nanoid-roster", "path": str(src), "n_rows": 1})
    art = tmp_path / "overlay.json"
    no.write_payload(doc, art)
    assert no.artefact_current(art) is True
    # a source newer than the artefact -> stale
    future = art.stat().st_mtime + 10.0
    os.utime(src, (future, future))
    assert no.artefact_current(art) is False
    # an absent artefact is stale
    assert no.artefact_current(tmp_path / "absent.json") is False


# ---------------------------------------------------------------------------
# (g) no wall-clock / random field
# ---------------------------------------------------------------------------
def test_the_overlay_carries_no_clock_or_random_field(overlay):
    banned = ("time", "timestamp", "now", "random", "seed", "uuid", "date")
    for key in overlay:
        assert key.lower() not in banned, key
    assert overlay["floor"] == PHI_INV
    assert overlay["deep_floor"] == VOID_GUARD
    # the constants are the estate's OWN (never a rounded copy)
    assert overlay["constants"]["C_CRIT"] == C_CRIT == 0.563263
    assert overlay["constants"]["C_TARGET"] == C_TARGET == 0.95
    assert overlay["constants"]["PHI_INV"] == PHI_INV
    assert overlay["constants"]["PHI"] == PHI
    assert overlay["constants"]["F_BASE"] == F_BASE
    # the verdict is [MEASURED] (the device is hardware; never "simulated")
    assert overlay["verdict"] == "[MEASURED]"
    assert "simulated" not in overlay["verdict"]
    # the mapping + the grade are spoken in the declaration
    assert "DECLARED mapping" in overlay["declaration"]
    assert "[MEASURED]" in overlay["declaration"]


# ---------------------------------------------------------------------------
# (h) the UI's shape: every field the renderer reads is present + well-typed
# ---------------------------------------------------------------------------
def test_the_overlay_payload_parses_in_the_ui_shape(overlay):
    assert overlay["schema"] == no.SCHEMA
    assert overlay["ok"] is True and overlay["refused"] is not True
    assert overlay["n_nanobots"] == len(overlay["nanobots"])
    for n in overlay["nanobots"]:
        for key in ("nanoid_id", "structure", "anchor_mm", "state", "verdict",
                    "technique", "rung", "reading", "reading_kind"):
            assert key in n, key
        assert isinstance(n["nanoid_id"], str) and n["nanoid_id"]
        assert isinstance(n["structure"], str) and n["structure"]
        assert isinstance(n["technique"], str) and n["technique"]
        assert isinstance(n["rung"], int) and not isinstance(n["rung"], bool)
        assert n["verdict"] in ("WORKING", "IN_FLIGHT", "RETURNED", "ISSUED")
        if n["anchor_mm"] is not None:
            assert (isinstance(n["anchor_mm"], list) and len(n["anchor_mm"]) == 2
                    and all(isinstance(v, (int, float))
                            for v in n["anchor_mm"]))
        assert isinstance(n["reading"], (float, int, str))


def test_the_overlay_is_anchored_inside_the_anatomy_plate(render_payload,
                                                         overlay):
    b = render_payload["bounds_mm"]
    for n in overlay["nanobots"]:
        if n["anchor_mm"] is None:
            continue
        assert b[0][0] - 1 <= n["anchor_mm"][0] <= b[1][0] + 1
        assert b[0][1] - 1 <= n["anchor_mm"][1] <= b[1][1] + 1
