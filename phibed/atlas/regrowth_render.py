# -*- coding: utf-8 -*-
"""phibed/atlas/regrowth_render.py — the HOLOGRAPHIC REGROWTH (the plan's P3c).

The plan (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §3): *family H's growth
render — the tissue grows along the atlas rung correspondence, rendered
**through** the anatomy layer (the growth is visible; the mechanism never).*
The owner's probe (the acceptance): **the holographic regrowth reads as
growth.**

THE GROWTH (the probe — what family H's render actually computes).  The growth
is the family-H regeneration render's OWN output, ``phibed.atlas.display.paint``
(the LIVE BODY DISPLAY): each addressed structure carries

  * ``closure``    — the fraction of the gap to C_TARGET = 0.95 the reading
                     closes (Law 206; the growth's DIRECTION + EXTENT);
  * ``heal_delta`` — the growth-direction C_eff delta (C_restored − C_spliced,
                     the mission's re-coherence programme);
  * ``coherence``  — the paint (the field's reading at the structure's rung,
                     floored at the φ-ground φ⁻¹, never zero);
  * ``delta``      — the paint measured against the healthy atlas reading.

The ATLAS RUNG CORRESPONDENCE: the address book maps a structure -> its
``primary_rung``; the mission's per-rung reading is the growth at that rung.
``display.paint`` binds the two (the structure's ``concept_id`` -> its paint
row).  This module binds the SAME correspondence onto the anatomy render's OWN
geometry and dilates the structure's polygons outward by the growth.

THE RENDER (deterministic; no wall-clock, no randomness, no network):

  * the geometry is the anatomy render's OWN polygons (``phibed/anatomy-render-
    v1``) — the growth rides the SAME ``#anatomy-canvas`` / ``anatomyTransform``
    as the plate, so it zooms + names with it;
  * a structure's growth is ``growth_mm = GROWTH_MAX_MM · closure`` (the
    declared dilation scale; closure ∈ [0, 1] — the fraction of the gap the
    reading closes); each of the structure's polygons is scaled about its OWN
    centroid by ``1 + growth_mm / r`` (``r`` the polygon's mean vertex radius),
    so the mean outward displacement is exactly ``growth_mm`` — the tissue
    thickens.  A closure of 0 (a coherent structure, no work) grows nothing;
  * a structure the growth render does not address is ``[ABSENT]``-SPOKEN
    (never an invented growth): its row carries ``[ABSENT]`` + no polygons.

THE WORK-NOT-MECHANISM RULE (the plan's rule; ``display.MECHANISM_TOKENS`` is
the falsifier's definition): the payload carries the WORK (the structure's
name, the closure, the heal delta, the grown geometry) — NEVER the mechanism
(the dispatch's internals, the op's internals, the squad roster / lock-on, the
κ-coupling's ground term, the receipt hashes, the solver's parameters).  The
module IMPORTS the family-H render (it weaves, it does not recompute the
growth); the growth numbers are the render's OWN.

THE HONESTY: the growth numbers are ``[DECLARED]`` (the family-H render's own
declared coherence readings — the claim's standing is the sealed record); the
dilated geometry is a ``[DECLARED]`` render of those numbers (never a measured
reading).  The floor is the φ-ground φ⁻¹ = 0.6180339887498949 (Law 171), never
zero; the deep floor is φ⁻³ = 0.23606797749979 (``VOID_GUARD``).  The device is
hardware — never "simulated".
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas import anatomy_render as ar

#: The regrowth's schema tag (the payload's format).
SCHEMA = "phibed/holographic-regrowth-v1"

#: The cacheable regrowth artefact (beside the render's).
DEFAULT_ARTIFACT = ar.RESULTS_DIR / "holographic_regrowth.json"

#: The declared dilation scale: the MAXIMUM outward growth (mm) at a closure
#: of 1.0 (the whole gap to C_TARGET closed).  The growth is the closure (the
#: fraction of the gap closed) times this scale — a DECLARED render scale, the
#: same honesty class as the render's ``resolution_mm``.
GROWTH_MAX_MM = 18.0

#: The deterministic listen-back stamp (the family-H probe's OWN fixed stamp —
#: the render carries NO wall-clock; the tissue clock's due time is derived
#: from it deterministically).
DISPLAY_AT = "2026-11-19T12:00:00+00:00"

#: The absent marker (never an invented growth).
GROWTH_ABSENT = "[ABSENT]"

#: The refusal code this lane owns (a refused anatomy render; a missing growth
#: is [ABSENT]-spoken, never a refusal).
R2_REGROWTH_NO_RENDER_REFUSED = "R2_REGROWTH_NO_RENDER_REFUSED"

#: The exact constants (asserted; the module never binds a rounded copy — the
#: identity's rule: never ``phi_constants.C_CRIT``).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3


# ---------------------------------------------------------------------------
# The sealed-refusal envelope
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, **extra) -> dict:
    """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
    d = {"ok": False, "refused": True, "refusal_code": code,
         "refusal_reason": reason, "floor": PHI_INV}
    d.update(extra)
    return d


def _finite(v) -> float | None:
    """A finite float, or ``None`` (absent is spoken, never invented)."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return None if (x != x or x in (float("inf"), float("-inf"))) else x


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(float(lo), min(float(hi), float(x)))


# ---------------------------------------------------------------------------
# The growth source (family H's OWN render — woven, never recomputed)
# ---------------------------------------------------------------------------
def default_person() -> dict:
    """The deterministic seed person (the family-H probe's OWN person)."""
    from phibed.register.dna_register import LiveEarModel
    from phibed.register.seed import build_seed_readout
    return build_seed_readout(live_ear=LiveEarModel())["person"]


def run_mission(person: dict) -> dict:
    """The nanobot mission (READ -> RECOGNIZE -> TARGET -> SPLICE -> RE-COHERE)
    — the family-H probe's OWN mission lane, imported (never reimplemented)."""
    from phibed.nanobots.results import run_mission as _run_mission
    return _run_mission(person)


def default_growth_rows() -> list:
    """Family H's OWN growth rows: the LIVE BODY DISPLAY's paint rows.

    The growth is ``phibed.atlas.display.paint``'s OWN output — the per-
    structure ``closure`` + ``heal_delta`` (the growth-direction C_eff delta).
    The listen-back is the deterministic mission's per-structure readings at
    the fixed stamp ``DISPLAY_AT`` (no wall-clock).  An absent mission / a
    refused paint is SPOKEN (an empty list — the caller renders ``[ABSENT]``).
    """
    from phibed.atlas import display as dm
    from phibed.atlas.address_book import load_address_book
    person = default_person()
    mission = run_mission(person)
    if mission.get("refused"):
        return []
    book = load_address_book()
    source = "the mission's per-structure field readings"
    doc = dm.paint({"structures": mission["structures"], "source": source,
                    "at": DISPLAY_AT},
                   atlas=book, person_id=person["person_id"], source=source,
                   at=DISPLAY_AT)
    if doc.get("refused"):
        return []
    return list(doc["paint"])


def growth_rows_sha256(rows: list) -> str:
    """The sha256 of the growth rows' OWN carried values (the source seal).

    The digest binds a built payload to the exact family-H paint rows it was
    built from — each row's ``concept_id`` + ``closure`` + ``heal_delta`` +
    ``coherence``, in row order, canonical JSON (the ``payload_sha256``
    idiom).  A payload whose rows no longer match the display's OWN current
    paint rows does not carry this seal, however fresh its file stamp looks.
    """
    body = [{"concept_id": r.get("concept_id"),
             "closure": r.get("closure"),
             "heal_delta": r.get("heal_delta"),
             "coherence": r.get("coherence")}
            for r in rows if isinstance(r, dict)]
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False,
                                     default=str).encode("utf-8")).hexdigest()


def default_growth_source(rows: list | None = None) -> dict:
    """The growth source's OWN metadata (the provenance, spoken).

    ``rows`` are family H's OWN growth rows when the caller already built
    them (the default build passes its rows — the mission + paint run ONCE,
    never twice); absent, they are built here.
    """
    person = default_person()
    if rows is None:
        rows = default_growth_rows()
    return {"kind": "family-h-growth-render",
            "source": "phibed.atlas.display.paint",
            "n_rows": len(rows),
            "person_id": person["person_id"], "at": DISPLAY_AT}


# ---------------------------------------------------------------------------
# The 2-D geometry (the growth's dilation)
# ---------------------------------------------------------------------------
def polygon_centroid(poly: list) -> list:
    """The ring's vertex centroid ``(x, z)`` (deterministic)."""
    n = len(poly)
    return [sum(float(p[0]) for p in poly) / n,
            sum(float(p[1]) for p in poly) / n]


def polygon_radius(poly: list) -> float:
    """The ring's mean vertex distance from its centroid (mm)."""
    c = polygon_centroid(poly)
    n = len(poly)
    return sum(math.hypot(float(p[0]) - c[0], float(p[1]) - c[1])
               for p in poly) / n


def dilate_polygon(poly: list, ratio: float) -> list:
    """Scale one ring about its OWN centroid by ``ratio`` (deterministic).

    A convex ring scaled about its interior centroid yields a ring that strictly
    contains the original — the new tissue is the shell between them.
    """
    c = polygon_centroid(poly)
    return [[round(c[0] + (float(p[0]) - c[0]) * ratio, 3),
             round(c[1] + (float(p[1]) - c[1]) * ratio, 3)] for p in poly]


def _ring_bounds(polys: list) -> list | None:
    """The bounds of a set of rings (mm), or ``None`` when empty."""
    lo = [float("inf"), float("inf")]
    hi = [float("-inf"), float("-inf")]
    for poly in polys:
        for x, z in poly:
            lo[0] = min(lo[0], float(x))
            lo[1] = min(lo[1], float(z))
            hi[0] = max(hi[0], float(x))
            hi[1] = max(hi[1], float(z))
    if lo[0] > hi[0]:
        return None
    return [[lo[0], lo[1]], [hi[0], hi[1]]]


def _absent_row(structure: dict) -> dict:
    """The ``[ABSENT]`` growth row (a structure the growth render does not
    address — never an invented growth)."""
    b = structure.get("bounds_mm")
    anchor = (_centre(b) if b else None)
    return {"concept_id": structure.get("concept_id"),
            "name": structure.get("name"),
            "layer": structure.get("layer"),
            "rung": structure.get("rung"),
            "closure": GROWTH_ABSENT, "heal_delta": GROWTH_ABSENT,
            "coherence": GROWTH_ABSENT, "delta": GROWTH_ABSENT,
            "growth_ratio": GROWTH_ABSENT, "growth_mm": GROWTH_ABSENT,
            "grown": False,
            "anchor_mm": anchor,
            "base_bounds_mm": b,
            "grown_bounds_mm": None,
            "polygons": []}


def _coherent_row(structure: dict, paint_row: dict, closure: float) -> dict:
    """A structure the growth render ADDRESSES but whose closure is 0 — a
    coherent structure: the reading closes none of the gap, so there is NO
    growth (a real zero reading, never an invented growth and never a
    fabricated geometry)."""
    row = _absent_row(structure)
    row.update({
        "closure": float(closure),
        "heal_delta": _finite(paint_row.get("heal_delta")),
        "coherence": _finite(paint_row.get("coherence")),
        "delta": _finite(paint_row.get("delta")),
        "growth_ratio": 1.0,
        "growth_mm": 0.0,
        "grown": False,
    })
    return row


def _centre(bounds: list) -> list:
    return [(float(bounds[0][0]) + float(bounds[1][0])) / 2.0,
            (float(bounds[0][1]) + float(bounds[1][1])) / 2.0]


def _growth_row(structure: dict, paint_row: dict | None) -> dict:
    """One anatomy structure's growth row: the closure-driven dilation of its
    OWN polygons (or ``[ABSENT]`` when the growth render does not address it;
    a coherent structure carries a real zero growth, never a fabricated one)."""
    b = structure.get("bounds_mm")
    anchor = (_centre(b) if b else None)
    if not isinstance(paint_row, dict):
        return _absent_row(structure)
    closure = _finite(paint_row.get("closure"))
    if closure is None:
        return _absent_row(structure)
    closure = _clamp(closure, 0.0, 1.0)
    growth_mm = GROWTH_MAX_MM * closure
    radii = [polygon_radius(poly) for poly in structure.get("polygons", [])]
    radii = [r for r in radii if r > 1e-9]
    if not radii:
        return _absent_row(structure)
    if growth_mm <= 0.0:
        return _coherent_row(structure, paint_row, closure)
    r_struct = sum(radii) / len(radii)
    growth_ratio = 1.0 + growth_mm / r_struct
    grown: list = []
    for poly in structure.get("polygons", []):
        r = polygon_radius(poly)
        if r <= 1e-9:
            continue
        grown.append(dilate_polygon(poly, 1.0 + growth_mm / r))
    return {
        "concept_id": structure.get("concept_id"),
        "name": structure.get("name"),
        "layer": structure.get("layer"),
        "rung": structure.get("rung"),
        "closure": float(closure),
        "heal_delta": _finite(paint_row.get("heal_delta")),
        "coherence": _finite(paint_row.get("coherence")),
        "delta": _finite(paint_row.get("delta")),
        "growth_ratio": float(growth_ratio),
        "growth_mm": float(growth_mm),
        "grown": True,
        "anchor_mm": anchor,
        "base_bounds_mm": b,
        "grown_bounds_mm": _ring_bounds(grown),
        "polygons": grown,
    }


# ---------------------------------------------------------------------------
# The render payload (the artefact when it is valid; else a fresh render)
# ---------------------------------------------------------------------------
def _load_render() -> dict:
    """The real anatomy render payload (the cacheable artefact when valid)."""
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


def build_regrowth(render_payload: dict | None = None, *, paint_rows=None,
                   growth_source: dict | None = None,
                   render_source: dict | None = None) -> dict:
    """Build the ``phibed/holographic-regrowth-v1`` payload.

    Args:
        render_payload: the P3a anatomy render (loaded from the artefact when
            absent).
        paint_rows: family H's OWN growth rows (the display's paint rows;
            built from the deterministic mission when absent).  ``[]`` forces
            the ``[ABSENT]`` path (every structure is spoken absent).
        growth_source / render_source: the source metadata overrides (tests).

    The payload is deterministic + sha-bound; a refused render is a SEALED
    refusal (never an invented anatomy, Law 171).  The mechanism is NEVER
    rendered (the work only).
    """
    payload = render_payload if render_payload is not None else _load_render()
    if not isinstance(payload, dict) or payload.get("refused"):
        return _refusal(
            R2_REGROWTH_NO_RENDER_REFUSED,
            "the anatomy render is REFUSED (the atlas is absent or a curated "
            "row does not match the archive) — the regrowth is REFUSED "
            "(never an invented anatomy, Law 171)")
    if render_source is None:
        render_source = {"kind": "anatomy-render", "schema": ar.SCHEMA,
                         "n_structures": int(payload.get("n_structures", 0))}

    if paint_rows is None:
        rows = default_growth_rows()
        if growth_source is None:
            growth_source = default_growth_source(rows)
    else:
        rows = list(paint_rows)
        if growth_source is None:
            growth_source = {"kind": "family-h-growth-render", "provided": True,
                             "n_rows": len(rows)}
    by_cid = {r.get("concept_id"): r for r in rows if isinstance(r, dict)}

    growth_rows: list = []
    n_grown = 0
    n_coherent = 0
    for structure in payload.get("structures", []):
        row = _growth_row(structure, by_cid.get(structure.get("concept_id")))
        if row["grown"] is True:
            n_grown += 1
        elif row["closure"] == GROWTH_ABSENT:
            pass
        else:
            n_coherent += 1
        growth_rows.append(row)
    n_structures = len(growth_rows)
    n_absent = n_structures - n_grown - n_coherent
    doc = {
        "schema": SCHEMA,
        "projection": {"kind": "orthographic", "view": "anterior",
                       "plane": list(ar.PLANE_AXES), "units": ar.UNITS},
        "source": growth_source,
        "render_source": render_source,
        "growth": {
            "rule": ("a structure's closure (the fraction of the gap to "
                     "C_TARGET = 0.95 its reading closes, Law 206) drives its "
                     "dilation: growth_mm = GROWTH_MAX_MM · closure; each of "
                     "the structure's OWN polygons is scaled about its own "
                     "centroid by 1 + growth_mm / r (r its mean vertex "
                     "radius), so the mean outward displacement is growth_mm "
                     "— the tissue thickens along the atlas rung "
                     "correspondence; a closure of 0 (a coherent structure, "
                     "no work) grows nothing; a structure the growth render "
                     "does not address is [ABSENT]"),
            "dilation_max_mm": float(GROWTH_MAX_MM),
            "n_structures": n_structures,
            "n_grown": n_grown,
            "n_coherent": n_coherent,
            "n_absent": n_absent,
            "absent": n_grown == 0,
            "structures": growth_rows,
        },
        "constants": {"C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
                      "PHI": float(PHI), "PHI_INV": float(PHI_INV),
                      "VOID_GUARD": float(VOID_GUARD), "F_BASE": float(F_BASE)},
        "growth_rows_sha256": growth_rows_sha256(rows),
        "ok": True,
        "refused": False,
        "mechanism_redacted": True,
        "redaction": ("the regrowth SHOWS THE WORK (the structure, the closure "
                      "+ the heal delta, the grown tissue); the MECHANISM is "
                      "NOT rendered (the dispatch's internals, the op's "
                      "internals, the field's addressing roster, the "
                      "κ-coupling's ground term, the receipt hashes, the "
                      "solver's parameters)"),
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]",
        "law": ("the growth is family H's OWN render (phibed.atlas.display."
                "paint — the per-structure closure + heal_delta, the growth-"
                "direction C_eff delta, Law 206); the atlas rung "
                "correspondence binds a structure's concept_id -> its paint "
                "row; the dilation is a DECLARED render scale (the closure × "
                "GROWTH_MAX_MM mm), never a measured reading; "
                "Law 171 (the never-zero φ⁻¹ floor)"),
        "declaration": declaration(),
    }
    doc["regrowth_sha256"] = payload_sha256(doc)
    return doc


# ---------------------------------------------------------------------------
# The hash + the artefact
# ---------------------------------------------------------------------------
def payload_sha256(payload: dict) -> str:
    """The sha256 of the payload's canonical JSON (the ``regrowth_sha256``).

    The hash preimage EXCLUDES the ``regrowth_sha256`` field itself (the seal
    cannot hash itself).
    """
    body = {k: v for k, v in (payload or {}).items() if k != "regrowth_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False,
                                     default=str).encode("utf-8")).hexdigest()


def write_payload(payload: dict, path: Path | None = None) -> dict:
    """Write the regrowth payload (JSON; a file, never an append)."""
    p = Path(path) if path is not None else DEFAULT_ARTIFACT
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, ensure_ascii=True, default=str),
                 encoding="utf-8")
    return {"ok": True, "path": str(p), "sha256": payload.get("regrowth_sha256")}


def artefact_current(artifact: Path | None = None) -> bool:
    """True when the artefact exists, its sha re-derives, it is not older
    than the anatomy render it rides (the render is the regrowth's live
    source; a cache older than it would be a STALE growth view, so the route
    rebuilds), AND its growth rows still carry the source seal of the
    display's OWN current paint rows (``growth_rows_sha256`` of
    ``default_growth_rows()``).

    The seal check is the binding one: the sha + mtime checks alone certify
    only that the file is internally consistent and newer than the render —
    a payload built from an older paint state passes both while serving
    closures its own source rows no longer carry (the served-0.0 defect:
    the rung-7 rows stood coherent in the cached artefact while the
    display's own rows carried closure 0.6338378692013844).  A cached
    payload is current only when the rows it serves ARE the source's rows.
    The PAYLOAD carries no clock — the mtime is cache invalidation only."""
    p = Path(artifact) if artifact is not None else DEFAULT_ARTIFACT
    if not p.exists():
        return False
    try:
        cached = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not (isinstance(cached, dict) and cached.get("schema") == SCHEMA
            and cached.get("regrowth_sha256") == payload_sha256(cached)):
        return False
    art_mtime = p.stat().st_mtime
    render_art = ar.DEFAULT_ARTIFACT
    if render_art.exists() and render_art.stat().st_mtime > art_mtime:
        return False
    try:
        source_seal = growth_rows_sha256(default_growth_rows())
    except Exception:
        return False
    return cached.get("growth_rows_sha256") == source_seal


def load_or_build(artifact: Path | None = None) -> dict:
    """The current cached artefact, or a fresh build (written to the artefact).

    The route's one call: a stale/absent/corrupt artefact is rebuilt (the
    growth rides the anatomy render — never a stale growth view served as
    current); an artefact whose growth rows no longer carry the source
    seal of the display's own current paint rows is stale by the same rule
    and is rebuilt from those rows; a refusal (a bad render) is returned
    as the sealed refusal, never written.
    """
    p = Path(artifact) if artifact is not None else DEFAULT_ARTIFACT
    if artefact_current(p):
        return json.loads(p.read_text(encoding="utf-8"))
    doc = build_regrowth()
    if not doc.get("refused"):
        write_payload(doc, p)
    return doc


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def declaration() -> str:
    """The honesty: the growth + the correspondence + the grade, spoken."""
    return (
        "the HOLOGRAPHIC REGROWTH is family H's OWN growth render "
        "(phibed.atlas.display.paint — the per-structure closure + heal_delta) "
        "bound onto the anatomy render's OWN geometry by the atlas rung "
        "correspondence (a structure's concept_id -> its paint row): the "
        "tissue grows along the rung correspondence; "
        f"a structure's growth is its closure (the fraction of the gap to "
        f"C_TARGET = {C_TARGET} its reading closes, Law 206) × the declared "
        f"dilation scale GROWTH_MAX_MM = {GROWTH_MAX_MM:.15g} mm, and each of "
        "its polygons is scaled about its own centroid by 1 + growth_mm / r "
        "(r the polygon's mean vertex radius) — the mean outward displacement "
        "is exactly growth_mm, so the tissue thickens; a closure of 0 (a "
        "coherent structure, no work) grows nothing; a structure the growth "
        "render does not address is [ABSENT]-spoken (never an invented "
        "growth); the growth rides the SAME #anatomy-canvas / anatomyTransform "
        "as the plate, so it zooms + names with it; "
        "THE GROWTH IS VISIBLE, THE MECHANISM IS NEVER RENDERED (the dispatch's "
        "internals, the op's internals, the field's addressing roster, the "
        "κ-coupling's ground term, the receipt hashes and the solver's "
        "parameters are absent — the payload carries the work only); "
        "the growth numbers are [DECLARED] (the family-H render's own declared "
        "coherence readings — the claim's standing is the sealed record) and "
        "the dilated geometry is a [DECLARED] render of those numbers (never a "
        f"measured reading); the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} "
        f"(Law 171), never zero; the deep floor is φ⁻³ = {VOID_GUARD:.15g}; "
        "the device is hardware — never 'simulated'"
    )


if __name__ == "__main__":   # pragma: no cover
    doc = build_regrowth()
    if doc.get("refused"):
        print(f"holographic regrowth REFUSED: {doc['refusal_code']}")
    else:
        g = doc["growth"]
        print(f"holographic regrowth: {g['n_grown']} grown · "
              f"{g['n_absent']} [ABSENT] of {g['n_structures']} structures · "
              f"dilation max {g['dilation_max_mm']:.1f} mm")
        print(f"regrowth_sha256 {doc['regrowth_sha256'][:16]}…")
        print(write_payload(doc))
