# plugins/opensim.py
# -*- coding: utf-8 -*-
"""The ANATOMY -> OpenSim face (the plan's §2.2).

The mapping face: a BodyParts3D structure name <-> an OpenSim body name, plus
the scaling number.  Light code, heavy table.

* The OpenSim NAME is a DECLARED table (the standard anatomical name; the
  fallback is the lowercased, underscored structure name).  The table is
  CHECKED IN as ``plugins/opensim_mapping.csv`` (every curated structure, the
  resolved name) and a DRIFT GUARD (a test) asserts the CSV and the code's
  table agree — the family-J pattern (a sealed artefact + a seal guard).
* The SCALING number is COMPUTED from the structure's own BodyParts3D OBJ
  bounds (the longest bounding-box edge, mm -> m) — a real geometric number,
  never a typed constant.

The writer (P2, REAL): it constructs a real ``opensim.Model`` for the
structure, writes the ``.osim`` file + the scaling artifact, and re-reads both
(the verification read-back).  The real branch is gated on the VERIFIED
artifact — the watch-item's flag/hook agreement (the P1 face claimed ``ok``
from an in-memory model with NO artifact; that is closed).

The OpenSim Python API is present in this environment (the wheel
``externals/opensim-4.6-2-cp311-cp311-win_amd64.whl``); the face runs it.
"""
from __future__ import annotations

import csv
import importlib.util
import json

from phibed.atlas.address_book import load_address_book
from plugins.anatomy import structure_bounds
from plugins.externals import EXTERNALS
from plugins.sdk import Plugin, artifact_dir, register
from plugins.shared_state import engine_absent

#: The declared BodyParts3D concept -> OpenSim body-name overrides (the
#: standard anatomical names; the fallback normalises the structure name).
OPENSIM_NAME_BY_CONCEPT: dict[str, str] = {
    "FMA5018": "bone",
    "FMA5022": "muscle",
    "FMA7088": "heart",
    "FMA7309": "right_lung",
    "FMA7310": "left_lung",
    "FMA50801": "brain",
    "FMA7196": "spleen",
    "FMA7203": "kidney",
    "FMA7148": "stomach",
    "FMA7198": "pancreas",
    "FMA7163": "skin",
    "FMA9611": "femur",
    "FMA13303": "humerus",
    "FMA24476": "tibia",
    "FMA7574": "rib",
    "FMA52748": "mandible",
}

#: The mapping CSV (the checked-in artefact the drift guard seals).
MAPPING_CSV = "opensim_mapping.csv"

#: The DECLARED body mass (kg) + the inertia law: the scaling artifact carries
#: the structure's own geometry (the scale); the mass is a declared unit mass,
#: and the inertia is a uniform cube's principal inertia ``m·L²/6`` at that
#: scale — never the length ``scale_m`` reused as a mass/inertia.
BODY_MASS_KG = 1.0


def mapping_csv_path() -> str:
    """The checked-in mapping CSV's path (beside this module)."""
    from pathlib import Path
    return str(Path(__file__).resolve().parent / MAPPING_CSV)


def opensim_name(concept_id: str, structure_name: str) -> str:
    """The declared OpenSim body name (the override, or the normalised name)."""
    override = OPENSIM_NAME_BY_CONCEPT.get(concept_id)
    if override:
        return override
    return structure_name.strip().lower().replace(" ", "_")


def mapping_rows(book=None) -> list[dict]:
    """The FULL mapping table (every curated structure; the resolved name).

    The CSV's source of truth is this function; the drift guard asserts the
    checked-in CSV equals it (never a silent drift).
    """
    if book is None:
        book = load_address_book()
    rows = []
    for row in book.rows:
        rows.append({
            "concept_id": row.concept_id,
            "bodyparts3d_name": row.name,
            "opensim_name": opensim_name(row.concept_id, row.name),
            "tissue_class": row.tissue_class,
            "source": "declared override" if row.concept_id in
                      OPENSIM_NAME_BY_CONCEPT else "normalised fallback",
        })
    return rows


def write_mapping_csv(path: str | None = None) -> dict:
    """Write the mapping CSV (the checked-in artefact)."""
    p = path or mapping_csv_path()
    rows = mapping_rows()
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=("concept_id", "bodyparts3d_name",
                                          "opensim_name", "tissue_class",
                                          "source"), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"ok": True, "path": p, "n_rows": len(rows)}


def read_mapping_csv(path: str | None = None) -> list[dict]:
    """Read the checked-in mapping CSV (the drift guard's read)."""
    p = path or mapping_csv_path()
    with open(p, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def scale_metres(bounds) -> float:
    """The longest bounding-box edge in METRES (the OBJ bounds are mm)."""
    if not bounds:
        return 0.0
    (lo, hi) = bounds
    edges = [abs(float(hi[i]) - float(lo[i])) for i in range(3)]
    return round(max(edges) / 1000.0, 6)


@register
class OpenSimPlugin(Plugin):
    """The OpenSim face: the name<->name table + the scaling number."""

    name = "opensim"
    engine_name = "OpenSim"
    engine_version = EXTERNALS["opensim"]["version"]
    output_field = "opensim"
    #: The OpenSim writer IS implemented (the real ``opensim.Model`` + the
    #: ``.osim`` + the scaling artefact, re-read).  The real branch is gated on
    #: the VERIFIED artefact (the watch-item's flag/hook agreement).
    writer_implemented = True

    def mapping_face(self) -> dict:
        return {
            "plugin": self.name, "engine": self.engine_name,
            "engine_version": self.engine_version,
            "name_by_concept": dict(OPENSIM_NAME_BY_CONCEPT),
            "mapping_csv": mapping_csv_path(),
            "source": EXTERNALS["opensim"]["path"],
            "source_sha256": EXTERNALS["opensim"]["sha256"],
            "grade": ("[DECLARED] the name table; "
                      "[MEASURED] the scale is the structure's own OBJ bounds"),
        }

    def engine_probe(self) -> dict:
        return {"import_spec": importlib.util.find_spec("opensim") is not None,
                "wheel": EXTERNALS["opensim"]["path"],
                "writer_implemented": self.writer_implemented}

    def writer_dependencies_present(self) -> bool:
        """The writer's real dependency: the ``opensim`` Python module."""
        return importlib.util.find_spec("opensim") is not None

    def write_artifact(self, state) -> dict:
        """The real writer: the ``opensim.Model`` -> ``.osim`` + scaling JSON,
        re-read (the verification).  Never a fake."""
        if not self.writer_dependencies_present():
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                "the opensim Python module is not importable — no .osim was "
                "written (never a fake model)")
        import opensim as osim

        name = opensim_name(state.concept_id, state.structure)
        union = structure_bounds(state)
        scale_m = scale_metres(union)
        if not scale_m or scale_m <= 0.0:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the structure {state.structure!r} has no usable mesh bounds "
                f"— no scale, no .osim (never a fake model)")
        inertia = BODY_MASS_KG * scale_m ** 2 / 6.0
        model = osim.Model()
        model.setName(f"{state.structure}_model")
        model.addBody(osim.Body(name, BODY_MASS_KG, osim.Vec3(0),
                                osim.Inertia(inertia, inertia, inertia,
                                             0, 0, 0)))
        out_dir = artifact_dir(state.structure)
        osim_path = out_dir / f"scaling_{state.structure}.osim"
        scaling_path = out_dir / f"scaling_{state.structure}.json"
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            model.printToXML(str(osim_path))
        except Exception as exc:  # noqa: BLE001 - the write is spoken as data
            written = [str(p) for p in (osim_path, scaling_path) if p.is_file()]
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the .osim write failed: {exc} — no VERIFIED artifact; "
                f"partial files: {', '.join(written) or 'none'} "
                f"(never a fake model)",
                partial_paths=written)
        scaling = {
            "structure": state.structure, "concept_id": state.concept_id,
            "bodyparts3d_name": state.structure, "opensim_name": name,
            "scale_m": scale_m, "bounds_mm": union,
            "mass_kg": BODY_MASS_KG, "inertia_kg_m2": inertia,
            "mapping_source": ("declared override"
                               if state.concept_id in OPENSIM_NAME_BY_CONCEPT
                               else "normalised fallback"),
            "osim_path": str(osim_path),
        }
        try:
            scaling_path.write_text(json.dumps(scaling, indent=2),
                                    encoding="utf-8")
        except Exception as exc:  # noqa: BLE001 - the write is spoken as data
            written = [str(p) for p in (osim_path, scaling_path) if p.is_file()]
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the scaling JSON write failed: {exc} — no VERIFIED artifact; "
                f"partial files: {', '.join(written) or 'none'} "
                f"(never a fake model)",
                partial_paths=written)
        # the VERIFICATION read-back (the gate)
        try:
            reread = osim.Model(str(osim_path))
            bodies = [reread.getBodySet().get(i).getName()
                      for i in range(reread.getBodySet().getSize())]
        except Exception as exc:  # noqa: BLE001
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the written .osim failed its read-back: {exc} — the face "
                f"refuses as data (never a fake ok)",
                path=str(osim_path))
        if name not in bodies:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the read-back model's bodies {bodies!r} do not carry the "
                f"declared body {name!r} — the face refuses as data",
                path=str(osim_path))
        try:
            scaling_back = json.loads(scaling_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the written scaling artefact failed its read-back: {exc} — "
                f"the face refuses as data",
                path=str(scaling_path))
        if scaling_back.get("opensim_name") != name:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the read-back scaling name {scaling_back.get('opensim_name')!r}"
                f" is not {name!r} — the face refuses as data",
                path=str(scaling_path))
        return {
            "verified": True, "kind": "osim", "path": str(osim_path),
            "scaling_path": str(scaling_path),
            "body_name": name, "model_bodies": bodies, "scale_m": scale_m,
            "bounds_mm": union,
        }

    def run_engine(self, state) -> dict:
        if not self.engine_available():
            return engine_absent(
                f"{self.engine_name} {self.engine_version} (the Python API)",
                "the opensim Python module is not importable in this "
                "environment — the wheel is fetched "
                f"({EXTERNALS['opensim']['path']}) but not installed")
        # the real branch is GATED on a real, VERIFIED artifact (the watch-item)
        artifact = self.write_artifact(state)
        if not artifact.get("verified"):
            return engine_absent(
                f"{self.engine_name} {self.engine_version} (the Python API)",
                "the OpenSim writer wrote no VERIFIED .osim — the face refuses "
                "as data (never a fake ok)",
                writer_probe=artifact)
        return {
            "ok": True, "refused": False,
            "engine": f"{self.engine_name} {self.engine_version}",
            "body_name": artifact["body_name"],
            "model_bodies": artifact["model_bodies"],
            "scale_m": artifact["scale_m"],
            "mapping": {"concept_id": state.concept_id,
                        "bodyparts3d": state.structure,
                        "opensim": artifact["body_name"]},
            "artifact": artifact,
            "grade": ("[DECLARED] the name table; [READBACK] the body is built "
                      "in a real opensim.Model and re-read from the written "
                      ".osim; [MEASURED] the scale is the structure's own OBJ "
                      "bounds longest edge (mm->m)"),
        }
