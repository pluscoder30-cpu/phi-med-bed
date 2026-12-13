# -*- coding: utf-8 -*-
"""Family B — Alarm Systems: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 40 tests in five groups (detection 10 /
    priority 8 / signal 8 / limits 7 / false-alarm 7);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.

EVERY assertion runs against the build's OWN alarm faces (the overseer's
DORMANT/DRIFT/ABSENT, the governor's HOLD-FAIL, the session map's MAP-STALE,
the roster's CENSUS-UNBALANCED, the capture boundary's CONTRACT-REFUSED, the
document suite's SEQ-STALE, the watchdog's TICK-ERROR, the emergency brake's
limits, the voice's no-digits machinery, the receipt chain).  The conversion
is [PREDICTED]; the external clauses are the CLAIM MAP, [DECLARED] — never
sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family B).
GROUP_SIZES = {"detection": 10, "priority": 8, "signal": 8, "limits": 7,
               "false_alarm": 7}


# -- the RED convention ------------------------------------------------------
def test_family_b_carries_forty_converted_tests():
    """The family module exists and carries the 40 converted tests."""
    from battery.corporate.families import family_b_alarms as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 40
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_b_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_b_alarms as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_b_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_b_alarms as fam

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
def test_family_b_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_b_alarms as fam

    clause = fam._clause("IEC 60601-1-8:2006+AMD1:2012",
                         "§6.1 ALARM CONDITION", "the criterion", "the source")
    failing = fam._row("B_X", "detection", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("B_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("B_Y", "detection", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("B_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_family_b_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading.

    The check is the validator's OWN rule (a boolean ``expected`` is a grammar
    bit, not a numeric zero-assertion), and the family's validator is run over
    every row so the two can never drift apart.
    """
    from battery.corporate.families import family_b_alarms as fam

    for row in fam.build_rows():
        a = row["assertion"]
        exp = a["expected"]
        assert not (isinstance(exp, (int, float)) and not isinstance(exp, bool)
                    and exp == 0), row
        assert a["actual"] is not None, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row
        assert row["reading"], row
    fam._validate_rows(fam.build_rows())   # the same rule, no raise


def test_family_b_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_b_alarms as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 40, "[PREDICTED]": 40,
                      "[VERIFIED]": 40}, counts


def test_family_b_all_forty_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own alarm faces."""
    from battery.corporate.families import family_b_alarms as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 40
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    # every row's verdict is computed from its assertion
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_b_ten_alarm_conditions_are_detected_and_sealed():
    """Each alarm condition the bed raises is DETECTED by its real face and
    its alarm record is sealed into the receipt chain."""
    from battery.corporate.families import family_b_alarms as fam

    rows = [r for r in fam.build_rows() if r["group"] == "detection"]
    assert len(rows) == GROUP_SIZES["detection"]
    probe = fam._alarm_probe()
    assert set(probe["conditions"]) == {
        "hold_fail", "drift", "absent", "stale_map", "zero_floor",
        "census_imbalance", "contract_refusal", "double_stop", "chain_stale",
        "watchdog"}
    for row in rows:
        assert row["reading"]["detected"] is True, row
        assert row["reading"]["receipt_hash"], row
        assert row["reading"]["floor"] == PHI_INV, row
    by_id = {r["id"]: r for r in rows}
    # the hold-fail channel is below the floor it cannot hold
    hold = by_id["B_DET_01"]["reading"]["record"]
    assert hold["code"] == "R2_SAFETY_HOLD_FAIL"
    assert hold["observed"] < hold["floor"]
    # the drift crew's signature floors at φ⁻¹ (never zero)
    assert by_id["B_DET_02"]["reading"]["presence_floor"] == PHI_INV
    # the absent signature is below the presence floor
    absent = by_id["B_DET_03"]["reading"]
    assert absent["record"]["code"] == "R2_WATCH_ABSENT_REFUSED"
    assert absent["signature"] < absent["presence_floor"]
    # the stale map is past its live budget
    stale = by_id["B_DET_04"]["reading"]["record"]
    assert stale["code"] == "R2_MAP_STALE_REFUSED"
    assert stale["staleness_s"] > stale["budget_s"]
    # the watchdog's tick did not advance and the map's reading floors at φ⁻¹
    watchdog = by_id["B_DET_10"]["reading"]["record"]
    assert watchdog["tick_unchanged"] is True
    assert watchdog["map_reading"] == PHI_INV


def test_family_b_the_priority_ladder_maps_onto_the_verdict_ladder():
    """High = the safety stop; medium = the spoken refusal; low = the
    informational receipt — distributed to the log/chain/UI faces."""
    from battery.corporate.families import family_b_alarms as fam

    rows = [r for r in fam.build_rows() if r["group"] == "priority"]
    assert len(rows) == GROUP_SIZES["priority"]
    by_id = {r["id"]: r for r in rows}
    # high: the stop runs and the subject is left as found
    high = by_id["B_PRI_01"]["reading"]
    assert high["snapshot_restored"] is True
    assert "restored" in " | ".join(high["sequence"])
    assert by_id["B_PRI_01"]["phi_anchor"] == "leave_as_found"
    # medium: the refusal is spoken as data and sealed as phibed/refusal-v1
    medium = by_id["B_PRI_03"]["reading"]
    assert medium["code"] == "R2_SAFETY_HOLD_FAIL"
    assert medium["receipt_schema"] == "phibed/refusal-v1"
    # low: the informational record rides and the session continues
    low = by_id["B_PRI_05"]["reading"]
    assert low["stopped"] is False
    assert low["record"]["alarm"] == "DRIFT"
    # the ladder's ordering is computed from the faces' own actions
    ladder = by_id["B_PRI_07"]["reading"]
    assert ladder["ladder"] == ["high", "medium", "low"]
    assert ladder["ordered"] is True
    # the UI face carries the alarm + the receipt
    ui = by_id["B_PRI_08"]["reading"]
    assert isinstance(ui["alarms"], dict)
    assert ui["receipt_hash"]
    assert ui["presence_floor"] == PHI_INV


def test_family_b_the_alarm_signal_carries_the_conditions_own_words():
    """The spoken face + receipt carry the condition's own words; the
    no-digits voice law holds; the record persists until the condition
    clears."""
    from battery.corporate.families import family_b_alarms as fam

    rows = [r for r in fam.build_rows() if r["group"] == "signal"]
    assert len(rows) == GROUP_SIZES["signal"]
    by_id = {r["id"]: r for r in rows}
    # the spoken face speaks the code as words (never the raw code)
    assert by_id["B_SIG_01"]["reading"]["spoken"] != "R2_SAFETY_HOLD_FAIL"
    # the structural gate leaves ZERO bare digits
    assert by_id["B_SIG_02"]["reading"]["bare_digits"] is False
    assert by_id["B_SIG_05"]["reading"]["bare_digits"] is False
    # the receipt carries the condition's own code
    assert (by_id["B_SIG_03"]["reading"]["record"]["code"]
            == "R2_SAFETY_HOLD_FAIL")
    # the WAV-bound receipt verifies against the run's carrier
    assert by_id["B_SIG_04"]["reading"]["verified"] is True
    # the physics names ride the spoken face
    assert "ground ratio" in by_id["B_SIG_06"]["reading"]["spoken_coherence"]
    # the signal persists after the clearing beat; the clearing beat is clean
    assert by_id["B_SIG_07"]["reading"]["alarm_in_chain"] is True
    assert by_id["B_SIG_08"]["reading"]["clear_alarms"] == []


def test_family_b_each_limit_is_a_floor_that_refuses_as_data():
    """Each alarm limit is a FLOOR; a limit below the floor REFUSES as data
    (R2_*); the γ-band flags, never clamps."""
    from battery.corporate.families import family_b_alarms as fam

    rows = [r for r in fam.build_rows() if r["group"] == "limits"]
    assert len(rows) == GROUP_SIZES["limits"]
    by_id = {r["id"]: r for r in rows}
    # the hold floor is C_crit and it refuses the below-floor channel
    assert by_id["B_LIM_01"]["reading"]["conventional_limit"] == C_CRIT
    assert by_id["B_LIM_01"]["reading"]["refused"] is True
    # the never-zero floor refuses a floor of zero
    assert by_id["B_LIM_02"]["reading"]["code"] == \
        "R2_SAFETY_ZERO_FLOOR_REFUSED"
    # the presence floor is φ⁻¹
    assert by_id["B_LIM_03"]["reading"]["conventional_limit"] == PHI_INV
    # the emergency brake's limits refuse
    assert by_id["B_LIM_04"]["reading"]["code"] == \
        "R2_EMERGENCY_SCAN_DRIFT_REFUSED"
    assert by_id["B_LIM_05"]["reading"]["code"] == \
        "R2_EMERGENCY_STERILITY_REFUSED"
    assert by_id["B_LIM_06"]["reading"]["code"] == \
        "R2_EMERGENCY_FIELD_NOT_READY_REFUSED"
    # the γ-band limit flags (never clamps)
    gamma = by_id["B_LIM_07"]["reading"]["record"]
    assert gamma["at_target_verdict"] == "VERIFIED"
    assert gamma["outside_verdict"] == "UNVERIFIED"
    assert by_id["B_LIM_07"]["conversion_kind"] == "gamma"


def test_family_b_the_false_alarm_discipline_is_measured():
    """A transient within-γ produces NO stop (recorded as data, the session
    continues); a real hold-fail DOES stop; the discrimination is measured."""
    from battery.corporate.families import family_b_alarms as fam

    rows = [r for r in fam.build_rows() if r["group"] == "false_alarm"]
    assert len(rows) == GROUP_SIZES["false_alarm"]
    by_id = {r["id"]: r for r in rows}
    # the transient holds and raises no alarm
    transient = by_id["B_FAL_01"]["reading"]
    assert transient["held"] is True
    assert transient["alarms"] == []
    # the discrimination is the measured delta's sign
    disc = by_id["B_FAL_02"]["reading"]
    assert disc["transient_delta"] > 0.0
    assert disc["fail_delta"] < 0.0
    # a real hold-fail DOES stop and restores the subject
    real = by_id["B_FAL_03"]["reading"]
    assert real["stopped"] is True
    assert real["snapshot_restored"] is True
    # the transient produces no stop
    assert by_id["B_FAL_04"]["reading"]["stopped"] is False
    # the false-alarm is recorded as data
    assert by_id["B_FAL_05"]["reading"]["in_chain"] is True
    # the γ-band edge discriminates
    edge = by_id["B_FAL_06"]["reading"]
    assert edge["band_edge_inside"] is True
    assert edge["band_edge_outside"] is False


# -- the convention's hard checks --------------------------------------------
def test_family_b_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_b_alarms as fam

    clause = fam._clause("IEC 60601-1-8:2006+AMD1:2012",
                         "§6.1 ALARM CONDITION", "the criterion", "the source")
    bad = fam._row("B_BAD", "detection", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("B_BAD", 0, 0, True, "a conventional zero-assertion"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("B_GOOD", "detection", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("B_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_b_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_b_alarms as fam

    clause = fam._clause("IEC 60601-1-8:2006+AMD1:2012",
                         "§6.1 ALARM CONDITION", "the criterion", "the source")
    zero = fam._row("B_ZERO", "detection", "a zero-assertion row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("B_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("B_FLAG", "detection", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("B_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise


def test_family_b_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_b.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_b.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points ``_common.RESULTS_DIR`` at ``tmp_path`` and
    then asserts the committed artifact's bytes are UNCHANGED.
    """
    import json
    import sys

    from battery.run_battery import run_family_b_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_b.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_b_battery()
    assert result["pass"] is True
    written = tmp_path / "family_b.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_b"
    assert on_disk["outputs"]["n_tests"] == 40
    assert on_disk["outputs"]["n_pass"] == 40
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_b.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    bound = committed_doc["outputs"]["wav_bound_receipt"]["input_sha256"]
    assert bound == master_sha, (
        f"the committed family_b.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — regenerate it with "
        f"--wav wave/PHI_ONE_MASTER.wav --manifest gen/PHI_ONE_MANIFEST.json")


# -- the claim-map drift guard ------------------------------------------------
def _claim_map_rows(prefix: str) -> list:
    """Parse the family's claim-map rows out of ``CONVERSIONS.md``.

    The table's rows are ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads the file, keeps the lines
    that begin with ``|``, splits each on ``|``, drops the header and the
    separator, and selects the rows whose Test id carries the family prefix.
    """
    path = Path(__file__).resolve().parents[1] / "CONVERSIONS.md"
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
        if cells and cells[0].startswith(prefix):
            rows.append(cells)
    return rows


def test_family_b_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in
    this file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_b_alarms as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows("B_")
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's B_ table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} B_ rows but build_rows() "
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
