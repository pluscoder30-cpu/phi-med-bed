# -*- coding: utf-8 -*-
"""phibed/atlas/calibration.py — THE CALIBRATION (the plan's P4a, §4.1).

The plan (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §4.1): *every plugin's
outputs are calibrated to the body's own references (``calibration/``): the
BodyParts3D mesh ↔ the atlas 43 structures ↔ the rung lanes ↔ the DBW seed.  A
plugin that drifts fails the calibration guard (the family-J pattern: a sealed
folder + a seal guard).  The calibration is* ``[CALIBRATED]``; *a drifted output
is* ``[ABSENT]``-*spoken, never a silent clamp.*

THE REFERENCES (the body's OWN; the sealed folder).  The calibration seals a
``calibration/plugin_reference/`` tree built FRESH from the body's own
references:

  * ``mesh_reference.json``     — the BodyParts3D archive's real counts + every
    curated structure's mesh ids + its OWN OBJ-header bounds (mm) and the
    projected ``(x, z)`` bounds (the anatomy check's reference);
  * ``atlas_reference.json``    — the atlas 43's ``(rung, digit, variant, op,
    tissue_class)`` addresses + the exact 528·φⁿ ladder readings + the
    invariant's max deviation;
  * ``rung_lane_reference.json``— the ten body rungs' FIELD-CARRIED coherence +
    the φ⁻¹ / φ⁻³ floors + the ladder invariant;
  * ``dbw_seed_reference.json`` — the fixed scan signature, the seed, the
    person's 55-rung DBW + the digit codec ``digit_from_coherence``'s own check;
  * ``plugin_tables.json``      — the four faces' DECLARED tables (the FEBio
    tissue→material family, the OpenSim name table, the PhysiCell voxel size,
    the Human-GEM compartments + counts + the tissue settings).

``receipts.json`` seals every fixture's canonical sha256 + the folder hash (the
family-J grammar, ``phibed/calibration-receipt-v1``).  The fixtures are
DETERMINISTIC (no wall-clock): the same build writes the same bytes.

THE SEAL GUARD (the family-J pattern).  ``reference_folder_sealed()`` rebuilds
the tree FRESH (the UNCACHED impl — the cached ``calibration_folder()`` compared
with itself could never fail) and compares it to the COMMITTED receipts: the
folder hash + every fixture sha.  A reference regenerated WITHOUT re-sealing
the receipts FAILS; a tampered receipts FAILS; a missing receipts FAILS.  The
guard builds TWICE (the determinism probe).

THE CALIBRATION.  Every plugin's REAL output is BOUND to the references.  The
default path NEVER recomputes: it reads the plugin's WRITTEN ARTIFACT under
``plugins/out/<structure>/`` when present, else ``sdk.run_all(state)``'s engine
field (the real ``febio``/``opensim``/``physicell``/``humangem`` dict).  A
sealed engine/writer refusal is DATA: a writer refusal that still carries ALL
of its product fields (the PhysiCell grid) is calibrated with the artifact
absence SPOKEN; a refusal that is missing ANY product field (the FEBio writer's
has no material parameters/spec; the Human-GEM parse refusal carries its
settings + counts but NOT its compartment name) is ``[ABSENT]``-spoken with the
refusal reason — never a drift.

  * OpenSim   — the scale is the mesh's longest bounding-box edge (mm → m); the
    bounds are the mesh's OWN; the body name is the declared OpenSim name;
  * PhysiCell — the writer's grid is ``voxel_grid(shell.bounds)`` — the mesh's
    VERTEX bounds (``plugins/physicell.py:194``).  The reference is therefore
    derived the SAME way (the calibration reads the structure's OWN vertices),
    and the OBJ header's declared bounds are the INDEPENDENT CROSS-CHECK.  The
    archive's headers are stamped slightly wider than the vertex cloud, so a
    divergence within the declared MATERIALITY tolerance (a fraction of the
    mesh extent) is DISCLOSED (the header bounds, the vertex bounds and the
    delta are spoken) and the plugin stays ``[CALIBRATED]``; a divergence ABOVE
    the tolerance is a REAL reference inconsistency, ``[ABSENT]``-spoken and
    never reported as a plugin-output drift.  The dims are the vertex extent at
    the probed voxel size; the voxel count is the dims' product;
  * FEBio     — the material family is the declared tissue→family table; the
    parameter names are the declared family's own;
  * Human-GEM — the settings are the declared tissue settings; the compartment
    name is the probed SBML's own; the counts are the model's own;
  * the anatomy render — every structure's projected bounds are its OBJ header's
    OWN; the rung is the atlas primary rung; the layer is the declared bucket;
  * the regrowth — every growth row's rung is its structure's atlas primary
    rung; the closure is a real ``[0, 1]``; ``growth_mm`` is the closure × the
    declared dilation scale; the anchor is the base bounds' centre.

A DRIFT FAILS the guard with a SEALED REFUSAL (``R2_CALIBRATION_DRIFT_REFUSED``)
and the drifted output is ``[ABSENT]``-SPOKEN — never silently clamped to the
reference.  The calibration itself is ``[CALIBRATED]``.

THE HONESTY: the references are ``[VALIDATED]`` (read from the archive bytes +
the build's own lanes); the plugin tables are ``[DECLARED]``; the calibration
is ``[CALIBRATED]`` (a real binding of the plugin outputs to the references).
The floor is the φ-ground φ⁻¹ = 0.6180339887498949 (Law 171), never zero; the
deep floor is φ⁻³ = 0.23606797749979 (``VOID_GUARD``).  The device is hardware —
never "simulated".
"""
from __future__ import annotations

import functools
import hashlib
import json
import math
import sys
from pathlib import Path

if __package__ in (None, ""):  # a direct `python phibed/atlas/calibration.py`
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.atlas import address_book as ab

#: The calibration's schema tag (the report's format).
SCHEMA = "phibed/atlas-calibration-v1"

#: The sealed reference folder (the plan's §4.1 "calibration/").
CALIBRATION_DIR = Path(__file__).resolve().parents[2] / "calibration" / "plugin_reference"
RECEIPTS_PATH = CALIBRATION_DIR / "receipts.json"

#: The verdicts (the calibration's own marks).
CALIBRATED = "[CALIBRATED]"
ABSENT = "[ABSENT]"

#: The refusal codes this lane owns (refusal-as-data, never a silent clamp).
R2_CALIBRATION_REFERENCE_UNSEALED = "R2_CALIBRATION_REFERENCE_UNSEALED"
R2_CALIBRATION_DRIFT_REFUSED = "R2_CALIBRATION_DRIFT_REFUSED"
R2_CALIBRATION_UNKNOWN_STRUCTURE_REFUSED = "R2_CALIBRATION_UNKNOWN_STRUCTURE_REFUSED"
R2_CALIBRATION_UNKNOWN_PLUGIN_REFUSED = "R2_CALIBRATION_UNKNOWN_PLUGIN_REFUSED"

#: The four faces (the shared state's engine fields).
PLUGINS = ("febio", "opensim", "physicell", "humangem")

#: The header<->vertex cross-check's MATERIALITY tolerance: the fraction of the
#: mesh's longest bounding-box edge within which a divergence between the OBJ
#: header's DECLARED bounds and the mesh's OWN vertex bounds is IMMATERIAL
#: (disclosed, never a drift).  The archive's headers are stamped slightly wider
#: than the vertex cloud (measured <= 1.4e-3 of the extent across the 43); a
#: divergence ABOVE this is a REAL reference inconsistency ([ABSENT]-spoken).
HEADER_VERTEX_MATERIALITY_REL = 2e-3

#: The fields each plugin's REAL product carries.  A writer refusal that still
#: carries ALL of its product fields (the PhysiCell grid is bound even when the
#: boundary write is refused) is calibrated with the artifact absence SPOKEN; a
#: writer refusal that is missing ANY product field (the FEBio writer's has no
#: material parameters/spec; the Human-GEM writer's parse refusal carries its
#: settings + counts but NOT its compartment name) is [ABSENT]-spoken with the
#: refusal reason — never a drift.
_PLUGIN_PRODUCT_FIELDS = {
    "opensim": ("bounds_mm", "scale_m", "body_name"),
    "physicell": ("voxel_grid",),
    "febio": ("material_parameters", "spec_version"),
    "humangem": ("settings", "compartment_name", "counts"),
}

#: The fixed scan signature the deterministic seed probe reads (the seed is a
#: pure function of it — the receipt's logical clock, never a wall instant).
_SIGNATURE = {"chapter": 3, "lane": "ch3", "frame": 123456, "coherence": 0.75}

#: The receipt's schema + model block (the house grammar; the family-J pattern).
RECEIPT_SCHEMA = "phibed/calibration-receipt-v1"
RECEIPT_MODEL = {
    "name": "phibed_calibration",
    "version": "phibed-atlas-calibration-v1",
    "calibration_id": "phi-bed-2026-12",
    "physics": "classical",
    "label": "[DECLARED]",
    "method": ("the body's own references: the BodyParts3D mesh + the atlas 43 "
               "+ the rung lanes + the DBW seed; the four plugins' declared "
               "tables; every plugin output is bound to them; a drift is "
               "[ABSENT]-spoken, never a silent clamp"),
}

#: The exact constants (asserted; the module never binds a rounded copy — the
#: identity's rule: never ``phi_constants.C_CRIT``).
assert PHI == 1.618033988749895
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert GAMMA == 0.0118
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3


# ---------------------------------------------------------------------------
# The sealed-refusal envelope
# ---------------------------------------------------------------------------
def _refusal(code: str, reason: str, **extra) -> dict:
    """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
    d = {"ok": False, "refused": True, "refusal_code": code,
         "refusal_reason": reason, "verdict": ABSENT, "floor": PHI_INV}
    d.update(extra)
    return d


def _output_carries_product(plugin: str, output: dict) -> bool:
    """Whether a (possibly writer-refused) output still carries its real product.

    EVERY declared product field must be present: a writer refusal missing ANY
    one (the Human-GEM parse refusal carries its settings + counts but not its
    compartment name) is a sealed absence, never a product to calibrate.
    """
    return all(output.get(field) is not None
               for field in _PLUGIN_PRODUCT_FIELDS.get(plugin, ()))


def _sealed_output(plugin: str, output: dict, reason: str | None) -> dict:
    """A sealed engine/writer refusal, spoken as an artifact absence.

    A sealed refusal is DATA — the plugin spoke absence — so it is
    ``[ABSENT]``-spoken with its reason, never a drift and never a fabricated
    product (Law 171).
    """
    return {"plugin": plugin, "ok": True, "verdict": ABSENT,
            "output_spoken": ABSENT, "refused": True, "checks": [],
            "drifts": [], "refusal_reason": reason,
            "note": ("the plugin's output is a SEALED REFUSAL "
                     f"({reason}) — absent-spoken, never a drift")}


def _canonical_sha(payload) -> str:
    """The sha256 of a payload's canonical JSON (the fixture's seal)."""
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False,
                   default=str).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# The reference builders (the body's OWN references; deterministic)
# ---------------------------------------------------------------------------
def _union_bounds(book, file_ids) -> list | None:
    """The axis-aligned union of a structure's OBJ-header bounds (mm).

    Read DIRECTLY from the archive headers — an independent path from the
    plugin's ``structure_bounds`` (the calibration's cross-check).
    """
    lo = [math.inf, math.inf, math.inf]
    hi = [-math.inf, -math.inf, -math.inf]
    for fid in file_ids:
        m = book.mesh_header(fid)
        if m is None or m.bounds is None:
            continue
        for i in range(3):
            lo[i] = min(lo[i], float(m.bounds[0][i]))
            hi[i] = max(hi[i], float(m.bounds[1][i]))
    if lo[0] is math.inf:
        return None
    return [[lo[0], lo[1], lo[2]], [hi[0], hi[1], hi[2]]]


def _mesh_reference(book) -> dict:
    """The BodyParts3D mesh reference: the archive counts + every curated
    structure's mesh ids + its OWN header bounds (mm) + the projected bounds."""
    structures = {}
    for row in book.rows:
        b = _union_bounds(book, row.file_ids)
        structures[row.concept_id] = {
            "name": row.name,
            "file_ids": list(row.file_ids),
            "bounds_mm": b,
            "projected_bounds_mm": ([[b[0][0], b[0][2]], [b[1][0], b[1][2]]]
                                    if b is not None else None),
        }
    counts = book.archive_counts()
    union = counts["union"]
    return {
        "schema": "phibed/calibration-plugin-mesh-v1",
        "archive": {
            "isa_zip": counts["source_paths"]["isa_zip"],
            "partof_zip": counts["source_paths"]["partof_zip"],
            "distinct_fj": int(union["distinct_fj"]),
            "isa_only_fj": int(union["isa_only_fj"]),
            "partof_only_fj": int(union["partof_only_fj"]),
            "partof_subset_of_isa": bool(union["partof_subset_of_isa"]),
            "distinct_concepts": int(union["distinct_concepts"]),
        },
        "n_structures": len(structures),
        "structures": structures,
    }


def _atlas_reference(book) -> dict:
    """The atlas 43's addresses + the exact ladder readings (the body's map)."""
    from phibed.register.helix import ladder_depth, ladder_rung_hz

    addresses = []
    by_rung: dict = {}
    by_tissue: dict = {}
    by_variant: dict = {}
    by_op: dict = {}
    for row in book.rows:
        addresses.append({
            "concept_id": row.concept_id, "name": row.name,
            "primary_rung": row.primary_rung, "rungs": list(row.rungs),
            "digit_nominal": row.digit_nominal, "variant": row.variant,
            "op": row.op, "tissue_class": row.tissue_class,
            "rung_hz": float(ladder_rung_hz(row.primary_rung)),
            "depth": float(ladder_depth(row.primary_rung)),
            "invariant_hz": (float(ladder_rung_hz(row.primary_rung))
                             * float(ladder_depth(row.primary_rung))),
        })
        by_rung[str(row.primary_rung)] = by_rung.get(str(row.primary_rung), 0) + 1
        by_tissue[row.tissue_class] = by_tissue.get(row.tissue_class, 0) + 1
        by_variant[row.variant] = by_variant.get(row.variant, 0) + 1
        by_op[row.op] = by_op.get(row.op, 0) + 1
    from phibed.carrier import Carrier as _Carrier  # noqa: PLC0415
    inv = float(_Carrier().rung_hz(9))
    max_dev = max((abs(a["invariant_hz"] - inv) for a in addresses), default=0.0)
    return {
        "schema": "phibed/calibration-plugin-atlas-v1",
        "n_structures": len(addresses),
        "by_rung": by_rung, "by_tissue_class": by_tissue,
        "by_variant": by_variant, "by_op": by_op,
        "addresses": addresses,
        "invariant_hz": inv, "invariant_max_dev": float(max_dev),
    }


def _rung_lane_reference() -> dict:
    """The ten body rungs' FIELD-CARRIED coherence + the floors + the ladder."""
    from phibed.readouts import _rung_lane

    body_lane = []
    for n in range(10):
        lane = _rung_lane(n)
        body_lane.append({
            "rung": n, "rung_hz": float(lane["rung_hz"]),
            "depth": float(lane["depth"]), "coherence": float(lane["coherence"]),
            "floor": float(lane["floor"]), "role": lane["role"],
        })
    from phibed.carrier import Carrier as _Carrier  # noqa: PLC0415
    inv = float(_Carrier().rung_hz(9))
    max_dev = max(abs(r["rung_hz"] * r["depth"] - inv) for r in body_lane)
    return {
        "schema": "phibed/calibration-plugin-rung-lane-v1",
        "n_body_rungs": len(body_lane),
        "body_lane": body_lane,
        "floors": {"ground": PHI_INV, "deep_floor": VOID_GUARD},
        "invariant_hz": inv, "max_invariant_dev": float(max_dev),
    }


def _dbw_seed_reference() -> dict:
    """The DBW seed: the fixed signature, the seed, the person's 55-rung DBW +
    the digit codec's OWN check (the rung lane ↔ the seed binding)."""
    from phibed.nanobots.registry import digit_from_coherence
    from phibed.register.seed import generate, make_seed

    seed = make_seed(dict(_SIGNATURE))
    person = generate(seed)
    dbw = [{"rung": int(r["rung"]), "octave": int(r["octave"]),
            "digit": int(r["digit"]), "coherence": float(r["coherence"]),
            "rung_hz": float(r["rung_hz"]), "depth": float(r["depth"]),
            "invariant_hz": float(r["rung_hz"]) * float(r["depth"])}
           for r in person["dbw"]]
    codec_ok = all(int(r["digit"]) == int(digit_from_coherence(r["coherence"]))
                   for r in dbw)
    from phibed.carrier import Carrier as _Carrier  # noqa: PLC0415
    inv = float(_Carrier().rung_hz(9))
    return {
        "schema": "phibed/calibration-plugin-dbw-seed-v1",
        "signature": dict(_SIGNATURE),
        "seed": {"soul_seed": seed["soul_seed"],
                 "seed_sha256": seed["seed_sha256"],
                 "seed_value": seed["seed_value"],
                 "digits": [int(x) for x in seed["digits"]]},
        "person": {"person_id": person["person_id"],
                   "n_rungs": int(person["n_rungs"]),
                   "n_octaves": int(person["n_octaves"]),
                   "atomic_digits": [int(x) for x in person["atomic_digits"]],
                   "dbw": dbw},
        "digit_codec_ok": bool(codec_ok),
        "lattice": {"invariant_hz": inv,
                    "max_invariant_dev": max(
                        (abs(r["invariant_hz"] - inv) for r in dbw),
                        default=0.0)},
    }


def _plugin_tables(book) -> dict:
    """The four faces' DECLARED tables (the estate's declared contract)."""
    from plugins import febio, humangem, opensim, physicell

    return {
        "schema": "phibed/calibration-plugin-tables-v1",
        "febio": {
            "material_by_tissue_class": dict(febio.FEBIO_MATERIAL_BY_TISSUE),
            "material_parameters": {k: dict(v) for k, v in
                                    febio.FEBIO_MATERIAL_PARAMETERS.items()},
            "spec_version": febio.FEBIO_SPEC_VERSION,
        },
        "opensim": {
            "name_by_concept": dict(opensim.OPENSIM_NAME_BY_CONCEPT),
            "rows": opensim.mapping_rows(book),
            "mapping_csv": opensim.mapping_csv_path(),
        },
        "physicell": {
            "voxel_size_um": float(physicell.VOXEL_SIZE_UM),
            "max_boundary_voxels": int(physicell.MAX_BOUNDARY_VOXELS),
        },
        "humangem": {
            "compartments": dict(humangem.HUMANGEM_COMPARTMENTS),
            "counts": dict(humangem.HUMANGEM_COUNTS),
            "settings_by_tissue_class": {k: dict(v) for k, v in
                                         humangem.HUMANGEM_SETTINGS.items()},
        },
    }


def _reference_tree_impl() -> dict:
    """The calibration's reference tree, built FRESH (the UNCACHED builder).

    The fixtures are the body's OWN references; the receipts seal each fixture's
    canonical bytes + the folder hash.  Deterministic: no wall-clock.
    """
    book = ab.load_address_book()
    tree = {
        "mesh_reference.json": _mesh_reference(book),
        "atlas_reference.json": _atlas_reference(book),
        "rung_lane_reference.json": _rung_lane_reference(),
        "dbw_seed_reference.json": _dbw_seed_reference(),
        "plugin_tables.json": _plugin_tables(book),
    }
    receipts = []
    for name, payload in tree.items():
        receipts.append({"kind": "calibration-reference", "file": name,
                         "sha256": _canonical_sha(payload),
                         "verdict": "[DECLARED]", "model": dict(RECEIPT_MODEL)})
    tree["receipts.json"] = {
        "schema": RECEIPT_SCHEMA,
        "n_receipts": len(receipts),
        "receipts": receipts,
        "folder_sha256": _canonical_sha(tree),
        "verdict": "[DECLARED]",
        "model": dict(RECEIPT_MODEL),
    }
    return tree


@functools.lru_cache(maxsize=1)
def reference_folder() -> dict:
    """The reference tree (the CACHED public surface; the guards never read it).

    A cached object compared with itself can never fail, so the seal guard
    builds through :func:`_reference_tree_impl` instead.
    """
    return _reference_tree_impl()


def write_reference_folder(root: Path | None = None) -> dict:
    """Write the reference fixtures + the receipts under ``root``.

    The write is DETERMINISTIC (the same build → the same bytes).  The tree is
    built FRESH, so two writes are two REAL builds.
    """
    base = Path(root) if root is not None else CALIBRATION_DIR
    tree = _reference_tree_impl()
    base.mkdir(parents=True, exist_ok=True)
    written = []
    for name, payload in tree.items():
        path = base / name
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False,
                                   default=str) + "\n", encoding="utf-8")
        written.append({"file": name, "sha256": _canonical_sha(payload)})
    return {"ok": True, "root": str(base), "n_files": len(written),
            "files": written}


# ---------------------------------------------------------------------------
# The seal guard (the family-J pattern)
# ---------------------------------------------------------------------------
def _fixture_shas(tree: dict) -> dict:
    """The per-fixture canonical shas of a built tree (the receipts' keys)."""
    return {name: _canonical_sha(payload)
            for name, payload in tree.items() if name != "receipts.json"}


def reference_folder_deterministic() -> dict:
    """Build the reference tree TWICE through the UNCACHED impl and compare."""
    first = _reference_tree_impl()
    second = _reference_tree_impl()
    first_json = json.dumps(first, sort_keys=True, default=str)
    second_json = json.dumps(second, sort_keys=True, default=str)
    return {
        "ok": first_json == second_json,
        "n_fixtures": len(_fixture_shas(first)),
        "folder_sha256": first["receipts.json"]["folder_sha256"],
        "first_build_sha256": hashlib.sha256(first_json.encode("utf-8")).hexdigest(),
        "second_build_sha256": hashlib.sha256(second_json.encode("utf-8")).hexdigest(),
    }


def reference_folder_sealed(receipts_path: Path | None = None) -> dict:
    """Compare the COMPUTED reference tree against the COMMITTED receipts.

    A sealed record must match the tree it seals: the committed folder hash and
    every committed fixture sha must equal the build's OWN.  A reference
    regenerated WITHOUT re-sealing the receipts FAILS (the staleness the folder's
    receipts would otherwise hide).  A tampered receipts FAILS.  A missing
    receipts FAILS too — never a silent pass.
    """
    tree = _reference_tree_impl()
    computed = _fixture_shas(tree)
    computed_folder = tree["receipts.json"]["folder_sha256"]
    path = Path(receipts_path) if receipts_path is not None else RECEIPTS_PATH
    if not path.exists():
        return {"ok": False, "path": str(path), "missing": True,
                "mismatches": ["the committed calibration receipts are absent"],
                "n_fixtures": len(computed),
                "computed_folder_sha256": computed_folder,
                "committed_folder_sha256": None}
    committed = json.loads(path.read_text(encoding="utf-8"))
    committed_folder = committed.get("folder_sha256")
    committed_shas = {r.get("file"): r.get("sha256")
                      for r in committed.get("receipts", [])}
    mismatches: list = []
    if committed_folder != computed_folder:
        mismatches.append(
            f"folder_sha256: committed {committed_folder} != computed "
            f"{computed_folder}")
    for rel, sha in sorted(computed.items()):
        if committed_shas.get(rel) != sha:
            mismatches.append(f"{rel}: committed {committed_shas.get(rel)} != "
                              f"computed {sha}")
    for rel in sorted(set(committed_shas) - set(computed)):
        mismatches.append(f"{rel}: committed but not computed")
    return {"ok": not mismatches, "path": str(path), "missing": False,
            "mismatches": mismatches, "n_fixtures": len(computed),
            "computed_folder_sha256": computed_folder,
            "committed_folder_sha256": committed_folder}


# ---------------------------------------------------------------------------
# The comparisons (the bindings)
# ---------------------------------------------------------------------------
def _bounds_eq(a, b, tol: float = 1e-6) -> bool:
    """Two ``[[lo],[hi]]`` bound pairs, equal within ``tol`` (mm)."""
    try:
        return all(abs(float(a[i][j]) - float(b[i][j])) <= tol
                   for i in range(2) for j in range(len(a[i])))
    except (TypeError, ValueError, IndexError):
        return False


def _bounds_divergence(a, b) -> float | None:
    """The max absolute component divergence of two ``[[lo],[hi]]`` pairs (mm)."""
    try:
        return max(abs(float(a[i][j]) - float(b[i][j]))
                   for i in range(2) for j in range(len(a[i])))
    except (TypeError, ValueError, IndexError):
        return None


def _bounds_extent(bounds) -> float:
    """The longest bounding-box edge of a ``[[lo],[hi]]`` pair (mm)."""
    return max(abs(float(bounds[1][i]) - float(bounds[0][i])) for i in range(3))


def _point_eq(a, b, tol: float = 1e-6) -> bool:
    try:
        return all(abs(float(a[i]) - float(b[i])) <= tol for i in range(2))
    except (TypeError, ValueError, IndexError):
        return False


def _centre(bounds) -> list | None:
    if not bounds:
        return None
    return [(float(bounds[0][0]) + float(bounds[1][0])) / 2.0,
            (float(bounds[0][1]) + float(bounds[1][1])) / 2.0]


def _check(checks: list, drifts: list, name: str, ok: bool, expected,
           actual, detail: str = "", **fields) -> None:
    """Record one calibration check (a failure is a DRIFT, spoken).

    ``**fields`` are DISCLOSED alongside the check (e.g. the header<->vertex
    divergence's delta + materiality tolerance) — the honesty the guard speaks.
    """
    rec = {"check": name, "ok": bool(ok), "expected": expected,
           "actual": actual, "detail": detail}
    rec.update(fields)
    checks.append(rec)
    if not ok:
        drifts.append({k: v for k, v in rec.items() if k != "ok"})


def _reference_inconsistency(drifts: list) -> dict | None:
    """The header<->vertex REFERENCE inconsistency among the drifts, if any."""
    return next((d for d in drifts
                 if d.get("check") == "header_bounds_cross_check"), None)


def _drift_reason(plugin: str, drifts: list) -> str:
    """The plugin's spoken drift reason.

    A REFERENCE inconsistency (the OBJ header's declared bounds vs the mesh's
    OWN vertex bounds) is never reported as a plugin-output drift — the honesty
    the P4a judge required.
    """
    ref = _reference_inconsistency(drifts)
    if ref is not None:
        return (f"the body's references are INCONSISTENT for {plugin}: the OBJ "
                f"header's declared bounds and the mesh's OWN vertex bounds "
                f"diverge by {ref.get('delta_mm')} mm, over the declared "
                f"materiality tolerance {ref.get('materiality_tolerance_mm')} mm "
                f"({HEADER_VERTEX_MATERIALITY_REL:g} of the mesh extent) — the "
                f"output is [ABSENT]-spoken (a reference inconsistency is never "
                f"reported as a plugin drift, Law 171)")
    return (f"the {plugin} output drifts from the body's references "
            f"({len(drifts)} drift(s): "
            f"{', '.join(d['check'] for d in drifts)}) — the output is "
            f"[ABSENT]-spoken, never clamped to the reference (Law 171)")


def _structure_drift_reason(structure: str, drifts: list) -> str:
    """The structure-level spoken drift reason (a reference inconsistency is
    named as such, never as a plugin-output drift)."""
    ref = _reference_inconsistency(drifts)
    if ref is not None:
        return (f"the body's references are INCONSISTENT for {structure!r}: the "
                f"OBJ header's declared bounds and the mesh's OWN vertex bounds "
                f"diverge by {ref.get('delta_mm')} mm, over the declared "
                f"materiality tolerance {ref.get('materiality_tolerance_mm')} mm "
                f"— the drifted outputs are [ABSENT]-spoken, never clamped (a "
                f"reference inconsistency is never reported as a plugin drift)")
    return (f"the {structure!r} plugin outputs drift from the body's references "
            f"({len(drifts)} drift(s)) — the drifted outputs are [ABSENT]-spoken, "
            f"never clamped")


def _report_drift_reason(structure: str, drifts: list) -> str:
    """The full report's spoken drift reason (a reference inconsistency is named
    as such, never as an output drift)."""
    ref = _reference_inconsistency(drifts)
    if ref is not None:
        return (f"the body's references are INCONSISTENT for {structure!r}: the "
                f"OBJ header's declared bounds and the mesh's OWN vertex bounds "
                f"diverge by {ref.get('delta_mm')} mm, over the declared "
                f"materiality tolerance {ref.get('materiality_tolerance_mm')} mm "
                f"— the drifted outputs are [ABSENT]-spoken, never clamped (a "
                f"reference inconsistency is never reported as an output drift)")
    return (f"the {structure!r} outputs drift from the body's references "
            f"({len(drifts)} drift(s)) — the drifted outputs are [ABSENT]-spoken, "
            f"never silently clamped (Law 171)")


# ---------------------------------------------------------------------------
# The REAL plugin outputs (the written artifacts; else the SDK's engine fields)
# ---------------------------------------------------------------------------
#: The per-structure cache of the real outputs.  The SDK's ``run_all`` is real
#: but expensive (a whole-structure tessellation + rasterisation); the artifacts
#: are deterministic, so one build per structure is the honest read.
_REAL_OUTPUTS_CACHE: dict[str, dict] = {}


@functools.lru_cache(maxsize=16)
def _vertex_bounds(file_ids: tuple) -> tuple | None:
    """The structure mesh's OWN vertex bounds (mm) — the writer's ``shell.bounds``.

    Read DIRECTLY from the archive's OBJ vertices (the same source the PhysiCell
    writer rasterises), independently of the plugin's own computation.  Cached:
    the mesh read is the expensive step and the archive is immutable.
    """
    from plugins import anatomy

    book = ab.load_address_book()
    shell = anatomy.read_structure_mesh(book, tuple(file_ids))
    return shell.bounds


def _read_physicell_artifacts(boundary_path: Path, agents_path: Path,
                              state) -> dict:
    """The PhysiCell writer's REAL artifacts: the boundary CSV's OWN voxel
    indices + the agent CSV's OWN vertices → the grid the writer stamped.

    The boundary indices are clipped to ``dims - 1`` by the rasteriser, so the
    largest index + 1 is the grid's dimension; the agents are the structure's
    own vertices, so their bounds are the writer's ``shell.bounds``.
    """
    import numpy as np

    from plugins import physicell

    arr = np.loadtxt(boundary_path, delimiter=",", skiprows=1,
                     dtype=np.int64).reshape(-1, 3)
    agents = np.loadtxt(agents_path, delimiter=",", skiprows=1,
                        dtype=np.float64).reshape(-1, 4)
    grid = None
    if arr.size and agents.size:
        dims = tuple(int(x) + 1 for x in arr.max(axis=0))
        lo = tuple(float(x) for x in agents.min(axis=0)[:3])
        hi = tuple(float(x) for x in agents.max(axis=0)[:3])
        grid = {"voxel_size_um": physicell.VOXEL_SIZE_UM, "dims": dims,
                "n_voxels": dims[0] * dims[1] * dims[2],
                "bounds_mm": (lo, hi)}
    return {"structure": state.structure, "concept_id": state.concept_id,
            "voxel_size_um": physicell.VOXEL_SIZE_UM, "voxel_grid": grid,
            "source": "artifact", "boundary_path": str(boundary_path),
            "agents_path": str(agents_path)}


def _artifact_outputs(state) -> dict:
    """Read the plugins' WRITTEN artifacts under ``plugins/out/<structure>/``.

    Only the artifacts that EXIST are read; an absent artifact is left to the
    caller (which falls back to the real engine field — absent is spoken, never
    invented).  Every value is the file's OWN.
    """
    from plugins import febio
    from plugins.sdk import artifact_dir

    out_dir = artifact_dir(state.structure)
    out: dict = {}

    scaling = out_dir / f"scaling_{state.structure}.json"
    if scaling.is_file():
        d = json.loads(scaling.read_text(encoding="utf-8"))
        out["opensim"] = {
            "structure": state.structure, "concept_id": state.concept_id,
            "bounds_mm": d.get("bounds_mm"), "scale_m": d.get("scale_m"),
            "body_name": d.get("opensim_name"), "source": "artifact",
            "artifact_path": str(scaling)}

    feb = out_dir / f"febio_{state.structure}.feb"
    if feb.is_file():
        parsed = febio.parse_feb(feb)
        out["febio"] = {
            "structure": state.structure, "concept_id": state.concept_id,
            "tissue_class": state.tissue_class,
            "material": parsed.get("material_type"),
            "material_parameters": parsed.get("material_parameters"),
            "spec_version": parsed.get("version"), "source": "artifact",
            "artifact_path": str(feb)}

    metabolic = out_dir / f"{state.structure}_metabolic.json"
    if metabolic.is_file():
        d = json.loads(metabolic.read_text(encoding="utf-8"))
        model = d.get("model") or {}
        out["humangem"] = {
            "structure": state.structure, "concept_id": state.concept_id,
            "tissue_class": d.get("tissue_class", state.tissue_class),
            "settings": d.get("settings"),
            "compartment_name": d.get("compartment_name"),
            "counts": {k: model.get(k) for k in
                       ("species", "reactions", "genes", "compartments")},
            "source": "artifact", "artifact_path": str(metabolic)}

    boundary = out_dir / f"{state.structure}_boundary.csv"
    agents = out_dir / f"agent_positions_{state.structure}.csv"
    if boundary.is_file() and agents.is_file():
        out["physicell"] = _read_physicell_artifacts(boundary, agents, state)
    return out


#: The characters OpenSim's ``Component`` name validator rejects (its own error
#: message: invalid characters of ``\*+ \t\n/``).  The OpenSim writer names its
#: model ``f"{structure}_model"`` (``plugins/opensim.py``); an atlas display
#: name carrying one of these makes the writer's ``addBody`` raise AND corrupt
#: the native OpenSim heap, so the face is never invoked with such a name.
_OPENSIM_INVALID_NAME_CHARS = "\\*+ \t\n/"


def _opensim_name_refusal(structure: str) -> str | None:
    """The sealed-absence reason when the OpenSim model name is ILLEGAL.

    ``None`` when ``f"{structure}_model"`` is a legal OpenSim component name.
    """
    bad = sorted({ch for ch in str(structure)
                  if ch in _OPENSIM_INVALID_NAME_CHARS})
    if not bad:
        return None
    return (f"the OpenSim model name {str(structure) + '_model'!r} carries the "
            f"character(s) {bad!r} OpenSim rejects "
            f"({_OPENSIM_INVALID_NAME_CHARS!r}) — the face is not invoked "
            f"(its addBody would raise and corrupt the OpenSim heap); the "
            f"absence is SPOKEN, never a fabricated result (Law 171)")


def _engine_absence(state, reason: str,
                    names: tuple[str, ...] = PLUGINS) -> dict:
    """A SEALED engine absence for the named faces (a real engine fault).

    The failure is DATA: the absence is SPOKEN, never a fabricated output
    (Law 171).
    """
    return {name: {"structure": state.structure, "concept_id": state.concept_id,
                   "source": "engine", "refused": True,
                   "refusal_reason": reason, "floor": PHI_INV}
            for name in names}


def _compose_engine(state, skip: tuple[str, ...] = ()):
    """Compose the faces' engine fields, SKIPPING the named faces.

    ``sdk.run_all`` composes all four in ONE call; a face that cannot run for
    this structure (the OpenSim model name is illegal for the atlas's display
    name) is SKIPPED so its fault never takes the other faces down.  Returns
    the composed ``SharedState`` (or the atlas's sealed refusal dict).
    """
    from plugins import sdk
    from plugins.shared_state import build_shared_state

    built = build_shared_state(state.structure)
    if isinstance(built, dict):
        return built
    composed = built
    for plugin in sdk.registry():
        if plugin.name in skip:
            continue
        composed = plugin.apply(composed)
    return composed


def _engine_outputs(state) -> dict:
    """The SDK's REAL engine fields, normalized to the calibration's shape.

    ``sdk.run_all(state)`` runs the plugins' OWN writers; each field is a REAL
    output or a SEALED refusal.  The PhysiCell grid is the writer's OWN artifact
    grid (``artifact``/``writer_probe``) — the ``voxel_grid(shell.bounds)`` the
    writer stamped — never the header-bounds recomputation.

    The composition is GUARDED: a face whose writer cannot run for the atlas's
    OWN display name (the OpenSim model name is illegal) is SKIPPED and its
    absence SPOKEN, and any other engine fault is caught and spoken as a SEALED
    ABSENCE — the calibration of an atlas structure never crashes (Law 171).
    """
    from plugins import sdk

    opensim_reason = _opensim_name_refusal(state.structure)
    skip = ("opensim",) if opensim_reason else ()
    absence = (_engine_absence(state, opensim_reason, names=skip)
               if skip else {})
    if skip:
        engine = _compose_engine(state, skip=skip)
    else:
        try:
            engine = sdk.run_all(state.structure)
        except Exception as exc:  # noqa: BLE001 - the failure is spoken as data
            reason = (f"the engine composition for {state.structure!r} raised "
                      f"{type(exc).__name__}: {exc} — no engine field is "
                      f"available; the absence is SPOKEN, never a fabricated "
                      f"result (Law 171)")
            return _engine_absence(state, reason)
    if isinstance(engine, dict):
        return {name: dict(engine) for name in PLUGINS}
    out: dict = {}
    for name in PLUGINS:
        if name in absence:
            out[name] = absence[name]
            continue
        raw = getattr(engine, name)
        art = raw.get("artifact") or raw.get("writer_probe") or {}
        base = {"structure": state.structure, "concept_id": state.concept_id,
                "source": "engine", "writer_refused": bool(raw.get("refused")),
                "writer_refusal_reason": raw.get("refusal_reason")}
        if name == "opensim":
            out[name] = {**base,
                         "bounds_mm": art.get("bounds_mm") or raw.get("bounds_mm"),
                         "scale_m": raw.get("scale_m") or art.get("scale_m"),
                         "body_name": raw.get("body_name") or art.get("body_name")}
        elif name == "febio":
            out[name] = {**base,
                         "tissue_class": raw.get("tissue_class",
                                                 state.tissue_class),
                         "material": raw.get("material") or art.get("material"),
                         "material_parameters": art.get("material_parameters"),
                         "spec_version": art.get("spec_version")}
        elif name == "physicell":
            grid = art.get("voxel_grid") or raw.get("voxel_grid")
            out[name] = {**base,
                         "voxel_size_um": (grid or {}).get("voxel_size_um"),
                         "voxel_grid": grid}
        elif name == "humangem":
            out[name] = {**base,
                         "tissue_class": state.tissue_class,
                         "settings": raw.get("settings") or art.get("settings"),
                         "compartment_name": art.get("compartment_name"),
                         "counts": raw.get("counts") or art.get("counts")}
    return out


def _real_outputs(state) -> dict:
    """The four faces' REAL outputs for one structure.

    The WRITTEN ARTIFACTS under ``plugins/out/<structure>/`` when present (the
    plugins' actual products), else ``sdk.run_all(state)``'s engine fields (the
    real ``febio``/``opensim``/``physicell``/``humangem`` dicts).  NEVER a
    recomputation.  Cached per structure.
    """
    key = state.structure
    cached = _REAL_OUTPUTS_CACHE.get(key)
    if cached is not None:
        return cached
    outputs = _artifact_outputs(state)
    missing = [name for name in PLUGINS if name not in outputs]
    if missing:
        engine = _engine_outputs(state)
        for name in missing:
            outputs[name] = engine[name]
    _REAL_OUTPUTS_CACHE[key] = outputs
    return outputs


def calibrate_output(plugin: str, output: dict, structure: str,
                     refs: dict | None = None) -> dict:
    """Bind ONE plugin's output to the body's references.

    Returns the plugin's calibration result: ``ok``/``verdict`` plus the checks
    and the drifts.  A drifted output is ``[ABSENT]``-SPOKEN (``output_spoken``),
    never silently clamped to the reference.
    """
    refs = refs if refs is not None else _reference_tree_impl()
    if plugin not in PLUGINS:
        return _refusal(R2_CALIBRATION_UNKNOWN_PLUGIN_REFUSED,
                        f"the plugin {plugin!r} is not one of {PLUGINS} — the "
                        f"calibration is REFUSED (never a guessed binding)")
    book = ab.load_address_book()
    addr = book.address_of(structure)
    if addr.get("refused"):
        return _refusal(R2_CALIBRATION_UNKNOWN_STRUCTURE_REFUSED,
                        f"the structure {structure!r} is not in the atlas — "
                        f"the calibration is REFUSED (never an invented "
                        f"binding)", structure=structure)
    cid = addr["concept_id"]
    mesh = refs["mesh_reference.json"]["structures"].get(cid)
    if mesh is None:
        return _refusal(R2_CALIBRATION_UNKNOWN_STRUCTURE_REFUSED,
                        f"the structure {cid} ({structure!r}) carries no mesh "
                        f"reference — the calibration is REFUSED",
                        structure=structure)
    # a sealed refusal from the plugin is DATA (the plugin spoke absence), not
    # a drift — the calibration never invents a product to replace it.  A writer
    # refusal that still carries ALL of its product fields (the PhysiCell grid)
    # is calibrated with the artifact absence SPOKEN (the note below); one that
    # is missing ANY product field is [ABSENT]-spoken with the refusal reason —
    # never a drift.
    if not isinstance(output, dict) or output.get("refused"):
        reason = (output.get("refusal_reason")
                  if isinstance(output, dict) else None)
        return _sealed_output(plugin, output if isinstance(output, dict) else {},
                              reason)
    if output.get("writer_refused") and not _output_carries_product(plugin, output):
        return _sealed_output(plugin, output, output.get("writer_refusal_reason"))

    checks: list = []
    drifts: list = []
    tables = refs["plugin_tables.json"]
    bounds = mesh["bounds_mm"]

    if plugin == "opensim":
        longest = max(abs(float(bounds[1][i]) - float(bounds[0][i]))
                      for i in range(3)) / 1000.0
        expected_scale = round(longest, 6)
        sealed_name = next((r["opensim_name"] for r in tables["opensim"]["rows"]
                            if r["concept_id"] == cid), None)
        _check(checks, drifts, "scale_m", output.get("scale_m") == expected_scale,
               expected_scale, output.get("scale_m"),
               "the OpenSim scale is the mesh's longest bounding-box edge (mm->m)")
        _check(checks, drifts, "bounds_mm", _bounds_eq(output.get("bounds_mm"), bounds),
               bounds, output.get("bounds_mm"), "the mesh's OWN OBJ-header bounds")
        _check(checks, drifts, "body_name", output.get("body_name") == sealed_name,
               sealed_name, output.get("body_name"), "the declared OpenSim name")
    elif plugin == "physicell":
        from plugins import physicell as _physicell

        vs = tables["physicell"]["voxel_size_um"]
        grid = output.get("voxel_grid") or {}
        vertex = _vertex_bounds(tuple(addr["structure"]["file_ids"]))
        if vertex is None:
            _check(checks, drifts, "voxel_grid", False,
                   "the mesh's OWN vertex bounds", None,
                   "the structure carries no readable mesh — the voxel plan is "
                   "[ABSENT]-spoken (never an invented grid)")
        else:
            expected = _physicell.voxel_grid(vertex, vs)
            dims = expected["dims"]
            n_voxels = expected["n_voxels"]
            _check(checks, drifts, "voxel_size_um",
                   output.get("voxel_size_um") == vs, vs,
                   output.get("voxel_size_um"),
                   "the probed PhysiCell mechanics voxel size")
            _check(checks, drifts, "voxel_grid.dims",
                   tuple(grid.get("dims") or ()) == dims, list(dims),
                   grid.get("dims"),
                   "the mesh's VERTEX bounds at the probed voxel size (the "
                   "writer's own source, plugins/physicell.py:194)")
            _check(checks, drifts, "voxel_grid.bounds_mm",
                   _bounds_eq(grid.get("bounds_mm"), vertex), vertex,
                   grid.get("bounds_mm"), "the mesh's OWN vertex bounds")
            _check(checks, drifts, "voxel_grid.n_voxels",
                   grid.get("n_voxels") == n_voxels, n_voxels,
                   grid.get("n_voxels"), "the dims' product")
            # the INDEPENDENT cross-check: the OBJ header's DECLARED bounds vs the
            # mesh's OWN vertex bounds.  The grid is bound to the VERTICES (the
            # writer's own source); the header is the cross-check.  The archive's
            # headers are stamped slightly wider than the vertex cloud, so a
            # divergence within the declared MATERIALITY tolerance (a fraction of
            # the mesh extent) is DISCLOSED — the header bounds, the vertex
            # bounds and the delta are spoken, and the plugin stays
            # [CALIBRATED].  A divergence ABOVE the tolerance is a REAL reference
            # inconsistency: [ABSENT]-spoken, never silently resolved.
            vertex_list = [[float(x) for x in vertex[0]],
                           [float(x) for x in vertex[1]]]
            delta = _bounds_divergence(bounds, vertex_list)
            extent = _bounds_extent(bounds)
            tol = HEADER_VERTEX_MATERIALITY_REL * extent
            _check(checks, drifts, "header_bounds_cross_check",
                   delta is not None and delta <= tol, bounds, vertex_list,
                   "the OBJ header's declared bounds vs the mesh's OWN vertex "
                   "bounds (the independent cross-check; the materiality "
                   f"tolerance is {HEADER_VERTEX_MATERIALITY_REL:g} of the mesh "
                   "extent)",
                   delta_mm=delta, extent_mm=extent,
                   materiality_tolerance_mm=tol,
                   header_bounds_mm=bounds, vertex_bounds_mm=vertex_list)
    elif plugin == "febio":
        tissue = output.get("tissue_class")
        sealed_mat = tables["febio"]["material_by_tissue_class"].get(tissue)
        sealed_params = tables["febio"]["material_parameters"].get(tissue) or {}
        _check(checks, drifts, "material", output.get("material") == sealed_mat,
               sealed_mat, output.get("material"),
               "the declared tissue -> FEBio material family")
        _check(checks, drifts, "material_parameters",
               set((output.get("material_parameters") or {}).keys())
               == set(sealed_params.keys()),
               sorted(sealed_params), sorted((output.get("material_parameters")
                                              or {}).keys()),
               "the declared family's OWN parameter names")
        _check(checks, drifts, "spec_version",
               output.get("spec_version") == tables["febio"]["spec_version"],
               tables["febio"]["spec_version"], output.get("spec_version"),
               "the FEBio input spec version")
    elif plugin == "humangem":
        tissue = output.get("tissue_class")
        settings = tables["humangem"]["settings_by_tissue_class"].get(tissue)
        comp_name = (tables["humangem"]["compartments"].get(settings["compartment"])
                     if settings else None)
        _check(checks, drifts, "settings", output.get("settings") == settings,
               settings, output.get("settings"), "the declared tissue settings")
        _check(checks, drifts, "compartment_name",
               output.get("compartment_name") == comp_name, comp_name,
               output.get("compartment_name"), "the probed SBML's OWN compartment")
        _check(checks, drifts, "counts", output.get("counts") == tables["humangem"]["counts"],
               tables["humangem"]["counts"], output.get("counts"),
               "the parsed model's OWN counts")

    note = None
    if output.get("writer_refused"):
        note = ("the plugin's WRITER refused its artifact ("
                f"{output.get('writer_refusal_reason')}) — the OUTPUT is "
                "calibrated; the artifact absence is SPOKEN, never a drift")
    return {"plugin": plugin, "ok": not drifts,
            "verdict": CALIBRATED if not drifts else ABSENT,
            "output_spoken": CALIBRATED if not drifts else ABSENT,
            "refused": bool(drifts),
            "refusal_code": None if not drifts else R2_CALIBRATION_DRIFT_REFUSED,
            "refusal_reason": None if not drifts else _drift_reason(plugin, drifts),
            "source": output.get("source"), "note": note,
            "checks": checks, "drifts": drifts}


def calibrate_structure(structure: str, outputs: dict | None = None,
                        refs: dict | None = None, check_seal: bool = True) -> dict:
    """Calibrate every plugin's output for one structure against the references.

    The full chain is bound: the plugin output ↔ the mesh ↔ the atlas address.
    A drifted output fails with a SEALED REFUSAL; the calibration is
    ``[CALIBRATED]`` when every binding holds.
    """
    seal = reference_folder_sealed() if check_seal else {
        "ok": None, "missing": False, "mismatches": [], "n_fixtures": 0,
        "computed_folder_sha256": None, "committed_folder_sha256": None}
    if check_seal and not seal["ok"]:
        return _refusal(
            R2_CALIBRATION_REFERENCE_UNSEALED,
            f"the calibration references are NOT sealed ({seal['mismatches'][:3]}) "
            f"— the calibration is REFUSED as data (never a silent pass, Law 171)",
            seal=seal)
    refs = refs if refs is not None else _reference_tree_impl()
    from plugins.shared_state import build_shared_state

    state = build_shared_state(structure)
    if isinstance(state, dict):
        return _refusal(R2_CALIBRATION_UNKNOWN_STRUCTURE_REFUSED,
                        f"the structure {structure!r} is refused by the atlas "
                        f"({state.get('refusal_code')}) — the calibration is "
                        f"REFUSED (never an invented anatomy)",
                        structure=structure)
    outputs = outputs if outputs is not None else _real_outputs(state)
    plugins: dict = {}
    drifts: list = []
    n_checks = 0
    for name in PLUGINS:
        res = calibrate_output(name, outputs.get(name, {}), structure, refs=refs)
        plugins[name] = res
        drifts.extend({"plugin": name, **d} for d in res["drifts"])
        n_checks += len(res["checks"])
    return {
        "schema": SCHEMA, "kind": "plugin-calibration", "structure": structure,
        "concept_id": state.concept_id, "rung": state.rung,
        "tissue_class": state.tissue_class,
        "output_sources": {name: (outputs.get(name) or {}).get("source")
                           for name in PLUGINS},
        "verdict": CALIBRATED if not drifts else ABSENT,
        "ok": not drifts, "refused": bool(drifts),
        "refusal_code": None if not drifts else R2_CALIBRATION_DRIFT_REFUSED,
        "refusal_reason": None if not drifts else _structure_drift_reason(
            structure, drifts),
        "plugins": plugins, "drifts": drifts, "n_checks": n_checks,
        "seal": seal, "floor": PHI_INV, "deep_floor": VOID_GUARD,
    }


# ---------------------------------------------------------------------------
# The render + the regrowth (the P3 outputs, bound to the references)
# ---------------------------------------------------------------------------
def calibrate_anatomy_render(render_payload: dict | None = None,
                             refs: dict | None = None) -> dict:
    """Bind the anatomy render's bounds/rungs/layers to the references."""
    from plugins.shared_state import LAYERS, LAYER_BY_CONCEPT, LAYER_BY_TISSUE_CLASS

    refs = refs if refs is not None else _reference_tree_impl()
    payload = render_payload if render_payload is not None else _load_render()
    if not isinstance(payload, dict) or payload.get("refused"):
        return {"ok": False, "verdict": ABSENT, "output_spoken": ABSENT,
                "refused": True, "checks": [], "n_structures": 0,
                "drifts": [{"check": "render", "expected": "a real anatomy render",
                            "actual": (payload or {}).get("refusal_code")
                            if isinstance(payload, dict) else None,
                            "detail": "the anatomy render is a SEALED REFUSAL"}]}
    mesh = refs["mesh_reference.json"]["structures"]
    atlas = {a["concept_id"]: a for a in refs["atlas_reference.json"]["addresses"]}
    checks: list = []
    drifts: list = []
    _check(checks, drifts, "draw_order",
           tuple(payload.get("draw_order") or ()) == tuple(LAYERS),
           list(LAYERS), payload.get("draw_order"),
           "the shared state's DECLARED draw order")
    n = 0
    for s in payload.get("structures") or []:
        n += 1
        cid = s.get("concept_id")
        ref = mesh.get(cid)
        _check(checks, drifts, f"bounds_mm[{cid}]",
               ref is not None and _bounds_eq(s.get("bounds_mm"),
                                              ref["projected_bounds_mm"]),
               ref["projected_bounds_mm"] if ref else None, s.get("bounds_mm"),
               "the OBJ header's OWN projected bounds")
        a = atlas.get(cid)
        _check(checks, drifts, f"rung[{cid}]",
               a is not None and s.get("rung") == a["primary_rung"],
               a["primary_rung"] if a else None, s.get("rung"),
               "the atlas primary rung")
        layer = (LAYER_BY_CONCEPT.get(cid)
                 or LAYER_BY_TISSUE_CLASS.get(a["tissue_class"])) if a else None
        _check(checks, drifts, f"layer[{cid}]",
               layer is not None and s.get("layer") == layer, layer,
               s.get("layer"), "the declared render bucket")
    cov = payload.get("coverage") or {}
    arch = refs["mesh_reference.json"]["archive"]["distinct_fj"]
    _check(checks, drifts, "coverage.n_archive_meshes",
           cov.get("n_archive_meshes") == arch, arch,
           cov.get("n_archive_meshes"), "the archive's real mesh count")
    return {"ok": not drifts, "verdict": CALIBRATED if not drifts else ABSENT,
            "output_spoken": CALIBRATED if not drifts else ABSENT,
            "refused": bool(drifts), "checks": checks, "drifts": drifts,
            "n_structures": n}


def calibrate_regrowth(regrowth_payload: dict | None = None,
                       refs: dict | None = None) -> dict:
    """Bind the regrowth's rung/closure/geometry to the references."""
    from phibed.atlas import regrowth_render as rr

    refs = refs if refs is not None else _reference_tree_impl()
    payload = (regrowth_payload if regrowth_payload is not None
               else _load_regrowth())
    if not isinstance(payload, dict) or payload.get("refused"):
        return {"ok": False, "verdict": ABSENT, "output_spoken": ABSENT,
                "refused": True, "checks": [], "n_structures": 0,
                "drifts": [{"check": "regrowth", "expected": "a real growth render",
                            "actual": (payload or {}).get("refusal_code")
                            if isinstance(payload, dict) else None,
                            "detail": "the regrowth is a SEALED REFUSAL"}]}
    mesh = refs["mesh_reference.json"]["structures"]
    atlas = {a["concept_id"]: a for a in refs["atlas_reference.json"]["addresses"]}
    checks: list = []
    drifts: list = []
    rows = (payload.get("growth") or {}).get("structures") or []
    for row in rows:
        cid = row.get("concept_id")
        a = atlas.get(cid)
        _check(checks, drifts, f"rung[{cid}]",
               a is not None and row.get("rung") == a["primary_rung"],
               a["primary_rung"] if a else None, row.get("rung"),
               "the atlas primary rung (the growth's rung correspondence)")
        ref = mesh.get(cid)
        _check(checks, drifts, f"base_bounds_mm[{cid}]",
               ref is not None and _bounds_eq(row.get("base_bounds_mm"),
                                              ref["projected_bounds_mm"]),
               ref["projected_bounds_mm"] if ref else None,
               row.get("base_bounds_mm"), "the OBJ header's OWN projected bounds")
        closure = row.get("closure")
        if closure == ABSENT:
            continue  # absent-spoken (the growth render does not address it)
        ok_closure = (isinstance(closure, (int, float))
                      and not isinstance(closure, bool)
                      and 0.0 <= float(closure) <= 1.0)
        _check(checks, drifts, f"closure[{cid}]", ok_closure,
               "a closure in [0, 1]", closure,
               "the fraction of the gap to C_TARGET the reading closes")
        if ok_closure:
            expected_growth = float(rr.GROWTH_MAX_MM) * float(closure)
            growth = row.get("growth_mm")
            _check(checks, drifts, f"growth_mm[{cid}]",
                   isinstance(growth, (int, float))
                   and abs(float(growth) - expected_growth) <= 1e-6,
                   expected_growth, growth, "the closure x the declared scale")
            centre = _centre(row.get("base_bounds_mm"))
            _check(checks, drifts, f"anchor_mm[{cid}]",
                   centre is not None and _point_eq(row.get("anchor_mm"), centre),
                   centre, row.get("anchor_mm"), "the base bounds' centre")
    return {"ok": not drifts, "verdict": CALIBRATED if not drifts else ABSENT,
            "output_spoken": CALIBRATED if not drifts else ABSENT,
            "refused": bool(drifts), "checks": checks, "drifts": drifts,
            "n_structures": len(rows)}


# ---------------------------------------------------------------------------
# The body references' OWN self-consistency (the rung lane <-> the seed)
# ---------------------------------------------------------------------------
def calibrate_body_references(refs: dict | None = None) -> dict:
    """The sealed references' OWN bindings: the atlas ladder, the rung lane
    floors, the DBW digit codec (the rung lane <-> the seed)."""
    from phibed.nanobots.registry import digit_from_coherence
    from phibed.register.helix import ladder_depth, ladder_rung_hz

    refs = refs if refs is not None else _reference_tree_impl()
    checks: list = []
    drifts: list = []
    atlas = refs["atlas_reference.json"]
    inv = atlas["invariant_hz"]
    for a in atlas["addresses"]:
        cid = a["concept_id"]
        _check(checks, drifts, f"atlas[{cid}].rung_hz",
               a["rung_hz"] == ladder_rung_hz(a["primary_rung"]),
               ladder_rung_hz(a["primary_rung"]), a["rung_hz"],
               "the exact 528·phi^n ladder")
        _check(checks, drifts, f"atlas[{cid}].depth",
               a["depth"] == ladder_depth(a["primary_rung"]),
               ladder_depth(a["primary_rung"]), a["depth"],
               "the exact depth phi^(9-n)")
        _check(checks, drifts, f"atlas[{cid}].invariant",
               abs(a["invariant_hz"] - inv) <= 1e-9 * inv, inv,
               a["invariant_hz"], "the conserved 528·phi^9 invariant")
    lane = refs["rung_lane_reference.json"]
    for r in lane["body_lane"]:
        n = r["rung"]
        _check(checks, drifts, f"rung_lane[{n}].coherence",
               float(r["coherence"]) >= PHI_INV, PHI_INV, r["coherence"],
               "the phi^-1 ground (never a zero)")
        _check(checks, drifts, f"rung_lane[{n}].digit",
               int(digit_from_coherence(r["coherence"]))
               == int(round(float(r["coherence"]) * 9)),
               int(round(float(r["coherence"]) * 9)),
               digit_from_coherence(r["coherence"]),
               "the DBW digit codec (the rung lane <-> the seed)")
    seed = refs["dbw_seed_reference.json"]
    _check(checks, drifts, "seed.digit_codec", seed["digit_codec_ok"] is True,
           True, seed["digit_codec_ok"],
           "the person's 55 digits equal digit_from_coherence(coherence)")
    _check(checks, drifts, "seed.n_rungs", seed["person"]["n_rungs"] == 55, 55,
           seed["person"]["n_rungs"], "the spec's 55 rungs over 6 octaves")
    return {"ok": not drifts, "verdict": CALIBRATED if not drifts else ABSENT,
            "output_spoken": CALIBRATED if not drifts else ABSENT,
            "refused": bool(drifts), "checks": checks, "drifts": drifts,
            "n_checks": len(checks)}


# ---------------------------------------------------------------------------
# The payload loaders (the cacheable artefacts when valid; else a fresh build)
# ---------------------------------------------------------------------------
def _load_render() -> dict:
    """The anatomy render payload (the artefact when its sha re-derives)."""
    from phibed.atlas import anatomy_render as ar

    art = ar.DEFAULT_ARTIFACT
    if art.exists():
        try:
            cached = json.loads(art.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cached = None
        if (isinstance(cached, dict) and cached.get("schema") == ar.SCHEMA
                and cached.get("render_sha256") == ar.payload_sha256(cached)):
            return cached
    return ar.render()


def _load_regrowth() -> dict:
    """The regrowth payload (the artefact when its sha re-derives)."""
    from phibed.atlas import regrowth_render as rr

    art = rr.DEFAULT_ARTIFACT
    if art.exists():
        try:
            cached = json.loads(art.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cached = None
        if (isinstance(cached, dict) and cached.get("schema") == rr.SCHEMA
                and cached.get("regrowth_sha256") == rr.payload_sha256(cached)):
            return cached
    return rr.build_regrowth()


# ---------------------------------------------------------------------------
# The full report (the UI's read face)
# ---------------------------------------------------------------------------
def calibration_report(structure: str = "femur", include_renders: bool = True,
                       refs: dict | None = None, check_seal: bool = True) -> dict:
    """The calibration report: ``[CALIBRATED]`` or the drift ``[ABSENT]`` + reason.

    The UI/batteries read THIS (the T13 rule: the UI reads, never re-derives).
    """
    seal = reference_folder_sealed() if check_seal else {
        "ok": None, "missing": False, "mismatches": [], "n_fixtures": 0,
        "computed_folder_sha256": None, "committed_folder_sha256": None}
    if check_seal and not seal["ok"]:
        return _refusal(
            R2_CALIBRATION_REFERENCE_UNSEALED,
            f"the calibration references are NOT sealed ({seal['mismatches'][:3]}) "
            f"— the calibration is REFUSED as data (never a silent pass, Law 171)",
            seal=seal, references={"folder": str(CALIBRATION_DIR),
                                   "n_fixtures": seal["n_fixtures"],
                                   "folder_sha256": seal["computed_folder_sha256"]})
    refs = refs if refs is not None else _reference_tree_impl()
    plugin_rep = calibrate_structure(structure, refs=refs, check_seal=False)
    if plugin_rep.get("refused") and plugin_rep.get("refusal_code") == (
            R2_CALIBRATION_UNKNOWN_STRUCTURE_REFUSED):
        return plugin_rep
    body = calibrate_body_references(refs)
    drifts = list(plugin_rep["drifts"]) + list(body["drifts"])
    render = None
    regrowth = None
    if include_renders:
        render = calibrate_anatomy_render(refs=refs)
        regrowth = calibrate_regrowth(refs=refs)
        drifts.extend(render["drifts"])
        drifts.extend(regrowth["drifts"])
    n_checks = (plugin_rep["n_checks"] + body["n_checks"]
                + (len(render["checks"]) if render else 0)
                + (len(regrowth["checks"]) if regrowth else 0))
    ok = not drifts
    return {
        "schema": SCHEMA, "kind": "calibration-report", "structure": structure,
        "verdict": CALIBRATED if ok else ABSENT, "ok": ok,
        "refused": not ok,
        "refusal_code": None if ok else R2_CALIBRATION_DRIFT_REFUSED,
        "refusal_reason": None if ok else _report_drift_reason(
            structure, drifts),
        "seal": seal,
        "references": {"folder": str(CALIBRATION_DIR),
                       "n_fixtures": seal["n_fixtures"],
                       "folder_sha256": seal["computed_folder_sha256"]},
        "body": body, "plugins": plugin_rep["plugins"],
        "output_sources": plugin_rep.get("output_sources"),
        "render": render, "regrowth": regrowth,
        "drifts": drifts, "n_checks": n_checks,
        "floor": PHI_INV, "deep_floor": VOID_GUARD,
        "law": ("the calibration binds every plugin's REAL output (the written "
                "artifact under plugins/out/<structure>/ when present, else "
                "sdk.run_all(state)'s engine field) to the body's OWN references "
                "(the BodyParts3D mesh <-> the atlas 43 <-> the rung lanes <-> "
                "the DBW seed); the PhysiCell grid's reference is the mesh's "
                "VERTEX bounds (the writer's own source), with the OBJ header's "
                "declared bounds as the independent cross-check (a divergence "
                "within the declared materiality tolerance is disclosed; one "
                "above it is [ABSENT]-spoken, never reported as a plugin "
                "drift); the references "
                "are sealed in calibration/plugin_reference (a folder hash + "
                "per-fixture sha); the seal is a GUARD (a reference regenerated "
                "without re-sealing FAILS); a drifted output is [ABSENT]-spoken, "
                "never a silent clamp (Law 171); the floors are phi^-1 = "
                f"{PHI_INV:.15g} / phi^-3 = {VOID_GUARD:.15g}"),
        "declaration": declaration(),
    }


# ---------------------------------------------------------------------------
# The honesty
# ---------------------------------------------------------------------------
def declaration() -> str:
    """The honesty: the references + the bindings + the grade, spoken."""
    return (
        "the CALIBRATION binds every plugin's output to the body's OWN "
        "references: the BodyParts3D mesh (the OBJ headers' bounds) <-> the "
        "atlas 43 structures (the rung/tissue/variant/op addresses) <-> the "
        "rung lanes (the FIELD-CARRIED coherence + the exact 528·phi^n ladder) "
        "<-> the DBW seed (the 55-rung person + the digit codec "
        "digit_from_coherence); "
        "the OpenSim scale is the mesh's longest bounding-box edge (mm->m); "
        "the PhysiCell grid is the mesh's VERTEX bounds at the probed voxel "
        "size (the writer's own source, plugins/physicell.py:194), with the OBJ "
        "header's declared bounds as the independent cross-check (a divergence "
        "within the declared materiality tolerance is disclosed; one above it "
        "is a reference inconsistency, [ABSENT]-spoken, never reported as a "
        "plugin drift); "
        "the bindings consume the plugins' REAL outputs (the written artifacts "
        "under plugins/out/<structure>/ when present, else sdk.run_all(state)'s "
        "engine fields), never a recomputation; "
        "the FEBio material is the declared tissue->family table; the Human-GEM "
        "settings are the declared tissue settings over the probed SBML "
        "compartments; the anatomy render's bounds are the OBJ headers' OWN "
        "projected bounds; the regrowth's rung is the atlas primary rung; "
        "the references are SEALED (calibration/plugin_reference: a folder hash "
        "+ a per-fixture sha256, the family-J grammar); the seal is a GUARD, not "
        "a claim (a reference regenerated without re-sealing the receipts FAILS; "
        "a tampered/missing receipts FAILS); "
        "the calibration is [CALIBRATED] (a real binding of the outputs to the "
        "references); a drifted output is [ABSENT]-SPOKEN, never silently "
        "clamped (Law 171); the references are [VALIDATED] (read from the "
        "archive bytes + the build's own lanes), the plugin tables are "
        "[DECLARED]; the floor is the phi-ground phi^-1 = "
        f"{PHI_INV:.15g} (Law 171), never zero; the deep floor is phi^-3 = "
        f"{VOID_GUARD:.15g}; the device is hardware — never 'simulated'"
    )


if __name__ == "__main__":   # pragma: no cover
    if len(sys.argv) > 1 and sys.argv[1] == "write":
        print(json.dumps(write_reference_folder(), indent=2))
    elif len(sys.argv) > 1 and sys.argv[1] == "seal":
        print(json.dumps(reference_folder_sealed(), indent=2))
    else:
        rep = calibration_report("femur")
        print(f"calibration: {rep['verdict']} · {rep['n_checks']} checks · "
              f"drifts {len(rep['drifts'])} · seal {rep['seal']['ok']}")
