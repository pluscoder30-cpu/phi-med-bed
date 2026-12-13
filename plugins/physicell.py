# plugins/physicell.py
# -*- coding: utf-8 -*-
"""The ANATOMY -> PhysiCell face (the plan's §2.3).

The mapping face: a structure's mesh -> PhysiCell's VOXEL WORLD, as the
boundary.  The voxel size is PROBED from the fetched PhysiCell 1.14.2 source
(its sample projects declare ``mechanics_voxel_size = 30`` um); the grid
dimensions are COMPUTED from the structure's own BodyParts3D OBJ bounds.

The writer (P2, REAL): it rasterizes the structure's mesh into the probed 30
um voxel grid (the real surface voxelizer in ``plugins/anatomy.py``) and writes
``<structure>_boundary.csv`` (the boundary voxel indices ``i,j,k``); the
agents (the structure's own mesh vertices — the nanobot carriers riding the
anatomy's geometry) are written to ``agent_positions_<structure>.csv`` in the
PhysiCell cells-CSV format (``x,y,z,typeID``, the probed
``load_cells_csv_v1`` format) in the structure's coordinates (mm).

THE SCALE DISCLOSURE (the owner-flagged item): a whole structure at 30 um is a
CELL-SCALE grid the size of an organ — the femur's boundary is ~1e8 voxels
(~2 GB of CSV, ~10 GB of Python objects).  The writer carries a DECLARED
engineering cap (:data:`MAX_BOUNDARY_VOXELS`); a structure whose boundary
exceeds it is REFUSED as data (a sealed refusal carrying the REAL measured
count) — never a truncated/fake boundary.  A single-muscle structure (the
tongue, 5.7e6 voxels) is written + verified; the femur is refused (disclosed in
docs/2026-12-05-PLUGIN-P2-REPORT.md).
"""
from __future__ import annotations

import importlib.util
import math
import os
import shutil
import tempfile

from phibed.atlas.address_book import load_address_book
from plugins import anatomy
from plugins.externals import EXTERNALS
from plugins.sdk import Plugin, artifact_dir, register
from plugins.shared_state import engine_absent

#: The probed PhysiCell mechanics voxel size (um) — read from the fetched
#: source's sample projects (``double mechanics_voxel_size = 30;``).
VOXEL_SIZE_UM = 30.0

#: The DECLARED engineering cap on the boundary voxel count (a whole-organ
#: 30 um boundary is cell-scale-huge; the cap keeps the artefact writable).
#: A structure over the cap is REFUSED with its real measured count.
MAX_BOUNDARY_VOXELS = 6_000_000

#: The PhysiCell cells-CSV type id (the declared tissue cell label; the file
#: carries no cell definitions, so the id is a declared label, never a fake
#: definition).
AGENT_TYPE_ID = 1

#: The solver build: the extracted PhysiCell source's Makefile built
#: ``heterogeneity.exe`` in the approved temp build dir this session.  The
#: solver is a SEPARATE probe from the writer (the P2 semantics); it is not run
#: here.  The probe speaks the binary's real path + size when it is present.
PHYSICELL_BUILD_DIR = os.path.join(tempfile.gettempdir(), "opencode", "build",
                                   "PhysiCell-1.14.2")
PHYSICELL_SOLVER_NAME = "heterogeneity.exe"


def voxel_grid(bounds, voxel_size_um: float = VOXEL_SIZE_UM) -> dict:
    """The mesh -> voxel plan (the dims from the OBJ bounds; never materialised).

    The OBJ bounds are millimetres; the voxel size is micrometres.
    """
    if not bounds:
        return {"voxel_size_um": voxel_size_um, "dims": None, "n_voxels": 0,
                "bounds_mm": None}
    (lo, hi) = bounds
    dims = tuple(
        max(1, int(math.ceil(
            (float(hi[i]) - float(lo[i])) * 1000.0 / float(voxel_size_um))))
        for i in range(3))
    n_voxels = dims[0] * dims[1] * dims[2]
    return {"voxel_size_um": voxel_size_um, "dims": dims,
            "n_voxels": n_voxels,
            "bounds_mm": (tuple(float(x) for x in lo),
                          tuple(float(x) for x in hi))}


def _write_boundary_csv(path, voxels) -> None:
    """Write the boundary voxel indices (a buffered, deterministic CSV)."""
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("i,j,k\n")
        buf: list[str] = []
        for i, j, k in voxels:
            buf.append(f"{int(i)},{int(j)},{int(k)}\n")
            if len(buf) >= 200_000:
                f.write("".join(buf))
                buf = []
        if buf:
            f.write("".join(buf))


def _write_agents_csv(path, vertices, type_id: int) -> None:
    """Write the agent positions in the probed PhysiCell cells-CSV format
    (``x,y,z,typeID`` — ``load_cells_csv_v1``), in the structure's mm coords."""
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("x,y,z,typeID\n")
        buf: list[str] = []
        for p in vertices:
            buf.append(f"{float(p[0]):.6f},{float(p[1]):.6f},"
                       f"{float(p[2]):.6f},{type_id}\n")
            if len(buf) >= 200_000:
                f.write("".join(buf))
                buf = []
        if buf:
            f.write("".join(buf))


def _read_boundary_csv(path):
    """The boundary CSV's read-back: the header, the row count, a sample."""
    with open(path, "r", encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split(",")
        n = 0
        sample: list[list[str]] = []
        for line in f:
            if n < 3:
                sample.append(line.rstrip("\n").split(","))
            n += 1
    return header, n, sample


def _read_agents_csv(path):
    """The agent CSV's read-back: the header, the row count, a sample."""
    with open(path, "r", encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split(",")
        n = 0
        sample: list[list[str]] = []
        for line in f:
            if n < 3:
                sample.append(line.rstrip("\n").split(","))
            n += 1
    return header, n, sample


@register
class PhysiCellPlugin(Plugin):
    """The PhysiCell face: the mesh -> voxel boundary + the agent export."""

    name = "physicell"
    engine_name = "PhysiCell"
    engine_version = EXTERNALS["physicell"]["version"]
    output_field = "physicell"
    #: The writer IS implemented (the real rasteriser + the boundary/agent
    #: export); the real branch is gated on a VERIFIED artefact.
    writer_implemented = True

    def mapping_face(self) -> dict:
        return {
            "plugin": self.name, "engine": self.engine_name,
            "engine_version": self.engine_version,
            "voxel_size_um": VOXEL_SIZE_UM,
            "max_boundary_voxels": MAX_BOUNDARY_VOXELS,
            "source": EXTERNALS["physicell"]["path"],
            "source_sha256": EXTERNALS["physicell"]["sha256"],
            "grade": ("[READBACK] the voxel size is read from the fetched "
                      "source's sample projects; [MEASURED] the grid is the "
                      "structure's own OBJ bounds"),
        }

    def engine_probe(self) -> dict:
        exe = os.path.join(PHYSICELL_BUILD_DIR, PHYSICELL_SOLVER_NAME)
        on_path = shutil.which("physicell")
        if os.path.exists(exe):
            solver = (f"built; not run here — {PHYSICELL_SOLVER_NAME} "
                      f"({os.path.getsize(exe)} B) at {exe}")
            binary = exe
        else:
            solver = ("not built here — the solver binary is absent from the "
                      "approved build dir")
            binary = on_path
        return {"binary": binary,
                "solver": solver,
                "source": EXTERNALS["physicell"]["path"],
                "source_sha256": EXTERNALS["physicell"]["sha256"],
                "writer_implemented": self.writer_implemented}

    def writer_dependencies_present(self) -> bool:
        """The writer's real dependency: numpy (the rasteriser)."""
        return importlib.util.find_spec("numpy") is not None

    def write_artifact(self, state) -> dict:
        """The real writer: the rasterised boundary + the agent export, both
        re-read (the verification).  Never a truncated/fake boundary."""
        try:
            book = load_address_book()
            shell = anatomy.read_structure_mesh(book, state.mesh_file_ids)
            if shell.vertices.size == 0:
                raise ValueError("the structure's mesh is empty")
            grid = voxel_grid(shell.bounds)
            voxels, total = anatomy.rasterize_boundary(
                shell.vertices, shell.faces, VOXEL_SIZE_UM,
                max_voxels=MAX_BOUNDARY_VOXELS)
        except Exception as exc:  # noqa: BLE001 - the failure is spoken as data
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the mesh -> voxel rasterisation failed: {exc} — no boundary "
                f"file was written (never a fake boundary)",
                voxel_grid=None)
        if total > MAX_BOUNDARY_VOXELS:
            # TOO HEAVY: the real count is spoken; NO file is written (a
            # truncated boundary would be a fake artefact).
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the structure {state.structure!r} has at least a {total}-"
                f"voxel boundary at the probed {VOXEL_SIZE_UM} um (the count "
                f"so far; the rasterisation was aborted) — over the declared "
                f"cap {MAX_BOUNDARY_VOXELS}; the writer refuses as data "
                f"(never a truncated/fake boundary)",
                too_heavy=True, boundary_voxels=total,
                max_boundary_voxels=MAX_BOUNDARY_VOXELS,
                voxel_grid=grid)
        out_dir = artifact_dir(state.structure)
        boundary_path = out_dir / f"{state.structure}_boundary.csv"
        agents_path = out_dir / f"agent_positions_{state.structure}.csv"
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            _write_boundary_csv(boundary_path, voxels)
        except Exception as exc:  # noqa: BLE001 - the write is spoken as data
            written = [str(p) for p in (boundary_path, agents_path) if p.is_file()]
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the boundary write failed: {exc} — no VERIFIED artifact; "
                f"partial files: {', '.join(written) or 'none'} "
                f"(never a fake boundary)",
                voxel_grid=grid, partial_paths=written)
        try:
            _write_agents_csv(agents_path, shell.vertices, AGENT_TYPE_ID)
        except Exception as exc:  # noqa: BLE001 - the write is spoken as data
            written = [str(p) for p in (boundary_path, agents_path) if p.is_file()]
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the agent write failed: {exc} — no VERIFIED artifact; "
                f"partial files: {', '.join(written) or 'none'} "
                f"(never a fake boundary)",
                voxel_grid=grid, partial_paths=written)
        # the VERIFICATION read-back (the gate)
        try:
            b_header, b_rows, b_sample = _read_boundary_csv(boundary_path)
            a_header, a_rows, a_sample = _read_agents_csv(agents_path)
        except Exception as exc:  # noqa: BLE001
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the written boundary/agent file failed its read-back: {exc}"
                f" — the face refuses as data",
                boundary_path=str(boundary_path))
        if b_header != ["i", "j", "k"]:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the boundary file's header is {b_header!r}, not "
                f"['i','j','k'] — the face refuses as data",
                boundary_path=str(boundary_path))
        if b_rows != total:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the boundary file carries {b_rows} rows, not the rasterised "
                f"{total} — the face refuses as data",
                boundary_path=str(boundary_path))
        if a_header != ["x", "y", "z", "typeID"]:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the agent file's header is {a_header!r}, not "
                f"['x','y','z','typeID'] — the face refuses as data",
                agents_path=str(agents_path))
        if a_rows != len(shell.vertices):
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the agent file carries {a_rows} rows, not the structure's "
                f"{len(shell.vertices)} vertices — the face refuses as data",
                agents_path=str(agents_path))
        return {
            "verified": True, "kind": "physicell",
            "boundary_path": str(boundary_path),
            "agents_path": str(agents_path),
            "boundary_voxels": total, "n_agents": len(shell.vertices),
            "n_boundary_rows_read": b_rows, "n_agent_rows_read": a_rows,
            "boundary_sample": b_sample[:3], "agent_sample": a_sample[:3],
            "voxel_size_um": VOXEL_SIZE_UM, "voxel_grid": grid,
        }

    def run_engine(self, state) -> dict:
        grid = voxel_grid(anatomy.structure_bounds(state))
        if not self.engine_available():
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                "the PhysiCell writer's dependency (numpy) is not importable — "
                "no boundary/agent file can be written (never a fake artefact)",
                voxel_grid=grid)
        # the real branch is GATED on a real, VERIFIED artefact
        artifact = self.write_artifact(state)
        if not artifact.get("verified"):
            too_heavy = {"too_heavy": True,
                         "boundary_voxels": artifact.get("boundary_voxels"),
                         "max_boundary_voxels": artifact.get("max_boundary_voxels")}
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                "the PhysiCell writer wrote no VERIFIED boundary/agent file — "
                "the face refuses as data (never a fake ok)",
                voxel_grid=grid, writer_probe=artifact,
                **(too_heavy if artifact.get("too_heavy") else {}))
        return {
            "ok": True, "refused": False,
            "engine": f"{self.engine_name} {self.engine_version}",
            "voxel_grid": grid, "artifact": artifact,
            "solver": self.engine_probe()["solver"],
            "grade": ("[MEASURED] the grid is the structure's own OBJ bounds at "
                      "the probed voxel size; [READBACK] the boundary/agent "
                      "artifact is written + re-read"),
        }
