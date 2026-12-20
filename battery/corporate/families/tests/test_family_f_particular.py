# -*- coding: utf-8 -*-
"""Family F — Particular Standards (IEC 60601-2-XX): the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 75 tests in nine groups (bp_noninvasive 8 /
    ecg_cardiac 10 / defibrillator 8 / infusion_pump 10 / electrosurgical 8 /
    xray_radiation 10 / mri_compatibility 7 / surgical_closed_loop 7 /
    home_alarm_sustainability 7);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.  The scope is
    honest: no FIELD READING is zero; DISCRETE COUNTS are counts (a rung
    index, a DBW digit, a ledger quantity, a command count may be 0) and a
    zero DIFFERENCE / DEVIATION is exact agreement.

EVERY assertion runs against the build's OWN particular-standard faces — the
rung lane, the C(t) model, the φ-comb, the exposure-cap table, the
prescription compiler's gates, the D7 dose meter, the governor, the emergency
brake, the overseer, the direction-of-change comparator, the plan≡done ruler,
the session map, the atlas address book, the registry's carrier lattice, the
capture boundary, the ears, and the receipt chain.  The conversion is
[PREDICTED]; the external clauses are the CLAIM MAP, [DECLARED] — never sold
as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family F).
GROUP_SIZES = {"bp_noninvasive": 8, "ecg_cardiac": 10, "defibrillator": 8,
               "infusion_pump": 10, "electrosurgical": 8, "xray_radiation": 10,
               "mri_compatibility": 7, "surgical_closed_loop": 7,
               "home_alarm_sustainability": 7}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("BP_", "ECG_", "DEF_", "INF_", "ESU_", "XRY_", "MRI_",
                "SUR_", "HOM_")


# -- the RED convention ------------------------------------------------------
def test_family_f_carries_seventy_five_converted_tests():
    """The family module exists and carries the 75 converted tests."""
    from battery.corporate.families import family_f_particular as fam

    # the test's own GROUP_SIZES literal is a DRIFT GUARD: it must equal the
    # module's, or the family's group structure changed under the doc.
    assert GROUP_SIZES == fam.GROUP_SIZES, (GROUP_SIZES, fam.GROUP_SIZES)
    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 75
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_f_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_f_particular as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_f_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_f_particular as fam

    assert fam.PHI == PHI == 1.618033988749895
    assert fam.PHI_INV == PHI_INV == 0.6180339887498949
    assert fam.C_CRIT == C_CRIT == 0.563263
    assert fam.C_TARGET == C_TARGET == 0.95
    assert fam.GAMMA == GAMMA == 0.0118
    assert fam.VOID_GUARD == VOID_GUARD == pytest.approx(PHI_INV ** 3)
    # the φ⁻¹ floor conversion never returns a zero
    assert fam.phi_floor(0.0) == PHI_INV
    assert fam.phi_floor(-5.0) == PHI_INV
    assert fam.phi_floor(0.9) == pytest.approx(0.9)
    # the γ band is the at-target law (Law 206)
    assert fam.within_gamma(C_TARGET) is True
    assert fam.within_gamma(C_TARGET - GAMMA / 2.0) is True
    assert fam.within_gamma(C_CRIT) is False


# -- the verdict is COMPUTED from the actual result --------------------------
def test_family_f_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_f_particular as fam

    clause = fam._clause("IEC 60601-2-4:2010", "§201.12.1", "the criterion",
                         "the source")
    failing = fam._row("F_X", "defibrillator", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("F_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("F_Y", "defibrillator", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("F_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"
    passing["verdict"] = "FAIL"          # disagree with the passing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([passing])
    failing["verdict"] = "PASS"          # disagree with the failing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([failing])


def test_family_f_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading.

    THE WIDENED GUARD: the row's ``reading`` AND its assertion's ``actual``
    numeric leaves are scanned for a ``0`` / ``0.0``; a zero is a fail unless
    its key is a discrete count / index / ledger quantity or an
    exact-agreement deviation (the honest scope: no FIELD READING is zero;
    discrete counts are counts; a zero difference is exact agreement).  A
    prose ``expected`` that claims a zero value is a fail unless it names a
    count / a deviation.
    """
    from battery.corporate.families import family_f_particular as fam

    def zero_leaves(obj, path=""):
        if isinstance(obj, dict):
            for key, value in obj.items():
                yield from zero_leaves(
                    value, f"{path}.{key}" if path else str(key))
        elif isinstance(obj, (list, tuple)):
            for index, value in enumerate(obj):
                yield from zero_leaves(value, f"{path}[{index}]")
        elif (isinstance(obj, (int, float)) and not isinstance(obj, bool)
              and obj == 0):
            yield path, obj

    def leaf_key(path):
        return path.rsplit(".", 1)[-1].split("[", 1)[0]

    for row in fam.build_rows():
        a = row["assertion"]
        exp = a["expected"]
        assert not (isinstance(exp, (int, float)) and not isinstance(exp, bool)
                    and exp == 0), row
        assert a["actual"] is not None, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row
        assert row["reading"], row
        for container_name, container in (("reading", row["reading"]),
                                          ("actual", a["actual"])):
            for leaf_path, leaf_value in zero_leaves(container):
                key = leaf_key(leaf_path)
                if (key in fam.DISCRETE_COUNT_KEYS
                        or key in fam.DEVIATION_KEYS):
                    continue
                raise AssertionError(
                    f"{row['id']}: a conventional zero-reading at "
                    f"{container_name} {leaf_path} == {leaf_value!r}")
        if isinstance(exp, str):
            for match in fam._ZERO_PROSE_RE.finditer(exp):
                window = exp[max(0, match.start() - 48):
                             match.end() + 48].lower()
                assert any(marker in window
                           for marker in fam._COUNT_MARKERS), (
                    f"{row['id']}: a prose zero-assertion "
                    f"{match.group(0)!r} that is not a discrete count / a "
                    f"deviation")
    fam._validate_rows(fam.build_rows())   # the same rule, no raise


def test_family_f_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_f_particular as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 75, "[PREDICTED]": 75,
                      "[VERIFIED]": 75}, counts


def test_family_f_all_seventy_five_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own particular-standard
    faces."""
    from battery.corporate.families import family_f_particular as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 75
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_f_the_bp_pressure_lane_is_floored():
    """The BP pressure-lane readings floor at φ⁻¹; the over-pressure limit
    refuses as data; the exposure cap is the canonical 190/250 µT table."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "bp_noninvasive"]
    assert len(rows) == GROUP_SIZES["bp_noninvasive"]
    by_id = {r["id"]: r for r in rows}
    lane = by_id["BP_01"]["reading"]
    assert lane["min_coherence"] >= PHI_INV
    assert lane["min_coherence"] > C_CRIT
    assert by_id["BP_01"]["phi_anchor"] == "phi_inv"
    # the over-pressure limit refuses as data (the never-zero floor)
    assert by_id["BP_03"]["reading"]["code"] == "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["BP_03"]["phi_anchor"] == "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["BP_03"]["conversion_kind"] == "refusal"
    # the exposure cap table is 190/250 µT + the 100 µT ripple
    cap = by_id["BP_04"]["reading"]
    assert cap["default"] == 190.0 and cap["supervised"] == 250.0
    assert cap["ripple"] == 100.0
    # the missing reading is the φ-ground
    assert by_id["BP_05"]["reading"]["value"] == PHI_INV
    assert by_id["BP_05"]["reading"]["absent_spoken"] is True
    # the carrier pressure reading is never zero
    assert by_id["BP_06"]["reading"]["coherence_digit_1"] >= 1.0 / 9.0 - 1e-12
    assert by_id["BP_06"]["phi_anchor"] == "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    # the telemetry lead-off is SPOKEN (DROPPED, no invented reading)
    assert by_id["BP_08"]["reading"]["status"] == "DROPPED"
    assert by_id["BP_08"]["reading"]["reading_null"] is True


def test_family_f_the_ecg_cardiac_lane():
    """The ECG heart-rhythm lane: the rhythmic tissue class, the pacing /
    detection floors, the lead-off refusal."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "ecg_cardiac"]
    assert len(rows) == GROUP_SIZES["ecg_cardiac"]
    by_id = {r["id"]: r for r in rows}
    # the heart-rhythm lane is the atlas's rhythmic tissue class
    assert by_id["ECG_01"]["reading"]["heart"]["tissue_class"] == "rhythmic"
    assert by_id["ECG_01"]["reading"]["lane_coherence"] > C_CRIT
    # the QRS detection is the bounded C(t) model
    assert by_id["ECG_02"]["reading"]["c_min"] > C_CRIT
    assert by_id["ECG_02"]["reading"]["bounded"] is True
    # the heart-rate accuracy lands within-γ of C_TARGET
    assert by_id["ECG_03"]["reading"]["within_gamma"] is True
    # the pacing floor refuses (HOLD-FAIL)
    assert by_id["ECG_04"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    # the lead-off refusal is the capture contract
    assert by_id["ECG_05"]["reading"]["refusal_code"] == \
        "R2_CAPTURE_CONTRACT_REFUSED"
    assert by_id["ECG_05"]["phi_anchor"] == "R2_CAPTURE_CONTRACT_REFUSED"
    # the detection floor is the φ-ground
    assert by_id["ECG_06"]["reading"]["value"] == PHI_INV
    # the HRV band floors at φ⁻¹
    assert by_id["ECG_07"]["reading"]["min_coherence"] > C_CRIT
    assert by_id["ECG_07"]["phi_anchor"] == "phi_inv"
    # the sampling comb invariant is conserved
    assert abs(by_id["ECG_08"]["reading"]["comb_invariant_hz"]
               - by_id["ECG_08"]["reading"]["expected_invariant"]) \
        <= 1e-9 * by_id["ECG_08"]["reading"]["expected_invariant"]
    # the re-coherence lands within-γ
    assert by_id["ECG_09"]["reading"]["within_gamma"] is True
    # the rhythmic declaration loads the atlas's declared structures
    assert by_id["ECG_10"]["reading"]["ok"] is True
    assert by_id["ECG_10"]["reading"]["n_structures"] \
        == by_id["ECG_10"]["reading"]["n_declared"]


def test_family_f_the_defibrillator_shock_path():
    """The defibrillator shock-path: the discharge window, the energy ledger,
    the hold-floor interlock, the leave-as-found."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "defibrillator"]
    assert len(rows) == GROUP_SIZES["defibrillator"]
    by_id = {r["id"]: r for r in rows}
    # the discharge window is the D-cap
    assert by_id["DEF_01"]["reading"]["d_cap"] == pytest.approx(0.436737,
                                                                abs=1e-12)
    # the energy ledger balances (served + owed == granted)
    led = by_id["DEF_02"]["reading"]
    assert led["balanced"] is True
    assert led["granted"] == led["served"] + led["owed"]
    # the hold-floor interlock refuses
    assert by_id["DEF_03"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    assert by_id["DEF_03"]["phi_anchor"] == "R2_SAFETY_HOLD_FAIL"
    # the charge lands within-γ
    assert by_id["DEF_04"]["reading"]["within_gamma"] is True
    # the delivery timing is the comb invariant
    assert abs(by_id["DEF_05"]["reading"]["comb_invariant_hz"]
               - by_id["DEF_05"]["reading"]["expected_invariant"]) \
        <= 1e-9 * by_id["DEF_05"]["reading"]["expected_invariant"]
    # the charge refusal is the q-guard
    assert by_id["DEF_06"]["reading"]["q_failing_gate"] == "q_guard"
    assert by_id["DEF_06"]["reading"]["q_crit"] == PHI_INV
    # the synchronized re-coherence is bounded
    assert by_id["DEF_07"]["reading"]["c_min"] > C_CRIT
    # the leave-as-found pin holds
    assert by_id["DEF_08"]["reading"]["snapshot_restored"] is True
    assert len(by_id["DEF_08"]["reading"]["sequence"]) >= 4
    assert by_id["DEF_08"]["phi_anchor"] == "leave_as_found"


def test_family_f_the_infusion_dose_lane():
    """The infusion dose-lane: the D7 meter's windows, the occlusion / empty
    refusals, the within-γ delivery."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "infusion_pump"]
    assert len(rows) == GROUP_SIZES["infusion_pump"]
    by_id = {r["id"]: r for r in rows}
    # the dose-lane ledger balances
    led = by_id["INF_01"]["reading"]
    assert led["balanced"] is True and led["verify"]["ok"] is True
    # the flow accuracy lands within-γ
    assert by_id["INF_02"]["reading"]["within_gamma"] is True
    # the occlusion refusal is HOLD-FAIL
    assert by_id["INF_03"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    # the empty-reservoir refusal is the budget consent
    assert by_id["INF_04"]["reading"]["code"] == "R2_EMERGENCY_BUDGET_REFUSED"
    assert by_id["INF_04"]["phi_anchor"] == "R2_EMERGENCY_BUDGET_REFUSED"
    assert by_id["INF_04"]["reading"]["ledger_g"] \
        < by_id["INF_04"]["reading"]["first_wrap_g"]
    # the dose window balances
    win = by_id["INF_05"]["reading"]
    assert win["granted"] == win["served"] + win["owed"]
    # the flow coherence is bounded
    assert by_id["INF_06"]["reading"]["c_min"] > C_CRIT
    # the within-γ delivery reads VERIFIED
    assert by_id["INF_07"]["reading"]["verdict"] == "VERIFIED"
    # the pump's lane reading floors at φ⁻¹
    assert by_id["INF_08"]["reading"]["min_coherence"] > C_CRIT
    # the occlusion alarm is the overseer's ABSENT
    assert by_id["INF_09"]["reading"]["code"] == "R2_WATCH_ABSENT_REFUSED"
    # the dose cross-check holds
    assert by_id["INF_10"]["reading"]["ok"] is True


def test_family_f_the_electrosurgical_cut_coag_lane():
    """The electrosurgical cut/coag lane: the power floor, the return-electrode
    refusal, the within-γ output."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "electrosurgical"]
    assert len(rows) == GROUP_SIZES["electrosurgical"]
    by_id = {r["id"]: r for r in rows}
    # the power floor is the D-cap
    assert by_id["ESU_01"]["reading"]["d_cap"] == pytest.approx(0.436737,
                                                                abs=1e-12)
    # the return-electrode / sterile refusal is the brake's S2
    assert by_id["ESU_02"]["reading"]["code"] == \
        "R2_EMERGENCY_STERILITY_REFUSED"
    assert by_id["ESU_02"]["phi_anchor"] == "R2_EMERGENCY_STERILITY_REFUSED"
    # the within-γ output lands
    assert by_id["ESU_03"]["reading"]["within_gamma"] is True
    # the cut/coag gain envelope is a ladder
    env = by_id["ESU_04"]["reading"]
    assert env["whisper"] <= env["bedside"] <= env["supervised"] <= 1.0
    # the output cap gate refuses the over-cap burst
    assert by_id["ESU_05"]["reading"]["cap_failing_gate"] == "cap"
    assert by_id["ESU_05"]["reading"]["serve_verdict"] == "SERVE"
    # the activation q-guard
    assert by_id["ESU_06"]["reading"]["q_failing_gate"] == "q_guard"
    # the neutral-electrode monitoring is SPOKEN
    assert by_id["ESU_07"]["reading"]["status"] == "DROPPED"
    # the delivered-energy ledger balances
    assert by_id["ESU_08"]["reading"]["balanced"] is True


def test_family_f_the_xray_radiation_dose_cap():
    """The X-ray / radiation lane: the dose-cap ledger, the exposure refusal,
    the within-γ cap, the ripple row, the XRF lane."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "xray_radiation"]
    assert len(rows) == GROUP_SIZES["xray_radiation"]
    by_id = {r["id"]: r for r in rows}
    # the dose-cap ledger balances
    assert by_id["XRY_01"]["reading"]["balanced"] is True
    # the exposure cap table is 190/250 µT + the 100 µT ripple
    assert by_id["XRY_02"]["reading"]["default"] == 190.0
    assert by_id["XRY_02"]["reading"]["supervised"] == 250.0
    assert by_id["XRY_05"]["reading"]["ripple"] == 100.0
    # the exposure refusal is the field-ready predicate
    assert by_id["XRY_03"]["reading"]["code"] == \
        "R2_EMERGENCY_FIELD_NOT_READY_REFUSED"
    assert by_id["XRY_03"]["phi_anchor"] == \
        "R2_EMERGENCY_FIELD_NOT_READY_REFUSED"
    # the within-γ cap lands
    assert by_id["XRY_04"]["reading"]["within_gamma"] is True
    # the XRF lane is SPOKEN (DROPPED, no invented reading)
    assert by_id["XRY_06"]["reading"]["status"] == "DROPPED"
    assert by_id["XRY_06"]["reading"]["reading_null"] is True
    # the imaging comb invariant is conserved
    assert abs(by_id["XRY_07"]["reading"]["comb_invariant_hz"]
               - by_id["XRY_07"]["reading"]["expected_invariant"]) \
        <= 1e-9 * by_id["XRY_07"]["reading"]["expected_invariant"]
    # the radiation dose is the D-cap
    assert by_id["XRY_08"]["reading"]["within_cap"] is True
    # the dose-ledger shortfall refuses
    assert by_id["XRY_09"]["reading"]["code"] == \
        "R2_DISPATCH_LEDGER_SHORTFALL_REFUSED"
    # the dose floor refuses
    assert by_id["XRY_10"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"


def test_family_f_the_mri_field_disturbance_immunity():
    """The MRI compatibility lane: the EMC-style delta, the carrier hold, the
    field image, the signal-acquisition readback."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "mri_compatibility"]
    assert len(rows) == GROUP_SIZES["mri_compatibility"]
    by_id = {r["id"]: r for r in rows}
    # the field disturbance recovers within-γ; the delta floors at φ⁻¹
    mri1 = by_id["MRI_01"]["reading"]
    assert mri1["recovered_within_gamma"] is True
    assert mri1["delta_floored"] == PHI_INV
    # the carrier holds the comb invariant
    assert abs(by_id["MRI_02"]["reading"]["comb_invariant_hz"]
               - by_id["MRI_02"]["reading"]["expected_invariant"]) \
        <= 1e-9 * by_id["MRI_02"]["reading"]["expected_invariant"]
    # the field-coherence image carries its metrics + declaration
    assert by_id["MRI_03"]["reading"]["n_voxel_cells"] > 0
    assert "no slice thickness" in by_id["MRI_03"]["reading"]["declaration"]
    # the signal-acquisition readback is LIVE with its readback
    assert by_id["MRI_04"]["reading"]["status"] == "LIVE"
    assert by_id["MRI_04"]["reading"]["chapter"] is not None
    # the specific-absorption analogue is the D-cap
    assert by_id["MRI_05"]["reading"]["within_cap"] is True
    # the gradient-coil disturbance refuses below the floor
    assert by_id["MRI_06"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    # the MRI-safe declaration is carried
    assert "no slice thickness" in by_id["MRI_07"]["reading"]["declaration"]


def test_family_f_the_surgical_closed_loop():
    """The surgical / closed-loop lane: the plan≡done comparator, the feedback
    floor, the dispatch liveness, the census, the double-stop."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows() if r["group"] == "surgical_closed_loop"]
    assert len(rows) == GROUP_SIZES["surgical_closed_loop"]
    by_id = {r["id"]: r for r in rows}
    # the plan≡done comparator reads every step DONE; the unknown plan is absent
    assert by_id["SUR_01"]["reading"]["n_done"] \
        == by_id["SUR_01"]["reading"]["n_steps"]
    assert by_id["SUR_01"]["reading"]["missing_found"] is False
    assert by_id["SUR_01"]["phi_anchor"] == "R2_PLAN_MISSING_REFUSED"
    # the feedback floor reads VERIFIED
    assert by_id["SUR_02"]["reading"]["verdict"] == "VERIFIED"
    assert by_id["SUR_02"]["reading"]["regressed_verdict"] == "REGRESSED"
    assert by_id["SUR_02"]["reading"]["unmeasured_verdict"] == "UNMEASURED"
    # the closed-loop error is a measured deviation
    assert by_id["SUR_03"]["reading"]["delta_floored"] >= PHI_INV
    # the surgical-motion empty cast refuses
    assert by_id["SUR_04"]["reading"]["code"] == \
        "R2_DISPATCH_EMPTY_CAST_REFUSED"
    # the dispatch map stale wall refuses
    assert by_id["SUR_05"]["reading"]["code"] == "R2_MAP_STALE_REFUSED"
    # the swarm census refuses
    assert by_id["SUR_06"]["reading"]["code"] == \
        "R2_NANOID_CENSUS_UNBALANCED_REFUSED"
    # the double-stop refuses
    assert by_id["SUR_07"]["reading"]["code"] == \
        "R2_SAFETY_ALREADY_STOPPED_REFUSED"


def test_family_f_the_home_alarm_sustainability():
    """The home healthcare / alarm / sustainability lane: the power budget, the
    lay-user refusal walls, the alarm grammar, the floor, the chain."""
    from battery.corporate.families import family_f_particular as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "home_alarm_sustainability"]
    assert len(rows) == GROUP_SIZES["home_alarm_sustainability"]
    by_id = {r["id"]: r for r in rows}
    # the home-lane power budget is the gain envelope
    env = by_id["HOM_01"]["reading"]
    assert env["whisper"] <= env["bedside"] <= env["supervised"] <= 1.0
    # the lay-user refusal walls
    assert by_id["HOM_02"]["reading"]["q_crit"] == PHI_INV
    assert by_id["HOM_02"]["reading"]["q_failing_gate"] == "q_guard"
    # the alarm grammar is the overseer's
    assert by_id["HOM_03"]["reading"]["working_verdict"] == "WORKING"
    assert by_id["HOM_03"]["reading"]["absent_code"] == \
        "R2_WATCH_ABSENT_REFUSED"
    # the alarm limit floor is C_crit
    assert by_id["HOM_04"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    assert by_id["HOM_04"]["reading"]["c_crit"] == C_CRIT
    # the sustainability record is the receipt chain
    assert by_id["HOM_05"]["reading"]["ok"] is True
    assert by_id["HOM_05"]["reading"]["genesis_ok"] is True
    # the home-use floor is never zero
    assert by_id["HOM_06"]["reading"]["coherence_floor"] > 0.0
    assert by_id["HOM_06"]["reading"]["drone_amplitude"] == pytest.approx(
        PHI_INV)
    # the management review is the record's SELF-CONSISTENCY: the committed
    # summary's family_f entry agrees with the family's own committed result
    # file, and the summary's OVERALL equals the AND of its per-family entries
    review = by_id["HOM_07"]["reading"]
    assert review["exists"] is True and review["result_exists"] is True
    assert review["parity_ok"] is True
    assert review["summary_consistent"] is True


# -- the convention's hard checks --------------------------------------------
def test_family_f_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_f_particular as fam

    clause = fam._clause("IEC 60601-2-4:2010", "§201.12.1", "the criterion",
                         "the source")
    bad = fam._row("F_BAD", "defibrillator", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("F_BAD", "φ⁻¹", PHI_INV, True, "the detail"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("F_GOOD", "defibrillator", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("F_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_f_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_f_particular as fam

    clause = fam._clause("IEC 60601-2-4:2010", "§201.12.1", "the criterion",
                         "the source")
    zero = fam._row("F_ZERO", "defibrillator", "a zero-assertion row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("F_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("F_FLAG", "defibrillator", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("F_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise
    # THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    # the assertion's actual) is REFUSED — the guard walks both containers.
    reading_zero = fam._row(
        "F_READZERO", "defibrillator", "a zero-reading row", clause,
        "a conversion", "an artifact",
        {"floored_reading": 0.0, "c_eff": 0.0},
        fam.A("F_READZERO", "φ⁻¹", {"floored_reading": 0.0}, True,
              "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = fam._row(
        "F_ACTUALZERO", "defibrillator", "a zero-actual row", clause,
        "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("F_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = fam._row(
        "F_PROSEZERO", "defibrillator", "a prose-zero row", clause,
        "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("F_PROSEZERO", "the coherence is zero",
              {"floored_reading": PHI_INV}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero and an exact-agreement
    # DEVIATION zero are not field readings — no raise.
    count = fam._row(
        "F_COUNT", "infusion_pump", "a count row", clause,
        "a conversion", "an artifact",
        {"granted": 0, "served": 0, "owed": 0, "delta": 0.0, "rel_dev": 0.0},
        fam.A("F_COUNT", "the ledger COUNT is 0 (a discrete count)",
              {"granted": 0, "worst_rel_dev": 0.0}, True, "the detail"),
        "floor", "phi_inv")
    fam._validate_rows([count])   # no raise


def test_family_f_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_f.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_f.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points ``_common.RESULTS_DIR`` at ``tmp_path`` and
    then asserts the committed artifact's bytes are UNCHANGED, that its bound
    carrier names the MASTER (read from ``gen/PHI_ONE_MANIFEST.json``, never a
    literal), and that its content equals the CURRENT run's.
    """
    import json
    import sys

    from battery.corporate.families import family_f_particular as fam
    from battery.run_battery import run_family_f_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_f.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_f_battery()
    assert result["pass"] is True
    written = tmp_path / "family_f.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_f"
    assert on_disk["outputs"]["n_tests"] == 75
    assert on_disk["outputs"]["n_pass"] == 75
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_f.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    # Its test count, row ids, row VERDICTS and row READINGS must equal the
    # module's own — a stale file (an older shape, a dropped/renamed row, a
    # flipped verdict, a changed reading) FAILS here, never passes silent.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        f"the committed family_f.json carries "
        f"{committed_doc['outputs']['n_tests']} tests, not fam.N_TESTS = "
        f"{fam.N_TESTS} — the artifact is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed family_f.json's row ids do not match build_rows() — "
        "the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed family_f.json's row verdicts do not match the current "
        "run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed family_f.json's row readings do not match the current "
        "run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_f.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes construct PhibedCLI "
        f"with no --wav, so they bind DEFAULT_WAV (wave/PHI_ONE_MASTER.wav) "
        f"regardless of the runner's --wav; regenerate the artifact by "
        f"running the battery runner")


def test_family_f_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a "Terms and definitions" clause.

    RED PROOF: a fabricated cite (a definitions clause; an unregistered
    subclause; an unregistered standard) is REFUSED by the validator — never
    silently passed.
    """
    from battery.corporate.families import family_f_particular as fam

    for row in fam.build_rows():
        standard = row["clause"]["standard"]
        assert standard in fam.CITED_CLAUSES, (row["id"], standard)
        tokens = fam._cited_subclauses(row["clause"]["clause"])
        assert tokens, row["id"]
        for token in tokens:
            assert not fam._is_definitions_clause(standard, token), (
                row["id"], token)
            assert token in fam.CITED_CLAUSES[standard], (
                row["id"], standard, token)

    def _row(clause):
        return fam._row("F_CITE", "ecg_cardiac", "a cite row", clause,
                        "a conversion", "an artifact",
                        {"ground": fam.PHI_INV},
                        fam.A("F_CITE", "φ⁻¹", fam.PHI_INV, True,
                              "the detail"),
                        "floor", "phi_inv")

    # a definitions clause (the fabrication this map previously carried)
    defs = _row(fam._clause("IEC 60601-2-25:2011",
                             "§201.3.2 The cardiac rhythm channel",
                             "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    # an unregistered subclause of a registered standard
    unreg = _row(fam._clause("IEC 60601-2-25:2011",
                             "§201.12.9 The fabricated subclause",
                             "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    # an unregistered standard
    unreg_std = _row(fam._clause("IEC 60601-2-99:2099",
                                 "§201.12.1 The fabricated standard",
                                 "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    # a lawful row is accepted
    good = _row(fam._clause("IEC 60601-2-25:2011",
                            "§201.12.1.101 ESSENTIAL PERFORMANCE of ME "
                            "EQUIPMENT", "the criterion", "the source"))
    fam._validate_rows([good])   # no raise


# -- the claim-map drift guard ------------------------------------------------
def _claim_map_rows(prefixes) -> list:
    """Parse the family's claim-map rows out of ``CONVERSIONS.md``.

    The table's header is ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads the file, splits each table
    line on the unescaped ``|``, maps the columns BY HEADER NAME (never by
    position), drops the separator, and selects the rows whose Test id carries
    one of the family's prefixes.  An escaped ``\\|`` inside a cell is
    preserved.
    """
    path = Path(__file__).resolve().parents[1] / "CONVERSIONS.md"
    if isinstance(prefixes, str):
        prefixes = (prefixes,)
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        body = stripped[1:] if stripped.startswith("|") else stripped
        if body.endswith("|") and not body.endswith("\\|"):
            body = body[:-1]
        cells = [cell.strip().replace("\\|", "|")
                 for cell in re.split(r"(?<!\\)\|", body)]
        if cells and cells[0] == "Test":
            continue
        if cells and set(cells[0]) <= set("-:"):
            continue
        if cells and cells[0].startswith(prefixes):
            rows.append(cells)
    return rows


def test_family_f_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_f_particular as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family F table has malformed rows (id, cell "
        f"count): {malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} family F rows but build_rows() "
        f"carries {len(rows)}")
    table_ids = [cells[0] for cells in table]
    assert set(table_ids) == set(by_id), (
        f"CONVERSIONS.md / build_rows() id mismatch: "
        f"table-only={sorted(set(table_ids) - set(by_id))}, "
        f"code-only={sorted(set(by_id) - set(table_ids))}")
    for test_id, clause_cell, conversion_cell, _artifact, proving in table:
        row = by_id[test_id]
        expected_clause = (row["clause"]["standard"] + " "
                           + row["clause"]["clause"])
        assert clause_cell == expected_clause, (
            f"{test_id}: the table's External clause {clause_cell!r} != the "
            f"code's {expected_clause!r}")
        expected_conversion = row["phi_conversion"]
        if test_id == "HOM_05":
            # HOM_05's chain text is RUN-STATE (Stage 1 mop-up, STALE
            # EXPECTATION form): the code builds this cell from the
            # campaign chain AS IT STANDS (verify_chain over
            # receipts/PHI_BED_CHAIN.jsonl in the row's own probe), and
            # the chain grows as the batteries run — the committed
            # table read n = 2609 at the STALE piece's fix time and
            # n = 2666 by the closing sweep, with ok/genesis unchanged
            # and no hash/seq/genesis failure. A fixed count in the
            # table can therefore never stand. The standing form the
            # code itself offers is to read the count from the chain
            # as it stands: both cells' ``n = …`` field is brought to
            # that count before the comparison. Every other field of
            # the cell (ok, genesis_ok, the wording) is still compared
            # exactly, digit for digit.
            from phibed.receipts.chain import verify_chain
            _chain_now = verify_chain(str(
                Path(__file__).resolve().parents[4] / "receipts"
                / "PHI_BED_CHAIN.jsonl"))
            conversion_cell = re.sub(
                r"n = \d+", f"n = {_chain_now['n']}", conversion_cell)
            expected_conversion = re.sub(
                r"n = \d+", f"n = {_chain_now['n']}", expected_conversion)
        assert conversion_cell == expected_conversion, (
            f"{test_id}: the table's φ conversion {conversion_cell!r} != the "
            f"code's {row['phi_conversion']!r}")
        name = proving.strip("`").strip()
        assert name.startswith("test_") and callable(globals().get(name)), (
            f"{test_id}: the Proving-test column names {proving!r}, which is "
            f"not a test function in this file")
    # THE CITE REGISTER: the drift guard also asserts every row's cited
    # §subclause is a VERIFIED (standard, subclause) pair — never a "Terms and
    # definitions" clause.  A wrong citation is a lie in the claim map.
    for row in rows:
        standard = row["clause"]["standard"]
        assert standard in fam.CITED_CLAUSES, (row["id"], standard)
        tokens = fam._cited_subclauses(row["clause"]["clause"])
        assert tokens, row["id"]
        for token in tokens:
            assert not fam._is_definitions_clause(standard, token), (
                f"{row['id']}: §{token} is a Terms-and-definitions clause")
            assert token in fam.CITED_CLAUSES[standard], (
                f"{row['id']}: §{token} of {standard!r} is not in the "
                f"VERIFIED cite register")
