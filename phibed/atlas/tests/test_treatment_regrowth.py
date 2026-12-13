# phibed/atlas/tests/test_treatment_regrowth.py
# -*- coding: utf-8 -*-
"""THE HOLOGRAPHIC REGROWTH × THE TREATMENT (the plan's P5, §4.3 + §3).

The plan: *every treatment through the UI system + the holographic regrowth
test* — the P3c regrowth render's growth asserted against the treatment's
rung/closure (**the growth visible; the mechanism never**).

THE CORRESPONDENCE.  The regrowth (``phibed/atlas/regrowth_render.py``) is
family H's OWN growth render: the LIVE BODY DISPLAY's paint rows (the
mission's per-structure ``closure`` + ``heal_delta``) bound onto the anatomy
render's OWN geometry by the atlas rung correspondence (a structure's
``concept_id`` -> its paint row).  The treatment the render carries is the
family-H mission's RE-COHERE (``nanobots.mission.recohere_structure`` — the
``healing.restore`` programme on the spliced coherence, Law 206); the
mission's per-rung ``heal_delta`` and ``coherence`` are the treatment's OWN
readings, and the estate's closure grammar
(``nanobots.waver._closure``: ``closure = heal_delta / (C_target - c_before)``)
is the treatment's closure.

The contract (each claim carries its falsified-if):

 (a) the regrowth's closure IS the treatment's closure: for every addressed
     structure, the render's ``closure`` equals the mission's closure at that
     structure's rung (the estate's own grammar, woven — never re-derived);
     FALSIFIED IF a growth row's closure contradicts the treatment;
 (b) the regrowth's RUNG is the treatment's rung: the row's ``rung`` is the
     mission reading's rung (the atlas correspondence);  FALSIFIED IF a row
     rides the wrong rung;
 (c) the growth is VISIBLE and matches the closure: ``growth_mm`` is exactly
     ``GROWTH_MAX_MM · closure`` and the grown bounds strictly contain the
     base bounds;  FALSIFIED IF the growth is a no-op or contradicts the
     closure;
 (d) the growth VARIES with the rung (the correspondence is real, not a
     token one);  FALSIFIED IF every rung grows the same;
 (e) the MECHANISM IS NEVER RENDERED: no mechanism token, no solver state;
     FALSIFIED IF a token/key appears.

Every fixture is the build's OWN (the real anatomy render + the real family-H
mission + the real regrowth render); nothing is invented.
"""
from __future__ import annotations

import json

import pytest

from phibed import C_TARGET, PHI_INV, VOID_GUARD
from phibed.atlas import anatomy_render as ar
from phibed.atlas import regrowth_render as rr
from phibed.nanobots import waver


# ---------------------------------------------------------------------------
# The fixtures (the build's own)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def render_payload() -> dict:
    """The real anatomy render (the cacheable artefact; one deterministic read)."""
    return ar.render()


@pytest.fixture(scope="module")
def mission() -> dict:
    """The family-H mission (the treatment the regrowth renders)."""
    return rr.run_mission(rr.default_person())


@pytest.fixture(scope="module")
def treatment_rows(mission) -> dict:
    """The treatment's per-rung readings (the mission's OWN rows)."""
    return {int(s["rung"]): s for s in mission["structures"]}


@pytest.fixture(scope="module")
def regrowth(render_payload) -> dict:
    return rr.build_regrowth(render_payload)


def _by_concept(payload: dict) -> dict:
    return {s["concept_id"]: s for s in payload["structures"]}


def _contains(outer: list, inner: list, tol: float = 1e-6) -> bool:
    return (outer[0][0] <= inner[0][0] + tol
            and outer[0][1] <= inner[0][1] + tol
            and outer[1][0] >= inner[1][0] - tol
            and outer[1][1] >= inner[1][1] - tol)


# ---------------------------------------------------------------------------
# (a) the regrowth's closure IS the treatment's closure
# ---------------------------------------------------------------------------
def test_the_regrowth_closure_is_the_treatments_closure(regrowth,
                                                        treatment_rows):
    """Every addressed structure's closure equals the mission's closure at
    its rung — the estate's own closure grammar, woven (never re-derived)."""
    checked = 0
    for row in regrowth["growth"]["structures"]:
        if row["closure"] == rr.GROWTH_ABSENT:
            continue
        treatment = treatment_rows[row["rung"]]
        closure = waver._closure(float(treatment["heal_delta"]),
                                 float(treatment["coherence"]))
        assert closure is not None, row["name"]
        assert row["closure"] == pytest.approx(closure, abs=1e-12), row["name"]
        # the treatment's heal delta is the render's OWN heal delta
        assert row["heal_delta"] == pytest.approx(
            float(treatment["heal_delta"]), abs=1e-12)
        checked += 1
    assert checked > 0


# ---------------------------------------------------------------------------
# (b) the regrowth's rung is the treatment's rung
# ---------------------------------------------------------------------------
def test_the_regrowth_rung_is_the_treatments_rung(regrowth, treatment_rows):
    """The addressed structures' rungs are exactly the mission's targeted
    rungs (the atlas rung correspondence)."""
    render_rungs = {row["rung"] for row in regrowth["growth"]["structures"]
                    if row["closure"] != rr.GROWTH_ABSENT}
    assert render_rungs <= set(treatment_rows)
    assert render_rungs, "the growth addresses no rung — the correspondence is dead"


# ---------------------------------------------------------------------------
# (c) the growth is visible and matches the closure
# ---------------------------------------------------------------------------
def test_the_growth_is_visible_and_matches_the_closure(regrowth,
                                                       render_payload):
    """``growth_mm`` is exactly ``GROWTH_MAX_MM · closure`` and the grown
    bounds strictly contain the base bounds (the tissue thickens)."""
    base = _by_concept(render_payload)
    grown_rows = 0
    for row in regrowth["growth"]["structures"]:
        if not row["grown"]:
            assert row["polygons"] == []
            assert row["grown_bounds_mm"] is None
            continue
        grown_rows += 1
        closure = float(row["closure"])
        assert row["growth_mm"] == pytest.approx(
            rr.GROWTH_MAX_MM * closure, abs=1e-9)
        assert row["growth_ratio"] > 1.0
        b = base[row["concept_id"]]["bounds_mm"]
        assert _contains(row["grown_bounds_mm"], b), row["name"]
        assert (row["grown_bounds_mm"][1][0] - row["grown_bounds_mm"][0][0]
                > b[1][0] - b[0][0])
        assert (row["grown_bounds_mm"][1][1] - row["grown_bounds_mm"][0][1]
                > b[1][1] - b[0][1])
    assert grown_rows == regrowth["growth"]["n_grown"] > 0


# ---------------------------------------------------------------------------
# (d) the growth varies with the rung
# ---------------------------------------------------------------------------
def test_the_growth_varies_with_the_rung(regrowth):
    """Structures SHARING a rung share the rung's closure; the closures vary
    across the rungs (the correspondence is real, not a token one)."""
    by_rung: dict = {}
    for row in regrowth["growth"]["structures"]:
        if not row["grown"]:
            continue
        by_rung.setdefault(row["rung"], set()).add(round(row["closure"], 9))
    assert len(by_rung) >= 3
    for rung, closures in by_rung.items():
        assert len(closures) == 1, (rung, closures)
    assert len({next(iter(c)) for c in by_rung.values()}) >= 3


# ---------------------------------------------------------------------------
# (e) the mechanism is never rendered
# ---------------------------------------------------------------------------
def test_the_mechanism_is_never_rendered(regrowth):
    from phibed.atlas import display as dm
    blob = json.dumps(regrowth, sort_keys=True, ensure_ascii=False,
                      default=str).lower()
    leaks = [token for token in dm.MECHANISM_TOKENS if token.lower() in blob]
    assert leaks == [], leaks
    assert regrowth["mechanism_redacted"] is True
    assert "MECHANISM" in regrowth["redaction"]


# ---------------------------------------------------------------------------
# The honesty (the floor + the grade)
# ---------------------------------------------------------------------------
def test_the_regrowth_constants_are_the_never_zero_physics(regrowth):
    assert regrowth["floor"] == PHI_INV == 0.6180339887498949
    assert regrowth["deep_floor"] == VOID_GUARD
    assert regrowth["constants"]["C_TARGET"] == C_TARGET == 0.95
    assert regrowth["verdict"] == "[DECLARED]"
    assert "simulated" not in regrowth["verdict"]
