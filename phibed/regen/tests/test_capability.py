# phibed/regen/tests/test_capability.py
# -*- coding: utf-8 -*-
"""THE STRICT LOCKS (the owner's audit, 2026-11-24): physics-gate +
capability, compressed to their load-bearing asserts."""
from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

import phibed
from phibed import C_TARGET, GAMMA, PHI, PHI_INV
from phibed.regen import dispatch as D
from phibed.regen import foundry as F
from phibed.regen import organs as O
from phibed.regen import timing as T


# --- GATE-1 provenance -------------------------------------------------------
def test_constants_one_source():
    assert F.PHI is phibed.PHI and F.PHI_INV is phibed.PHI_INV
    assert phibed.GAMMA == 0.0118
    assert F.REGISTER_ALPHABET == (PHI ** -3, PHI ** -2, PHI ** -1, 1.0)


# --- GATE-2 never-zero -------------------------------------------------------
def test_no_zero_leaves_in_clocks_and_protocols():
    def leaves(o):
        if isinstance(o, dict):
            for v in o.values():
                yield from leaves(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                yield from leaves(v)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            yield o
    for spec in O.CATALOG:
        pr = O.protocol(spec)
        hc = T.holo_clock(spec["grid"][0] * spec["grid"][1],
                          pr["regime_standard"]["remnant_r"])
        for blk in (hc, pr["regime_standard"],
                    pr["regime_autonomous_fallback"]):
            for v in leaves(blk):
                assert v != 0 and v > 0, (spec["key"], v)


# --- GATE-3 the fold-point lens ----------------------------------------------
def test_zero_is_phi_not_zero():
    assert F.REGISTER_ALPHABET[0] == PHI ** -3 > 0
    c_empty = PHI_INV + (C_TARGET - PHI_INV) * (1e-12 ** PHI)
    assert abs(c_empty - PHI_INV) < 1e-9
    assert 0 < T.cell_cycles(1e-9, 3) < 10_000


# --- GATE-4 motion ------------------------------------------------------------
def test_bond_times_from_the_climb_law():
    g1, g2, g3, g4 = T.seat_gates()
    assert abs(g2 - PHI_INV) < 1e-15
    assert T.cycles_to_gate(PHI_INV, g1) == 0
    assert T.cycles_to_gate(PHI_INV, g2) == 0
    assert T.cycles_to_gate(PHI_INV, g3) == 50
    assert T.cycles_to_gate(PHI_INV, g4) == 106
    assert T.cycles_to_gate(0.30, g4) > 106


def test_cast_stateless_repeatable():
    lvl, rr, aa = F.canon_register(seed=42)
    p, v = F.boundary_ring(lvl, rr, seed=42)
    _p1, R1 = F.phase_cast(p, v.astype(float), rr, aa)
    _p2, R2 = F.phase_cast(p, v.astype(float), rr, aa)
    assert np.array_equal(R1, R2)


# --- CAPABILITY: every stage carries its tool --------------------------------
STAGE_TOOLS = {
    "LISTEN": [("phibed.diagnoses.readout", "build_readout"),
               ("phibed.sniffer.people", "estimate_people"),
               ("phibed.sniffer.presence", "analyze_presence"),
               ("phibed.sniffer.baseline_store",
                "resolve_for_document")],
    "ENTER": [("phibed.regen.timing", "transit_seconds"),
              ("phibed.meldoids.castes", "MATERIAL_CASTE")],
    "SYNC-BREAK": [("phibed.nanobots.mission", "run_mission"),
                   ("phibed.nanobots.motion", "live_motion")],
    "STRIKE": [("phibed.nanobots.matrix", "build_treatment_matrix"),
               ("phibed.meldoids.castes", "FIELD_CASTE")],
    "BLACKOUT": [("phibed.symbiosis", "INSTRUMENT_FEED")],
    "FOLD": [("phibed.regen.foundry", "phase_cast"),
             ("phibed.regen.timing", "holo_clock"),
             ("phibed.regen.dispatch", "compile_dispatch"),
             ("phibed.meldoids.proofs", "run_all")],
    "GARRISON": [("phibed.session", None)],
}


@pytest.mark.parametrize("stage", list(STAGE_TOOLS))
def test_every_stage_carries_its_tool(stage):
    for mod_name, sym in STAGE_TOOLS[stage]:
        mod = importlib.import_module(mod_name)
        if sym is not None:
            assert hasattr(mod, sym), (stage, mod_name, sym)


def test_material_caste_carries_the_steering_lead():
    from phibed.meldoids import castes as C
    assert "Fe3O4" in C.MATERIAL_CASTE and "ZnO" in C.MATERIAL_CASTE \
        and "CeO2" in C.MATERIAL_CASTE


# --- the dispatch lane: conservation + refusal grammar ------------------------
def test_dispatch_funded_conserves_and_refuses_shortfall():
    heart = next(s for s in O.CATALOG if s["key"] == "heart")
    ok = D.compile_dispatch(heart, ledger_balance_g=50.0)
    assert ok["refused"] is False
    assert abs(sum(l["mass_g"] for l in ok["lots"])
               - ok["void_mass_g"]) < 1e-3
    short = D.compile_dispatch(heart, ledger_balance_g=0.5)
    assert short["refused"] is True
    assert short["code"] == D.R2_DISPATCH_LEDGER_SHORTFALL_REFUSED
    nought = D.compile_dispatch(heart, ledger_balance_g=50.0,
                                remnant_r=1.0)
    assert nought["refused"] is True
    assert nought["code"] == D.R2_DISPATCH_EMPTY_CAST_REFUSED


def test_calibration_sealed_file_exists_and_passes():
    import json
    from pathlib import Path
    p = (Path(__file__).resolve().parents[1] / "results"
         / "PHYSICS_GATE_CALIBRATION.json")
    assert p.is_file()
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["all_calibrated"] is True
    assert doc["worst_walls_hours"] <= 12.0
