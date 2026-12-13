# phibed/families/tests/test_reshape.py
# -*- coding: utf-8 -*-
"""The RESHAPE / DELIVER / HEART families — the proving tests.

Every claim carries its falsified-if (the design's §8):

 * E1/E2 — every spec validates (the physics + the declared contract);
 * E3/E5/E6 — the invariant ``528·φ⁹ = 40,134.946166 Hz`` + the floors
   (``φ⁻¹ = 0.6180339887`` / ``φ⁻³ = 0.2360679775``) on every rung;
 * E3 — the quorum gates the cancer module;
 * E4 — the pain-gating dial is reversible (the withdrawal restores the
   baseline EXACTLY);
 * the bad-key REFUSAL.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.families.reshape import (
    DELIVER_KEYS,
    FALSIFIED_IF,
    HEART_KEYS,
    MODULE_KEYS,
    PAIN_DIAL_KAPPA,
    RESHAPE_KEYS,
    SCHEMA,
    SPECS,
    pain_dial,
    run_all,
    run_deliver,
    run_heart,
    run_reshape,
    validate_spec,
    validate_specs,
)
from phibed.nanobots.program import quorum_vote
from phibed.nanobots.registry import LADDER_INVARIANT_HZ

#: The κ sweep (the coupling 0 -> 1).
KAPPAS = (0.0, 0.25, 0.5, 0.75, 1.0)

#: The module-run dispatch (the family gate).
_RUN = {"reshape": run_reshape, "deliver": run_deliver, "heart": run_heart}


@pytest.fixture(scope="module")
def docs() -> dict:
    """The nine modules' run documents (one run each; the module scope)."""
    return {k: _RUN[SPECS[k].family](k) for k in MODULE_KEYS}


# -- E1/E2: every spec validates -------------------------------------------
def test_every_spec_validates():
    """The nine declared contracts pass the physics + the presence checks."""
    v = validate_specs()
    assert v["all_ok"] is True
    assert v["n_modules"] == len(MODULE_KEYS) == 9
    for key in MODULE_KEYS:
        r = v["modules"][key]
        assert r["refused"] is False
        assert r["ok"] is True, (
            key, [c for c, ok in r["checks"].items() if not ok])


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_each_spec_carries_its_declared_contract(key, docs):
    """Each module carries the classical/hidden-zero/φ-form/instrument/
    dataset/clock/falsified-if, and the run repeats the falsified-if."""
    spec = SPECS[key]
    assert spec.key == key
    assert spec.family in ("reshape", "deliver", "heart")
    assert spec.rungs and all(0 <= int(r) <= 9 for r in spec.rungs)
    assert int(spec.anchor_rung) in tuple(spec.rungs)
    assert all(1 <= int(d) <= 9 for d in spec.presented_digits.values())
    for field in ("classical", "hidden_zero", "phi_form", "mechanism",
            "success", "instrument", "dataset", "tissue_timeline",
            "falsified_if"):
        assert getattr(spec, field).strip(), field
    assert spec.protocol
    assert spec.clock in ("emergency", "slow")
    assert spec.lane.key == key
    assert spec.lane.anchor_role
    assert FALSIFIED_IF[key] == spec.falsified_if
    assert docs[key]["falsified_if"] == spec.falsified_if
    assert docs[key]["spec"]["key"] == key


def test_the_phi_constants_are_the_exact_physics():
    """The constants are the corpus's exact values (never a rounded copy)."""
    assert PHI == 1.618033988749895
    assert PHI_INV == 0.6180339887498949
    assert VOID_GUARD == PHI_INV ** 3
    assert C_CRIT == 0.563263
    assert C_TARGET == 0.95
    assert GAMMA == 0.0118
    assert F_BASE == 528.0
    assert LADDER_INVARIANT_HZ == F_BASE * PHI ** 9


# -- E3/E5/E6: the invariant + the floors ----------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_invariant_and_the_floors_hold(key, docs):
    """The invariant + the floors on every rung; the module is green."""
    doc = docs[key]
    assert doc["refused"] is False
    assert doc["all_checks_ok"] is True
    assert doc["invariant"]["conserved"] is True
    assert doc["invariant"]["invariant_hz"] == pytest.approx(
        LADDER_INVARIANT_HZ, rel=1e-12)
    assert doc["invariant"]["max_deviation_hz"] <= 1e-9 * LADDER_INVARIANT_HZ
    assert doc["floor"] == PHI_INV
    assert doc["deep_floor"] == VOID_GUARD
    assert doc["floor"] > 0.0 and doc["deep_floor"] > 0.0
    for name in ("all_zero_free", "floor_never_zero", "degenerate_limit_ok",
            "floor_kappa1_ok", "dose_ok", "ledger_balanced", "program_valid",
            "invariant_conserved", "carry_ok", "full_ladder_restored"):
        assert doc["checks"][name] is True, name
    for r in doc["dbw"]["rungs"]:
        assert 1 <= int(r["digit"]) <= 9
        assert r["zero_free"] is True
        assert r["invariant_conserved"] is True
        assert r["invariant_hz"] == pytest.approx(
            LADDER_INVARIANT_HZ, rel=1e-12)


def test_the_module_table_is_the_designs_nine():
    """The nine modules + the three families + the schema."""
    assert MODULE_KEYS == ("eyes", "cancer", "genomic", "precision", "pain",
        "valve", "rhythm", "muscle", "fluid")
    assert RESHAPE_KEYS == ("eyes", "cancer", "genomic")
    assert DELIVER_KEYS == ("precision", "pain")
    assert HEART_KEYS == ("valve", "rhythm", "muscle", "fluid")
    assert SCHEMA == "phibed/families-reshape-v1"
    assert set(FALSIFIED_IF) == set(MODULE_KEYS)


# -- E3: the quorum gates the cancer module --------------------------------
def test_the_quorum_gates_the_cancer_module(docs):
    """The cancer hunt acts only after the roster's quorum; the gate refuses
    an empty roster + a lone squad."""
    doc = docs["cancer"]
    proto = doc["protocol"]
    q = proto["quorum"]
    assert q["quorum_ok"] is True
    assert q["n_voters"] >= 2
    assert q["n_aye"] >= 2
    assert q["target_represented"] is True
    assert q["enough_ayes"] is True
    assert q["majority"] is True
    assert q["phi_locked"] is True
    assert q["agreement_coherence"] >= C_CRIT
    assert proto["roster"]["n_squads"] >= 2
    assert proto["quorum_gated"] is True
    assert proto["dismantled_rungs"] == proto["marked_rungs"]
    assert doc["checks"]["quorum_ok"] is True
    assert doc["checks"]["quorum_gated"] is True
    assert doc["checks"]["dismantle_only_marked"] is True
    assert doc["checks"]["quorum_has_roster"] is True
    assert doc["checks"]["no_false_positive"] is True
    assert doc["checks"]["all_never_zero"] is True
    assert doc["checks"]["atlas_mismatch"] is True
    # the gate: an EMPTY roster is REFUSED (a squad cannot act alone)
    empty = quorum_vote(doc["program"], None)
    assert empty["refused"] is True
    assert empty["quorum_ok"] is False
    assert empty["refusal_code"] == "R2_QUORUM_NO_ROSTER_REFUSED"
    # the gate: a single squad (nobody acts alone) is REFUSED
    one = {"squads": proto["roster"]["squads"][:1]}
    single = quorum_vote(doc["program"], one)
    assert single["refused"] is True
    assert single["quorum_ok"] is False
    # the gate: a roster that does not represent the target rung is REFUSED
    other = {"squads": [dict(proto["roster"]["squads"][0], rung=1)]}
    miss = quorum_vote(doc["program"], other)
    assert miss["refused"] is True
    assert miss["quorum_ok"] is False


# -- E4: the pain-gating dial is reversible --------------------------------
def test_the_pain_gating_dial_is_reversible(docs):
    """The dial damps; the withdrawal restores the baseline EXACTLY; the
    pathway is never edited."""
    doc = docs["pain"]
    proto = doc["protocol"]
    dial = proto["dial"]
    withdrawal = proto["withdrawal"]
    baseline = proto["baseline"]
    assert dial["damped"] < baseline
    assert dial["damping_fraction"] > 0.0
    assert dial["reversible"] is True
    assert abs(withdrawal["withdrawal"] - baseline) <= 1e-12
    assert withdrawal["withdrawal"] == pytest.approx(baseline, rel=1e-12)
    assert dial["spliced"] is False
    assert proto["digits_before"] == proto["digits_after"]
    assert doc["checks"]["dial_reversible"] is True
    assert doc["checks"]["damped_below_baseline"] is True
    assert doc["checks"]["pathway_unedited"] is True
    assert doc["checks"]["never_zero"] is True
    assert dial["never_zero"] is True
    assert dial["damped"] >= PHI_INV


def test_the_pain_dial_unit():
    """The dial's unit behaviour: the digit 1-9 (no zero); κ=0 is the exact
    baseline; κ=1 damps, never to zero."""
    base = 0.9
    bad = pain_dial(base, 0)
    assert bad["refused"] is True
    assert bad["refusal_code"] == "R2_FAMILY_PAIN_DIAL_REFUSED"
    w = pain_dial(base, 5, 0.0)
    assert w["withdrawal"] == pytest.approx(base, rel=1e-15)
    assert w["damped"] == pytest.approx(base, rel=1e-15)
    d = pain_dial(base, 9, PAIN_DIAL_KAPPA)
    assert d["damped"] < base
    assert d["damped"] >= PHI_INV
    assert d["damping_fraction"] == pytest.approx(1.0 - PHI_INV, rel=1e-12)
    assert d["withdrawal"] == pytest.approx(base, rel=1e-15)


# -- the bad-key REFUSAL ---------------------------------------------------
@pytest.mark.parametrize("fn,key", [
    (run_reshape, "not-a-module"),
    (run_deliver, "not-a-module"),
    (run_heart, "not-a-module"),
    (run_reshape, "pain"),
    (run_deliver, "cancer"),
    (run_heart, "genomic"),
])
def test_a_bad_key_is_refused(fn, key):
    """An unknown module / a cross-family dispatch is REFUSED (never an
    invented module, Law 171)."""
    doc = fn(key)
    assert doc["refused"] is True
    assert doc["ok"] is False
    assert doc["refusal_code"] == "R2_FAMILY_UNKNOWN_MODULE_REFUSED"
    assert doc["floor"] == PHI_INV
    assert doc["deep_floor"] == VOID_GUARD
    assert "REFUSED" in doc["refusal_reason"]


# -- the dataset / the clock (the design's §5.1 + §6) ----------------------
def test_the_ecg_lane_calibrates_each_heart_module():
    """The design's explicit ECG-lane -> heart-module mapping."""
    assert SPECS["valve"].ecg_lane == "brugada_huca"
    assert SPECS["rhythm"].ecg_lane == "mitdb"
    assert SPECS["muscle"].ecg_lane == "mitdb+cachet_cadb_mini"
    assert SPECS["fluid"].ecg_lane == "sph_mini"
    for key in ("eyes", "cancer", "genomic", "precision"):
        assert SPECS[key].ecg_lane is None
    assert "mitdb" in SPECS["pain"].ecg_lane


def test_the_clock_classes():
    """The emergency modules (Pain / Rhythm / Fluid) vs the slow ones."""
    emergency = {k for k in MODULE_KEYS if SPECS[k].clock == "emergency"}
    slow = {k for k in MODULE_KEYS if SPECS[k].clock == "slow"}
    assert emergency == {"pain", "rhythm", "fluid"}
    assert slow == {"eyes", "cancer", "genomic", "precision", "valve",
        "muscle"}


def test_the_genomic_helix_geometry_holds(docs):
    """The genomic module's golden-angle geometry (137.5° / 36° per base)."""
    proto = docs["genomic"]["protocol"]
    assert doc_checks(docs["genomic"], "golden_angle_holds") is True
    assert doc_checks(docs["genomic"], "base_pair_twist_holds") is True
    assert proto["helix"]["golden_angle_deg"] == pytest.approx(137.5, abs=0.1)
    assert proto["helix"]["base_pair_twist_deg"] == 36.0


def test_the_precision_release_is_full_and_the_off_target_is_at_ground(docs):
    """The precision module: the target gets the full ΔC_zap; the off-target
    readings stay at the ground."""
    doc = docs["precision"]
    proto = doc["protocol"]
    assert doc_checks(doc, "zap_fires") is True
    assert doc_checks(doc, "full_dose") is True
    assert doc_checks(doc, "off_target_at_ground") is True
    assert proto["release"]["delta_zap"] > 0.0
    assert proto["off_target"]


def doc_checks(doc: dict, name: str) -> bool:
    """The module's check by name (a test helper)."""
    return bool(doc["checks"][name])


# -- the whole family ------------------------------------------------------
def test_run_all_is_green():
    """The whole family (the nine modules) is green + sealed."""
    out = run_all()
    assert out["all_modules_ok"] is True
    assert out["n_modules"] == 9
    assert out["receipt"]["sha256"]
    for key in MODULE_KEYS:
        assert out["modules"][key]["all_checks_ok"] is True
        assert out["modules"][key]["refused"] is False


@pytest.mark.parametrize("kappa", KAPPAS)
def test_the_degenerate_limit_at_every_kappa(kappa):
    """κ→0 reproduces the built reading EXACTLY; the invariant is conserved
    at every κ; the module stays green."""
    doc = run_heart("rhythm", kappa=kappa)
    assert doc["degenerate_limit"]["ok"] is True
    assert doc["coherence_floor_kappa1"]["ok"] is True
    assert doc["invariant"]["conserved"] is True
    assert doc["all_checks_ok"] is True
