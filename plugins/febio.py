# plugins/febio.py
# -*- coding: utf-8 -*-
"""The ANATOMY -> FEBio face (the plan's §2.1).

The mapping face: a structure's tissue class -> the FEBio material family.
The material family names below are READ from the fetched FEBio 4.13.0 source
(``externals/febio-develop.zip``, the ``FEBioMech/`` headers) — the assignment
of a tissue class to a family is DECLARED (the estate's material table).  The
parameter NAMES are read from the same headers (``ADD_PARAMETER``); the
parameter VALUES are the estate's DECLARED tissue table (below).

The writer (P2, REAL): the structure's OBJ shell -> a tetrahedral solid ->
the tissue material stamp -> a ``.feb`` input file.  The real branch is gated
on a VERIFIED artifact: the face re-parses the written file (the XML root, the
material family, the node + element counts) and only then claims ``ok``.

The mesher probe (the plan's §2.1): the estate has NO Gmsh and NO TetGen
installed (``gmsh`` / ``tetgen`` are ABSENT; the FEBio source's own TetGen path
is a Windows/MSVC build — ``infrastructure/common/windows/tetgen.bat`` — and
this environment has no ``cl``).  The shell-to-solid step is therefore the
DOCUMENTED PURE-PYTHON tessellation in ``plugins/anatomy.py`` (a Delaunay
tetrahedralization with the exterior tetrahedra removed by a real point-in-mesh
test), whose volume is checked against the shell's own divergence-theorem
volume — a real geometric verification, never a typed constant.
"""
from __future__ import annotations

import shutil
import xml.etree.ElementTree as ET

import numpy as np

from plugins import anatomy
from plugins.externals import EXTERNALS
from plugins.sdk import Plugin, artifact_dir, register
from plugins.shared_state import engine_absent

#: The probed FEBio material families — the REGISTERED TYPE STRINGS read from
#: the fetched source's ``FEBioMech/FEBioMechModule.cpp``
#: (``REGISTER_FECORE_CLASS(<class>, "<type>")``).  The importer's
#: ``FEBioMaterialSection::CreateMaterial`` looks the ``type`` attribute up in
#: this factory; a C++ class name (``FEMooneyRivlin``) is NOT a registered type
#: and the import throws ``InvalidAttributeValue``.  The tissue-class assignment
#: is DECLARED; the strings are the source's own.
FEBIO_MATERIAL_BY_TISSUE: dict[str, str] = {
    "mineral": "Mooney-Rivlin",            # bone
    "molecular": "coupled Mooney-Rivlin",  # collagen / tendon
    "cell": "Mooney-Rivlin",
    "rhythmic": "active_contraction",      # muscle / heart (active fiber)
    "immune": "Mooney-Rivlin",
    "axonal": "isotropic elastic",         # nerve (a concrete elastic solid)
    "sensory": "Mooney-Rivlin",
    "regenerative": "isotropic elastic",   # a concrete elastic solid
    "fluid": "Carreau-Yasuda viscous solid",
    "whole": "Mooney-Rivlin",
}

#: The DECLARED tissue material table.  Every parameter NAME is one the probed
#: family declares (its own ``ADD_PARAMETER`` list, read from the fetched
#: source; the gate ``test_the_declared_material_table_matches_the_source``
#: asserts it).  The VALUES are the estate's declared table.  The unit system is
#: the model's declared one (pressure in MPa, density in g/cm3, length in mm).
FEBIO_MATERIAL_PARAMETERS: dict[str, dict[str, float]] = {
    "mineral":     {"density": 1.80, "k": 1000.0, "c1": 200.0, "c2": 20.0},
    "molecular":   {"density": 1.10, "k": 500.0, "c1": 50.0, "c2": 5.0},
    "cell":        {"density": 1.05, "k": 100.0, "c1": 10.0, "c2": 1.0},
    "rhythmic":    {"ascl": 1.0, "Tmax": 100.0, "ca0": 0.1, "camax": 1.0,
                    "beta": 1.0, "l0": 1.0, "refl": 1.0},
    "immune":      {"density": 1.05, "k": 100.0, "c1": 10.0, "c2": 1.0},
    "axonal":      {"density": 1.05, "E": 1.0, "v": 0.45},
    "sensory":     {"density": 1.05, "k": 100.0, "c1": 10.0, "c2": 1.0},
    "regenerative": {"density": 1.05, "E": 1.0, "v": 0.45},
    "fluid":       {"density": 1.00, "mu0": 1.0, "mui": 0.01, "lambda": 1.0,
                    "n": 0.5, "a": 2.0},
    "whole":       {"density": 1.05, "k": 100.0, "c1": 10.0, "c2": 1.0},
}

#: The DECLARED gate on the solid-vs-shell volume relative error.  A correct
#: Delaunay subset matches the shell's divergence volume to well under this;
#: above it the writer REFUSES as data (never a ``verified`` artifact carrying
#: a 33 % volume error).
FEBIO_VOLUME_REL_ERROR_MAX = 0.05

#: The FEBio input file's spec version (the importer accepts 1.2, 2.0, 2.5,
#: 3.0, 4.0; 2.5 requires the Module tag first — the probed importer source).
FEBIO_SPEC_VERSION = "2.5"


def _fmt(x: float) -> str:
    """A deterministic, compact float format (no scientific notation drift)."""
    return f"{float(x):.9g}"


def build_feb(material: str, parameters: dict[str, float], nodes, tets,
              structure: str) -> ET.Element:
    """Build the ``<febio_spec>`` tree (the probed FEBio 2.5 structure).

    The section names + the material parameter names are READ from the fetched
    importer source (``FEBioXML/FEBioImport.cpp`` ``BuildFileSectionMap``,
    ``FEBioGeometrySection*``, ``FEBioMaterialSection*``): a 2.5 file's first
    tag is ``Module``; the geometry is ``Nodes`` + ``Elements`` (``tet4``); the
    material is ``<material id name type>`` with the family's parameters.
    """
    root = ET.Element("febio_spec", {"version": FEBIO_SPEC_VERSION})
    ET.SubElement(root, "Module", {"type": "solid"})

    control = ET.SubElement(root, "Control")
    ET.SubElement(control, "analysis", {"type": "static"})
    for tag, val in (("time_steps", "1"), ("step_size", "1.0"),
                     ("max_refs", "15"), ("max_ups", "10"),
                     ("dtol", "0.001"), ("etol", "0.01"), ("rtol", "0.0"),
                     ("lstol", "0.9")):
        ET.SubElement(control, tag).text = val

    mats = ET.SubElement(root, "Material")
    mat = ET.SubElement(mats, "material", {"id": "1",
                                           "name": f"{structure}_tissue",
                                           "type": material})
    for key, val in parameters.items():
        ET.SubElement(mat, key).text = _fmt(val)

    geom = ET.SubElement(root, "Geometry")
    nodes_el = ET.SubElement(geom, "Nodes")
    for i, p in enumerate(nodes, start=1):
        ET.SubElement(nodes_el, "node", {"id": str(i)}).text = (
            f"{_fmt(p[0])} {_fmt(p[1])} {_fmt(p[2])}")
    elems = ET.SubElement(geom, "Elements")
    for i, t in enumerate(tets, start=1):
        ET.SubElement(elems, "tet4", {"id": str(i), "mat": "1"}).text = (
            f"{int(t[0]) + 1} {int(t[1]) + 1} {int(t[2]) + 1} {int(t[3]) + 1}")

    # a deterministic boundary: fix the lowest-z node's z (a real BC the file
    # can carry; the node set is declared in the geometry)
    fixed = int(min(range(len(nodes)), key=lambda i: nodes[i][2])) + 1
    sets = ET.SubElement(geom, "NodeSet", {"name": "fixed"})
    ET.SubElement(sets, "node", {"id": str(fixed)})
    bound = ET.SubElement(root, "Boundary")
    ET.SubElement(bound, "fix", {"bc": "z", "set": "fixed"})

    step = ET.SubElement(root, "Step", {"name": "step1"})
    scontrol = ET.SubElement(step, "Control")
    ET.SubElement(scontrol, "analysis", {"type": "static"})
    ET.SubElement(scontrol, "time_steps").text = "1"
    ET.SubElement(scontrol, "step_size").text = "1.0"
    ET.SubElement(scontrol, "max_refs").text = "15"
    ET.SubElement(scontrol, "max_ups").text = "10"
    ET.SubElement(scontrol, "dtol").text = "0.001"
    ET.SubElement(scontrol, "etol").text = "0.01"
    ET.SubElement(scontrol, "rtol").text = "0.0"
    ET.SubElement(scontrol, "lstol").text = "0.9"

    ET.SubElement(root, "Output")
    return root


def parse_feb(path) -> dict:
    """Re-parse a written ``.feb`` (the verification read-back).

    Returns the root tag, the material family + parameters, the node count, and
    the element count.  Raises ``ValueError`` when the file is not the expected
    FEBio structure (the caller then refuses — never a fake verification).
    """
    tree = ET.parse(path)
    root = tree.getroot()
    if root.tag != "febio_spec":
        raise ValueError(f"the root tag {root.tag!r} is not 'febio_spec'")
    if root.get("version") != FEBIO_SPEC_VERSION:
        raise ValueError(f"the spec version {root.get('version')!r} is not "
                         f"{FEBIO_SPEC_VERSION!r}")
    module = root.find("Module")
    if module is None or module.get("type") != "solid":
        raise ValueError("the file carries no solid Module section")
    mats = root.findall("Material/material")
    if len(mats) != 1:
        raise ValueError(f"the file carries {len(mats)} materials, expected 1")
    mat = mats[0]
    params = {el.tag: el.text for el in mat}
    nodes = root.findall("Geometry/Nodes/node")
    elems = root.findall("Geometry/Elements/tet4")
    if not nodes:
        raise ValueError("the file carries no nodes")
    if not elems:
        raise ValueError("the file carries no tet4 elements")
    return {"root": root.tag, "version": root.get("version"),
            "module": module.get("type"),
            "material_type": mat.get("type"),
            "material_name": mat.get("name"),
            "material_parameters": params,
            "n_nodes": len(nodes), "n_elements": len(elems)}


@register
class FEBioPlugin(Plugin):
    """The FEBio face: the tissue -> material mapping + the .feb writer."""

    name = "febio"
    engine_name = "FEBio"
    engine_version = EXTERNALS["febio"]["version"]
    output_field = "febio"
    #: The writer IS implemented (the real tessellation + the .feb writer); the
    #: real branch is gated on a VERIFIED artifact, so the flag alone ships no
    #: fake ``ok``.
    writer_implemented = True

    def mapping_face(self) -> dict:
        return {
            "plugin": self.name, "engine": self.engine_name,
            "engine_version": self.engine_version,
            "material_by_tissue_class": dict(FEBIO_MATERIAL_BY_TISSUE),
            "material_parameters": {k: dict(v) for k, v in
                                    FEBIO_MATERIAL_PARAMETERS.items()},
            "spec_version": FEBIO_SPEC_VERSION,
            "source": EXTERNALS["febio"]["path"],
            "source_sha256": EXTERNALS["febio"]["sha256"],
            "grade": ("[READBACK] the material family type strings are read from "
                      "the fetched source's material factory; the tissue->family "
                      "assignment + the parameter values are [DECLARED]"),
        }

    def engine_probe(self) -> dict:
        return {"binary": shutil.which("febio"),
                "solver": "source-only (not built; see docs/2026-12-05-"
                          "PLUGIN-P2-REPORT.md)",
                "source": EXTERNALS["febio"]["path"],
                "source_sha256": EXTERNALS["febio"]["sha256"],
                "writer_implemented": self.writer_implemented}

    def writer_dependencies_present(self) -> bool:
        """The writer's real dependency: scipy (the Delaunay mesher)."""
        import importlib.util
        return importlib.util.find_spec("scipy") is not None

    def write_artifact(self, state) -> dict:
        """The real writer: the shell -> a verified ``.feb``.  Never a fake."""
        material = FEBIO_MATERIAL_BY_TISSUE.get(state.tissue_class)
        parameters = FEBIO_MATERIAL_PARAMETERS.get(state.tissue_class)
        if material is None or parameters is None:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the tissue class {state.tissue_class!r} has no declared "
                f"FEBio material family — no .feb was written",
                tissue_class=state.tissue_class)
        try:
            from phibed.atlas.address_book import load_address_book
            book = load_address_book()
            shell = anatomy.read_structure_mesh(book, state.mesh_file_ids)
            if shell.vertices.size == 0:
                raise ValueError("the structure's mesh is empty")
            nodes, tets = anatomy.tessellate_solid(shell.vertices, shell.faces)
        except Exception as exc:  # noqa: BLE001 - the failure is spoken as data
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the shell-to-solid tessellation failed: {exc} — no .feb was "
                f"written (never a fake solid)",
                tissue_class=state.tissue_class, material=material)
        out_dir = artifact_dir(state.structure)
        path = out_dir / f"febio_{state.structure}.feb"
        try:
            root = build_feb(material, parameters, nodes, tets, state.structure)
            out_dir.mkdir(parents=True, exist_ok=True)
            tree = ET.ElementTree(root)
            ET.indent(tree, space="  ")
            tree.write(path, encoding="UTF-8", xml_declaration=True)
        except Exception as exc:  # noqa: BLE001 - the write is spoken as data
            # a partial .feb can already be on disk (the writer streams), so the
            # refusal must SPEAK it — never a false "no artifact was written".
            written = [str(p) for p in (path,) if p.is_file()]
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the .feb write failed: {exc} — no VERIFIED artifact; "
                f"partial files: {', '.join(written) or 'none'} "
                f"(never a fake artifact)",
                material=material, partial_paths=written)
        # the VERIFICATION read-back (the gate)
        try:
            parsed = parse_feb(path)
        except Exception as exc:  # noqa: BLE001
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the written .feb failed its read-back verification: {exc} — "
                f"the face refuses as data (never a fake ok)",
                path=str(path), material=material)
        if parsed["material_type"] != material:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the read-back material {parsed['material_type']!r} is not "
                f"the declared family {material!r} — the face refuses as data",
                path=str(path), material=material)
        if parsed["n_nodes"] != len(nodes) or parsed["n_elements"] != len(tets):
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the read-back counts ({parsed['n_nodes']} nodes / "
                f"{parsed['n_elements']} elements) do not match the written "
                f"mesh ({len(nodes)} / {len(tets)}) — the face refuses as data",
                path=str(path))
        volume_cm3 = anatomy.mesh_volume_cm3(shell.vertices, shell.faces)
        tet_vol = float(np.abs(_tet_signed_volume(nodes, tets)).sum() / 1000.0)
        volume_rel_error = (abs(tet_vol - volume_cm3) / volume_cm3
                            if volume_cm3 else None)
        if (volume_rel_error is None
                or volume_rel_error > FEBIO_VOLUME_REL_ERROR_MAX):
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the solid's volume rel. error {volume_rel_error} is over the "
                f"declared gate {FEBIO_VOLUME_REL_ERROR_MAX} — the face refuses "
                f"as data (never a verified artifact with a bad volume)",
                path=str(path), material=material,
                partial_paths=[str(path)],
                volume_rel_error=volume_rel_error,
                volume_rel_error_max=FEBIO_VOLUME_REL_ERROR_MAX)
        return {
            "verified": True, "kind": "feb", "path": str(path),
            "material": material, "material_parameters": dict(parameters),
            "spec_version": FEBIO_SPEC_VERSION,
            "n_nodes": len(nodes), "n_elements": len(tets),
            "shell_volume_cm3": round(volume_cm3, 6),
            "solid_volume_cm3": round(tet_vol, 6),
            "volume_rel_error": round(volume_rel_error, 6),
            "volume_rel_error_max": FEBIO_VOLUME_REL_ERROR_MAX,
            "mesher": ("pure-python Delaunay + point-in-mesh filter "
                       "(plugins/anatomy.py; no Gmsh/TetGen installed)"),
        }

    def run_engine(self, state) -> dict:
        material = FEBIO_MATERIAL_BY_TISSUE.get(state.tissue_class)
        if not self.engine_available():
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                "the FEBio writer's dependency (scipy) is not importable — no "
                ".feb can be written (never a fake artifact)",
                material_class=list(state.material_class),
                tissue_class=state.tissue_class, febio_material=material)
        # the real branch is GATED on a real, VERIFIED artifact
        artifact = self.write_artifact(state)
        if not artifact.get("verified"):
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                "the FEBio writer wrote no VERIFIED .feb — the face refuses as "
                "data (never a fake ok)",
                material_class=list(state.material_class),
                tissue_class=state.tissue_class, febio_material=material,
                writer_probe=artifact)
        return {
            "ok": True, "refused": False,
            "engine": f"{self.engine_name} {self.engine_version}",
            "material": material, "tissue_class": state.tissue_class,
            "artifact": artifact,
            "solver": self.engine_probe()["solver"],
            "grade": ("[READBACK] the material family type string is read from "
                      "the fetched source's material factory; [READBACK] the "
                      ".feb artifact is written + re-parsed (root + material + "
                      "node/element counts); [MEASURED] the solid volume matches "
                      "the shell's divergence volume under the declared gate"),
        }


def _tet_signed_volume(nodes, tets):
    """The per-tetrahedron SIGNED volumes (vectorised).

    The sign follows the node ordering (a tet wound clockwise seen from outside
    is negative).  The caller sums ``|·|`` over the tets for the total volume —
    NOT ``|sum|`` (the signs differ per tet, so the two are not the same).
    """
    import numpy as np
    pv = nodes[tets]
    return np.einsum("ij,ij->i", pv[:, 0] - pv[:, 3],
                     np.cross(pv[:, 1] - pv[:, 3], pv[:, 2] - pv[:, 3])) / 6.0
