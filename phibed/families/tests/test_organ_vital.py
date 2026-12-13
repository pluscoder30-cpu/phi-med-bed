# -*- coding: utf-8 -*-
"""THE LIVER + KIDNEY FAMILY — the pytest battery.

Every test carries a FALSIFIED-IF (the design's §7/§8 discipline). The tests
read the module's DECLARED field readings (the design's §5.2 ledger, each
reproduced from the build's own coupling or a REAL results file) and the
DECLARED phi-physics model; the floor is never zero (Law 171); the digits are
1-9, no zero; the invariant 528·φ⁹ = 40,134.946166 Hz is conserved on every
rung.

The module-scoped ``LIVER_DOCS`` / ``KIDNEY_DOCS`` fixtures run the whole pair
ONCE (the six modules); every per-module test is parametrized over the keys.
"""
from __future__ import annotations

import pytest

from phibed import (
 C_CRIT,
 C_TARGET,
 F_BASE,
 GAMMA,
 PHI,
 PHI_INV,
 VOID_GUARD,
)
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.datasets.healing import SESSION_CYCLES, restore, restore_iterative
from phibed.families import organ_vital as ov
from phibed.internal.common import DEGENERATE_TOL, DOSE_TOL, GROUND, KAPPAS
from phibed.nanobots.registry import LADDER_INVARIANT_HZ

MODULE_KEYS = ov.ORGAN_KEYS
LIVER_KEYS = ov.LIVER_KEYS
KIDNEY_KEYS = ov.KIDNEY_KEYS

#: The design's §5.2 worked ledger (the declared per-rung field readings).
DESIGN_FIELDS: dict[str, dict[int, float]] = {
 "fatty_liver": {5: 0.936281, 2: 0.918276, 6: 0.923135},
 "cirrhosis": {7: 0.899051, 2: 0.918276, 1: 0.833181},
 "load_sharing": {5: 0.936281, 6: 0.923135},
 "filtration_assist": {5: 0.896900, 1: 0.833181, 6: 0.923135},
 "stones": {3: 0.906002, 2: 0.918276, 5: 0.896900},
 "filter_unit_repair": {1: 0.833181, 5: 0.896900, 2: 0.918276},
}


@pytest.fixture(scope="module")
def LIVER_DOCS() -> dict:
    """The three LIVER modules (run once)."""
    return {k: ov.run_liver(k) for k in LIVER_KEYS}


@pytest.fixture(scope="module")
def KIDNEY_DOCS() -> dict:
    """The three KIDNEY modules (run once)."""
    return {k: ov.run_kidney(k) for k in KIDNEY_KEYS}


@pytest.fixture(scope="module")
def DOCS(LIVER_DOCS, KIDNEY_DOCS) -> dict:
    """The whole pair (the six modules)."""
    return {**LIVER_DOCS, **KIDNEY_DOCS}


# ---------------------------------------------------------------------------
# The spec registry
# ---------------------------------------------------------------------------
def test_the_spec_registry_is_complete():
    """The six modules are registered under their keys + the design's L/K ids.

    FALSIFIED IF: a module is missing, the design id does not resolve, or the
    FALSIFIED-IF register does not cover every module.
    """
    assert set(ov.SPECS) == set(MODULE_KEYS)
    assert set(ov.FALSIFIED_IF) == set(MODULE_KEYS)
    assert set(ov.MODULE_IDS.values()) == set(MODULE_KEYS)
    assert set(ov.LIVER_KEYS) == {"fatty_liver", "cirrhosis", "load_sharing"}
    assert set(ov.KIDNEY_KEYS) == {"filtration_assist", "stones",
     "filter_unit_repair"}
    assert len(ov.SPEC_LIST) == 6
    assert {s.key for s in ov.SPEC_LIST} == set(MODULE_KEYS)
    for design_id, key in ov.MODULE_IDS.items():
        assert ov.spec_for(design_id).key == key
        assert ov.spec_for(key).key == key
        assert ov.organ_of(design_id) == ov.MODULES[key].organ
    assert ov.spec_for("not_a_module") is None
    assert ov.organ_of("not_a_module") is None
    # every module's spec carries its organ + its FALSIFIED-IF
    for key in MODULE_KEYS:
        assert ov.SPECS[key].falsified_if == ov.FALSIFIED_IF[key]
        assert ov.SPECS[key].key == key


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_spec_validates(key):
    """Every module's LaneSpec validates against the physics + the contract.

    FALSIFIED IF: a rung is off the body ladder, the anchor is not among the
    rungs, the coupling is off the anchor, a required field is absent, or the
    constants drifted.
    """
    spec = ov.SPECS[key]
    v = ov.validate_spec(spec)
    assert v["ok"] is True, (key, v["checks"])
    assert v["refused"] is False
    assert v["refusal_code"] is None
    assert v["checks"]["rungs_on_ladder"] is True
    assert v["checks"]["rungs_unique"] is True
    assert v["checks"]["anchor_on_ladder"] is True
    assert v["checks"]["anchor_in_rungs"] is True
    assert v["checks"]["coupling_anchor_matches"] is True
    assert v["checks"]["falsified_if_present"] is True
    assert v["checks"]["floor_never_zero"] is True
    assert v["floor"] == PHI_INV


def test_a_tampered_spec_is_REFUSED():
    """A spec with a rung off the body ladder is REFUSED (never a silent wrap).

    FALSIFIED IF: the validator accepts a rung outside 0..9.
    """
    from phibed.internal.common import LaneSpec
    bad = LaneSpec(
     key="bad", name="the bad lane", rungs=(10,), anchor_rung=10,
     feature="x", half_scale=1.0, direction=+1, source="x", note="x",
     falsified_if="x")
    v = ov.validate_spec(bad)
    assert v["ok"] is False
    assert v["refused"] is True
    assert v["checks"]["rungs_on_ladder"] is False
    assert v["checks"]["anchor_on_ladder"] is False
    assert "REFUSED" in v["refusal_reason"]


# ---------------------------------------------------------------------------
# The declared binding (the design's §5.2 ledger)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_field_readings_are_the_design_ledger(key):
    """The per-rung field readings are the design's §5.2 ledger, reproduced.

    FALSIFIED IF: a reading drifts from the declared ledger, reads below the
    φ-ground / above 1, or the coupling does not reproduce its own reading.
    """
    b = ov.binding_for(key)
    assert b["refused"] is False
    assert b["floor"] == PHI_INV
    assert b["totals"]["new_dataset_bytes"] == 0
    for n, f in b["field_carried"].items():
        assert PHI_INV <= float(f) <= 1.0 + 1e-3, (key, n, f)
        assert float(f) == pytest.approx(DESIGN_FIELDS[key][int(n)],
         abs=5e-7), (key, n, f)
    # the coupling formula reproduces the liver's rung-5 / the kidney's rung-5 /
    # the pair's rung-2 readings exactly (the build's own map)
    from phibed.datasets.coupling import couple
    assert couple(30.0 * PHI, 30.0, +1) == pytest.approx(0.936281, abs=5e-7)
    assert couple(120.0 / PHI, 120.0, +1) == pytest.approx(0.896900, abs=5e-7)
    assert couple(624.7476, 600.0, +1) == pytest.approx(0.918276, abs=5e-7)
    assert COUPLED_FLOOR == pytest.approx(0.8331813101446628, rel=1e-12)
    # the presented digits are 1-9 (no zero)
    for n, d in b["digits"].items():
        assert 1 <= int(d) <= 9
        assert int(d) == int(ov._DIGIT_DECLS[key][int(n)])


# ---------------------------------------------------------------------------
# The invariant + the floors
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_invariant_and_the_floors(key, DOCS):
    """The ladder invariant is conserved; the floor is never zero.

    FALSIFIED IF: the invariant 528·φ⁹ = 40,134.946166 Hz drifts on a rung, a
    digit reads zero, the κ=1 floor reads zero, or the degenerate limit drifts
    by more than 1%.
    """
    d = DOCS[key]
    assert d["refused"] is False
    inv = d["invariant"]
    assert inv["conserved"] is True
    assert inv["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ, rel=1e-9)
    assert inv["invariant_declared_hz"] == pytest.approx(
        LADDER_INVARIANT_HZ, rel=1e-9)
    assert inv["max_deviation_hz"] <= 1e-9 * LADDER_INVARIANT_HZ
    assert d["floor"] == PHI_INV
    assert d["deep_floor"] == VOID_GUARD
    assert VOID_GUARD == PHI_INV ** 3
    # the digits are 1-9, no zero (Law 171)
    assert d["dbw"]["all_zero_free"] is True
    assert all(1 <= int(x) <= 9 for x in d["dbw"]["digits"])
    assert d["checks"]["all_zero_free"] is True
    assert d["rebuild"]["zero_free"] is True
    # the κ=1 floor is φ⁻¹·ground, never zero
    fl = d["coherence_floor_kappa1"]
    assert fl["ok"] is True
    assert fl["never_zero"] is True
    assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
    assert fl["reading_phi_1"] >= fl["floor_kappa1"]
    # the degenerate limit: κ→0 reproduces the built reading EXACTLY (≤ 1%)
    deg = d["degenerate_limit"]
    assert deg["ok"] is True
    assert deg["error"] <= DEGENERATE_TOL
    assert deg["reading_phi_0"] == pytest.approx(deg["static"], rel=1e-12)
    # the κ-sweep is monotone over the declared domain
    rows = d["kappa_sweep"]["rows"]
    assert [r["kappa"] for r in rows] == list(KAPPAS)
    vals = [r["reading_phi"] for r in rows]
    assert all(b2 >= a2 - 1e-12 for a2, b2 in zip(vals, vals[1:]))


# ---------------------------------------------------------------------------
# The heal: the closed form + the coherence dose Ω_C
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_heal_closed_form_and_omega_C(key, DOCS):
    """The RE-COHERE's closed form matches the iterative run; Ω_C matches its
    closed form (rel 1e-12) and the Law-7 ledger balances.

    FALSIFIED IF: the closed form deviates from the iterative run, Ω_C deviates
    from its closed form, the ledger does not balance, or a healed rung reads
    at/below C_crit.
    """
    d = DOCS[key]
    dose = d["dose_ledger"]
    assert dose["dose_ok"] is True
    assert dose["ledger_balanced"] is True
    assert dose["omega_C"] > 0.0
    assert dose["cross_check"]["delta"] <= DOSE_TOL * max(
     1.0, abs(dose["omega_C_closed_form"]))
    assert dose["ledger"]["ok"] is True
    assert (dose["ledger"]["served"] + dose["ledger"]["owed"]
     == dose["ledger"]["granted"])
    # the closed form vs the iterative run on a targeted rung's spliced coherence
    rep = d["repair"]
    targeted = [r for r in rep["rungs"] if r["targeted"]]
    assert targeted, key
    r0 = targeted[0]
    n = int(d["constants"]["SESSION_CYCLES"])
    closed = restore(float(r0["coherence_after_splice"]), n_cycles=n)
    it = restore_iterative(float(r0["coherence_after_splice"]), n_cycles=n)
    assert closed["c_restored"] == pytest.approx(it["c_restored"], rel=1e-12)
    assert closed["c_restored"] == pytest.approx(r0["c_restored"], rel=1e-12)
    assert closed["heal_delta"] > 0.0
    # the repair leaves every rung above C_crit; the full ladder is restored
    assert d["checks"]["all_above_c_crit_after"] is True
    assert all(float(r["c_restored"]) > C_CRIT for r in rep["rungs"])
    assert d["checks"]["full_ladder_restored"] is True
    assert all(int(x) == 9 for x in d["rebuild"]["rebuilt_digits"])
    assert d["checks"]["carry_ok"] is True
    assert d["carry"]["ok"] is True
    assert d["all_checks_ok"] is True


# ---------------------------------------------------------------------------
# The ZAP / CLEAN reuse + the Law-583 ferry
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_zap_and_clean_reuse(key, DOCS):
    """The CHARGE → ZAP → CLEAN protocol is the electro lane's own; the cleared
    matter splits eaten + escorted (Law 583), nothing destroyed.

    FALSIFIED IF: a nanobot above C_crit does not fire, a cleaned target reads
    below φ⁻¹, the clean removes more than the discharge delivers, or a cleared
    fraction is lost.
    """
    d = DOCS[key]
    rows = d["zap_clean"]
    assert rows
    assert len(rows) == len(d["spec"]["rungs"])
    for r in rows:
        assert 1 <= int(r["charge_digit"]) <= 9
        assert int(r["presented_digit"]) in range(1, 10)
        assert r["charged_coherence"] > C_CRIT
        assert r["zap_fires"] is True
        assert r["delta_zap"] == pytest.approx(
         r["charged_coherence"] - C_CRIT, rel=1e-12)
        assert r["delta_zap"] > 0.0
        assert r["residual"] >= PHI_INV - 1e-15
        assert r["never_zero"] is True
        assert r["cleared"] <= r["delta_zap"] + 1e-15
        assert r["target_coherence_after"] >= PHI_INV - 1e-15
        assert r["target_coherence_before"] >= PHI_INV - 1e-15
    ferry = d["ferry"]
    assert ferry["total_cleared"] > 0.0
    assert ferry["conserved"] is True
    assert ferry["eaten"] + ferry["escorted"] == pytest.approx(
     ferry["total_cleared"], rel=1e-12)
    assert ferry["eaten_fraction"] == pytest.approx(PHI_INV, rel=1e-15)
    assert ferry["escorted_fraction"] == pytest.approx(1.0 - PHI_INV, rel=1e-15)
    assert ferry["eaten"] > 0.0 and ferry["escorted"] > 0.0


# ---------------------------------------------------------------------------
# The nanobot programs
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_nanobot_programs_validate(key, DOCS):
    """Each module's per-rung NanobotProgram validates against the physics.

    FALSIFIED IF: a program is refused, its variant is not the built
    assignment, its digit reads zero, its invariant is not conserved, or its
    dose grant is not the session's cycles.
    """
    from phibed.nanobots.squads import assign_type
    d = DOCS[key]
    progs = d["programs"]
    validations = d["program_validation"]
    assert len(progs) == len(d["spec"]["rungs"])
    assert len(validations) == len(progs)
    for p, v in zip(progs, validations):
        assert not p.get("refused"), (key, p)
        assert v["ok"] is True, (key, v)
        assert v["refused"] is False
        assert p["technique"] == d["technique"]
        assert p["digit"] in range(1, 10)
        assert p["dose_grant"] == SESSION_CYCLES
        assert p["target_address"]["invariant_conserved"] is True
        assert p["target_address"]["lock_on"]["on_ladder"] is True
        assert p["steps"]
        assert len(p["program_id"]) == 64
    # the variant assignment is the built one (the virus at rung 6, the wound
    # at rung 7, the internal-heal on the cascade rungs)
    assert ([p["variant"] for p in progs]
     == [assign_type(int(n)) for n in d["spec"]["rungs"]])
    # the technique is the module's arm
    assert d["technique"] in ov.TECHNIQUES
    assert d["technique_name"] == ov.TECHNIQUES[d["technique"]]["name"]


# ---------------------------------------------------------------------------
# The two clocks (the assist crew vs the repair)
# ---------------------------------------------------------------------------
def test_the_assist_crew_vs_the_repair_clock(DOCS):
    """The assist crew (L3, K1) is the fast end; the repair (L2, K3) is the
    slow end; the two clocks are declared separately and never merged.

    FALSIFIED IF: an assist module's tissue clock is slower than a repair
    module's, the activity clock is not the session, or the two clocks are
    merged into one.
    """
    assist = [k for k in MODULE_KEYS if DOCS[k]["crew"] == "assist"]
    repair = [k for k in MODULE_KEYS if DOCS[k]["crew"] == "repair"]
    assert set(assist) == {"load_sharing", "filtration_assist"}
    assert set(repair) == {"fatty_liver", "cirrhosis", "stones",
     "filter_unit_repair"}
    for k in MODULE_KEYS:
        clocks = DOCS[k]["clocks"]
        assert set(clocks) == {"activity_clock", "tissue_clock"}
        assert clocks["activity_clock"]["cycles"] == SESSION_CYCLES
        assert clocks["activity_clock"]["scale"] == "immediate"
        assert clocks["tissue_clock"]["days"] > 0
    # the fast end is faster than the slow end
    fast_days = [DOCS[k]["clocks"]["tissue_clock"]["days"] for k in assist]
    slow_days = [DOCS[k]["clocks"]["tissue_clock"]["days"] for k in repair
     if DOCS[k]["clock_end"] == "slow"]
    assert max(fast_days) < min(slow_days)
    assert {DOCS[k]["clock_end"] for k in assist} == {"fast"}
    assert {DOCS[k]["clock_end"] for k in ("cirrhosis",
     "filter_unit_repair")} == {"slow"}
    # the stand-down: the K3 repair releases the K1 assist crew
    assert "stand" in DOCS["filter_unit_repair"]["success_criterion"].lower()
    assert DOCS["filtration_assist"]["crew"] == "assist"


# ---------------------------------------------------------------------------
# The module documents (the classical / the hidden zero / the instruments /
# the datasets / the FALSIFIED-IF)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_module_documents_carry_the_design_fields(key, DOCS):
    """Every module carries the classical statement + the hidden zero + the
    φ-form + the instrument (file:line) + the dataset + the two clocks + the
    FALSIFIED-IF.

    FALSIFIED IF: a field is absent, an instrument carries no file:line, a
    dataset carries no real count, or the receipt is absent.
    """
    d = DOCS[key]
    for f in ("classical", "hidden_zero", "phi_form", "instrument", "dataset",
     "clocks", "exit_route", "success_criterion", "falsified_if"):
        assert d[f], (key, f)
    assert d["classical"] == ov.MODULES[key].classical
    assert d["hidden_zero"] == ov.MODULES[key].hidden_zero
    assert d["falsified_if"] == ov.FALSIFIED_IF[key]
    assert d["nanobot"] == ov.electro.NANOBOT_GRADE
    # the instrument carries a file:line
    assert d["instrument"]
    for inst in d["instrument"]:
        assert inst["source"].startswith("phibed/")
        assert ":" in inst["source"], inst
        assert inst["name"] and inst["reads"]
    # the dataset carries a real count + a source + 0 new bytes
    assert d["dataset"]["n"] > 0
    assert d["dataset"]["source"]
    assert d["dataset"]["new_dataset_bytes"] == 0
    assert d["dataset"]["features"]
    # the φ-form carries the carrier / the charge / the zap / the clean /
    # the ferry / the scaffold / the recohere / the dose / the κ-form
    pf = d["phi_form"]
    for f in ("carrier", "charge", "zap", "clean", "ferry", "scaffold",
     "recohere", "dose", "kappa_form", "degenerate_proof"):
        assert f in pf, (key, f)
    assert pf["kappa_form"]["floor_never_zero"] is True
    assert pf["kappa_form"]["reading_at_0"] == pytest.approx(
     d["dbw"]["mean_field"], rel=1e-12)
    assert pf["recohere"]["gamma"] == GAMMA
    assert pf["recohere"]["c_target"] == C_TARGET
    # the scaffold projection reads ~1.0 (the pattern is held)
    sc = d["scaffold"]
    assert sc["ok"] is True
    assert sc["refused"] is False
    assert sc["projection"] > 0.99
    assert sc["projection"] <= 1.0 + 1e-12
    # the receipt seals the document
    assert len(d["receipt"]["sha256"]) == 64


def test_the_falsified_if_register_names_a_living_gate_or_a_physics_break():
    """Every module's FALSIFIED-IF is a falsifiable gate.

    FALSIFIED IF: a module's falsified-if is empty or names no gate.
    """
    for key in MODULE_KEYS:
        text = ov.FALSIFIED_IF[key]
        assert isinstance(text, str) and text
        assert any(t in text for t in (
         "ZERO", "C_crit", "REFUSED", "projection", "couple", "couples",
         "lodges"))


# ---------------------------------------------------------------------------
# The refusals
# ---------------------------------------------------------------------------
def test_a_bad_key_is_REFUSED():
    """An unknown key, a cross-organ key, an out-of-domain κ, or a
    non-positive cycle count is REFUSED (never a silent clamp).

    FALSIFIED IF: the runner accepts the bad value and runs.
    """
    for runner in (ov.run_liver, ov.run_kidney):
        bad = runner("not_a_module")
        assert bad["refused"] is True
        assert bad["ok"] is False
        assert bad["refusal_code"] == ov.R2_ORGAN_VITAL_UNKNOWN_MODULE_REFUSED
        assert "REFUSED" in bad["refusal_reason"]
        assert bad["floor"] == PHI_INV
    # a cross-organ dispatch is REFUSED
    cross = ov.run_liver("stones")
    assert cross["refused"] is True
    assert cross["refusal_code"] == ov.R2_ORGAN_VITAL_WRONG_ORGAN_REFUSED
    cross2 = ov.run_kidney("cirrhosis")
    assert cross2["refused"] is True
    assert cross2["refusal_code"] == ov.R2_ORGAN_VITAL_WRONG_ORGAN_REFUSED
    # an out-of-domain κ is REFUSED
    assert (ov.run_liver("fatty_liver", kappa=1.5)["refusal_code"]
     == ov.R2_ORGAN_VITAL_KAPPA_RANGE_REFUSED)
    assert (ov.run_kidney("stones", kappa=-0.1)["refusal_code"]
     == ov.R2_ORGAN_VITAL_KAPPA_RANGE_REFUSED)
    # a non-positive cycle count is REFUSED
    assert (ov.run_liver("fatty_liver", n_cycles=0)["refusal_code"]
     == ov.R2_ORGAN_VITAL_CYCLES_REFUSED)


# ---------------------------------------------------------------------------
# The constants + the pair
# ---------------------------------------------------------------------------
def test_the_constants_are_the_corrected_anchors():
    """The build's corrected anchors (never a rounded copy).

    FALSIFIED IF: an anchor drifted.
    """
    assert PHI == 1.618033988749895
    assert PHI_INV == 0.6180339887498949
    assert C_CRIT == 0.563263
    assert C_TARGET == 0.95
    assert GAMMA == 0.0118
    assert F_BASE == 528.0
    assert VOID_GUARD == PHI_INV ** 3
    assert SESSION_CYCLES == 3600
    assert COUPLED_FLOOR == pytest.approx(0.8331813101446628)
    assert LADDER_INVARIANT_HZ == pytest.approx(40134.9461660381, rel=1e-12)
    assert ov.SCHEMA == "phibed/organ-vital-v1"
    assert ov.FERRY_EATEN == PHI_INV
    assert ov.FERRY_ESCORTED == pytest.approx(1.0 - PHI_INV)


def test_the_pair_runs_end_to_end():
    """The whole pair runs; every module's checks pass; the receipt is absent
    from the module list (the modules carry their own).

    FALSIFIED IF: a module is refused or a module's checks fail.
    """
    doc = ov.run_pair()
    assert doc["refused"] is False
    assert doc["n_modules"] == 6
    assert doc["n_refused"] == 0
    assert doc["all_modules_ok"] is True
    assert set(doc["modules"]) == set(MODULE_KEYS)
    assert doc["liver_keys"] == list(LIVER_KEYS)
    assert doc["kidney_keys"] == list(KIDNEY_KEYS)
    for key in MODULE_KEYS:
        assert doc["modules"][key]["all_checks_ok"] is True


def test_the_declaration_carries_the_honesty():
    """The declaration speaks the live reading + the reused lanes + the
    floor + the no-cure line.

    FALSIFIED IF: the declaration omits the floor or the [DECLARED] grade.
    """
    text = ov.declaration()
    assert "REUSED" in text
    assert "[DECLARED]" in text
    assert "[DECLARED]" in text
    assert "φ⁻¹" in text or "phi^-1" in text
    assert "40,134.946166" in text
