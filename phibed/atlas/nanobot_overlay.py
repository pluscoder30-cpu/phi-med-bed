# -*- coding: utf-8 -*-
"""phibed/atlas/nanobot_overlay.py — the NANOBOT OVERLAY (the plan's P3b).

The plan (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §3): *the nanoids ride the
structure coordinates (the PhysiCell/air lane's positions); the UI draws them
at their true positions, colored by verdict (WORKING lit, others dim) — the
existing ``renderWatchDots`` discipline, now on the anatomy.*

THE POSITION SOURCE (the honest one).  The air lane's roster
(``phibed/nanoid/roster.py``) is the bed's OWN ledger of its swarm: one row per
nanoid, its address ``{technique, rung, digit, variant, structure}`` and its
state on the ladder ``ISSUED -> IN_FLIGHT -> WORKING -> RETURNED``.  The
roster carries NO millimetre coordinate (a nanoid's address is a structure +
a rung/digit lane), so the position is MAPPED, never invented:

    a nanoid's ``address.structure``
        -> the anatomy render's structure of that name
        -> the CENTRE of its OWN mesh bounds ``bounds_mm``  (x, z), in mm.

A structure absent from the atlas is ``[ABSENT]``-SPOKEN (the row is kept, its
anchor is ``None`` — never a fabricated coordinate).  The PhysiCell face's
``agent_positions`` (the structure's own mesh vertices) is the geometry the
boundary/agent export writes; it is a per-vertex cloud, not a per-nanoid
position, so it is NOT used as the overlay's source (the roster is the swarm's
own accounting; the overlay speaks which one it rode).

THE VERDICT.  The roster row's OWN state is the verdict (WORKING lit, the
others dim — the ``renderWatchDots`` discipline).  No verdict is invented.

THE MEASURED READING.  The freshest session map
(``phibed/session_map.py``'s store) carries the body half's OWN per-structure
``rung_coherence`` — the instrument's readback of the field.  The overlay binds
it per structure; a structure the map does not carry reads ``[ABSENT]``
(never a made-up number).

THE PAYLOAD (``phibed/nanobot-overlay-v1``) is deterministic (the same render +
roster + session map give the same payload), cacheable (the results artefact),
and sha-bound (``overlay_sha256``).  It carries NO wall-clock/random field: the
roster's ``issued_ts`` / event ``ts`` stamps are provenance and are NOT copied.

THE HONESTY: the positions are a DECLARED mapping of the roster's OWN addresses
onto the render's OWN bounds; the verdicts + readings are the lanes' OWN data;
the overlay is ``[MEASURED]`` (the device is hardware — never "simulated").
The floor is the φ-ground φ⁻¹ = 0.6180339887498949 (Law 171), never zero; the
deep floor is φ⁻³ = 0.23606797749979 (``VOID_GUARD``).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas import anatomy_render as ar

# HOOKUP (Med Bed Work-Up, Nanobot Hookup Stage, Piece 10 — map row H10):
# this module's geometry quantities run from the finished Trimesh library
# in its field form — Trimesh (F10), LANDED, RUN, at its label (Dec-14
# board; ~/workspace/opencode-field/field-stack-libraries-2026-12-14/
# trimesh/converted/). The binding road is the map's stated road: the
# converted tree's parent stands first on the run wiring's PYTHONPATH, so
# the import below binds the converted library (pure Python; its
# _field.py carries the field form — the mesh caches, bounds among them,
# stand as ResidentMapping in the holographic store, on the FieldClock).
# Deciding site: structure_anchor() — the structure's bounds enter the
# bound library as a mesh (the bounds' own corner plate), the mesh's
# bounds are computed in the library and read back, and the anchor centre
# is read from that read-back. The verdict-colour leg (the roster row's
# OWN state, WORKING lit / the others dim) decides no geometry quantity
# and stands in this file, unhooked, at map row H10's own words (geometry
# only). No plain-value shadow of the anchor decides beside the mesh:
# the anchor is read from the mesh's read-back bounds alone.
import trimesh

# HOOKUP (Med Bed Work-Up, Nanobot Hookup Stage, Piece 17 — map row H21):
# this module's twin quantities run from the finished NanoTwin library in
# its field form, and its visualisation quantities from the finished
# NanoVisualize library in its field form — NanoTwin + NanoVisualize,
# CREATED-RUN at their design-battery labels (Board P-035 CLOSED;
# ~/workspace/opencode-field/manifest-campaign-2026-12-15/conversions/
# P-035/nanotwin/created/ · .../P-035/nanovisualize/created/). The
# binding road is the map's stated road in the addendum's form: each
# created tree's parent stands first on the run wiring's PYTHONPATH, so
# the imports below bind the created libraries (their quantities enter
# WaveScalar/ResidentArray on the Board 000 roads and are read back;
# counts and totals are ResidentArray read-back sums over the
# integer-exact leg). Deciding sites: the overlay's twin counts — the
# roster source's n_rows and build_overlay's n_nanobots / n_mapped /
# n_unmapped — are nanotwin.total read-backs over the tallies named at
# each site; the visualisation counts — the per-verdict counts the UI
# draws lit/dim by, and the reading sources' n_structures — are
# nanovisualize.viz_total read-backs over their tallies. The anchor
# centre stands at Piece 10's Trimesh hookup above (map row H10); the
# measured readings (the session map's OWN rung_coherence, floats) and
# the verdict state itself carry no quantity on either integer surface
# and stand in this file, unhooked by this piece; the sha leg is
# bookkeeping. No plain-value shadow of a routed count decides beside
# the read-backs: each routed count is read from its library alone.
import nanotwin
import nanovisualize

#: The overlay's schema tag (the payload's format).
SCHEMA = "phibed/nanobot-overlay-v1"

#: The cacheable overlay artefact (beside the render's).
DEFAULT_ARTIFACT = ar.RESULTS_DIR / "nanobot_overlay.json"

#: The verdict ladder's states (the roster's OWN; WORKING is the lit one).
VERDICT_LIT = "WORKING"
VERDICTS = ("WORKING", "IN_FLIGHT", "RETURNED", "ISSUED")

#: The reading's absent marker (never an invented number).
READING_ABSENT = "[ABSENT]"

#: The refusal codes this lane owns.
R2_NANOBOT_OVERLAY_NO_RENDER_REFUSED = "R2_NANOBOT_OVERLAY_NO_RENDER_REFUSED"
R2_NANOBOT_OVERLAY_ROSTER_REFUSED = "R2_NANOBOT_OVERLAY_ROSTER_REFUSED"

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


# ---------------------------------------------------------------------------
# The mm mapping (a structure -> its mesh-bounds centre)
# ---------------------------------------------------------------------------
def structure_anchor(payload: dict, name: str) -> list | None:
    """The structure's mesh-bounds CENTRE ``(x, z)`` in mm, or ``None``.

    The anchor is the anatomy render's OWN ``bounds_mm`` centre — the
    structure's projected bounding box, read from the OBJ headers (the P3a
    render).  A name absent from the payload, or a structure with no bounds,
    is ``None`` (absent is spoken, never a fabricated coordinate).
    """
    for s in (payload or {}).get("structures", []):
        if s.get("name") != name:
            continue
        b = s.get("bounds_mm")
        if not b:
            return None
        # the geometry, in the bound library's field form (HOOKUP,
        # Piece 10 — see the binding block at the head): the bounds'
        # corner plate enters the bound Trimesh as a mesh (the plate
        # stands in the (x, z) plane, y = 0), the mesh's bounds are
        # computed in the library — cached in its field form — and read
        # back, and the anchor is the CENTRE of that read-back.
        x0, x1 = float(b[0][0]), float(b[1][0])
        z0, z1 = float(b[0][1]), float(b[1][1])
        plate = trimesh.Trimesh(
            vertices=[[x0, 0.0, z0], [x1, 0.0, z0],
                      [x1, 0.0, z1], [x0, 0.0, z1]],
            faces=[[0, 1, 2], [0, 2, 3]], process=False)
        mb = plate.bounds
        return [(float(mb[0][0]) + float(mb[1][0])) / 2.0,
                (float(mb[0][2]) + float(mb[1][2])) / 2.0]
    return None


def _structure_index(payload: dict) -> dict:
    """The render's structures by name (the first row wins; names are unique)."""
    return {s.get("name"): s for s in (payload or {}).get("structures", [])}


# ---------------------------------------------------------------------------
# The position source (the air lane's real roster store)
# ---------------------------------------------------------------------------
def freshest_roster(store_dir=None) -> tuple:
    """The freshest roster store -> ``(Roster | None, the source metadata)``.

    The selection is the LEXICOGRAPHICALLY GREATEST ``nanoid_roster_*.json``
    (the store's content-tied name carries the plan + row count + ledger digest;
    the sort is deterministic — never a directory scan by mtime).  An absent
    store is SPOKEN (``None`` + ``absent: True``), never a fabricated roster.
    """
    from phibed.nanoid import roster as roster_mod
    d = Path(store_dir) if store_dir is not None else roster_mod.store_dir()
    files = sorted(d.glob("nanoid_roster_*.json"))
    if not files:
        return None, {"kind": "nanoid-roster", "absent": True, "n_rows": 0}
    r = roster_mod.Roster.load(files[-1])
    return r, {"kind": "nanoid-roster", "path": str(files[-1]),
               "plan_id": r.plan_id,
               "n_rows": nanotwin.total([1 for _ in r.rows()])}


# ---------------------------------------------------------------------------
# The measured-reading source (the freshest session map's OWN rung_coherence)
# ---------------------------------------------------------------------------
def freshest_readings(store_dir=None) -> tuple:
    """The freshest session map -> ``(readings_by_structure, the source meta)``.

    The selection is the lexicographically greatest ``session_map_*.json`` (its
    name leads with the UTC stamp; the sort is deterministic).  The reading is
    the body half's OWN per-structure ``rung_coherence`` — the instrument's
    readback, read as given, never recomputed.  An absent/unreadable map is
    SPOKEN (an empty dict + ``absent: True``), so every reading reads
    ``[ABSENT]`` — never a made-up number.
    """
    from phibed.session_map import store_dir as sm_store_dir
    d = Path(store_dir) if store_dir is not None else sm_store_dir()
    files = sorted(d.glob("session_map_*.json"))
    if not files:
        return {}, {"kind": "session-map", "absent": True, "n_structures": 0}
    try:
        doc = json.loads(files[-1].read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {}, {"kind": "session-map", "absent": True, "n_structures": 0,
                    "spoken": f"the session map {files[-1]} is unreadable: {exc}"}
    body = doc.get("body") or {}
    readings: dict = {}
    for s in body.get("structures") or []:
        if not isinstance(s, dict):
            continue
        v = s.get("rung_coherence")
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            readings[str(s.get("name"))] = float(v)
    return readings, {"kind": "session-map", "path": str(files[-1]),
                      "n_structures": nanovisualize.viz_total(
                          [1 for _ in (body.get("structures") or [])])}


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


# ---------------------------------------------------------------------------
# The overlay
# ---------------------------------------------------------------------------
def build_overlay(render_payload: dict | None = None, *, roster_rows=None,
                  readings=None, roster_source: dict | None = None,
                  reading_source: dict | None = None) -> dict:
    """Build the ``phibed/nanobot-overlay-v1`` payload.

    Args:
        render_payload: the P3a anatomy render (loaded from the artefact when
            absent).
        roster_rows: the air lane's rows (the freshest roster store when
            absent).  Each row is the roster's OWN view: ``nanoid_id``,
            ``address`` (``technique``/``rung``/``digit``/``variant``/
            ``structure``) and ``state``.
        readings: the per-structure measured readings (the freshest session
            map when absent).  ``{}`` forces the ``[ABSENT]`` path.
        roster_source / reading_source: the source metadata overrides (tests).

    The payload is deterministic + sha-bound; a refused render or an
    unreadable roster store is a SEALED refusal (never an invented overlay).
    """
    payload = render_payload if render_payload is not None else _load_render()
    if not isinstance(payload, dict) or payload.get("refused"):
        return _refusal(
            R2_NANOBOT_OVERLAY_NO_RENDER_REFUSED,
            "the anatomy render is REFUSED (the atlas is absent or a curated "
            "row does not match the archive) — the overlay is REFUSED (never "
            "an invented anatomy, Law 171)")
    structures = _structure_index(payload)

    # -- the position source: the air lane's real roster --------------------
    if roster_rows is None:
        try:
            roster, meta = freshest_roster()
        except (OSError, ValueError) as exc:
            return _refusal(
                R2_NANOBOT_OVERLAY_ROSTER_REFUSED,
                f"the nanoid roster store is unreadable or malformed: {exc} — "
                f"the overlay is REFUSED (never a fabricated swarm, Law 171)")
        rows = roster.rows() if roster is not None else []
        if roster_source is None:
            roster_source = meta
    else:
        rows = list(roster_rows)
        if roster_source is None:
            roster_source = {"kind": "nanoid-roster", "provided": True,
                             "n_rows": nanotwin.total([1 for _ in rows])}

    # -- the measured-reading source: the freshest session map ---------------
    if readings is None:
        readings, meta = freshest_readings()
        if reading_source is None:
            reading_source = meta
    else:
        readings = dict(readings)
        if reading_source is None:
            reading_source = {"kind": "session-map", "provided": True,
                              "n_structures": nanovisualize.viz_total(
                                  [1 for _ in readings])}

    nanobots: list = []
    unmapped: list = []
    counts = {state: 0 for state in VERDICTS}
    tallies = {state: [] for state in VERDICTS}
    for row in rows:
        addr = row.get("address") or {}
        name = str(addr.get("structure") or "")
        state = str(row.get("state") or "")
        anchor = structure_anchor(payload, name)
        if anchor is None:
            unmapped.append({"nanoid_id": row.get("nanoid_id"),
                             "structure": name})
        st = structures.get(name) or {}
        reading = readings.get(name)
        if isinstance(reading, (int, float)) and not isinstance(reading, bool):
            reading_val: object = float(reading)
            reading_kind = "rung_coherence"
            reading_src = "session-map"
        else:
            reading_val = READING_ABSENT
            reading_kind = READING_ABSENT
            reading_src = READING_ABSENT
        if state in counts:
            tallies[state].append(1)
        nanobots.append({
            "nanoid_id": row.get("nanoid_id"),
            "structure": name,
            "concept_id": st.get("concept_id"),
            "layer": st.get("layer"),
            "anchor_mm": anchor,
            "state": state,
            "verdict": state,
            "technique": str(addr.get("technique") or READING_ABSENT),
            "rung": addr.get("rung"),
            "digit": addr.get("digit"),
            "variant": str(addr.get("variant") or READING_ABSENT),
            "reading": reading_val,
            "reading_kind": reading_kind,
            "reading_source": reading_src,
        })

    # the counts, read back from the bound created libraries (HOOKUP,
    # Piece 17 — see the binding block at the head): the per-verdict
    # counts are NanoVisualize viz_total read-backs over the verdict
    # tallies; the twin counts are NanoTwin total read-backs over the
    # nanobot / mapped / unmapped tallies.
    counts = {state: nanovisualize.viz_total(tallies[state])
              for state in VERDICTS}
    n_nanobots = nanotwin.total([1 for _ in nanobots])
    n_unmapped = nanotwin.total([1 for _ in unmapped])
    n_mapped = nanotwin.total(
        [1 for b in nanobots if b["anchor_mm"] is not None])

    doc = {
        "schema": SCHEMA,
        "projection": {"kind": "orthographic", "view": "anterior",
                       "plane": list(ar.PLANE_AXES), "units": ar.UNITS},
        "source": roster_source,
        "reading_source": reading_source,
        "mapping": {
            "rule": ("a nanoid's address.structure -> the anatomy structure of "
                     "that name -> the CENTRE of its OWN mesh bounds (x, z) mm"),
            "anchor": "bounds_mm centre",
            "n_mapped": n_mapped,
            "n_unmapped": n_unmapped,
            "unmapped": unmapped,
        },
        "verdicts": {
            "rule": ("WORKING lit; ISSUED/IN_FLIGHT/RETURNED dim (the "
                     "renderWatchDots discipline)"),
            "counts": counts,
        },
        "nanobots": nanobots,
        "n_nanobots": n_nanobots,
        "constants": {"C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
                      "PHI": float(PHI), "PHI_INV": float(PHI_INV),
                      "VOID_GUARD": float(VOID_GUARD), "F_BASE": float(F_BASE)},
        "ok": True,
        "refused": False,
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[MEASURED]",
        "law": ("the positions are the air lane's OWN roster addresses mapped "
                "to the render's OWN bounds_mm centres [DECLARED]; the "
                "verdicts are the roster's OWN states; the readings are the "
                "freshest session map's OWN rung_coherence [MEASURED]; the "
                "overlay is a deterministic, cacheable, sha-bound mapping "
                "(the device is hardware — never 'simulated'); Law 171 (the "
                "never-zero φ⁻¹ floor)"),
        "declaration": declaration(roster_source, reading_source, counts,
                                   n_nanobots, n_unmapped),
    }
    doc["overlay_sha256"] = payload_sha256(doc)
    return doc


# ---------------------------------------------------------------------------
# The hash + the artefact
# ---------------------------------------------------------------------------
def payload_sha256(payload: dict) -> str:
    """The sha256 of the payload's canonical JSON (the ``overlay_sha256``).

    The hash preimage EXCLUDES the ``overlay_sha256`` field itself (the seal
    cannot hash itself).
    """
    body = {k: v for k, v in (payload or {}).items() if k != "overlay_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False,
                                     default=str).encode("utf-8")).hexdigest()


def write_payload(payload: dict, path: Path | None = None) -> dict:
    """Write the overlay payload (JSON; a file, never an append)."""
    p = Path(path) if path is not None else DEFAULT_ARTIFACT
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, ensure_ascii=True, default=str),
                 encoding="utf-8")
    return {"ok": True, "path": str(p), "sha256": payload.get("overlay_sha256")}


def artefact_current(artifact: Path | None = None) -> bool:
    """True when the artefact exists, its sha re-derives, and it is not older
    than its declared sources.

    The overlay's sources (the roster store + the session map) are LIVE files;
    a cache older than the newest source would be a STALE view of the swarm, so
    the route rebuilds.  (Cache invalidation reads file mtimes; the PAYLOAD
    carries no clock — the overlay itself stays wall-clock-free.)
    """
    p = Path(artifact) if artifact is not None else DEFAULT_ARTIFACT
    if not p.exists():
        return False
    try:
        cached = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not (isinstance(cached, dict) and cached.get("schema") == SCHEMA
            and cached.get("overlay_sha256") == payload_sha256(cached)):
        return False
    art_mtime = p.stat().st_mtime
    for key in ("source", "reading_source"):
        path = (cached.get(key) or {}).get("path")
        if path and Path(path).exists():
            if Path(path).stat().st_mtime > art_mtime:
                return False
    return True


def load_or_build(artifact: Path | None = None) -> dict:
    """The current cached artefact, or a fresh build (written to the artefact).

    The route's one call: a stale/absent/corrupt artefact is rebuilt (the
    overlay is live data — never a stale swarm served as current); a refusal
    (a bad render/roster) is returned as the sealed refusal, never written.
    """
    p = Path(artifact) if artifact is not None else DEFAULT_ARTIFACT
    if artefact_current(p):
        return json.loads(p.read_text(encoding="utf-8"))
    doc = build_overlay()
    if not doc.get("refused"):
        write_payload(doc, p)
    return doc


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def declaration(roster_source: dict | None = None,
                reading_source: dict | None = None, counts: dict | None = None,
                n_nanobots: int = 0, n_unmapped: int = 0) -> str:
    """The honesty: the source + the mapping + the verdict + the reading + the
    grade, spoken (never a silent absence)."""
    roster_clause = ("the position source is the air lane's real roster "
                     "(phibed/nanoid/roster.py: the ladder ISSUED -> IN_FLIGHT "
                     "-> WORKING -> RETURNED)")
    if roster_source:
        if roster_source.get("absent"):
            roster_clause += (" — ABSENT on this build (no roster store file), "
                              "so the overlay carries no nanoids (never a "
                              "fabricated swarm)")
        elif roster_source.get("path"):
            roster_clause += (f" — {roster_source['path']} "
                              f"(plan {roster_source.get('plan_id')!r}, "
                              f"{roster_source.get('n_rows')} rows)")
    reading_clause = ("the measured reading is the freshest session map's OWN "
                      "rung_coherence per structure")
    if reading_source:
        if reading_source.get("absent"):
            reading_clause += (" — ABSENT on this build, so every reading is "
                               "[ABSENT] (never a made-up number)")
        elif reading_source.get("path"):
            reading_clause += (f" — {reading_source['path']} "
                               f"({reading_source.get('n_structures')} "
                               f"structures)")
    count_clause = ""
    if counts:
        count_clause = ("the verdict counts are " + ", ".join(
            f"{state} {counts[state]}" for state in VERDICTS) + "; ")
    return (
        "the NANOBOT OVERLAY maps the air lane's real roster onto the "
        "anatomy's OWN mm (x, z) plate: a nanoid's address.structure -> the "
        "anatomy structure of that name -> the CENTRE of its OWN mesh bounds "
        "(bounds_mm); a structure absent from the atlas is [ABSENT]-spoken "
        f"({n_unmapped} unmapped of {n_nanobots}; never an invented anchor); "
        + roster_clause + "; " + reading_clause + "; " + count_clause +
        "the verdict is the roster row's OWN state (WORKING lit, the others "
        "dim — the renderWatchDots discipline); the positions are a DECLARED "
        "mapping, the verdicts + readings are the lanes' OWN data, the overlay "
        "is [MEASURED] (the device is hardware — never 'simulated'); "
        f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never "
        f"zero; the deep floor is φ⁻³ = {VOID_GUARD:.15g}"
    )


if __name__ == "__main__":   # pragma: no cover
    doc = build_overlay()
    if doc.get("refused"):
        print(f"nanobot overlay REFUSED: {doc['refusal_code']}")
    else:
        print(f"nanobot overlay: {doc['n_nanobots']} nanobots · "
              f"{doc['mapping']['n_mapped']} mapped · "
              f"{doc['mapping']['n_unmapped']} unmapped · "
              f"verdicts {doc['verdicts']['counts']}")
        print(f"overlay_sha256 {doc['overlay_sha256'][:16]}…")
        print(write_payload(doc))
