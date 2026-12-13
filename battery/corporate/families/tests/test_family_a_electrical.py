# -*- coding: utf-8 -*-
"""Family A — Electrical Safety & EMC: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 60 tests in five groups (leakage 15 /
    dielectric 10 / grounding 10 / EMC 20 / power-failure 5);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.

EVERY assertion runs against the build's OWN computed parts (the rung lane,
the C(t) model, the comb, the D-cap, the governor, the field-state carry, the
receipt chain); the FIELD-CARRIED readings are the DECLARED LiveEarModel
stand-ins.  The conversion is [PREDICTED]; the external clauses are the CLAIM
MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family A).
GROUP_SIZES = {"leakage": 15, "dielectric": 10, "grounding": 10,
               "emc": 20, "power_failure": 5}


# -- the RED convention ------------------------------------------------------
def test_family_a_carries_sixty_converted_tests():
    """The family module exists and carries the 60 converted tests."""
    from battery.corporate.families import family_a_electrical as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 60
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_a_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_a_electrical as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_a_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_a_electrical as fam

    assert fam.PHI == PHI == 1.618033988749895
    assert fam.PHI_INV == PHI_INV == 0.6180339887498949
    assert fam.C_CRIT == C_CRIT == 0.563263
    assert fam.C_TARGET == C_TARGET == 0.95
    assert fam.GAMMA == GAMMA == 0.0118
    assert fam.VOID_GUARD == VOID_GUARD == pytest.approx(PHI_INV ** 3)
    assert fam.F_BASE == F_BASE == 528.0
    # the ladder invariant is conserved at every rung
    for n in range(10):
        assert fam._ladder_hz(n) == pytest.approx(F_BASE * PHI ** n)
    # the φ⁻¹ floor conversion never returns a zero
    assert fam.phi_floor(0.0) == PHI_INV
    assert fam.phi_floor(-5.0) == PHI_INV
    assert fam.phi_floor(0.9) == pytest.approx(0.9)


# -- the verdict is COMPUTED from the actual result --------------------------
def test_family_a_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_a_electrical as fam

    clause = fam._clause("IEC 60601-1", "§8.7", "the criterion", "the source")
    failing = fam._row("A_X", "leakage", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("A_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("A_Y", "leakage", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("A_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_family_a_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading."""
    from battery.corporate.families import family_a_electrical as fam

    for row in fam.build_rows():
        a = row["assertion"]
        assert a["expected"] not in (0, 0.0), row
        assert a["actual"] is not None, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row
        assert row["reading"], row


def test_family_a_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_a_electrical as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 60, "[PREDICTED]": 60,
                      "[VERIFIED]": 60}, counts


def test_family_a_all_sixty_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own artifacts."""
    from battery.corporate.families import family_a_electrical as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 60
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    # every row's verdict is computed from its assertion
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_a_leakage_is_floored_at_phi_ground_never_zero():
    """The leakage readings are floored at φ⁻¹; the boundary variants read the
    φ-ground (the misread spoken); the deep-floor rows never cross φ⁻³."""
    from battery.corporate.families import family_a_electrical as fam

    rows = [r for r in fam.build_rows() if r["group"] == "leakage"]
    assert len(rows) == GROUP_SIZES["leakage"]
    for row in rows:
        assert row["reading"]["floor"] == PHI_INV, row
        assert row["reading"]["reading"] >= PHI_INV, row
    boundary = [r for r in rows if r["reading"]["condition"] == "boundary"]
    assert len(boundary) == 4
    for row in boundary:
        assert row["reading"]["raw"] == 0.0, row
        assert row["reading"]["reading"] == PHI_INV, row
    deep = [r for r in rows if r["reading"]["condition"] == "deep_floor"]
    assert len(deep) == 3
    for row in deep:
        assert row["reading"]["reading"] > VOID_GUARD, row


def test_family_a_dielectric_withstands_and_the_failure_is_a_refusal():
    """The ten graded stress levels hold above C_crit with the carrier
    within-γ of the exact ladder; the out-of-ladder stress is REFUSED."""
    from battery.corporate.families import family_a_electrical as fam

    rows = [r for r in fam.build_rows() if r["group"] == "dielectric"]
    assert len(rows) == GROUP_SIZES["dielectric"]
    for row in rows:
        assert row["reading"]["reading"] > C_CRIT, row
        assert row["reading"]["rel_dev"] <= GAMMA, row
        assert row["conversion_kind"] == "gamma", row
    refusal = fam._dielectric_refusal()
    assert refusal["refused"] is True, refusal
    assert refusal["code"] == "R2_DIELECTRIC_STRESS_REFUSED", refusal


def test_family_a_grounding_reads_phi_ground_and_the_broken_ground_stops():
    """Every ground node reads φ⁻¹ (never 0); the broken ground drives the
    governor's stop path; the zero floor is refused as data."""
    from battery.corporate.families import family_a_electrical as fam

    rows = [r for r in fam.build_rows() if r["group"] == "grounding"]
    assert len(rows) == GROUP_SIZES["grounding"]
    by_id = {r["id"]: r for r in rows}
    anchors = {r["id"]: r["phi_anchor"] for r in rows}
    assert anchors["A_GND_06"] == "R2_SAFETY_ZERO_FLOOR_REFUSED"
    # the floor drone + the birth + the carry read the φ-ground
    assert by_id["A_GND_02"]["reading"]["amplitude"] == pytest.approx(PHI_INV)
    assert by_id["A_GND_04"]["reading"]["C"] == pytest.approx(PHI_INV)
    assert by_id["A_GND_03"]["reading"]["C"] >= PHI_INV
    # the broken-ground stop restores the snapshot (the leave-as-found pin)
    stop = by_id["A_GND_07"]
    assert stop["phi_anchor"] == "leave_as_found"
    assert stop["reading"]["snapshot_restored"] is True, stop
    assert stop["reading"]["restored_digest"] == stop["reading"]["as_found_digest"]
    assert by_id["A_GND_10"]["phi_anchor"] == "leave_as_found"


def test_family_a_emc_emission_immunity_delta_and_receipt():
    """Each disturbance: the emission within-γ of the ladder, the immunity
    recovering toward C_TARGET (within-γ), a real coherence delta, and a
    WAV-bound receipt that verifies."""
    from battery.corporate.families import family_a_electrical as fam

    rows = [r for r in fam.build_rows() if r["group"] == "emc"]
    assert len(rows) == GROUP_SIZES["emc"]
    by_quantity: dict = {}
    for row in rows:
        by_quantity.setdefault(row["reading"]["quantity"], []).append(row)
    assert set(by_quantity) == {"emission", "immunity", "delta", "receipt"}
    assert all(len(v) == 5 for v in by_quantity.values())
    for row in by_quantity["emission"]:
        assert row["reading"]["rel_dev"] <= GAMMA, row
        assert row["reading"]["carrier_hz"] > 0.0, row
    for row in by_quantity["immunity"]:
        assert abs(row["reading"]["recovered_reading"] - C_TARGET) <= GAMMA, row
    for row in by_quantity["delta"]:
        assert row["reading"]["delta"] > 0.0, row
        assert row["reading"]["nominal"] >= PHI_INV, row
    for row in by_quantity["receipt"]:
        assert row["reading"]["verified"] is True, row
        assert row["reading"]["receipt_hash"], row


def test_family_a_power_failure_runs_the_governor_stop_sequence():
    """The five fault modes: the stop sequence (pause → recall → restore →
    WHY), the carry survival, the HOLD-FAIL alarm, and the two refusals."""
    from battery.corporate.families import family_a_electrical as fam

    rows = [r for r in fam.build_rows() if r["group"] == "power_failure"]
    assert len(rows) == GROUP_SIZES["power_failure"]
    by_id = {r["id"]: r for r in rows}
    seq = by_id["A_PWR_01"]["reading"]["sequence"]
    joined = " | ".join(seq)
    assert "paused" in joined and "recalled" in joined, seq
    assert "restored" in joined and "sealed WHY" in joined, seq
    assert by_id["A_PWR_01"]["reading"]["snapshot_restored"] is True
    assert by_id["A_PWR_01"]["phi_anchor"] == "phi_ground_carry"
    assert PHI_INV <= by_id["A_PWR_01"]["reading"]["carry_c"] <= C_TARGET
    assert by_id["A_PWR_02"]["phi_anchor"] == "leave_as_found"
    assert by_id["A_PWR_03"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    assert by_id["A_PWR_04"]["reading"]["code"] == "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["A_PWR_05"]["reading"]["code"] == "R2_SAFETY_ALREADY_STOPPED_REFUSED"


# -- the convention's hard checks --------------------------------------------
def test_family_a_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_a_electrical as fam

    clause = fam._clause("IEC 60601-1", "§8.7", "the criterion", "the source")
    bad = fam._row("A_BAD", "leakage", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("A_BAD", 0, 0, True, "a conventional zero-assertion"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("A_GOOD", "leakage", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("A_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_a_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_a_electrical as fam

    clause = fam._clause("IEC 60601-1", "§8.7", "the criterion", "the source")
    zero = fam._row("A_ZERO", "leakage", "a zero-assertion row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("A_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("A_FLAG", "leakage", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("A_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise


def test_family_a_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_a.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_a.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would rewrite it with a fresh
    ``mkdtemp`` roster path.  The test points every ``_common`` module
    instance's ``RESULTS_DIR`` at ``tmp_path`` and then asserts the committed
    artifact's bytes are UNCHANGED and that its governor-probe chain names the
    MASTER carrier (read from the MASTER manifest, never a literal).
    """
    import json
    import sys

    from battery.run_battery import run_family_a_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_a.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_a_battery()
    assert result["pass"] is True
    written = tmp_path / "family_a.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_a"
    assert on_disk["outputs"]["n_tests"] == 60
    assert on_disk["outputs"]["n_pass"] == 60
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact's governor-probe chain must
    # name the MASTER carrier (Family A's probe chain is bound to the CLI's
    # resolved carrier, which defaults to the MASTER wav).
    assert before is not None, "the committed family_a.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    bound = committed_doc["outputs"]["governor_probe"]["input_sha256"]
    assert bound == master_sha, (
        f"the committed family_a.json names the carrier {bound[:16]}…, not "
        f"the MASTER {master_sha[:16]}… — regenerate it with --wav "
        f"wave/PHI_ONE_MASTER.wav --manifest gen/PHI_ONE_MANIFEST.json")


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


def test_family_a_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in
    this file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_a_electrical as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows("A_")
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's A_ table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} A_ rows but build_rows() "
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
