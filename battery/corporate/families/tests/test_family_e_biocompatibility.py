# -*- coding: utf-8 -*-
"""Family E — Biocompatibility (ISO 10993 series): the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 40 tests in five groups (cytotoxicity 10 /
    sensitization 8 / irritation 8 / acute_subchronic 8 /
    pyrogenicity_leachables 6);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.  The scope is
    honest: no FIELD READING is zero; DISCRETE COUNTS are counts (a rung
    index, a DBW digit, an operation/seat count may be 0) and a zero
    DIFFERENCE / DEVIATION is exact agreement.

EVERY assertion runs against the build's OWN biocompatibility faces — the DBW
digit-carrier lattice, the atlas's 43 declared structures and their rung lanes,
the governor's hold check and stop path, the Law-206 progression, the D7 dose
meter's own record, the emergency brake's predicates, and the estate's own
ISO 10993 compliance battery.  The conversion is [PREDICTED]; the external
clauses are the CLAIM MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family E).
GROUP_SIZES = {"cytotoxicity": 10, "sensitization": 8, "irritation": 8,
               "acute_subchronic": 8, "pyrogenicity_leachables": 6}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("CYT_", "SEN_", "IRR_", "DOSE_", "PYR_", "LEA_")


# -- the RED convention ------------------------------------------------------
def test_family_e_carries_forty_converted_tests():
    """The family module exists and carries the 40 converted tests."""
    from battery.corporate.families import family_e_biocompatibility as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 40
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_e_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_e_biocompatibility as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_e_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_e_biocompatibility as fam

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
def test_family_e_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_e_biocompatibility as fam

    clause = fam._clause("ISO 10993-5:2009", "§8.5 Determination of "
                         "cytotoxicity", "the criterion", "the source")
    failing = fam._row("E_X", "cytotoxicity", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("E_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("E_Y", "cytotoxicity", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("E_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"
    passing["verdict"] = "FAIL"          # disagree with the passing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([passing])
    failing["verdict"] = "PASS"          # disagree with the failing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([failing])


def test_family_e_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading.

    THE WIDENED GUARD: the row's ``reading`` AND its assertion's ``actual``
    numeric leaves are scanned for a ``0`` / ``0.0``; a zero is a fail unless
    its key is a discrete count / index or an exact-agreement deviation (the
    honest scope: no FIELD READING is zero; discrete counts are counts; a
    zero difference is exact agreement).  A prose ``expected`` that claims a
    zero value is a fail unless it names a count / a deviation.
    """
    from battery.corporate.families import family_e_biocompatibility as fam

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


def test_family_e_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_e_biocompatibility as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 40, "[PREDICTED]": 40,
                      "[VERIFIED]": 40}, counts


def test_family_e_all_forty_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own biocompatibility faces."""
    from battery.corporate.families import family_e_biocompatibility as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 40
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_e_the_cytotoxicity_contacts_are_the_carriers_own():
    """The ten cytotoxicity contacts are the DBW carrier at each structure's
    declared rung: the reading floors at the deep floor φ⁻³ (never zero) and
    the cytotoxic response is the governor's own refusal."""
    from battery.corporate.families import family_e_biocompatibility as fam

    rows = [r for r in fam.build_rows() if r["group"] == "cytotoxicity"]
    assert len(rows) == GROUP_SIZES["cytotoxicity"]
    by_id = {r["id"]: r for r in rows}
    for row in rows:
        r = row["reading"]
        assert r["floored_reading"] >= VOID_GUARD - 1e-12, row
        assert r["ground"] == PHI_INV, row
        assert r["c_crit"] == C_CRIT, row
        assert row["reading"]["receipt_hash"], row
        # the contact digit is the RUNG-DIGIT ANALOGUE, not the atlas's
        # nominal healthy digit 8
        assert r["contact_digit_analogue"] == (
            "the rung-digit analogue (the structure's declared rung read as "
            "the DBW digit), not the atlas's nominal healthy digit 8"), row
        # the cytotoxic response is the governor's own verdict
        assert r["held"] == (r["c_eff"] >= C_CRIT), row
    # the whole-body rung-0 contact reads the never-zero digit 0
    whole = by_id["CYT_01"]["reading"]
    assert whole["code"] == "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    assert whole["raw_spoken"] is True
    assert whole["rung"] == 0
    # CYT_01's detail names the φ-ground floor + the REGISTRY's code (never
    # the deep floor, never a governor hold-fail)
    cyt01_detail = by_id["CYT_01"]["assertion"]["detail"]
    assert "φ-ground φ⁻¹" in cyt01_detail, cyt01_detail
    assert "registry's digit-range refusal" in cyt01_detail, cyt01_detail
    assert "not a governor hold-fail" in cyt01_detail, cyt01_detail
    # the low-rung contacts are cytotoxic (below C_crit) — SPOKEN, never zero
    for rid in ("CYT_02", "CYT_03", "CYT_04", "CYT_05", "CYT_06", "CYT_07",
                "CYT_08"):
        r = by_id[rid]["reading"]
        assert r["cytotoxic"] is True, rid
        assert r["code"] == "R2_SAFETY_HOLD_FAIL", rid
        assert r["held"] is False, rid
    # the high-rung contacts hold
    for rid in ("CYT_09", "CYT_10"):
        r = by_id[rid]["reading"]
        assert r["cytotoxic"] is False, rid
        assert r["held"] is True, rid
        assert by_id[rid]["phi_anchor"] == "void_guard", rid


def test_family_e_the_sensitization_two_challenge_refuses():
    """The two-challenge drill: the induction primes within-γ; a sensitized
    response refuses on the challenge."""
    from battery.corporate.families import family_e_biocompatibility as fam

    rows = [r for r in fam.build_rows() if r["group"] == "sensitization"]
    assert len(rows) == GROUP_SIZES["sensitization"]
    by_id = {r["id"]: r for r in rows}
    for row in rows:
        r = row["reading"]
        assert r["induction_within_gamma"] is True, row
        assert r["prime_within_gamma"] is True, row
        # the challenged digit is the RUNG-DIGIT ANALOGUE, not the atlas's
        # nominal healthy digit 8
        assert r["challenge_digit_analogue"] == (
            "the rung-digit analogue (the structure's declared rung read as "
            "the challenged DBW digit), not the atlas's nominal healthy "
            "digit 8"), row
        assert (r["sensitized"]
                == (r["response_dropped"] and r["held"] is False)), row
        assert (r["sensitized"]
                == (r["code"] == "R2_SAFETY_HOLD_FAIL")), row
    # the low-digit challenges refuse on the challenge
    for rid in ("SEN_01", "SEN_02", "SEN_03", "SEN_04", "SEN_05"):
        r = by_id[rid]["reading"]
        assert r["sensitized"] is True, rid
        assert r["code"] == "R2_SAFETY_HOLD_FAIL", rid
        assert by_id[rid]["phi_anchor"] == "R2_SAFETY_HOLD_FAIL", rid
    # the high-digit challenges hold (no sensitization)
    for rid in ("SEN_06", "SEN_07", "SEN_08"):
        assert by_id[rid]["reading"]["sensitized"] is False, rid
        assert by_id[rid]["phi_anchor"] == "gamma", rid


def test_family_e_the_irritation_transients_recover():
    """The transient disturbance recovers within-γ of C_TARGET and raises NO
    refusal; the recovery is the measured reading."""
    from battery.corporate.families import family_e_biocompatibility as fam

    rows = [r for r in fam.build_rows() if r["group"] == "irritation"]
    assert len(rows) == GROUP_SIZES["irritation"]
    for row in rows:
        r = row["reading"]
        assert r["recovered_within_gamma"] is True, row
        assert r["held"] is True, row
        assert r["refused"] is False, row
        assert r["delta_floored"] == PHI_INV, row
        assert r["floor"] == PHI_INV, row
        assert row["conversion_kind"] == "gamma", row
        assert row["phi_anchor"] == "gamma", row


def test_family_e_the_dose_windows_run_the_governor_stop():
    """The dose-window drill: the response at each window; a toxic window runs
    the governor's stop path (leave-as-found); the window count is the D7
    meter's own record."""
    from battery.corporate.families import family_e_biocompatibility as fam

    rows = [r for r in fam.build_rows() if r["group"] == "acute_subchronic"]
    assert len(rows) == GROUP_SIZES["acute_subchronic"]
    data = fam.run()
    assert data["outputs"]["window_count"] == len(fam.DOSE_WINDOWS) == 8
    # the non-tautological check: the meter's granted budgets sum to the dose
    # windows (never a re-spelled window count)
    assert data["outputs"]["granted_cycles"] == sum(fam.DOSE_WINDOWS)
    toxic = 0
    for row in rows:
        r = row["reading"]
        assert r["held"] == (r["response_coherence"] >= fam.POLICY_FLOOR), row
        assert r["policy_floor"] == fam.POLICY_FLOOR, row
        assert (row["assertion"]["actual"]["granted_cycles"]
                == sum(fam.DOSE_WINDOWS)), row
        if r["toxic"]:
            toxic += 1
            assert r["snapshot_restored"] is True, row
            assert len(r["stop_sequence"]) >= 4, row
            assert row["phi_anchor"] == "leave_as_found", row
            assert row["conversion_kind"] == "floor", row
        else:
            assert r["snapshot_restored"] is None, row
            assert row["phi_anchor"] == "gamma", row
    assert toxic == 4, toxic
    # the toxic windows are the four lowest dose windows
    assert [r["reading"]["window"] for r in rows if r["reading"]["toxic"]] \
        == [1, 2, 3, 4]


def test_family_e_the_pyrogenicity_and_leachables_faces():
    """The fever-response analogue (the coherence temperature in its band; the
    zero thermal discipline; the pyrogenic challenge freezing the brake) and
    the leachables (the φ⁻² ceiling, the carrier emission, the pure alphabet)."""
    from battery.corporate.families import family_e_biocompatibility as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "pyrogenicity_leachables"]
    assert len(rows) == GROUP_SIZES["pyrogenicity_leachables"]
    by_id = {r["id"]: r for r in rows}
    # PYR_01 — the coherence temperature holds its closed-form band
    band = by_id["PYR_01"]["reading"]
    assert band["cross_check_ok"] is True
    assert band["omega_C"] >= PHI_INV
    assert by_id["PYR_01"]["phi_anchor"] == "gamma"
    # PYR_02 — the thermal discipline (a discrete count of zero operations)
    thermal = by_id["PYR_02"]["reading"]
    assert thermal["zero_thermal_operations"] is True
    assert thermal["pass"] is True
    assert by_id["PYR_02"]["phi_anchor"] == "phi_inv"
    # the count is LABELED a discrete count in the prose (the honest scope)
    assert "discrete count" in by_id["PYR_02"]["assertion"]["expected"]
    # PYR_03 — the pyrogenic challenge freezes the brake, DRIVEN FROM THE
    # OVER-DRIVEN SESSION's own channel + granted ledger
    chal = by_id["PYR_03"]["reading"]
    assert chal["above_band"] is True
    assert chal["cross_check_ok"] is False
    assert chal["brake_freeze"] is True
    assert chal["code"] == "R2_EMERGENCY_BUDGET_REFUSED"
    assert by_id["PYR_03"]["phi_anchor"] == "R2_EMERGENCY_BUDGET_REFUSED"
    over_c = C_TARGET + 0.04 + GAMMA * (C_TARGET - (C_TARGET + 0.04))
    assert chal["brake_c_channel"] == pytest.approx(over_c)
    assert chal["brake_ledger_g"] == 1.0
    assert chal["brake_ledger_g"] < chal["brake_first_wrap_g"]
    # the sterility predicate freezes; a funded ledger clears (the contrast)
    assert chal["brake_sterile_freeze"] is True
    assert chal["brake_sterile_code"] == "R2_EMERGENCY_STERILITY_REFUSED"
    assert chal["brake_clear_freeze"] is False
    # LEA_01 — the leachables clear the φ⁻² dilution ceiling
    dil = by_id["LEA_01"]["reading"]
    assert dil["dilution_ceiling"] == pytest.approx(PHI_INV ** 2)
    assert dil["within_ceiling"] is True
    assert dil["actives_g"] <= dil["envelope_limit_g"]
    # LEA_02 — the carrier emission stays on the exact ladder
    emi = by_id["LEA_02"]["reading"]
    assert emi["within_gamma"] is True
    assert emi["worst_rel_dev"] <= GAMMA
    assert all(v["emission_hz"] > 0.0 for v in emi["emissions"].values())
    # LEA_03 — the body-native alphabet (the zero-free lattice)
    pur = by_id["LEA_03"]["reading"]
    assert pur["alphabet_pure"] is True
    assert pur["lattice_zero_free"] is True
    assert pur["digits"][0] == 1 and pur["digits"][-1] == 9
    assert by_id["LEA_03"]["phi_anchor"] == "void_guard"


# -- the convention's hard checks --------------------------------------------
def test_family_e_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_e_biocompatibility as fam

    clause = fam._clause("ISO 10993-5:2009", "§8.5 Determination of "
                         "cytotoxicity", "the criterion", "the source")
    bad = fam._row("E_BAD", "cytotoxicity", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("E_BAD", "φ⁻¹", PHI_INV, True, "the detail"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("E_GOOD", "cytotoxicity", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("E_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_e_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_e_biocompatibility as fam

    clause = fam._clause("ISO 10993-5:2009", "§8.5 Determination of "
                         "cytotoxicity", "the criterion", "the source")
    zero = fam._row("E_ZERO", "cytotoxicity", "a zero-assertion row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("E_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("E_FLAG", "cytotoxicity", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("E_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise
    # THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    # the assertion's actual) is REFUSED — the guard walks both containers.
    reading_zero = fam._row(
        "E_READZERO", "cytotoxicity", "a zero-reading row", clause,
        "a conversion", "an artifact",
        {"floored_reading": 0.0, "c_eff": 0.0},
        fam.A("E_READZERO", "φ⁻¹", {"floored_reading": 0.0}, True,
              "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = fam._row(
        "E_ACTUALZERO", "cytotoxicity", "a zero-actual row", clause,
        "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("E_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = fam._row(
        "E_PROSEZERO", "cytotoxicity", "a prose-zero row", clause,
        "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("E_PROSEZERO", "the coherence is zero",
              {"floored_reading": PHI_INV}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero and an exact-agreement
    # DEVIATION zero are not field readings — no raise.
    count = fam._row(
        "E_COUNT", "pyrogenicity_leachables", "a count row", clause,
        "a conversion", "an artifact",
        {"thermal_ops": 0, "foreign_seats": 0, "delta": 0.0,
         "rel_dev": 0.0},
        fam.A("E_COUNT", "the thermal operations COUNT is 0 (a discrete "
              "count)", {"thermal_ops": 0, "worst_rel_dev": 0.0}, True,
              "the detail"),
        "floor", "phi_inv")
    fam._validate_rows([count])   # no raise


def test_family_e_the_result_json_is_written_by_the_runner(tmp_path,
                                                            monkeypatch):
    """The runner writes ``family_e.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_e.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points ``_common.RESULTS_DIR`` at ``tmp_path`` and
    then asserts the committed artifact's bytes are UNCHANGED, that its bound
    carrier names the MASTER (read from ``gen/PHI_ONE_MANIFEST.json``, never a
    literal), and that its content equals the CURRENT run's.
    """
    import json
    import sys

    from battery.corporate.families import family_e_biocompatibility as fam
    from battery.run_battery import run_family_e_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_e.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_e_battery()
    assert result["pass"] is True
    written = tmp_path / "family_e.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_e"
    assert on_disk["outputs"]["n_tests"] == 40
    assert on_disk["outputs"]["n_pass"] == 40
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_e.json is absent"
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
        f"the committed family_e.json carries "
        f"{committed_doc['outputs']['n_tests']} tests, not fam.N_TESTS = "
        f"{fam.N_TESTS} — the artifact is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed family_e.json's row ids do not match build_rows() — "
        "the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed family_e.json's row verdicts do not match the current "
        "run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed family_e.json's row readings do not match the current "
        "run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_e.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes construct PhibedCLI "
        f"with no --wav, so they bind DEFAULT_WAV (wave/PHI_ONE_MASTER.wav, "
        f"phibed/box/receipt.py:41) regardless of the runner's --wav; "
        f"regenerate the artifact by running the battery runner")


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


def test_family_e_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_e_biocompatibility as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family E table has malformed rows (id, cell "
        f"count): {malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} family E rows but build_rows() "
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
