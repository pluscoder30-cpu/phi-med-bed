# phibed/atlas/tests/test_calibration.py
# -*- coding: utf-8 -*-
"""THE CALIBRATION — the proving tests (the plan's P4a, §4.1).

The contract (each claim carries its falsified-if):

 (a) the calibration's REFERENCES are SEALED — the ``calibration/plugin_reference``
     folder's ``receipts.json`` carries the per-fixture sha256 + the folder hash,
     and the seal guard re-builds the tree FRESH and compares — FALSIFIED IF the
     committed seal does not match a fresh build, a fixture is missing, or the
     tree is not deterministic;
 (b) the seal guard is a GUARD, not a claim — a reference regenerated without
     re-sealing the receipts FAILS, a tampered receipts FAILS, a missing receipts
     FAILS — FALSIFIED IF any of those passes;
 (c) every plugin's output is BOUND to the body's own references: the OpenSim
     scale to the mesh bounds, the PhysiCell voxel plan to the mesh extent, the
     FEBio material to the tissue class, the Human-GEM settings to the tissue
     class — FALSIFIED IF a plugin output disagrees with the reference;
 (d) the anatomy render's bounds are bound to the OBJ headers — FALSIFIED IF a
     rendered structure's projected bounds differ from its header's;
 (e) the regrowth's rung is bound to the atlas — FALSIFIED IF a growth row's
     rung differs from its structure's atlas primary rung;
 (f) a DRIFTED output FAILS the guard with a SEALED REFUSAL and is
     ``[ABSENT]``-SPOKEN — never silently clamped to the reference —
     FALSIFIED IF a drift passes, is clamped, or is dressed as a real output;
 (g) the calibration is ``[CALIBRATED]`` and carries NO wall-clock/random field
     — FALSIFIED IF the verdict is not ``[CALIBRATED]`` on the sealed build or a
     payload key names a clock/random source;
 (h) the header<->vertex cross-check is MATERIALITY-scaled: a divergence within
     the declared tolerance (a fraction of the mesh extent) is DISCLOSED and
     the plugin stays ``[CALIBRATED]``; one ABOVE it is a REFERENCE
     inconsistency, ``[ABSENT]``-spoken — FALSIFIED IF an immaterial divergence
     fails or a material one passes;
 (i) a writer-refused engine output is ``[ABSENT]``-SPOKEN with its refusal
     reason, never a drift — FALSIFIED IF a sealed refusal fabricates a drift.

Every fixture is the build's own (the archive / the address book / the rung lane
/ the DBW seed / the plugin tables / the render + regrowth payloads); nothing is
invented.
"""
from __future__ import annotations

import json
import math
import shutil

import pytest

from phibed import PHI_INV, VOID_GUARD
from phibed.atlas import address_book as ab
from phibed.atlas import anatomy_render as ar
from phibed.atlas import calibration as cal
from phibed.atlas import regrowth_render as rr
from plugins.shared_state import build_shared_state


# ---------------------------------------------------------------------------
# The fixtures (the build's own)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def book():
    return ab.load_address_book()


@pytest.fixture(scope="module")
def refs():
    """The calibration's reference tree (one deterministic build)."""
    return cal._reference_tree_impl()


@pytest.fixture(scope="module")
def render_payload(book):
    """The P3a render payload (the cacheable artefact when it is valid)."""
    art = ar.DEFAULT_ARTIFACT
    if art.exists():
        try:
            cached = json.loads(art.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cached = None
        if (isinstance(cached, dict) and cached.get("schema") == ar.SCHEMA
                and cached.get("render_sha256") == ar.payload_sha256(cached)):
            return cached
    return ar.render(atlas=book)


@pytest.fixture(scope="module")
def regrowth_payload(render_payload):
    """The P3c regrowth payload (the cacheable artefact when it is valid)."""
    art = rr.DEFAULT_ARTIFACT
    if art.exists():
        try:
            cached = json.loads(art.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cached = None
        if (isinstance(cached, dict) and cached.get("schema") == rr.SCHEMA
                and cached.get("regrowth_sha256") == rr.payload_sha256(cached)):
            return cached
    return rr.build_regrowth(render_payload=render_payload,
                             paint_rows=rr.default_growth_rows())


def _perturb(copy, mutate):
    """A deep-copied reference tree with one mutation applied."""
    bad = json.loads(json.dumps(copy))
    mutate(bad)
    return bad


# ---------------------------------------------------------------------------
# (a) the references are sealed
# ---------------------------------------------------------------------------
def test_the_reference_folder_is_sealed():
    seal = cal.reference_folder_sealed()
    assert seal["ok"] is True, seal
    assert seal["missing"] is False
    assert seal["mismatches"] == []
    assert seal["n_fixtures"] == 5
    assert seal["computed_folder_sha256"] == seal["committed_folder_sha256"]
    assert seal["computed_folder_sha256"]


def test_the_reference_folder_is_deterministic():
    det = cal.reference_folder_deterministic()
    assert det["ok"] is True, det
    assert det["first_build_sha256"] == det["second_build_sha256"]


def test_the_receipts_seal_every_fixture(refs):
    receipts = json.loads(cal.RECEIPTS_PATH.read_text(encoding="utf-8"))
    sealed = {r["file"]: r["sha256"] for r in receipts["receipts"]}
    assert len(sealed) == 5
    for name, sha in sealed.items():
        assert cal._canonical_sha(refs[name]) == sha, name
    assert receipts["folder_sha256"] == cal._canonical_sha(
        {k: v for k, v in refs.items() if k != "receipts.json"})


# ---------------------------------------------------------------------------
# (b) the seal guard is a guard, not a claim (the falsifiers)
# ---------------------------------------------------------------------------
def test_a_regenerated_reference_fails_the_seal_guard(monkeypatch):
    """A reference regenerated WITHOUT re-sealing the receipts FAILS (the
    family-J staleness the seal exists to catch)."""
    original = cal._mesh_reference

    def perturbed(book):
        d = original(book)
        d["structures"]["FMA9611"]["bounds_mm"][1][0] += 1.0
        return d

    monkeypatch.setattr(cal, "_mesh_reference", perturbed)
    seal = cal.reference_folder_sealed()
    assert seal["ok"] is False
    assert seal["mismatches"]


def test_a_tampered_receipts_fails_the_seal_guard(tmp_path):
    receipts = json.loads(cal.RECEIPTS_PATH.read_text(encoding="utf-8"))
    receipts["folder_sha256"] = "0" * 64
    p = tmp_path / "receipts.json"
    p.write_text(json.dumps(receipts), encoding="utf-8")
    seal = cal.reference_folder_sealed(p)
    assert seal["ok"] is False
    assert seal["mismatches"]


def test_a_missing_receipts_fails_the_seal_guard(tmp_path):
    seal = cal.reference_folder_sealed(tmp_path / "absent.json")
    assert seal["ok"] is False
    assert seal["missing"] is True


# ---------------------------------------------------------------------------
# (c) the references carry the body's own anchors
# ---------------------------------------------------------------------------
def test_the_mesh_reference_carries_the_archive_and_the_43(book, refs):
    mesh = refs["mesh_reference.json"]
    assert mesh["archive"]["distinct_fj"] == 2234
    assert mesh["archive"]["isa_only_fj"] == 976
    assert mesh["archive"]["partof_subset_of_isa"] is True
    assert len(mesh["structures"]) == 43
    femur = mesh["structures"]["FMA9611"]
    assert femur["name"] == "femur"
    assert femur["bounds_mm"] == [[-150.134, -112.276, 368.056],
                                  [150.237, -49.4822, 834.252]]
    assert femur["projected_bounds_mm"] == [[-150.134, 368.056],
                                            [150.237, 834.252]]


def test_the_atlas_reference_carries_the_43_addresses(refs):
    atlas = refs["atlas_reference.json"]
    assert atlas["n_structures"] == 43
    assert atlas["by_rung"]["3"] == 10
    by_concept = {a["concept_id"]: a for a in atlas["addresses"]}
    assert by_concept["FMA9611"]["primary_rung"] == 3
    assert by_concept["FMA9611"]["tissue_class"] == "mineral"
    assert by_concept["FMA7088"]["primary_rung"] == 5
    # the invariant is conserved on every address
    assert atlas["invariant_max_dev"] <= 1e-9 * atlas["invariant_hz"]


def test_the_rung_lane_reference_carries_the_ten_body_rungs(refs):
    lane = refs["rung_lane_reference.json"]
    assert lane["n_body_rungs"] == 10
    assert lane["floors"]["ground"] == PHI_INV
    assert lane["floors"]["deep_floor"] == VOID_GUARD
    cohs = [r["coherence"] for r in lane["body_lane"]]
    assert min(cohs) >= PHI_INV
    assert min(cohs) > VOID_GUARD


def test_the_dbw_seed_reference_carries_the_55_rungs_and_the_codec(refs):
    seed = refs["dbw_seed_reference.json"]
    assert seed["person"]["n_rungs"] == 55
    assert seed["person"]["n_octaves"] == 6
    assert seed["digit_codec_ok"] is True
    assert len(seed["person"]["dbw"]) == 55
    assert seed["person"]["person_id"] == "PHIBED-5E23C41F0097"


# ---------------------------------------------------------------------------
# (c) every plugin output is bound to the references
# ---------------------------------------------------------------------------
def test_the_femur_calibrates():
    rep = cal.calibrate_structure("femur")
    assert rep["ok"] is True, rep
    assert rep["verdict"] == cal.CALIBRATED
    assert rep["refused"] is False
    assert rep["drifts"] == []
    assert set(rep["plugins"]) == set(cal.PLUGINS)
    for name, res in rep["plugins"].items():
        assert res["ok"] is True, (name, res)
        assert res["verdict"] == cal.CALIBRATED


@pytest.mark.parametrize("structure", ["femur", "Tongue"])
def test_every_sample_structure_calibrates(structure):
    """The sample structures that carry the plugins' WRITTEN artifacts (the
    honest real outputs).  The engine fallback is REAL but the FEBio writer's
    tessellation is infeasible for a 60k-vertex mesh (the heart), so the samples
    are the artifact-bearing structures — never a recomputation."""
    rep = cal.calibrate_structure(structure)
    assert rep["verdict"] == cal.CALIBRATED, rep["drifts"]


def test_the_opensim_scale_is_bound_to_the_mesh_bounds(refs):
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["opensim"]
    res = cal.calibrate_output("opensim", out, "femur", refs=refs)
    assert res["ok"] is True, res
    # the bound is the mesh's longest edge (mm -> m)
    b = refs["mesh_reference.json"]["structures"]["FMA9611"]["bounds_mm"]
    longest = max(abs(b[1][i] - b[0][i]) for i in range(3)) / 1000.0
    assert out["scale_m"] == round(longest, 6)


def test_the_physicell_voxel_plan_is_bound_to_the_mesh_extent(refs):
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["physicell"]
    res = cal.calibrate_output("physicell", out, "femur", refs=refs)
    assert res["ok"] is True, res
    # the reference is the mesh's OWN VERTEX bounds (the writer's own source)
    b = cal._vertex_bounds(tuple(state.mesh_file_ids))
    vs = refs["plugin_tables.json"]["physicell"]["voxel_size_um"]
    dims = tuple(max(1, math.ceil((b[1][i] - b[0][i]) * 1000.0 / vs))
                 for i in range(3))
    assert out["voxel_grid"]["dims"] == dims


def test_the_feBio_material_is_bound_to_the_tissue_class(refs):
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["febio"]
    res = cal.calibrate_output("febio", out, "femur", refs=refs)
    assert res["ok"] is True, res
    assert out["material"] == "Mooney-Rivlin"   # mineral -> Mooney-Rivlin


def test_the_humangem_settings_are_bound_to_the_tissue_class(refs):
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["humangem"]
    res = cal.calibrate_output("humangem", out, "femur", refs=refs)
    assert res["ok"] is True, res
    assert out["settings"] == {"compartment": "c", "gene_set": "genome-scale"}


# ---------------------------------------------------------------------------
# (f) a drifted output fails with a sealed refusal (never a clamp)
# ---------------------------------------------------------------------------
def test_a_drifted_opensim_scale_fails(refs):
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["opensim"]
    # perturb the LONGEST edge (z) so the scale itself drifts
    bad = _perturb(refs, lambda d: d["mesh_reference.json"]["structures"]
                   ["FMA9611"]["bounds_mm"].__getitem__(1).__setitem__(
                       2, d["mesh_reference.json"]["structures"]["FMA9611"]
                       ["bounds_mm"][1][2] + 1.0))
    res = cal.calibrate_output("opensim", out, "femur", refs=bad)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT
    assert res["drifts"]
    # the drifted output is [ABSENT]-SPOKEN, never silently clamped: the
    # speaker says the drift, it does not replace the output with the reference
    assert res["output_spoken"] == cal.ABSENT
    assert res["drifts"][0]["actual"] == out["scale_m"]


def test_a_drifted_material_table_fails(refs):
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["febio"]
    bad = _perturb(refs, lambda d: d["plugin_tables.json"]["febio"]
                   ["material_by_tissue_class"].__setitem__(
                       "mineral", "isotropic elastic"))
    res = cal.calibrate_output("febio", out, "femur", refs=bad)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT
    assert res["output_spoken"] == cal.ABSENT


def test_a_drifted_physicell_voxel_size_fails(refs):
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["physicell"]
    bad = _perturb(refs, lambda d: d["plugin_tables.json"]["physicell"]
                   .__setitem__("voxel_size_um", 40.0))
    res = cal.calibrate_output("physicell", out, "femur", refs=bad)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT


def test_a_drifted_REAL_physicell_grid_fails(refs):
    """The missing falsifier: a drift in the REAL PhysiCell grid (the writer's
    own artifact output) fails the guard with a SEALED REFUSAL — the actual
    value is SPOKEN, never clamped to the reference."""
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["physicell"]
    bad = json.loads(json.dumps(out))
    bad["voxel_grid"]["dims"] = list(bad["voxel_grid"]["dims"])
    bad["voxel_grid"]["dims"][0] += 1
    res = cal.calibrate_output("physicell", bad, "femur", refs=refs)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT
    assert res["output_spoken"] == cal.ABSENT
    assert res["refusal_code"] == cal.R2_CALIBRATION_DRIFT_REFUSED
    assert res["drifts"]
    assert res["drifts"][0]["actual"] == bad["voxel_grid"]["dims"]


def test_a_drifted_REAL_opensim_scale_fails(refs):
    """A drift in the REAL OpenSim scale (the written artifact's own value)
    fails the guard with a SEALED REFUSAL — never clamped."""
    state = build_shared_state("femur")
    out = cal._real_outputs(state)["opensim"]
    bad = json.loads(json.dumps(out))
    bad["scale_m"] = round(float(bad["scale_m"]) + 0.001, 6)
    res = cal.calibrate_output("opensim", bad, "femur", refs=refs)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT
    assert res["output_spoken"] == cal.ABSENT
    assert res["refusal_code"] == cal.R2_CALIBRATION_DRIFT_REFUSED
    assert res["drifts"]
    assert res["drifts"][0]["actual"] == bad["scale_m"]


def test_the_header_vertex_cross_check_discloses_an_immaterial_divergence(refs):
    """FALSIFIER (b): the header<->vertex divergence is DISCLOSED, not a
    false-positive drift.  The grid is bound to the mesh's OWN vertex bounds;
    the OBJ header's declared bounds are the independent cross-check, and a
    divergence within the declared materiality tolerance (a fraction of the
    mesh extent) leaves the plugin [CALIBRATED] with the header bounds, the
    vertex bounds and the delta SPOKEN."""
    from plugins import physicell

    structure = "nerve"
    state = build_shared_state(structure)
    vertex = cal._vertex_bounds(tuple(state.mesh_file_ids))
    out = {"structure": structure, "concept_id": state.concept_id,
           "voxel_size_um": physicell.VOXEL_SIZE_UM,
           "voxel_grid": physicell.voxel_grid(vertex),
           "source": "engine", "writer_refused": False}
    res = cal.calibrate_output("physicell", out, structure, refs=refs)
    assert res["ok"] is True, res["drifts"]
    assert res["verdict"] == cal.CALIBRATED
    cross = [c for c in res["checks"]
             if c["check"] == "header_bounds_cross_check"]
    assert cross and cross[0]["ok"] is True, res["checks"]
    # the divergence is DISCLOSED: the header bounds, the vertex bounds, delta
    assert cross[0]["delta_mm"] > 0.0
    assert cross[0]["materiality_tolerance_mm"] > cross[0]["delta_mm"]
    assert cross[0]["extent_mm"] > 0.0
    assert cross[0]["expected"] == (
        refs["mesh_reference.json"]["structures"]["FMA65132"]["bounds_mm"])
    assert cross[0]["actual"] == [list(vertex[0]), list(vertex[1])]
    assert cross[0]["header_bounds_mm"] == cross[0]["expected"]
    assert cross[0]["vertex_bounds_mm"] == cross[0]["actual"]


def test_a_material_header_vertex_divergence_fails(refs):
    """FALSIFIER (a): a header<->vertex divergence ABOVE the declared
    materiality tolerance is a REAL reference inconsistency — [ABSENT]-spoken,
    and the reason says the REFERENCES are inconsistent (never 'the plugin
    output drifts')."""
    from plugins import physicell

    structure = "nerve"
    state = build_shared_state(structure)
    vertex = cal._vertex_bounds(tuple(state.mesh_file_ids))
    out = {"structure": structure, "concept_id": state.concept_id,
           "voxel_size_um": physicell.VOXEL_SIZE_UM,
           "voxel_grid": physicell.voxel_grid(vertex),
           "source": "engine", "writer_refused": False}
    bad = _perturb(refs, lambda d: d["mesh_reference.json"]["structures"]
                   ["FMA65132"]["bounds_mm"][1].__setitem__(
                       0, d["mesh_reference.json"]["structures"]["FMA65132"]
                       ["bounds_mm"][1][0] + 5.0))
    res = cal.calibrate_output("physicell", out, structure, refs=bad)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT
    assert res["output_spoken"] == cal.ABSENT
    assert res["refusal_code"] == cal.R2_CALIBRATION_DRIFT_REFUSED
    cross = [d for d in res["drifts"]
             if d["check"] == "header_bounds_cross_check"]
    assert cross, res["drifts"]
    assert cross[0]["delta_mm"] > cross[0]["materiality_tolerance_mm"]
    # a REFERENCE inconsistency is never reported as a plugin-output drift
    assert "references are INCONSISTENT" in res["refusal_reason"]
    assert "output drifts" not in res["refusal_reason"]


def test_a_writer_refused_engine_output_is_absent_spoken_never_a_drift():
    """FALSIFIER (c): a writer-refused engine output (the FEBio writer's sealed
    refusal carries no material parameters/spec) is [ABSENT]-SPOKEN with the
    refusal reason — never a fabricated drift."""
    state = build_shared_state("nerve")
    out = cal._engine_outputs(state)["febio"]
    assert out["writer_refused"] is True
    assert out["material_parameters"] is None and out["spec_version"] is None
    res = cal.calibrate_output("febio", out, "nerve")
    assert res["verdict"] == cal.ABSENT
    assert res["output_spoken"] == cal.ABSENT
    assert res["drifts"] == []
    assert res["refusal_reason"]
    assert "REFUSAL" in res["note"]


def test_a_partial_product_humangem_writer_refusal_is_absent_spoken_never_a_drift(
        monkeypatch):
    """FALSIFIER: a writer-refused Human-GEM output that carries its settings +
    counts but NOT its compartment name is [ABSENT]-SPOKEN with NO drift.

    The module's rule: a sealed writer refusal is DATA, never a drift.  The
    partial product (settings + counts present, compartment_name absent) must
    NOT be classified product-bearing — otherwise the calibration fabricates a
    ``compartment_name`` drift (actual=None expected=Cytosol).
    """
    from plugins import humangem

    monkeypatch.setattr(humangem, "_MODEL_CACHE", None)

    def _refused_parse():
        raise ValueError("the Human-GEM SBML parse is forced to fail here")

    monkeypatch.setattr(humangem, "parse_model", _refused_parse)
    state = build_shared_state("femur")
    out = cal._engine_outputs(state)["humangem"]
    assert out["writer_refused"] is True
    # the PARTIAL product: settings + counts present, compartment_name absent
    assert out["settings"] is not None
    assert out["counts"] is not None
    assert out["compartment_name"] is None
    assert cal._output_carries_product("humangem", out) is False
    res = cal.calibrate_output("humangem", out, "femur")
    assert res["verdict"] == cal.ABSENT
    assert res["output_spoken"] == cal.ABSENT
    assert res["drifts"] == []
    assert res["refusal_reason"]
    assert "REFUSAL" in res["note"]


def test_a_space_named_atlas_structure_calibrates_without_raising():
    """FALSIFIER: an atlas structure whose OWN display name carries a space
    ('Left testis') calibrates to a VERDICT — never a crash.

    The OpenSim writer names its model ``f"{structure}_model"``; the space makes
    its ``addBody`` raise AND corrupt the native OpenSim heap, so the face is
    never invoked with that name — its absence is SPOKEN and the other faces
    still calibrate.
    """
    rep = cal.calibrate_structure("left testis")
    assert rep["verdict"] in (cal.CALIBRATED, cal.ABSENT)
    assert set(rep["plugins"]) == set(cal.PLUGINS)
    opensim = rep["plugins"]["opensim"]
    assert opensim["verdict"] == cal.ABSENT
    assert opensim["output_spoken"] == cal.ABSENT
    assert opensim["drifts"] == []
    assert "OpenSim model name" in opensim["refusal_reason"]
    # the OpenSim fault does NOT take the other faces down
    for name in ("febio", "physicell", "humangem"):
        assert rep["plugins"][name]["verdict"] == cal.CALIBRATED, (
            name, rep["plugins"][name])


def test_a_tampered_reference_folder_fails_the_calibration(monkeypatch,
                                                           tmp_path):
    receipts = json.loads(cal.RECEIPTS_PATH.read_text(encoding="utf-8"))
    receipts["folder_sha256"] = "0" * 64
    p = tmp_path / "receipts.json"
    p.write_text(json.dumps(receipts), encoding="utf-8")
    monkeypatch.setattr(cal, "RECEIPTS_PATH", p)
    rep = cal.calibration_report("femur")
    assert rep["refused"] is True
    assert rep["refusal_code"] == cal.R2_CALIBRATION_REFERENCE_UNSEALED
    assert rep["verdict"] == cal.ABSENT
    assert rep["floor"] == PHI_INV


def test_an_unknown_structure_is_refused_as_data():
    rep = cal.calibrate_structure("the left femur of a giraffe")
    assert rep["refused"] is True
    assert rep["refusal_code"] == cal.R2_CALIBRATION_UNKNOWN_STRUCTURE_REFUSED
    assert rep["verdict"] == cal.ABSENT


# ---------------------------------------------------------------------------
# (d) the render bounds are bound to the OBJ headers
# ---------------------------------------------------------------------------
def test_the_render_bounds_are_bound_to_the_obj_headers(refs, render_payload):
    res = cal.calibrate_anatomy_render(render_payload, refs=refs)
    assert res["ok"] is True, res["drifts"][:4]
    assert res["verdict"] == cal.CALIBRATED
    assert res["n_structures"] == render_payload["n_structures"]


def test_a_drifted_render_bound_fails(refs, render_payload):
    payload = json.loads(json.dumps(render_payload))
    payload["structures"][0]["bounds_mm"][1][0] += 1.0
    res = cal.calibrate_anatomy_render(payload, refs=refs)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT
    assert res["drifts"]


# ---------------------------------------------------------------------------
# (e) the regrowth rung is bound to the atlas
# ---------------------------------------------------------------------------
def test_the_regrowth_rung_is_bound_to_the_atlas(refs, regrowth_payload):
    res = cal.calibrate_regrowth(regrowth_payload, refs=refs)
    assert res["ok"] is True, res["drifts"][:4]
    assert res["verdict"] == cal.CALIBRATED
    assert res["n_structures"] == regrowth_payload["growth"]["n_structures"]


def test_a_drifted_regrowth_rung_fails(refs, regrowth_payload):
    payload = json.loads(json.dumps(regrowth_payload))
    payload["growth"]["structures"][0]["rung"] = 9
    res = cal.calibrate_regrowth(payload, refs=refs)
    assert res["ok"] is False
    assert res["verdict"] == cal.ABSENT
    assert res["drifts"]


# ---------------------------------------------------------------------------
# the full report + the honesty
# ---------------------------------------------------------------------------
def test_the_full_report_is_calibrated():
    rep = cal.calibration_report("femur")
    assert rep["schema"] == cal.SCHEMA
    assert rep["verdict"] == cal.CALIBRATED
    assert rep["ok"] is True
    assert rep["refused"] is False
    assert rep["floor"] == PHI_INV
    assert rep["seal"]["ok"] is True
    assert set(rep["plugins"]) == set(cal.PLUGINS)
    assert rep["render"]["ok"] is True
    assert rep["regrowth"]["ok"] is True


def test_the_report_carries_no_clock_or_random_field():
    rep = cal.calibration_report("femur")
    blob = json.dumps(rep, sort_keys=True, default=str).lower()
    for banned in ("wall_clock", "wallclock", "timestamp", "time_ns",
                   "random", "uuid", "datetime.now", "time.time"):
        assert banned not in blob, banned
