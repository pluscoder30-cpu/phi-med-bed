# -*- coding: utf-8 -*-
"""Family D — Risk Management & QMS: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 45 tests in five groups (hazard_identification
    10 / risk_estimation 10 / risk_control_options 8 /
    residual_risk_evaluation 9 / qms_records 8);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.

EVERY assertion runs against the build's OWN faces (the governor's stop path
+ HOLD-FAIL + ZERO-FLOOR, the roster's census, the ears' contract, the
watchdog's live budget, the chain's quarantine, the session's cosmic-tier
refusal, the bridge's COMMANDS-derived allowlist, the voice's unknown-kind +
model-absent refusals, the receipt chain, the git change record, the dated
documents and the battery's OVERALL).  The conversion is [PREDICTED]; the
external clauses are the CLAIM MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family D).
GROUP_SIZES = {"hazard_identification": 10, "risk_estimation": 10,
               "risk_control_options": 8, "residual_risk_evaluation": 9,
               "qms_records": 8}

#: The family's row-id prefixes (the drift guard's claim-map selector).
ROW_PREFIXES = ("HAZ_", "RKE_", "RCO_", "RRE_", "QMS_")


# -- the RED convention ------------------------------------------------------
def test_family_d_carries_forty_five_converted_tests():
    """The family module exists and carries the 45 converted tests."""
    from battery.corporate.families import family_d_risk as fam

    # the test's own GROUP_SIZES literal is a DRIFT GUARD: it must equal the
    # module's, or the family's group structure changed under the doc.
    assert GROUP_SIZES == fam.GROUP_SIZES, (GROUP_SIZES, fam.GROUP_SIZES)
    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 45
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_d_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_d_risk as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_d_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_d_risk as fam

    assert fam.PHI == PHI == 1.618033988749895
    assert fam.PHI_INV == PHI_INV == 0.6180339887498949
    assert fam.C_CRIT == C_CRIT == 0.563263
    assert fam.C_TARGET == C_TARGET == 0.95
    assert fam.GAMMA == GAMMA == 0.0118
    assert fam.VOID_GUARD == VOID_GUARD == pytest.approx(PHI_INV ** 3)
    # the deep floor is never crossed by a real lane reading
    assert fam.PHI_INV ** 3 == pytest.approx(0.23606797749979)
    # the φ⁻¹ floor conversion never returns a zero
    assert fam.phi_floor(0.0) == PHI_INV
    assert fam.phi_floor(-5.0) == PHI_INV
    assert fam.phi_floor(0.9) == pytest.approx(0.9)
    # the γ band is the at-target law (Law 206)
    assert fam.within_gamma(C_TARGET) is True
    assert fam.within_gamma(C_TARGET - GAMMA / 2.0) is True
    assert fam.within_gamma(C_CRIT) is False
    # the severity ladder is the verdict ladder (the class is computed)
    assert [c[3] for c in fam.SEVERITY_LADDER] == ["stop", "refusal", "record"]
    assert fam.classify_action("stop") == "catastrophic"
    assert fam.classify_action("refusal") == "serious"
    assert fam.classify_action("record") == "minor"
    assert fam.risk_score("catastrophic", 1.0) == 3.0
    assert fam.risk_score("serious", 0.5) == 1.0
    # an unknown severity class is a ValueError (never a bare StopIteration)
    with pytest.raises(ValueError):
        fam.risk_score("bogus", 1.0)


# -- the verdict is COMPUTED from the actual result --------------------------
def test_family_d_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_d_risk as fam

    clause = fam._clause("ISO 14971:2019", "§5.4", "the criterion",
                         "the source")
    failing = fam._row("D_X", "hazard_identification", "a failing row",
                       clause, "a conversion", "an artifact", {},
                       fam.A("D_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("D_Y", "hazard_identification", "a passing row",
                       clause, "a conversion", "an artifact", {},
                       fam.A("D_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_family_d_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading.

    The check is the validator's OWN rule (a boolean ``expected`` is a grammar
    bit, not a numeric zero-assertion), and the family's validator is run over
    every row so the two can never drift apart.
    """
    from battery.corporate.families import family_d_risk as fam

    for row in fam.build_rows():
        a = row["assertion"]
        exp = a["expected"]
        assert not (isinstance(exp, (int, float)) and not isinstance(exp, bool)
                    and exp == 0), row
        assert a["actual"] is not None, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row
        assert row["reading"], row
    fam._validate_rows(fam.build_rows())   # the same rule, no raise


def test_family_d_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_d_risk as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 45, "[PREDICTED]": 45,
                      "[VERIFIED]": 45}, counts


def test_family_d_all_forty_five_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own faces."""
    from battery.corporate.families import family_d_risk as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 45
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    # every row's verdict is computed from its assertion
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_d_ten_hazards_are_identified_and_sealed():
    """Each hazard the estate can raise is IDENTIFIED by its real face and its
    record is SEALED into the append-only receipt chain."""
    from battery.corporate.families import family_d_risk as fam

    rows = [r for r in fam.build_rows() if r["group"] == "hazard_identification"]
    assert len(rows) == GROUP_SIZES["hazard_identification"]
    probe = fam._risk_probe()
    assert set(probe["hazards"]) == {h[0] for h in fam.HAZARDS}
    for row in rows:
        assert row["reading"]["detected"] is True, row
        assert row["reading"]["receipt_hash"], row
        assert row["reading"]["floor"] == PHI_INV, row
    by_id = {r["id"]: r for r in rows}
    # the hold-fail drives the governor's stop (the catastrophic hazard)
    hold = by_id["HAZ_01"]["reading"]
    assert hold["record"]["code"] == "R2_SAFETY_HOLD_FAIL"
    assert hold["action"] == "stop"
    assert hold["record"]["snapshot_restored"] is True
    # the zero-floor refuses as data
    assert by_id["HAZ_02"]["reading"]["record"]["code"] == \
        "R2_SAFETY_ZERO_FLOOR_REFUSED"
    # the census, the contract, the stale map, the chain, the cosmic tier,
    # the unknown command, the unknown kind and the voice failure
    assert by_id["HAZ_03"]["reading"]["record"]["code"] == \
        "R2_NANOID_CENSUS_UNBALANCED_REFUSED"
    assert by_id["HAZ_04"]["reading"]["record"]["code"] == \
        "R2_CAPTURE_CONTRACT_REFUSED"
    assert by_id["HAZ_05"]["reading"]["record"]["code"] == \
        "R2_MAP_STALE_REFUSED"
    assert by_id["HAZ_06"]["reading"]["record"]["code"] == \
        "R2_CHAIN_QUARANTINE_REFUSED"
    assert by_id["HAZ_07"]["reading"]["record"]["code"] == \
        "R2_COSMIC_TIER_REFUSED"
    assert by_id["HAZ_08"]["reading"]["record"]["code"] == \
        "R2_UNKNOWN_COMMAND_REFUSED"
    assert by_id["HAZ_09"]["reading"]["record"]["code"] == \
        "R2_VOICE_KIND_UNKNOWN_REFUSED"
    assert by_id["HAZ_10"]["reading"]["record"]["code"] == \
        "R2_VOICE_MODEL_ABSENT_REFUSED"


def test_family_d_risk_scores_are_computed_from_severity_and_occurrence():
    """The risk score is COMPUTED from the actual failure's severity class and
    its measured occurrence — never asserted."""
    from battery.corporate.families import family_d_risk as fam

    rows = [r for r in fam.build_rows() if r["group"] == "risk_estimation"]
    assert len(rows) == GROUP_SIZES["risk_estimation"]
    by_id = {r["id"]: r for r in rows}
    # the hold-fail is catastrophic (the safety stop); its occurrence is the
    # measured 2-of-3 trial rate — the score is the product
    hold = by_id["RKE_01"]["reading"]
    assert hold["severity_class"] == "catastrophic"
    assert hold["severity_weight"] == 3
    assert hold["occurrence_count"] == 2 and hold["n_trials"] == 3
    assert hold["occurrence_rate"] == pytest.approx(2.0 / 3.0)
    assert hold["risk_score"] == pytest.approx(3.0 * (2.0 / 3.0))
    # a spoken refusal is serious
    refusal = by_id["RKE_02"]["reading"]
    assert refusal["severity_class"] == "serious"
    assert refusal["severity_weight"] == 2
    assert refusal["risk_score"] == pytest.approx(
        2.0 * refusal["occurrence_rate"])
    # the score is the computed product on EVERY row
    for row in rows:
        r = row["reading"]
        assert r["risk_score"] == pytest.approx(
            r["severity_weight"] * r["occurrence_rate"]), row
        assert r["severity_class"] == fam.classify_action(r["action"]), row
        assert r["occurrence_rate"] == pytest.approx(
            r["occurrence_count"] / r["n_trials"]), row


def test_family_d_each_risk_control_is_a_real_face():
    """Each risk control is the floor that refuses / the governor stop / the
    refusal-as-data wall — probed on the face that owns it."""
    from battery.corporate.families import family_d_risk as fam

    rows = [r for r in fam.build_rows() if r["group"] == "risk_control_options"]
    assert len(rows) == GROUP_SIZES["risk_control_options"]
    by_id = {r["id"]: r for r in rows}
    # the φ⁻¹ floor refuses a non-positive floor
    assert by_id["RCO_01"]["reading"]["code"] == \
        "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["RCO_01"]["reading"]["refused"] is True
    # the C_crit hold floor refuses the below-floor channel
    assert by_id["RCO_02"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    assert by_id["RCO_02"]["reading"]["limit"] == C_CRIT
    # the γ-band reads VERIFIED at target / UNVERIFIED outside
    gamma = by_id["RCO_03"]["reading"]
    assert gamma["at_target_verdict"] == "VERIFIED"
    assert gamma["outside_verdict"] == "UNVERIFIED"
    assert by_id["RCO_03"]["conversion_kind"] == "gamma"
    # the governor's stop restores the subject
    assert by_id["RCO_04"]["reading"]["snapshot_restored"] is True
    assert by_id["RCO_04"]["phi_anchor"] == "leave_as_found"
    # the refusal wall seals phibed/refusal-v1
    assert by_id["RCO_05"]["reading"]["schema"] == "phibed/refusal-v1"
    # the census close, the watchdog and the chain quarantine refuse
    assert by_id["RCO_06"]["reading"]["code"] == \
        "R2_NANOID_CENSUS_UNBALANCED_REFUSED"
    assert by_id["RCO_07"]["reading"]["code"] == "R2_MAP_STALE_REFUSED"
    assert by_id["RCO_08"]["reading"]["verify_ok"] is False
    assert by_id["RCO_08"]["reading"]["quarantine_in_source"] is True


def test_family_d_residual_risks_are_the_measured_readings():
    """After each control, the residual is the MEASURED reading — within-γ /
    the stop restored / the refusal sealed — computed from the result."""
    from battery.corporate.families import family_d_risk as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "residual_risk_evaluation"]
    assert len(rows) == GROUP_SIZES["residual_risk_evaluation"]
    by_id = {r["id"]: r for r in rows}
    # the γ-band residual is within-γ of C_TARGET
    gamma = by_id["RRE_01"]["reading"]
    assert gamma["verdict"] == "VERIFIED"
    assert gamma["within_gamma"] is True
    assert abs(gamma["gap_to_target"]) <= GAMMA
    # the stop residual is the leave-as-found restore
    assert by_id["RRE_02"]["reading"]["snapshot_restored"] is True
    # the refusal residual is the sealed record
    assert by_id["RRE_03"]["reading"]["schema"] == "phibed/refusal-v1"
    assert by_id["RRE_03"]["reading"]["sealed"] is True
    # the floor residual is the φ-ground (never zero)
    assert by_id["RRE_04"]["reading"]["reading"] == PHI_INV
    assert by_id["RRE_04"]["reading"]["never_zero"] is True
    # the census residual is the named imbalance
    assert by_id["RRE_05"]["reading"]["imbalance"] is True
    # the stale-map residual is the withheld dispatch
    assert by_id["RRE_06"]["reading"]["withheld"] is True
    # the chain residual is the detected tamper
    assert by_id["RRE_07"]["reading"]["verify_ok"] is False
    assert by_id["RRE_07"]["reading"]["errors"]
    # the cosmic residual is the refused tier
    assert by_id["RRE_08"]["reading"]["accepted"] is False
    # the unknown-command residual is the unexecuted command
    assert by_id["RRE_09"]["reading"]["executed"] is False
    assert by_id["RRE_09"]["reading"]["known_command_refusal"] is None


def test_family_d_qms_records_are_the_estates():
    """ISO 13485 — the quality records ARE the estate's: the append-only
    receipt chain, the change record, the nonconformance handling, the
    document control, the completeness, the retention, the management review
    and the traceability."""
    from battery.corporate.families import family_d_risk as fam

    all_rows = fam.build_rows()
    rows = [r for r in all_rows if r["group"] == "qms_records"]
    assert len(rows) == GROUP_SIZES["qms_records"]
    by_id = {r["id"]: r for r in rows}
    # the receipt chain verifies and is append-only
    chain = by_id["QMS_01"]["reading"]
    assert chain["ok"] is True and chain["genesis_ok"] is True
    assert chain["append_only_prefix"] is True and chain["chain_grew"] is True
    # the change record carries the tranche-end evidence sweeps
    change = by_id["QMS_02"]["reading"]
    assert change["change_record_present"] is True
    assert change["n_sweeps"] >= 3
    # the nonconformance is a sealed refusal record
    nonconf = by_id["QMS_03"]["reading"]
    assert nonconf["schema"] == "phibed/refusal-v1"
    assert nonconf["code"] == "R2_SAFETY_HOLD_FAIL"
    assert nonconf["sealed"] is True
    # the dated documents carry their OWN revision stamps, and the two agree
    docs = by_id["QMS_04"]["reading"]
    assert docs["plan_exists"] is True and docs["manual_exists"] is True
    assert docs["plan_dated"] is True and docs["manual_dated"] is True
    assert docs["plan_stamp"] == docs["manual_stamp"]
    assert docs["stamps_agree"] is True
    # the record set is complete
    assert by_id["QMS_05"]["reading"]["every_row_verdict"] is True
    # the record persists after later seals
    retention = by_id["QMS_06"]["reading"]
    assert retention["in_chain"] is True and retention["refusal_hash"]
    # the management review is the record's SELF-CONSISTENCY: the committed
    # summary's family_d entry agrees with the family's own committed result
    # file, and the summary's OVERALL equals the AND of its per-family entries
    review = by_id["QMS_07"]["reading"]
    assert review["exists"] is True and review["result_exists"] is True
    assert review["parity_ok"] is True
    assert review["summary_consistent"] is True
    recorded = fam._risk_probe()["qms"]["management_review"]
    assert recorded["family_d"]["n_pass"] == 45
    assert recorded["family_d"]["row_verdicts"] == {
        r["id"]: r["verdict"] for r in all_rows}
    # the traceability record: every artifact + every φ anchor
    trace = by_id["QMS_08"]["reading"]
    assert trace["every_artifact"] is True and trace["every_anchor"] is True


# -- the convention's hard checks --------------------------------------------
def test_family_d_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_d_risk as fam

    clause = fam._clause("ISO 14971:2019", "§5.4", "the criterion",
                         "the source")
    bad = fam._row("D_BAD", "hazard_identification", "a zero-anchor row",
                   clause, "a conversion", "an artifact", {},
                   fam.A("D_BAD", 0, 0, True, "a conventional zero-assertion"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("D_GOOD", "hazard_identification", "a φ-anchor row",
                    clause, "a conversion", "an artifact", {},
                    fam.A("D_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_d_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_d_risk as fam

    clause = fam._clause("ISO 14971:2019", "§5.4", "the criterion",
                         "the source")
    zero = fam._row("D_ZERO", "hazard_identification", "a zero-assertion row",
                    clause, "a conversion", "an artifact", {},
                    fam.A("D_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("D_FLAG", "hazard_identification", "a boolean row",
                    clause, "a conversion", "an artifact", {},
                    fam.A("D_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise


def test_family_d_the_result_json_is_written_by_the_runner(tmp_path,
                                                            monkeypatch):
    """The runner writes ``family_d.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_d.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points ``_common.RESULTS_DIR`` at ``tmp_path`` and
    then asserts the committed artifact's bytes are UNCHANGED and that its
    bound carrier names the MASTER (read from ``gen/PHI_ONE_MANIFEST.json``,
    never a literal).
    """
    import json
    import sys

    from battery.corporate.families import family_d_risk as fam
    from battery.run_battery import run_family_d_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_d.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_d_battery()
    assert result["pass"] is True
    written = tmp_path / "family_d.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_d"
    assert on_disk["outputs"]["n_tests"] == 45
    assert on_disk["outputs"]["n_pass"] == 45
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_d.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    # Its test count and row ids must equal the module's own — a stale file
    # (an older shape, a dropped/renamed row) FAILS here, never passes silent.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        f"the committed family_d.json carries "
        f"{committed_doc['outputs']['n_tests']} tests, not fam.N_TESTS = "
        f"{fam.N_TESTS} — the artifact is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed family_d.json's row ids do not match build_rows() — "
        "the artifact is stale; regenerate it")
    # THE FRESHNESS GUARD (shape is not enough): the committed artifact's row
    # VERDICTS and severity readings must equal the CURRENT run's.  A verdict
    # regression (a row flipped PASS→FAIL, a changed occurrence/risk score)
    # FAILS here even when the row ids and count are unchanged.
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed family_d.json's row verdicts do not match the current "
        "run — the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["severity"]
            == result["outputs"]["severity"]), (
        "the committed family_d.json's severity readings do not match the "
        "current run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_d.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes construct PhibedCLI "
        f"with no --wav, so they bind DEFAULT_WAV (wave/PHI_ONE_MASTER.wav) "
        f"regardless of the runner's --wav; regenerate the artifact by running "
        f"the battery runner")


# -- the claim-map drift guard ------------------------------------------------
def _claim_map_rows(prefixes) -> list:
    """Parse the family's claim-map rows out of ``CONVERSIONS.md``.

    The table's rows are ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads the file, keeps the lines
    that begin with ``|``, splits each on the unescaped ``|``, drops the header
    and the separator, and selects the rows whose Test id carries one of the
    family's prefixes.  An escaped ``\\|`` inside a cell is preserved.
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


def test_family_d_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_d_risk as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family D table has malformed rows (id, cell "
        f"count): {malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} family D rows but build_rows() "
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
