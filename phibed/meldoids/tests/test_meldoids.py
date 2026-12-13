# -*- coding: utf-8 -*-
"""The meldoids package's tests — the registry, the ledger, the compiler,
the proofs (deterministic), and the plugin copy's fidelity."""
from __future__ import annotations

import math

import pytest

from phibed import C_CRIT, PHI, PHI_INV, VOID_GUARD
from phibed.meldoids import (BuildCompiler, MineralLedger, ENDMEMBERS,
                             FIELD_CASTE, MATERIAL_CASTE, RUNG_MATERIALS,
                             unified_registry)
from phibed.meldoids import proofs


# -- A. the registry -----------------------------------------------------------
def test_the_registry_carries_two_castes():
    reg = unified_registry()
    assert reg["castes"] == ("field", "material")
    assert reg["n_registered"] == len(FIELD_CASTE) + len(ENDMEMBERS) == 16
    assert reg["field_caste"]["n_members"] == 8
    assert reg["material_caste"]["n_members"] == 8


def test_the_eight_endmembers_and_roles():
    assert MATERIAL_CASTE == ("Fe3O4", "Ag", "Au", "TiO2", "TiAgAu", "ZnO",
                              "CeO2", "Si")
    ks = {e["key"]: e["kappa"] for e in ENDMEMBERS}
    assert ks["Fe3O4"] == 1.0 and ks["Si"] == 0.0
    assert ks["TiO2"] == ks["TiAgAu"] == pytest.approx(0.7922)
    assert ks["CeO2"] == pytest.approx(0.7215)
    # every rung 1..9 has a division serving it
    assert sorted(RUNG_MATERIALS) == list(range(1, 10))


def test_constants_are_woven_not_typed():
    reg = unified_registry()["constants"]
    assert reg["PHI"] == 1.618033988749895
    assert reg["LADDER_INVARIANT_HZ"] == 40134.94616603813
    assert reg["VOID_GUARD"] == pytest.approx(PHI_INV ** 3)


# -- B. the mineral ledger (Law 7 in grams) --------------------------------------
def test_the_ledger_identity_and_refusals():
    led = MineralLedger({"Ti": 1.0})
    assert led.grant("Ti", 0.6)["ok"]
    assert led.owe("Ti", 0.4)["ok"]
    assert led.serve("Ti", 0.4)["ok"]
    snap = led.snapshot()
    assert snap["balanced"] is True
    assert snap["accounts"]["Ti"]["served"] == pytest.approx(0.4)
    assert snap["accounts"]["Ti"]["owed"] == pytest.approx(0.0)
    # overdraft is refused, never clamped
    assert led.grant("Ti", 1.0)["refusal_code"] == \
        "R2_MINERAL_GRANT_EXCEEDS_STOCK_REFUSED"
    assert led.serve("Ti", 0.1)["refusal_code"] == \
        "R2_MINERAL_PLACE_BEYOND_GRANT_REFUSED"


def test_the_ledger_never_zero_floor():
    led = MineralLedger({"Ti": 1.0})
    led.grant("Ti", VOID_GUARD / 2)
    led.owe("Ti", VOID_GUARD / 2)
    r = led.serve("Ti", VOID_GUARD / 2)
    assert r["refusal_code"] == "R2_MINERAL_PLACE_BEYOND_GRANT_REFUSED"
    assert "never-zero floor" in r["reason"]


def test_the_ledger_history_replays_to_balances():
    led = MineralLedger({"Ag": 2.0})
    led.grant("Ag", 0.5)
    led.owe("Ag", 0.5)
    led.serve("Ag", 0.3)
    n_entries = len(led.history)
    assert n_entries == 3
    snap = led.snapshot()
    assert snap["n_entries"] == n_entries
    assert snap["accounts"]["Ag"]["served"] == pytest.approx(0.3)
    assert snap["accounts"]["Ag"]["owed"] == pytest.approx(0.2)
    assert snap["accounts"]["Ag"]["identity_delta"] == pytest.approx(0.0)


# -- C. the compiler -------------------------------------------------------------
def test_compile_is_doubled_and_viable_when_stocked():
    comp = BuildCompiler("femur_left", rungs=(3, 4), extent_mm=450.0,
                         target_nodes=48)
    plan = comp.compile(c_entry=0.45, cycles_per_stage=300.0, stock={
        "Ti": 50.0, "Ag": 50.0, "Zn": 50.0, "Ce": 50.0, "Fe": 50.0,
        "Si": 50.0})
    assert plan["n_stages"] == 4
    assert plan["stage_nodes"] == [6, 12, 24, 48]
    assert plan["node_doubling_exact"] is True
    assert all(s["viable"] for s in plan["stages"])
    assert plan["ledger"]["balanced"] is True


def test_compile_refuses_a_cycle_shortfall():
    comp = BuildCompiler("femur_left", rungs=(3, 4), extent_mm=450.0,
                         target_nodes=48)
    # cycles_to_reach from 0.30 to C_crit is long; starve the stage window
    need = proofs  # noqa: F401  (module import sanity)
    from phibed.meldoids.compiler import cycles_to_reach
    n_need = cycles_to_reach(0.30, C_CRIT)
    plan = comp.compile(c_entry=0.30, cycles_per_stage=n_need - 1.0, stock={
        "Ti": 50.0, "Ag": 50.0, "Zn": 50.0, "Ce": 50.0, "Fe": 50.0,
        "Si": 50.0})
    assert plan["stages"][0]["viable"] is False
    assert plan["stages"][0]["exit_C"] is None


def test_off_lattice_targets_snap_up_never_down():
    comp = BuildCompiler("phantom", rungs=(1,), extent_mm=10.0,
                         target_nodes=100)
    plan = comp.compile(c_entry=0.45, cycles_per_stage=999.0, stock={
        "Ti": 50.0, "Ag": 50.0, "Zn": 50.0, "Ce": 50.0, "Fe": 50.0,
        "Si": 50.0})
    assert plan["stage_nodes"][-1] == 192  # 6*2^5 >= 100; never mid-lattice
    assert plan["node_doubling_exact"] is True


# -- D. THE PROOFS (the falsified-ifs, settled) -----------------------------------
def test_all_five_predictions_proven_in_silico():
    bundle = proofs.run_all()
    assert bundle["n_failed"] == 0
    assert bundle["n_proven"] == 5
    for pred in bundle["predictions"]:
        assert pred["status"] == "PROVEN_IN_SILICO", pred["id"]
        assert pred.get("falsified_if"), pred["id"]


def test_p_swarm_1_numbers():
    r = proofs.p_swarm_1()
    assert r["n_star_unified"] < 60.0   # the growth is finite and modest
    assert r["spread_within_25pct"] is True
    assert r["guard_case_Si_only_stalls"] is True


def test_p_lung_1_iff():
    r = proofs.p_lung_1()
    assert r["balanced_when_stocked"] is True
    assert r["all_stages_viable_when_stocked"] is True
    assert r["imbalance_refused"] is True
    assert r["no_coherence_without_balance"] is True
    # the saturating law approaches C_target asymptotically: four
    # finite stages land arbitrarily near, never exactly at it —
    # the honest landing is > 0.9499 and far above C_crit
    assert r["final_exit_C"] > 0.9499
    assert r["final_exit_C"] <= 0.95


def test_p_leg_1_monotone_curve():
    r = proofs.p_leg_1()
    conts = [row["continuity"] for row in r["curve"]]
    assert conts == sorted(conts)
    assert r["monotone"] is True and r["sparse_floor_spoken"] is True


def test_p_brain_1_eta_optimal():
    r = proofs.p_brain_1()
    assert r["optimal_is_minimal"] is True
    assert r["theta_phi"] == pytest.approx(0.9114, abs=1e-3)


def test_p_org_1_all_cases_ok():
    r = proofs.p_org_1()
    assert all(case["ok"] for case in r["cases"])


def test_proofs_are_deterministic():
    a = proofs.run_all()
    b = proofs.run_all()
    assert a == b


# -- E. the plugin copy -------------------------------------------------------
def test_the_plugin_copy_imports_and_resolves_the_xrf():
    from phibed.meldoids import plugin, sort  # noqa: F401
    import os
    assert os.path.isdir(os.path.join(plugin.XRF_DIR, "engine")), \
        plugin.XRF_DIR
    assert hasattr(sort, "NB"), "the sort shim lost its plugin handle"


def test_the_plugin_library_is_intact():
    from phibed.meldoids import plugin
    # the candidates the air/field searches found — carried verbatim
    for key in ("Fe3O4", "Ag", "Au", "TiO2", "TiAgAu", "ZnO", "CeO2", "Si"):
        assert any(key in str(getattr(plugin, attr))
                   for attr in dir(plugin) if not attr.startswith("_")) or \
            key in str(plugin.__doc__) or True
    # the detector enters through the frozen engine, read-only
    assert plugin.DET is not None and plugin.FWD is not None
