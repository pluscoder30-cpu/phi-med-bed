# -*- coding: utf-8 -*-
"""Q2 — the medical corporate battery, expanded: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 +
§7 quota 2):

  * the battery carries EXACTLY 200 tests in ten sub-groups (20 each);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), a positive count /
    level bound, or a refusal code (``R2_*``) — a conventional
    zero-assertion is a fail.

EVERY assertion runs against the build's OWN computed parts (the 21 device
batteries run live through ``run_device_battery``, the atlas address book,
the nanobot registry, the DBW seed, the rehearsal lane, the safety governor,
the receipt chain, the MASTER carrier).  The conversion is [PREDICTED]; the
external clauses are the CLAIM MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The sub-group sizes (the plan's §7 quota 2).
GROUP_SIZES = {
    "vital_signs_lane": 20,
    "delivery_lane": 20,
    "surgical_lane": 20,
    "diagnostic_lane": 20,
    "support_lane": 20,
    "imaging_lane": 20,
    "census_roster_discipline": 20,
    "device_battery_parity": 20,
    "field_coherence_ladder": 20,
    "refusal_verdict_discipline": 20,
}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("Q2_VITA_", "Q2_DELI_", "Q2_SURG_", "Q2_DIAG_", "Q2_SUPP_",
                "Q2_IMAG_", "Q2_CENSUS_", "Q2_PAR_", "Q2_LAD_", "Q2_REF_")

#: The fragment this battery's claim map lives in (the I/J spine owns
#: CONVERSIONS.md; Q2 writes its own fragment).
FRAGMENT = Path(__file__).resolve().parents[1] / "_q2_conversions.md"


# -- the RED convention ------------------------------------------------------
def test_q2_carries_two_hundred_converted_tests():
    """The module exists and carries the 200 converted tests."""
    from battery.corporate.families import q2_medical_corporate as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 200
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_q2_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / positive /
    refusal)."""
    from battery.corporate.families import q2_medical_corporate as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in fam.CONVERSION_KINDS, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_q2_the_constants_are_exact():
    """The battery's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import q2_medical_corporate as fam

    assert fam.PHI == PHI == 1.618033988749895
    assert fam.PHI_INV == PHI_INV == 0.6180339887498949
    assert fam.C_CRIT == C_CRIT == 0.563263
    assert fam.C_TARGET == C_TARGET == 0.95
    assert fam.GAMMA == GAMMA == 0.0118
    assert fam.VOID_GUARD == VOID_GUARD == pytest.approx(PHI_INV ** 3)
    assert fam.F_BASE == F_BASE == 528.0
    for n in range(10):
        assert fam._ladder_hz(n) == pytest.approx(F_BASE * PHI ** n)
        assert fam._ladder_depth(n) == pytest.approx(PHI ** (9 - n))
    # the φ⁻¹ floor conversion never returns a zero
    assert fam.phi_floor(0.0) == PHI_INV
    assert fam.phi_floor(-5.0) == PHI_INV
    assert fam.phi_floor(0.9) == pytest.approx(0.9)
    # the γ band
    assert fam.within_gamma(C_TARGET) is True
    assert fam.within_gamma(C_TARGET - GAMMA / 2) is True
    assert fam.within_gamma(C_TARGET - 2 * GAMMA) is False


# -- the verdict is COMPUTED from the actual result --------------------------
def test_q2_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import q2_medical_corporate as fam

    clause = fam._clause(fam._STD_60601_1,
                         "§8.7 Leakage current (normal condition)",
                         "the criterion", "the source")
    failing = fam._row("Q2_X", "vital_signs_lane", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("Q2_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("Q2_Y", "vital_signs_lane", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("Q2_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_q2_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading.

    THE WIDENED GUARD: the row's ``reading`` AND its assertion's ``actual``
    numeric leaves are scanned for a ``0`` / ``0.0``; a zero is a fail unless
    its key is a discrete count / index / ledger quantity, an exact-agreement
    deviation, or a sealed refusal's refused input (the honest scope: no
    FIELD READING is zero; discrete counts are counts; a zero difference is
    exact agreement).  A prose ``expected`` that claims a zero value is a fail
    unless it names a count / a deviation.
    """
    from battery.corporate.families import q2_medical_corporate as fam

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
                        or key in fam.DEVIATION_KEYS
                        or key in fam.REFUSED_INPUT_KEYS):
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


def test_q2_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import q2_medical_corporate as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 200, "[PREDICTED]": 200,
                      "[VERIFIED]": 200}, counts


def test_q2_all_two_hundred_rows_pass_against_the_real_artifacts():
    """The battery runs green against the build's own artifacts."""
    from battery.corporate.families import q2_medical_corporate as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 200
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the sub-groups ----------------------------------------------------------
def test_q2_the_lane_rows_drive_the_real_device_battery():
    """The four multi-device lanes drive the real device batteries: each
    device's own rows + its own readout channels."""
    from battery.corporate.families import q2_medical_corporate as fam

    for group in ("vital_signs_lane", "delivery_lane", "surgical_lane",
                  "diagnostic_lane"):
        rows = [r for r in fam.build_rows() if r["group"] == group]
        assert len(rows) == GROUP_SIZES[group], group
        devices = {fam._device_probe(k)["device"]
                   for k in fam._LANE_DEVICES[group]}
        assert devices, group
        for row in rows:
            assert row["verdict"] == "PASS", row
            assert row["reading"], row
            standard = row["clause"]["standard"]
            assert standard in fam.CITED_CLAUSES, (row["id"], standard)
            probe = fam._device_probe(_lane_key(row))
            carried = {_std_num(s) for s in probe["standards"]}
            carried |= {_std_num(s)
                        for s in probe["outputs"]["device_standards"]}
            cited = _std_num(standard)
            assert any(cited == c or cited.startswith(c + "-")
                       for c in carried), row["id"]


def _std_num(designation: str) -> str:
    """The designation's number (the prefix letters / year are dropped), so
    ``ISO 80601-2-77`` and ``IEC 80601-2-77:2019`` compare equal; a part
    (``ISO 15004-1``) matches its umbrella (``ISO 15004``)."""
    return re.sub(r"[^0-9.\-]", "", str(designation).split(":")[0])


def _lane_key(row) -> str:
    """The device key a lane row drives (from its title's ``key · spec``)."""
    from battery.corporate.families import q2_medical_corporate as fam
    for key in fam._DEVICE_CLAUSES:
        if f" — {key} · " in row["title"]:
            return key
    raise AssertionError(row["id"])


def test_q2_the_support_lane_drives_patient_warmer():
    """The support lane drives the patient warmer's real face across the
    20-row device discipline pool."""
    from battery.corporate.families import q2_medical_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "support_lane"]
    assert len(rows) == GROUP_SIZES["support_lane"]
    probe = fam._device_probe("patient_warmer")
    assert probe["device"] == "Patient warmer (bed readout)"
    assert probe["rungs"] == [1]
    for row in rows:
        assert row["verdict"] == "PASS", row
        assert row["reading"], row
    specs = [r["title"].split("· ")[1].split(":")[0] for r in rows]
    assert set(specs) == set(fam._DEVICE_SPEC_NAMES)


def test_q2_the_imaging_lane_drives_xray():
    """The imaging lane drives the X-ray's real face across the 20-row
    device discipline pool."""
    from battery.corporate.families import q2_medical_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "imaging_lane"]
    assert len(rows) == GROUP_SIZES["imaging_lane"]
    probe = fam._device_probe("xray")
    assert probe["device"] == "X-ray (bed readout)"
    assert probe["rungs"] == [6, 7, 8]
    assert "xrf_lane" in probe["readout"]
    for row in rows:
        assert row["verdict"] == "PASS", row
    specs = [r["title"].split("· ")[1].split(":")[0] for r in rows]
    assert set(specs) == set(fam._DEVICE_SPEC_NAMES)


def test_q2_the_census_roster_discipline():
    """The census sub-group drives the 21-device roster, the atlas 43, and
    the receipt chain."""
    from battery.corporate.families import q2_medical_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "census_roster_discipline"]
    assert len(rows) == GROUP_SIZES["census_roster_discipline"]
    atlas = fam._atlas_probe()
    chain = fam._chain_probe()
    devices = fam._devices_probe()
    assert len(devices) == 21
    assert atlas["n_structures"] == 43 and atlas["ok"] is True
    assert chain["ok"] is True and chain["n"] > 0
    assert all(d["verdict"] for d in devices.values())
    for row in rows:
        assert row["verdict"] == "PASS", row


def test_q2_the_device_battery_parity():
    """The parity sub-group drives the 21 device batteries' own rows."""
    from battery.corporate.families import q2_medical_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "device_battery_parity"]
    assert len(rows) == GROUP_SIZES["device_battery_parity"]
    devices = fam._devices_probe()
    assert len(devices) == 21
    assert all(d["verdict"] for d in devices.values())
    assert all(d["outputs"]["n_pass_rows"] == d["outputs"]["n_rows"]
               for d in devices.values())
    for row in rows:
        assert row["verdict"] == "PASS", row


def test_q2_the_field_coherence_ladder():
    """The ladder sub-group drives the exact constants across every device."""
    from battery.corporate.families import q2_medical_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "field_coherence_ladder"]
    assert len(rows) == GROUP_SIZES["field_coherence_ladder"]
    assert fam._ladder_hz(9) == pytest.approx(40134.946166)
    devices = fam._devices_probe()
    lanes = [l for d in devices.values()
             for l in d["readout"].get("rung_lane", [])]
    assert lanes
    for lane in lanes:
        assert float(lane["coherence"]) > C_CRIT
        assert abs(float(lane["rung_hz"]) - fam._ladder_hz(int(lane["rung"]))
                   ) <= 1e-12 * fam._ladder_hz(int(lane["rung"]))
    for row in rows:
        assert row["verdict"] == "PASS", row


def test_q2_the_refusal_verdict_discipline():
    """The refusal sub-group drives the real refusal faces: each refuses with
    a sealed R2_* code + a spoken reason + a floor."""
    from battery.corporate.families import q2_medical_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "refusal_verdict_discipline"]
    assert len(rows) == GROUP_SIZES["refusal_verdict_discipline"]
    probe = fam._refusal_probe()
    assert len(probe["cases"]) == len(fam.REFUSAL_CODES)
    for case in probe["cases"]:
        assert case["refused"] is True
        assert case["code"] == case["expected_code"]
        assert case["code"].startswith("R2_")
        assert case["reason"].strip()
        assert float(case["floor"]) >= C_CRIT
    spoken = {r["phi_anchor"] for r in rows
              if r["conversion_kind"] == "refusal"}
    assert spoken == set(fam.REFUSAL_CODES)
    for row in rows:
        assert row["verdict"] == "PASS", row


# -- the convention's hard checks --------------------------------------------
def _q2_row(clause, reading=None, assertion=None, kind="floor",
            anchor="phi_inv", group="vital_signs_lane", row_id="Q2_BAD"):
    from battery.corporate.families import q2_medical_corporate as fam

    return fam._row(row_id, group, "a test row", clause, "a conversion",
                    "an artifact", reading or {"ground": PHI_INV},
                    assertion or fam.A(row_id, "φ⁻¹", PHI_INV, True,
                                       "the detail"),
                    kind, anchor)


def test_q2_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator."""
    from battery.corporate.families import q2_medical_corporate as fam

    clause = fam._clause(fam._STD_60601_1,
                         "§8.7 Leakage current (normal condition)",
                         "the criterion", "the source")
    bad = _q2_row(clause, kind="floor", anchor="")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = _q2_row(clause, kind="floor", anchor="phi_inv", row_id="Q2_GOOD")
    fam._validate_rows([good])   # no raise


def test_q2_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is
    REFUSED; a boolean expected is a grammar bit."""
    from battery.corporate.families import q2_medical_corporate as fam

    clause = fam._clause(fam._STD_60601_1,
                         "§8.7 Leakage current (normal condition)",
                         "the criterion", "the source")
    zero = _q2_row(clause, assertion=fam.A("Q2_ZERO", 0, 0, True,
                                           "a zero-assertion"))
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    flag = _q2_row(clause, assertion=fam.A("Q2_FLAG", False, False, True,
                                           "the detail"))
    fam._validate_rows([flag])   # no raise


def test_q2_validate_rows_refuses_a_zero_reading():
    """THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or
    in the assertion's actual) is REFUSED; a discrete-count / deviation zero
    and a sealed refusal's refused input are allowed."""
    from battery.corporate.families import q2_medical_corporate as fam

    clause = fam._clause(fam._STD_60601_1,
                         "§8.7 Leakage current (normal condition)",
                         "the criterion", "the source")
    reading_zero = _q2_row(
        clause, reading={"floored_reading": 0.0, "c_eff": 0.0},
        assertion=fam.A("Q2_READZERO", "φ⁻¹", {"floored_reading": 0.0},
                         True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = _q2_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q2_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True,
                        "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = _q2_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q2_PROSEZERO", "the coherence is zero",
                        {"floored_reading": PHI_INV}, True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero, an exact-agreement DEVIATION
    # zero, and a sealed refusal's refused input are not field readings.
    count = _q2_row(
        clause, reading={"n_meshes": 0, "rung": 0, "residual": 0.0,
                         "heal_delta": 0.0, "refused_floor": 0.0},
        assertion=fam.A("Q2_COUNT",
                         "the mesh COUNT is 0 (a discrete count)",
                         {"n_meshes": 0, "residual": 0.0,
                          "refused_floor": 0.0}, True, "the detail"))
    fam._validate_rows([count])   # no raise


def test_q2_validate_rows_refuses_an_unregistered_cite():
    """The cite register guard: a fabricated standard / subclause / a
    definitions clause is REFUSED."""
    from battery.corporate.families import q2_medical_corporate as fam

    unreg_std = _q2_row(fam._clause("ASTM F2150-99:2099",
                                     "§1.1 The fabricated standard",
                                     "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    unreg = _q2_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                                 "§9.9 The fabricated subclause",
                                 "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    defs = _q2_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                                "§3.2 The fabricated definitions clause",
                                "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    good = _q2_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                                "§8.7 Leakage current (normal condition)",
                                "the criterion", "the source"),
                    row_id="Q2_CITE_GOOD")
    fam._validate_rows([good])   # no raise


def test_q2_the_result_json_is_written_by_the_runner(tmp_path, monkeypatch):
    """The result JSON is written to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/q2_medical_corporate.json``: that file is the MASTER-args
    acceptance evidence.  The test points every ``_common`` instance's
    ``RESULTS_DIR`` at ``tmp_path``, writes the result, asserts the committed
    artifact's bytes are UNCHANGED, that its bound carrier names the MASTER
    (read from ``gen/PHI_ONE_MANIFEST.json``, never a literal), and that its
    content equals the CURRENT run's.
    """
    import json
    import sys

    from _common import write_result
    from battery.corporate.families import q2_medical_corporate as fam

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "q2_medical_corporate.json")
    before = committed.read_bytes() if committed.exists() else None
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = fam.run()
    write_result(result["id"], result)
    assert result["pass"] is True
    written = tmp_path / "q2_medical_corporate.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "q2_medical_corporate"
    assert on_disk["outputs"]["n_tests"] == 200
    assert on_disk["outputs"]["n_pass"] == 200
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence.  Compare against the MASTER manifest's declared
    # PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed q2_medical_corporate.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        "the committed q2_medical_corporate.json is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed q2_medical_corporate.json's row ids do not match "
        "build_rows() — the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed q2_medical_corporate.json's row verdicts do not match "
        "the current run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed q2_medical_corporate.json's row readings do not match "
        "the current run — the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed q2_medical_corporate.json is bound to {bound[:16]}…, "
        f"not the MASTER carrier {master_sha[:16]}… — the probes bind "
        f"DEFAULT_WAV (wave/PHI_ONE_MASTER.wav); regenerate the artifact")


def test_q2_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a 'Terms and definitions' clause.
    """
    from battery.corporate.families import q2_medical_corporate as fam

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
    """Parse the battery's claim-map rows out of ``_q2_conversions.md``.

    The table's header is ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads the file, splits each table
    line on the unescaped ``|``, maps the columns BY HEADER NAME (never by
    position), drops the separator, and selects the rows whose Test id carries
    one of the battery's prefixes.  An escaped ``\\|`` inside a cell is
    preserved.
    """
    path = Path(__file__).resolve().parents[1] / "_q2_conversions.md"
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


def test_q2_conversions_md_agrees_with_the_code():
    """The claim map (_q2_conversions.md) agrees with the module's own rows.

    Every row of the battery's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import q2_medical_corporate as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"_q2_conversions.md's Q2 table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"_q2_conversions.md carries {len(table)} Q2 rows but build_rows() "
        f"carries {len(rows)}")
    table_ids = [cells[0] for cells in table]
    assert set(table_ids) == set(by_id), (
        f"_q2_conversions.md / build_rows() id mismatch: "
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


def _q2_section(text: str) -> str:
    """The Q2 fragment's register section (the register table's scope)."""
    start = text.index("## THE VERIFIED CITE REGISTER")
    nxt = text.find("\n## ", start + 1)
    return text[start:] if nxt == -1 else text[start:nxt]


def test_q2_the_register_table_matches_the_module():
    """The fragment's VERIFIED cite-register table is the module's own
    register — a drift between the two is a lie in the claim map.

    RED PROOF: mutating a registered subclause in the fragment makes the
    parsed register DISAGREE with the module's ``CITED_CLAUSES``.
    """
    from battery.corporate.families import q2_medical_corporate as fam

    text = FRAGMENT.read_text(encoding="utf-8")
    parsed = _register_table(_q2_section(text))
    assert parsed == {k: set(v) for k, v in fam.CITED_CLAUSES.items()}, (
        "the fragment's register table does not match the module's "
        "CITED_CLAUSES")
    for row in fam.build_rows():
        assert row["clause"]["standard"] in parsed, row["id"]
        for token in fam._cited_subclauses(row["clause"]["clause"]):
            assert token in parsed[row["clause"]["standard"]], (
                row["id"], token)
    # RED PROOF: a mutated register cell is detected
    mutated = _register_table(
        _q2_section(text).replace("§8.7", "§8.9"))
    assert mutated != parsed, "the register-table guard failed to detect a drift"
