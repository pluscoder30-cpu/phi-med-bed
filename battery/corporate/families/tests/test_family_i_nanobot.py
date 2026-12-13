# -*- coding: utf-8 -*-
"""Family I — Nanobot & Meldoid (ISO/TC 229 + the in-vivo tracking/
localization literature): the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 90 tests in seven groups
    (characterization 15 / release_detection 12 /
    in_vivo_tracking_localization 15 / active_vs_passive_transport 12 /
    swarm_coordination_meldoid_mesh 12 / safety_assessment_census_law 12 /
    recall_hygiene 12);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.  The scope is
    honest: no FIELD READING is zero; DISCRETE COUNTS are counts (a rung
    index, a DBW digit, a census out/in, a mesh count, a ledger quantity may
    be 0), a DECLARED material coupling κ is a level, and a zero DIFFERENCE /
    DEVIATION is exact agreement.

EVERY assertion runs against the build's OWN nanobot + meldoid faces — the
DBW carrier lattice + the digit/rung-range walls, the DBW seed, the nanoid
air lane + roster/census (a real flight), the recall + census close-out, the
overseer beats, the meldoid mesh (the T15 feed rows + the two-caste registry
+ the mineral ledger), the Law-189 transport, the safety governor and the ear
contract.  The conversion is [PREDICTED]; the external clauses are the CLAIM
MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family I).
GROUP_SIZES = {
    "characterization": 15,
    "release_detection": 12,
    "in_vivo_tracking_localization": 15,
    "active_vs_passive_transport": 12,
    "swarm_coordination_meldoid_mesh": 12,
    "safety_assessment_census_law": 12,
    "recall_hygiene": 12,
}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("CH_", "REL_", "INV_", "TRN_", "SWM_", "SAF_", "REC_")


# -- the RED convention ------------------------------------------------------
def test_family_i_carries_ninety_converted_tests():
    """The family module exists and carries the 90 converted tests."""
    from battery.corporate.families import family_i_nanobot as fam

    # the test's own GROUP_SIZES literal is a DRIFT GUARD: it must equal the
    # module's, or the family's group structure changed under the doc.
    assert GROUP_SIZES == fam.GROUP_SIZES, (GROUP_SIZES, fam.GROUP_SIZES)
    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 90
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES
    # the alias module is the SAME object surface (never a second truth)
    from battery.corporate.families import family_i as alias
    assert alias.N_TESTS == fam.N_TESTS
    assert alias.build_rows()[0]["id"] == rows[0]["id"]


def test_family_i_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_i_nanobot as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_i_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_i_nanobot as fam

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
def test_family_i_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_i_nanobot as fam

    clause = fam._clause("ISO/TR 16196:2016", "§1 Scope", "the criterion",
                         "the source")
    failing = fam._row("I_X", "characterization", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("I_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("I_Y", "characterization", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("I_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"
    passing["verdict"] = "FAIL"          # disagree with the passing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([passing])
    failing["verdict"] = "PASS"          # disagree with the failing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([failing])


def test_family_i_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading.

    THE WIDENED GUARD: the row's ``reading`` AND its assertion's ``actual``
    numeric leaves are scanned for a ``0`` / ``0.0``; a zero is a fail unless
    its key is a discrete count / a declared level or an exact-agreement
    deviation (the honest scope: no FIELD READING is zero; discrete counts
    are counts; a declared κ is a level; a zero difference is exact
    agreement).  A prose ``expected`` that claims a zero value is a fail
    unless it names a count / a deviation.
    """
    from battery.corporate.families import family_i_nanobot as fam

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
                    f"declared level / a deviation")
    fam._validate_rows(fam.build_rows())   # the same rule, no raise


def test_family_i_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_i_nanobot as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 90, "[PREDICTED]": 90,
                      "[VERIFIED]": 90}, counts


def test_family_i_all_ninety_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own nanobot + meldoid
    faces."""
    from battery.corporate.families import family_i_nanobot as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 90
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_i_the_characterization_lane():
    """The carrier's size/shape/surface = the DBW digit structure: the 495-
    carrier lattice, the octave table, the digit codec, the invariant, the
    walls and the rung→octave map."""
    from battery.corporate.families import family_i_nanobot as fam

    rows = [r for r in fam.build_rows() if r["group"] == "characterization"]
    assert len(rows) == GROUP_SIZES["characterization"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["CH_01"]["reading"]["n_carriers"] == 495
    assert by_id["CH_01"]["reading"]["n_rungs"] == 55
    assert by_id["CH_01"]["reading"]["n_digits"] == 9
    assert by_id["CH_01"]["reading"]["zero_free"] is True
    assert by_id["CH_02"]["reading"]["n_octaves"] == 6
    assert by_id["CH_05"]["reading"]["roundtrip_ok"] is True
    assert by_id["CH_07"]["reading"]["min_depth"] > 0.0
    assert by_id["CH_08"]["reading"]["invariant_conserved"] is True
    assert by_id["CH_08"]["conversion_kind"] == "gamma"
    assert by_id["CH_11"]["reading"]["atomic_zero_free"] is True
    assert by_id["CH_13"]["reading"]["code"] == \
        "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    assert by_id["CH_13"]["conversion_kind"] == "refusal"
    assert by_id["CH_14"]["reading"]["code"] == \
        "R2_NANOBOT_RUNG_RANGE_REFUSED"


def test_family_i_the_release_detection_lane():
    """The TC 229 release method analogue = the census's departure/arrival
    records: the state ladder, the census detection, the packet rider and
    the refusal faces."""
    from battery.corporate.families import family_i_nanobot as fam

    rows = [r for r in fam.build_rows() if r["group"] == "release_detection"]
    assert len(rows) == GROUP_SIZES["release_detection"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["REL_02"]["reading"]["states"] == [
        "ISSUED", "IN_FLIGHT", "WORKING", "RETURNED"]
    assert by_id["REL_04"]["reading"]["row0_state"] == "RETURNED"
    assert by_id["REL_05"]["reading"]["code"] == \
        "R2_NANOID_TRANSITION_REFUSED"
    assert by_id["REL_06"]["reading"]["code"] == "R2_NANOID_ZERO_REFUSED"
    assert by_id["REL_08"]["reading"]["roster_recorded"] is True
    assert len(by_id["REL_08"]["reading"]["packet_sha256"]) == 64
    assert by_id["REL_09"]["reading"]["code"] == \
        "R2_AIR_TRANSPORT_DROPPED_REFUSED"
    assert by_id["REL_11"]["reading"]["nondict_code"] == \
        "R2_NANOID_RIDER_REFUSED"


def test_family_i_the_in_vivo_tracking_lane():
    """The in-vivo tracking/localization literature's metrics = the packet
    tracking + the census's position rows; the localization error is exact
    (a zero deviation) and the rung lane recovers within-γ."""
    from battery.corporate.families import family_i_nanobot as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "in_vivo_tracking_localization"]
    assert len(rows) == GROUP_SIZES["in_vivo_tracking_localization"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["INV_04"]["reading"]["localization_error"] == 0.0
    assert by_id["INV_04"]["reading"]["address_rung"] == \
        by_id["INV_04"]["reading"]["row_rung"]
    assert by_id["INV_05"]["reading"]["within_gamma"] is True
    assert by_id["INV_05"]["conversion_kind"] == "gamma"
    assert by_id["INV_07"]["reading"]["per_lambda_retained"] == \
        pytest.approx(0.5390030827, abs=1e-9)
    assert by_id["INV_08"]["reading"]["n_rows"] == 5
    assert by_id["INV_12"]["reading"]["code"] == \
        "R2_AIR_ADDRESS_SHAPE_REFUSED"
    assert by_id["INV_13"]["reading"]["distinct"] is True


def test_family_i_the_active_vs_passive_transport_lane():
    """The carriage law v = κ·e^(−d/(φ·λ)): the passive control, the active
    carriage, the ratio = φ, the fidelity floor and the Q-clock."""
    from battery.corporate.families import family_i_nanobot as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "active_vs_passive_transport"]
    assert len(rows) == GROUP_SIZES["active_vs_passive_transport"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["TRN_03"]["reading"]["ratio"] == pytest.approx(PHI)
    assert by_id["TRN_03"]["reading"]["ratio_floored"] >= PHI_INV
    assert by_id["TRN_07"]["reading"]["decay_long"] >= \
        by_id["TRN_07"]["reading"]["fidelity_floor"] > 0.0
    assert by_id["TRN_08"]["reading"]["n_endmembers"] == 8
    assert by_id["TRN_09"]["reading"]["q_multiplier_0"] == \
        pytest.approx(1.0)
    assert by_id["TRN_09"]["reading"]["q_multiplier_1"] == \
        pytest.approx(PHI)


def test_family_i_the_swarm_coordination_lane():
    """The Overseer beats (PRESENT/PRODUCTIVE/ON-BLUEPRINT), the meldoid
    senses (T15's feed rows), the FIELD_CASTE roles; a coordination failure
    refuses."""
    from battery.corporate.families import family_i_nanobot as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "swarm_coordination_meldoid_mesh"]
    assert len(rows) == GROUP_SIZES["swarm_coordination_meldoid_mesh"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["SWM_01"]["reading"]["verdict"] == "WORKING"
    assert by_id["SWM_02"]["reading"]["dormant_streak"] >= 2
    assert "DRIFT" in by_id["SWM_03"]["reading"]["alarms"]
    assert by_id["SWM_04"]["reading"]["code"] == "R2_WATCH_ABSENT_REFUSED"
    assert by_id["SWM_05"]["reading"]["instrument"] == "mesh_coherence"
    assert by_id["SWM_08"]["reading"]["n_members"] == 8
    assert by_id["SWM_09"]["reading"]["n_members"] == 8
    assert by_id["SWM_09"]["reading"]["n_divisions"] == 7
    assert by_id["SWM_10"]["reading"]["n_rungs"] == 9
    assert by_id["SWM_11"]["reading"]["working_frac"] >= PHI_INV


def test_family_i_the_safety_census_lane():
    """The nano-biomaterial risk framework mapped onto the estate's refusals;
    the census law out == in; an imbalance speaks; the leave-as-found stop."""
    from battery.corporate.families import family_i_nanobot as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "safety_assessment_census_law"]
    assert len(rows) == GROUP_SIZES["safety_assessment_census_law"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["SAF_03"]["reading"]["code"] == \
        "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["SAF_04"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    assert by_id["SAF_05"]["reading"]["balanced"] is True
    assert by_id["SAF_05"]["reading"]["out"] == \
        by_id["SAF_05"]["reading"]["in"] == 5
    assert by_id["SAF_06"]["reading"]["code"] == \
        "R2_NANOID_CENSUS_UNBALANCED_REFUSED"
    assert by_id["SAF_07"]["reading"]["balanced"] is True
    assert by_id["SAF_08"]["reading"]["overdraft_code"] == \
        "R2_MINERAL_GRANT_EXCEEDS_STOCK_REFUSED"
    assert by_id["SAF_09"]["reading"]["n_checks"] == 5
    assert by_id["SAF_12"]["phi_anchor"] == "leave_as_found"


def test_family_i_the_recall_hygiene_lane():
    """The recall directives acked per nanoid; the recall↔save pairing; a
    mid-flight hold abort's balance; the hygiene/refusal grammar."""
    from battery.corporate.families import family_i_nanobot as fam

    rows = [r for r in fam.build_rows() if r["group"] == "recall_hygiene"]
    assert len(rows) == GROUP_SIZES["recall_hygiene"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["REC_01"]["reading"]["n_recalled"] == 4
    assert by_id["REC_03"]["reading"]["census_kind"] == "nanoid-census"
    assert by_id["REC_04"]["reading"]["already_closed"] is True
    assert by_id["REC_04"]["reading"]["census_receipt"] is None
    assert by_id["REC_05"]["reading"]["code"] == \
        "R2_RECALL_STORE_UNREADABLE_REFUSED"
    assert by_id["REC_06"]["reading"]["census_balanced"] is True
    assert by_id["REC_07"]["reading"]["recall_kind"] == "recall"
    assert by_id["REC_08"]["reading"]["adjacent"] is True
    assert by_id["REC_08"]["reading"]["chained"] is True
    assert by_id["REC_11"]["reading"]["all_sealed"] is True
    assert by_id["REC_12"]["phi_anchor"] == "leave_as_found"


# -- the convention's hard checks --------------------------------------------
def test_family_i_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_i_nanobot as fam

    clause = fam._clause("ISO/TR 16196:2016", "§1 Scope", "the criterion",
                         "the source")
    bad = fam._row("I_BAD", "characterization", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("I_BAD", "φ⁻¹", PHI_INV, True, "the detail"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("I_GOOD", "characterization", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("I_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_i_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_i_nanobot as fam

    clause = fam._clause("ISO/TR 16196:2016", "§1 Scope", "the criterion",
                         "the source")
    zero = fam._row("I_ZERO", "characterization", "a zero-assertion row",
                    clause, "a conversion", "an artifact", {},
                    fam.A("I_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("I_FLAG", "characterization", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("I_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise
    # THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    # the assertion's actual) is REFUSED — the guard walks both containers.
    reading_zero = fam._row(
        "I_READZERO", "characterization", "a zero-reading row",
        clause, "a conversion", "an artifact",
        {"floored_reading": 0.0, "coherence": 0.0},
        fam.A("I_READZERO", "φ⁻¹", {"floored_reading": 0.0}, True,
              "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = fam._row(
        "I_ACTUALZERO", "characterization", "a zero-actual row",
        clause, "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("I_ACTUALZERO", "φ⁻¹", {"coherence": 0}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = fam._row(
        "I_PROSEZERO", "characterization", "a prose-zero row",
        clause, "a conversion", "an artifact", {"floored_reading": PHI_INV},
        fam.A("I_PROSEZERO", "the coherence is zero",
              {"floored_reading": PHI_INV}, True, "the detail"),
        "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero, a DECLARED κ level and an
    # exact-agreement DEVIATION zero are not field readings — no raise.
    count = fam._row(
        "I_COUNT", "release_detection", "a count row", clause,
        "a conversion", "an artifact",
        {"n_rows": 0, "digit": 0, "kappa": 0.0, "residual": 0.0,
         "localization_error": 0.0},
        fam.A("I_COUNT", "the mesh COUNT is 0 (a discrete count)",
              {"n_rows": 0, "residual": 0.0}, True, "the detail"),
        "floor", "phi_inv")
    fam._validate_rows([count])   # no raise


def test_family_i_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_i.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_i.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points every ``_common`` module instance's
    ``RESULTS_DIR`` at ``tmp_path`` and then asserts the committed artifact's
    bytes are UNCHANGED, that its bound carrier names the MASTER (read from
    ``gen/PHI_ONE_MANIFEST.json``, never a literal), and that its content
    equals the CURRENT run's.
    """
    import json
    import sys

    from battery._common import write_result
    from battery.corporate.families import family_i_nanobot as fam

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_i.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = fam.run()
    assert result["pass"] is True
    write_result(result["id"], result)
    written = tmp_path / "family_i.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_i"
    assert on_disk["outputs"]["n_tests"] == 90
    assert on_disk["outputs"]["n_pass"] == 90
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_i.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        f"the committed family_i.json carries "
        f"{committed_doc['outputs']['n_tests']} tests, not fam.N_TESTS = "
        f"{fam.N_TESTS} — the artifact is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed family_i.json's row ids do not match build_rows() — "
        "the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed family_i.json's row verdicts do not match the current "
        "run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed family_i.json's row readings do not match the current "
        "run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_i.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes construct PhibedCLI "
        f"with no --wav, so they bind DEFAULT_WAV (wave/PHI_ONE_MASTER.wav) "
        f"regardless of the runner's --wav; regenerate the artifact by "
        f"running the battery runner")


def test_family_i_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a "Terms and definitions" clause.

    RED PROOF: a fabricated cite (a definitions clause; an unregistered
    subclause; an unregistered standard) is REFUSED by the validator — never
    silently passed.
    """
    from battery.corporate.families import family_i_nanobot as fam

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
        return fam._row("I_CITE", "characterization", "a cite row",
                        clause, "a conversion", "an artifact",
                        {"ground": fam.PHI_INV},
                        fam.A("I_CITE", "φ⁻¹", fam.PHI_INV, True,
                              "the detail"),
                        "floor", "phi_inv")

    # a definitions clause (the fabrication this map previously carried)
    defs = _row(fam._clause("ISO 21363:2020",
                             "§3 Terms, definitions and symbols",
                             "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    # an unregistered subclause of a registered standard
    unreg = _row(fam._clause("ISO 21363:2020",
                              "§9.9 The fabricated subclause",
                              "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    # an unregistered standard
    unreg_std = _row(fam._clause("ISO/TR 16196:9999",
                                  "§1 The fabricated standard",
                                  "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    # a lawful row is accepted
    good = _row(fam._clause("ISO/TR 16196:2016",
                             "§1 Scope",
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


def _proving_test_for(group: str) -> str:
    """The group's proving-test function (the claim map's Proving-test
    column)."""
    return {
        "characterization": "test_family_i_the_characterization_lane",
        "release_detection": "test_family_i_the_release_detection_lane",
        "in_vivo_tracking_localization":
            "test_family_i_the_in_vivo_tracking_lane",
        "active_vs_passive_transport":
            "test_family_i_the_active_vs_passive_transport_lane",
        "swarm_coordination_meldoid_mesh":
            "test_family_i_the_swarm_coordination_lane",
        "safety_assessment_census_law":
            "test_family_i_the_safety_census_lane",
        "recall_hygiene": "test_family_i_the_recall_hygiene_lane",
    }[group]


def test_family_i_conversions_md_agrees_with_the_code():
    """The claim map (``CONVERSIONS.md``) agrees with the module's
    own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_i_nanobot as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family I table has malformed rows (id, "
        f"cell count): {malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} family I rows but "
        f"build_rows() carries {len(rows)}")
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
        assert name == _proving_test_for(row["group"]), (
            f"{test_id}: the Proving-test column names {proving!r}, expected "
            f"{_proving_test_for(row['group'])!r}")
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
def _family_i_section(text: str) -> str:
    """The Family I section of CONVERSIONS.md (the register table's scope)."""
    start = text.index("# FAMILY I")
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
    """Parse the Family I section's 'VERIFIED subclauses' table.

    Returns ``{standard: set(tokens)}``.  The standard is the row's bold label;
    it resolves to the unique ``CITED_CLAUSES`` key that equals it or starts
    with it (the table bolds the short designation, the register carries the
    full designation).
    """
    from battery.corporate.families import family_i_nanobot as fam

    out = {}
    for line in _family_i_section(str(text)).splitlines():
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


def test_family_i_the_register_table_matches_the_module():
    """CONVERSIONS.md's 'VERIFIED subclauses' table is a generated copy of the
    module's ``CITED_CLAUSES`` register — this guard parses it (expanding the
    ``§A–§B`` ranges) and compares it to the code, so the human copy cannot
    drift.

    RED PROOF: a mutated table entry (a replaced subclause) is DETECTED — the
    parsed table no longer equals the register.
    """
    from battery.corporate.families import family_i_nanobot as fam

    path = Path(__file__).resolve().parents[1] / "CONVERSIONS.md"
    text = path.read_text(encoding="utf-8")
    expected = {k: set(v) for k, v in fam.CITED_CLAUSES.items()}
    parsed = _register_table(text)
    assert parsed == expected, (
        "CONVERSIONS.md's register table != the module's "
        f"CITED_CLAUSES: table-only={sorted(set(parsed) - set(expected))}, "
        f"code-only={sorted(set(expected) - set(parsed))}, "
        f"token-diffs={_token_diffs(parsed, expected)}")
    # the named-section tokens of the literature designation resolve
    assert {"Results", "Discussion", "Methods"} <= parsed[
        "Pellico et al., Nature Nanotechnology 19:668-676 (2024)"]
    # RED: a mutated table entry is detected (never passes silent)
    mutated = _register_table(_family_i_section(text).replace("§6.1",
                                                              "§9.9.9"))
    assert mutated != expected, "a mutated register table entry was NOT detected"
