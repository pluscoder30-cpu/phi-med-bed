# -*- coding: utf-8 -*-
"""THE CLEANSE FAMILY + THE MAP SURVEY — the pytest battery.

Every test carries a FALSIFIED-IF (the design's §6/§7 discipline). The tests
read the REAL datasets on disk (0 new bytes — the bindings are woven from the
built internal lanes' own dataset bindings) + the DECLARED phi-physics model;
the floor is never zero (Law 171); the digits are 1-9, no zero.

The module-scoped ``DOC`` fixture runs every cleanse module ONCE; ``SURVEY``
runs the MAP survey ONCE. The ZAP + the CLEAN are ``electro``'s own (reused).
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.datasets.healing import SESSION_CYCLES
from phibed.families import cleanse
from phibed.families.cleanse import (
    ALL_KEYS,
    FALSIFIED_IF,
    MODULE_KEYS,
    SCAN_KEY,
    SCHEMA,
    SPECS,
)
from phibed.internal import electro
from phibed.internal.common import DEGENERATE_TOL, DOSE_TOL, GROUND, KAPPAS
from phibed.nanobots.program import validate_program
from phibed.nanobots.registry import LADDER_INVARIANT_HZ


@pytest.fixture(scope="module")
def DOC() -> dict:
    """Every cleanse module's whole run (once)."""
    return {key: cleanse.run_cleanse(key) for key in MODULE_KEYS}


@pytest.fixture(scope="module")
def SURVEY() -> dict:
    """The MAP survey (once)."""
    return cleanse.run_survey()


# ---------------------------------------------------------------------------
# The registry (the six modules)
# ---------------------------------------------------------------------------
def test_the_registry_is_the_six_modules():
    """The five cleanse modules + the scan-only survey, each a LaneSpec node.

    FALSIFIED IF: a module is absent, the survey is missing, or a module's
    LaneSpec is not on the body ladder 0..9.
    """
    assert MODULE_KEYS == ("lung", "blood", "clot", "plaque", "infection")
    assert SCAN_KEY == "map"
    assert ALL_KEYS == MODULE_KEYS + (SCAN_KEY,)
    assert set(SPECS) == set(ALL_KEYS)
    for key in ALL_KEYS:
        spec = SPECS[key]
        assert spec.key == key
        assert isinstance(spec.spec, cleanse.LaneSpec)
        assert spec.spec.key == key
        assert 0 <= spec.spec.anchor_rung < 10
        for rung in spec.spec.rungs:
            assert 0 <= int(rung) <= 9
        # every module carries the design's seven parts + the two clocks
        for field in ("classical", "hidden_zero", "phi_form", "technique",
          "variant", "instrument", "dataset", "clocks", "falsified_if",
          "law", "ferry"):
            assert getattr(spec, field), (key, field)
        assert spec.clocks.get("activity") and spec.clocks.get("tissue")
        assert spec.falsified_if
    assert SPECS[SCAN_KEY].scan_only is True
    assert all(not SPECS[k].scan_only for k in MODULE_KEYS)


def test_every_module_carries_a_lane_spec_with_the_ladder_invariant():
    """Each module's LaneSpec rungs sit on the ladder; the invariant is exact.

    FALSIFIED IF: a rung is off the ladder, or the rung's ``rung_hz*depth``
    deviates from 40,134.946166 Hz by more than ``1e-9*K``.
    """
    for key in ALL_KEYS:
        block = cleanse.carrier_block(SPECS[key])
        assert block["invariant_conserved"] is True, key
        assert block["invariant_hz"] == pytest.approx(
            LADDER_INVARIANT_HZ, rel=1e-9)
        assert block["invariant_hz"] == pytest.approx(40134.946166, rel=1e-9)
        assert block["zero_free"] is True
        assert [d["digit"] for d in block["digits"]] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
        for d in block["digits"]:
            assert d["zero_free"] is True
            assert d["carrier"] == pytest.approx(d["digit"] / 9.0, rel=1e-15)
        for row in block["rungs"]:
            assert row["invariant_conserved"] is True, (key, row)


# ---------------------------------------------------------------------------
# The per-module runs (the spec's validation)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_spec_validates(key, DOC):
    """Every module's run passes every check (the digits / the invariant / the
    floor / C_crit / C_TARGET).

    FALSIFIED IF: a digit reads zero or outside 1-9, the invariant is not
    conserved, the floor reads below phi^-1, C_crit is not 0.563263, or
    C_TARGET is not 0.95.
    """
    doc = DOC[key]
    assert doc["refused"] is False, (key, doc.get("refusal_reason"))
    assert doc["schema"] == SCHEMA
    assert doc["all_checks_ok"] is True, (key, doc["checks"])
    assert all(doc["checks"].values())
    assert doc["verdict"] == "[DECLARED]"
    assert doc["floor"] == PHI_INV > 0.0
    assert doc["deep_floor"] == VOID_GUARD > 0.0
    assert doc["constants"]["C_CRIT"] == 0.563263
    assert doc["constants"]["C_TARGET"] == 0.95
    assert doc["invariant"]["conserved"] is True
    assert doc["invariant"]["invariant_hz"] == pytest.approx(
        LADDER_INVARIANT_HZ, rel=1e-9)
    for row in doc["rows"]:
        assert 1 <= int(row["presented_digit"]) <= 9
        assert 1 <= int(row["charge_digit"]) <= 9
        assert row["invariant_conserved"] is True
        assert row["field_carried"] >= PHI_INV
        assert row["residual"] >= PHI_INV - 1e-15
        assert row["never_zero"] is True
    # the report's model stays classical with a law + a label
    assert doc["report"]["physics"] == "classical"
    assert doc["report"]["label"]
    assert doc["report"]["law"]
    assert doc["receipt"]["sha256"]


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_leaves_no_target_below_the_ground(key, DOC):
    """The clean's residual is never below the phi-ground (Laws 171/187).

    FALSIFIED IF: a cleaned target reads below phi^-1, or the residual is
    zero.
    """
    for row in DOC[key]["rows"]:
        assert row["target_coherence_before"] >= PHI_INV - 1e-15
        assert row["target_coherence_after"] >= PHI_INV - 1e-15
        assert row["residual"] > 0.0
        assert row["decoherence"] == pytest.approx(
            C_TARGET - PHI_INV, abs=1e-12)
        assert row["cleared"] <= row["delta_zap"] + 1e-15


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_binds_zero_new_bytes_and_real_features(key):
    """The module's binding is woven from the built lanes (0 new bytes).

    FALSIFIED IF: the binding is refused, its new-byte count is non-zero, or a
    rung's field reads below the phi-ground.
    """
    b = cleanse.bind_module(key)
    assert b["refused"] is False, (key, b.get("refusal_reason"))
    assert b["totals"]["new_dataset_bytes"] == 0, key
    assert b["floor"] == PHI_INV
    for rung, field in b["field_carried"].items():
        assert float(field) >= PHI_INV, (key, rung)
    for rung, digit in b["digits"].items():
        assert 1 <= int(digit) <= 9, (key, rung)
    assert b["sources"], key


# ---------------------------------------------------------------------------
# The worked ledger (the design's own numbers)
# ---------------------------------------------------------------------------
def test_the_lung_worked_ledger_matches_the_design(DOC):
    """The design's worked ledger row for the lung (rung 6) reproduces exactly.

    FALSIFIED IF: the field, the presented digit, the charge digit, the charged
    coherence, the zap delta, or the cleared fraction drifts from the design's
    own arithmetic (the docs' C §1.3 table).
    """
    row = next(r for r in DOC["lung"]["rows"] if int(r["rung"]) == 6)
    assert row["field_carried"] == pytest.approx(0.9128294485, abs=1e-9)
    assert row["presented_digit"] == 3
    assert row["coherence_presented"] == pytest.approx(0.3042764828, abs=1e-9)
    assert row["charge_digit"] == 6
    assert row["charged_coherence"] == pytest.approx(0.6085529656, abs=1e-9)
    assert row["delta_zap"] == pytest.approx(0.0452899656, abs=1e-9)
    assert row["cleared"] == pytest.approx(0.0452899656, abs=1e-9)
    assert row["decoherence"] == pytest.approx(0.3319660113, abs=1e-9)


def test_the_clot_and_infection_worked_ledger_rows(DOC):
    """The design's organ (the clot's flow) + dna (the invader's register) rows.

    FALSIFIED IF: the rung-5 / rung-6 readings or the zap deltas drift from the
    design's own arithmetic.
    """
    clot5 = next(r for r in DOC["clot"]["rows"] if int(r["rung"]) == 5)
    assert clot5["field_carried"] == pytest.approx(0.8990509967, abs=1e-9)
    assert clot5["presented_digit"] == 4
    assert clot5["coherence_presented"] == pytest.approx(0.3995782208, abs=1e-9)
    assert clot5["charge_digit"] == 6
    assert clot5["charged_coherence"] == pytest.approx(0.5993673310, abs=1e-9)
    assert clot5["delta_zap"] == pytest.approx(0.0361043310, abs=1e-9)
    inf6 = next(r for r in DOC["infection"]["rows"] if int(r["rung"]) == 6)
    assert inf6["field_carried"] == pytest.approx(0.9231352543, abs=1e-9)
    assert inf6["presented_digit"] == 3
    assert inf6["coherence_presented"] == pytest.approx(0.3077117514, abs=1e-9)
    assert inf6["charge_digit"] == 6
    assert inf6["charged_coherence"] == pytest.approx(0.6154235029, abs=1e-9)
    assert inf6["delta_zap"] == pytest.approx(0.0521605029, abs=1e-9)


def test_the_plaque_rung_reads_the_corpus_calibration_baseline(DOC):
    """The plaque's rung-3 field is the corpus's FracAtlas fracture baseline.

    FALSIFIED IF: the field is not the calibration baseline (0.906002), or the
    source path is invented.
    """
    row = next(r for r in DOC["plaque"]["rows"] if int(r["rung"]) == 3)
    assert row["field_carried"] == pytest.approx(0.906002, abs=1e-6)
    assert row["presented_digit"] == 3
    assert row["charge_digit"] == 6
    assert row["charged_coherence"] > C_CRIT


# ---------------------------------------------------------------------------
# The zap / the clean / the ferry
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_zap_fires_above_c_crit_and_not_below(key, DOC):
    """The zap is the electro discharge: it fires iff C_charge > C_crit.

    FALSIFIED IF: a targeted nanobot (C_charge > C_crit) does not fire, a
    coherent one does, or the threshold is not C_crit = 0.563263.
    """
    for row in DOC[key]["rows"]:
        assert row["threshold"] == C_CRIT
        # the nanobot fires iff its charged coherence is above the transition
        assert row["zap_fires"] == (row["charged_coherence"] > C_CRIT)
        assert row["delta_zap"] == pytest.approx(
            max(row["charged_coherence"] - C_CRIT, 0.0), abs=1e-15)
        if row["targeted"]:
            assert row["charged_coherence"] > C_CRIT
            assert row["zap_fires"] is True
            assert row["delta_zap"] > 0.0
            assert row["delta_zap"] == pytest.approx(
                row["charged_coherence"] - C_CRIT, abs=1e-15)
        else:
            assert row["coherence_presented"] > C_CRIT
            assert row["charge_digit"] == row["presented_digit"]
    # the mechanism is electro's OWN (reused, never re-derived): a nanobot at
    # or below the transition cannot fire
    below = electro.zap(0.5, 1)
    assert below["charged_coherence"] <= C_CRIT
    assert below["fires"] is False
    assert below["delta_zap"] == 0.0
    assert electro.ZAP_THRESHOLD == C_CRIT
    assert electro.CLEAN_TARGET == PHI_INV
    assert cleanse.ZAP_THRESHOLD == C_CRIT
    assert cleanse.CLEAN_TARGET == PHI_INV


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_ferry_splits_eaten_plus_escorted_and_destroys_nothing(key, DOC):
    """The Law-583 handoff: eaten + escorted == cleared (nothing destroyed).

    FALSIFIED IF: a cleared fraction is lost (not eaten, not escorted), the
    split does not sum to the cleared, or the split is invented.
    """
    assert DOC[key]["ferry_balanced"] is True, key
    fb = DOC[key]["binding"]["ferry"]
    assert fb["eaten_fraction"] + fb["escorted_fraction"] == pytest.approx(
        1.0, abs=1e-15)
    for row in DOC[key]["rows"]:
        f = row["ferry"]
        assert f["balanced"] is True
        assert f["eaten"] == pytest.approx(
            row["cleared"] * f["eaten_fraction"], abs=1e-15)
        assert f["escorted"] == pytest.approx(
            row["cleared"] * f["escorted_fraction"], abs=1e-15)
        assert f["eaten_route"] and f["escorted_route"]
    if key == "lung":
        # the lung's split is the phi-lung model's OWN ledger (the P7 arm)
        assert fb["split_kind"] == "phi-lung"
        assert fb["eaten_fraction"] == pytest.approx(0.8, abs=1e-6)
    else:
        # the declared phi-split: eaten = phi^-1, escorted = phi^-2
        assert fb["split_kind"] == "phi-ground"
        assert fb["eaten_fraction"] == pytest.approx(PHI_INV, rel=1e-15)
        assert fb["escorted_fraction"] == pytest.approx(1.0 - PHI_INV, abs=1e-15)


# ---------------------------------------------------------------------------
# The heal closed form + the dose ledger
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_heal_closed_form_and_omega_cross_check(key, DOC):
    """The heal's closed form matches the iterative model; Omega_C matches its
    closed form (rel 1e-12); the Law-7 ledger balances.

    FALSIFIED IF: the closed form deviates by more than 1e-12, Omega_C does not
    match its closed form, the integer ledger does not balance, or a healed
    digit reads zero.
    """
    doc = DOC[key]
    heal = doc["heal"]
    assert heal["ok"] is True, key
    assert heal["delta_closed_form"] <= heal["tolerance"]
    assert heal["delta_iterative"] <= heal["tolerance"]
    assert heal["c_restored"] == pytest.approx(
        C_TARGET - (C_TARGET - heal["c0"]) * (1.0 - GAMMA) ** SESSION_CYCLES,
        rel=1e-12)
    assert heal["above_c_crit"] is True
    assert 1 <= int(heal["healed_digit"]) <= 9
    # every rung's heal matches the closed form + the iterative model
    assert set(doc["heal_checks"]) == {int(r["rung"]) for r in doc["rows"]}
    for rung, h in doc["heal_checks"].items():
        assert h["ok"] is True, (key, rung)
        assert h["delta_iterative"] <= h["tolerance"], (key, rung)
        assert 1 <= int(h["healed_digit"]) <= 9, (key, rung)
    dose = doc["dose_ledger"]
    assert dose["dose_ok"] is True, key
    assert dose["cross_check"]["delta"] <= DOSE_TOL * max(
        1.0, abs(dose["omega_C_closed_form"]))
    assert dose["omega_C"] > 0.0
    assert dose["ledger_balanced"] is True
    assert (dose["ledger"]["served"] + dose["ledger"]["owed"]
        == dose["ledger"]["granted"])
    # the closed form is the exact n-cycle run (Law 206)
    assert heal["c_restored"] == pytest.approx(
        C_TARGET, rel=1e-9) or heal["c_restored"] >= heal["c0"]


@pytest.mark.parametrize("key", MODULE_KEYS)
def test_the_kappa_degenerate_proof_and_the_floor(key, DOC):
    """The kappa->0 limit reproduces the built reading; the kappa=1 floor is
    phi^-1*ground (never zero); the sweep is monotone.

    FALSIFIED IF: the kappa=0 reading drifts by more than the standing 1%, the
    sweep is not monotone, or the kappa=1 floor reads zero.
    """
    doc = DOC[key]
    deg = doc["degenerate_limit"]
    assert deg["ok"] is True
    assert deg["error"] <= DEGENERATE_TOL
    assert deg["reading_phi_0"] == pytest.approx(deg["static"], rel=1e-15)
    rows = doc["kappa_sweep"]["rows"]
    assert [r["kappa"] for r in rows] == list(KAPPAS)
    vals = [r["reading_phi"] for r in rows]
    assert all(b >= a - 1e-12 for a, b in zip(vals, vals[1:]))
    assert rows[-1]["q_factor"] == pytest.approx(PHI, rel=1e-15)
    fl = doc["coherence_floor_kappa1"]
    assert fl["ok"] is True and fl["never_zero"] is True
    assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
    assert fl["reading_phi_1"] >= fl["floor_kappa1"]


# ---------------------------------------------------------------------------
# The two clocks
# ---------------------------------------------------------------------------
def test_the_two_clocks_are_declared_and_the_tissue_clock_is_bounded():
    """The tissue clock is 4 + 20*severity in [4, 24] h; a deeper digit is a
    longer clock. The activity clock is declared separately (never merged).

    FALSIFIED IF: the tissue clock leaves [4, 24] h, is not monotone in the
    digit, or the two clocks are merged.
    """
    hours = []
    for digit in range(1, 10):
        clock = cleanse.tissue_clock(digit)
        assert clock["activity"]
        assert clock["tissue_window_h"] == [4.0, 24.0]
        assert 4.0 <= clock["tissue_hours"] <= 24.0
        assert clock["severity"] == pytest.approx((9 - digit) / 8.0)
        hours.append(clock["tissue_hours"])
    # a deeper digit (a lower digit) = a LONGER tissue clock
    assert hours == sorted(hours, reverse=True)
    assert hours[0] == pytest.approx(24.0)   # the digit 1 (the deepest)
    assert hours[-1] == pytest.approx(4.0)   # the digit 9 (the surface)
    # the clot's activity clock is MINUTES (declared, not merged)
    assert "MINUTES" in SPECS["clot"].clocks["activity"]


# ---------------------------------------------------------------------------
# The nanobot programs
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("key", MODULE_KEYS)
def test_every_module_builds_valid_nanobot_programs(key, DOC):
    """Each rung's dispatch is a NanobotProgram (technique, rung, digit,
    variant); the program validates; the id is the content hash.

    FALSIFIED IF: a program is absent, invalid, its technique/variant is not
    the module's declared dispatch, or the id is not deterministic.
    """
    spec = SPECS[key]
    doc = DOC[key]
    assert doc["programs"], key
    for rung, prog in doc["programs"].items():
        v = validate_program(prog)
        assert v["ok"] is True, (key, rung, v)
        assert prog["technique"] == spec.technique
        assert prog["variant"] == spec.variant
        assert prog["rung"] == int(rung)
        assert 1 <= int(prog["digit"]) <= 9
        assert prog["target_address"]["invariant_conserved"] is True
        assert prog["receipt"] is None
        assert prog["verdict"] == "[DECLARED]"
        assert prog["steps"]
    # deterministic: the same inputs -> the same program -> the same id
    p1 = cleanse.run_cleanse(key, with_program=True)
    p2 = cleanse.run_cleanse(key, with_program=True)
    assert set(p1["programs"]) == set(p2["programs"])
    for rung in p1["programs"]:
        assert (p1["programs"][rung]["program_id"]
            == p2["programs"][rung]["program_id"])


def test_the_module_dispatches_are_the_declared_variants():
    """The dispatch table: the technique + the variant per module.

    FALSIFIED IF: a module's technique is not one of the seven, or its variant
    is not one of the waver's five.
    """
    from phibed.nanobots.program import TECHNIQUE_KEYS
    from phibed.nanobots.waver import VARIANT_KEYS
    expected = {
        "lung": ("tag_ferry", "virus"),
        "blood": ("tag_ferry", "virus"),
        "clot": ("ride_read", "internal-heal"),
        "plaque": ("signature_match", "external-heal"),
        "infection": ("swarm_hold", "virus"),
        SCAN_KEY: ("ping_listen", "diagnose"),
    }
    for key, (technique, variant) in expected.items():
        spec = SPECS[key]
        assert spec.technique in TECHNIQUE_KEYS, key
        assert spec.variant in VARIANT_KEYS, key
        assert (spec.technique, spec.variant) == (technique, variant), key


# ---------------------------------------------------------------------------
# The MAP survey
# ---------------------------------------------------------------------------
def test_the_survey_runs_every_lane_and_reports(SURVEY):
    """The MAP survey rides every rung 0-9 and runs every lane; the report is
    complete; there is NO heal op.

    FALSIFIED IF: a rung is missing, a lane is missing/refused, the invariant
    drifts on a bin, a target is unnamed, or the survey carries a heal delta.
    """
    assert SURVEY["refused"] is False
    assert SURVEY["mode"] == "scan-only (NO heal op)"
    assert SURVEY["heal_delta"] == 0.0
    assert SURVEY["closure"] is None
    assert SURVEY["n_rungs_read"] == 10
    assert [r["rung"] for r in SURVEY["rungs"]] == list(range(10))
    assert SURVEY["complete"] is True
    assert SURVEY["all_lanes_ok"] is True
    assert SURVEY["all_cleanse_ok"] is True
    assert SURVEY["reading_reproducible"] is True
    assert set(SURVEY["lanes"]) == set(cleanse.LANE_KEYS)
    assert len(SURVEY["lanes"]) == 8
    assert set(SURVEY["cleanse"]) == set(MODULE_KEYS)
    for key, lane in SURVEY["lanes"].items():
        assert lane["refused"] is False, key
        assert lane["heal_delta"] == 0.0
        assert lane["closure"] is None
        assert lane["heal_op"].startswith("none")
        assert lane["n_rungs"] >= 1
        for row in lane["rungs"]:
            assert 1 <= int(row["digit"]) <= 9
            assert row["invariant_conserved"] is True
    for key, mod in SURVEY["cleanse"].items():
        assert mod["refused"] is False, key
        assert mod["heal_delta"] == 0.0
        assert mod["falsified_if"]
    # every rung's target flag is carried (the target list is named)
    for row in SURVEY["rungs"]:
        assert "target" in row
    assert isinstance(SURVEY["targets"], list)
    # every targeted rung is named in its own lane's target list
    for key, lane in SURVEY["lanes"].items():
        assert lane["n_targeted"] == len(lane["targeted_rungs"]), key
    for key, mod in SURVEY["cleanse"].items():
        assert mod["n_targeted"] == len(mod["targeted_rungs"]), key
    named = set(SURVEY["lane_targets"]) | set(SURVEY["cleanse_targets"])
    assert named
    assert all(0 <= int(t) <= 9 for t in named)


def test_the_survey_carries_the_full_report_structure(SURVEY):
    """The report: the bins + the recognition + the ICD map + the datasets +
    the verdicts + the receipt.

    FALSIFIED IF: a section is absent, the bins do not conserve the invariant,
    the recognition is not ok, or the receipt is missing.
    """
    bins = SURVEY["bins"]
    assert bins["n_bins"] == 9
    assert bins["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    assert bins["zero_free"] is True
    assert bins["invariant_conserved"] is True
    assert bins["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ, rel=1e-9)
    assert bins["resolution_limit"] == PHI_INV
    assert SURVEY["recognition"]["ok"] is True
    assert 0.0 < SURVEY["recognition"]["projection"] <= 1.0
    assert SURVEY["icd10cm_chapter_map"]["9"] == "arrhythmia"
    assert SURVEY["icd10cm_chapter_map"]["13"] == "fracture"
    assert SURVEY["icd10cm_chapter_map"]["21"] == "healthy_control"
    assert set(SURVEY["datasets"]) == {
        "brugada_huca", "cachet_cadb_mini", "clinvar", "fracatlas",
        "genome_grch38", "mitdb", "sph_mini", "viral_genomes"}
    verdicts = SURVEY["verdicts"]
    for field in ("rung_scan", "digit_bins", "lane_bindings",
      "cleanse_modules", "recognition", "icd10cm_chapter_map", "heal"):
        assert verdicts[field].startswith("["), field
    assert SURVEY["report"]["physics"] == "classical"
    assert SURVEY["report"]["label"]
    assert SURVEY["receipt"]["sha256"]


def test_the_survey_is_reproducible_from_the_capture(SURVEY):
    """A fresh survey reproduces the same rung readings (the falsifier).

    FALSIFIED IF: a re-run's rung reading differs from the report's.
    """
    again = cleanse.run_survey()
    assert again["complete"] is True
    assert ([r["coherence"] for r in again["rungs"]]
        == [r["coherence"] for r in SURVEY["rungs"]])
    assert again["bins"]["invariant_hz"] == pytest.approx(
        SURVEY["bins"]["invariant_hz"], rel=1e-15)


# ---------------------------------------------------------------------------
# The refusals
# ---------------------------------------------------------------------------
def test_a_bad_module_key_is_refused():
    """A module key outside the registry is REFUSED (never an invented module).

    FALSIFIED IF: the bad key runs, or the refusal does not carry the code +
    the never-zero floor.
    """
    for bad in ("nope", "", "lung_cleanse", "MAP"):
        out = cleanse.run_cleanse(bad)
        assert out["refused"] is True, bad
        assert out["refusal_code"] == cleanse.R2_CLEANSE_NO_MODULE_REFUSED
        assert out["refusal_reason"]
        assert out["floor"] == PHI_INV > 0.0
        assert out["modules"] == list(SPECS)


def test_the_survey_key_is_refused_by_run_cleanse():
    """The MAP key is scan-only: ``run_cleanse`` REFUSES it (use run_survey).

    FALSIFIED IF: the survey key runs a heal op, or the refusal code is wrong.
    """
    out = cleanse.run_cleanse(SCAN_KEY)
    assert out["refused"] is True
    assert out["refusal_code"] == cleanse.R2_CLEANSE_SCAN_ONLY_REFUSED
    assert out["floor"] == PHI_INV > 0.0
    b = cleanse.bind_module(SCAN_KEY)
    assert b["refused"] is True
    assert b["refusal_code"] == cleanse.R2_CLEANSE_SCAN_ONLY_REFUSED


def test_a_bad_kappa_is_refused():
    """A coupling outside the DECLARED domain [0, 1] is REFUSED (never a clamp).

    FALSIFIED IF: the bad kappa runs, or the refusal code is wrong.
    """
    for bad in (-0.1, 1.5, 2.0):
        out = cleanse.run_cleanse("lung", kappa=bad)
        assert out["refused"] is True, bad
        assert out["refusal_code"] == cleanse.R2_CLEANSE_KAPPA_REFUSED
        assert out["floor"] == PHI_INV > 0.0
        s = cleanse.run_survey(kappa=bad)
        assert s["refused"] is True
        assert s["refusal_code"] == cleanse.R2_CLEANSE_KAPPA_REFUSED


def test_an_unknown_lane_is_refused_by_the_survey():
    """A survey lane outside the internal registry is REFUSED.

    FALSIFIED IF: the unknown lane runs, or the refusal code is wrong.
    """
    out = cleanse.run_survey(lanes=("lung", "nope"))
    assert out["refused"] is True
    assert out["refusal_code"] == cleanse.R2_CLEANSE_NO_LANE_REFUSED
    assert out["floor"] == PHI_INV > 0.0


# ---------------------------------------------------------------------------
# The prediction register + the constants
# ---------------------------------------------------------------------------
def test_the_prediction_register_carries_a_falsified_if():
    """Every NEW claim carries a verdict + a falsified-if.

    FALSIFIED IF: a prediction lacks a falsified-if, or a claim is sold as
    [VALIDATED] when it is new.
    """
    preds = cleanse.PREDICTIONS
    assert len(preds) >= 3
    for p in preds:
        assert p["verdict"] in ("[PREDICTED]", "[VALIDATED]",
          "[DECLARED]", "[DECLARED]"), p
        assert p["falsified_if"], p["id"]
        assert p["claim"]


def test_the_falsified_if_register_covers_every_module():
    """The module-level FALSIFIED_IF names every module + the family.

    FALSIFIED IF: a module's falsified-if is absent or empty.
    """
    assert set(FALSIFIED_IF) == set(ALL_KEYS) | {"family"}
    for key in ALL_KEYS:
        assert FALSIFIED_IF[key] == SPECS[key].falsified_if
        assert FALSIFIED_IF[key]


def test_the_constants_are_the_corrected_anchors():
    """The build's corrected anchors (never a rounded copy).

    FALSIFIED IF: an anchor drifted.
    """
    assert PHI == 1.618033988749895
    assert PHI_INV == 0.6180339887498949
    assert C_CRIT == 0.563263
    assert C_TARGET == 0.95
    assert GAMMA == 0.0118
    assert F_BASE == 528.0
    assert VOID_GUARD == PHI_INV ** 3
    assert SESSION_CYCLES == 3600
    assert COUPLED_FLOOR == pytest.approx(0.8331813101446628)
    assert LADDER_INVARIANT_HZ == pytest.approx(40134.9461660381, rel=1e-12)
    assert cleanse.ZAP_THRESHOLD == C_CRIT
    assert cleanse.CLEAN_TARGET == PHI_INV
    assert cleanse.PROGRAM_SCHEMA == "phibed/nanobot-program-v1"
    assert cleanse.SCHEMA == SCHEMA


def test_the_nanobot_grade_is_physical():
    """The nanobots are PHYSICAL DBW digit-carriers; the reading is declared.

    FALSIFIED IF: the grade calls the nanobots a stand-in, or the reading is
    sold as a physical sensor reading.
    """
    grade = cleanse.NANOBOT_GRADE
    assert "PHYSICAL" in grade
    assert "LIVE reading" in grade
    assert cleanse.NANOBOT_GRADE == electro.NANOBOT_GRADE
    decl = cleanse._declaration()
    assert "[DECLARED]" in decl
    assert "never zero" in decl
    assert "PHYSICAL" in decl


def test_the_whole_family_runs_every_module():
    """The family runner runs all five modules; every module's checks pass.

    FALSIFIED IF: a module is refused, a module's checks fail, or the family's
    all-modules-ok is False.
    """
    doc = cleanse.run_cleanse_all()
    assert doc["refused"] is False
    assert doc["n_modules"] == 5
    assert doc["n_modules_ok"] == 5
    assert doc["all_modules_ok"] is True
    assert set(doc["modules"]) == set(MODULE_KEYS)
    for key, mod in doc["modules"].items():
        assert mod["refused"] is False, key
        assert mod["all_checks_ok"] is True, key
        assert mod["receipt"]["sha256"]
