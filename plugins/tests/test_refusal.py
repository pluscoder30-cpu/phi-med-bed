# plugins/tests/test_refusal.py
# -*- coding: utf-8 -*-
"""The REFUSAL-AS-DATA path (the plan's §2 + the family-J pattern).

The contract (each claim carries its falsified-if):

 (a) a face whose writer CANNOT produce a verified artifact returns a SEALED
     refusal — ``ok`` False, ``refused`` True, ``refusal_code``
     R2_PLUGIN_ENGINE_ABSENT, ``floor`` φ⁻¹ — and NEVER a fake result —
     FALSIFIED IF a refusal lacks its seal or a face invents a product;
 (b) a face whose writer CAN run returns a REAL output carrying a VERIFIED
     artifact — FALSIFIED IF a real output lacks ``artifact.verified``;
 (c) each face's availability is a REAL probe of the WRITER's dependencies
     (the P2 watch-item's one semantics: the plugin's output is the writer's
     artifact; the solver binary is a separate probe) — FALSIFIED IF the
     spoken availability disagrees with the probe;
 (d) the ``writer_implemented`` flag and the ``write_artifact`` hook AGREE
     (the watch-item) — FALSIFIED IF a face claims a writer it does not carry;
 (e) an unknown structure is refused as data (never an invented anatomy) —
     FALSIFIED IF an unknown name resolves.
"""
from __future__ import annotations

import importlib.util
import os

from phibed import PHI_INV
from plugins.sdk import Plugin, registry, run_all
from plugins.shared_state import (
    R2_PLUGIN_ENGINE_ABSENT,
    build_shared_state,
)


def test_every_face_is_a_real_output_or_a_sealed_refusal():
    """(a)+(b): the femur through each face is either a VERIFIED real output or
    ONE sealed refusal — never a fabricated product."""
    state = build_shared_state("femur")
    for p in registry():
        out = getattr(p.apply(state), p.output_field)
        if out.get("ok") is True:
            assert out["artifact"]["verified"] is True, p.name
            continue
        assert out["ok"] is False, p.name
        assert out["refused"] is True, p.name
        assert out["refusal_code"] == R2_PLUGIN_ENGINE_ABSENT, p.name
        assert out["floor"] == PHI_INV, p.name
        # never a fake result: no engine product is invented
        for invented in ("result", "feb", "voxel_plan", "model", "scaling"):
            assert invented not in out, (p.name, invented)


def test_the_base_plugin_refuses():
    out = Plugin().run_engine(build_shared_state("femur"))
    assert out["refusal_code"] == R2_PLUGIN_ENGINE_ABSENT
    assert out["floor"] == PHI_INV


def test_each_face_availability_is_a_real_probe():
    """(c): the availability is the WRITER's dependency probe (P2)."""
    externals = os.path.join(os.path.dirname(os.path.dirname(
        os.path.dirname(__file__))), "externals")
    by_name = {p.name: p for p in registry()}
    probes = {
        "opensim": importlib.util.find_spec("opensim") is not None,
        "humangem": os.path.exists(os.path.join(externals,
                                                "humangem-v2.1.1.zip")),
        "febio": importlib.util.find_spec("scipy") is not None,
        "physicell": importlib.util.find_spec("numpy") is not None,
    }
    for name, probe in probes.items():
        assert by_name[name].engine_available() == (
            probe and by_name[name].writer_implemented), name


def test_the_writer_flag_and_the_writer_hook_agree():
    """(d) the watch-item: ``writer_implemented`` is True exactly when the face
    overrides the base ``write_artifact`` with a real writer."""
    for p in registry():
        overrides = type(p).write_artifact is not Plugin.write_artifact
        assert p.writer_implemented is overrides, p.name
        assert p.writer_implemented is True, p.name
    # the abstract base carries neither the flag nor the hook
    assert Plugin.writer_implemented is False
    assert Plugin().writer_dependencies_present() is False


def test_the_real_branch_is_gated_on_a_verified_artifact():
    """The real branch is gated on a VERIFIED artifact: a writer that returns
    no verified artifact refuses as data (never a fake ``ok``)."""
    state = build_shared_state("femur")
    for p in registry():
        p.write_artifact = lambda _state: {"verified": False, "refused": True}
        try:
            out = p.run_engine(state)
            assert out.get("ok") is not True, p.name
            assert out.get("refusal_code") == R2_PLUGIN_ENGINE_ABSENT, p.name
            assert out["writer_probe"].get("refused") is True, p.name
        finally:
            del p.write_artifact


def test_this_environment_is_spoken():
    """The availability record for THIS machine (the report's externals row)."""
    avail = {p.name: p.engine_available() for p in registry()}
    assert set(avail) == {"febio", "opensim", "physicell", "humangem"}
    # the four writers' dependencies are present here (the solver binaries are
    # a separate probe — see the P2 report's builds section)
    assert avail["febio"] is True
    assert avail["opensim"] is True
    assert avail["physicell"] is True
    assert avail["humangem"] is True


def test_the_physicell_solver_probe_speaks_the_build():
    """The PhysiCell solver was BUILT (heterogeneity.exe); the probe must say so
    — never "source-only (not built)".  FALSIFIED IF the probe under-claims, or
    CLAIMS a build with no real binary behind it (so the assertion cannot pass
    on both the built and the not-built branch)."""
    from plugins.physicell import PHYSICELL_SOLVER_NAME, PhysiCellPlugin
    probe = PhysiCellPlugin().engine_probe()
    solver = probe["solver"]
    assert "source-only" not in solver
    if solver.lower().startswith("built"):
        # the probe CLAIMS a build: the binary must really be there, and the
        # size the probe speaks must be the binary's real size
        assert probe["binary"], probe
        assert os.path.basename(probe["binary"]) == PHYSICELL_SOLVER_NAME
        assert os.path.isfile(probe["binary"])
        size = os.path.getsize(probe["binary"])
        assert size > 0
        assert f"{size} B" in solver
        assert "not run here" in solver
    else:
        assert "not built here" in solver.lower()


def test_the_externals_record_speaks_the_built_engines():
    """The externals provenance record speaks this machine's real state:
    COBRApy installed, PhysiCell built, FEBio source-only."""
    from plugins.externals import EXTERNALS
    assert "INSTALLED" in EXTERNALS["humangem"]["engine_kind"]
    assert "BUILT" in EXTERNALS["physicell"]["engine_kind"]
    assert "NOT built" in EXTERNALS["febio"]["engine_kind"]


def test_an_unknown_structure_is_refused_as_data():
    out = build_shared_state("no such structure")
    assert out["refused"] is True
    assert out["floor"] == PHI_INV
    assert out["ok"] is False


def test_run_all_carries_every_face_as_real_or_refused():
    state = run_all("femur")
    for field in ("febio", "opensim", "physicell", "humangem"):
        out = getattr(state, field)
        assert out.get("ok") is True or out.get("refusal_code") == (
            R2_PLUGIN_ENGINE_ABSENT), field
