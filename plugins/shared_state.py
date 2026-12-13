# plugins/shared_state.py
# -*- coding: utf-8 -*-
"""The SHARED STATE record — ONE anatomy (BodyParts3D), four engine faces.

The plan (docs/2026-12-05-ANATOMY-UI-PLUGIN-PLAN.md §2): the anatomy is
BodyParts3D; each plugin is a *mapping + a writer*, not a second anatomy.  Every
plugin consumes the SAME named-structure mesh and emits into THIS one record,
so the UI reads one anatomy and the engines read one anatomy.

The record's anatomy half is the atlas's own (the BodyParts3D archive + the
declared address book).  The record's engine half is the four faces' outputs —
each either a REAL output or a SEALED refusal (never a fake result).

Deterministic: no wall-clock, no randomness, no network.  Two builds of the
same structure are equal.
"""
from __future__ import annotations

from dataclasses import dataclass

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.atlas.address_book import load_address_book
from phibed.meldoids.castes import DIVISION_ROLES, RUNG_MATERIALS

#: The exact constants (asserted; the module never binds a rounded copy — the
#: identity's rule: never ``phi_constants.C_CRIT``).
assert C_CRIT == 0.563263
assert C_TARGET == 0.95
assert F_BASE == 528.0
assert GAMMA == 0.0118
assert PHI == 1.618033988749895
assert PHI_INV == 0.6180339887498949
assert VOID_GUARD == PHI_INV ** 3

#: The record's schema tag (the format the UI + the engines read).
SCHEMA = "phibed/anatomy-shared-state-v1"

#: The render layers (the plan's §3 draw order; the UI's paint buckets).
LAYERS = ("skin", "muscle", "bone", "organ")

#: The tissue class -> the render layer (DECLARED; the atlas's tissue class is
#: the anatomy's own label, the layer is the render's draw bucket).
LAYER_BY_TISSUE_CLASS: dict[str, str] = {
    "mineral": "bone",
    "sensory": "skin",
    "molecular": "muscle",
    "cell": "organ",
    "rhythmic": "organ",
    "immune": "organ",
    "axonal": "organ",
    "regenerative": "organ",
    "fluid": "organ",
    "whole": "organ",
}

#: The per-concept layer overrides (DECLARED; a structure whose render bucket
#: is not its tissue class's default — the muscle structures).
LAYER_BY_CONCEPT: dict[str, str] = {
    "FMA5022": "muscle",   # muscle organ
    "FMA54640": "muscle",  # tongue (a muscle)
    "FMA13295": "muscle",  # diaphragm (a muscle)
}

#: The four engine-output fields (the faces write these).
ENGINE_FIELDS = ("febio", "opensim", "physicell", "humangem")

#: The refusal codes this module speaks.
R2_PLUGIN_ENGINE_ABSENT = "R2_PLUGIN_ENGINE_ABSENT"
R2_SHARED_STATE_NO_LAYER_REFUSED = "R2_SHARED_STATE_NO_LAYER_REFUSED"
R2_SHARED_STATE_NO_MATERIAL_REFUSED = "R2_SHARED_STATE_NO_MATERIAL_REFUSED"


def refusal(code: str, reason: str, **extra) -> dict:
    """The sealed-refusal envelope (every refusal carries the never-zero floor)."""
    out = {"ok": False, "refused": True, "refusal_code": code,
           "refusal_reason": reason, "floor": PHI_INV}
    out.update(extra)
    return out


def engine_absent(engine: str, reason: str, **extra) -> dict:
    """The sealed refusal for an engine that cannot run (never a fake result)."""
    return refusal(
        R2_PLUGIN_ENGINE_ABSENT,
        f"the {engine} engine cannot run here — the plugin's engine output is "
        f"a SEALED REFUSAL, never a fabricated result (Law 171): {reason}",
        **extra)


def material_class_for(rung: int) -> tuple[str, ...]:
    """The estate's rung -> material divisions (the rung's material class).

    The source is ``phibed.meldoids.castes.RUNG_MATERIALS`` (the compiler's
    declared shopping list).  Rung 0 (the whole body, the field's ground) is
    the union of every division — never empty.
    """
    if rung in RUNG_MATERIALS:
        return tuple(RUNG_MATERIALS[rung])
    if rung == 0:
        return tuple(DIVISION_ROLES)
    return ()


@dataclass(frozen=True)
class SharedState:
    """The ONE record the UI + the four engines read.

    The anatomy half (structure / concept_id / mesh_ref / mesh_file_ids /
    layer / tissue_class / rung / digit / material_class) is the atlas's own.
    The engine half (febio / opensim / physicell / humangem) is each face's
    real output or sealed refusal; an empty dict is a field the plugins have
    not run yet (the guard accepts it as pending).
    """

    structure: str
    concept_id: str
    mesh_ref: tuple[str, ...]
    mesh_file_ids: tuple[str, ...]
    layer: str
    tissue_class: str
    rung: int
    digit: int
    material_class: tuple[str, ...]
    febio: dict
    opensim: dict
    physicell: dict
    humangem: dict
    schema: str = SCHEMA
    floor: float = PHI_INV


def build_shared_state(structure: str, archive_dir=None):
    """The anatomy half of the record, from the atlas's own archive.

    Returns a :class:`SharedState`, or the atlas's SEALED refusal dict when the
    structure is unknown (never an invented anatomy).  The four engine fields
    start empty (pending); the SDK's ``run_all`` fills them.
    """
    book = load_address_book(archive_dir)
    addr = book.address_of(structure)
    if addr.get("refused"):
        return addr
    s = addr["structure"]
    meshes = [book.mesh_header(fid) for fid in s["file_ids"]]
    mesh_ref = tuple(m.name for m in meshes if m is not None and m.name)
    row = book.row(s["concept_id"]) or {}
    tissue_class = str(row.get("tissue_class", ""))
    layer = (LAYER_BY_CONCEPT.get(s["concept_id"])
             or LAYER_BY_TISSUE_CLASS.get(tissue_class))
    if layer is None:
        return refusal(
            R2_SHARED_STATE_NO_LAYER_REFUSED,
            f"the structure {s['concept_id']} ({s['name']!r}) carries the "
            f"tissue class {tissue_class!r}, which has NO declared render "
            f"layer — the layer is REFUSED (never a guessed bucket, Law 171)")
    material_class = material_class_for(int(addr["primary_rung"]))
    if not material_class:
        return refusal(
            R2_SHARED_STATE_NO_MATERIAL_REFUSED,
            f"the structure {s['concept_id']} ({s['name']!r}) sits on rung "
            f"{int(addr['primary_rung'])}, which has NO declared material "
            f"class — the material class is REFUSED (never a guessed table, "
            f"Law 171)")
    return SharedState(
        structure=s["name"],
        concept_id=s["concept_id"],
        mesh_ref=mesh_ref,
        mesh_file_ids=tuple(s["file_ids"]),
        layer=layer,
        tissue_class=tissue_class,
        rung=int(addr["primary_rung"]),
        digit=int(addr["digit"]),
        material_class=material_class,
        febio={}, opensim={}, physicell={}, humangem={},
    )


def validate_shared_state(state: SharedState) -> dict:
    """The SCHEMA GUARD — the record's shape, types, ranges, and seals.

    Returns ``{"ok": bool, "problems": [...], "floor": PHI_INV}``.  A record
    passes when every field is the right type, the layer is a render bucket,
    the rung is on the ladder (0..9), the digit is 1..9 (NO ZERO, Law 171),
    the material class is non-empty, and every engine field is either a REAL
    output or a SEALED refusal (an empty field is pending, not a failure).
    """
    problems: list[str] = []
    if not isinstance(state, SharedState):
        return {"ok": False, "problems": ["the record is not a SharedState"],
                "floor": PHI_INV}
    if state.schema != SCHEMA:
        problems.append(f"the schema {state.schema!r} is not {SCHEMA!r}")
    if state.floor != PHI_INV:
        problems.append(f"the floor {state.floor!r} is not φ⁻¹ = {PHI_INV!r}")
    if not state.structure:
        problems.append("the structure name is empty")
    if not state.mesh_ref:
        problems.append("the mesh ref is empty (no BodyParts3D mesh name)")
    if state.layer not in LAYERS:
        problems.append(f"the layer {state.layer!r} is not one of {LAYERS}")
    if state.rung not in range(0, 10):
        problems.append(f"the rung {state.rung!r} is off the body ladder 0..9")
    if state.digit not in range(1, 10):
        problems.append(f"the digit {state.digit!r} is outside 1..9 "
                        f"(no zero, Law 171)")
    if not state.material_class:
        problems.append("the material class is empty")
    for field in ENGINE_FIELDS:
        out = getattr(state, field)
        if not isinstance(out, dict):
            problems.append(f"the engine field {field!r} is not a dict")
            continue
        if not out:
            continue  # pending: the plugins have not run this face yet
        if out.get("refused"):
            if out.get("refusal_code") != R2_PLUGIN_ENGINE_ABSENT:
                problems.append(f"the engine field {field!r} carries the "
                                f"refusal code {out.get('refusal_code')!r}")
            if out.get("floor") != PHI_INV:
                problems.append(f"the engine field {field!r} refusal's floor "
                                f"is not φ⁻¹")
        elif out.get("ok") is not True:
            problems.append(f"the engine field {field!r} is neither a real "
                            f"output nor a sealed refusal")
    return {"ok": not problems, "problems": problems, "floor": PHI_INV}
