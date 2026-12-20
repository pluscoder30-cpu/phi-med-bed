# -*- coding: utf-8 -*-
"""
battery/run_battery.py — run the full PHI-BED battery.

Order: F1-F8 -> the corporate battery (A1-A21 + the global A22-A24 + BOM
ledger) -> the four gate-4 closures -> the software-replaces-hardware verdict
table -> the DoD stage-gate battery (T23: the Definition-of-Done referee —
the seven stage tests of ``phibed/tests/test_dod.py`` run through pytest
programmatically, the ``dod: X/7`` summary line) -> family A (electrical
safety + EMC, the 60 converted tests) -> family B (alarm systems, the 40
converted tests) -> family C (software lifecycle, usability &
cybersecurity, the 55 converted tests) -> family D (risk management & QMS,
the 45 converted tests) -> family E (biocompatibility, the 40 converted
tests) -> family F (particular standards, the 75 converted tests) -> the
static | motion pair (``static_motion_medical.py``, legs A-D the pair
proper + leg E the corporate census) -> the summary.
(F8 is the κ=1 rung-selection / drive-table composition assertion — the
TRANCHE-3 GATE FIX 1 carried deferral.)

TRANCHE-3 GATE FIX (Task 9): the ONE canonical EXPOSURE_CAP table is
``phibed/drive/exposure_cap_table.py``; the battery imports it directly
(``battery/corporate/exposure_cap_table.py`` and
``battery/corporate/q_threshold_guard.py``) and cross-checks 190/250 µT + the
100 µT ripple row.  The P4 ``battery/corporate/exposure_cap_table.py`` module
remains as provenance only (it re-exports the canonical table; it is not a
second source of truth).

Every result JSON lands under battery/results/.  A FAIL is a result, reported
honestly; nothing is silently passed.
"""
from __future__ import annotations

from _common import write_result, finalize, INPUTS, CAMPAIGN_DIR
from f_tests import run_f_tests
from corporate_battery import run_corporate_battery
from gate4_closures import run_gate4_closures
from software_replaces_hardware import build_verdict_table

#: The SEVEN DoD stage tests (T23's stage-gate battery,
#: ``phibed/tests/test_dod.py``). The +1 UNVERIFIED drill is the stage-5
#: NEGATIVE (``DOD_NEGATIVE_TEST``) — it must ALSO pass for the gate,
#: but the ``dod: X/7`` figure counts the seven stage tests.
DOD_STAGE_TESTS = (
    "test_dod_stage1_joint_map_live_stored",
    "test_dod_stage2_agreement_checked",
    "test_dod_stage3_plan_precedes_dispatch",
    "test_dod_stage4_log_equals_plan",
    "test_dod_stage5_measured_direction_and_census",
    "test_dod_stage6_display_reads_chain",
    "test_dod_stage7_safe_stop_leaves_as_found",
)
DOD_NEGATIVE_TEST = "test_dod_stage5_negative_unverified_no_motion"
DOD_TEST_PATH = CAMPAIGN_DIR / "phibed" / "tests" / "test_dod.py"


class _DoDResultCollector:
    """The pytest plugin face: the passing test names (the call phase's
    own reports — setup/teardown noise never counts as a pass)."""

    def __init__(self):
        self.passed: set = set()
        self.failed: list = []

    def pytest_runtest_logreport(self, report):
        name = report.nodeid.split("::")[-1]
        if report.when != "call":
            return
        if report.passed:
            self.passed.add(name)
        elif report.failed:
            self.failed.append(name)


def run_dod_battery() -> dict:
    """Run the DoD STAGE-GATE BATTERY through pytest PROGRAMMATICALLY —
    the SAME tests the suite runs (``phibed/tests/test_dod.py``, one test
    per DoD stage + the T10 UNVERIFIED drill as the stage-5 negative),
    never a re-implementation. The summary counts the SEVEN stage tests
    passing (the ``dod: X/7`` line); the gate holds only when all seven
    AND the negative drill passed AND pytest exited clean."""
    import contextlib
    import io
    import time

    import pytest

    collector = _DoDResultCollector()
    out, err = io.StringIO(), io.StringIO()
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        exit_code = pytest.main(
            ["-q", "--no-header", "-p", "no:cacheprovider",
             str(DOD_TEST_PATH)],
            plugins=[collector])
    wall_time_s = time.perf_counter() - t0
    n_pass = sum(1 for name in DOD_STAGE_TESTS if name in collector.passed)
    drill_pass = DOD_NEGATIVE_TEST in collector.passed
    result = {
        "id": "dod_stage_gate",
        "title": ("the DoD stage-gate battery (one test per DoD stage, "
                  "each asserting that stage's artifact precisely)"),
        "n_stage_pass": n_pass,
        "n_stage_tests": len(DOD_STAGE_TESTS),
        "drill_pass": drill_pass,
        "exit_code": int(exit_code),
        "wall_time_s": wall_time_s,
        "failed": collector.failed,
        "stdout": out.getvalue(),
        "stderr": err.getvalue(),
        "law": ("DoD Stages 1-7 (the Definition-of-Done referee) + the "
                "T10 UNVERIFIED drill as the stage-5 negative + the "
                "<5-minute pin (the whole battery measured on the "
                "wall_time_s figure)"),
        "assertions": [
            {"name": "the seven DoD stage tests pass", "expected": 7,
             "actual": n_pass, "pass": n_pass == 7,
             "detail": f"dod: {n_pass}/7"},
            {"name": "the UNVERIFIED drill (the stage-5 negative) passes",
             "expected": True, "actual": drill_pass, "pass": drill_pass,
             "detail": ("the five-lamp's honest lamp, spoken — never "
                        "dressed up as progress")},
            {"name": "pytest exited clean", "expected": 0,
             "actual": int(exit_code), "pass": int(exit_code) == 0,
             "detail": f"exit code {int(exit_code)}"},
        ],
    }
    finalize(result)
    write_result(result["id"], result)
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  (dod: {n_pass}/7 stages + the "
          f"UNVERIFIED negative"
          + ("" if drill_pass else " FAILED")
          + f")  {result['title']}")
    return result


def run_family_a_battery() -> dict:
    """Run FAMILY A (Electrical Safety & EMC — the 60 converted tests of
    ``battery/corporate/families/family_a_electrical.py``) and write
    ``battery/results/family_a.json``.  The summary counts the 60 converted
    tests passing (the ``family A: X/60`` line); the family's own result JSON
    carries every row's computed verdict + the spoken refusals."""
    from battery.corporate.families import family_a_electrical

    result = family_a_electrical.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_b_battery() -> dict:
    """Run FAMILY B (Alarm Systems — the 40 converted tests of
    ``battery/corporate/families/family_b_alarms.py``) and write
    ``battery/results/family_b.json``.  The summary counts the 40 converted
    tests passing (the ``family B: X/40`` line); the family's own result JSON
    carries every row's computed verdict, the ten detected alarm conditions,
    and the spoken refusals."""
    from battery.corporate.families import family_b_alarms

    result = family_b_alarms.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_c_battery() -> dict:
    """Run FAMILY C (Software Lifecycle, Usability & Cybersecurity — the 55
    converted tests of ``battery/corporate/families/family_c_software.py``)
    and write ``battery/results/family_c.json``.  The summary counts the 55
    converted tests passing (the ``family C: X/55`` line); the family's own
    result JSON carries every row's computed verdict, the computed safety
    classes, the derived command-surface count, and the spoken refusals."""
    from battery.corporate.families import family_c_software

    result = family_c_software.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_d_battery() -> dict:
    """Run FAMILY D (Risk Management & QMS — the 45 converted tests of
    ``battery/corporate/families/family_d_risk.py``) and write
    ``battery/results/family_d.json``.  The summary counts the 45 converted
    tests passing (the ``family D: X/45`` line); the family's own result JSON
    carries every row's computed verdict, the computed risk scores, the
    sealed hazard records, and the spoken refusals."""
    from battery.corporate.families import family_d_risk

    result = family_d_risk.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_e_battery() -> dict:
    """Run FAMILY E (Biocompatibility — the 40 converted tests of
    ``battery/corporate/families/family_e_biocompatibility.py``) and write
    ``battery/results/family_e.json``.  The summary counts the 40 converted
    tests passing (the ``family E: X/40`` line); the family's own result JSON
    carries every row's computed verdict, the computed cytotoxic/sensitized/
    toxic-window discriminations, the D7 meter's own window count, and the
    spoken refusals."""
    from battery.corporate.families import family_e_biocompatibility

    result = family_e_biocompatibility.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_f_battery() -> dict:
    """Run FAMILY F (Particular Standards — the 75 converted tests of
    ``battery/corporate/families/family_f_particular.py``) and write
    ``battery/results/family_f.json``.  The summary counts the 75 converted
    tests passing (the ``family F: X/75`` line); the family's own result JSON
    carries every row's computed verdict, the nine device lanes' computed
    discriminations, the D7 meter's own ledger, and the spoken refusals."""
    from battery.corporate.families import family_f_particular

    result = family_f_particular.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_g_battery() -> dict:
    """Run FAMILY G (Holography & Medical Display — the 45 converted tests of
    ``battery/corporate/families/family_g_holography.py``) and write
    ``battery/results/family_g.json``.  The summary counts the 45 converted
    tests passing (the ``family G: X/45`` line); the family's own result JSON
    carries every row's computed verdict, the four lanes' computed
    discriminations, the LIVE BODY DISPLAY's paint/overlay readings, the
    WAV-bound receipt chain, and the spoken refusals."""
    from battery.corporate.families import family_g_holography

    result = family_g_holography.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_h_battery() -> dict:
    """Run FAMILY H (Regenerative / TEMP — the 45 converted tests of
    ``battery/corporate/families/family_h_regeneration.py``) and write
    ``battery/results/family_h.json``.  The summary counts the 45 converted
    tests passing (the ``family H: X/45`` line); the family's own result JSON
    carries every row's computed verdict, the atlas structure table, the DBW
    carrier lattice, the seed's determinism, the governor's leave-as-found,
    the dose ledger, the regen lane, the cartilage scaffold, the LIVE BODY
    DISPLAY's growth-direction C_eff delta, the WAV-bound receipt chain, and
    the spoken refusals."""
    from battery.corporate.families import family_h_regeneration

    result = family_h_regeneration.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_i_battery() -> dict:
    """Run FAMILY I (Nanobot & Meldoid — the 90 converted tests of
    ``battery/corporate/families/family_i_nanobot.py``) and write
    ``battery/results/family_i.json``.  The summary counts the 90 converted
    tests passing (the ``family I: X/90`` line); the family's own result JSON
    carries every row's computed verdict, the DBW carrier lattice, the air
    lane's hashed-packet tracking, the Law-189 transport, the overseer beats,
    the meldoid mesh, the mineral ledger, the dose ledger, the governor's
    leave-as-found, the recall close-out, and the spoken refusals."""
    from battery.corporate.families import family_i_nanobot

    result = family_i_nanobot.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_family_j_battery() -> dict:
    """Run FAMILY J (Calibration-to-Body & UI — the 40 converted tests of
    ``battery/corporate/families/family_j_calibration.py``) and write
    ``battery/results/family_j.json``.  The summary counts the 40 converted
    tests passing (the ``family J: X/40`` line); the family's own result JSON
    carries every row's computed verdict, the rung-lane calibration, the atlas
    address book, the DBW seed's determinism, the UI faces, the one-clock
    discipline, the calibration folder, and the spoken refusals."""
    from battery.corporate.families import family_j_calibration

    result = family_j_calibration.run()
    write_result(result["id"], result)
    n_tests = result["outputs"]["n_tests"]
    n_pass = result["outputs"]["n_pass"]
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({n_pass}/{n_tests}  "
          f"{result['title']})")
    return result


def run_static_motion_pair() -> dict:
    """Run the STATIC | MOTION PAIR (``battery/static_motion_medical.py`` —
    Stage 2, Review 2's conversion list item 1) WHOLE through its own
    ``main()`` and write ``battery/results/static_motion_medical.json``.
    The pair's own results JSON (``battery/static_motion_medical_results
    .json``, written by the pair itself beside itself) is read back here;
    the summary counts the pair's rows compared (the standing bar stated
    in advance: 101 rows — legs A-D the pair proper: carriers 31, floors
    47, C_eff 9, coupling 6; plus leg E, the corporate census, 8 rows, a
    census pair in form only as the file itself states) and its named
    failures (any difference that is not the law's own)."""
    import json

    import static_motion_medical

    exit_code = static_motion_medical.main()
    payload_path = (CAMPAIGN_DIR / "battery"
                    / "static_motion_medical_results.json")
    with open(payload_path, encoding="utf-8") as fh:
        payload = json.load(fh)
    pair_rows = payload["rows"]
    pair_failures = payload["failures"]
    leg_row_counts: dict = {}
    for r in pair_rows:
        leg_row_counts[r["leg"]] = leg_row_counts.get(r["leg"], 0) + 1
    result = {
        "id": "static_motion_medical",
        "title": ("the static | motion pair for the medical batteries "
                  "(legs A-D the pair proper — carriers, floors, C_eff, "
                  "coupling — plus leg E, the corporate census, a census "
                  "pair in form only as the file states)"),
        "n_rows": len(pair_rows),
        "n_failures": len(pair_failures),
        "exit_code": int(exit_code),
        "leg_row_counts": leg_row_counts,
        "pair_verdict": payload["verdict"],
        "failures": pair_failures,
        "assertions": [
            {"name": "the pair runs whole — every row compared",
             "expected": 101, "actual": len(pair_rows),
             "pass": len(pair_rows) == 101,
             "detail": (f"{len(pair_rows)} rows: "
                        + ", ".join(f"{leg} {n}" for leg, n
                                    in leg_row_counts.items()))},
            {"name": "no named difference that is not the law's own",
             "expected": 0, "actual": len(pair_failures),
             "pass": not pair_failures,
             "detail": payload["verdict"]},
            {"name": "the pair's own runner exited clean",
             "expected": 0, "actual": int(exit_code),
             "pass": int(exit_code) == 0,
             "detail": f"exit code {int(exit_code)}"},
        ],
    }
    finalize(result)
    write_result(result["id"], result)
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"[{result['id']}] {verdict}  ({len(pair_rows)} rows, "
          f"{len(pair_failures)} failures)  {result['title']}")
    return result


def main() -> dict:
    print("=" * 78)
    print("PHI-BED BUILD CAMPAIGN — BATTERY (phase P4)")
    print("F1-F8 + corporate battery (A1-A21 + the global A22-A24) + gate-4 "
          "closures + the software-replaces-hardware table + the DoD "
          "stage-gate battery (dod: X/7) + family A (electrical safety/EMC) "
          "+ family B (alarm systems) + family C (software/usability/"
          "cybersecurity) + family D (risk management/QMS) + family E "
          "(biocompatibility) + family F (particular standards) + family G "
          "(holography & medical display) + family H (regenerative / TEMP) "
          "+ family I (nanobot & meldoid) + family J (calibration-to-body "
          "& UI) + the static | motion pair (static_motion_medical)")
    print("=" * 78)
    print(f"inputs: wav={INPUTS.wav}")
    print(f"         manifest={INPUTS.manifest}")

    f_results = run_f_tests(INPUTS.wav, INPUTS.manifest)
    print()
    corp = run_corporate_battery()
    print()
    gate4 = run_gate4_closures()
    print()
    verdict = build_verdict_table(f_results, corp, gate4)
    print()
    dod = run_dod_battery()
    print()
    fam_a = run_family_a_battery()
    print()
    fam_b = run_family_b_battery()
    print()
    fam_c = run_family_c_battery()
    print()
    fam_d = run_family_d_battery()
    print()
    fam_e = run_family_e_battery()
    print()
    fam_f = run_family_f_battery()
    print()
    fam_g = run_family_g_battery()
    print()
    fam_h = run_family_h_battery()
    print()
    fam_i = run_family_i_battery()
    print()
    fam_j = run_family_j_battery()
    print()
    pair = run_static_motion_pair()
    print()

    n_f_pass = sum(1 for r in f_results.values() if r["pass"])
    n_f_assert = sum(r["n_assertions"] for r in f_results.values())
    n_f_pass_assert = sum(r["n_pass"] for r in f_results.values())
    # TRANCHE-3 GATE FIX 1: F8 (the κ=1 rung-selection / drive-table
    # composition assertion, the carried deferral) joins the battery.
    n_f_tests = len(f_results)

    summary = {
        "id": "summary",
        "title": "PHI-BED battery summary",
        "f_tests": {fid: {"pass": r["pass"], "n_pass": r["n_pass"],
                          "n_assertions": r["n_assertions"]}
                    for fid, r in f_results.items()},
        "corporate_battery": {
            "pass": corp["pass"],
            "n_pass_rows": corp["outputs"]["n_pass_rows"],
            "n_rows": corp["outputs"]["n_rows"],
            "n_converted_rows": corp["outputs"]["n_converted_rows"],
            "converted_rows": corp["outputs"]["converted_rows"],
            "row_verdicts": corp["outputs"]["row_verdicts"],
        },
        "gate4_closures": gate4["closures"],
        "software_replaces_hardware": {
            "pass": verdict["pass"],
            "n_pass": verdict["outputs"]["n_pass"],
            "n_rows": verdict["outputs"]["n_rows"],
            "row_verdicts": {str(r["n"]): r["verdict"] for r in verdict["rows"]},
        },
        "dod": {
            "pass": dod["pass"],
            "n_pass": dod["n_stage_pass"],
            "n_stage_tests": dod["n_stage_tests"],
            "drill_pass": dod["drill_pass"],
            "wall_time_s": dod["wall_time_s"],
            "exit_code": dod["exit_code"],
        },
        "family_a": {
            "pass": fam_a["pass"],
            "n_pass": fam_a["outputs"]["n_pass"],
            "n_tests": fam_a["outputs"]["n_tests"],
            "group_counts": fam_a["outputs"]["group_counts"],
            "conversion_kind_counts": fam_a["outputs"]["conversion_kind_counts"],
            "spoken_refusals": fam_a["outputs"]["spoken_refusals"],
        },
        "family_b": {
            "pass": fam_b["pass"],
            "n_pass": fam_b["outputs"]["n_pass"],
            "n_tests": fam_b["outputs"]["n_tests"],
            "group_counts": fam_b["outputs"]["group_counts"],
            "conversion_kind_counts": fam_b["outputs"]["conversion_kind_counts"],
            "spoken_refusals": fam_b["outputs"]["spoken_refusals"],
            "alarm_conditions": fam_b["outputs"]["alarm_conditions"],
            "priority_ladder": fam_b["outputs"]["priority_ladder"],
        },
        "family_c": {
            "pass": fam_c["pass"],
            "n_pass": fam_c["outputs"]["n_pass"],
            "n_tests": fam_c["outputs"]["n_tests"],
            "group_counts": fam_c["outputs"]["group_counts"],
            "conversion_kind_counts": fam_c["outputs"]["conversion_kind_counts"],
            "spoken_refusals": fam_c["outputs"]["spoken_refusals"],
            "safety_classes": fam_c["outputs"]["safety_classes"],
            "n_commands": fam_c["outputs"]["bridge"]["n_commands"],
            "receipt_kind": fam_c["outputs"]["orchestrator"]["receipt_kind"],
        },
        "family_d": {
            "pass": fam_d["pass"],
            "n_pass": fam_d["outputs"]["n_pass"],
            "n_tests": fam_d["outputs"]["n_tests"],
            "group_counts": fam_d["outputs"]["group_counts"],
            "conversion_kind_counts":
                fam_d["outputs"]["conversion_kind_counts"],
            "row_verdicts": fam_d["outputs"]["row_verdicts"],
            "spoken_refusals": fam_d["outputs"]["spoken_refusals"],
            "severity": fam_d["outputs"]["severity"],
            "bound_input_sha256": fam_d["outputs"]["bound_input_sha256"],
        },
        "family_e": {
            "pass": fam_e["pass"],
            "n_pass": fam_e["outputs"]["n_pass"],
            "n_tests": fam_e["outputs"]["n_tests"],
            "group_counts": fam_e["outputs"]["group_counts"],
            "conversion_kind_counts":
                fam_e["outputs"]["conversion_kind_counts"],
            "row_verdicts": fam_e["outputs"]["row_verdicts"],
            "spoken_refusals": fam_e["outputs"]["spoken_refusals"],
            "window_count": fam_e["outputs"]["window_count"],
            "bound_input_sha256": fam_e["outputs"]["bound_input_sha256"],
        },
        "family_f": {
            "pass": fam_f["pass"],
            "n_pass": fam_f["outputs"]["n_pass"],
            "n_tests": fam_f["outputs"]["n_tests"],
            "group_counts": fam_f["outputs"]["group_counts"],
            "conversion_kind_counts":
                fam_f["outputs"]["conversion_kind_counts"],
            "row_verdicts": fam_f["outputs"]["row_verdicts"],
            "spoken_refusals": fam_f["outputs"]["spoken_refusals"],
            "bound_input_sha256": fam_f["outputs"]["bound_input_sha256"],
        },
        "family_g": {
            "pass": fam_g["pass"],
            "n_pass": fam_g["outputs"]["n_pass"],
            "n_tests": fam_g["outputs"]["n_tests"],
            "group_counts": fam_g["outputs"]["group_counts"],
            "conversion_kind_counts":
                fam_g["outputs"]["conversion_kind_counts"],
            "row_verdicts": fam_g["outputs"]["row_verdicts"],
            "spoken_refusals": fam_g["outputs"]["spoken_refusals"],
            "bound_input_sha256": fam_g["outputs"]["bound_input_sha256"],
        },
        "family_h": {
            "pass": fam_h["pass"],
            "n_pass": fam_h["outputs"]["n_pass"],
            "n_tests": fam_h["outputs"]["n_tests"],
            "group_counts": fam_h["outputs"]["group_counts"],
            "conversion_kind_counts":
                fam_h["outputs"]["conversion_kind_counts"],
            "row_verdicts": fam_h["outputs"]["row_verdicts"],
            "spoken_refusals": fam_h["outputs"]["spoken_refusals"],
            "bound_input_sha256": fam_h["outputs"]["bound_input_sha256"],
        },
        "family_i": {
            "pass": fam_i["pass"],
            "n_pass": fam_i["outputs"]["n_pass"],
            "n_tests": fam_i["outputs"]["n_tests"],
            "group_counts": fam_i["outputs"]["group_counts"],
            "conversion_kind_counts":
                fam_i["outputs"]["conversion_kind_counts"],
            "verdict_code_counts": fam_i["outputs"]["verdict_code_counts"],
            "row_verdicts": fam_i["outputs"]["row_verdicts"],
            "spoken_refusals": fam_i["outputs"]["spoken_refusals"],
            "bound_input_sha256": fam_i["outputs"]["bound_input_sha256"],
        },
        "family_j": {
            "pass": fam_j["pass"],
            "n_pass": fam_j["outputs"]["n_pass"],
            "n_tests": fam_j["outputs"]["n_tests"],
            "group_counts": fam_j["outputs"]["group_counts"],
            "conversion_kind_counts":
                fam_j["outputs"]["conversion_kind_counts"],
            "verdict_code_counts": fam_j["outputs"]["verdict_code_counts"],
            "row_verdicts": fam_j["outputs"]["row_verdicts"],
            "spoken_refusals": fam_j["outputs"]["spoken_refusals"],
            "bound_input_sha256": fam_j["outputs"]["bound_input_sha256"],
        },
        "static_motion_medical": {
            "pass": pair["pass"],
            "n_rows": pair["n_rows"],
            "n_failures": pair["n_failures"],
            "leg_row_counts": pair["leg_row_counts"],
            "pair_verdict": pair["pair_verdict"],
            "exit_code": pair["exit_code"],
        },
        "assertions": [],
    }
    summary["assertions"] = [
        {"name": "F1-F8 all pass", "expected": n_f_tests, "actual": n_f_pass,
         "pass": n_f_pass == n_f_tests,
         "detail": f"{n_f_pass_assert}/{n_f_assert} assertions"},
        {"name": "corporate battery all rows pass", "expected": True,
         "actual": corp["pass"], "pass": corp["pass"],
         "detail": f"{corp['outputs']['n_pass_rows']}/{corp['outputs']['n_rows']} rows"},
        {"name": "gate-4 closures all pass", "expected": True,
         "actual": gate4["pass"], "pass": gate4["pass"],
         "detail": "four holes closed"},
        {"name": "software-replaces-hardware all rows pass", "expected": True,
         "actual": verdict["pass"], "pass": verdict["pass"],
         "detail": f"{verdict['outputs']['n_pass']}/{verdict['outputs']['n_rows']} rows"},
        {"name": "DoD stage-gate battery (the Definition-of-Done referee)",
         "expected": True, "actual": dod["pass"], "pass": dod["pass"],
         "detail": (f"dod: {dod['n_stage_pass']}/{dod['n_stage_tests']} stages "
                    f"in {dod['wall_time_s']:.1f}s"
                    + ("" if dod["drill_pass"] else
                       "; the UNVERIFIED negative FAILED"))},
        {"name": "family A electrical safety + EMC (the 60 converted tests)",
         "expected": True, "actual": fam_a["pass"], "pass": fam_a["pass"],
         "detail": (f"family A: {fam_a['outputs']['n_pass']}/"
                    f"{fam_a['outputs']['n_tests']} converted tests"
                    + ("" if fam_a["pass"] else " FAILED"))},
        {"name": "family B alarm systems (the 40 converted tests)",
         "expected": True, "actual": fam_b["pass"], "pass": fam_b["pass"],
         "detail": (f"family B: {fam_b['outputs']['n_pass']}/"
                    f"{fam_b['outputs']['n_tests']} converted tests"
                    + ("" if fam_b["pass"] else " FAILED"))},
        {"name": "family C software + usability + cybersecurity (the 55 "
         "converted tests)",
         "expected": True, "actual": fam_c["pass"], "pass": fam_c["pass"],
         "detail": (f"family C: {fam_c['outputs']['n_pass']}/"
                    f"{fam_c['outputs']['n_tests']} converted tests"
                    + ("" if fam_c["pass"] else " FAILED"))},
        {"name": "family D risk management + QMS (the 45 converted tests)",
         "expected": True, "actual": fam_d["pass"], "pass": fam_d["pass"],
         "detail": (f"family D: {fam_d['outputs']['n_pass']}/"
                    f"{fam_d['outputs']['n_tests']} converted tests"
                    + ("" if fam_d["pass"] else " FAILED"))},
        {"name": "family E biocompatibility (the 40 converted tests)",
         "expected": True, "actual": fam_e["pass"], "pass": fam_e["pass"],
         "detail": (f"family E: {fam_e['outputs']['n_pass']}/"
                    f"{fam_e['outputs']['n_tests']} converted tests"
                    + ("" if fam_e["pass"] else " FAILED"))},
        {"name": "family F particular standards (the 75 converted tests)",
         "expected": True, "actual": fam_f["pass"], "pass": fam_f["pass"],
         "detail": (f"family F: {fam_f['outputs']['n_pass']}/"
                    f"{fam_f['outputs']['n_tests']} converted tests"
                    + ("" if fam_f["pass"] else " FAILED"))},
        {"name": "family G holography & medical display (the 45 converted "
         "tests)",
         "expected": True, "actual": fam_g["pass"], "pass": fam_g["pass"],
         "detail": (f"family G: {fam_g['outputs']['n_pass']}/"
                    f"{fam_g['outputs']['n_tests']} converted tests"
                    + ("" if fam_g["pass"] else " FAILED"))},
        {"name": "family H regenerative / TEMP (the 45 converted tests)",
         "expected": True, "actual": fam_h["pass"], "pass": fam_h["pass"],
         "detail": (f"family H: {fam_h['outputs']['n_pass']}/"
                    f"{fam_h['outputs']['n_tests']} converted tests"
                    + ("" if fam_h["pass"] else " FAILED"))},
        {"name": "family I nanobot & meldoid (the 90 converted tests)",
         "expected": True, "actual": fam_i["pass"], "pass": fam_i["pass"],
         "detail": (f"family I: {fam_i['outputs']['n_pass']}/"
                    f"{fam_i['outputs']['n_tests']} converted tests"
                    + ("" if fam_i["pass"] else " FAILED"))},
        {"name": "family J calibration-to-body & UI (the 40 converted tests)",
         "expected": True, "actual": fam_j["pass"], "pass": fam_j["pass"],
         "detail": (f"family J: {fam_j['outputs']['n_pass']}/"
                    f"{fam_j['outputs']['n_tests']} converted tests"
                    + ("" if fam_j["pass"] else " FAILED"))},
        {"name": "the static | motion pair (the medical batteries, "
         "101 rows)", "expected": True, "actual": pair["pass"],
         "pass": pair["pass"],
         "detail": (f"static | motion pair: {pair['n_rows']} rows, "
                    f"{pair['n_failures']} failures — "
                    f"{pair['pair_verdict']}"
                    + ("" if pair["pass"] else " FAILED"))},
    ]
    finalize(summary)
    write_result("summary", summary)
    print()
    print("=" * 78)
    print(f"F1-F8:                 {n_f_pass}/{n_f_tests} PASS  ({n_f_pass_assert}/{n_f_assert} assertions)")
    print(f"Corporate battery:     {'PASS' if corp['pass'] else 'FAIL'}  "
          f"({corp['outputs']['n_pass_rows']}/{corp['outputs']['n_rows']} rows; "
          f"{corp['outputs']['n_converted_rows']} CONVERTED)")
    print(f"Gate-4 closures:       {'PASS' if gate4['pass'] else 'FAIL'}  (4/4)")
    print(f"Software-replaces-HW:  {'PASS' if verdict['pass'] else 'FAIL'}  "
          f"({verdict['outputs']['n_pass']}/{verdict['outputs']['n_rows']} rows)")
    print(f"DoD stage-gate:        {'PASS' if dod['pass'] else 'FAIL'}  "
          f"(dod: {dod['n_stage_pass']}/{dod['n_stage_tests']} stages, "
          f"{dod['wall_time_s']:.1f}s"
          + ("" if dod["drill_pass"] else "; UNVERIFIED negative FAILED") + ")")
    print(f"family A:              {'PASS' if fam_a['pass'] else 'FAIL'}  "
          f"({fam_a['outputs']['n_pass']}/{fam_a['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family B:              {'PASS' if fam_b['pass'] else 'FAIL'}  "
          f"({fam_b['outputs']['n_pass']}/{fam_b['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family C:              {'PASS' if fam_c['pass'] else 'FAIL'}  "
          f"({fam_c['outputs']['n_pass']}/{fam_c['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family D:              {'PASS' if fam_d['pass'] else 'FAIL'}  "
          f"({fam_d['outputs']['n_pass']}/{fam_d['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family E:              {'PASS' if fam_e['pass'] else 'FAIL'}  "
          f"({fam_e['outputs']['n_pass']}/{fam_e['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family F:              {'PASS' if fam_f['pass'] else 'FAIL'}  "
          f"({fam_f['outputs']['n_pass']}/{fam_f['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family G:              {'PASS' if fam_g['pass'] else 'FAIL'}  "
          f"({fam_g['outputs']['n_pass']}/{fam_g['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family H:              {'PASS' if fam_h['pass'] else 'FAIL'}  "
          f"({fam_h['outputs']['n_pass']}/{fam_h['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family I:              {'PASS' if fam_i['pass'] else 'FAIL'}  "
          f"({fam_i['outputs']['n_pass']}/{fam_i['outputs']['n_tests']} "
          f"converted tests)")
    print(f"family J:              {'PASS' if fam_j['pass'] else 'FAIL'}  "
          f"({fam_j['outputs']['n_pass']}/{fam_j['outputs']['n_tests']} "
          f"converted tests)")
    print(f"Static | motion pair:  {'PASS' if pair['pass'] else 'FAIL'}  "
          f"({pair['n_rows']} rows, {pair['n_failures']} failures)")
    print(f"OVERALL:               {'PASS' if summary['pass'] else 'FAIL'}")
    print("=" * 78)
    return summary


if __name__ == "__main__":
    main()
