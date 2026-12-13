# plugins/tests/test_geometry.py
# -*- coding: utf-8 -*-
"""The geometry lane's real invariants (the P2 quality findings 1 + 2).

The contract (each claim carries its falsified-if):

 (a) the rasteriser's ``i,j,k`` are GLOBAL grid coordinates: every index is
     within the grid dims AND the set equals an independent brute-force
     voxelisation of a known box — FALSIFIED IF an index is out of range or
     the set differs (the old encoding wrote the per-triangle in-plane axes
     into the ``x,y,z`` slots, so the indices were axis-permuted and a voxel
     reached by two triangles was counted twice);
 (b) the point-in-mesh test keeps the WHOLE of a known box: a unit cube's
     tessellation has volume rel-error < 1e-6 — FALSIFIED IF tetrahedra are
     dropped (the old inclusive parity read the cube's centre as OUTSIDE and
     kept 4 of 6 tets -> 0.667 mm³ against 1.0 mm³).
"""
from __future__ import annotations

import numpy as np

from plugins import anatomy

#: The quad-diagonal choices that exercise the degeneracy (the second diagonal
#: on the x=hi face is the one that broke the old axis-ray parity test).
SPLITS = ([0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0], [1, 1, 1, 1, 1, 1])


def _box(lo, hi, splits=None):
    """An axis-aligned box mesh (12 triangles).

    ``splits[q]`` picks the second diagonal of quad ``q`` (the first quad is
    the x=lo face, the second the x=hi face).
    """
    lo = np.asarray(lo, dtype=float)
    hi = np.asarray(hi, dtype=float)
    verts = np.array([[x, y, z]
                      for x in (lo[0], hi[0])
                      for y in (lo[1], hi[1])
                      for z in (lo[2], hi[2])], dtype=float)

    def idx(x, y, z):
        return x * 4 + y * 2 + z

    quads = [
        (idx(0, 0, 0), idx(0, 1, 0), idx(0, 1, 1), idx(0, 0, 1)),  # x=lo
        (idx(1, 0, 0), idx(1, 0, 1), idx(1, 1, 1), idx(1, 1, 0)),  # x=hi
        (idx(0, 0, 0), idx(0, 0, 1), idx(1, 0, 1), idx(1, 0, 0)),  # y=lo
        (idx(0, 1, 0), idx(1, 1, 0), idx(1, 1, 1), idx(0, 1, 1)),  # y=hi
        (idx(0, 0, 0), idx(1, 0, 0), idx(1, 1, 0), idx(0, 1, 0)),  # z=lo
        (idx(0, 0, 1), idx(0, 1, 1), idx(1, 1, 1), idx(1, 0, 1)),  # z=hi
    ]
    faces = []
    for q, (a, b, c, d) in enumerate(quads):
        if splits and splits[q]:
            faces.append([a, b, d])
            faces.append([b, c, d])
        else:
            faces.append([a, b, c])
            faces.append([a, c, d])
    return verts, np.asarray(faces, dtype=np.int64)


def _brute_force_box_boundary(dims):
    """The independent boundary set of a grid-aligned box: a voxel is a
    boundary voxel iff its cell touches a face of the box (the face layers)."""
    return {(i, j, k)
            for i in range(dims[0])
            for j in range(dims[1])
            for k in range(dims[2])
            if i in (0, dims[0] - 1) or j in (0, dims[1] - 1)
            or k in (0, dims[2] - 1)}


def _tet_volume(nodes, tets):
    pv = nodes[tets]
    return float(np.abs(np.einsum(
        "ij,ij->i", pv[:, 0] - pv[:, 3],
        np.cross(pv[:, 1] - pv[:, 3], pv[:, 2] - pv[:, 3])) / 6.0).sum())


# (a) the rasteriser -------------------------------------------------------
def test_the_rasteriser_indices_are_global_grid_coordinates():
    verts, faces = _box((0.0, 0.0, 0.0), (10.0, 10.0, 10.0))
    voxels, total = anatomy.rasterize_boundary(verts, faces, 1000.0)  # 1 mm
    dims = (10, 10, 10)
    assert len(voxels) == total
    # every index is within the grid dims
    assert (voxels >= 0).all()
    assert (voxels < np.asarray(dims, dtype=np.int64)).all()
    # the set equals the independent brute-force voxelisation
    got = {tuple(int(x) for x in row) for row in voxels}
    expected = _brute_force_box_boundary(dims)
    assert got == expected
    assert total == len(expected) == 488


def test_the_rasteriser_matches_the_brute_force_for_every_face_diagonal():
    for splits in SPLITS:
        verts, faces = _box((0.0, 0.0, 0.0), (10.0, 10.0, 10.0), splits)
        voxels, total = anatomy.rasterize_boundary(verts, faces, 1000.0)
        got = {tuple(int(x) for x in row) for row in voxels}
        assert got == _brute_force_box_boundary((10, 10, 10)), splits
        assert (voxels < np.asarray((10, 10, 10), dtype=np.int64)).all(), splits
        assert total == len(got), splits


# (b) the point-in-mesh test ----------------------------------------------
def test_the_tessellation_keeps_the_whole_unit_cube():
    for splits in SPLITS:
        verts, faces = _box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), splits)
        nodes, tets = anatomy.tessellate_solid(verts, faces)
        assert len(tets) == 6, (splits, len(tets))
        assert abs(_tet_volume(nodes, tets) - 1.0) / 1.0 < 1e-6, splits


def test_the_unit_cubes_centre_is_inside():
    verts, faces = _box((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), [0, 1, 0, 0, 0, 0])
    assert anatomy.point_in_mesh(
        verts, faces, np.array([[0.5, 0.5, 0.5]]))[0]
