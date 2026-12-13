# plugins/tests/test_shared_state.py
# -*- coding: utf-8 -*-
"""The SHARED STATE record + its SCHEMA GUARD (the plan's §2, P1).

The contract (each claim carries its falsified-if):

 (a) the anatomy half of the record is the atlas's OWN — femur resolves to
     FMA9611, the meshes FJ3259/FJ3365 (BodyParts3D's own names "Left femur"/
     "Right femur"), rung 3, the healthy digit 8, tissue class "mineral" —
     FALSIFIED IF a field differs from the archive;
 (b) the layer is the declared render bucket (mineral -> bone) and the
     material class is the estate's rung->material table (rung 3 ->
     scaffold+joint) — FALSIFIED IF a layer is off {skin,muscle,bone,organ}
     or a material class is empty;
 (c) the record is DETERMINISTIC (two builds are equal; no wall-clock) —
     FALSIFIED IF two builds differ;
 (d) the schema guard PASSES a valid record and REFUSES a broken one —
     FALSIFIED IF a broken record passes or a valid one fails.

Every fixture is the build's own (the archive / the declared table); nothing
is invented.
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from phibed import PHI_INV
from plugins.shared_state import (
    ENGINE_FIELDS,
    LAYERS,
    R2_SHARED_STATE_NO_MATERIAL_REFUSED,
    SCHEMA,
    SharedState,
    build_shared_state,
    material_class_for,
    refusal,
    validate_shared_state,
)

#: femur's anatomy, read from the archive this session (the atlas's own).
FEMUR = {
    "structure": "femur",
    "concept_id": "FMA9611",
    "mesh_file_ids": ("FJ3259", "FJ3365"),
    "mesh_ref": ("Left femur", "Right femur"),
    "layer": "bone",
    "tissue_class": "mineral",
    "rung": 3,
    "digit": 8,
    "material_class": ("scaffold", "joint"),
}


@pytest.fixture(scope="module")
def state() -> SharedState:
    return build_shared_state("femur")


# (a) the atlas's own -------------------------------------------------------
def test_the_anatomy_fields_are_the_atlas_own(state):
    for field, expected in FEMUR.items():
        assert getattr(state, field) == expected, field


def test_the_schema_tag_and_the_floor(state):
    assert state.schema == SCHEMA
    assert state.floor == PHI_INV


def test_the_four_engine_fields_are_present(state):
    for field in ENGINE_FIELDS:
        assert isinstance(getattr(state, field), dict), field


# (b) the layer + the material class ---------------------------------------
def test_the_layer_is_a_render_bucket(state):
    assert state.layer in LAYERS


def test_the_material_class_is_the_estate_rung_table():
    assert material_class_for(3) == ("scaffold", "joint")
    assert material_class_for(0)  # the whole body: never empty


def test_the_layer_buckets_cover_every_tissue_class():
    from plugins.shared_state import LAYER_BY_TISSUE_CLASS
    from phibed.atlas.address_book import DECLARED_STRUCTURE_CLASSES

    seen = {row["tissue_class"] for row in DECLARED_STRUCTURE_CLASSES}
    assert seen <= set(LAYER_BY_TISSUE_CLASS), seen - set(LAYER_BY_TISSUE_CLASS)
    assert set(LAYER_BY_TISSUE_CLASS.values()) <= set(LAYERS)


# (c) deterministic ---------------------------------------------------------
def test_two_builds_are_equal(state):
    assert build_shared_state("femur") == state
    assert repr(build_shared_state("femur")) == repr(state)


# (d) the schema guard ------------------------------------------------------
def test_the_schema_guard_passes_a_valid_record(state):
    out = validate_shared_state(state)
    assert out["ok"] is True, out["problems"]


def test_the_guard_catches_a_bad_layer(state):
    out = validate_shared_state(replace(state, layer="jelly"))
    assert out["ok"] is False
    assert any("layer" in p for p in out["problems"])


def test_the_guard_catches_a_rung_off_the_ladder(state):
    out = validate_shared_state(replace(state, rung=10))
    assert out["ok"] is False
    assert any("rung" in p for p in out["problems"])


def test_the_guard_catches_a_zero_digit(state):
    out = validate_shared_state(replace(state, digit=0))
    assert out["ok"] is False
    assert any("digit" in p for p in out["problems"])


def test_the_guard_catches_an_empty_material_class(state):
    out = validate_shared_state(replace(state, material_class=()))
    assert out["ok"] is False
    assert any("material" in p for p in out["problems"])


def test_the_guard_catches_an_unnamed_structure(state):
    out = validate_shared_state(replace(state, structure=""))
    assert out["ok"] is False
    assert any("structure" in p for p in out["problems"])


def test_the_guard_catches_a_non_dict_engine_output(state):
    out = validate_shared_state(replace(state, febio="not a dict"))
    assert out["ok"] is False
    assert any("febio" in p for p in out["problems"])


def test_the_guard_catches_an_engine_output_that_is_neither(state):
    out = validate_shared_state(replace(state, physicell={"foo": 1}))
    assert out["ok"] is False
    assert any("physicell" in p for p in out["problems"])


def test_the_guard_catches_a_refusal_with_the_wrong_floor(state):
    bad = refusal("X", "reason", floor=0.0)
    out = validate_shared_state(replace(state, humangem=bad))
    assert out["ok"] is False
    assert any("floor" in p for p in out["problems"])


def test_the_guard_accepts_a_sealed_refusal(state):
    sealed = refusal("R2_PLUGIN_ENGINE_ABSENT", "the engine is absent")
    out = validate_shared_state(replace(state, febio=sealed))
    assert out["ok"] is True, out["problems"]


def test_the_no_material_refusal_is_sealed_as_data():
    out = refusal(R2_SHARED_STATE_NO_MATERIAL_REFUSED, "no material class")
    assert out["ok"] is False and out["refused"] is True
    assert out["floor"] == PHI_INV
