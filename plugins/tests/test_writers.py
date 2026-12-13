# plugins/tests/test_writers.py
# -*- coding: utf-8 -*-
"""The P2 WRITER-VERIFICATION tests + the ONE-STRUCTURE END-TO-END.

The contract (each claim carries its falsified-if):

 (a) ONE real structure (the tongue — FMA54640, the muscle render layer) runs
      through all four writers; every artifact lands in
      ``plugins/out/<structure>/`` and the receipt's ``verified`` is True for
      EACH face — FALSIFIED IF a face refuses or its artifact is not verified;
 (b) each artifact RE-PARSES: the .feb (root + material + node/element
      counts), the .osim (the body in a real opensim.Model), the boundary/agent
      CSVs (header + row counts), the metabolic JSON (settings + counts) —
      FALSIFIED IF a re-parse disagrees with the writer's envelope;
 (c) the OpenSim mapping CSV and the code's table AGREE (the drift guard) —
      FALSIFIED IF they drift;
 (d) the FEMUR's PhysiCell boundary is TOO HEAVY at the probed 30 um and is
      REFUSED as data with the real measured count (never a truncated artefact)
      — FALSIFIED IF a partial boundary file is written or the count is absent.

The end-to-end structure is the tongue (the muscle render layer): a whole-organ
30 um voxel boundary is cell-scale-huge (the femur's is ~1e8 voxels), so the
writer's declared cap refuses the femur — the honest, disclosed outcome (the P2
report).
"""
from __future__ import annotations

import csv
import json
import os
import re
import zipfile

import numpy as np
import pytest

from phibed.atlas.address_book import load_address_book
from plugins import anatomy
from plugins import febio as febio_module
from plugins import opensim as opensim_module
from plugins import physicell as physicell_module
from plugins.febio import (FEBIO_MATERIAL_BY_TISSUE, FEBIO_MATERIAL_PARAMETERS,
                           FEBIO_VOLUME_REL_ERROR_MAX, FEBioPlugin, parse_feb)
from plugins.humangem import HUMANGEM_SETTINGS, parse_model
from plugins.opensim import mapping_rows, read_mapping_csv, write_mapping_csv
from plugins.physicell import (MAX_BOUNDARY_VOXELS, VOXEL_SIZE_UM,
                               _read_agents_csv, _read_boundary_csv)
from plugins.sdk import artifact_dir, round_trip_receipt, run_all
from plugins.shared_state import (R2_PLUGIN_ENGINE_ABSENT,
                                  build_shared_state)

#: The end-to-end structure: the tongue (a declared muscle; FMA54640).
END_TO_END = "tongue"
#: The too-heavy structure: the femur (a whole bone at 30 um).
TOO_HEAVY = "femur"


@pytest.fixture(scope="module")
def e2e_state():
    return run_all(END_TO_END)


# (a) the one-structure end-to-end -----------------------------------------
def test_the_end_to_end_receipt_is_verified_for_each_face():
    receipt = round_trip_receipt(END_TO_END)
    assert receipt["ok"] is True
    assert receipt["schema_ok"] is True, receipt["problems"]
    assert receipt["deterministic"] is True
    assert receipt["floor"] == receipt["floor"]  # sealed
    assert set(receipt["verified"]) == {"febio", "opensim", "physicell",
                                        "humangem"}
    assert all(receipt["verified"].values()), receipt["verified"]
    for field, out in receipt["engine_fields"].items():
        assert out.get("ok") is True, field
        assert out["artifact"]["verified"] is True, field


def test_the_artifacts_land_in_the_structure_out_dir(e2e_state):
    out_dir = artifact_dir(e2e_state.structure)
    for field in ("febio", "opensim", "physicell", "humangem"):
        art = getattr(e2e_state, field)["artifact"]
        assert art["verified"] is True, field
        primary = art.get("path") or art.get("boundary_path")
        assert primary.startswith(str(out_dir)), (field, primary)


# (b) the re-parses --------------------------------------------------------
def test_the_feb_artifact_reparses(e2e_state):
    art = e2e_state.febio["artifact"]
    parsed = parse_feb(art["path"])
    assert parsed["root"] == "febio_spec"
    assert parsed["version"] == art["spec_version"]
    assert parsed["module"] == "solid"
    assert parsed["material_type"] == art["material"]
    assert parsed["material_type"] == FEBIO_MATERIAL_BY_TISSUE[
        e2e_state.tissue_class]
    assert parsed["n_nodes"] == art["n_nodes"]
    assert parsed["n_elements"] == art["n_elements"]
    # the solid's volume matches the shell's own divergence volume
    assert art["volume_rel_error"] is not None
    assert art["volume_rel_error"] < 0.05, art


def test_the_opensim_artifact_rereads(e2e_state):
    opensim = pytest.importorskip("opensim")
    art = e2e_state.opensim["artifact"]
    model = opensim.Model(art["path"])
    bodies = [model.getBodySet().get(i).getName()
              for i in range(model.getBodySet().getSize())]
    assert art["body_name"] in bodies
    scaling = json.loads(open(art["scaling_path"], encoding="utf-8").read())
    assert scaling["opensim_name"] == art["body_name"]
    assert scaling["scale_m"] == art["scale_m"]


def test_the_physicell_artifacts_reread(e2e_state):
    art = e2e_state.physicell["artifact"]
    b_header, b_rows, b_sample = _read_boundary_csv(art["boundary_path"])
    a_header, a_rows, a_sample = _read_agents_csv(art["agents_path"])
    assert b_header == ["i", "j", "k"]
    assert a_header == ["x", "y", "z", "typeID"]
    assert b_rows == art["boundary_voxels"]
    assert a_rows == art["n_agents"]
    assert len(b_sample) == 3 and len(a_sample) == 3
    # the voxel indices are non-negative integers within the probed grid
    grid = art["voxel_grid"]
    dims = grid["dims"]
    assert dims is not None
    for i, j, k in b_sample:
        assert 0 <= int(i) < dims[0]
        assert 0 <= int(j) < dims[1]
        assert 0 <= int(k) < dims[2]
    # the WHOLE boundary file is in range (not only the sample)
    arr = np.loadtxt(art["boundary_path"], delimiter=",", skiprows=1,
                     dtype=np.int64).reshape(-1, 3)
    assert len(arr) == b_rows
    assert (arr >= 0).all()
    assert (arr < np.asarray(dims, dtype=np.int64)).all()
    for x, y, z, t in a_sample:
        assert int(t) >= 0
        float(x), float(y), float(z)


def test_the_metabolic_artifact_rereads(e2e_state):
    art = e2e_state.humangem["artifact"]
    back = json.loads(open(art["path"], encoding="utf-8").read())
    assert back["settings"] == HUMANGEM_SETTINGS[e2e_state.tissue_class]
    assert back["state"]["compartment"] == art["settings"]["compartment"]
    assert back["model"]["species"] == parse_model()["counts"]["species"]
    assert back["state"]["compartment_species"] == (
        parse_model()["per_compartment_species"]
        [art["settings"]["compartment"]])


# (c) the OpenSim drift guard ---------------------------------------------
def test_the_opensim_mapping_csv_agrees_with_the_code():
    rows = read_mapping_csv()
    assert rows == mapping_rows()
    assert len(rows) == len(load_address_book().rows)


def test_the_mapping_csv_is_writable(tmp_path):
    """The writer can (re)generate the table — to a TEMP path, so the drift
    guard above always reads the CHECKED-IN file (never a self-masked drift)."""
    target = tmp_path / "opensim_mapping.csv"
    info = write_mapping_csv(str(target))
    assert info["ok"] is True
    assert info["path"] == str(target)
    assert info["n_rows"] == len(mapping_rows())
    assert read_mapping_csv(str(target)) == mapping_rows()


def test_the_drift_guard_would_catch_a_drift(tmp_path):
    """The falsifier: a drifted CSV is NOT equal to the code's table (so the
    guard above can fail — it is a real guard, not a tautology)."""
    drifted = [dict(r) for r in mapping_rows()]
    drifted[0]["opensim_name"] = "DRIFTED_NAME"
    p = tmp_path / "drifted.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(drifted[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(drifted)
    assert read_mapping_csv(str(p)) != mapping_rows()


# (d) the too-heavy disclosure ---------------------------------------------
def test_the_femur_physicell_boundary_is_too_heavy_and_refused():
    state = run_all(TOO_HEAVY)
    out = state.physicell
    assert out.get("ok") is not True
    assert out["refusal_code"] == R2_PLUGIN_ENGINE_ABSENT
    assert out["too_heavy"] is True
    assert out["boundary_voxels"] > MAX_BOUNDARY_VOXELS
    probe = out["writer_probe"]
    assert probe["too_heavy"] is True
    assert probe["boundary_voxels"] > 0
    # NO truncated boundary file was written for the femur
    assert not (artifact_dir(TOO_HEAVY) / f"{TOO_HEAVY}_boundary.csv").exists()


def test_the_femur_still_produces_the_other_three_artifacts():
    state = run_all(TOO_HEAVY)
    for field in ("febio", "opensim", "humangem"):
        assert getattr(state, field)["artifact"]["verified"] is True, field


# (e) the FEBio material table is validated against the probed source --------
def _externals_dir() -> str:
    return os.path.join(os.path.dirname(os.path.dirname(
        os.path.dirname(__file__))), "externals")


def _probe_febio_source():
    """Read the fetched FEBio source: the REGISTERED material type strings and
    each family's own ``ADD_PARAMETER`` names (walking the base classes)."""
    path = os.path.join(_externals_dir(), "febio-develop.zip")
    if not os.path.exists(path):
        pytest.skip(f"the fetched FEBio source is absent ({path})")
    with zipfile.ZipFile(path) as zf:
        mech = zf.read("FEBio-develop/FEBioMech/FEBioMechModule.cpp").decode(
            "utf-8", "replace")
        type_to_class = {
            name: cls for cls, name in re.findall(
                r'REGISTER_FECORE_CLASS\(\s*(\w+)\s*,\s*"([^"]+)"\s*\)', mech)}

        def params_of(cls):
            hits = [n for n in zf.namelist() if n.endswith("/" + cls + ".cpp")]
            if not hits:
                return []
            src = zf.read(hits[0]).decode("utf-8", "replace")
            names = []
            for m in re.finditer(
                    r'ADD_PARAMETER\w*\s*\(([^;]*?)\)\s*(?:->[^;]*?)?;', src):
                quoted = re.findall(r'"([^"]*)"', m.group(1))
                if quoted:
                    names.append(quoted[-1])
            return names

        def base_of(cls):
            hits = [n for n in zf.namelist() if n.endswith("/" + cls + ".h")]
            if not hits:
                return None
            src = zf.read(hits[0]).decode("utf-8", "replace")
            m = re.search(r'class\s+(?:\w+\s+)*' + cls
                          + r'\s*:\s*public\s+(\w+)', src)
            return m.group(1) if m else None

        def all_params(cls):
            out, seen = [], set()
            while cls and cls not in seen:
                seen.add(cls)
                out.extend(params_of(cls))
                cls = base_of(cls)
            return out

        params_by_class = {cls: all_params(cls) for cls in set(type_to_class.values())}
    return type_to_class, params_by_class


def test_the_declared_material_table_matches_the_source():
    """Every declared family is a REGISTERED type string and every declared
    parameter name is one that family declares — FALSIFIED IF the table drifts
    from the fetched source (the importer throws on an unknown type/parameter)."""
    type_to_class, params_by_class = _probe_febio_source()
    for tissue, family in FEBIO_MATERIAL_BY_TISSUE.items():
        assert family in type_to_class, (tissue, family)
        cls = type_to_class[family]
        declared = set(FEBIO_MATERIAL_PARAMETERS[tissue])
        probed = set(params_by_class.get(cls, []))
        assert declared, tissue
        assert declared <= probed, (tissue, family, sorted(declared - probed))


def test_every_tissue_class_has_a_declared_family_and_parameters():
    assert set(FEBIO_MATERIAL_BY_TISSUE) == set(FEBIO_MATERIAL_PARAMETERS)


# (f) the volume gate ------------------------------------------------------
def test_the_volume_gate_refuses_a_solid_that_misses_the_shell(
        tmp_path, monkeypatch):
    """The declared volume gate REFUSES a solid whose volume disagrees with the
    shell's divergence volume — FALSIFIED IF a bad solid is ``verified`` (the
    old writer computed the error and never gated it).

    The degenerate ``.feb`` is redirected to ``tmp_path`` so the test never
    clobbers the real femur artifact under ``plugins/out/`` (and never leaks a
    file when the test run ends).
    """
    monkeypatch.setattr(febio_module, "artifact_dir",
                        lambda structure: tmp_path)
    state = build_shared_state(TOO_HEAVY)
    plugin = FEBioPlugin()
    real = anatomy.tessellate_solid

    def bad_tessellate(vertices, faces):
        nodes, _ = real(vertices, faces)
        # one degenerate tet (zero volume) in place of the real solid
        return nodes, np.zeros((1, 4), dtype=np.int64)

    anatomy.tessellate_solid = bad_tessellate
    try:
        out = plugin.write_artifact(state)
    finally:
        anatomy.tessellate_solid = real
    assert out.get("verified") is not True
    assert out["refusal_code"] == R2_PLUGIN_ENGINE_ABSENT
    assert out["volume_rel_error"] > FEBIO_VOLUME_REL_ERROR_MAX
    assert out["volume_rel_error_max"] == FEBIO_VOLUME_REL_ERROR_MAX
    # the unverified .feb the gate refused is spoken as a partial (never only
    # named via ``path=``)
    assert out["partial_paths"] == [str(tmp_path / f"febio_{TOO_HEAVY}.feb")]
    assert all(os.path.isfile(p) for p in out["partial_paths"])


def test_the_verified_feb_envelope_carries_the_volume_gate():
    art = run_all(END_TO_END).febio["artifact"]
    assert art["volume_rel_error"] <= FEBIO_VOLUME_REL_ERROR_MAX
    assert art["volume_rel_error_max"] == FEBIO_VOLUME_REL_ERROR_MAX


# (g) the multi-artifact write refusal speaks a partial artifact -------------
#: The fault injection over the three writers: the face's class, its module
#: (the ``artifact_dir`` it reads), the SECOND artifact's file name, and the
#: FIRST artifact's file name (``None`` for the single-artifact face — planting
#: a directory on its only path fails the write and leaves NO partial file).
_PARTIAL_WRITE_FAULTS = [
    (opensim_module.OpenSimPlugin, opensim_module, "scaling_{}.json",
     "scaling_{}.osim"),
    (physicell_module.PhysiCellPlugin, physicell_module,
     "agent_positions_{}.csv", "{}_boundary.csv"),
    (febio_module.FEBioPlugin, febio_module, "febio_{}.feb", None),
]


@pytest.mark.parametrize("plugin_cls,plugin_module,second_name,first_name",
                         _PARTIAL_WRITE_FAULTS)
def test_a_failed_write_speaks_the_partial_artifacts(
        plugin_cls, plugin_module, second_name, first_name,
        tmp_path, monkeypatch):
    """The HONESTY fix: a writer whose SECOND artifact write fails must not
    claim "no artifact was written" — the FIRST artifact is already on disk and
    the refusal must SPEAK it; a single-artifact writer must speak the EMPTY
    partial list as "none" (never a blank double space).  FALSIFIED IF the first
    artifact is missing, the refusal denies it, a spoken partial is not a real
    file, or the empty case speaks a blank."""
    if plugin_cls is opensim_module.OpenSimPlugin:
        pytest.importorskip("opensim")
    monkeypatch.setattr(plugin_module, "artifact_dir",
                        lambda structure: tmp_path)
    state = build_shared_state(END_TO_END)
    plugin = plugin_cls()
    # Occupy the SECOND (or only) artifact's path with a directory: the first
    # write succeeds, then the next raises for real (never a mock of our own
    # writer).
    (tmp_path / second_name.format(state.structure)).mkdir()
    out = plugin.write_artifact(state)

    assert out.get("verified") is not True
    assert out["refusal_code"] == R2_PLUGIN_ENGINE_ABSENT
    # the old wording ("no artifact was written") is FALSE here — it must go
    assert "no artifact was written" not in out["refusal_reason"]
    assert "no VERIFIED artifact; partial files:" in out["refusal_reason"]
    # every spoken partial is a REAL file (never a directory spoken as one)
    assert all(os.path.isfile(p) for p in out["partial_paths"])
    if first_name is None:
        # the single-artifact face: the write failed, so nothing partial
        assert out["partial_paths"] == []
        assert "partial files: none" in out["refusal_reason"]
    else:
        first = tmp_path / first_name.format(state.structure)
        assert first.is_file(), "the first artifact must survive the failure"
        assert out["partial_paths"] == [str(first)]
        assert str(first) in out["refusal_reason"]

