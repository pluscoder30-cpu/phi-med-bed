# -*- coding: utf-8 -*-
"""Q4 — the FDA approval batteries: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 +
§7 quota 4):

  * the battery carries EXACTLY 8 converted tests over the estate's REAL
    regulatory faces (the fork/change records, the design controls, the QMS
    clause map, the receipt chain, the software validation, the FD&C Act
    §524B cyber clauses, and the FDA premarket disciplines as DECLARATIONS);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), a positive count /
    level bound, or a refusal code (``R2_*``) — a conventional zero-assertion
    is a fail.

EVERY assertion runs against the build's OWN computed parts (the phibed field
faces, the corporate modules, the compliance batteries, the receipt chain, the
device batteries, the MASTER carrier).  The conversion is [PREDICTED]; the
external clauses are the CLAIM MAP, [DECLARED] — never sold as validated.
The estate claims NO clearance: the premarket disciplines are DECLARATIONS.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The sub-group sizes (the plan's §7 quota 4: 8 FDA approval tests).
GROUP_SIZES = {
    "fork_change_records": 1,
    "design_controls": 1,
    "qms_clause_map": 1,
    "receipt_chain_records": 1,
    "software_validation": 1,
    "cyber_524b": 1,
    "premarket_disciplines": 2,
}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("Q4_FORK_", "Q4_DESIGN_", "Q4_QMS_", "Q4_RECCHAIN_",
                "Q4_SWR_", "Q4_CYBER_", "Q4_PREMK_")

#: The fragment this battery's claim map lives in (the spine owns
#: CONVERSIONS.md; Q4 writes its own fragment).
FRAGMENT = Path(__file__).resolve().parents[1] / "_q4_conversions.md"


# -- the RED convention ------------------------------------------------------
def test_q4_carries_eight_converted_tests():
    """The module exists and carries the 8 converted tests."""
    from battery.corporate.families import q4_fda as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 8
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_q4_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / positive /
    refusal)."""
    from battery.corporate.families import q4_fda as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in fam.CONVERSION_KINDS, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_q4_the_constants_are_exact():
    """The battery's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import q4_fda as fam

    assert fam.PHI == PHI == 1.618033988749895
    assert fam.PHI_INV == PHI_INV == 0.6180339887498949
    assert fam.C_CRIT == C_CRIT == 0.563263
    assert fam.C_TARGET == C_TARGET == 0.95
    assert fam.GAMMA == GAMMA == 0.0118
    assert fam.VOID_GUARD == VOID_GUARD == pytest.approx(PHI_INV ** 3)
    assert fam.F_BASE == F_BASE == 528.0
    for n in range(10):
        assert fam._ladder_hz(n) == pytest.approx(F_BASE * PHI ** n)
    # the φ⁻¹ floor conversion never returns a zero
    assert fam.phi_floor(0.0) == PHI_INV
    assert fam.phi_floor(-5.0) == PHI_INV
    assert fam.phi_floor(0.9) == pytest.approx(0.9)


# -- the verdict is COMPUTED from the actual result --------------------------
def test_q4_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import q4_fda as fam

    clause = fam._clause(fam._STD_807, "§807.87 Information required in a "
                        "premarket notification submission", "the criterion",
                        "the source")
    failing = fam._row("Q4_X", "fork_change_records", "a failing row",
                        clause, "a conversion", "an artifact", {},
                        fam.A("Q4_X", "PASS", "FAIL", False, "the detail"),
                        "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("Q4_Y", "fork_change_records", "a passing row",
                        clause, "a conversion", "an artifact", {},
                        fam.A("Q4_Y", "PASS", "PASS", True, "the detail"),
                        "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_q4_no_conventional_zero_assertion():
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
    from battery.corporate.families import q4_fda as fam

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


def test_q4_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import q4_fda as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 8, "[PREDICTED]": 8,
                      "[VERIFIED]": 8}, counts


def test_q4_all_eight_rows_pass_against_the_real_artifacts():
    """The battery runs green against the build's own artifacts."""
    from battery.corporate.families import q4_fda as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 8
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the sub-groups ----------------------------------------------------------
def test_q4_fork_change_records_drive_the_real_fork_faces():
    """The fork/change sub-group drives the A10–A15/A17 change records, the SOUP
    list, the ML-import scan, and the controlled records."""
    from battery.corporate.families import q4_fda as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "fork_change_records"]
    assert len(rows) == GROUP_SIZES["fork_change_records"]
    p = fam._fork_probe()
    assert p["n_runs"] == 7 and p["n_runs_pass"] == 7
    assert p["n_soup"] >= 1 and p["n_ml_offenders"] == 0
    assert p["apparatus_classification_claimed"] is False
    assert p["n_records"] >= 1


def test_q4_design_controls_drive_the_real_compliance_faces():
    """The design-controls sub-group drives the A1 traceability matrix, the
    A5 regulator addendum, and the refusal grammar."""
    from battery.corporate.families import q4_fda as fam

    rows = [r for r in fam.build_rows() if r["group"] == "design_controls"]
    assert len(rows) == GROUP_SIZES["design_controls"]
    p = fam._compliance_probe()
    assert p["n_traceability"] == 8 and p["n_traceability_pass"] == 8
    assert p["n_a5"] == 6 and p["n_a5_pass"] == 6
    assert p["n_modules"] > 100
    assert p["shortfall_refused"] is True and p["empty_cast_refused"] is True
    assert p["empty_cast_code"] == fam.R2_DISPATCH_EMPTY_CAST_REFUSED


def test_q4_qms_clause_map_drives_the_real_qms_faces():
    """The QMS sub-group drives the controlled records + the 21 device
    batteries' QMS record."""
    from battery.corporate.families import q4_fda as fam

    rows = [r for r in fam.build_rows() if r["group"] == "qms_clause_map"]
    assert len(rows) == GROUP_SIZES["qms_clause_map"]
    p = fam._qms_probe()
    assert p["n_records"] >= 1 and p["records_present"] is True
    assert p["n_devices"] == 21 and p["n_pass_devices"] == 21


def test_q4_receipt_chain_drives_the_real_chain_face():
    """The receipt-chain sub-group drives the WAV-hash-bound, genesis-anchored
    chain (the design-history + device-master record)."""
    from battery.corporate.families import q4_fda as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "receipt_chain_records"]
    assert len(rows) == GROUP_SIZES["receipt_chain_records"]
    p = fam._chain_probe()
    assert p["ok"] is True and p["genesis_ok"] is True
    assert p["n_errors"] == 0 and p["n_receipts"] >= 1


def test_q4_software_validation_drives_the_real_62304_faces():
    """The software-validation sub-group drives the 62304 unit-test artifact,
    the validation records, the SOUP list, and the 7-stage integration."""
    from battery.corporate.families import q4_fda as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "software_validation"]
    assert len(rows) == GROUP_SIZES["software_validation"]
    p = fam._swr_probe()
    assert p["n_validation_records"] >= 1 and p["n_soup"] >= 1
    assert p["n_stages"] == 7
    assert p["unit_test_artifact"] is True


def test_q4_cyber_524b_drives_the_real_cyber_faces():
    """The §524B sub-group drives the SBOM manifest, the eigenstate-packet
    signing, the gateway 8165 sole plane, and the capture-contract refusal."""
    from battery.corporate.families import q4_fda as fam

    rows = [r for r in fam.build_rows() if r["group"] == "cyber_524b"]
    assert len(rows) == GROUP_SIZES["cyber_524b"]
    p = fam._cyber_probe()
    assert p["n_modules"] > 100 and p["signer_alg"] == "SHA256-CHAIN"
    assert p["gateway"] == 8165
    assert p["refusal_raised"] is True
    assert p["refusal_code"] == fam.R2_CAPTURE_CONTRACT_REFUSED


def test_q4_premarket_disciplines_are_declarations_no_clearance():
    """The premarket sub-group drives the estate's DECLARED predicate row and
    the no-clearance fork; the estate claims NO clearance."""
    from battery.corporate.families import q4_fda as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "premarket_disciplines"]
    assert len(rows) == GROUP_SIZES["premarket_disciplines"] == 2
    p = fam._premkt_probe()
    assert p["apparatus_classification_claimed"] is False
    assert p["premarket_row_verdict_code"] == "[DECLARED]"
    assert p["claims_no_clearance"] is True
    assert p["coherence_floor"] == PHI_INV
    assert p["deep_floor"] == VOID_GUARD


# -- the convention's hard checks --------------------------------------------
def _q4_row(clause, reading=None, assertion=None, kind="floor",
            anchor="phi_inv", group="fork_change_records", row_id="Q4_BAD"):
    from battery.corporate.families import q4_fda as fam

    return fam._row(row_id, group, "a test row", clause, "a conversion",
                    "an artifact", reading or {"ground": PHI_INV},
                    assertion or fam.A(row_id, "φ⁻¹", PHI_INV, True,
                                       "the detail"),
                    kind, anchor)


def test_q4_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator."""
    from battery.corporate.families import q4_fda as fam

    clause = fam._clause(fam._STD_807, "§807.87 Information required in a "
                        "premarket notification submission", "the criterion",
                        "the source")
    bad = _q4_row(clause, kind="floor", anchor="")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = _q4_row(clause, kind="floor", anchor="phi_inv", row_id="Q4_GOOD")
    fam._validate_rows([good])   # no raise


def test_q4_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is
    REFUSED; a boolean expected is a grammar bit."""
    from battery.corporate.families import q4_fda as fam

    clause = fam._clause(fam._STD_807, "§807.87 Information required in a "
                        "premarket notification submission", "the criterion",
                        "the source")
    zero = _q4_row(clause, assertion=fam.A("Q4_ZERO", 0, 0, True,
                                           "a zero-assertion"))
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    flag = _q4_row(clause, assertion=fam.A("Q4_FLAG", False, False, True,
                                           "the detail"))
    fam._validate_rows([flag])   # no raise


def test_q4_validate_rows_refuses_a_zero_reading():
    """THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    the assertion's actual) is REFUSED; a discrete-count / deviation zero is
    allowed."""
    from battery.corporate.families import q4_fda as fam

    clause = fam._clause(fam._STD_807, "§807.87 Information required in a "
                        "premarket notification submission", "the criterion",
                        "the source")
    reading_zero = _q4_row(
        clause, reading={"floored_reading": 0.0, "c_eff": 0.0},
        assertion=fam.A("Q4_READZERO", "φ⁻¹", {"floored_reading": 0.0},
                         True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = _q4_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q4_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True,
                         "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = _q4_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q4_PROSEZERO", "the coherence is zero",
                         {"floored_reading": PHI_INV}, True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero and an exact-agreement
    # DEVIATION zero are not field readings — no raise.
    count = _q4_row(
        clause, reading={"n_errors": 0, "rung": 0, "residual": 0.0,
                         "heal_delta": 0.0},
        assertion=fam.A("Q4_COUNT", "the error COUNT is 0 (a discrete count)",
                         {"n_errors": 0, "residual": 0.0}, True,
                         "the detail"))
    fam._validate_rows([count])   # no raise


def test_q4_validate_rows_refuses_an_unregistered_cite():
    """The cite register guard: a fabricated standard / subclause / a
    definitions clause is REFUSED."""
    from battery.corporate.families import q4_fda as fam

    # an unregistered standard
    unreg_std = _q4_row(fam._clause("ASTM F2150-99:2099",
                                     "§1.1 The fabricated standard",
                                     "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    # an unregistered subclause of a registered standard
    unreg = _q4_row(fam._clause("21 CFR 820 (QMSR)",
                                 "§820.99 The fabricated subclause",
                                 "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    # a definitions clause (820.3)
    defs = _q4_row(fam._clause("21 CFR 820 (QMSR)",
                                "§820.3 The fabricated definitions clause",
                                "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    # a lawful row is accepted
    good = _q4_row(fam._clause("21 CFR 820 (QMSR)",
                                "§820.10(c) Design and development",
                                "the criterion", "the source"),
                    row_id="Q4_CITE_GOOD")
    fam._validate_rows([good])   # no raise


def test_q4_the_result_json_is_written_by_the_runner(tmp_path, monkeypatch):
    """The result JSON is written to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/q4_fda.json``: that file is the MASTER-args acceptance
    evidence.  The test points every ``_common`` instance's ``RESULTS_DIR`` at
    ``tmp_path``, writes the result, asserts the committed artifact's bytes are
    UNCHANGED, that its bound carrier names the MASTER (read from
    ``gen/PHI_ONE_MANIFEST.json``, never a literal), and that its content
    equals the CURRENT run's.
    """
    import json
    import sys

    from _common import write_result
    from battery.corporate.families import q4_fda as fam

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "q4_fda.json")
    before = committed.read_bytes() if committed.exists() else None
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = fam.run()
    write_result(result["id"], result)
    assert result["pass"] is True
    written = tmp_path / "q4_fda.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "q4_fda"
    assert on_disk["outputs"]["n_tests"] == 8
    assert on_disk["outputs"]["n_pass"] == 8
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence.  Compare against the MASTER manifest's declared
    # PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed q4_fda.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        "the committed q4_fda.json is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed q4_fda.json's row ids do not match build_rows() "
        "— the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed q4_fda.json's row verdicts do not match the current "
        "run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed q4_fda.json's row readings do not match the current "
        "run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed q4_fda.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes bind DEFAULT_WAV "
        f"(wave/PHI_ONE_MASTER.wav); regenerate the artifact")


def test_q4_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a 'Terms and definitions' clause.
    """
    from battery.corporate.families import q4_fda as fam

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


# -- the claim-map drift guard ------------------------------------------------
def _claim_map_rows(prefixes, text: str | None = None) -> list:
    """Parse the battery's claim-map rows out of ``_q4_conversions.md``.

    The table's header is ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads ``text`` (the fragment's own
    bytes by default), splits each table line on the unescaped ``|``, maps the
    columns BY HEADER NAME (never by position), drops the separator, and
    selects the rows whose Test id carries one of the battery's prefixes.  An
    escaped ``\\|`` inside a cell is preserved.
    """
    path = Path(__file__).resolve().parents[1] / "_q4_conversions.md"
    if text is None:
        text = path.read_text(encoding="utf-8")
    if isinstance(prefixes, str):
        prefixes = (prefixes,)
    rows = []
    for line in text.splitlines():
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


def _claim_map_mismatches(table: list, by_id: dict) -> list:
    """The drift between a parsed claim-map table and the module's rows.

    EVERY column is covered — the External clause (the designation + the
    clause), the φ conversion, the Replacing artifact, and the Proving test.
    Each mismatch is ``(row_id, column, table_value, code_value)``; an empty
    list is agreement.
    """
    out = []
    for test_id, clause_cell, conversion_cell, artifact_cell, proving in table:
        row = by_id.get(test_id)
        if row is None:
            out.append((test_id, "row", "absent from build_rows()", "—"))
            continue
        expected_clause = (row["clause"]["standard"] + " "
                           + row["clause"]["clause"])
        if clause_cell != expected_clause:
            out.append((test_id, "External clause", clause_cell,
                        expected_clause))
        if conversion_cell != row["phi_conversion"]:
            out.append((test_id, "φ conversion", conversion_cell,
                        row["phi_conversion"]))
        if artifact_cell != row["artifact"]:
            out.append((test_id, "Replacing artifact", artifact_cell,
                        row["artifact"]))
        name = proving.strip("`").strip()
        if not (name.startswith("test_") and callable(globals().get(name))):
            out.append((test_id, "Proving test", proving,
                        "not a test function in this file"))
    return out


def test_q4_conversions_md_agrees_with_the_code():
    """The claim map (_q4_conversions.md) agrees with the module's own rows.

    Every row of the battery's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, the same Replacing artifact, and a Proving-test column naming
    a real test function in this file.  A mismatch FAILS with the row id named.

    RED PROOF: mutating a Replacing-artifact cell in the fragment makes the
    guard report a drift — the artifact column is covered, never skipped (the
    hole that let the ``_risk_register`` overclaim survive).
    """
    from battery.corporate.families import q4_fda as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    text = FRAGMENT.read_text(encoding="utf-8")
    table = _claim_map_rows(ROW_PREFIXES, text)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"_q4_conversions.md's Q4 table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"_q4_conversions.md carries {len(table)} Q4 rows but build_rows() "
        f"carries {len(rows)}")
    table_ids = [cells[0] for cells in table]
    assert set(table_ids) == set(by_id), (
        f"_q4_conversions.md / build_rows() id mismatch: "
        f"table-only={sorted(set(table_ids) - set(by_id))}, "
        f"code-only={sorted(set(by_id) - set(table_ids))}")
    mismatches = _claim_map_mismatches(table, by_id)
    assert not mismatches, (
        f"_q4_conversions.md disagrees with build_rows(): {mismatches}")
    # RED PROOF: a mutated Replacing-artifact cell is detected.
    artifact = by_id["Q4_FORK_01"]["artifact"]
    mutated = text.replace(artifact, artifact + " + a fabricated artifact", 1)
    assert mutated != text, "the artifact-cell mutation did not land"
    drifted = _claim_map_mismatches(_claim_map_rows(ROW_PREFIXES, mutated),
                                    by_id)
    assert drifted, "the artifact-column guard failed to detect a drift"
    assert any(m[0] == "Q4_FORK_01" and m[1] == "Replacing artifact"
               for m in drifted), drifted
    # THE CITE REGISTER: the drift guard also asserts every row's cited
    # §subclause is a VERIFIED (standard, subclause) pair.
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
def _register_table(text: str) -> dict:
    """Parse the fragment's 'VERIFIED cite register' table.

    The table's rows are ``| Standard | Verified subclauses |``; a cell lists
    the subclauses as ``§A · §B · §A1–§A2``.  Returns ``{standard: set}``.
    """
    out: dict = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        body = stripped[1:] if stripped.startswith("|") else stripped
        if body.endswith("|") and not body.endswith("\\|"):
            body = body[:-1]
        cells = [cell.strip().replace("\\|", "|")
                 for cell in re.split(r"(?<!\\)\|", body)]
        if len(cells) != 2 or cells[0] in ("Standard", "") or \
                set(cells[0]) <= set("-:"):
            continue
        out[cells[0]] = _expand_register_cell(cells[1])
    return out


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
        one = re.match(r"^§([A-Za-z0-9]+(?:\.[0-9]+)*|[A-Za-z][A-Za-z0-9]*)$",
                       part)
        assert one, f"unparsable register token {part!r}"
        out.add(one.group(1))
    return out


def _q4_section(text: str) -> str:
    """The Q4 fragment's register section (the register table's scope)."""
    start = text.index("## THE VERIFIED CITE REGISTER")
    nxt = text.find("\n## ", start + 1)
    return text[start:] if nxt == -1 else text[start:nxt]


def test_q4_the_register_table_matches_the_module():
    """The fragment's VERIFIED cite-register table is the module's own
    register — a drift between the two is a lie in the claim map.

    RED PROOF: mutating a registered subclause in the fragment makes the
    parsed register DISAGREE with the module's ``CITED_CLAUSES``.
    """
    from battery.corporate.families import q4_fda as fam

    text = FRAGMENT.read_text(encoding="utf-8")
    parsed = _register_table(_q4_section(text))
    assert parsed == {k: set(v) for k, v in fam.CITED_CLAUSES.items()}, (
        "the fragment's register table does not match the module's "
        "CITED_CLAUSES")
    # every row's cited subclause is in the parsed register
    for row in fam.build_rows():
        assert row["clause"]["standard"] in parsed, row["id"]
        for token in fam._cited_subclauses(row["clause"]["clause"]):
            assert token in parsed[row["clause"]["standard"]], (
                row["id"], token)
    # RED PROOF: a mutated register cell is detected
    mutated = _register_table(
        _q4_section(text).replace("§820.10", "§820.99"))
    assert mutated != parsed, "the register-table guard failed to detect a drift"
