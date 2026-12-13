# -*- coding: utf-8 -*-
"""Family C — Software Lifecycle, Usability & Cybersecurity: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1):

  * the family carries EXACTLY 55 tests in five groups (safety_classes 12 /
    levels 12 / soup 10 / usability 11 / cybersecurity 10);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), or a refusal code
    (``R2_*``) — a conventional zero-assertion is a fail.

EVERY assertion runs against the build's OWN faces (the UI bridge's
COMMANDS-derived allowlist + token/Origin gate, the session's sealed refusal
wall, the WAV-bound receipt chain, the governor's stop path, the watchdog's
live budget, the roster's census, the ears' contract, the voice's no-digits
gate, the overseer's presence floor, the q-guard, the redaction rule, and the
orchestrator's ONE session-proof bundle).  The conversion is [PREDICTED]; the
external clauses are the CLAIM MAP, [DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The group sizes (the plan's §2 Family C).
GROUP_SIZES = {"safety_classes": 12, "levels": 12, "soup": 10,
               "usability": 11, "cybersecurity": 10}

#: The family's row-id prefixes (the drift guard's claim-map selector).
ROW_PREFIXES = ("CLS_", "LEV_", "SOUP_", "USE_", "CYB_")


# -- the RED convention ------------------------------------------------------
def test_family_c_carries_fifty_five_converted_tests():
    """The family module exists and carries the 55 converted tests."""
    from battery.corporate.families import family_c_software as fam

    # the test's own GROUP_SIZES literal is a DRIFT GUARD: it must equal the
    # module's, or the family's group structure changed under the doc.
    assert GROUP_SIZES == fam.GROUP_SIZES, (GROUP_SIZES, fam.GROUP_SIZES)
    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 55
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_family_c_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / refusal)."""
    from battery.corporate.families import family_c_software as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in {"floor", "gamma", "refusal"}, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_family_c_the_constants_are_exact():
    """The family's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import family_c_software as fam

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
def test_family_c_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import family_c_software as fam

    clause = fam._clause("IEC 62304:2006+AMD1:2015", "§4.3",
                         "the criterion", "the source")
    failing = fam._row("C_X", "safety_classes", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("C_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("C_Y", "safety_classes", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("C_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_family_c_no_conventional_zero_assertion():
    """No row asserts a conventional zero: every assertion's expected is a φ
    value / a band / a code, and every actual is a real reading.

    The check is the validator's OWN rule (a boolean ``expected`` is a grammar
    bit, not a numeric zero-assertion), and the family's validator is run over
    every row so the two can never drift apart.
    """
    from battery.corporate.families import family_c_software as fam

    for row in fam.build_rows():
        a = row["assertion"]
        exp = a["expected"]
        assert not (isinstance(exp, (int, float)) and not isinstance(exp, bool)
                    and exp == 0), row
        assert a["actual"] is not None, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row
        # the reading is a real measurement: a dict carrying at least one key
        # beyond the φ-ground floor (never a bare/empty placeholder).
        assert isinstance(row["reading"], dict), row
        assert any(key != "floor" for key in row["reading"]), row
    fam._validate_rows(fam.build_rows())   # the same rule, no raise


def test_family_c_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import family_c_software as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 55, "[PREDICTED]": 55,
                      "[VERIFIED]": 55}, counts


def test_family_c_all_fifty_five_rows_pass_against_the_real_artifacts():
    """The family runs green against the build's own faces."""
    from battery.corporate.families import family_c_software as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 55
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    # every row's verdict is computed from its assertion
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the groups --------------------------------------------------------------
def test_family_c_software_safety_classes_map_onto_the_verdict_ladder():
    """IEC 62304 §4.3's A/B/C mapped onto the bed's verdict ladder; the class
    is COMPUTED from the actual failure mode."""
    from battery.corporate.families import family_c_software as fam

    rows = [r for r in fam.build_rows() if r["group"] == "safety_classes"]
    assert len(rows) == GROUP_SIZES["safety_classes"]
    probe = fam._safety_probe()
    classes = {mode: fam.classify_failure(mode, probe)
               for mode in ("hold_fail", "zero_floor", "drift")}
    assert classes == {"hold_fail": "C", "zero_floor": "B", "drift": "A"}
    by_id = {r["id"]: r for r in rows}
    # class C: the hold-fail stops and the subject is left as found
    assert by_id["CLS_01"]["reading"]["computed_class"] == "C"
    assert by_id["CLS_01"]["reading"]["snapshot_restored"] is True
    assert by_id["CLS_01"]["phi_anchor"] == "R2_SAFETY_HOLD_FAIL"
    # class B: the zero-floor refuses as data, no stop
    assert by_id["CLS_02"]["reading"]["computed_class"] == "B"
    assert by_id["CLS_02"]["reading"]["code"] == \
        "R2_SAFETY_ZERO_FLOOR_REFUSED"
    assert by_id["CLS_02"]["reading"]["stopped"] is False
    # class A: the drift records, the session continues
    assert by_id["CLS_03"]["reading"]["computed_class"] == "A"
    assert by_id["CLS_03"]["reading"]["presence_floor"] == PHI_INV
    # the class-C deep floor φ⁻³
    assert by_id["CLS_05"]["reading"]["deep_floor"] == VOID_GUARD
    assert by_id["CLS_05"]["phi_anchor"] == "void_guard"
    # the ladder's ordering
    assert by_id["CLS_12"]["reading"]["ladder"] == ["C", "B", "A"]


def test_family_c_unit_integration_system_levels():
    """UNIT = a lane's reading floor-bound at φ⁻¹; INTEGRATION = the stage
    hand-offs; SYSTEM = the session-proof bundle (one receipt, all hashed)."""
    from battery.corporate.families import family_c_software as fam

    rows = [r for r in fam.build_rows() if r["group"] == "levels"]
    assert len(rows) == GROUP_SIZES["levels"]
    by_id = {r["id"]: r for r in rows}
    # the unit readings are floored at φ⁻¹
    for rid in ("LEV_01", "LEV_02", "LEV_03", "LEV_04"):
        assert by_id[rid]["reading"]["phi_floor"] == PHI_INV, rid
    assert by_id["LEV_01"]["reading"]["reading"] >= PHI_INV
    assert by_id["LEV_03"]["reading"]["amplitude"] == pytest.approx(PHI_INV)
    assert by_id["LEV_04"]["reading"]["birth_c"] == pytest.approx(PHI_INV)
    # the integration hand-offs ride the bundle
    for rid in ("LEV_05", "LEV_06", "LEV_07", "LEV_08", "LEV_09"):
        assert by_id[rid]["reading"]["in_bundle"] is True, rid
    assert by_id["LEV_08"]["reading"]["stale_map_code"] == \
        "R2_MAP_STALE_REFUSED"
    assert by_id["LEV_09"]["reading"]["verification_verdict"] == "VERIFIED"
    assert by_id["LEV_09"]["conversion_kind"] == "gamma"
    # the system bundle
    assert by_id["LEV_10"]["reading"]["receipt_kind"] == "session-proof"
    assert by_id["LEV_10"]["reading"]["all_stages_ran"] is True
    assert len(by_id["LEV_11"]["reading"]["stage_hash_keys"]) >= 7
    assert len(by_id["LEV_12"]["reading"]["bundle_sha256"]) == 64


def test_family_c_soup_components_carry_their_risk_control():
    """Each SOUP component carries its risk control (the refusal code / the
    floor / the guard), probed on the face that owns it."""
    from battery.corporate.families import family_c_software as fam

    rows = [r for r in fam.build_rows() if r["group"] == "soup"]
    assert len(rows) == GROUP_SIZES["soup"]
    by_id = {r["id"]: r for r in rows}
    assert by_id["SOUP_01"]["reading"]["code"] == "R2_SAFETY_HOLD_FAIL"
    assert by_id["SOUP_02"]["reading"]["code"] == "R2_MAP_STALE_REFUSED"
    assert by_id["SOUP_03"]["reading"]["code"] == \
        "R2_NANOID_CENSUS_UNBALANCED_REFUSED"
    assert by_id["SOUP_04"]["reading"]["code"] == \
        "R2_CAPTURE_CONTRACT_REFUSED"
    assert by_id["SOUP_05"]["reading"]["code"] == \
        "R2_VOICE_KIND_UNKNOWN_REFUSED"
    assert by_id["SOUP_05"]["reading"]["bare_digits"] is False
    assert by_id["SOUP_06"]["reading"]["code"] == "R2_WATCH_ABSENT_REFUSED"
    assert by_id["SOUP_06"]["reading"]["presence_floor"] == PHI_INV
    assert by_id["SOUP_07"]["reading"]["chain_ok"] is True
    assert by_id["SOUP_07"]["reading"]["tamper_ok"] is False
    assert by_id["SOUP_08"]["reading"]["code"] == \
        "R2_DOCUMENT_SEQ_STALE_REFUSED"
    assert by_id["SOUP_09"]["reading"]["Q_CRIT"] == pytest.approx(PHI_INV)
    assert by_id["SOUP_09"]["conversion_kind"] == "floor"
    assert by_id["SOUP_10"]["conversion_kind"] == "floor"


def test_family_c_usability_use_errors_are_real_refusals():
    """Each IEC 62366-1 use-error path is a REAL refusal with its own code;
    the use specification is the manual (T21)."""
    from battery.corporate.families import family_c_software as fam

    rows = [r for r in fam.build_rows() if r["group"] == "usability"]
    assert len(rows) == GROUP_SIZES["usability"]
    by_id = {r["id"]: r for r in rows}
    # the use specification is the manual
    assert by_id["USE_01"]["reading"]["schema"] == "phibed/manual-view-v1"
    assert by_id["USE_01"]["reading"]["n_sources"] == 3
    assert by_id["USE_01"]["reading"]["sha256"]
    # the UI surface is DERIVED from COMMANDS
    assert by_id["USE_02"]["reading"]["allowed_matches_commands"] is True
    assert by_id["USE_02"]["reading"]["supports_unknown"] is False
    assert by_id["USE_02"]["reading"]["n_commands"] > 0
    # the six use-error scenarios (unknown, empty, cosmic, unbalanced,
    # bad JSON, message cap) each carry a real refusal code
    assert by_id["USE_04"]["reading"]["codes"] == [
        "R2_UNKNOWN_COMMAND_REFUSED", "R2_EMPTY_COMMAND_REFUSED",
        "R2_COSMIC_TIER_REFUSED", "R2_SHLEX_REFUSED",
        "R2_BAD_FRAME_REFUSED", "R2_MESSAGE_TOO_LARGE_REFUSED"]
    # the use-error refusals
    assert by_id["USE_05"]["reading"]["code"] == "R2_UNKNOWN_COMMAND_REFUSED"
    assert by_id["USE_06"]["reading"]["json_code"] == "R2_BAD_FRAME_REFUSED"
    assert by_id["USE_07"]["reading"]["code"] == \
        "R2_MESSAGE_TOO_LARGE_REFUSED"
    assert by_id["USE_08"]["reading"]["code"] == "R2_SHLEX_REFUSED"
    assert by_id["USE_09"]["reading"]["code"] == \
        "R2_VOICE_KIND_UNKNOWN_REFUSED"
    # the summative evaluation computes its verdict
    assert by_id["USE_10"]["conversion_kind"] == "gamma"
    # the tailoring is computed from the failure mode
    assert by_id["USE_11"]["reading"]["classes"] == \
        {"hold_fail": "C", "zero_floor": "B", "drift": "A"}


def test_family_c_cybersecurity_access_integrity_audit_allowlist():
    """IEC 80001-1:2021 — access control, message integrity, audit
    completeness, the COMMANDS-derived allowlist, no-shell/no-pty."""
    from battery.corporate.families import family_c_software as fam

    rows = [r for r in fam.build_rows() if r["group"] == "cybersecurity"]
    assert len(rows) == GROUP_SIZES["cybersecurity"]
    by_id = {r["id"]: r for r in rows}
    # access control
    assert by_id["CYB_06"]["reading"]["token_bad_code"] == "R2_TOKEN_REFUSED"
    assert by_id["CYB_06"]["reading"]["origin_bad_code"] == "R2_ORIGIN_REFUSED"
    assert by_id["CYB_06"]["reading"]["origin_hosts"] == \
        ["127.0.0.1", "localhost"]
    assert by_id["CYB_06"]["reading"]["token_good_query"] is None
    assert by_id["CYB_06"]["reading"]["origin_good"] is None
    # session integrity — ONE CLI per console
    assert by_id["CYB_05"]["reading"]["registry_same_console"] is True
    assert by_id["CYB_05"]["reading"]["registry_different_console"] is True
    # message integrity
    assert by_id["CYB_07"]["reading"]["chain_ok"] is True
    assert by_id["CYB_07"]["reading"]["tamper_ok"] is False
    assert by_id["CYB_07"]["reading"]["quarantine_code"] == \
        "R2_CHAIN_QUARANTINE_REFUSED"
    # audit completeness — the CLI's own `ledger --verify`
    assert by_id["CYB_08"]["reading"]["ledger_command"] == "ledger --verify"
    assert by_id["CYB_08"]["reading"]["ledger_ok"] is True
    assert by_id["CYB_08"]["reading"]["ledger_genesis_ok"] is True
    assert by_id["CYB_08"]["reading"]["append_only_prefix"] is True
    assert by_id["CYB_08"]["reading"]["chain_grew"] is True
    # the COMMANDS-derived allowlist (never a re-spelled count)
    assert by_id["CYB_09"]["reading"]["allowed_matches_commands"] is True
    assert by_id["CYB_09"]["reading"]["bridge_allowed_matches"] is True
    assert by_id["CYB_09"]["reading"]["supports_unknown"] is False
    assert by_id["CYB_09"]["reading"]["n_commands"] > 0
    # no-shell / no-pty
    assert by_id["CYB_10"]["reading"]["forbidden_hits"] == []
    assert by_id["CYB_10"]["reading"]["module_attrs"] == []


# -- the convention's hard checks --------------------------------------------
def test_family_c_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator (never
    silently passed)."""
    from battery.corporate.families import family_c_software as fam

    clause = fam._clause("IEC 62304:2006+AMD1:2015", "§4.3",
                         "the criterion", "the source")
    bad = fam._row("C_BAD", "safety_classes", "a zero-anchor row", clause,
                   "a conversion", "an artifact", {},
                   fam.A("C_BAD", 0, 0, True, "a conventional zero-assertion"),
                   "floor", "")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = fam._row("C_GOOD", "safety_classes", "a φ-anchor row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("C_GOOD", "φ⁻¹", PHI_INV, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([good])   # no raise


def test_family_c_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is REFUSED
    by the validator — the φ conversion must be explicit."""
    from battery.corporate.families import family_c_software as fam

    clause = fam._clause("IEC 62304:2006+AMD1:2015", "§4.3",
                         "the criterion", "the source")
    zero = fam._row("C_ZERO", "safety_classes", "a zero-assertion row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("C_ZERO", 0, 0, True, "a conventional zero-assertion"),
                    "floor", "phi_inv")
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    # a boolean expected is not a numeric zero-assertion (it is a grammar bit)
    flag = fam._row("C_FLAG", "safety_classes", "a boolean row", clause,
                    "a conversion", "an artifact", {},
                    fam.A("C_FLAG", False, False, True, "the detail"),
                    "floor", "phi_inv")
    fam._validate_rows([flag])   # no raise


def test_family_c_validate_rows_refuses_a_tampered_verdict():
    """A row whose verdict disagrees with its own assertion is REFUSED by the
    validator — the verdict must be COMPUTED, never hardcoded."""
    from battery.corporate.families import family_c_software as fam

    clause = fam._clause("IEC 62304:2006+AMD1:2015", "§4.3",
                         "the criterion", "the source")
    passing = fam._row("C_TAMPER", "safety_classes", "a tampered row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("C_TAMPER", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"
    passing["verdict"] = "FAIL"          # disagree with the passing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([passing])
    failing = fam._row("C_TAMPER2", "safety_classes", "a tampered row 2",
                       clause, "a conversion", "an artifact", {},
                       fam.A("C_TAMPER2", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    failing["verdict"] = "PASS"          # disagree with the failing assertion
    with pytest.raises(ValueError):
        fam._validate_rows([failing])


def test_family_c_the_result_json_is_written_by_the_runner(tmp_path,
                                                           monkeypatch):
    """The runner writes ``family_c.json`` — to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/family_c.json``: that file is the MASTER-args acceptance
    evidence, and a default-inputs pytest run would silently rebind it to the
    S1 sample.  The test points ``_common.RESULTS_DIR`` at ``tmp_path`` and
    then asserts the committed artifact's bytes are UNCHANGED and that its
    bound carrier names the MASTER (read from ``gen/PHI_ONE_MANIFEST.json``,
    never a literal).
    """
    import json
    import sys

    from battery.corporate.families import family_c_software as fam
    from battery.run_battery import run_family_c_battery

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "family_c.json")
    before = committed.read_bytes() if committed.exists() else None
    # ``write_result`` reads ``RESULTS_DIR`` from its OWN module globals; the
    # battery's ``_common`` is imported BOTH as the top-level ``_common`` and
    # as ``battery._common``, so pin every instance that exists.
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = run_family_c_battery()
    assert result["pass"] is True
    written = tmp_path / "family_c.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "family_c"
    assert on_disk["outputs"]["n_tests"] == 55
    assert on_disk["outputs"]["n_pass"] == 55
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence, not an S1 run's.  Compare against the MASTER
    # manifest's declared PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed family_c.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    # Its test count and row ids must equal the module's own — a stale file
    # (an older shape, a dropped/renamed row) FAILS here, never passes silent.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        f"the committed family_c.json carries "
        f"{committed_doc['outputs']['n_tests']} tests, not fam.N_TESTS = "
        f"{fam.N_TESTS} — the artifact is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed family_c.json's row ids do not match build_rows() — "
        "the artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["chain"]["refusal_input_sha256"]
    assert bound == master_sha, (
        f"the committed family_c.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes construct PhibedCLI "
        f"with no --wav, so they bind DEFAULT_WAV (wave/PHI_ONE_MASTER.wav) "
        f"regardless of the runner's --wav; regenerate the artifact by running "
        f"the battery runner")
    bound_orch = committed_doc["outputs"]["orchestrator"]["receipt_input_sha256"]
    assert bound_orch == master_sha, (
        f"the committed family_c.json's session-proof receipt is bound to "
        f"{bound_orch[:16]}…, not the MASTER carrier {master_sha[:16]}…")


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
    columns = None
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
            columns = {name: i for i, name in enumerate(cells)}
            continue
        if columns is None or not cells:
            continue
        if set(cells[0]) <= set("-:"):
            continue
        idx = columns.get("Test")
        if idx is None or idx >= len(cells):
            continue
        if cells[idx].startswith(prefixes):
            rows.append({name: (cells[i] if i < len(cells) else "")
                         for name, i in columns.items()})
    return rows


def test_family_c_conversions_md_agrees_with_the_code():
    """The claim map (CONVERSIONS.md) agrees with the module's own rows.

    Every row of the family's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import family_c_software as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(r.get("Test"), len(r)) for r in table if len(r) != 5]
    assert not malformed, (
        f"CONVERSIONS.md's family C table has malformed rows (id, cell "
        f"count): {malformed}")
    assert len(table) == len(rows), (
        f"CONVERSIONS.md carries {len(table)} family C rows but build_rows() "
        f"carries {len(rows)}")
    table_ids = [r["Test"] for r in table]
    assert set(table_ids) == set(by_id), (
        f"CONVERSIONS.md / build_rows() id mismatch: "
        f"table-only={sorted(set(table_ids) - set(by_id))}, "
        f"code-only={sorted(set(by_id) - set(table_ids))}")
    for cell in table:
        test_id = cell["Test"]
        clause_cell = cell["External clause"]
        conversion_cell = cell["φ conversion"]
        proving = cell["Proving test"]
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
