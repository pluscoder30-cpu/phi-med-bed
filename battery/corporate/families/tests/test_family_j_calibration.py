# -*- coding: utf-8 -*-
"""Family J — Calibration-to-Body & UI: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 +
§2 Family J + §4 the calibration folder):

  * the family carries EXACTLY 40 tests in five groups (rung-lane 10 /
    organ-map 10 / DBW-seed 8 / UI 7 / system+two-register 5);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.

EVERY assertion runs against the build's OWN computed parts (the rung lane,
the exact 528·φⁿ ladder, the atlas 43 address book, the DBW seed, the LIVE
BODY DISPLAY, the session-view faces, the receipt chain, the manual,
phibed.qclock).  The conversion is [PREDICTED]; the external clauses are the
CLAIM MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family J).
GROUP_SIZES = {"rung_lane_calibration": 10, "organ_map_calibration": 10,
               "dbw_seed_determinism": 8, "ui_calibration": 7,
               "system_two_register": 5}


# -- the RED convention ------------------------------------------------------
def test_family_j_carries_forty_converted_tests():
    """The family module exists and carries the 40 converted tests."""
    from battery.corporate.families import family_j_calibration as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 40
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_j_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_j_calibration as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_j_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_j_calibration as fam

    assert fam.PHI == PHI == 1.618033988749895
    assert fam.PHI_INV == PHI_INV == 0.6180339887498949
    assert fam.C_CRIT == C_CRIT == 0.563263
    assert fam.C_TARGET == C_TARGET == 0.95
    assert fam.GAMMA == GAMMA == 0.0118
    assert fam.VOID_GUARD == VOID_GUARD == pytest.approx(PHI_INV ** 3)
    assert fam.F_BASE == F_BASE == 528.0
    # the ladder invariant is conserved at every rung of the 55
    for n in range(55):
        assert fam._ladder_hz(n) == pytest.approx(F_BASE * PHI ** n)
        assert fam._ladder_hz(n) * fam._ladder_depth(n) == pytest.approx(
            F_BASE * PHI ** 9)
    # the φ⁻¹ floor conversion never returns a zero
    assert fam.phi_floor(0.0) == PHI_INV
    assert fam.phi_floor(-5.0) == PHI_INV
    assert fam.phi_floor(0.9) == pytest.approx(0.9)


# -- the verdict is COMPUTED from the actual result --------------------------
def test_family_j_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_j_calibration as fam

    clause = fam._clause("IEC 62366-1:2015", "§5.9", "the criterion",
                         "the source")
    failing = fam._row("J_X", "ui_calibration", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("J_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("J_Y", "ui_calibration", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("J_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_family_j_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading."""
    from battery.corporate.families import family_j_calibration as fam

    for row in fam.build_rows():
        a = row["assertion"]
        assert a["expected"] not in (0, 0.0), row
        assert a["actual"] is not None, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row
        assert row["reading"], row


def test_family_j_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_j_calibration as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 40, "[PREDICTED]": 40,
                      "[VERIFIED]": 40}, counts


def test_family_j_all_forty_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own artifacts."""
    from battery.corporate.families import family_j_calibration as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 40
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_j_the_rung_lane_calibration_lane():
    """The 55-rung table, the ladder invariant, the φ⁻¹/φ⁻³ floors, the digit
    range 1-9, the Q-clock coupling — each calibrated against the estate's own
    constants."""
    from battery.corporate.families import family_j_calibration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "rung_lane_calibration"]
    assert len(rows) == GROUP_SIZES["rung_lane_calibration"]
    by_id = {r["id"]: r for r in rows}
    # the 55-rung table + the floors
    assert by_id["J_RUNG_01"]["reading"]["n_rungs"] == 55
    assert by_id["J_RUNG_01"]["reading"]["n_octaves"] == 6
    assert by_id["J_RUNG_03"]["reading"]["min_coherence"] >= PHI_INV
    assert by_id["J_RUNG_04"]["reading"]["min_coherence"] > VOID_GUARD
    # the invariant + the exact ladder
    assert by_id["J_RUNG_02"]["reading"]["max_abs_dev"] <= 1e-9 * (
        F_BASE * PHI ** 9)
    assert by_id["J_RUNG_06"]["reading"]["max_rel_dev"] <= GAMMA
    assert by_id["J_RUNG_07"]["reading"]["max_hz_dev"] <= GAMMA
    # the digit range + the refusals
    assert by_id["J_RUNG_05"]["phi_anchor"] == "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    assert by_id["J_RUNG_08"]["phi_anchor"] == "R2_RUNG_LANE_RANGE_REFUSED"
    assert by_id["J_RUNG_08"]["reading"]["refused"] is True
    # the Q-clock
    assert by_id["J_RUNG_09"]["reading"]["exact_at_default"] is True
    assert by_id["J_RUNG_09"]["reading"]["full_is_phi"] is True
    assert by_id["J_RUNG_10"]["reading"]["max_rel_dev"] <= GAMMA


def test_family_j_the_organ_map_calibration_lane():
    """The atlas 43 structures' rung/digit/material classes, the rhythmic
    class, the address book's determinism — a drift refuses."""
    from battery.corporate.families import family_j_calibration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "organ_map_calibration"]
    assert len(rows) == GROUP_SIZES["organ_map_calibration"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["J_ORG_01"]["reading"]["n_structures"] == 43
    assert by_id["J_ORG_01"]["reading"]["book_ok"] is True
    assert by_id["J_ORG_02"]["reading"]["n_structures"] == 43
    assert by_id["J_ORG_02"]["phi_anchor"] == "R2_ATLAS_RUNG_RANGE_REFUSED"
    assert by_id["J_ORG_03"]["reading"]["n_tissue_classes"] >= 1
    assert by_id["J_ORG_04"]["reading"]["n_rhythmic"] >= 1
    assert by_id["J_ORG_04"]["reading"]["heart_rung"] == 5
    assert by_id["J_ORG_05"]["reading"]["signatures_equal"] is True
    assert by_id["J_ORG_06"]["reading"]["femur_deterministic"] is True
    assert by_id["J_ORG_07"]["reading"]["digit_nominal"] == 8
    assert by_id["J_ORG_08"]["reading"]["op_legality_ok"] is True
    assert by_id["J_ORG_09"]["reading"]["invariant_conserved"] is True
    assert by_id["J_ORG_10"]["phi_anchor"] == "R2_BODY_ADDRESS_MISMATCH_REFUSED"
    assert by_id["J_ORG_10"]["reading"]["drift_verdict"] == "FAIL"


def test_family_j_the_dbw_seed_determinism_lane():
    """The seed's byte-reproducibility, the person_id derivation, the
    carrier's lattice — two runs → identical seeds."""
    from battery.corporate.families import family_j_calibration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "dbw_seed_determinism"]
    assert len(rows) == GROUP_SIZES["dbw_seed_determinism"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["J_SEED_01"]["reading"]["seed_equal"] is True
    assert by_id["J_SEED_02"]["reading"]["person_id_derivation_ok"] is True
    assert by_id["J_SEED_03"]["reading"]["n_rungs"] == 55
    assert by_id["J_SEED_03"]["reading"]["max_hz_dev"] <= GAMMA
    assert by_id["J_SEED_03"]["reading"]["max_invariant_dev"] <= 1e-9 * (
        F_BASE * PHI ** 9)
    assert by_id["J_SEED_04"]["phi_anchor"] == "R2_NANOBOT_DIGIT_RANGE_REFUSED"
    assert by_id["J_SEED_05"]["reading"]["octave_counts"]["0"] == 10
    assert by_id["J_SEED_06"]["reading"]["master_exact"] is True
    assert by_id["J_SEED_06"]["reading"]["master_deterministic"] is True
    assert by_id["J_SEED_07"]["reading"]["seed_material_ok"] is True
    assert by_id["J_SEED_08"]["reading"]["octaves_bad_refused"] is True
    assert by_id["J_SEED_08"]["reading"]["fragment_empty_refused"] is True


def test_family_j_the_ui_calibration_lane():
    """The session-view faces (map/census/delta), the display tokens, the
    no-3D/no-mechanism rule, the manual's sha-stability."""
    from battery.corporate.families import family_j_calibration as fam

    rows = [r for r in fam.build_rows() if r["group"] == "ui_calibration"]
    assert len(rows) == GROUP_SIZES["ui_calibration"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["J_UI_01"]["reading"]["n_map_structures"] == 43
    assert by_id["J_UI_01"]["reading"]["n_matching_lane"] == 43
    assert by_id["J_UI_02"]["reading"]["census_plan_matches"] is True
    assert by_id["J_UI_03"]["reading"]["n_delta_rows"] == 43
    assert by_id["J_UI_03"]["reading"]["zero_delta_rows"] == 43
    assert by_id["J_UI_03"]["reading"]["target_is_C_TARGET"] is True
    assert by_id["J_UI_03"]["reading"]["gamma_is_GAMMA"] is True
    assert by_id["J_UI_04"]["reading"]["tokens_absent_from_document"] is True
    assert by_id["J_UI_04"]["reading"]["tokens_absent_from_panel"] is True
    assert by_id["J_UI_04"]["reading"]["tokens_absent_from_overlay"] is True
    assert by_id["J_UI_05"]["reading"]["mechanism_redacted"] is True
    assert by_id["J_UI_05"]["reading"]["panel_carries_work"] is True
    assert by_id["J_UI_06"]["reading"]["sha_stable"] is True
    assert by_id["J_UI_06"]["reading"]["has_clock"] is False
    assert by_id["J_UI_07"]["reading"]["verify_ok"] is True
    assert by_id["J_UI_07"]["reading"]["chain_ok"] is True
    assert by_id["J_UI_07"]["reading"]["chain_genesis_ok"] is True
    assert by_id["J_UI_07"]["reading"]["binds_default_wav"] is True


def test_family_j_the_system_two_register_lane():
    """The one-clock discipline, the receipt clock + receipt-face calibration,
    the bare-lane-vs-provenance register distinction."""
    from battery.corporate.families import family_j_calibration as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "system_two_register"]
    assert len(rows) == GROUP_SIZES["system_two_register"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["J_SYS_01"]["reading"]["exact_at_default"] is True
    assert by_id["J_SYS_01"]["reading"]["full_is_phi"] is True
    assert by_id["J_SYS_02"]["reading"]["clock_ok"] is True
    assert by_id["J_SYS_02"]["reading"]["order_ok"] is True
    assert by_id["J_SYS_03"]["reading"]["verify_ok"] is True
    assert by_id["J_SYS_03"]["reading"]["chain_genesis_ok"] is True
    assert by_id["J_SYS_04"]["reading"]["bare_lane_is_positive"] is True
    assert by_id["J_SYS_04"]["reading"]["provenance_hash_len"] == 64
    assert by_id["J_SYS_04"]["reading"]["registers_distinct"] is True
    assert by_id["J_SYS_05"]["reading"]["c_crit"] == C_CRIT
    assert by_id["J_SYS_05"]["reading"]["c_target"] == C_TARGET
    assert by_id["J_SYS_05"]["reading"]["gamma"] == GAMMA


# -- the convention's hard checks --------------------------------------------
def test_family_j_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_j_calibration as fam

    clause = fam._clause("IEC 62366-1:2015", "§5.9", "the criterion",
                         "the source")
    bad = fam._row("J_BAD", "ui_calibration", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("J_BAD", 0, 0, True, "a conventional zero-assertion"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("J_GOOD", "ui_calibration", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("J_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_j_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_j_calibration as fam

    clause = fam._clause("IEC 62366-1:2015", "§5.9", "the criterion",
                         "the source")
    zero = fam._row("J_ZERO", "ui_calibration", "a zero-assertion row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("J_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("J_FLAG", "ui_calibration", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("J_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise
    # a zero READING (a field reading that would be zero) is REFUSED
    reading = fam._row("J_READ", "ui_calibration", "a zero-reading row",
                       clause, "a conversion", "an artifact",
                       {"coherence": 0.0},
                       fam.A("J_READ", "φ⁻¹", PHI_INV, True, "the detail"),
                       "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([reading])


def test_family_j_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_j.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_j.json``: that file is the MASTER-args acceptance
    evidence.  The test points every ``_common`` module instance's
    ``RESULTS_DIR`` at ``tmp_path``, runs ``family_j.run()`` and writes with
    the house writer (the exact two lines ``run_family_j_battery`` makes), then
    asserts the committed artifact's bytes are UNCHANGED and that its bound
    input hash names the MASTER carrier (read from the MASTER manifest, never
    a literal).
    """
    import sys

    from battery._common import write_result
    from battery.corporate.families import family_j_calibration as fam

    committed = Path(__file__).resolve().parents[3] / "results" / "family_j.json"
    before = committed.read_bytes() if committed.exists() else None
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = fam.run()
    assert result["pass"] is True
    write_result(result["id"], result)
    written = tmp_path / "family_j.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_j"
    assert on_disk["outputs"]["n_tests"] == 40
    assert on_disk["outputs"]["n_pass"] == 40
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact's bound input hash must name
    # the MASTER carrier (the CLI's resolved carrier, which defaults to the
    # MASTER wav).
    assert before is not None, "the committed family_j.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_j.json names the carrier {bound[:16]}…, not "
        f"the MASTER {master_sha[:16]}… — regenerate it with --wav "
        f"wave/PHI_ONE_MASTER.wav --manifest gen/PHI_ONE_MANIFEST.json")


# -- the claim-map drift guard ------------------------------------------------
def _claim_map_rows(prefix: str) -> list:
    """Parse the family's claim-map rows out of ``CONVERSIONS.md``.

    The table's rows are ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads the file, keeps the lines
    that begin with ``|``, splits each on unescaped ``|``, drops the header and
    the separator, and selects the rows whose Test id carries the prefix.
    """
    path = Path(__file__).resolve().parents[1] / "CONVERSIONS.md"
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        body = stripped[1:]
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


def test_family_j_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_j_calibration as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows("J_")
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family J table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} J_ rows but build_rows() "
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


def test_family_j_every_cited_clause_is_in_the_verified_register():
    """Every cited §subclause is a VERIFIED (standard, subclause) pair, and
    none is a definitions clause (a definition is not a requirement)."""
    from battery.corporate.families import family_j_calibration as fam

    for row in fam.build_rows():
        standard = row["clause"]["standard"]
        assert standard in fam.CITED_CLAUSES, row["id"]
        tokens = fam._cited_subclauses(row["clause"]["clause"])
        assert tokens, row["id"]
        for token in tokens:
            assert not fam._is_definitions_clause(standard, token), (
                f"{row['id']}: §{token} is a definitions clause")
            assert token in fam.CITED_CLAUSES[standard], (
                f"{row['id']}: §{token} of {standard!r} is not in the "
                f"VERIFIED cite register")
    # the register's shape rule holds: the definitions standards refuse 3.x
    assert fam._is_definitions_clause("IEC 62366-1:2015", "3") is True
    assert fam._is_definitions_clause("IEC 62366-1:2015", "3.1") is True
    assert fam._is_definitions_clause("ISO 13485:2016", "3") is True
    # the display design's clause 3 is a requirement, not a definition
    assert fam._is_definitions_clause(
        "docs/2026-11-19-H-bodyparts3d-and-display.md", "3.2") is False


def test_family_j_the_calibration_folder_is_deterministic(tmp_path):
    """The calibration folder's fixtures are deterministic (no wall-clock):
    two FRESH writes carry the same bytes, the committed receipts seal the
    COMPUTED tree, and the real folder holds the same fixtures byte for byte.
    """
    from battery.corporate.families import family_j_calibration as fam

    first = fam.write_calibration_folder(tmp_path / "a")
    second = fam.write_calibration_folder(tmp_path / "b")
    assert first["n_files"] == second["n_files"] >= 1
    sha_a = {f["file"]: f["sha256"] for f in first["files"]}
    sha_b = {f["file"]: f["sha256"] for f in second["files"]}
    assert sha_a == sha_b, "two calibration-folder writes disagree"
    # the receipts seal every fixture + the folder tree
    tree = fam.calibration_folder()
    receipts = tree["results"]["calibration_receipts.json"]
    assert receipts["n_receipts"] == first["n_files"] - 1
    assert receipts["verdict"] == "[DECLARED]"
    assert receipts["folder_sha256"]
    # THE SEAL: the committed receipts match the COMPUTED tree — a fixture
    # regenerated without re-sealing the receipts FAILS here (never a silent
    # pass).
    sealed = fam._calibration_folder_sealed()
    assert sealed["ok"], sealed
    # the real committed folder holds the same fixtures, byte for byte
    real = fam.CALIBRATION_DIR
    assert (real / "CALIBRATION.md").exists()
    for rel, sha in sha_a.items():
        assert (real / rel).exists(), f"the calibration folder lacks {rel}"
        assert fam._canonical_sha(json.loads(
            (real / rel).read_text(encoding="utf-8"))) == sha, (
            f"the committed {rel} does not match the computed fixture")


def test_family_j_the_determinism_guard_is_not_vacuous(monkeypatch):
    """RED proof: a NON-DETERMINISTIC fixture makes the guard FAIL.

    The guard builds twice through the UNCACHED impl; a cached object compared
    with itself can never fail, so a vacuous guard would pass here.  Mutating
    a fixture in-memory must trip it.
    """
    from battery.corporate.families import family_j_calibration as fam

    # the honest build is deterministic
    assert fam._calibration_folder_deterministic()["ok"] is True

    real_lanes = fam._lanes
    calls = {"n": 0}

    def nondeterministic_lanes():
        calls["n"] += 1
        lanes = {n: dict(v) for n, v in real_lanes().items()}
        lanes[0]["coherence"] = 0.5 + 0.01 * calls["n"]
        return lanes

    monkeypatch.setattr(fam, "_lanes", nondeterministic_lanes)
    probe = fam._calibration_folder_deterministic()
    assert probe["ok"] is False, probe
    assert probe["first_build_sha256"] != probe["second_build_sha256"], probe
    # the OLD guard's comparison was vacuous: the CACHED surface returns the
    # SAME object twice, so a cached-object comparison could never fail — even
    # with the fixture mutating underneath it.
    fam.calibration_folder.cache_clear()
    cached_a = fam.calibration_folder()
    cached_b = fam.calibration_folder()
    assert cached_a is cached_b, "the cached calibration_folder() is not cached"
    assert (json.dumps(cached_a, sort_keys=True, default=str)
            == json.dumps(cached_b, sort_keys=True, default=str))
    fam.calibration_folder.cache_clear()


def test_family_j_the_sealed_guard_detects_a_stale_folder(tmp_path, monkeypatch):
    """RED proof: a STALE tree / a TAMPERED receipt makes the seal guard FAIL.

    The guard compares the COMPUTED tree to the COMMITTED receipts; a fixture
    regenerated without re-sealing (the stale folder) must be caught, and a
    missing receipts file must FAIL — never a silent pass.
    """
    from battery.corporate.families import family_j_calibration as fam

    # the honest folder is sealed
    assert fam._calibration_folder_sealed()["ok"] is True

    # RED: mutate a fixture in-memory -> the computed tree no longer matches
    # the committed receipts -> the guard FAILS
    real_lanes = fam._lanes

    def mutated_lanes():
        lanes = {n: dict(v) for n, v in real_lanes().items()}
        lanes[0]["coherence"] = 0.123456789
        return lanes

    monkeypatch.setattr(fam, "_lanes", mutated_lanes)
    probe = fam._calibration_folder_sealed()
    assert probe["ok"] is False, probe
    assert probe["mismatches"], probe
    monkeypatch.undo()

    # RED: a tampered committed fixture sha FAILS
    committed = json.loads(
        fam._calibration_receipts_path().read_text(encoding="utf-8"))
    stale = json.loads(json.dumps(committed))
    stale["receipts"][0]["sha256"] = "0" * 64
    stale_path = tmp_path / "calibration_receipts.json"
    stale_path.write_text(json.dumps(stale, indent=2), encoding="utf-8")
    probe = fam._calibration_folder_sealed(stale_path)
    assert probe["ok"] is False, probe
    assert probe["mismatches"], probe

    # RED: a tampered folder_sha256 FAILS
    stale2 = json.loads(json.dumps(committed))
    stale2["folder_sha256"] = "0" * 64
    stale2_path = tmp_path / "calibration_receipts_folder.json"
    stale2_path.write_text(json.dumps(stale2, indent=2), encoding="utf-8")
    probe = fam._calibration_folder_sealed(stale2_path)
    assert probe["ok"] is False, probe
    assert probe["mismatches"], probe

    # an ABSENT receipts file FAILS (never a silent pass)
    missing = fam._calibration_folder_sealed(tmp_path / "absent.json")
    assert missing["ok"] is False, missing
