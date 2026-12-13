# plugins/anatomy.py
# -*- coding: utf-8 -*-
"""The ANATOMY GEOMETRY operations — the one BodyParts3D mesh, three real uses.

The plan's §2 rule: the anatomy is BodyParts3D; each plugin is a *mapping + a
writer*.  This module is the shared geometry lane those writers consume — it
reads the structure's OWN mesh (the ``FJxxxx.obj`` entries inside the archive
ZIPs, never extracted) and performs the three real operations the four faces
need:

  * :func:`read_structure_mesh` — the OBJ shell (vertices mm + triangle faces);
  * :func:`tessellate_solid` — the shell -> a conforming tetrahedral solid
    (the FEBio writer's shell-to-solid step);
  * :func:`rasterize_boundary` — the shell -> the PhysiCell voxel boundary.

The mesher probe (the plan's §2.1): the estate has **no Gmsh and no TetGen**
installed (``gmsh`` / ``tetgen`` are ABSENT on this machine; the FEBio source
pins its own TetGen build under ``infrastructure/common/*/tetgen.*``, which is
a Windows/MSVC build this environment cannot run — no ``cl``).  The tessellation
below is therefore a DOCUMENTED PURE-PYTHON (numpy/scipy) construction, exactly
the plan's fallback: a Delaunay tetrahedralization of the shell's vertices with
the exterior tetrahedra removed by a real point-in-mesh (ray-casting) test.  It
is conforming (a subset of a Delaunay triangulation) and its volume is checked
against the shell's own divergence-theorem volume (a real geometric invariant,
not a typed constant).

Deterministic: no wall-clock, no randomness, no network.
"""
from __future__ import annotations

import zipfile
from collections import OrderedDict
from dataclasses import dataclass

import numpy as np

from phibed import PHI

#: The archive ZIP entry's OBJ face tokens are ``v//vn`` (vertex + normal index);
#: only the vertex index is read (the normals are the archive's own).


@dataclass(frozen=True)
class Shell:
    """One structure's triangle shell (the BodyParts3D mesh, read as-is)."""

    vertices: np.ndarray   # (N, 3) float64, millimetres
    faces: np.ndarray      # (M, 3) int64, 0-based vertex indices

    @property
    def bounds(self) -> tuple[tuple[float, ...], tuple[float, ...]] | None:
        """The axis-aligned bounds (lo, hi) in mm (or None for an empty shell)."""
        if self.vertices.size == 0:
            return None
        return (tuple(float(x) for x in self.vertices.min(axis=0)),
                tuple(float(x) for x in self.vertices.max(axis=0)))


def read_obj_entry(archive_dir, source: str) -> tuple[np.ndarray, np.ndarray]:
    """Read ONE mesh from the archive (the ``zip:entry`` source string).

    The archive is read in place (never extracted).  An unreadable entry raises
    ``ValueError`` (absent is spoken by the caller, never invented here).
    """
    zname, _, entry = str(source).partition(":")
    if not zname or not entry:
        raise ValueError(f"the mesh source {source!r} is not a 'zip:entry' path")
    path = archive_dir / zname
    with zipfile.ZipFile(path) as zf:
        raw = zf.read(entry).decode("utf-8", "replace")
    verts: list[list[float]] = []
    faces: list[list[int]] = []
    for line in raw.splitlines():
        if line.startswith("v "):
            p = line.split()
            verts.append([float(p[1]), float(p[2]), float(p[3])])
        elif line.startswith("f "):
            idx = []
            for tok in line.split()[1:]:
                idx.append(int(tok.split("//")[0].split("/")[0]) - 1)
            if len(idx) >= 3:
                # a polygon fan (the archive's faces are triangles; a polygon is
                # triangulated deterministically from its first vertex)
                for k in range(1, len(idx) - 1):
                    faces.append([idx[0], idx[k], idx[k + 1]])
    return np.asarray(verts, dtype=np.float64), np.asarray(faces, dtype=np.int64)


def read_structure_mesh(book, file_ids) -> Shell:
    """The structure's mesh: the union of its ``FJ`` meshes (the IS-A archive
    wins, the address book's own rule).  An absent mesh id is SKIPPED (absent is
    spoken by the address book's header parse, never invented here)."""
    verts: list[np.ndarray] = []
    faces: list[np.ndarray] = []
    offset = 0
    for fid in file_ids:
        mesh = book.mesh_header(fid)
        if mesh is None:
            continue
        v, f = read_obj_entry(book.archive_dir, mesh.source)
        if v.size == 0:
            continue
        verts.append(v)
        faces.append(f + offset)
        offset += len(v)
    if not verts:
        return Shell(vertices=np.zeros((0, 3)),
                     faces=np.zeros((0, 3), dtype=np.int64))
    return Shell(vertices=np.vstack(verts), faces=np.vstack(faces))


def mesh_volume_cm3(vertices: np.ndarray, faces: np.ndarray) -> float:
    """The shell's closed-volume (the divergence theorem), in cm³.

    A real geometric invariant: the FEBio tessellation's volume is checked
    against this number (the shell's own), never against a typed constant.
    """
    if faces.size == 0:
        return 0.0
    a = vertices[faces[:, 0]]
    b = vertices[faces[:, 1]]
    c = vertices[faces[:, 2]]
    return float(abs(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6.0 / 1000.0)


#: The deterministic non-axis ray for :func:`point_in_mesh` (see its docstring).
_RAY_DIRECTION = np.array([1.0, 1.0 / PHI, 1.0 / PHI ** 2])
_RAY_DIRECTION = _RAY_DIRECTION / np.linalg.norm(_RAY_DIRECTION)


def point_in_mesh(vertices: np.ndarray, faces: np.ndarray,
                  points: np.ndarray) -> np.ndarray:
    """The point-in-mesh test (a ray's triangle-crossing parity).

    Vectorised over ``points`` (one pass per triangle).  A point is INSIDE when
    the ray crosses the closed shell an odd number of times.  Deterministic.

    The ray is the FIXED NON-AXIS direction ``(1, 1/φ, 1/φ²)`` (normalised), and
    the tie-break is the documented HALF-OPEN one ``u > 0``, ``v > 0``,
    ``u + v < 1``: a crossing exactly on a triangle's edge is claimed by neither
    adjacent triangle.  An axis-aligned ray down a box's face diagonals made the
    old inclusive test read the cube's own centre as OUTSIDE (a 33 % volume
    loss).  Exact edge/vertex hits are measure-zero for the rational
    BodyParts3D meshes, so in practice no genuine crossing is lost to the
    tie-break.  RESIDUAL RISK (DISCLOSED): a ray that passes exactly through a
    shared edge is counted 0 times (a parity flip), and a ray through a vertex
    can be miscounted; the query points are the tetrahedra's centroids (chosen
    strictly off the shell), so the exposure is confined to that measure-zero
    set.  A top-left edge-ownership rule was considered and rejected: it is not
    trivially correct for an arbitrary 3D ray, and a wrong rule would be worse
    than the disclosed residual risk.
    """
    n_pts = points.shape[0]
    inside = np.zeros(n_pts, dtype=bool)
    if faces.size == 0 or n_pts == 0:
        return inside
    d = _RAY_DIRECTION
    a = vertices[faces[:, 0]]
    b = vertices[faces[:, 1]]
    c = vertices[faces[:, 2]]
    e1 = b - a
    e2 = c - a
    for i in range(faces.shape[0]):
        h = np.cross(d, e2[i])
        aa = float(e1[i] @ h)
        # ``aa`` is a triple product on the mm²-scaled edges: the degeneracy
        # threshold must scale with the edge lengths, never an absolute 1e-14.
        if abs(aa) < 1e-14 * float(np.linalg.norm(e1[i])
                                   * np.linalg.norm(e2[i])):
            continue
        f = 1.0 / aa
        s = points - a[i]
        u = f * (s @ h)
        q = np.cross(s, e1[i])
        v = f * (q @ d)
        t = f * (q @ e2[i])
        hit = (u > 0.0) & (v > 0.0) & (u + v < 1.0) & (t > 1e-9)
        inside ^= hit
    return inside


#: The deterministic-result caches (pure functions; the keys are the mesh bytes
#: + the parameters).  They speed the repeated plugin runs; they never change an
#: output (the same inputs give the same outputs, cached or not).  Each is
#: BOUNDED by an estimated byte budget: the tongue's boundary array alone is
#: ~138 MB, so an unbounded cache would let a long session grow without limit.
#: A miss simply recomputes (the functions stay pure).


def _key_nbytes(key) -> int:
    """The key's own byte footprint (the mesh arrays it copies)."""
    total = 0
    for part in key:
        if isinstance(part, bytes):
            total += len(part)
        elif isinstance(part, tuple):
            total += _key_nbytes(part)
    return total


class _BoundedCache:
    """An LRU cache bounded by an estimated byte budget."""

    def __init__(self, max_bytes: int) -> None:
        self._max_bytes = int(max_bytes)
        self._entries: "OrderedDict[tuple, tuple]" = OrderedDict()

    def get(self, key):
        entry = self._entries.get(key)
        if entry is None:
            return None
        self._entries.move_to_end(key)
        return entry[0]

    def put(self, key, value, nbytes: int) -> None:
        # the KEY copies the mesh arrays (``_bytes_key`` returns their bytes),
        # so its size is part of the entry's real footprint; and an update must
        # refresh the LRU, or a hot key would be the first one evicted.
        size = int(nbytes) + _key_nbytes(key)
        if size > self._max_bytes:
            return  # one entry larger than the budget is not worth caching
        self._entries[key] = (value, size)
        self._entries.move_to_end(key)
        while sum(n for _, n in self._entries.values()) > self._max_bytes:
            self._entries.popitem(last=False)


_TESS_CACHE = _BoundedCache(max_bytes=64 * 1024 * 1024)
_RASTER_CACHE = _BoundedCache(max_bytes=150 * 1024 * 1024)


def _bytes_key(arr: np.ndarray) -> tuple:
    return (arr.shape, arr.tobytes())


def tessellate_solid(vertices: np.ndarray, faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The shell -> a conforming tetrahedral solid (nodes (K,3), tets (T,4)).

    The construction (DOCUMENTED; the plan's pure-Python fallback):

      1. ``scipy.spatial.Delaunay(vertices)`` — the convex-hull
         tetrahedralization (a conforming triangulation);
      2. keep the tetrahedra whose CENTROID is inside the closed shell (the
         ray-casting test above).  A subset of a conforming triangulation is
         conforming, so the result is a valid solid mesh whose boundary
         approximates the shell.

    Raises ``ValueError`` when the shell is degenerate (no tets / none inside) —
    the caller refuses as data, never writing a fake solid.
    """
    key = (_bytes_key(vertices), _bytes_key(faces))
    cached = _TESS_CACHE.get(key)
    if cached is not None:
        return cached
    result = _tessellate_solid_impl(vertices, faces)
    nodes, tets = result
    _TESS_CACHE.put(key, result, nodes.nbytes + tets.nbytes)
    return result


def _tessellate_solid_impl(vertices: np.ndarray, faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    from scipy.spatial import Delaunay

    if vertices.shape[0] < 4 or faces.size == 0:
        raise ValueError("the shell has fewer than 4 vertices or no faces")
    try:
        tri = Delaunay(vertices)
    except Exception as exc:  # noqa: BLE001 - the scipy hull failure is spoken
        raise ValueError(f"the Delaunay tetrahedralization failed: {exc}") from exc
    tets = np.asarray(tri.simplices, dtype=np.int64)
    if tets.size == 0:
        raise ValueError("the Delaunay tetrahedralization produced no tetrahedra")
    centroids = vertices[tets].mean(axis=1)
    keep = point_in_mesh(vertices, faces, centroids)
    tets = tets[keep]
    if tets.size == 0:
        raise ValueError("no tetrahedron centroid lies inside the shell")
    # the solid's nodes are the shell's vertices actually used by the kept tets
    used = np.unique(tets)
    remap = np.full(vertices.shape[0], -1, dtype=np.int64)
    remap[used] = np.arange(used.shape[0])
    nodes = vertices[used]
    return nodes, remap[tets]


def rasterize_boundary(vertices: np.ndarray, faces: np.ndarray,
                       voxel_size_um: float,
                       max_voxels: int | None = None) -> tuple[np.ndarray, int]:
    """The shell -> the PhysiCell voxel BOUNDARY (the voxels the surface crosses).

    The rasterizer projects each triangle onto its dominant plane and marks the
    voxel column under every covered projected cell (a real surface
    voxelization, deterministic).  The grid is indexed from the shell's own
    minimum corner; the voxel size is the PROBED PhysiCell mechanics voxel size
    (30 µm).

    Returns ``(voxels, total)``: ``voxels`` is the ``(B, 3)`` int64 index array
    (or an empty array when ``total`` exceeds ``max_voxels``), and ``total`` is
    the count so far (a lower bound when the materialisation is aborted over
    ``max_voxels``).  A caller with a heavy structure can therefore speak a
    real count without paying the memory.
    """
    key = (_bytes_key(vertices), _bytes_key(faces), float(voxel_size_um), max_voxels)
    cached = _RASTER_CACHE.get(key)
    if cached is not None:
        return cached
    result = _rasterize_boundary_impl(vertices, faces, voxel_size_um, max_voxels)
    _RASTER_CACHE.put(key, result, result[0].nbytes + 8)
    return result


def _rasterize_boundary_impl(vertices: np.ndarray, faces: np.ndarray,
                             voxel_size_um: float,
                             max_voxels: int | None = None) -> tuple[np.ndarray, int]:
    if faces.size == 0:
        return np.zeros((0, 3), dtype=np.int64), 0
    lo = vertices.min(axis=0)
    vs = float(voxel_size_um) / 1000.0  # um -> mm
    a = vertices[faces[:, 0]]
    b = vertices[faces[:, 1]]
    c = vertices[faces[:, 2]]
    n = np.cross(b - a, c - a)
    an = np.abs(n)
    dom = an.argmax(axis=1)
    # the grid's integer dims (for the run-length-free encoding)
    hi = vertices.max(axis=0)
    dims = np.maximum(1, np.ceil((hi - lo) / vs).astype(np.int64))
    span_y = int(dims[1])
    span_z = int(dims[2])

    def _encode(i: np.ndarray, j: np.ndarray, k: np.ndarray) -> np.ndarray:
        return (i.astype(np.int64) * span_y + j.astype(np.int64)) * span_z + k.astype(np.int64)

    seen: set[int] = set()
    total = 0
    for t in range(faces.shape[0]):
        av, bv, cv = a[t], b[t], c[t]
        dd = int(dom[t])
        uu = (dd + 1) % 3
        vv = (dd + 2) % 3
        p0 = (av[uu] - lo[uu]) / vs
        p1 = (bv[uu] - lo[uu]) / vs
        p2 = (cv[uu] - lo[uu]) / vs
        q0 = (av[vv] - lo[vv]) / vs
        q1 = (bv[vv] - lo[vv]) / vs
        q2 = (cv[vv] - lo[vv]) / vs
        i0 = max(0, int(np.floor(min(p0, p1, p2))))
        i1 = int(np.ceil(max(p0, p1, p2)))
        j0 = max(0, int(np.floor(min(q0, q1, q2))))
        j1 = int(np.ceil(max(q0, q1, q2)))
        if i1 < i0 or j1 < j0:
            continue
        ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1))
        den = (q1 - q2) * (p0 - p2) + (p2 - p1) * (q0 - q2)
        if abs(den) < 1e-15:
            continue
        l0 = ((q1 - q2) * (ii - p2) + (p2 - p1) * (jj - q2)) / den
        l1 = ((q2 - q0) * (ii - p2) + (p0 - p2) * (jj - q2)) / den
        l2 = 1.0 - l0 - l1
        m = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        if not m.any():
            continue
        nn = n[t]
        if abs(nn[dd]) < 1e-14:
            continue
        xu = lo[uu] + (ii[m] + 0.5) * vs
        xv = lo[vv] + (jj[m] + 0.5) * vs
        xd = (nn[uu] * (av[uu] - xu) + nn[vv] * (av[vv] - xv)) / nn[dd] + av[dd]
        kk = np.floor((xd - lo[dd]) / vs).astype(np.int64)
        # assemble the GLOBAL (x, y, z) grid indices before encoding: the
        # projected indices run along (uu, vv) and the depth index along dd,
        # a cyclic permutation that differs per triangle.  Encoding
        # (ii, jj, kk) directly would permute the axes (and double-count a
        # voxel reached by two triangles with different dominant axes).
        gidx = np.empty(ii[m].shape + (3,), dtype=np.int64)
        gidx[..., uu] = ii[m]
        gidx[..., vv] = jj[m]
        gidx[..., dd] = kk
        # a surface point on the far boundary belongs to the LAST voxel,
        # never one past it (the grid dims are the ceiling of the span)
        np.clip(gidx, 0, dims - 1, out=gidx)
        enc = _encode(gidx[..., 0], gidx[..., 1], gidx[..., 2])
        for e in enc.tolist():
            if e not in seen:
                seen.add(e)
                total += 1
        if max_voxels is not None and total > max_voxels:
            return np.zeros((0, 3), dtype=np.int64), total
    if not seen:
        return np.zeros((0, 3), dtype=np.int64), 0
    arr = np.fromiter(seen, dtype=np.int64, count=len(seen))
    k = arr % span_z
    j = (arr // span_z) % span_y
    i = arr // (span_y * span_z)
    return np.stack([i, j, k], axis=1).astype(np.int64), total


def union_bounds(bounds_list) -> tuple | None:
    """The axis-aligned union of the structure's mesh bounds (or None)."""
    live = [b for b in bounds_list if b]
    if not live:
        return None
    lo = [min(float(b[0][i]) for b in live) for i in range(3)]
    hi = [max(float(b[1][i]) for b in live) for i in range(3)]
    return (tuple(lo), tuple(hi))


def structure_bounds(state) -> tuple | None:
    """The structure's own mesh bounds (the address book's OBJ headers)."""
    from phibed.atlas.address_book import load_address_book
    book = load_address_book()
    bounds = []
    for fid in state.mesh_file_ids:
        header = book.mesh_header(fid)
        bounds.append(header.bounds if header is not None else None)
    return union_bounds(bounds)
