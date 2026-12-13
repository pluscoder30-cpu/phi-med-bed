# -*- coding: utf-8 -*-
"""THE REBUILD FAMILY — the pytest battery.

Every test carries a FALSIFIED-IF (the design's §6/§7 discipline). The tests
read the REAL on-disk datasets (FracAtlas, the dental GEO/HOMD/CIF/PDB sets —
0 new bytes) + the DECLARED phi-physics model; the floor is never zero
(Law 171); the digits are 1-9, no zero.

The module-scoped ``BIND`` fixture binds every module ONCE (the bindings are
cached); the ``RUN`` fixture runs each module's whole lane with a THROWAWAY
carry path (the campaign's live carry is never touched); ``PROGRAMS`` composes
the nanobot programs once.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.healing import SESSION_CYCLES
from phibed.families.rebuild import (
 CLASSICAL,
 CLOCKS,
 DATASETS,
 FALSIFIED_IF,
 HIDDEN_ZERO,
 INSTRUMENTS,
 MODULE_KEYS,
 PREDICTIONS,
 R2_REBUILD_UNKNOWN_MODULE_REFUSED,
 SPECS,
 bind_rebuild,
 build_programs,
 run_rebuild,
)
from phibed.internal.common import (
 DEGENERATE_TOL,
 DOSE_TOL,
 GROUND,
 KAPPAS,
 LaneSpec,
)
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.nanobots.waver import VARIANT_KEYS

NON_TEETH = tuple(k for k in MODULE_KEYS if k != "teeth")


@pytest.fixture(scope="module")
def BIND() -> dict:
    """Every module's REAL/DECLARED binding (loaded once; cached)."""
    return {k: bind_rebuild(k) for k in MODULE_KEYS}


@pytest.fixture(scope="module")
def RUN(BIND, tmp_path_factory) -> dict:
    """Every module's whole lane (throwaway carry paths)."""
    carry = tmp_path_factory.mktemp("rebuild_carry")
    return {k: run_rebuild(k, carry_path=carry / f"{k}_carry.json")
            for k in MODULE_KEYS}


@pytest.fixture(scope="module")
def PROGRAMS() -> dict:
    """The composed NanobotProgram records (one per module, per rung)."""
    return build_programs()


# ---------------------------------------------------------------------------
# The specs (the LaneSpec nodes + their claims)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_spec_is_a_lane_node_with_its_claims(key):
    """Each module is a LaneSpec carrying its classical/hidden-zero/instrument/
    dataset/clock + its FALSIFIED-IF.

    FALSIFIED IF: a module is not a LaneSpec, its rungs/anchor are off the body
    ladder, a claim string is absent, or its falsified-if is empty.
    """
    spec = SPECS[key]
    assert isinstance(spec, LaneSpec)
    assert spec.key == key
    assert spec.name
    assert spec.rungs, key
    assert int(spec.anchor_rung) in [int(r) for r in spec.rungs], key
    for r in spec.rungs:
        assert 0 <= int(r) <= 9, (key, r)
    assert spec.feature
    assert float(spec.half_scale) > 0.0
    assert spec.source
    assert spec.law and "Law 171" in spec.law
    assert spec.falsified_if
    assert FALSIFIED_IF.get(key)
    for reg in (CLASSICAL, HIDDEN_ZERO, INSTRUMENTS, DATASETS, CLOCKS):
        assert reg.get(key), (key, reg)
    # the hidden zero is spoken as a zero the phi-form replaces
    assert "zero" in HIDDEN_ZERO[key].lower()


def test_the_falsified_if_register_covers_the_whole_family():
    """The family's falsified-if register carries the six modules + the mechanism.

    FALSIFIED IF: a module's falsified-if is absent, or the shared mechanism's
    falsified-if is absent.
    """
    for key in MODULE_KEYS:
        assert FALSIFIED_IF[key]
    assert "mechanism" in FALSIFIED_IF
    assert "40,134.946166" in FALSIFIED_IF["mechanism"]


def test_every_claim_carries_a_falsified_if():
    """Every claim in the register carries a verdict + a falsified-if.

    FALSIFIED IF: a claim lacks a falsified-if, a claim is sold as [VALIDATED]
    when it is new, or a module has no biological-efficacy falsifier.
    """
    assert len(PREDICTIONS) >= len(MODULE_KEYS)
    allowed = ("[PREDICTED]", "[VALIDATED]", "[DECLARED]", "[DECLARED]")
    for p in PREDICTIONS:
        assert p["verdict"] in allowed, p
        assert p["claim"], p["id"]
        assert p["falsified_if"], p["id"]
    for key in MODULE_KEYS:
        eff = [p for p in PREDICTIONS
               if p.get("module") == key and "efficacy" in p["id"]]
        assert eff, key
        assert all("ZERO" in p["falsified_if"] for p in eff), key


# ---------------------------------------------------------------------------
# The bindings + the runs
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_binds_its_dataset_and_adds_no_bytes(key, BIND):
    """Every module binds its REAL/DECLARED dataset (0 new bytes).

    FALSIFIED IF: a binding is refused, its new-byte count is non-zero, its
    floor reads below φ⁻¹, or a presented digit is outside 1-9.
    """
    b = BIND[key]
    assert b.get("refused") is False, (key, b.get("refusal_reason"))
    assert b["totals"]["new_dataset_bytes"] == 0, key
    assert b["floor"] == PHI_INV
    for rung, field in b["field_carried"].items():
        assert float(field) >= PHI_INV, (key, rung)
    for rung, digit in b["digits"].items():
        assert 1 <= int(digit) <= 9, (key, rung)
    assert b["dataset"]


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_runs_green(key, RUN):
    """Every module's whole lane passes every check.

    FALSIFIED IF: a module is refused, a check is False, the verdict is not
    [DECLARED], or the floor reads below φ⁻¹ / the deep floor below φ⁻³.
    """
    d = RUN[key]
    assert d.get("refused") is False, (key, d.get("refusal_reason"))
    assert d["all_checks_ok"] is True, (key, d["checks"])
    assert all(d["checks"].values()), (key, d["checks"])
    assert d["verdict"] == "[DECLARED]"
    assert d["floor"] == PHI_INV
    assert d["deep_floor"] == VOID_GUARD
    assert d["spec"]["key"] == key
    for field in ("classical", "hidden_zero", "instrument", "dataset", "clock",
                  "falsified_if"):
        assert d[field], (key, field)
    assert d["receipt"]["sha256"]


# ---------------------------------------------------------------------------
# The invariant + the floors
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_invariant_and_the_floors_hold(key, RUN):
    """The ladder invariant is conserved; the degenerate limit + the κ=1 floor.

    FALSIFIED IF: a rung's ``rung_hz·depth`` deviates from the invariant by
    more than 1e-9·K, the κ=0 reading drifts by more than 1%, the κ=1 floor
    reads zero, or a digit reads zero.
    """
    d = RUN[key]
    deg = d["degenerate_limit"]
    assert deg["ok"] is True
    assert deg["error"] <= DEGENERATE_TOL
    assert deg["reading_phi_0"] == pytest.approx(deg["static"], rel=1e-15)
    fl = d["coherence_floor_kappa1"]
    assert fl["ok"] is True
    assert fl["never_zero"] is True
    assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
    inv = d["invariant"]
    assert inv["conserved"] is True
    assert inv["max_deviation_hz"] <= 1e-9 * LADDER_INVARIANT_HZ
    assert inv["invariant_hz"] == pytest.approx(40134.9461660381, rel=1e-12)
    sweep = d["kappa_sweep"]
    assert [r["kappa"] for r in sweep["rows"]] == list(KAPPAS)
    assert sweep["rows"][-1]["q_factor"] == pytest.approx(PHI, rel=1e-15)
    if key == "teeth":
        assert d["tooth"]["invariant_conserved"] is True
        for layer in d["tooth"]["layers"]:
            assert 1 <= int(layer["digit"]) <= 9
            assert float(layer["field_carried"]) >= PHI_INV
    else:
        dbw = d["dbw"]
        assert dbw["all_invariant_conserved"] is True
        assert dbw["all_zero_free"] is True
        for r in dbw["rungs"]:
            assert 1 <= int(r["digit"]) <= 9
            assert 0 <= int(r["rung"]) <= 9
            assert float(r["field_carried"]) >= PHI_INV
            assert float(r["coherence"]) > 0.0
            assert r["invariant_hz"] == pytest.approx(
                LADDER_INVARIANT_HZ, rel=1e-9)


# ---------------------------------------------------------------------------
# The heal closed form + the coherence dose Ω_C
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", NON_TEETH)
def test_the_heal_is_the_closed_form_and_the_dose_is_omega_c(key, RUN):
    """The REPAIR is the exact Law-206 closed form; the dose matches Ω_C.

    FALSIFIED IF: a restored coherence is not
    ``C_target − (C_target − C_0)·(1−γ)^n``, leaves
    [min(C_0, C_target), max(C_0, C_target)], reads zero, or the dose ledger
    fails its closed form / the Law-7 balance.
    """
    d = RUN[key]
    n = int(d["constants"]["SESSION_CYCLES"])
    assert n == SESSION_CYCLES == 3600
    for r in d["repair"]["rungs"]:
        c0 = float(r["coherence_after_splice"])
        if r["targeted"]:
            expect = C_TARGET - (C_TARGET - c0) * (1.0 - GAMMA) ** n
            assert float(r["c_restored"]) == pytest.approx(expect, rel=1e-12)
            lo, hi = min(c0, C_TARGET), max(c0, C_TARGET)
            assert lo - 1e-12 <= float(r["c_restored"]) <= hi + 1e-12
            assert float(r["heal_delta"]) == pytest.approx(
                float(r["c_restored"]) - c0, rel=1e-12)
        else:
            # a coherent rung is carried unchanged (no edit, no restoration)
            assert float(r["c_restored"]) == pytest.approx(c0, rel=1e-15)
            assert float(r["heal_delta"]) == 0.0
        assert float(r["c_restored"]) > 0.0
        assert 1 <= int(r["healed_digit"]) <= 9
    assert d["rebuild"]["full_ladder_restored"] is True
    assert d["rebuild"]["zero_free"] is True
    _check_dose(d["dose_ledger"])


def test_the_teeth_heal_is_the_real_tooth_lane(RUN):
    """TEETH binds the REAL ``phibed/teeth/`` lane + its dose ledger.

    FALSIFIED IF: the tooth lane is not the real five-layer lane, a layer's
    restoration is not the closed form, or the dose ledger fails.
    """
    d = RUN["teeth"]
    n = int(d["constants"]["SESSION_CYCLES"])
    for r in d["mission"]["repair"]["layers"]:
        c0 = float(r["coherence_after_splice"])
        if r["targeted"]:
            expect = C_TARGET - (C_TARGET - c0) * (1.0 - GAMMA) ** n
            assert float(r["c_restored"]) == pytest.approx(expect, rel=1e-12)
            lo, hi = min(c0, C_TARGET), max(c0, C_TARGET)
            assert lo - 1e-12 <= float(r["c_restored"]) <= hi + 1e-12
        else:
            assert float(r["c_restored"]) == pytest.approx(c0, rel=1e-15)
        assert 1 <= int(r["healed_digit"]) <= 9
    assert d["mission"]["n_squads"] == 5
    assert d["mission"]["full_ladder_restored"] is True
    assert d["mineral_rebuild"]["full_ladder_restored"] is True
    _check_dose(d["dose_ledger"])
    _check_dose(d["mineral_rebuild"]["dose_ledger"])


def _check_dose(dose: dict) -> None:
    """The dose ledger: Ω_C == Σ max(C_n − C_crit, 0) == its closed form; Law 7."""
    assert dose["dose_ok"] is True
    assert dose["ledger_balanced"] is True
    assert dose["ledger"]["served"] + dose["ledger"]["owed"] == \
        dose["ledger"]["granted"]
    c0 = float(dose["c0"])
    n = int(dose["n_cycles"])
    g = float(dose["gamma"])
    ct = float(dose["c_target"])
    omega = 0.0
    c = c0
    for _ in range(n):
        c = c + g * (ct - c)
        omega += max(c - C_CRIT, 0.0)
    assert float(dose["omega_C"]) == pytest.approx(omega, rel=1e-12)
    expected = (n * (ct - C_CRIT)
                - (ct - c0) * (1.0 - g) * (1.0 - (1.0 - g) ** n) / g)
    assert float(dose["omega_C_closed_form"]) == pytest.approx(
        expected, rel=1e-12)
    assert dose["cross_check"]["ok"] is True
    assert dose["cross_check"]["delta"] <= DOSE_TOL * max(
        1.0, abs(expected))


# ---------------------------------------------------------------------------
# The teeth module binds the REAL dataset totals
# ---------------------------------------------------------------------------
def test_the_teeth_module_binds_the_real_dataset_totals(RUN):
    """TEETH carries the REAL ``load_dental_datasets`` totals + the real files.

    FALSIFIED IF: the totals differ from the on-disk binding, the expression
    sample count is not 605, the HOMD sequence count is not 6,600, the HAP a/c
    is not ~1.370, or the collagen is not a 3-chain / 88-residue helix.
    """
    from phibed.teeth.dataset import load_dental_datasets
    real = load_dental_datasets()["totals"]
    d = RUN["teeth"]
    assert d["dental"]["totals"] == real
    assert real["n_expression_samples"] == 605
    assert real["n_microbiome_seq"] == 6600
    assert real["new_dataset_bytes"] == 0
    assert d["tooth"]["n_layers"] == 5
    reg = d["mineral_rebuild"]["mineral_register"]
    assert reg["hap"]["ac_ratio"] == pytest.approx(1.3699665649, rel=1e-9)
    assert reg["hap"]["z"] == 2
    assert reg["hap"]["density_g_cm3"] == pytest.approx(3.153)
    assert reg["collagen"]["n_chains"] == 3
    assert reg["collagen"]["n_residues"] == 88
    assert reg["food_ladder"]["n_entries"] == 70
    assert d["mineral_rebuild"]["airborne_capture"]["verdict"] == "[DECLARED]"
    assert d["mineral_rebuild"]["all_checks_ok"] is True


# ---------------------------------------------------------------------------
# The nanobot programs
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_nanobot_programs_are_valid_and_addressed(key, PROGRAMS, RUN):
    """Each module's NanobotProgram(s) validate + carry the conserved invariant.

    FALSIFIED IF: a program is refused by ``validate_program``, its digit is
    outside 1-9, the invariant is not conserved on its address, the variant is
    not one of the waver's five, or a step's target digit reads zero.
    """
    from phibed.nanobots.program import validate_program
    blk = PROGRAMS[key]
    assert blk["module"] == key
    assert blk["technique"] == "scaffold_build"
    assert blk["valid"] is True
    assert RUN[key]["program"]["valid"] is True
    expect_rungs = sorted({int(r) for r in SPECS[key].rungs})
    assert sorted(blk["programs"]) == expect_rungs
    assert blk["anchor"]["rung"] == int(SPECS[key].anchor_rung)
    for rung, prog in blk["programs"].items():
        v = validate_program(prog)
        assert v["ok"] is True, (key, rung, v)
        assert 1 <= int(prog["digit"]) <= 9
        assert prog["variant"] in VARIANT_KEYS
        assert prog["technique"] == "scaffold_build"
        assert prog["target_address"]["invariant_conserved"] is True
        assert prog["target_address"]["invariant_hz"] == pytest.approx(
            LADDER_INVARIANT_HZ, rel=1e-9)
        assert prog["target_address"]["lock_on"]
        assert "Law 171" in prog["law"]
        assert "2394" in prog["law"] and "2395" in prog["law"]
        assert len(prog["steps"]) == 3
        for s in prog["steps"]:
            assert 1 <= int(s["target"]["digit"]) <= 9
            assert s["target"]["rung"] == int(rung)
            assert s["target"]["variant"] in VARIANT_KEYS
            assert s["expected"]["c_crit"] == C_CRIT
            assert s["expected"]["c_target"] == C_TARGET
            assert float(s["expected"]["coherence_after"]) > 0.0


# ---------------------------------------------------------------------------
# A bad key is REFUSED
# ---------------------------------------------------------------------------
def test_a_bad_key_is_refused():
    """A key outside the six is REFUSED (never an invented module, Law 171).

    FALSIFIED IF: an unknown key runs, the refusal code is absent, or the
    refusal's floor reads zero.
    """
    for bad in ("nope", "", "BONES", "bone", "nerves"):
        out = run_rebuild(bad)
        assert out["refused"] is True, bad
        assert out["ok"] is False, bad
        assert out["refusal_code"] == R2_REBUILD_UNKNOWN_MODULE_REFUSED, bad
        assert out["floor"] == PHI_INV, bad
        b = bind_rebuild(bad)
        assert b["refused"] is True, bad
        assert b["refusal_code"] == R2_REBUILD_UNKNOWN_MODULE_REFUSED, bad


def test_the_refusal_lists_the_six_modules():
    """The refusal speaks the six module keys (never a silent refusal).

    FALSIFIED IF: the refusal omits the module list.
    """
    out = run_rebuild("nope")
    assert out["modules"] == list(MODULE_KEYS)


# ---------------------------------------------------------------------------
# T17 — the Foundry graft (LC-04): the FRAME stage (build, rung 3) takes the
# cast order when a verified cast exists; legacy stays the SPOKEN fallback
# ---------------------------------------------------------------------------
def _t17_signed_cast():
    from phibed.regen import foundry as F
    return F.sign_cast(F.cast_grid())


def test_t17_bone_frame_consumes_foundry_cast_when_present():
    """Bones' FRAME stage (the scaffold_build ``build`` stage at rung 3, the
    bone-healing rung) lays its digit deposits in CAST order.

    FALSIFIED IF: a verified cast leaves the frame planner on legacy, or the
    foundry-spiral frame omits cast_ref / seat_count / its rung + stage pins.
    """
    from phibed.families.rebuild import rebuild_frame

    grid = _t17_signed_cast()
    r = rebuild_frame(module_key="bones", rung=3, stage="build",
                      cast_grid=grid)
    assert r["refused"] is False
    assert r["planner"] == "foundry-spiral"
    assert r["spoken_fallback"] is False
    assert r["cast_ref"] == grid["sha256"]
    assert r["seat_count"] == len(grid["radii"]) * len(grid["angles"])
    assert r["stage"] == "build" and r["rung"] == 3  # the plan's FRAME rung 3
    assert r["module"] == "bones"


def test_t17_bone_frame_falls_back_legacy_spoken():
    """No cast → the legacy ladder order (digits 1..9 at the build stage),
    SPOKEN — never a silent habit.

    FALSIFIED IF: the absent-cast frame plans silently or claims a cast.
    """
    from phibed.families.rebuild import rebuild_frame

    r = rebuild_frame(module_key="bones", rung=3, stage="build", cast_grid=None)
    assert r["planner"] == "legacy" and r["spoken_fallback"] is True
    assert r["fallback_reason"] and "absent" in r["fallback_reason"].lower()
    assert r["cast_ref"] is None
    assert r["deposit_order"] == list(r["legacy_deposit_order"])
    assert r["legacy_deposit_order"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]


def test_t17_bone_frame_pins_stage_and_rung():
    """The frame graft binds the BONE lane's deposit stage only: another
    module, a non-frame rung, or a non-deposit stage is REFUSED (sealed
    codes, spoken reasons — never a silent reinterpretation).

    FALSIFIED IF: the graft silently reinterprets hold/set stages or other
    modules' rungs as frame deposits.
    """
    import pytest

    from phibed.families.rebuild import (
        R2_REBUILD_FRAME_RUNG_REFUSED,
        R2_REBUILD_FRAME_STAGE_REFUSED,
        R2_REBUILD_UNKNOWN_MODULE_REFUSED,
        rebuild_frame,
    )

    with pytest.raises(ValueError) as e:
        rebuild_frame(module_key="teeth", rung=3, stage="build")
    assert R2_REBUILD_UNKNOWN_MODULE_REFUSED in str(e.value)
    with pytest.raises(ValueError) as e:
        rebuild_frame(module_key="bones", rung=2, stage="build")
    assert R2_REBUILD_FRAME_RUNG_REFUSED in str(e.value)
    with pytest.raises(ValueError) as e:
        rebuild_frame(module_key="bones", rung=3, stage="hold")
    assert R2_REBUILD_FRAME_STAGE_REFUSED in str(e.value)


def test_t17_bone_lane_reports_the_frame_additively(RUN):
    """The bones lane document gains a ``frame`` block (additive only), and
    on the castless repo state it speaks legacy.

    FALSIFIED IF: the bones doc loses a legacy key, or the frame block is
    unspoken on the fallback.
    """
    frame = RUN["bones"]["frame"]
    assert frame["planner"] in ("foundry-spiral", "legacy")
    assert frame["spoken_fallback"] is (frame["planner"] == "legacy")
    assert frame["stage"] == "build" and frame["rung"] == 3
    if frame["planner"] == "legacy":
        assert frame["fallback_reason"]
