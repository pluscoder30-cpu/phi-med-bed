# -*- coding: utf-8 -*-
"""Family G — Holography & Medical Display (ISO 17901 / JPEG Pleno /
AAPM RPT 270 / DICOM): the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 45 tests in four groups (hologram_exposure 12 /
    hologram_image_quality 12 / medical_display_qa 12 /
    hologram_regrowth_display 9);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.  The scope is
    honest: no FIELD READING is zero; DISCRETE COUNTS are counts (a rung
    index, a DBW digit, a mesh count, a changed-digit count may be 0) and a
    zero DIFFERENCE / DEVIATION is exact agreement.

EVERY assertion runs against the build's OWN holography + display faces — the
atlas address book, the LIVE BODY DISPLAY (the paint + the per-mesh overlay +
the human panel + the machine document's display_sha256), the field view (the
rung lane, the C(t) model, the φ-comb, the field-coherence image, the
register's tissue contrast, the D-cap ceiling, the floor drone), the regrowth
lane's holographic clock, the direction-of-change comparator, the UI session
view's display references and the WAV-bound receipt chain.  The conversion is
[PREDICTED]; the external clauses are the CLAIM MAP, [DECLARED] — never sold
as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family G).
GROUP_SIZES = {"hologram_exposure": 12, "hologram_image_quality": 12,
               "medical_display_qa": 12, "hologram_regrowth_display": 9}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("HEX_", "HIQ_", "MDQ_", "HRD_")


# -- the RED convention ------------------------------------------------------
def test_family_g_carries_forty_five_converted_tests():
    """The family module exists and carries the 45 converted tests."""
    from battery.corporate.families import family_g_holography as fam

    # the test's own GROUP_SIZES literal is a DRIFT GUARD: it must equal the
    # module's, or the family's group structure changed under the doc.
    assert GROUP_SIZES == fam.GROUP_SIZES, (GROUP_SIZES, fam.GROUP_SIZES)
    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 45
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_g_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_g_holography as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_g_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_g_holography as fam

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
def test_family_g_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_g_holography as fam

    clause = fam._clause("ISO 17901-2:2015", "§6.5", "the criterion",
                         "the source")
    failing = fam._row("G_X", "hologram_exposure", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("G_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("G_Y", "hologram_exposure", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("G_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"
    passing["verdict"] = "FAIL"          # disagree with the passing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([passing])
    failing["verdict"] = "PASS"          # disagree with the failing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([failing])


def test_family_g_no_conventional_zero_assertion():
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
    from battery.corporate.families import family_g_holography as fam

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


def test_family_g_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_g_holography as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 45, "[PREDICTED]": 45,
                      "[VERIFIED]": 45}, counts


def test_family_g_all_forty_five_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own holography + display
    faces."""
    from battery.corporate.families import family_g_holography as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 45
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_g_the_hologram_exposure_lane():
    """The ISO 17901 exposure & reconstruction lane: the curve, the R-value,
    the Δn amplitude, the reconstruction fidelity."""
    from battery.corporate.families import family_g_holography as fam

    rows = [r for r in fam.build_rows() if r["group"] == "hologram_exposure"]
    assert len(rows) == GROUP_SIZES["hologram_exposure"]
    by_id = {r["id"]: r for r in rows}
    # the exposure-characteristic curve floors at φ⁻¹ and holds C_crit
    assert by_id["HEX_01"]["reading"]["min_coherence"] >= PHI_INV
    assert by_id["HEX_01"]["reading"]["min_coherence"] > C_CRIT
    assert by_id["HEX_01"]["phi_anchor"] == "phi_inv"
    # the half-maximum level is never zero
    assert by_id["HEX_02"]["reading"]["half_max"] > 0.0
    assert by_id["HEX_02"]["reading"]["min_coherence"] \
        >= by_id["HEX_02"]["reading"]["half_max"]
    # the curve is bounded by C_TARGET + γ
    assert by_id["HEX_03"]["reading"]["bounded"] is True
    assert by_id["HEX_03"]["reading"]["peak_coherence"] \
        <= by_id["HEX_03"]["reading"]["c_target_plus_gamma"]
    # the R-value is the finest-fringe rung's coherence
    assert by_id["HEX_04"]["reading"]["r_value"] > C_CRIT
    assert by_id["HEX_04"]["reading"]["r_rung"] == 9
    assert abs(by_id["HEX_04"]["reading"]["r_spatial_frequency_hz"]
               - by_id["HEX_04"]["reading"]["expected_invariant"]) \
        <= 1e-9 * by_id["HEX_04"]["reading"]["expected_invariant"]
    # the Δn phase swing floors at φ⁻¹; the digit-0 carrier refuses
    assert by_id["HEX_06"]["reading"]["delta_n"] >= PHI_INV
    assert by_id["HEX_06"]["reading"]["digit_bad_code"] == \
        "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    assert by_id["HEX_06"]["phi_anchor"] == "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    assert by_id["HEX_06"]["conversion_kind"] == "refusal"
    # the transmission / reflection analogues floor at φ⁻¹
    assert by_id["HEX_07"]["reading"]["transmission_coherence"] > C_CRIT
    assert by_id["HEX_08"]["reading"]["reflection_coherence"] > C_CRIT
    # the modulation contrast is never zero
    assert by_id["HEX_09"]["reading"]["contrast"] > 0.0
    assert by_id["HEX_09"]["reading"]["contrast_floored"] >= PHI_INV
    # the absolute / relative efficiencies floor at φ⁻¹
    assert by_id["HEX_10"]["reading"]["absolute_efficiency"] > C_CRIT
    assert by_id["HEX_11"]["reading"]["min_relative"] >= PHI_INV
    # the selectivity ratios floor at φ⁻¹; the fidelity is within-γ
    assert by_id["HEX_12"]["reading"]["angular_ratio"] >= PHI_INV
    assert by_id["HEX_12"]["reading"]["wavelength_ratio"] >= PHI_INV
    assert by_id["HEX_12"]["reading"]["within_gamma"] is True
    assert by_id["HEX_12"]["conversion_kind"] == "gamma"


def test_family_g_the_holographic_image_quality_lane():
    """The JPEG Pleno image-quality lane: the contrast ratio, the crosstalk,
    the colour properties, the distortion, the uniformity."""
    from battery.corporate.families import family_g_holography as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "hologram_image_quality"]
    assert len(rows) == GROUP_SIZES["hologram_image_quality"]
    by_id = {r["id"]: r for r in rows}
    # the contrast ratio is above 1.0
    assert by_id["HIQ_01"]["reading"]["contrast_ratio"] > 1.0
    assert by_id["HIQ_01"]["reading"]["contrast_ratio"] >= PHI_INV
    # the fidelity ratio's mean is above 1.0
    assert by_id["HIQ_02"]["reading"]["healthy_over_paint_mean"] > 1.0
    assert by_id["HIQ_02"]["reading"]["healthy_over_paint_min"] >= PHI_INV
    # the view crosstalk's purity floors at φ⁻¹; the mesh counts are labeled
    assert by_id["HIQ_03"]["reading"]["level_purity"] >= PHI_INV
    assert by_id["HIQ_03"]["reading"]["n_overlay"] \
        == by_id["HIQ_03"]["reading"]["n_meshes"]
    # the channel spread is never zero
    assert by_id["HIQ_04"]["reading"]["channel_spread"] > 0.0
    assert by_id["HIQ_04"]["reading"]["channel_min"] >= PHI_INV
    # the colour levels are DBW digits 1-9
    assert all(1 <= x <= 9 for x in by_id["HIQ_05"]["reading"]["distinct_levels"])
    assert by_id["HIQ_05"]["reading"]["mean_level"] >= PHI_INV
    # the channels are distinct
    assert by_id["HIQ_06"]["reading"]["n_distinct_channels"] \
        == by_id["HIQ_06"]["reading"]["n_targets"]
    # the quantization distortion is never zero
    assert by_id["HIQ_07"]["reading"]["quant_err_mean"] > 0.0
    assert by_id["HIQ_07"]["reading"]["quant_err_max"] > 0.0
    # the propagation ratio floors at φ⁻¹
    assert by_id["HIQ_08"]["reading"]["prop_ratio"] >= PHI_INV
    # the uniformity floors at φ⁻¹
    assert by_id["HIQ_09"]["reading"]["uniformity"] >= PHI_INV
    # the metrological RMS is bounded below by φ⁻³
    assert by_id["HIQ_10"]["reading"]["rms_heal_delta"] >= VOID_GUARD
    assert by_id["HIQ_10"]["phi_anchor"] == "void_guard"
    # the decode fidelity is within-γ
    assert by_id["HIQ_11"]["reading"]["within_gamma"] is True
    assert by_id["HIQ_11"]["conversion_kind"] == "gamma"
    # the decoded document's integrity holds
    assert by_id["HIQ_12"]["reading"]["display_sha256_rederives"] is True
    assert by_id["HIQ_12"]["reading"]["n_overlay"] \
        == by_id["HIQ_12"]["reading"]["n_meshes"]


def test_family_g_the_medical_display_qa_lane():
    """The AAPM RPT 270 / DICOM PS3.14 lane: the luminance ratios, the
    luminance response, the calibration record, the colour tracking."""
    from battery.corporate.families import family_g_holography as fam

    rows = [r for r in fam.build_rows() if r["group"] == "medical_display_qa"]
    assert len(rows) == GROUP_SIZES["medical_display_qa"]
    by_id = {r["id"]: r for r in rows}
    # the calibrated luminance ratio is above 1.0
    assert by_id["MDQ_01"]["reading"]["calibrated_luminance_ratio"] > 1.0
    # the measured luminance ratio is above 1.0
    assert by_id["MDQ_02"]["reading"]["luminance_ratio"] > 1.0
    # the ambience ratio is within the suggested limit and never zero
    assert by_id["MDQ_03"]["reading"]["ambience_ratio"] <= 0.25
    assert by_id["MDQ_03"]["reading"]["ambience_ratio"] > 0.0
    # the luminance response floors at φ⁻¹
    assert by_id["MDQ_04"]["reading"]["min_coherence"] >= PHI_INV
    assert by_id["MDQ_04"]["reading"]["min_coherence"] > C_CRIT
    # the GSDF conformance is within-γ
    assert by_id["MDQ_05"]["reading"]["within_gamma"] is True
    assert by_id["MDQ_05"]["conversion_kind"] == "gamma"
    # the display's constants equal the built anchors
    assert by_id["MDQ_06"]["reading"]["C_CRIT"] == C_CRIT
    assert by_id["MDQ_06"]["reading"]["C_TARGET"] == C_TARGET
    assert by_id["MDQ_06"]["reading"]["PHI_INV"] == PHI_INV
    # the transmissive / reflective analogues floor at φ⁻¹
    assert by_id["MDQ_07"]["reading"]["transmissive_reading"] > C_CRIT
    assert by_id["MDQ_08"]["reading"]["reflective_reading"] > C_CRIT
    # the calibration record: the chain verifies and binds the MASTER
    assert by_id["MDQ_09"]["reading"]["chain_ok"] is True
    assert by_id["MDQ_09"]["reading"]["chain_genesis_ok"] is True
    assert by_id["MDQ_09"]["reading"]["display_receipt_input"] \
        == by_id["MDQ_09"]["reading"]["bound_input_sha256"]
    # the colour tracking purity floors at φ⁻¹
    assert by_id["MDQ_10"]["reading"]["colour_purity"] >= PHI_INV
    # the luminance uniformity floors at φ⁻¹
    assert by_id["MDQ_11"]["reading"]["uniformity"] >= PHI_INV
    # the temporal + spatial performance holds
    assert by_id["MDQ_12"]["reading"]["bounded"] is True
    assert by_id["MDQ_12"]["reading"]["c_min"] > C_CRIT
    assert abs(by_id["MDQ_12"]["reading"]["comb_invariant_hz"]
               - by_id["MDQ_12"]["reading"]["expected_invariant"]) \
        <= 1e-9 * by_id["MDQ_12"]["reading"]["expected_invariant"]


def test_family_g_the_holographic_regrowth_display_lane():
    """The holographic regrowth display lane: the growth-direction C_eff
    delta, the redaction rule, the leave-as-found on a failed render."""
    from battery.corporate.families import family_g_holography as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "hologram_regrowth_display"]
    assert len(rows) == GROUP_SIZES["hologram_regrowth_display"]
    by_id = {r["id"]: r for r in rows}
    # the regrowth hologram renders through the atlas
    assert by_id["HRD_01"]["reading"]["n_paint"] \
        == by_id["HRD_01"]["reading"]["n_structures"]
    assert by_id["HRD_01"]["reading"]["min_coherence"] >= PHI_INV
    assert by_id["HRD_01"]["reading"]["book_ok"] is True
    # the paint maps to the φ-ladder
    assert by_id["HRD_02"]["reading"]["all_digits_in_range"] is True
    assert 1 <= by_id["HRD_02"]["reading"]["paint_digit_of_ground"] <= 9
    # the two clocks in φ
    assert by_id["HRD_03"]["reading"]["window_min_h"] <= \
        by_id["HRD_03"]["reading"]["clock_b_window_h"] \
        <= by_id["HRD_03"]["reading"]["window_max_h"]
    assert abs(by_id["HRD_03"]["reading"]["window_at_target"] - 4.0) <= 1e-9
    assert abs(by_id["HRD_03"]["reading"]["window_at_crit"] - 24.0) <= 1e-9
    # the growth-direction C_eff delta
    assert by_id["HRD_04"]["reading"]["rms_heal_delta"] >= VOID_GUARD
    assert by_id["HRD_04"]["reading"]["verify_verdict"] == "VERIFIED"
    assert by_id["HRD_04"]["phi_anchor"] == "void_guard"
    # the tissue clock's endpoints
    assert abs(by_id["HRD_05"]["reading"]["window_at_target"] - 4.0) <= 1e-9
    assert abs(by_id["HRD_05"]["reading"]["window_at_crit"] - 24.0) <= 1e-9
    # the redaction rule
    assert by_id["HRD_06"]["reading"]["mechanism_redacted"] is True
    assert by_id["HRD_06"]["reading"]["tokens_absent_from_document"] is True
    assert by_id["HRD_06"]["reading"]["tokens_absent_from_panel"] is True
    assert by_id["HRD_06"]["reading"]["tokens_absent_from_overlay"] is True
    assert by_id["HRD_06"]["reading"]["overlay_mechanism_redacted"] is True
    # the human output renders the work
    assert by_id["HRD_07"]["reading"]["carries_work_line"] is True
    assert by_id["HRD_07"]["reading"]["carries_clocks_legend"] is True
    assert by_id["HRD_07"]["reading"]["carries_declaration"] is True
    assert by_id["HRD_07"]["reading"]["n_clock_a_rows"] \
        == by_id["HRD_07"]["reading"]["n_paint"]
    # the machine output's integrity
    assert by_id["HRD_08"]["reading"]["display_sha256_rederives"] is True
    assert by_id["HRD_08"]["reading"]["n_overlay"] \
        == by_id["HRD_08"]["reading"]["n_meshes"]
    assert by_id["HRD_08"]["reading"]["verdict"] == "[DECLARED]"
    # the leave-as-found on a failed render
    assert by_id["HRD_09"]["reading"]["refusal_absent"] == \
        "R2_BODY_DISPLAY_NO_ROWS_REFUSED"
    assert by_id["HRD_09"]["reading"]["refusal_bad_rung"] == \
        "R2_BODY_DISPLAY_BAD_RUNG_REFUSED"
    assert by_id["HRD_09"]["reading"]["refusal_digit"] == \
        "R2_BODY_DISPLAY_DIGIT_RANGE_REFUSED"
    assert by_id["HRD_09"]["reading"]["atlas_unchanged"] is True
    assert by_id["HRD_09"]["reading"]["listen_back_unchanged"] is True
    assert by_id["HRD_09"]["phi_anchor"] == "R2_BODY_DISPLAY_NO_ROWS_REFUSED"
    assert by_id["HRD_09"]["conversion_kind"] == "refusal"


# -- the convention's hard checks --------------------------------------------
def test_family_g_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_g_holography as fam

    clause = fam._clause("ISO 17901-2:2015", "§6.5", "the criterion",
                         "the source")
    bad = fam._row("G_BAD", "hologram_exposure", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("G_BAD", "φ⁻¹", PHI_INV, True, "the detail"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("G_GOOD", "hologram_exposure", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("G_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_g_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_g_holography as fam

    clause = fam._clause("ISO 17901-2:2015", "§6.5", "the criterion",
                         "the source")
    zero = fam._row("G_ZERO", "hologram_exposure", "a zero-assertion row",
                    clause, "a conversion", "an artifact", {},
                    fam.A("G_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("G_FLAG", "hologram_exposure", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("G_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise
    # THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    # the assertion's actual) is REFUSED — the guard walks both containers.
    reading_zero = fam._row(
        "G_READZERO", "hologram_exposure", "a zero-reading row", clause,
        "a conversion", "an artifact",
        {"floored_reading": 0.0, "c_eff": 0.0},
        fam.A("G_READZERO", "φ⁻¹", {"floored_reading": 0.0}, True,
              "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = fam._row(
        "G_ACTUALZERO", "hologram_exposure", "a zero-actual row", clause,
        "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("G_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = fam._row(
        "G_PROSEZERO", "hologram_exposure", "a prose-zero row", clause,
        "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("G_PROSEZERO", "the coherence is zero",
              {"floored_reading": PHI_INV}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero and an exact-agreement
    # DEVIATION zero are not field readings — no raise.
    count = fam._row(
        "G_COUNT", "hologram_image_quality", "a count row", clause,
        "a conversion", "an artifact",
        {"n_meshes": 0, "rung": 0, "closure": 0.0, "heal_delta": 0.0},
        fam.A("G_COUNT", "the mesh COUNT is 0 (a discrete count)",
              {"n_meshes": 0, "closure": 0.0}, True, "the detail"),
        "floor", "phi_inv")
    fam._validate_rows([count])   # no raise


def test_family_g_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_g.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_g.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points ``_common.RESULTS_DIR`` at ``tmp_path`` and
    then asserts the committed artifact's bytes are UNCHANGED, that its bound
    carrier names the MASTER (read from ``gen/PHI_ONE_MANIFEST.json``, never a
    literal), and that its content equals the CURRENT run's.
    """
    import json
    import sys

    from battery.corporate.families import family_g_holography as fam
    from battery.run_battery import run_family_g_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_g.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_g_battery()
    assert result["pass"] is True
    written = tmp_path / "family_g.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_g"
    assert on_disk["outputs"]["n_tests"] == 45
    assert on_disk["outputs"]["n_pass"] == 45
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_g.json is absent"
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
        f"the committed family_g.json carries "
        f"{committed_doc['outputs']['n_tests']} tests, not fam.N_TESTS = "
        f"{fam.N_TESTS} — the artifact is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed family_g.json's row ids do not match build_rows() — "
        "the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed family_g.json's row verdicts do not match the current "
        "run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed family_g.json's row readings do not match the current "
        "run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_g.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes construct PhibedCLI "
        f"with no --wav, so they bind DEFAULT_WAV (wave/PHI_ONE_MASTER.wav) "
        f"regardless of the runner's --wav; regenerate the artifact by "
        f"running the battery runner")


def test_family_g_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a "Terms and definitions" clause.

    RED PROOF: a fabricated cite (a definitions clause; an unregistered
    subclause; an unregistered standard) is REFUSED by the validator — never
    silently passed.
    """
    from battery.corporate.families import family_g_holography as fam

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
        return fam._row("G_CITE", "hologram_exposure", "a cite row", clause,
                        "a conversion", "an artifact",
                        {"ground": fam.PHI_INV},
                        fam.A("G_CITE", "φ⁻¹", fam.PHI_INV, True,
                              "the detail"),
                        "floor", "phi_inv")

    # a definitions clause (the fabrication this map previously carried)
    defs = _row(fam._clause("ISO 17901-2:2015",
                             "§3.2 The exposure characteristics curve",
                             "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    # an unregistered subclause of a registered standard
    unreg = _row(fam._clause("ISO 17901-2:2015",
                              "§6.9 The fabricated subclause",
                              "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    # an unregistered standard
    unreg_std = _row(fam._clause("ISO 17901-2:99:2099",
                                  "§6.5 The fabricated standard",
                                  "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    # a lawful row is accepted
    good = _row(fam._clause("ISO 17901-2:2015",
                             "§6.5 Exposure characteristics curve measurement "
                             "method for recording of the hologram",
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


def test_family_g_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_g_holography as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family G table has malformed rows (id, cell "
        f"count): {malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} family G rows but build_rows() "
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
def _family_g_section(text: str) -> str:
    """The Family G section of CONVERSIONS.md (the register table's scope)."""
    start = text.index("# FAMILY G")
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
    """Parse the Family G section's 'VERIFIED subclauses' table.

    Returns ``{standard: set(tokens)}``.  The standard is the row's bold label;
    it resolves to the unique ``CITED_CLAUSES`` key that equals it or starts
    with it (the table bolds the short designation, the register carries the
    full designation).
    """
    from battery.corporate.families import family_g_holography as fam

    out = {}
    for line in _family_g_section(str(text)).splitlines():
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


def test_family_g_the_register_table_matches_the_module():
    """The CONVERSIONS.md 'VERIFIED subclauses' table is a generated copy of the
    module's ``CITED_CLAUSES`` register — this guard parses it (expanding the
    ``§A–§B`` ranges) and compares it to the code, so the human copy cannot
    drift.

    RED PROOF: a mutated table entry (a replaced subclause) is DETECTED — the
    parsed table no longer equals the register.
    """
    from battery.corporate.families import family_g_holography as fam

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
    assert {"5.2.1", "5.2.2", "5.2.3", "5.2.4", "5.2.5"} <= parsed[
        "ISO/IEC 21794-5:2024"]
    assert {"2.1.1", "2.1.2", "2.1.3", "2.1.4"} <= parsed[
        "AAPM Report No. 270 (Display Quality Assurance, 2019)"]
    # RED: a mutated table entry is detected (never passes silent)
    mutated = _register_table(_family_g_section(text).replace("§6.8.1",
                                                              "§9.9.9"))
    assert mutated != expected, "a mutated register table entry was NOT detected"

