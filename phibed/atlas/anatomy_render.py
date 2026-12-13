# -*- coding: utf-8 -*-
"""phibed/atlas/anatomy_render.py — the LAYERED ANATOMY RENDER (the plan's P3a).

The plan (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §3): the BodyParts3D meshes
replace/augment the atlas paint in the UI's display; the render is a **proper
human**, layered — skin/soft tissue, muscle, bone, organs — not jumbled.  The
layering IS the plugin outputs' draw order (the shared state format's ``layer``
field, ``plugins/shared_state.py``).

THE RENDER (deterministic; no wall-clock, no randomness, no network):

  * the geometry is BodyParts3D's OWN — every ``FJxxxx.obj`` entry is read from
    the archive ZIPs in place (never extracted), the address book's own rule
    (the IS-A archive wins);
  * the projection is ORTHOGRAPHIC ANTERIOR: the screen plane is ``(x, z)``
    (lateral, superior) and ``y`` is the depth axis (the body is 1,730 mm tall
    in z, 667 mm wide in x, 292 mm deep in y — the probe's global bounds);
  * the DRAW ORDER is the shared state's ``LAYERS`` = skin -> muscle -> bone ->
    organ.  The skin (the body's outer shell) is painted FIRST as the silhouette
    base; the deeper layers read ON TOP of it, so the plate reads as a layered
    body (the outside-in stack), never a jumble;
  * the SKIN structure (a mesh with >= ``CONTOUR_MIN_VERTICES`` vertices — the
    body shell) is rasterised + marching-squares contoured, so its outline is
    the body's true CONCAVE silhouette (the neck, the arm/torso hollows, the leg
    split) — a convex hull would erase them;
  * every other mesh is drawn as its PROJECTED CONVEX HULL (a deterministic
    polygon; the hull of a bone is the bone, the hull of a muscle is the muscle
    belly).  1,705 DISTINCT curated meshes -> ~1,700 polygons, one cacheable
    payload.  The payload's ``n_meshes`` is the DISTINCT count (1,705); the
    ``n_mesh_draws`` is the draw count (2,033 — 277 meshes are drawn by more
    than one structure: 88 by a parent concept and its child, the rest by
    neighbouring structures such as the heart and the lungs sharing the artery
    meshes).  ``coverage`` speaks the archive's 2,234 meshes, the 1,705
    drawn distinct and the 529 undrawn (no declared row/layer).

THE PAYLOAD (``phibed/anatomy-render-v1``) carries, per structure: the concept
id, the English name, the layer, the tissue class, the rung, the mesh ids, the
PROJECTED bounds (read from the OBJ header — the anatomy check's reference) and
the polygons.  The UI draws the polygons in payload order on its canvas and
hit-tests them for the structure-under-the-pointer naming.

THE HONESTY: the geometry is ``[VALIDATED]`` (read from the archive bytes); the
layer is ``[DECLARED]`` (the shared state's declared map); the render is
``[DECLARED]`` (a deterministic projection, never a measured reading).  The
floor is the φ-ground φ⁻¹ = 0.6180339887498949 (Law 171), never zero; the deep
floor is φ⁻³ = 0.23606797749979 (``VOID_GUARD``).  A structure with no declared
layer is SKIPPED (the shared state refuses it; the render never guesses a
bucket).  The whole-body row (``*``) is the union of all meshes — it is the
field's ground, not a drawn structure (drawing it would double-draw every
mesh).  A PARENT concept is likewise the union of its children: its hull is
SUPPRESSED when every mesh it would draw is already drawn by its own descendant
rows (the never-double-draw rule extended from ``*`` to the parent concepts).
No parent qualifies on this archive — each carries meshes of its own — so the
residual overlap (``bone organ`` re-draws 31 of its 203 meshes as the
femur/humerus/tibia/mandible/rib hulls; ``artery`` 56 of 562 as the coronary
artery; ``muscle organ`` 1 of 323 as the diaphragm) is SPOKEN in the payload's
``parent_hulls`` block + ``declaration()``, never silent.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import ConvexHull

from phibed import C_CRIT, C_TARGET, F_BASE, PHI, PHI_INV, VOID_GUARD
from phibed.atlas.address_book import load_address_book

#: The render's schema tag (the payload's format).
SCHEMA = "phibed/anatomy-render-v1"

#: The projection's declaration (the screen plane + the depth axis).
PROJECTION = "orthographic-anterior"
PLANE_AXES = ("x", "z")
DEPTH_AXIS = "y"
UNITS = "mm"

#: The raster's resolution (mm) for the skin's silhouette contour.
RESOLUTION_MM = 1.0
#: The Douglas-Peucker tolerance (mm) for the contour's simplification.
SIMPLIFY_TOL_MM = 1.5
#: A mesh with at least this many vertices is drawn as a true contour (the
#: body shell); below it, a convex hull is the honest deterministic shape.
CONTOUR_MIN_VERTICES = 10000
#: The contour treatment is for the OUTERMOST layer's shell (the skin) — the
#: only mesh that must read as the body's concave silhouette.  Every deeper
#: mesh is a convex hull (a bone is a bone, a muscle is a muscle belly).
CONTOUR_LAYER = "skin"

#: The results dir (the cacheable render artefact).
RESULTS_DIR = Path(__file__).resolve().parent / "results"
DEFAULT_ARTIFACT = RESULTS_DIR / "anatomy_render.json"

#: The refusal codes (the sealed refusal receipts).
R2_ANATOMY_NO_ATLAS_REFUSED = "R2_ANATOMY_NO_ATLAS_REFUSED"
R2_ANATOMY_UNKNOWN_STRUCTURE_REFUSED = "R2_ANATOMY_UNKNOWN_STRUCTURE_REFUSED"
R2_ANATOMY_NO_LAYER_REFUSED = "R2_ANATOMY_NO_LAYER_REFUSED"
R2_ANATOMY_NO_MESH_REFUSED = "R2_ANATOMY_NO_MESH_REFUSED"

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
# The layer maps (the shared state's DECLARED draw order — read, never copied)
# ---------------------------------------------------------------------------
def _layer_maps() -> tuple:
    """The shared state's ``LAYERS`` + the two declared layer maps.

    The draw order is the plugin outputs' ``layer`` field
    (``plugins/shared_state.py``); the render READS it there rather than
    re-declaring a second table (the plan's §2 rule: one anatomy, the plugins
    are mappings, not a second anatomy).  The import is lazy so
    ``phibed.atlas`` stays import-safe and the coupling is confined to render
    time.
    """
    from plugins.shared_state import (
        LAYERS,
        LAYER_BY_CONCEPT,
        LAYER_BY_TISSUE_CLASS,
    )
    return LAYERS, LAYER_BY_CONCEPT, LAYER_BY_TISSUE_CLASS


# ---------------------------------------------------------------------------
# The OBJ reader (the archive is read in place, never extracted)
# ---------------------------------------------------------------------------
def _parse_obj(raw: str) -> tuple[np.ndarray, np.ndarray]:
    """Parse one OBJ's vertices (mm) + triangle faces (0-based indices).

    The archive's faces are ``v//vn`` triangles; only the vertex index is read
    (the normals are the archive's own).  The parse is a fast bulk
    ``np.fromstring`` (the naive per-line Python parse was ~30 s for the 5 M
    curated faces; this is ~1 s).  A polygon (a 4+ token face) is triangulated
    deterministically from its first vertex.
    """
    vlines: list = []
    flines: list = []
    for line in raw.splitlines():
        if line.startswith("v "):
            vlines.append(line[2:])
        elif line.startswith("f "):
            flines.append(line[2:])
    verts = np.fromstring(" ".join(vlines), sep=" ",
                          dtype=np.float64).reshape(-1, 3)
    faces_arr = np.zeros((0, 3), dtype=np.int64)
    if flines:
        # ``a//b c//d e//f`` -> ``a b c d e f`` -> every other token is the
        # vertex index.  The archive's faces are triangles (the fast path); a
        # polygon is fan-triangulated from its first vertex (the rare path).
        flat = np.fromstring(" ".join(flines).replace("//", " "),
                             sep=" ", dtype=np.int64)
        vidx = (flat.reshape(-1, 2)[:, 0].astype(np.int64) - 1)
        if len(flat) == 2 * 3 * len(flines):
            faces_arr = vidx.reshape(-1, 3)
        else:
            per = np.array([len(f.split()) for f in flines], dtype=np.int64)
            faces: list = []
            off = 0
            for n in per:
                idx = vidx[off:off + int(n)]
                off += int(n)
                for k in range(1, int(n) - 1):
                    faces.append([int(idx[0]), int(idx[k]),
                                  int(idx[k + 1])])
            faces_arr = (np.asarray(faces, dtype=np.int64).reshape(-1, 3)
                         if faces else np.zeros((0, 3), dtype=np.int64))
    return verts, faces_arr


def _read_meshes(book, file_ids) -> dict:
    """Read the meshes' vertices + faces, grouped by source ZIP (one open each).

    An absent mesh id is SKIPPED (absent is spoken by the address book's header
    parse, never invented here).
    """
    by_zip: dict[str, list] = {}
    for fid in sorted(set(file_ids)):
        m = book.mesh_header(fid)
        if m is None:
            continue
        zname, _, entry = m.source.partition(":")
        by_zip.setdefault(zname, []).append((fid, entry))
    out: dict = {}
    for zname, items in by_zip.items():
        with zipfile.ZipFile(book.archive_dir / zname) as zf:
            for fid, entry in items:
                raw = zf.read(entry).decode("utf-8", "replace")
                out[fid] = _parse_obj(raw)
    return out


# ---------------------------------------------------------------------------
# The 2-D geometry
# ---------------------------------------------------------------------------
def _convex_hull(points: np.ndarray) -> list | None:
    """The 2-D convex hull of ``points`` (N, 2) as a ring of [x, z].

    Deterministic (Qhull's vertex order is stable for a fixed input).  Returns
    ``None`` for a degenerate cloud (fewer than 3 distinct points / collinear) —
    absent is spoken, never a fabricated square.
    """
    pts = np.unique(np.round(points, 6), axis=0)
    if len(pts) < 3:
        return None
    try:
        hull = ConvexHull(pts)
    except Exception:
        return _monotone_chain(pts)
    return [[float(pts[k, 0]), float(pts[k, 1])] for k in hull.vertices]


def _monotone_chain(pts: np.ndarray) -> list | None:
    """Andrew's monotone chain (the deterministic Qhull fallback)."""
    p = sorted(map(tuple, pts))
    if len(p) < 3:
        return None

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list = []
    for q in p:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    upper: list = []
    for q in reversed(p):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    ring = lower[:-1] + upper[:-1]
    if len(ring) < 3:
        return None
    return [[float(x), float(z)] for x, z in ring]


def _rasterize(tris: np.ndarray, grid: dict) -> np.ndarray:
    """Rasterise projected triangles (M, 3, 2) into the grid's boolean mask.

    A cell is INSIDE when its centre lies in a projected triangle (the scanline
    barycentric test, vectorised over the triangles).  Deterministic.
    """
    res = float(grid["res"])
    nx, nz = int(grid["nx"]), int(grid["nz"])
    x0, z0 = float(grid["x0"]), float(grid["z0"])
    mask = np.zeros((nz, nx), dtype=bool)
    if tris.size == 0:
        return mask
    zmin = tris[:, :, 1].min(axis=1)
    zmax = tris[:, :, 1].max(axis=1)
    j0 = np.maximum(0, np.ceil((zmin - z0) / res).astype(np.int64))
    j1 = np.minimum(nz - 1, np.floor((zmax - z0) / res).astype(np.int64))
    nrows = np.maximum(0, j1 - j0 + 1)
    m = len(tris)
    total = int(nrows.sum())
    if total == 0:
        return mask
    tri = np.repeat(np.arange(m), nrows)
    starts = np.repeat(np.cumsum(nrows) - nrows, nrows)
    j = np.arange(total) - starts + np.repeat(j0, nrows)
    zc = z0 + (j + 0.5) * res
    xs = tris[tri]
    x0t, z0t = xs[:, 0, 0], xs[:, 0, 1]
    x1t, z1t = xs[:, 1, 0], xs[:, 1, 1]
    x2t, z2t = xs[:, 2, 0], xs[:, 2, 1]

    def _cross(xa, za, xb, zb):
        den = zb - za
        ok = (den != 0) & ((za - zc) * (zb - zc) <= 0)
        t = np.where(ok, (zc - za) / np.where(den != 0, den, 1.0), 0.0)
        return xa + t * (xb - xa), ok

    c01, ok01 = _cross(x0t, z0t, x1t, z1t)
    c12, ok12 = _cross(x1t, z1t, x2t, z2t)
    c20, ok20 = _cross(x2t, z2t, x0t, z0t)
    X = np.stack([c01, c12, c20], axis=1)
    OK = np.stack([ok01, ok12, ok20], axis=1)
    big = 1e18
    xmin = np.where(OK, X, big).min(axis=1)
    xmax = np.where(OK, X, -big).max(axis=1)
    good = xmin <= xmax
    c0 = np.maximum(0, np.floor((xmin - x0) / res).astype(np.int64))
    c1 = np.minimum(nx - 1, np.floor((xmax - x0) / res).astype(np.int64))
    ncols = np.maximum(0, np.where(good, c1 - c0 + 1, 0))
    tot2 = int(ncols.sum())
    if tot2 == 0:
        return mask
    starts2 = np.repeat(np.cumsum(ncols) - ncols, ncols)
    cc = np.arange(tot2) - starts2 + np.repeat(c0, ncols)
    j2 = np.repeat(j, ncols)
    mask[j2, cc] = True
    return mask


def _marching_squares(mask: np.ndarray) -> list:
    """The mask's boundary as unit segments on the pixel-edge midpoints.

    The 16-case table; the two ambiguous cases (5, 10) are resolved by the
    standard "separate the diagonals" choice.  Deterministic.
    """
    nz, nx = mask.shape
    table = {
        1: [("W", "N")], 2: [("N", "E")], 3: [("W", "E")], 4: [("E", "S")],
        5: [("W", "N"), ("E", "S")], 6: [("N", "S")], 7: [("W", "S")],
        8: [("S", "W")], 9: [("N", "S")], 10: [("N", "E"), ("S", "W")],
        11: [("E", "S")], 12: [("E", "W")], 13: [("N", "E")],
        14: [("N", "W")],
    }
    segs: list = []
    for j in range(nz - 1):
        for i in range(nx - 1):
            case = ((1 if mask[j, i] else 0) | (2 if mask[j, i + 1] else 0)
                    | (4 if mask[j + 1, i + 1] else 0)
                    | (8 if mask[j + 1, i] else 0))
            if case in (0, 15):
                continue
            pt = {"N": (i + 0.5, j), "E": (i + 1, j + 0.5),
                  "S": (i + 0.5, j + 1), "W": (i, j + 0.5)}
            for a, b in table[case]:
                segs.append((pt[a], pt[b]))
    return segs


def _chain_segments(segs: list) -> list:
    """Chain boundary segments into closed loops (deterministic walk)."""
    from collections import defaultdict
    adj: dict = defaultdict(list)
    for idx, (p, q) in enumerate(segs):
        adj[p].append((q, idx))
        adj[q].append((p, idx))
    used = [False] * len(segs)
    loops: list = []
    for s in range(len(segs)):
        if used[s]:
            continue
        p, q = segs[s]
        used[s] = True
        loop = [p, q]
        cur = q
        while cur != loop[0]:
            nxt = None
            for (w, e) in adj[cur]:
                if not used[e]:
                    nxt = (w, e)
                    break
            if nxt is None:
                break
            w, e = nxt
            used[e] = True
            loop.append(w)
            cur = w
        loops.append(loop)
    return loops


def _douglas_peucker(pts: list, tol: float) -> list:
    """Douglas-Peucker simplification of a closed ring (deterministic).

    The ring is rotated to start at its extreme (max x, then max z) point so the
    result never depends on the trace's start pixel.
    """
    if len(pts) < 4:
        return pts
    arr = np.asarray(pts, dtype=np.float64)
    k = int(np.argmax(arr[:, 0] * 1e7 + arr[:, 1]))
    arr = np.vstack([arr[k:], arr[:k]])
    keep = np.zeros(len(arr), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(arr) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        seg = arr[b] - arr[a]
        length = float(np.hypot(seg[0], seg[1]))
        if length == 0.0:
            continue
        d = np.abs(seg[0] * (arr[a:b + 1, 1] - arr[a, 1])
                   - seg[1] * (arr[a:b + 1, 0] - arr[a, 0])) / length
        m = int(np.argmax(d))
        if d[m] > tol:
            keep[a + m] = True
            stack.append((a, a + m))
            stack.append((a + m, b))
    return [[float(x), float(z)] for x, z in arr[keep]]


def _contour_polygons(verts: np.ndarray, faces: np.ndarray, grid: dict,
                      simplify_tol: float) -> list:
    """The mesh's projected silhouette as contour polygons (the body shell).

    Rasterise -> close the tangent gaps -> keep the largest component -> fill
    the holes -> marching squares -> simplify.  The contour is the body's true
    CONCAVE outline (a convex hull would erase the neck and the leg split).
    """
    if faces.size == 0:
        return []
    tris = verts[faces][:, :, [0, 2]]
    mask = _rasterize(tris, grid)
    if not mask.any():
        return []
    mask = ndimage.binary_closing(mask, structure=np.ones((3, 3), bool),
                                  iterations=2)
    lab, n = ndimage.label(mask)
    if n == 0:
        return []
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    mask = lab == int(sizes.argmax())
    mask = ndimage.binary_fill_holes(mask)
    loops = _chain_segments(_marching_squares(mask))
    res = float(grid["res"])
    polys: list = []
    for loop in loops:
        pts = [[float(grid["x0"] + i * res), float(grid["z0"] + j * res)]
               for (i, j) in loop]
        simp = _douglas_peucker(pts, simplify_tol)
        if len(simp) >= 3:
            polys.append(simp)
    polys.sort(key=lambda p: (-len(p), p[0][0], p[0][1]))
    return polys


# ---------------------------------------------------------------------------
# The projected bounds (the OBJ header's own — the anatomy check's reference)
# ---------------------------------------------------------------------------
def _projected_bounds(book, file_ids) -> list | None:
    """The structure's projected ``(x, z)`` bounds from the OBJ headers (mm)."""
    lo = [float("inf"), float("inf")]
    hi = [float("-inf"), float("-inf")]
    for fid in file_ids:
        m = book.mesh_header(fid)
        if m is None or m.bounds is None:
            continue
        (x0, _y0, z0), (x1, _y1, z1) = m.bounds
        lo[0] = min(lo[0], float(x0))
        lo[1] = min(lo[1], float(z0))
        hi[0] = max(hi[0], float(x1))
        hi[1] = max(hi[1], float(z1))
    if lo[0] > hi[0]:
        return None
    return [[lo[0], lo[1]], [hi[0], hi[1]]]


def _global_grid(book, items, resolution: float) -> dict:
    """The raster grid over the union of the curated meshes' header bounds."""
    bounds = None
    for row, _layer in items:
        b = _projected_bounds(book, row.file_ids)
        if b is None:
            continue
        if bounds is None:
            bounds = [[b[0][0], b[0][1]], [b[1][0], b[1][1]]]
        else:
            bounds[0][0] = min(bounds[0][0], b[0][0])
            bounds[0][1] = min(bounds[0][1], b[0][1])
            bounds[1][0] = max(bounds[1][0], b[1][0])
            bounds[1][1] = max(bounds[1][1], b[1][1])
    if bounds is None:
        return {"x0": 0.0, "z0": 0.0, "res": float(resolution), "nx": 1, "nz": 1}
    nx = int(np.ceil((bounds[1][0] - bounds[0][0]) / resolution)) + 2
    nz = int(np.ceil((bounds[1][1] - bounds[0][1]) / resolution)) + 2
    return {"x0": float(bounds[0][0]), "z0": float(bounds[0][1]),
            "res": float(resolution), "nx": nx, "nz": nz}


# ---------------------------------------------------------------------------
# The structure collect (the draw order = the shared state's LAYERS)
# ---------------------------------------------------------------------------
def _collect(book) -> tuple:
    """The curated structures with their layers, ordered by the draw order.

    The whole-body row (``*``) is the union of all meshes — the field's ground,
    not a drawn structure (drawing it would double-draw every mesh).  A
    structure with no declared layer is SKIPPED (the shared state refuses it;
    the render never guesses a bucket).
    """
    layers, by_concept, by_tissue = _layer_maps()
    items = []
    for row in book.rows:
        if row.concept_id == "*":
            continue
        layer = by_concept.get(row.concept_id) or by_tissue.get(row.tissue_class)
        if layer is None:
            continue
        items.append((row, layer))
    items.sort(key=lambda t: (layers.index(t[1]), t[0].concept_id))
    return layers, items


def _descendant_ids(book, concept_id: str) -> set:
    """The transitive PART-OF descendants of a concept (the archive's children).

    The hierarchy is the address book's own inclusion relation
    (``book.children``); the walk is deterministic (a set, no ordering claim).
    """
    seen: set = set()
    stack = [str(concept_id)]
    while stack:
        cur = stack.pop()
        for child in book.children(cur):
            if child not in seen:
                seen.add(child)
                stack.append(child)
    return seen


def _parent_analysis(book, items: list) -> tuple:
    """The parent-hull analysis: the suppressed parents + the spoken overlap.

    A parent concept (a curated row that is an ancestor of another curated row)
    is the union of its children, so its convex hull re-draws the children's
    meshes as one large blob.  When EVERY mesh the parent would draw is already
    drawn by its own descendant rows, the parent hull is redundant and is
    SUPPRESSED (the never-double-draw rule extended from ``*``).  A parent that
    keeps meshes of its own is drawn, and the meshes it shares with its
    descendant rows are returned in ``overlap`` — the double-draw is spoken,
    never silent.
    """
    by_id = {row.concept_id: (row, set(row.file_ids)) for row, _ in items}
    suppressed: list = []
    overlap: list = []
    for cid in sorted(by_id):
        row, fids = by_id[cid]
        if not fids:
            continue
        covered: set = set()
        children: list = []
        for desc in _descendant_ids(book, cid):
            drow, dfids = by_id.get(desc, (None, set()))
            if drow is None:
                continue
            shared = fids & dfids
            if shared:
                covered |= shared
                children.append(drow.name)
        if fids <= covered:
            suppressed.append(cid)
        elif covered:
            overlap.append({"concept_id": cid, "name": row.name,
                            "n_meshes": len(fids),
                            "n_also_drawn_by_children": len(covered),
                            "children": sorted(children)})
    return sorted(suppressed), overlap


def _structure_payload(book, row, layer: str, meshes: dict, grid: dict,
                       simplify_tol: float) -> dict:
    """One structure's payload: the polygons + the header's projected bounds."""
    polys: list = []
    n_meshes = 0
    for fid in row.file_ids:
        m = meshes.get(fid)
        if m is None:
            continue
        verts, faces = m
        if verts.size == 0:
            continue
        n_meshes += 1
        if (layer == CONTOUR_LAYER and len(verts) >= CONTOUR_MIN_VERTICES
                and faces.size):
            polys.extend(_contour_polygons(verts, faces, grid, simplify_tol))
        else:
            hull = _convex_hull(verts[:, [0, 2]])
            if hull is not None:
                polys.append(hull)
    # the coordinates are rounded to 1 µm (the render is a 2-D plate; the
    # exact geometry lives in the archive + the OBJ headers' bounds)
    polys = [[[round(float(x), 3), round(float(z), 3)] for x, z in poly]
             for poly in polys]
    return {
        "concept_id": row.concept_id,
        "name": row.name,
        "layer": layer,
        "tissue_class": row.tissue_class,
        "rung": int(row.primary_rung),
        "file_ids": list(row.file_ids),
        "n_meshes": n_meshes,
        "n_polygons": len(polys),
        "bounds_mm": _projected_bounds(book, row.file_ids),
        "polygons": polys,
    }


def _mesh_stats(book, structures: list, meshes: dict) -> dict:
    """The honest mesh accounting: distinct reads, draws, shares + coverage.

    ``n_meshes`` is the DISTINCT mesh count (the meshes actually read from the
    archive); ``n_mesh_draws`` counts a mesh once per structure that draws it
    (a mesh shared by a parent and its child is drawn twice).  ``coverage``
    speaks the archive's full mesh set against the drawn set — the undrawn
    meshes are named, never silent.  The per-layer summary carries BOTH counts
    (the distinct count sums to the top-level one: no mesh spans two layers).
    """
    drawn = set(meshes)
    counts: dict = {}
    layer_stats: dict = {}
    for s in structures:
        layer = s["layer"]
        d = layer_stats.setdefault(layer, {"n_meshes": set(), "n_mesh_draws": 0})
        d["n_mesh_draws"] += int(s["n_meshes"])
        for fid in s["file_ids"]:
            if fid in drawn:
                counts[fid] = counts.get(fid, 0) + 1
                d["n_meshes"].add(fid)
    archive = set(getattr(book, "mesh_index", {}) or {})
    undrawn = archive - drawn
    return {
        "n_meshes": len(drawn),
        "n_mesh_draws": sum(counts.values()),
        "n_shared_meshes": sum(1 for n in counts.values() if n > 1),
        "coverage": {
            "n_archive_meshes": len(archive),
            "n_drawn_distinct": len(drawn),
            "n_undrawn": len(undrawn),
            "undrawn_reason": "no declared row/layer",
        },
        "layers": {layer: {"n_meshes": len(d["n_meshes"]),
                           "n_mesh_draws": d["n_mesh_draws"]}
                   for layer, d in layer_stats.items()},
    }


# ---------------------------------------------------------------------------
# The render
# ---------------------------------------------------------------------------
def render(atlas=None, archive_dir=None, resolution_mm: float = RESOLUTION_MM,
           simplify_tol_mm: float = SIMPLIFY_TOL_MM) -> dict:
    """Render the layered anatomy -> the ``phibed/anatomy-render-v1`` payload.

    Deterministic: the same archive + parameters give the same payload (the
    ``render_sha256`` re-derives).  ``atlas`` is the address book (loaded +
    cached when absent).
    """
    book = atlas if atlas is not None else load_address_book(archive_dir)
    if not getattr(book, "ok", False):
        return _refusal(R2_ANATOMY_NO_ATLAS_REFUSED,
                        "the address book is NOT ok (the archive is absent or a "
                        f"curated row does not match the archive: "
                        f"{book.problems[:3]}) — the render is REFUSED (never an "
                        f"invented anatomy, Law 171)")
    layers, items = _collect(book)
    suppressed, overlap = _parent_analysis(book, items)
    if suppressed:
        items = [(row, layer) for row, layer in items
                 if row.concept_id not in suppressed]
    grid = _global_grid(book, items, resolution_mm)
    all_ids = sorted({fid for row, _ in items for fid in row.file_ids})
    meshes = _read_meshes(book, all_ids)
    structures = [_structure_payload(book, row, layer, meshes, grid,
                                     simplify_tol_mm) for row, layer in items]
    structures = [s for s in structures if s["n_polygons"] > 0]
    stats = _mesh_stats(book, structures, meshes)
    parent_hulls = {"rule": ("suppress a parent hull whose meshes are all "
                             "covered by its children's draws"),
                    "n_suppressed": len(suppressed), "suppressed": suppressed,
                    "overlap": overlap}
    doc = _document(structures, layers, grid, resolution_mm, simplify_tol_mm,
                    stats, parent_hulls)
    return doc


def _document(structures: list, layers: tuple, grid: dict,
              resolution_mm: float, simplify_tol_mm: float, stats: dict,
              parent_hulls: dict) -> dict:
    """Assemble the payload (the hash is bound last).

    ``stats`` is the mesh accounting (``_mesh_stats``); ``parent_hulls`` is the
    suppression + overlap analysis (``_parent_analysis``).
    """
    doc = {
        "schema": SCHEMA,
        "projection": {"kind": "orthographic", "view": "anterior",
                       "plane": list(PLANE_AXES), "depth_axis": DEPTH_AXIS,
                       "units": UNITS},
        "bounds_mm": [[grid["x0"], grid["z0"]],
                      [grid["x0"] + (grid["nx"] - 2) * grid["res"],
                       grid["z0"] + (grid["nz"] - 2) * grid["res"]]],
        "draw_order": list(layers),
        "layers": [{"layer": layer,
                    "n_structures": sum(1 for s in structures
                                        if s["layer"] == layer),
                    "n_polygons": sum(s["n_polygons"] for s in structures
                                      if s["layer"] == layer),
                    "n_meshes": stats["layers"].get(
                        layer, {"n_meshes": 0, "n_mesh_draws": 0})["n_meshes"],
                    "n_mesh_draws": stats["layers"].get(
                        layer, {"n_meshes": 0, "n_mesh_draws": 0})["n_mesh_draws"]}
                   for layer in layers],
        "structures": structures,
        "n_structures": len(structures),
        "n_polygons": sum(s["n_polygons"] for s in structures),
        "n_meshes": stats["n_meshes"],
        "n_mesh_draws": stats["n_mesh_draws"],
        "n_shared_meshes": stats["n_shared_meshes"],
        "coverage": stats["coverage"],
        "parent_hulls": parent_hulls,
        "resolution_mm": float(resolution_mm),
        "simplify_tol_mm": float(simplify_tol_mm),
        "constants": {"C_CRIT": float(C_CRIT), "C_TARGET": float(C_TARGET),
                      "PHI": float(PHI), "PHI_INV": float(PHI_INV),
                      "VOID_GUARD": float(VOID_GUARD), "F_BASE": float(F_BASE)},
        "ok": True,
        "refused": False,
        "floor": PHI_INV,
        "deep_floor": VOID_GUARD,
        "verdict": "[DECLARED]",
        "law": ("the geometry is BodyParts3D's OWN [VALIDATED] (read from the "
                "archive ZIPs); the layer is the shared state's DECLARED draw "
                "order (plugins/shared_state.py LAYERS = skin -> muscle -> bone "
                "-> organ); the render is a deterministic orthographic-anterior "
                "projection [DECLARED] (never a measured reading); "
                "Law 171 (the never-zero φ⁻¹ floor)"),
        "declaration": declaration(parent_hulls),
    }
    doc["render_sha256"] = payload_sha256(doc)
    return doc


def render_structure(concept_id: str, atlas=None, archive_dir=None,
                     resolution_mm: float = RESOLUTION_MM,
                     simplify_tol_mm: float = SIMPLIFY_TOL_MM) -> dict:
    """Render ONE structure (the fast path for the anatomy check's reference).

    Returns the structure's payload (its polygons + its header's projected
    bounds), or a sealed refusal when the concept is not a curated row.
    """
    book = atlas if atlas is not None else load_address_book(archive_dir)
    if not getattr(book, "ok", False):
        return _refusal(R2_ANATOMY_NO_ATLAS_REFUSED,
                        "the address book is NOT ok — the render is REFUSED "
                        "(never an invented anatomy, Law 171)")
    row = next((r for r in book.rows if r.concept_id == str(concept_id)), None)
    if row is None:
        return _refusal(R2_ANATOMY_UNKNOWN_STRUCTURE_REFUSED,
                        f"the concept {concept_id!r} is not a curated anatomy "
                        f"row — the render is REFUSED (never an invented "
                        f"structure, Law 171)")
    layers, by_concept, by_tissue = _layer_maps()
    layer = by_concept.get(row.concept_id) or by_tissue.get(row.tissue_class)
    if layer is None:
        return _refusal(R2_ANATOMY_NO_LAYER_REFUSED,
                        f"the structure {row.concept_id} ({row.name!r}) carries "
                        f"NO declared render layer — the render is REFUSED "
                        f"(never a guessed bucket, Law 171)")
    grid = _global_grid(book, [(row, layer)], resolution_mm)
    meshes = _read_meshes(book, list(row.file_ids))
    if not meshes:
        return _refusal(R2_ANATOMY_NO_MESH_REFUSED,
                        f"the structure {row.concept_id} ({row.name!r}) has NO "
                        f"readable mesh — the render is REFUSED (never an "
                        f"invented geometry, Law 171)")
    s = _structure_payload(book, row, layer, meshes, grid, simplify_tol_mm)
    return {"ok": True, "refused": False, "schema": SCHEMA,
            "projection": {"kind": "orthographic", "view": "anterior",
                           "plane": list(PLANE_AXES), "units": UNITS},
            "draw_order": list(layers), "structure": s,
            "n_polygons": s["n_polygons"], "floor": PHI_INV,
            "verdict": "[DECLARED]"}


# ---------------------------------------------------------------------------
# The hit test (the structure-under-the-pointer naming)
# ---------------------------------------------------------------------------
def _point_in_poly(x: float, z: float, poly: list) -> bool:
    """The even-odd ray-casting point-in-polygon test (deterministic)."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if ((zi > z) != (zj > z)) and \
                (x < (xj - xi) * (z - zi) / (zj - zi) + xi):
            inside = not inside
        j = i
    return inside


def structure_at(payload: dict, x: float, z: float) -> dict | None:
    """The structure under the point ``(x, z)`` (mm), or ``None``.

    The candidates are the structures whose OWN geometry (a polygon) contains
    the point; the winner is the most SPECIFIC one — the smallest projected
    bounding box (a small organ inside a large parent reads as the organ, not
    the parent; the femur inside the whole-skeleton bounding box reads as the
    femur).  The payload's draw order is the tie-break (the later, deeper layer
    wins).  Deterministic.
    """
    x = float(x)
    z = float(z)
    best_key = None
    best = None
    for order, s in enumerate((payload or {}).get("structures", [])):
        polys = s.get("polygons", [])
        if not polys:
            continue
        if not any(_point_in_poly(x, z, poly) for poly in polys):
            continue
        b = s.get("bounds_mm")
        if not b:
            continue
        area = abs((float(b[1][0]) - float(b[0][0]))
                   * (float(b[1][1]) - float(b[0][1])))
        key = (round(area, 6), -order)
        if best_key is None or key < best_key:
            best_key = key
            best = {"concept_id": s["concept_id"], "name": s["name"],
                    "layer": s["layer"], "bounds_area_mm2": area}
    return best


# ---------------------------------------------------------------------------
# The hash + the artefact
# ---------------------------------------------------------------------------
def payload_sha256(payload: dict) -> str:
    """The sha256 of the payload's canonical JSON (the ``render_sha256``).

    The hash preimage EXCLUDES the ``render_sha256`` field itself (the seal
    cannot hash itself).
    """
    body = {k: v for k, v in (payload or {}).items() if k != "render_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False,
                                     default=str).encode("utf-8")).hexdigest()


def write_payload(payload: dict, path: Path | None = None) -> dict:
    """Write the render payload (JSON; a file, never an append)."""
    p = Path(path) if path is not None else DEFAULT_ARTIFACT
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, ensure_ascii=True, default=str),
                 encoding="utf-8")
    return {"ok": True, "path": str(p), "sha256": payload.get("render_sha256")}


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def declaration(parent_hulls: dict | None = None) -> str:
    """The honesty: the geometry + the layer + the projection + the grade.

    ``parent_hulls`` (the render's suppression + overlap analysis) is woven in
    so the parent-hull rule and the residual overlap are spoken, never silent.
    """
    parent_clause = ""
    if parent_hulls:
        parts = [
            f"{o['name']} re-draws {o['n_also_drawn_by_children']} of its "
            f"{o['n_meshes']} meshes as its descendant row(s) "
            f"{', '.join(o['children'])}"
            for o in parent_hulls.get("overlap", [])
        ]
        parent_clause = (
            "the parent-hull rule: a parent concept is suppressed when every "
            "mesh it draws is already drawn by its own descendant rows "
            f"({parent_hulls.get('n_suppressed', 0)} suppressed on this "
            "archive); the residual overlap is spoken — "
            + ("; ".join(parts) if parts else "none") + "; "
        )
    return (
        "the ANATOMY RENDER is a deterministic, cacheable projection of "
        "BodyParts3D's OWN meshes (the archive ZIPs, read in place) onto the "
        "orthographic-anterior plane (x, z; y is the depth axis); "
        "the draw order is the shared state's DECLARED layer order "
        "(plugins/shared_state.py LAYERS = skin -> muscle -> bone -> organ): "
        "the skin (the body shell) is painted first as the silhouette base and "
        "the deeper layers read on top, so the plate reads as a layered body, "
        "never a jumble; "
        "the skin's outline is its true concave silhouette (rasterised + "
        "marching-squares contoured) and every other mesh is drawn as its "
        "projected convex hull; "
        "the projected bounds are the OBJ headers' OWN (the anatomy check's "
        "reference); "
        "the geometry is [VALIDATED] (read from the archive bytes), the layer "
        "is [DECLARED] (the shared state's map), the render is [DECLARED] (a "
        "projection, never a measured reading); " + parent_clause +
        f"the floor is the φ-ground φ⁻¹ = {PHI_INV:.15g} (Law 171), never "
        f"zero; the deep floor is φ⁻³ = {VOID_GUARD:.15g}"
    )


if __name__ == "__main__":   # pragma: no cover
    import time
    t = time.time()
    doc = render()
    cov = doc["coverage"]
    print(f"anatomy render: {doc['n_structures']} structures · "
          f"{doc['n_polygons']} polygons · {doc['n_meshes']} distinct meshes "
          f"({doc['n_mesh_draws']} draws) · "
          f"{len(doc['draw_order'])} layers · {time.time() - t:.1f}s")
    print(f"coverage: {cov['n_archive_meshes']} archive meshes · "
          f"{cov['n_drawn_distinct']} drawn distinct · {cov['n_undrawn']} "
          f"undrawn ({cov['undrawn_reason']}) · "
          f"{doc['parent_hulls']['n_suppressed']} parent hulls suppressed")
    print(f"render_sha256 {doc['render_sha256'][:16]}…")
    print(write_payload(doc))
