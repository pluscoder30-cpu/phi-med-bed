# -*- coding: utf-8 -*-
"""Q1 — the corporate battery, expanded: the proving tests.

The convention this file pins (docs/2026-12-02-BATTERY-EXPANSION-PLAN.md §1 +
§7 quota 1):

  * the battery carries EXACTLY 500 tests in ten sub-groups (50 each);
  * every test's verdict is COMPUTED from the actual result (never a
    hardcoded pass);
  * every test asserts a φ conversion EXPLICITLY — a floor value (φ⁻¹ / φ⁻³),
    a within-γ band (γ = 0.0118 toward C_TARGET = 0.95), a positive count /
    level bound, or a refusal code (``R2_*``) — a conventional zero-assertion
    is a fail.

EVERY assertion runs against the build's OWN computed parts (the eight
corporate modules, the atlas address book, the nanobot registry, the seed
recursion, the rehearsal lane, the receipt chain, the MASTER carrier).  The
conversion is [PREDICTED]; the external clauses are the CLAIM MAP,
[DECLARED] — never sold as validated.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD

#: The sub-group sizes (the plan's §7 quota 1).
GROUP_SIZES = {
    "allowlist_surface": 50,
    "bom_cost_ledger": 50,
    "budget_energy_receipts": 50,
    "exposure_caps": 50,
    "fork_change_records": 50,
    "leakage_netlists": 50,
    "q_threshold_guards": 50,
    "spectral_compliance": 50,
    "corporate_parity": 50,
    "refusal_wall_receipts": 50,
}

#: The row-id prefixes (the claim-map drift guard's selector).
ROW_PREFIXES = ("Q1_ALLOW_", "Q1_BOM_", "Q1_BUD_", "Q1_EXP_", "Q1_FORK_",
                "Q1_LEAK_", "Q1_Q_", "Q1_SPEC_", "Q1_PAR_", "Q1_REF_")

#: The fragment this battery's claim map lives in (the I/J spine owns
#: CONVERSIONS.md; Q1 writes its own fragment).
FRAGMENT = Path(__file__).resolve().parents[1] / "_q1_conversions.md"


@pytest.fixture
def _fork_probe_cache_isolation():
    """Clear the Q1 fork probe's lru_cache around the parity test.

    The parity test points ``_common.RESULTS_DIR`` at ``tmp_path``.  The fork
    probe's ``a12_pass`` reads the estate's controlled records (now via
    ``BATTERY_DIR``, never the redirected ``RESULTS_DIR``), and its lru_cache
    would otherwise pin whatever the probe saw under the redirect.  Clearing
    before and after keeps the probe's result from leaking across tests, so
    the suite is order-independent.
    """
    from battery.corporate.families import q1_corporate as fam

    fam._fork_probe.cache_clear()
    yield
    fam._fork_probe.cache_clear()


# -- the RED convention ------------------------------------------------------
def test_q1_carries_five_hundred_converted_tests():
    """The module exists and carries the 500 converted tests."""
    from battery.corporate.families import q1_corporate as fam

    rows = fam.build_rows()
    assert len(rows) == fam.N_TESTS == 500
    counts: dict = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    assert counts == GROUP_SIZES


def test_q1_every_row_asserts_a_phi_conversion_explicitly():
    """Every row carries an explicit φ anchor (floor / gamma / positive /
    refusal)."""
    from battery.corporate.families import q1_corporate as fam

    for row in fam.build_rows():
        assert row["conversion_kind"] in fam.CONVERSION_KINDS, row
        assert row["phi_anchor"] in fam.PHI_ANCHORS, row


# -- the constants (the corrected anchors, no drift) --------------------------
def test_q1_the_constants_are_exact():
    """The battery's constants are the corrected anchors (MAP.md R2)."""
    from battery.corporate.families import q1_corporate as fam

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
def test_q1_the_verdict_follows_the_assertion():
    """A row whose assertion fails carries a FAIL verdict (never a silent
    pass); a row whose assertion passes carries PASS."""
    from battery.corporate.families import q1_corporate as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    failing = fam._row("Q1_X", "allowlist_surface", "a failing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("Q1_X", "PASS", "FAIL", False, "the detail"),
                       "floor", "phi_inv")
    assert failing["verdict"] == "FAIL"
    passing = fam._row("Q1_Y", "allowlist_surface", "a passing row", clause,
                       "a conversion", "an artifact", {},
                       fam.A("Q1_Y", "PASS", "PASS", True, "the detail"),
                       "floor", "phi_inv")
    assert passing["verdict"] == "PASS"


def test_q1_no_conventional_zero_assertion():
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
    from battery.corporate.families import q1_corporate as fam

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


def test_q1_every_row_carries_the_three_verdict_codes():
    """Every row: the clause [DECLARED] + the conversion [PREDICTED] + the
    probe [VERIFIED] (the honesty invariant)."""
    from battery.corporate.families import q1_corporate as fam

    for row in fam.build_rows():
        assert row["verdict_code"] == "[DECLARED]", row
        assert row["conversion_verdict"] == "[PREDICTED]", row
        assert row["probe_verdict"] == "[VERIFIED]", row
    data = fam.run()
    counts = data["outputs"]["verdict_code_counts"]
    assert counts == {"[DECLARED]": 500, "[PREDICTED]": 500,
                      "[VERIFIED]": 500}, counts


def test_q1_all_five_hundred_rows_pass_against_the_real_artifacts():
    """The battery runs green against the build's own artifacts."""
    from battery.corporate.families import q1_corporate as fam

    data = fam.run()
    assert data["pass"] is True, [r for r in data["rows"]
                                  if r["verdict"] != "PASS"]
    assert data["outputs"]["n_pass"] == data["outputs"]["n_tests"] == 500
    assert data["outputs"]["group_counts"] == GROUP_SIZES
    for row in data["rows"]:
        assert row["verdict"] == ("PASS" if row["assertion"]["pass"]
                                  else "FAIL"), row


# -- the sub-groups ----------------------------------------------------------
def test_q1_allowlist_surface_drives_the_real_guard():
    """The allowlist sub-group drives the real guard: the certified-module
    surface, the frame partition, the computed power density, the bitmask."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "allowlist_surface"]
    assert len(rows) == GROUP_SIZES["allowlist_surface"]
    probe = fam._allowlist_probe()
    assert probe["n_certified"] == 2
    assert probe["n_transmitters"] == 0
    assert len(probe["cases"]) == 10
    for case in probe["cases"]:
        assert case["n_allowed"] + case["n_refused"] == case["n_frames"]
        assert case["power_density"] == pytest.approx(
            case["expected_power_density"])
    # the boundary rows read the φ-ground
    boundary = [r for r in rows if r["reading"].get("floored") == PHI_INV]
    assert boundary, "the allowlist sub-group carries a φ-ground boundary"


def test_q1_bom_ledger_is_the_zero_marginal_cost_proof():
    """The BOM sub-group drives the real ledger: the $0 marginal cost, the
    proving-test cross-check, the complete register."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "bom_cost_ledger"]
    assert len(rows) == GROUP_SIZES["bom_cost_ledger"]
    probe = fam._bom_probe()
    assert probe["marginal_cost_usd"] == 0.0
    assert probe["n_items"] == 9
    assert probe["n_found"] == probe["n_keys"] == probe["n_pass"]
    assert probe["all_pass"] is True


def test_q1_budget_receipts_are_sealed_and_master_bound():
    """The budget sub-group drives the real D-cap + the WAV-bound receipt."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "budget_energy_receipts"]
    assert len(rows) == GROUP_SIZES["budget_energy_receipts"]
    probe = fam._budget_probe()
    assert probe["receipt_ok"] is True
    assert probe["d_kappa1"] <= probe["d_cap"]
    assert probe["d_low_cvac"] > probe["d_cap"]
    assert probe["pbm_band"][0] <= probe["fluence_j_cm2"] <= probe["pbm_band"][1]
    master = fam._master_probe()
    assert master["binds_master"] is True


def test_q1_exposure_caps_are_the_canonical_table():
    """The exposure sub-group drives the canonical 190/250 µT table + the
    100 µT ripple row + the playback-gain envelope."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "exposure_caps"]
    assert len(rows) == GROUP_SIZES["exposure_caps"]
    probe = fam._exposure_probe()
    assert probe["mode_default"] == 190.0
    assert probe["mode_supervised"] == 250.0
    assert probe["ripple_50hz"] == 100.0
    assert probe["playback_gain"]["default"] <= 0.5
    assert probe["playback_gain"]["supervised"] <= 1.0
    assert probe["a5_pass"] is True and probe["a19_pass"] is True


def test_q1_fork_records_are_the_real_faces():
    """The fork sub-group drives the real content/SaMD fork, the SOUP list,
    the ML-import scan, and the QMS records."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "fork_change_records"]
    assert len(rows) == GROUP_SIZES["fork_change_records"]
    probe = fam._fork_probe()
    assert probe["fork"]["apparatus_classification_claimed"] is False
    assert probe["n_offenders"] == 0
    assert probe["n_soup"] >= 1
    assert probe["n_records"] >= 1
    assert all((probe[k] for k in
                ("a10_pass", "a11_pass", "a12_pass", "a13_pass", "a14_pass",
                 "a15_pass", "a17_pass")))


def test_q1_leakage_netlists_are_floor_bound():
    """The leakage sub-group drives the real netlist: I_leak <= 1 µA, a 10x
    CF margin, the PE continuity, the wave-mode absent path."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "leakage_netlists"]
    assert len(rows) == GROUP_SIZES["leakage_netlists"]
    probe = fam._leakage_probe()
    assert len(probe["cases"]) == 10
    for case in probe["cases"]:
        assert case["i_leak_ua"] <= case["bound_ua"]
        assert case["margin_x"] >= 10.0
        assert case["galvanic_path"] is False
    assert probe["pe_ohm"] <= probe["pe_limit_ohm"]
    assert probe["wave_mode"]["patient_electrical_node"] is False
    assert probe["a1_pass"] is True and probe["a18_pass"] is True


def test_q1_q_guards_are_strict():
    """The q sub-group drives the real Law-242 compiler gate: q < φ⁻¹ passes,
    q >= φ⁻¹ is REFUSED; the gate order is pinned."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "q_threshold_guards"]
    assert len(rows) == GROUP_SIZES["q_threshold_guards"]
    probe = fam._q_probe()
    assert probe["q_crit"] == PHI_INV
    assert probe["gate_order"] == ["q_guard", "cap", "D_cap", "duty", "serve"]
    assert all(c["refused"] == c["expected_refused"] for c in probe["cases"])
    assert probe["a7_pass"] is True


def test_q1_spectral_carriers_are_the_exact_ladder():
    """The spectral sub-group drives the real ladder: the carriers are
    within-γ of 528·φⁿ, below the Nyquist, within the skirt/OOB envelope."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "spectral_compliance"]
    assert len(rows) == GROUP_SIZES["spectral_compliance"]
    probe = fam._spectral_probe()
    assert len(probe["carriers"]) == 10
    assert probe["highest_carrier_hz"] == pytest.approx(40134.946166)
    for carrier in probe["carriers"]:
        assert carrier["rel_dev"] <= GAMMA
        assert carrier["below_nyquist"] is True
    assert probe["max_skirt_db"] <= probe["skirt_bound_db"]
    assert probe["max_oob_db"] <= probe["oob_bound_db"]
    assert probe["a2_pass"] is True and probe["a6_pass"] is True
    assert probe["a21_pass"] is True


def test_q1_parity_rows_name_real_replacements():
    """The parity sub-group drives the real software-replaces-hardware rows +
    the BOM ledger: every retired function names a replacement + a proving
    test."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows() if r["group"] == "corporate_parity"]
    assert len(rows) == GROUP_SIZES["corporate_parity"]
    probe = fam._parity_probe()
    assert probe["n_sw_rows"] == 18
    assert probe["n_bom_items"] == 8
    for row in probe["sw_rows"]:
        assert row["replaced_by"]
        assert row["proving_tests"]


def test_q1_refusal_wall_speaks_sealed_codes():
    """The refusal sub-group drives the real refusal faces: each refuses with
    a sealed R2_* code + a spoken reason + a φ floor."""
    from battery.corporate.families import q1_corporate as fam

    rows = [r for r in fam.build_rows()
            if r["group"] == "refusal_wall_receipts"]
    assert len(rows) == GROUP_SIZES["refusal_wall_receipts"]
    probe = fam._refusal_probe()
    assert len(probe["cases"]) == 10
    for case in probe["cases"]:
        assert case["refused"] is True
        assert case["code"] == case["expected_code"]
        assert case["code"].startswith("R2_")
        assert case["reason"]
        assert case["floor"] >= PHI_INV
    spoken = {r["phi_anchor"] for r in rows
              if r["conversion_kind"] == "refusal"}
    assert spoken == set(fam.REFUSAL_CODES)


# -- the convention's hard checks --------------------------------------------
def _q1_row(clause, reading=None, assertion=None, kind="floor",
            anchor="phi_inv", group="allowlist_surface", row_id="Q1_BAD"):
    from battery.corporate.families import q1_corporate as fam

    return fam._row(row_id, group, "a test row", clause, "a conversion",
                    "an artifact", reading or {"ground": PHI_INV},
                    assertion or fam.A(row_id, "φ⁻¹", PHI_INV, True,
                                       "the detail"),
                    kind, anchor)


def test_q1_validate_rows_refuses_a_zero_anchor():
    """A row without an explicit φ anchor is REFUSED by the validator."""
    from battery.corporate.families import q1_corporate as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    bad = _q1_row(clause, kind="floor", anchor="")
    with pytest.raises(ValueError):
        fam._validate_rows([bad])
    good = _q1_row(clause, kind="floor", anchor="phi_inv", row_id="Q1_GOOD")
    fam._validate_rows([good])   # no raise


def test_q1_validate_rows_refuses_a_zero_assertion():
    """A row carrying a conventional zero-assertion (expected == 0) is
    REFUSED; a boolean expected is a grammar bit."""
    from battery.corporate.families import q1_corporate as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    zero = _q1_row(clause, assertion=fam.A("Q1_ZERO", 0, 0, True,
                                           "a zero-assertion"))
    with pytest.raises(ValueError):
        fam._validate_rows([zero])
    flag = _q1_row(clause, assertion=fam.A("Q1_FLAG", False, False, True,
                                           "the detail"))
    fam._validate_rows([flag])   # no raise


def test_q1_validate_rows_refuses_a_zero_reading():
    """THE WIDENED GUARD'S RED PROOF: a literal zero in a FIELD READING (or in
    the assertion's actual) is REFUSED; a discrete-count / deviation zero is
    allowed."""
    from battery.corporate.families import q1_corporate as fam

    clause = fam._clause(fam._STD_60601_1, "§8.7 leakage current (normal condition)", "the criterion", "the source")
    reading_zero = _q1_row(
        clause, reading={"floored_reading": 0.0, "c_eff": 0.0},
        assertion=fam.A("Q1_READZERO", "φ⁻¹", {"floored_reading": 0.0},
                         True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([reading_zero])
    actual_zero = _q1_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q1_ACTUALZERO", "φ⁻¹", {"c_eff": 0}, True,
                        "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([actual_zero])
    prose_zero = _q1_row(
        clause, reading={"floored_reading": PHI_INV},
        assertion=fam.A("Q1_PROSEZERO", "the coherence is zero",
                        {"floored_reading": PHI_INV}, True, "the detail"))
    with pytest.raises(ValueError):
        fam._validate_rows([prose_zero])
    # the honest scope: a DISCRETE COUNT zero and an exact-agreement
    # DEVIATION zero are not field readings — no raise.
    count = _q1_row(
        clause, reading={"n_meshes": 0, "rung": 0, "residual": 0.0,
                         "heal_delta": 0.0},
        assertion=fam.A("Q1_COUNT", "the mesh COUNT is 0 (a discrete count)",
                         {"n_meshes": 0, "residual": 0.0}, True,
                         "the detail"))
    fam._validate_rows([count])   # no raise


def test_q1_validate_rows_refuses_an_unregistered_cite():
    """The cite register guard: a fabricated standard / subclause / a
    definitions clause is REFUSED."""
    from battery.corporate.families import q1_corporate as fam

    # an unregistered standard
    unreg_std = _q1_row(fam._clause("ASTM F2150-99:2099",
                                    "§1.1 The fabricated standard",
                                    "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg_std])
    # an unregistered subclause of a registered standard
    unreg = _q1_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                                "§9.9 The fabricated subclause",
                                "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([unreg])
    # a definitions clause (clause 3)
    defs = _q1_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                               "§3.2 The fabricated definitions clause",
                               "the criterion", "the source"))
    with pytest.raises(ValueError):
        fam._validate_rows([defs])
    # a lawful row is accepted
    good = _q1_row(fam._clause("IEC 60601-1:2005+AMD1:2012",
                               "§8.7 leakage current (normal condition)",
                               "the criterion", "the source"),
                   row_id="Q1_CITE_GOOD")
    fam._validate_rows([good])   # no raise


def test_q1_the_result_json_is_written_by_the_runner(
        tmp_path, monkeypatch, _fork_probe_cache_isolation):
    """The result JSON is written to a TEMP results dir here.

    The proving test must NEVER overwrite the committed
    ``battery/results/q1_corporate.json``: that file is the MASTER-args
    acceptance evidence.  The test points every ``_common`` instance's
    ``RESULTS_DIR`` at ``tmp_path``, writes the result, asserts the committed
    artifact's bytes are UNCHANGED, that its bound carrier names the MASTER
    (read from ``gen/PHI_ONE_MANIFEST.json``, never a literal), and that its
    content equals the CURRENT run's.
    """
    import json
    import sys

    from _common import write_result
    from battery.corporate.families import q1_corporate as fam

    committed = (Path(__file__).resolve().parents[3] / "results"
                 / "q1_corporate.json")
    before = committed.read_bytes() if committed.exists() else None
    targets = [m for name, m in list(sys.modules.items())
               if name in ("_common", "battery._common")]
    assert targets, "the battery's _common module was not importable"
    for mod in targets:
        monkeypatch.setattr(mod, "RESULTS_DIR", tmp_path)
    result = fam.run()
    write_result(result["id"], result)
    assert result["pass"] is True
    written = tmp_path / "q1_corporate.json"
    assert written.exists(), written
    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["id"] == "q1_corporate"
    assert on_disk["outputs"]["n_tests"] == 500
    assert on_disk["outputs"]["n_pass"] == 500
    assert on_disk["outputs"]["group_counts"] == GROUP_SIZES
    after = committed.read_bytes() if committed.exists() else None
    assert after == before, "the proving test overwrote the committed result"
    # THE BINDING GUARD: the committed artifact must be the MASTER-args
    # acceptance evidence.  Compare against the MASTER manifest's declared
    # PCM payload hash (never a hardcoded literal).
    assert before is not None, "the committed q1_corporate.json is absent"
    campaign = Path(__file__).resolve().parents[4]
    manifest = json.loads(
        (campaign / "gen" / "PHI_ONE_MANIFEST.json").read_text(encoding="utf-8"))
    master_sha = manifest["pcm_payload_sha256"]
    committed_doc = json.loads(before.decode("utf-8"))
    # THE PARITY GUARD: the committed artifact is the CURRENT code's result.
    assert committed_doc["outputs"]["n_tests"] == fam.N_TESTS, (
        "the committed q1_corporate.json is stale; regenerate it")
    assert ([r["id"] for r in committed_doc["rows"]]
            == [r["id"] for r in fam.build_rows()]), (
        "the committed q1_corporate.json's row ids do not match build_rows() "
        "— the artifact is stale; regenerate it")
    assert (committed_doc["outputs"]["row_verdicts"]
            == result["outputs"]["row_verdicts"]), (
        "the committed q1_corporate.json's row verdicts do not match the "
        "current run — the artifact is stale; regenerate it")
    committed_readings = {r["id"]: r["reading"] for r in committed_doc["rows"]}
    current_readings = {r["id"]: r["reading"] for r in result["rows"]}
    assert committed_readings == current_readings, (
        "the committed q1_corporate.json's row readings do not match the "
        "current run — the artifact is stale; regenerate it")
    # THE FORK-RECORDS PARITY: the controlled-records count is a probe output
    # (the estate's battery/results/*.json), so a stale artifact that still
    # carries the old count is REFUSED here — the staleness can never be
    # masked by the row-id / row-verdict / row-reading comparisons alone.
    assert (committed_doc["outputs"]["probes"]["fork"]["n_records"]
            == result["outputs"]["probes"]["fork"]["n_records"]), (
        "the committed q1_corporate.json's outputs.probes.fork.n_records "
        "does not match the current run — the artifact is stale; regenerate it")
    # THE CENSUS-COUPLING PARITY: the controlled-records count is a literal in
    # TWO static echoes — the claim-map fragment's Q1_FORK_26..30 conversion
    # cells and the committed artifact's own row text.  The module's row text
    # is derived from the probe (``len(records)``), so a future added result
    # JSON changes it; each static echo must equal the computed count, or the
    # text is stale and the coupling is broken.
    n_records = result["outputs"]["probes"]["fork"]["n_records"]
    records_text = f"the records count {n_records} >= 1 (a positive count)"
    fork_ids = {f"Q1_FORK_{n:02d}" for n in range(26, 31)}
    fragment_cells = {cells[0]: cells[2]
                      for cells in _claim_map_rows(ROW_PREFIXES)
                      if cells[0] in fork_ids}
    assert set(fragment_cells) == fork_ids, (
        "the fragment's Q1_FORK_26..30 rows are missing: "
        f"{sorted(fork_ids - set(fragment_cells))}")
    for row_id, cell in fragment_cells.items():
        assert cell == records_text, (
            f"{row_id}: the fragment's records-count literal {cell!r} != the "
            f"computed count's text {records_text!r} — the fragment is stale")
    artifact_cells = {row["id"]: row["phi_conversion"]
                      for row in committed_doc["rows"]
                      if row["id"] in fork_ids}
    assert set(artifact_cells) == fork_ids, (
        "the committed artifact's Q1_FORK_26..30 rows are missing: "
        f"{sorted(fork_ids - set(artifact_cells))}")
    for row_id, cell in artifact_cells.items():
        assert cell == records_text, (
            f"{row_id}: the committed artifact's records-count literal "
            f"{cell!r} != the computed count's text {records_text!r} — the "
            f"artifact is stale; regenerate it")
    bound = committed_doc["outputs"]["bound_input_sha256"]
    assert bound == master_sha, (
        f"the committed q1_corporate.json is bound to {bound[:16]}…, not the "
        f"MASTER carrier {master_sha[:16]}… — the probes bind DEFAULT_WAV "
        f"(wave/PHI_ONE_MASTER.wav); regenerate the artifact")


def test_q1_every_cited_clause_is_in_the_verified_register():
    """The cite register guard: every row's cited §subclause is a VERIFIED
    (standard, subclause) pair, and none is a 'Terms and definitions' clause.
    """
    from battery.corporate.families import q1_corporate as fam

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
    """Parse the battery's claim-map rows out of ``_q1_conversions.md``.

    The table's header is ``| Test | External clause | φ conversion | Replacing
    artifact | Proving test |``.  The parser reads the file, splits each table
    line on the unescaped ``|``, maps the columns BY HEADER NAME (never by
    position), drops the separator, and selects the rows whose Test id carries
    one of the battery's prefixes.  An escaped ``\\|`` inside a cell is
    preserved.
    """
    path = Path(__file__).resolve().parents[1] / "_q1_conversions.md"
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


def test_q1_conversions_md_agrees_with_the_code():
    """The claim map (_q1_conversions.md) agrees with the module's own rows.

    Every row of the battery's table must exist in ``build_rows()`` with the
    same External clause (the designation + the clause), the same φ
    conversion, and a Proving-test column naming a real test function in this
    file.  A mismatch FAILS with the row id named.
    """
    from battery.corporate.families import q1_corporate as fam

    rows = fam.build_rows()
    by_id = {row["id"]: row for row in rows}
    table = _claim_map_rows(ROW_PREFIXES)
    malformed = [(cells[0], len(cells)) for cells in table if len(cells) != 5]
    assert not malformed, (
        f"_q1_conversions.md's Q1 table has malformed rows (id, cell count): "
        f"{malformed}")
    assert len(table) == len(rows), (
        f"_q1_conversions.md carries {len(table)} Q1 rows but build_rows() "
        f"carries {len(rows)}")
    table_ids = [cells[0] for cells in table]
    assert set(table_ids) == set(by_id), (
        f"_q1_conversions.md / build_rows() id mismatch: "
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


def _q1_section(text: str) -> str:
    """The Q1 fragment's register section (the register table's scope)."""
    start = text.index("## THE VERIFIED CITE REGISTER")
    nxt = text.find("\n## ", start + 1)
    return text[start:] if nxt == -1 else text[start:nxt]


def test_q1_the_register_table_matches_the_module():
    """The fragment's VERIFIED cite-register table is the module's own
    register — a drift between the two is a lie in the claim map.

    RED PROOF: mutating a registered subclause in the fragment makes the
    parsed register DISAGREE with the module's ``CITED_CLAUSES``.
    """
    from battery.corporate.families import q1_corporate as fam

    text = FRAGMENT.read_text(encoding="utf-8")
    parsed = _register_table(_q1_section(text))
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
        _q1_section(text).replace("§8.7", "§8.9"))
    assert mutated != parsed, "the register-table guard failed to detect a drift"
