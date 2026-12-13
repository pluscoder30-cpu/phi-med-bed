# plugins/tests/test_roundtrip.py
# -*- coding: utf-8 -*-
"""The ONE STRUCTURE ROUND-TRIP, end to end (the plan's P1 proof).

femur (BodyParts3D -> the atlas's address -> the SharedState -> the four
plugin faces) is run through the SDK and asserted field by field:

  the anatomy half : name / concept / mesh ref / layer / tissue class /
                     rung / digit / material class
  the four faces   : each engine field is a REAL output or a SEALED refusal
                     (never a fabricated result)
  the guards       : the schema guard passes; the receipt is sealed + deterministic

FALSIFIED IF any field differs from the archive, any face fabricates, or the
schema guard fails.
"""
from __future__ import annotations

from phibed import PHI_INV
from plugins.sdk import round_trip_receipt, run_all
from plugins.shared_state import (
    ENGINE_FIELDS,
    R2_PLUGIN_ENGINE_ABSENT,
    validate_shared_state,
)

STRUCTURE = "femur"


def test_the_structure_round_trips_end_to_end():
    state = run_all(STRUCTURE)
    # the anatomy half
    assert state.structure == "femur"
    assert state.concept_id == "FMA9611"
    assert state.mesh_ref == ("Left femur", "Right femur")
    assert state.mesh_file_ids == ("FJ3259", "FJ3365")
    assert state.layer == "bone"
    assert state.tissue_class == "mineral"
    assert state.rung == 3
    assert state.digit == 8
    assert state.material_class == ("scaffold", "joint")
    # the OpenSim scale is the structure's own OBJ longest edge (mm -> m)
    assert state.opensim["scale_m"] == 0.466196
    # the four faces: each is a real output or ONE sealed refusal (unconditional)
    for field in ENGINE_FIELDS:
        out = getattr(state, field)
        assert out.get("ok") is True or (
            out.get("refusal_code") == R2_PLUGIN_ENGINE_ABSENT
            and out.get("floor") == PHI_INV), field
    # the schema guard
    assert validate_shared_state(state)["ok"] is True


def test_the_round_trip_receipt_is_the_proof():
    receipt = round_trip_receipt(STRUCTURE)
    assert receipt["structure"] == "femur"
    assert receipt["concept_id"] == "FMA9611"
    assert receipt["schema_ok"] is True
    assert receipt["floor"] == PHI_INV
    assert receipt["engine_fields"].keys() == set(ENGINE_FIELDS)
    for field, out in receipt["engine_fields"].items():
        assert out.get("ok") is True or (
            out.get("refusal_code") == R2_PLUGIN_ENGINE_ABSENT
            and out.get("floor") == PHI_INV), field
    assert receipt["deterministic"] is True
