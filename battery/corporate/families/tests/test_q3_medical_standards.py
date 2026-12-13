# -*- coding: utf-8 -*-
"""Q3 — the medical standards corporate battery: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 +
§7 quota 3):

  * the battery carries EXACTLY 50 tests in five sub-groups (10 each);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), a positive count /
    level bound, or a refusal code (``R2_*``) — a conventional zero-assertion
    is a fail.

EVERY assertion runs against the build's OWN computed parts (the phibed field
faces, the eight corporate modules, the device readouts, the UI bridge, the
receipt chain, the management review, the MASTER carrier).  The conversion is
[PREDICTED]; the external clauses are the CLAIM MAP, [DECLARED] — never sold
as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The sub-group sizes (the plan's §7 quota 3).
GROUP_SIZES = {
    "iec_60601_2xx_particulars": 10,
    "iso_qms_risk_clauses": 10,
    "software_usability_cyber_clauses": 10,
    "fda_eu_regulatory_clauses": 10,
    "standards_xref_discipline": 10,
}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("Q3_IEC_", "Q3_QMS_", "Q3_SWR_", "Q3_REG_", "Q3_XREF_")

#: The fragment this battery's claim map lives in (the spine owns
#: CONVERSIONS.md; Q3 writes its own fragment).
FRAGMENT = Path(__file__).resolve().parents[1] / "_q3_conversions.md"


# -- the RED convention ------------------------------------------------------
def test_q3_carries_fifty_converted_tests():
    """The module exists and carries the 50 converted tests."""
    from battery.corporate.families import q3_medical_standards as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 50
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_q3_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / positive /
    refusal)."""
    from battery.corporate.families import q3_medical_standards as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in fam.CONVERSION_KINDS, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_q3_the_constants_are_exact():
    """The battery's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import q3_medical_standards as fam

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
def test_q3_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import q3_medical_standards as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    failing = fam._row("Q3_X", "iec_60601_2xx_particulars", "a failing row",
                       clause, "a conversion", "an artifact", {},
                       fam.A("Q3_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("Q3_Y", "iec_60601_2xx_particulars", "a passing row",
                       clause, "a conversion", "an artifact", {},
                       fam.A("Q3_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_q3_no_conventional_zero_assertion():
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
    from battery.corporate.families import q3_medical_standards as fam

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


def test_q3_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import q3_medical_standards as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 50, "[PREDICTED]": 50,
                      "[VERIFIED]": 50}, counts


def test_q3_all_fifty_rows_pass_against_the_real_artifacts():
    """The battery runs green against the build's own artifacts."""
    from battery.corporate.families import q3_medical_standards as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 50
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the sub-groups ----------------------------------------------------------
def test_q3_iec_60601_2xx_particulars_drive_the_real_field_faces():
    """The particular-standards sub-group drives the rung lane, the C(t)
    model, the exposure caps, the governor, and the device readouts."""
    from battery.corporate.families import q3_medical_standards as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "iec_60601_2xx_particulars"]
    assert len(rows) == GROUP_SIZES["iec_60601_2xx_particulars"]
    p = fam._field_probe()
    assert p["ct"]["c_min"] > C_CRIT
    assert p["caps"]["default"] == 190.0
    assert p["caps"]["supervised"] == 250.0
    assert p["governor"]["zero_beat"]["code"] == fam.R2_SAFETY_ZERO_FLOOR_REFUSED
    assert p["readout_summary"]["ekg"]["min_coherence"] > C_CRIT
    assert p["readout_summary"]["electrosurgical"]["min_coherence"] > C_CRIT


def test_q3_iso_qms_risk_clauses_drive_the_real_qms_faces():
    """The QMS/risk sub-group drives the governor, the overseer, the BOM
    ledger, the comparator, the receipt chain, the capture boundary, and the
    management review."""
    from battery.corporate.families import q3_medical_standards as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "iso_qms_risk_clauses"]
    assert len(rows) == GROUP_SIZES["iso_qms_risk_clauses"]
    p = fam._field_probe()
    c = fam._corporate_probe()
    s = fam._summary_probe()
    assert p["governor"]["hold_alarm"]["code"] == fam.R2_SAFETY_HOLD_FAIL
    assert p["monitor"]["absent"]["alarms"][0]["code"] == fam.R2_WATCH_ABSENT_REFUSED
    assert p["contract"]["refusal_code"] == fam.R2_CAPTURE_CONTRACT_REFUSED
    assert p["chain"]["ok"] is True and p["chain"]["genesis_ok"] is True
    assert p["verify"]["verified"]["verdict"] == "VERIFIED"
    assert c["bom"]["all_pass"] is True
    assert s["pass"] is True and s["summary_consistent"] is True


def test_q3_software_usability_cyber_clauses_drive_the_real_faces():
    """The software/usability/cyber sub-group drives the verdict ladder, the
    registry, the stage keys, the session map, the roster, the manual, and the
    UI bridge."""
    from battery.corporate.families import q3_medical_standards as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "software_usability_cyber_clauses"]
    assert len(rows) == GROUP_SIZES["software_usability_cyber_clauses"]
    p = fam._field_probe()
    u = fam._ui_probe()
    assert p["registry"]["digit_bad"]["code"] == fam.R2_NANOBOT_DIGIT_RANGE_REFUSED
    assert p["map"]["stale"]["code"] == fam.R2_MAP_STALE_REFUSED
    assert p["census"]["code"] == fam.R2_NANOID_CENSUS_UNBALANCED_REFUSED
    assert u["stages"]["n_stages"] == 7
    assert u["manual"]["n_sources"] >= 1
    assert u["n_refusals"] >= 5
    assert u["allowed_matches_commands"] is True


def test_q3_fda_eu_regulatory_clauses_drive_the_real_regulatory_faces():
    """The FDA/EU sub-group drives the fork/change records (A10–A15, A17), the
    BOM ledger, and the MASTER binding."""
    from battery.corporate.families import q3_medical_standards as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "fda_eu_regulatory_clauses"]
    assert len(rows) == GROUP_SIZES["fda_eu_regulatory_clauses"]
    c = fam._corporate_probe()
    m = fam._master_probe()
    for name, run in c["fork"]["runs"].items():
        assert run["pass"] is True, name
    assert c["fork"]["runs"]["a13"]["outputs"]["gateway"] == 8165
    assert c["fork"]["fork"]["apparatus_classification_claimed"] is False
    assert m["binds_master"] is True


def test_q3_standards_xref_discipline_maps_clauses_to_artifacts():
    """The cross-reference sub-group drives the replacing artifacts: the
    leakage netlist, the CSI injection, the Law-206 recovery, the alarm
    grammar, the prescription floors, the chain, the plan≡done ruler, the
    lay-use gates, the dose cap, and the carrier hold."""
    from battery.corporate.families import q3_medical_standards as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "standards_xref_discipline"]
    assert len(rows) == GROUP_SIZES["standards_xref_discipline"]
    p = fam._field_probe()
    c = fam._corporate_probe()
    assert c["leakage"]["i_leak_ua"] <= c["leakage"]["bound_ua"]
    assert c["leakage"]["margin_x"] >= 10.0
    assert c["allowlist"]["power_density"] == pytest.approx(
        c["allowlist"]["expected_power_density"])
    assert p["comb"]["comb_invariant_hz"] == pytest.approx(
        fam._ladder_hz(9))
    assert p["plan"]["n_done"] == p["plan"]["n_steps"]


# -- the convention's hard checks --------------------------------------------
def _q3_row(clause, reading=None, assertion=None, kind="floor",
            anchor="phi_inv", group="iec_60601_2xx_particulars", row_id="Q3_BAD"):
    from battery.corporate.families import q3_medical_standards as fam

    return fam._row(row_id, group, "a test row", clause, "a conversion",
                    "an artifact", reading or {"ground": PHI_INV},
                    assertion or fam.A(row_id, "φ⁻¹", PHI_INV, True,
                                       "the detail"),
                    kind, anchor)


def test_q3_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator."""
    from battery.corporate.families import q3_medical_standards as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    bad = _q3_row(clause, kind="floor", anchor="")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = _q3_row(clause, kind="floor", anchor="phi_inv", row_id="Q3_GOOD")
    fam._validate_rows([good])   # no raise


def test_q3_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is
    REFUSED; a boolean expected is a grammar bit."""
    from battery.corporate.families import q3_medical_standards as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    zero = _q3_row(clause, assertion=fam.A("Q3_ZERO", 0, 0, True,
                                           "a zero-assertion"))
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    flag = _q3_row(clause, assertion=fam.A("Q3_FLAG", False, False, True,
                                           "the detail"))
    fam._validate_rows([flag])   # no raise


def test_q3_validate_rows_refuses_a_zero_reading():
    """THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    the assertion's actual) is REFUSED; a discrete-count / deviation zero is
    allowed."""
    from battery.corporate.families import q3_medical_standards as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    reading_zero = _q3_row(
        clause, reading={"floored_reading": 0.0, "c_eff": 0.0},
        assertion=fam.A("Q3_READZERO", "φ⁻¹", {"floored_reading": 0.0},
                         True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = _q3_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q3_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True,
                         "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = _q3_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q3_PROSEZERO", "the coherence is zero",
                         {"floored_reading": PHI_INV}, True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero and an exact-agreement
    # DEVIATION zero are not field readings — no raise.
    count = _q3_row(
        clause, reading={"n_meshes": 0, "rung": 0, "residual": 0.0,
                         "heal_delta": 0.0},
        assertion=fam.A("Q3_COUNT", "the mesh COUNT is 0 (a discrete count)",
                         {"n_meshes": 0, "residual": 0.0}, True,
                         "the detail"))
    fam._validate_rows([count])   # no raise


def test_q3_validate_rows_refuses_an_unregistered_cite():
    """The cite register guard: a fabricated standard / subclause / a
    definitions clause is REFUSED."""
    from battery.corporate.families import q3_medical_standards as fam

    # an unregistered standard
    unreg_std = _q3_row(fam._clause("ASTM F2150-99:2099",
                                    "§1.1 The fabricated standard",
                                    "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    # an unregistered subclause of a registered standard
    unreg = _q3_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                                "§9.9 The fabricated subclause",
                                "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    # a definitions clause (clause 3)
    defs = _q3_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                               "§3.2 The fabricated definitions clause",
                               "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    # a lawful row is accepted
    good = _q3_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                               "§8.7 leakage current (normal condition)",
                               "the criterion", "the source"),
                   row_id="Q3_CITE_GOOD")
    fam._validate_rows([good])   # no raise


def test_q3_the_result_json_is_written_by_the_runner(tmp_path, monkeypatch):
    """The result JSON is written to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/q3_medical_standards.json``: that file is the MASTER-args
    acceptance evidence.  The test points every ``_common`` instance's
    ``RESULTS_DIR`` at ``tmp_path``, writes the result, asserts the committed
    artifact's bytes are UNCHANGED, that its bound carrier names the MASTER
    (read from ``gen/PHI_ONE_MANIFEST.json``, never a literal), and that its
    content equals the CURRENT run's.
    """
    import json
    import sys

    from _common import write_result
    from battery.corporate.families import q3_medical_standards as fam

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "q3_medical_standards.json")
    before = committed.read_bytes() if committed.exists() else None
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = fam.run()
    write_result(result["id"], result)
    assert result["pass"] is True
    written = tmp_path / "q3_medical_standards.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "q3_medical_standards"
    assert on_disk["outputs"]["n_tests"] == 50
    assert on_disk["outputs"]["n_pass"] == 50
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence.  Compare against the MASTER manifest's declared
    # PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed q3_medical_standards.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        "the committed q3_medical_standards.json is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed q3_medical_standards.json's row ids do not match "
        "build_rows() — the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed q3_medical_standards.json's row verdicts do not match "
        "the current run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed q3_medical_standards.json's row readings do not match "
        "the current run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed q3_medical_standards.json is bound to {bound[:16]}…, "
        f"not the MASTER carrier {master_sha[:16]}… — the probes bind "
        f"DEFAULT_WAV (wave/PHI_ONE_MASTER.wav); regenerate the artifact")


def test_q3_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a 'Terms and definitions' clause.
    """
    from battery.corporate.families import q3_medical_standards as fam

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
def _claim_map_rows(prefixes) -> list:
    """Parse the battery's claim-map rows out of ``_q3_conversions.md``.

    The table's header is ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads the file, splits each table
    line on the unescaped ``|``, maps the columns BY HEADER NAME (never by
    position), drops the separator, and selects the rows whose Test id carries
    one of the battery's prefixes.  An escaped ``\\|`` inside a cell is
    preserved.
    """
    path = Path(__file__).resolve().parents[1] / "_q3_conversions.md"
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


def test_q3_conversions_md_agrees_with_the_code():
    """The claim map (_q3_conversions.md) agrees with the module's own rows.

    Every row of the battery's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import q3_medical_standards as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"_q3_conversions.md's Q3 table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"_q3_conversions.md carries {len(table)} Q3 rows but build_rows() "
        f"carries {len(rows)}")
    table_ids = [cells[0] for cells in table]
    assert set(table_ids) == set(by_id), (
        f"_q3_conversions.md / build_rows() id mismatch: "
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


def _q3_section(text: str) -> str:
    """The Q3 fragment's register section (the register table's scope)."""
    start = text.index("## THE VERIFIED CITE REGISTER")
    nxt = text.find("\n## ", start + 1)
    return text[start:] if nxt == -1 else text[start:nxt]


def test_q3_the_register_table_matches_the_module():
    """The fragment's VERIFIED cite-register table is the module's own
    register — a drift between the two is a lie in the claim map.

    RED PROOF: mutating a registered subclause in the fragment makes the
    parsed register DISAGREE with the module's ``CITED_CLAUSES``.
    """
    from battery.corporate.families import q3_medical_standards as fam

    text = FRAGMENT.read_text(encoding="utf-8")
    parsed = _register_table(_q3_section(text))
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
        _q3_section(text).replace("§8.7", "§8.9"))
    assert mutated != parsed, "the register-table guard failed to detect a drift"
