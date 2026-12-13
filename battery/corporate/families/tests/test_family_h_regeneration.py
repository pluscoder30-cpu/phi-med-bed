# -*- coding: utf-8 -*-
"""Family H — Regenerative / TEMP (ISO 22442 / ISO 13019 / ASTM F2150 /
F3224 / F3666 / ISO/TS 21560 / F04.44): the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 45 tests in six groups
    (scaffold_characterization 10 / sgag_ecm_quantification 8 /
    cartilage_evaluation 8 / heart_valve_characterization 7 /
    animal_tissue_viral_validation 6 / temp_general_regrowth_display 6);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), a positive count
    bound (>= 1), or a refusal code (``R2_*``) — a conventional
    zero-assertion is a fail.  The scope is honest: no FIELD READING is zero;
    DISCRETE COUNTS are counts (a rung index, a DBW digit, a mesh count, a
    changed-digit count, a ledger quantity may be 0) and a zero DIFFERENCE /
    DEVIATION is exact agreement.

EVERY assertion runs against the build's OWN regeneration + TEMP faces — the
atlas structure table (the 43 declared structures), the rung lanes + the
Law-206 C(t) model, the DBW carrier lattice + the digit/rung-range walls, the
deterministic DBW seed, the safety governor (the hold + the leave-as-found
stop), the dose ledger, the heal/regen lane (the 23-organ catalog, the
holographic clock, the C_eff law, the ledger-gated dispatch, the compliance
batteries), the cartilage scaffold binding and the LIVE BODY DISPLAY (the
paint + the per-mesh overlay + the human panel + the growth-direction C_eff
delta + the redaction + the leave-as-found).  The conversion is [PREDICTED];
the external clauses are the CLAIM MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family H).
GROUP_SIZES = {"scaffold_characterization": 10, "sgag_ecm_quantification": 8,
               "cartilage_evaluation": 8, "heart_valve_characterization": 7,
               "animal_tissue_viral_validation": 6,
               "temp_general_regrowth_display": 6}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("SCA_", "ECM_", "CART_", "VALV_", "VIR_", "TEMP_")


# -- the RED convention ------------------------------------------------------
def test_family_h_carries_forty_five_converted_tests():
    """The family module exists and carries the 45 converted tests."""
    from battery.corporate.families import family_h_regeneration as fam

    # the test's own GROUP_SIZES literal is a DRIFT GUARD: it must equal the
    # module's, or the family's group structure changed under the doc.
    assert GROUP_SIZES == fam.GROUP_SIZES, (GROUP_SIZES, fam.GROUP_SIZES)
    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 45
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_h_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_h_regeneration as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in fam.CONVERSION_KINDS, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_h_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_h_regeneration as fam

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
def test_family_h_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_h_regeneration as fam

    clause = fam._clause("ASTM F2150-19", "§1.1", "the criterion",
                         "the source")
    failing = fam._row("H_X", "scaffold_characterization", "a failing row",
                       clause, "a conversion", "an artifact", {},
                       fam.A("H_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("H_Y", "scaffold_characterization", "a passing row",
                       clause, "a conversion", "an artifact", {},
                       fam.A("H_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"
    passing["verdict"] = "FAIL"          # disagree with the passing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([passing])
    failing["verdict"] = "PASS"          # disagree with the failing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([failing])


def test_family_h_no_conventional_zero_assertion():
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
    from battery.corporate.families import family_h_regeneration as fam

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
            for leaf_path, leaf_value in fam._numeric_zero_leaves(container):
                key = fam._leaf_key(leaf_path)
                if (key in fam.DISCRETE_COUNT_KEYS
                        or key in fam.DEVIATION_KEYS):
                    continue
                raise AssertionError(
                    f"{row['id']}: a conventional zero-reading at "
                    f"{container_name} {leaf_path} == {leaf_value!r}")
        if isinstance(exp, str):
            for match in fam._ZERO_PROSE_RE.finditer(exp):
                assert fam._prose_zero_allowed(exp, match), (
                    f"{row['id']}: a prose zero-assertion "
                    f"{match.group(0)!r} that is not a discrete count / a "
                    f"deviation")
    fam._validate_rows(fam.build_rows())   # the same rule, no raise


def test_family_h_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_h_regeneration as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 45, "[PREDICTED]": 45,
                      "[VERIFIED]": 45}, counts


def test_family_h_all_forty_five_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own regeneration + TEMP
    faces."""
    from battery.corporate.families import family_h_regeneration as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 45
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_h_the_scaffold_characterization_lane():
    """ASTM F2150-19: the 43-structure table, the mesh population, the ladder
    reading, the material classes, the depth, the op legality, the invariant,
    the archive counts, the union and the refusal face."""
    from battery.corporate.families import family_h_regeneration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "scaffold_characterization"]
    assert len(rows) == GROUP_SIZES["scaffold_characterization"]
    by_id = {r["id"]: r for r in rows}
    # the structure table: 43 declared / 43 validated / the book ok
    assert by_id["SCA_01"]["reading"]["n_structures"] == 43
    assert by_id["SCA_01"]["reading"]["n_declared"] == 43
    assert by_id["SCA_01"]["reading"]["n_validated"] == 43
    assert by_id["SCA_01"]["reading"]["book_ok"] is True
    # the mesh population floors at φ⁻¹ (never zero)
    assert by_id["SCA_02"]["reading"]["min_meshes"] >= 1
    assert by_id["SCA_02"]["reading"]["mean_meshes"] >= PHI_INV
    assert by_id["SCA_02"]["phi_anchor"] == "phi_inv"
    # the ladder reading floors at φ⁻¹
    assert by_id["SCA_03"]["reading"]["min_rung_hz"] >= PHI_INV
    assert by_id["SCA_03"]["reading"]["max_rung_hz"] \
        > by_id["SCA_03"]["reading"]["min_rung_hz"]
    # the tissue classes' counts sum to the 43 structures
    assert sum(by_id["SCA_04"]["reading"]["by_tissue_class"].values()) == 43
    assert by_id["SCA_04"]["reading"]["n_tissue_classes"] == 8
    # the depth ladder floors at φ⁻¹
    assert by_id["SCA_05"]["reading"]["min_depth"] >= PHI_INV
    # the op legality holds (never a silent permission)
    assert by_id["SCA_06"]["reading"]["op_legality_ok"] is True
    # the invariant 528·φ⁹ is conserved on every structure
    assert by_id["SCA_07"]["reading"]["invariant_conserved"] is True
    assert by_id["SCA_07"]["reading"]["invariant_max_dev"] <= \
        1e-9 * by_id["SCA_07"]["reading"]["invariant_hz"]
    # the archive counts are read from the bytes
    assert by_id["SCA_08"]["reading"]["distinct_fj"] == 2234
    assert by_id["SCA_08"]["reading"]["partof_subset_of_isa"] is True
    # the union's architecture: a discrete COUNT bound (never a φ⁻¹ floor)
    assert by_id["SCA_09"]["reading"]["union_meshes"] == 2234
    assert by_id["SCA_09"]["reading"]["n_structures"] == 43
    assert by_id["SCA_09"]["reading"]["union_meshes"] >= 1
    assert by_id["SCA_09"]["conversion_kind"] == "positive"
    assert by_id["SCA_09"]["phi_anchor"] == "positive"
    # the refusal face
    assert by_id["SCA_10"]["reading"]["unknown_code"] == \
        "R2_ATLAS_UNKNOWN_STRUCTURE_REFUSED"
    assert by_id["SCA_10"]["reading"]["no_address_code"] == \
        "R2_ATLAS_NO_DECLARED_ADDRESS_REFUSED"
    assert by_id["SCA_10"]["conversion_kind"] == "refusal"


def test_family_h_the_sgag_ecm_quantification_lane():
    """ISO 13019:2018: the ECM coherence fraction, the coherence mass, the
    normalization, the standard curve, the triplicate, the extraction, the
    test report and the refusal face."""
    from battery.corporate.families import family_h_regeneration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "sgag_ecm_quantification"]
    assert len(rows) == GROUP_SIZES["sgag_ecm_quantification"]
    by_id = {r["id"]: r for r in rows}
    # the ECM fraction is positive and the underlying coherence floors at φ⁻¹
    assert by_id["ECM_01"]["reading"]["min_coherence"] >= PHI_INV
    assert by_id["ECM_01"]["reading"]["mean_fraction"] > 0.0
    assert by_id["ECM_01"]["reading"]["max_fraction"] <= 1.0 + 1e-9
    assert by_id["ECM_01"]["phi_anchor"] == "phi_inv"
    # the coherence mass above the floor is positive
    assert by_id["ECM_02"]["reading"]["min_mass"] > 0.0
    assert by_id["ECM_02"]["reading"]["mean_mass"] > 0.0
    # the normalized reading is positive
    assert by_id["ECM_03"]["reading"]["min_norm"] > 0.0
    assert by_id["ECM_03"]["reading"]["min_fraction"] > 0.0
    # the standard curve: the healthy baseline reads the nominal digit 8 and
    # the codec round-trips
    assert by_id["ECM_04"]["reading"]["nominal_digit"] == 8
    assert by_id["ECM_04"]["reading"]["roundtrip_ok"] is True
    # the triplicate's spread is within-γ
    assert by_id["ECM_05"]["reading"]["mean_exact"] >= C_TARGET
    assert by_id["ECM_05"]["reading"]["within_gamma"] is True
    assert by_id["ECM_05"]["conversion_kind"] == "gamma"
    # the extraction's seat shares conserve the mass (the 4-dp histogram)
    assert abs(by_id["ECM_06"]["reading"]["seat_shares_sum"] - 1.0) <= 1e-3
    assert by_id["ECM_06"]["reading"]["n_seat_shares"] == 4
    # the test report's chain verifies and binds the MASTER
    assert by_id["ECM_07"]["reading"]["chain_ok"] is True
    assert by_id["ECM_07"]["reading"]["chain_genesis_ok"] is True
    assert by_id["ECM_07"]["reading"]["bound_input_sha256"] is not None
    # the refusal face
    assert by_id["ECM_08"]["reading"]["digit_refusal"] == \
        "R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED"
    assert by_id["ECM_08"]["conversion_kind"] == "refusal"


def test_family_h_the_cartilage_evaluation_lane():
    """ASTM F3224-17: the cartilage binding, the growth progression, the
    scaffold-contribution removal, the load/response drill, the dose windows,
    the growth-time wall, the small-animal recovery and the refusal face."""
    from battery.corporate.families import family_h_regeneration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "cartilage_evaluation"]
    assert len(rows) == GROUP_SIZES["cartilage_evaluation"]
    by_id = {r["id"]: r for r in rows}
    # the cartilage binding floors at φ⁻¹ and is VALIDATED
    assert by_id["CART_01"]["reading"]["cartilage"] >= PHI_INV
    assert by_id["CART_01"]["reading"]["subchondral"] >= PHI_INV
    assert by_id["CART_01"]["reading"]["verdict"] == "[VALIDATED]"
    # the growth progression lands within-γ of C_TARGET
    assert by_id["CART_02"]["reading"]["within_gamma"] is True
    assert by_id["CART_02"]["reading"]["c_final"] > PHI_INV
    assert by_id["CART_02"]["conversion_kind"] == "gamma"
    # the scaffold contribution removal leaves a positive residual
    assert by_id["CART_03"]["reading"]["residual"] > 0.0
    # the load/response drill's window is within the declared band
    assert by_id["CART_04"]["reading"]["coherence"] >= PHI_INV
    assert by_id["CART_04"]["reading"]["window_min_h"] <= \
        by_id["CART_04"]["reading"]["window_h"] <= \
        by_id["CART_04"]["reading"]["window_max_h"]
    # the dose windows' endpoints are 4 h / 24 h
    assert abs(by_id["CART_05"]["reading"]["window_at_target"] - 4.0) <= 1e-9
    assert abs(by_id["CART_05"]["reading"]["window_at_crit"] - 24.0) <= 1e-9
    # the growth-time wall is positive
    assert by_id["CART_06"]["reading"]["hours"] > 0.0
    # the small-animal recovery is exact across the seeds
    assert by_id["CART_07"]["reading"]["mean_exact"] >= C_TARGET
    assert by_id["CART_07"]["reading"]["min_exact"] >= C_TARGET
    # the failure refuses
    assert by_id["CART_08"]["reading"]["hold_fail_code"] == \
        "R2_SAFETY_HOLD_FAIL"
    assert by_id["CART_08"]["reading"]["zero_floor_code"] == \
        "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["CART_08"]["conversion_kind"] == "refusal"


def test_family_h_the_heart_valve_characterization_lane():
    """ASTM F3666-25: the rhythmic class, the cyclic response, the mechanical
    load, the scaffold, the growth wall, the in-vitro ratio and the refusal
    face."""
    from battery.corporate.families import family_h_regeneration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "heart_valve_characterization"]
    assert len(rows) == GROUP_SIZES["heart_valve_characterization"]
    by_id = {r["id"]: r for r in rows}
    # the rhythmic class: four structures at rung 5
    assert by_id["VALV_01"]["reading"]["n_rhythmic"] == 4
    assert by_id["VALV_01"]["reading"]["rung"] == 5
    # the cyclic response lands within-γ over the labeled cycle count
    assert by_id["VALV_02"]["reading"]["n_cycles"] == 776
    assert by_id["VALV_02"]["reading"]["within_gamma"] is True
    assert by_id["VALV_02"]["conversion_kind"] == "gamma"
    # the mechanical load's window is within the declared band
    assert by_id["VALV_03"]["reading"]["coherence"] >= PHI_INV
    # the valve scaffold's characterization is positive (the face's φ⁻¹
    # validity rule is reused as the [VALIDATED] verdict)
    assert by_id["VALV_04"]["reading"]["hap_ac_ratio"] > 0.0
    assert by_id["VALV_04"]["reading"]["collagen_rise"] > 0.0
    assert by_id["VALV_04"]["reading"]["verdict"] == "[VALIDATED]"
    # the growth-with-the-patient wall is positive
    assert by_id["VALV_05"]["reading"]["hours"] > 0.0
    # the in-vitro response ratio: the two readings floor at φ⁻¹; the ratio
    # is a derived positive quantity (never a field reading)
    assert by_id["VALV_06"]["reading"]["rung5_coherence"] >= PHI_INV
    assert by_id["VALV_06"]["reading"]["carrier_coherence"] >= PHI_INV
    assert by_id["VALV_06"]["reading"]["ratio"] > 0.0
    # the failure refuses
    assert by_id["VALV_07"]["reading"]["zero_floor_code"] == \
        "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["VALV_07"]["conversion_kind"] == "refusal"


def test_family_h_the_animal_tissue_viral_validation_lane():
    """ISO 22442-3:2007 + ISO 22442-1:2020: the carrier's determinism, the
    digit wall, the rung wall, the process-validation refusals, the risk-
    management lane and the sealed validation record."""
    from battery.corporate.families import family_h_regeneration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "animal_tissue_viral_validation"]
    assert len(rows) == GROUP_SIZES["animal_tissue_viral_validation"]
    by_id = {r["id"]: r for r in rows}
    # the carrier's provenance is deterministic
    assert by_id["VIR_01"]["reading"]["deterministic"] is True
    assert by_id["VIR_01"]["reading"]["dbw_digits_equal"] is True
    assert by_id["VIR_01"]["reading"]["n_rungs"] == 55
    # the digit-range wall fires; the lattice is zero-free
    assert by_id["VIR_02"]["reading"]["digit_bad_code"] == \
        "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    assert by_id["VIR_02"]["reading"]["zero_free"] is True
    assert by_id["VIR_02"]["reading"]["n_digits"] == 9
    assert by_id["VIR_02"]["conversion_kind"] == "refusal"
    # the rung-range wall fires
    assert by_id["VIR_03"]["reading"]["rung_bad_code"] == \
        "R2_NANOBOT_RUNG_RANGE_REFUSED"
    assert by_id["VIR_03"]["reading"]["n_rungs"] == 55
    # the process-validation refusals fire; the funded grams conserve
    assert by_id["VIR_04"]["reading"]["short_code"] == \
        "R2_DISPATCH_LEDGER_SHORTFALL_REFUSED"
    assert by_id["VIR_04"]["reading"]["empty_code"] == \
        "R2_DISPATCH_EMPTY_CAST_REFUSED"
    assert by_id["VIR_04"]["reading"]["funded"] is True
    # the risk-management lane passes
    assert by_id["VIR_05"]["reading"]["basic_all_pass"] is True
    assert by_id["VIR_05"]["reading"]["n_hazards"] == 5
    # the validation record is sealed
    assert by_id["VIR_06"]["reading"]["retrieval_ok"] is True
    assert by_id["VIR_06"]["reading"]["chain_ok"] is True


def test_family_h_the_temp_general_regrowth_display_lane():
    """ISO/TS 21560:2020 + the bed's TEMP requirements + the holographic
    regrowth rendering: the TEMP lane, the growth-direction C_eff delta, the
    redaction rule, the leave-as-found, the scaffold render and the dose
    ledger."""
    from battery.corporate.families import family_h_regeneration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "temp_general_regrowth_display"]
    assert len(rows) == GROUP_SIZES["temp_general_regrowth_display"]
    by_id = {r["id"]: r for r in rows}
    # the TEMP lane's counts
    assert by_id["TEMP_01"]["reading"]["n_structures"] == 43
    assert by_id["TEMP_01"]["reading"]["catalog_n"] == 23
    # the growth-direction C_eff delta is measured
    assert by_id["TEMP_02"]["reading"]["rms_heal_delta"] >= VOID_GUARD
    assert by_id["TEMP_02"]["reading"]["verify_verdict"] == "VERIFIED"
    assert by_id["TEMP_02"]["reading"]["demo_equality_proven"] is True
    assert by_id["TEMP_02"]["phi_anchor"] == "void_guard"
    # the mechanism is never rendered (the token list is the falsifier's
    # definition — a meta-mention, never a render)
    assert by_id["TEMP_03"]["reading"]["mechanism_redacted"] is True
    assert by_id["TEMP_03"]["reading"]["tokens_absent_from_document"] is True
    assert by_id["TEMP_03"]["reading"]["tokens_absent_from_panel"] is True
    assert by_id["TEMP_03"]["reading"]["tokens_absent_from_overlay"] is True
    assert by_id["TEMP_03"]["reading"]["overlay_mechanism_redacted"] is True
    assert by_id["TEMP_03"]["reading"]["meta_mention"] is True
    assert by_id["TEMP_03"]["reading"]["falsifier_definition"] is True
    assert (by_id["TEMP_03"]["assertion"]["actual"]["falsifier_definition"]
            is True)
    # the leave-as-found on a failed growth
    assert by_id["TEMP_04"]["reading"]["refusal_absent"] == \
        "R2_BODY_DISPLAY_NO_ROWS_REFUSED"
    assert by_id["TEMP_04"]["reading"]["refusal_bad_rung"] == \
        "R2_BODY_DISPLAY_BAD_RUNG_REFUSED"
    assert by_id["TEMP_04"]["reading"]["refusal_digit"] == \
        "R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED"
    assert by_id["TEMP_04"]["reading"]["atlas_unchanged"] is True
    assert by_id["TEMP_04"]["reading"]["listen_back_unchanged"] is True
    assert by_id["TEMP_04"]["conversion_kind"] == "refusal"
    # the scaffold's render through the atlas
    assert by_id["TEMP_05"]["reading"]["n_paint"] == \
        by_id["TEMP_05"]["reading"]["n_structures"]
    assert by_id["TEMP_05"]["reading"]["n_overlay"] == \
        by_id["TEMP_05"]["reading"]["n_meshes"]
    assert by_id["TEMP_05"]["reading"]["overlay_purity"] >= 1.0 - GAMMA
    # the dose ledger balances
    assert by_id["TEMP_06"]["reading"]["balanced"] is True
    assert by_id["TEMP_06"]["reading"]["served"] + \
        by_id["TEMP_06"]["reading"]["owed"] == \
        by_id["TEMP_06"]["reading"]["granted"]
    assert by_id["TEMP_06"]["reading"]["roundtrip_ok"] is True


# -- the convention's hard checks --------------------------------------------
def test_family_h_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_h_regeneration as fam

    clause = fam._clause("ASTM F2150-19", "§1.1", "the criterion",
                         "the source")
    bad = fam._row("H_BAD", "scaffold_characterization", "a zero-anchor row",
                   clause, "a conversion", "an artifact", {},
                   fam.A("H_BAD", "φ⁻¹", PHI_INV, True, "the detail"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("H_GOOD", "scaffold_characterization", "a φ-anchor row",
                    clause, "a conversion", "an artifact", {},
                    fam.A("H_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_h_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_h_regeneration as fam

    clause = fam._clause("ASTM F2150-19", "§1.1", "the criterion",
                         "the source")
    zero = fam._row("H_ZERO", "scaffold_characterization",
                    "a zero-assertion row", clause, "a conversion",
                    "an artifact", {},
                    fam.A("H_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("H_FLAG", "scaffold_characterization", "a boolean row",
                    clause, "a conversion", "an artifact", {},
                    fam.A("H_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise
    # THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    # the assertion's actual) is REFUSED — the guard walks both containers.
    reading_zero = fam._row(
        "H_READZERO", "scaffold_characterization", "a zero-reading row",
        clause, "a conversion", "an artifact",
        {"floored_reading": 0.0, "c_eff": 0.0},
        fam.A("H_READZERO", "φ⁻¹", {"floored_reading": 0.0}, True,
              "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = fam._row(
        "H_ACTUALZERO", "scaffold_characterization", "a zero-actual row",
        clause, "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("H_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = fam._row(
        "H_PROSEZERO", "scaffold_characterization", "a prose-zero row",
        clause, "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("H_PROSEZERO", "the coherence is zero",
              {"floored_reading": PHI_INV}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero and an exact-agreement
    # DEVIATION zero are not field readings — no raise.
    count = fam._row(
        "H_COUNT", "sgag_ecm_quantification", "a count row", clause,
        "a conversion", "an artifact",
        {"n_meshes": 0, "rung": 0, "residual": 0.0, "heal_delta": 0.0},
        fam.A("H_COUNT", "the mesh COUNT is 0 (a discrete count)",
              {"n_meshes": 0, "residual": 0.0}, True, "the detail"),
        "floor", "phi_inv")
    fam._validate_rows([count])   # no raise


def test_family_h_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_h.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_h.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points ``_common.RESULTS_DIR`` at ``tmp_path`` and
    then asserts the committed artifact's bytes are UNCHANGED, that its bound
    carrier names the MASTER (read from ``gen/PHI_ONE_MANIFEST.json``, never a
    literal), and that its content equals the CURRENT run's.
    """
    import json
    import sys

    from battery.corporate.families import family_h_regeneration as fam
    from battery.run_battery import run_family_h_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_h.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_h_battery()
    assert result["pass"] is True
    written = tmp_path / "family_h.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_h"
    assert on_disk["outputs"]["n_tests"] == 45
    assert on_disk["outputs"]["n_pass"] == 45
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_h.json is absent"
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
        f"the committed family_h.json carries "
        f"{committed_doc['outputs']['n_tests']} tests, not fam.N_TESTS = "
        f"{fam.N_TESTS} — the artifact is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed family_h.json's row ids do not match build_rows() — "
        "the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed family_h.json's row verdicts do not match the current "
        "run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed family_h.json's row readings do not match the current "
        "run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_h.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes construct PhibedCLI "
        f"with no --wav, so they bind DEFAULT_WAV (wave/PHI_ONE_MASTER.wav) "
        f"regardless of the runner's --wav; regenerate the artifact by "
        f"running the battery runner")


def test_family_h_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a "Terms and definitions" clause.

    RED PROOF: a fabricated cite (a definitions clause; an unregistered
    subclause; an unregistered standard) is REFUSED by the validator — never
    silently passed.
    """
    from battery.corporate.families import family_h_regeneration as fam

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
        return fam._row("H_CITE", "scaffold_characterization", "a cite row",
                        clause, "a conversion", "an artifact",
                        {"ground": fam.PHI_INV},
                        fam.A("H_CITE", "φ⁻¹", fam.PHI_INV, True,
                              "the detail"),
                        "floor", "phi_inv")

    # a definitions clause (the fabrication this map previously carried)
    defs = _row(fam._clause("ASTM F2150-19",
                             "§3.2 The fabricated definitions clause",
                             "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    # an unregistered subclause of a registered standard
    unreg = _row(fam._clause("ASTM F2150-19",
                             "§9.9 The fabricated subclause",
                             "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    # an unregistered standard
    unreg_std = _row(fam._clause("ASTM F2150-99:2099",
                                 "§1.1 The fabricated standard",
                                 "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    # a lawful row is accepted
    good = _row(fam._clause("ASTM F2150-19",
                             "§1.1 This guide is a resource of currently "
                             "available test methods",
                             "the criterion", "the source"))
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


def test_family_h_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_h_regeneration as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family H table has malformed rows (id, cell "
        f"count): {malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} family H rows but build_rows() "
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
        assert conversion_cell == row["phi_conversion"], (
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


# -- the register-table guard (the register's third copy) ---------------------
def _family_h_section(text: str) -> str:
    """The Family H section of CONVERSIONS.md (the register table's scope)."""
    start = text.index("# FAMILY H")
    nxt = text.find("\n# FAMILY ", start + 1)
    return text[start:] if nxt == -1 else text[start:nxt]


def _expand_register_cell(cell: str) -> set:
    """Expand a register cell's §tokens (``§A · §B · §A1–§A2``) to a set."""
    out = set()
    for part in str(cell).split("·"):
        part = part.strip()
        if not part:
            continue
        rng = re.match(
            r"^§([A-Za-z0-9]+(?:\.[0-9]+)*)\s*[–-]\s*"
            r"§([A-Za-z0-9]+(?:\.[0-9]+)*)$", part)
        if rng:
            a, b = rng.group(1), rng.group(2)
            pa, pb = a.split("."), b.split(".")
            if (pa[:-1] == pb[:-1] and pa[-1].isdigit() and pb[-1].isdigit()
                    and int(pa[-1]) <= int(pb[-1])):
                for i in range(int(pa[-1]), int(pb[-1]) + 1):
                    out.add(".".join(pa[:-1] + [str(i)]))
                continue
            out.update((a, b))
            continue
        one = re.match(r"^§([A-Za-z0-9]+(?:\.[0-9]+)*)$", part)
        assert one, f"unparsable register token {part!r}"
        out.add(one.group(1))
    return out


def _register_table(text: str) -> dict:
    """Parse the Family H section's 'VERIFIED subclauses' table.

    Returns ``{standard: set(tokens)}``.  The standard is the row's bold label;
    it resolves to the unique ``CITED_CLAUSES`` key that equals it or starts
    with it (the table bolds the short designation, the register carries the
    full designation).
    """
    from battery.corporate.families import family_h_regeneration as fam

    out = {}
    for line in _family_h_section(str(text)).splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        body = stripped[1:]
        if body.endswith("|") and not body.endswith("\\|"):
            body = body[:-1]
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", body)]
        if len(cells) < 2 or not cells[0].startswith("**"):
            continue
        label = re.match(r"\*\*(.+?)\*\*", cells[0])
        if label is None:
            continue
        matches = [k for k in fam.CITED_CLAUSES
                   if k == label.group(1) or k.startswith(label.group(1))]
        assert len(matches) == 1, (label.group(1), matches)
        out[matches[0]] = _expand_register_cell(cells[1])
    return out


def _token_diffs(parsed: dict, expected: dict) -> list:
    """The per-standard token symmetric-differences (the guard's diagnostics)."""
    out = []
    for key in sorted(set(parsed) | set(expected)):
        if parsed.get(key) != expected.get(key):
            out.append((key, sorted(set(parsed.get(key, set()))
                                    ^ set(expected.get(key, set())))))
    return out


def test_family_h_the_register_table_matches_the_module():
    """The CONVERSIONS.md 'VERIFIED subclauses' table is a generated copy of the
    module's ``CITED_CLAUSES`` register — this guard parses it (expanding the
    ``§A–§B`` ranges) and compares it to the code, so the human copy cannot
    drift.

    RED PROOF: a mutated table entry (a replaced subclause) is DETECTED — the
    parsed table no longer equals the register.
    """
    from battery.corporate.families import family_h_regeneration as fam

    path = Path(__file__).resolve().parents[1] / "CONVERSIONS.md"
    text = path.read_text(encoding="utf-8")
    expected = {k: set(v) for k, v in fam.CITED_CLAUSES.items()}
    parsed = _register_table(text)
    assert parsed == expected, (
        "CONVERSIONS.md's register table != the module's CITED_CLAUSES: "
        f"table-only={sorted(set(parsed) - set(expected))}, "
        f"code-only={sorted(set(expected) - set(parsed))}, "
        f"token-diffs={_token_diffs(parsed, expected)}")
    # the §A–§B ranges really expand
    assert {"7.4.1", "7.4.2", "7.4.3"} <= parsed["ISO 13019:2018"]
    assert {"4.1", "4.2", "4.3"} <= parsed["ASTM F3666-25"]
    # RED: a mutated table entry is detected (never passes silent)
    mutated = _register_table(_family_h_section(text).replace("§7.4.1",
                                                              "§9.9.9"))
    assert mutated != expected, "a mutated register table entry was NOT detected"
