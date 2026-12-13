# plugins/tests/test_sdk.py
# -*- coding: utf-8 -*-
"""The PLUGIN SDK — the base + the registry + the four faces (the plan's §2).

The contract (each claim carries its falsified-if):

 (a) the registry holds EXACTLY the four faces (febio, opensim, physicell,
     humangem) — FALSIFIED IF a face is missing or an extra face appears;
 (b) every face's ``run(structure)`` returns a SharedState carrying the
     atlas's own anatomy — FALSIFIED IF a face returns a non-record or a
     foreign anatomy;
 (c) ``run_all`` composes ONE record with all four engine fields, and the
     schema guard passes it — FALSIFIED IF a field is absent or the guard
     fails;
 (d) the base Plugin's default engine is ABSENT (a sealed refusal, never a
     fake result) — FALSIFIED IF the base fabricates an output;
 (e) the composition is DETERMINISTIC — FALSIFIED IF two runs differ.
"""
from __future__ import annotations

from phibed import PHI_INV
from plugins.sdk import Plugin, registry, run_all, round_trip_receipt
from plugins.shared_state import (
    ENGINE_FIELDS,
    R2_PLUGIN_ENGINE_ABSENT,
    SharedState,
    build_shared_state,
    validate_shared_state,
)


def test_the_registry_holds_exactly_the_four_faces():
    assert {p.name for p in registry()} == {
        "febio", "opensim", "physicell", "humangem"}


def test_every_face_carries_an_engine_identity():
    for p in registry():
        assert p.engine_name
        assert p.mapping_face().get("plugin") == p.name


def test_each_face_runs_a_structure_to_a_shared_state():
    for p in registry():
        state = p.run("femur")
        assert isinstance(state, SharedState), p.name
        assert state.concept_id == "FMA9611", p.name
        assert state.structure == "femur", p.name


def test_each_face_fills_its_own_engine_field_only():
    base = build_shared_state("femur")
    for p in registry():
        out = p.apply(base)
        for field in ENGINE_FIELDS:
            if field == p.output_field:
                assert getattr(out, field) != getattr(base, field), (p.name, field)
            else:
                assert getattr(out, field) == getattr(base, field), (p.name, field)


def test_apply_does_not_alias_the_engine_dicts():
    """The frozen record's seal is real: a new record shares no mutable engine
    dict with the old one, so an in-place edit cannot cross records."""
    base = build_shared_state("femur")
    for p in registry():
        out = p.apply(base)
        for field in ENGINE_FIELDS:
            assert getattr(out, field) is not getattr(base, field), (p.name, field)
        getattr(out, p.output_field)["_injected"] = True
        assert "_injected" not in getattr(base, p.output_field), p.name


def test_run_all_composes_one_record_with_the_four_faces():
    state = run_all("femur")
    assert isinstance(state, SharedState)
    for field in ENGINE_FIELDS:
        assert isinstance(getattr(state, field), dict), field
    out = validate_shared_state(state)
    assert out["ok"] is True, out["problems"]


def test_the_base_plugin_is_absent_by_default():
    out = Plugin().run_engine(build_shared_state("femur"))
    assert out["ok"] is False
    assert out["refused"] is True
    assert out["refusal_code"] == R2_PLUGIN_ENGINE_ABSENT
    assert out["floor"] == PHI_INV


def test_the_composition_is_deterministic():
    assert run_all("femur") == run_all("femur")


def test_the_round_trip_receipt_is_deterministic_and_sealed():
    a = round_trip_receipt("femur")
    b = round_trip_receipt("femur")
    assert a == b
    assert a["structure"] == "femur"
    assert a["schema_ok"] is True
    assert a["floor"] == PHI_INV
    assert set(a["engine_fields"]) == set(ENGINE_FIELDS)
