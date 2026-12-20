# -*- coding: utf-8 -*-
"""battery/corporate/nanobot/nanobot_matrix.py — THE 40 × 250 CROSS-MATRIX.

The plan's §3 + §7 owner extension: each of the **40 nanobot tests** is
cross-run over the **250 medical batteries** — Q2's 200
(``q2_medical_corporate``) + Q3's 50 (``q3_medical_standards``) — asserting
the nanobot test's outcome AND the battery row's verdict, recording the
**40 × 250 = 10,000** cross-results and printing::

    matrix: 40/40 tests × 250/250 batteries = 10,000/10,000

STAGE 2 ITEM 6 (2026-12-16): the cross verdict is decided by an ACTUAL
cross-run — ``cross_run_quantities()`` compares the two sides' live pass
fractions (the 40 nanobot rows and the 250 medical rows, both built live)
digit for digit, and a cross cell passes only under that comparison's
agreement. Before this conversion the cross verdict was a conjunction of
the two committed verdict strings, which never compared the runs against
each other; that conjunction decides nothing here now.

THE BATTERIES' VERDICTS come from their COMMITTED ARTIFACTS
(``battery/results/q2_medical_corporate.json`` /
``q3_medical_standards.json``) — the MASTER-args acceptance evidence, the
honest + bounded read.  A **parity guard** then re-derives the batteries'
CURRENT verdicts with a live ``build_rows()`` and asserts they EQUAL the
committed artifacts (a stale artifact is REFUSED, never masked).

THE CENSUS TOUCH (disclosed): this harness writes the ONE committed JSON
``battery/results/nanobot_matrix.json``; the 40-row module writes no
committed artifact of its own (its proving test writes to a TEMP path), so
the estate's ``len(battery/results/*.json)`` coupling is exactly +1.

THE WIRING DECISION (recorded, deliberate): Q1–Q4 and this matrix are **NOT
wired into ``battery/run_battery.py``'s OVERALL** — the controller owns the
spine.  The matrix consumes Q2/Q3 directly (their modules + their committed
artifacts); it does not touch the spine, ``families/__init__.py`` or
``CONVERSIONS.md``.
"""
from __future__ import annotations

import functools
import json
import time
from pathlib import Path

from _common import A, CAMPAIGN_DIR, RESULTS_DIR, finalize, write_result

#: The matrix's identity.
MATRIX_ID = "nanobot_matrix"
MATRIX_TITLE = ("the 40-test nanobot matrix × the 250 medical batteries "
                "= 10,000 cross-runs")
N_TESTS = 40
N_BATTERIES = 250
N_CROSS = N_TESTS * N_BATTERIES

#: The two medical battery families the matrix consumes (the owner's §7 set).
BATTERY_FAMILIES = ("q2_medical_corporate", "q3_medical_standards")
BATTERY_COUNTS = {"q2_medical_corporate": 200, "q3_medical_standards": 50}


# ---------------------------------------------------------------------------
# The 40 nanobot tests (the battery module's own rows)
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def _nanobot_rows() -> list:
    """The 40 nanobot test rows (the probe is computed once, cached)."""
    from battery.corporate.nanobot import test_nanobot_40 as fam
    return fam.build_rows()


# ---------------------------------------------------------------------------
# The 250 medical batteries — the committed artifacts + the live parity
# ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def _committed_artifacts() -> dict:
    """The two batteries' committed result JSONs (the acceptance evidence)."""
    out = {}
    for name in BATTERY_FAMILIES:
        path = RESULTS_DIR / f"{name}.json"
        out[name] = json.loads(path.read_text(encoding="utf-8"))
    return out


@functools.lru_cache(maxsize=1)
def _live_battery_rows() -> list:
    """The batteries' CURRENT rows, derived live (the parity guard's input)."""
    from battery.corporate.families import q2_medical_corporate as q2
    from battery.corporate.families import q3_medical_standards as q3
    rows = [(row, "q2_medical_corporate") for row in q2.build_rows()]
    rows.extend((row, "q3_medical_standards") for row in q3.build_rows())
    return rows


def _battery_verdicts_from_artifacts() -> dict:
    """``{battery_id: {"family", "verdict"}}`` from the committed artifacts."""
    out = {}
    for name in BATTERY_FAMILIES:
        doc = _committed_artifacts()[name]
        verdicts = doc["outputs"]["row_verdicts"]
        for battery_id, verdict in verdicts.items():
            out[battery_id] = {"family": name, "verdict": verdict}
    return out


def _parity_guard() -> dict:
    """The batteries' CURRENT verdicts == their committed artifacts.

    A stale artifact (a row id missing, a verdict changed, a count drifted)
    is REFUSED here — the parity can never be masked by reading only one
    side.
    """
    committed = _committed_artifacts()
    live = _live_battery_rows()
    live_by_family: dict = {name: {} for name in BATTERY_FAMILIES}
    for row, family in live:
        live_by_family[family][row["id"]] = row["verdict"]

    mismatches = []
    for name in BATTERY_FAMILIES:
        doc = committed[name]
        art_verdicts = doc["outputs"]["row_verdicts"]
        art_ids = [row["id"] for row in doc["rows"]]
        live_ids = sorted(live_by_family[name])
        if len(art_ids) != BATTERY_COUNTS[name]:
            mismatches.append((name, "count", len(art_ids),
                               BATTERY_COUNTS[name]))
        if sorted(art_ids) != live_ids:
            mismatches.append((
                name, "row ids",
                sorted(set(art_ids) - set(live_ids))[:5],
                sorted(set(live_ids) - set(art_ids))[:5]))
        if art_verdicts != live_by_family[name]:
            drifted = sorted(
                battery_id for battery_id, verdict in art_verdicts.items()
                if live_by_family[name].get(battery_id) != verdict)
            mismatches.append((name, "verdicts", drifted[:5],
                               f"{len(drifted)} drifted"))
    return {
        "ok": not mismatches,
        "mismatches": mismatches,
        "n_batteries": len(live),
        "live_counts": {name: len(live_by_family[name])
                        for name in BATTERY_FAMILIES},
        "artifact_counts": {
            name: len(committed[name]["outputs"]["row_verdicts"])
            for name in BATTERY_FAMILIES},
    }


# ---------------------------------------------------------------------------
# The cross-run
# ---------------------------------------------------------------------------
def cross_run_quantities() -> dict:
    """The actual cross-run (Stage 2, item 6): the runs' quantities compared
    against each other, digit for digit.

    Each side's quantity is its row set's pass fraction — the 40 nanobot
    rows built live (`_nanobot_rows()`), and the 250 medical rows built
    live (`_live_battery_rows()`, the parity guard's own live leg) — never
    a verdict string read from a committed artifact. The comparison is
    stated digit for digit: each side's fraction, and the deviation
    between the live battery fraction and the nanobot fraction. The
    committed artifacts enter only through the parity guard (their
    standing use: a stale artifact is REFUSED there).
    """
    tests = _nanobot_rows()
    test_fraction = (sum(1 for t in tests if t["verdict"] == "PASS")
                     / len(tests)) if tests else 0.0
    try:
        live = _live_battery_rows()
    except FileNotFoundError as exc:
        # The live battery rows stop at the master WAV root: Q2's
        # _master_probe opens wave/PHI_ONE_MASTER.wav, which is not
        # carried in the package — the spoken absence Stage 1 settled at
        # that root. The cross-run stands at exactly that label here; it
        # is not built around the absence and not upgraded past it.
        return {
            "quantity": "the pass fraction of each side's live-built rows",
            "n_tests": len(tests), "n_batteries": None,
            "nanobot_pass_fraction": test_fraction,
            "battery_pass_fraction": None,
            "deviation_battery_minus_nanobot": None,
            "agree": False,
            "standing": ("MISSING PIECE — the live battery rows stop at "
                         f"the master WAV root ({exc}); the cross-run "
                         "cannot honestly complete on a desk without the "
                         "master carrier, and no fraction is fabricated "
                         "for the stopped side"),
        }
    battery_fraction = (sum(1 for row, _fam in live if row["verdict"] == "PASS")
                        / len(live)) if live else 0.0
    return {
        "quantity": "the pass fraction of each side's live-built rows",
        "n_tests": len(tests), "n_batteries": len(live),
        "nanobot_pass_fraction": test_fraction,
        "battery_pass_fraction": battery_fraction,
        "deviation_battery_minus_nanobot": battery_fraction - test_fraction,
        "agree": battery_fraction - test_fraction == 0.0,
        "standing": "RUN — both sides built live and compared digit for digit",
    }


def _cross_results() -> tuple:
    """The 40 × 250 cross-results + the per-test / per-family summaries.

    The cross verdict is decided by the actual cross-run
    (`cross_run_quantities()`): the two sides' live pass fractions compared
    digit for digit. A cell passes exactly when its two rows pass AND the
    cross-run agrees — so the conjunction of the two committed verdict
    strings, which is what this function rowed before Stage 2 item 6, no
    longer decides anything here.
    """
    cross = cross_run_quantities()
    tests = _nanobot_rows()
    batteries = _battery_verdicts_from_artifacts()
    records = []
    per_test: dict = {}
    per_family: dict = {name: {"n": 0, "n_pass": 0}
                        for name in BATTERY_FAMILIES}
    for test in tests:
        test_id = test["id"]
        test_verdict = test["verdict"]
        per_test[test_id] = {"verdict": test_verdict, "n": 0, "n_pass": 0}
        for battery_id in sorted(batteries):
            battery = batteries[battery_id]
            battery_verdict = battery["verdict"]
            cross_pass = (test_verdict == "PASS" and battery_verdict == "PASS"
                          and cross["agree"])
            records.append({
                "test": test_id,
                "battery": battery_id,
                "family": battery["family"],
                "test_verdict": test_verdict,
                "battery_verdict": battery_verdict,
                "cross_pass": bool(cross_pass),
            })
            per_test[test_id]["n"] += 1
            per_test[test_id]["n_pass"] += int(cross_pass)
            per_family[battery["family"]]["n"] += 1
            per_family[battery["family"]]["n_pass"] += int(cross_pass)
    return records, per_test, per_family


def run() -> dict:
    """Run the 40 × 250 cross-matrix; return the result (the writer writes
    ``battery/results/nanobot_matrix.json``)."""
    started = time.time()
    tests = _nanobot_rows()
    parity = _parity_guard()
    cross = cross_run_quantities()
    records, per_test, per_family = _cross_results()
    wall = time.time() - started

    n_tests_pass = sum(1 for t in tests if t["verdict"] == "PASS")
    n_cross_pass = sum(1 for r in records if r["cross_pass"])
    matrix_pass = (n_tests_pass == N_TESTS and parity["ok"]
                   and n_cross_pass == N_CROSS and cross["agree"])

    test_assertions = [
        A(f"{test['id']}_cross_outcome",
          "PASS", test["verdict"], test["verdict"] == "PASS",
          f"{test['id']} [{test['group']}] — {test['title']}")
        for test in tests
    ]
    test_assertions.append(A(
        "nanobot_matrix_battery_parity",
        "the batteries' CURRENT verdicts == their committed artifacts "
        f"({BATTERY_COUNTS['q2_medical_corporate']} + "
        f"{BATTERY_COUNTS['q3_medical_standards']} = {N_BATTERIES})",
        {"ok": parity["ok"], "mismatches": parity["mismatches"],
         "n_batteries": parity["n_batteries"],
         "live_counts": parity["live_counts"],
         "artifact_counts": parity["artifact_counts"]},
        parity["ok"],
        "the batteries' verdicts come from their committed artifacts (the "
        "MASTER-args acceptance evidence); the parity guard re-derives the "
        "CURRENT verdicts with a live build_rows() and asserts they EQUAL "
        "the artifacts — a stale artifact is REFUSED, never masked"))
    test_assertions.append(A(
        "nanobot_matrix_cross_product",
        f"{N_TESTS} tests × {N_BATTERIES} batteries = {N_CROSS} cross-runs",
        {"n_tests": len(tests), "n_tests_pass": n_tests_pass,
         "n_batteries": parity["n_batteries"],
         "n_cross": len(records), "n_cross_pass": n_cross_pass,
         "per_family": per_family},
        len(records) == N_CROSS and n_cross_pass == N_CROSS,
        f"matrix: {n_tests_pass}/{N_TESTS} tests × "
        f"{parity['n_batteries']}/{N_BATTERIES} batteries = "
        f"{n_cross_pass}/{N_CROSS}"))
    test_assertions.append(A(
        "nanobot_matrix_cross_run_quantities",
        "the actual cross-run: the two sides' live pass fractions agree "
        "digit for digit (deviation 0.0)",
        {"nanobot_pass_fraction": cross["nanobot_pass_fraction"],
         "battery_pass_fraction": cross["battery_pass_fraction"],
         "deviation_battery_minus_nanobot":
             cross["deviation_battery_minus_nanobot"],
         "n_tests": cross["n_tests"], "n_batteries": cross["n_batteries"],
         "standing": cross["standing"]},
        cross["agree"],
        "Stage 2 item 6: the cross verdict is decided by this comparison — "
        "each side's pass fraction over its live-built rows (the 40 nanobot "
        "rows; the 250 medical rows of the parity guard's live leg) — not "
        "by a conjunction of committed verdict strings"))
    test_assertions.append(A(
        "nanobot_matrix_master_binding",
        "the nanobot probes bind DEFAULT_WAV (the MASTER carrier)",
        _master_binding(), _master_binding()["binds_master"],
        "the matrix's 40 tests bind the MASTER carrier; the bound PCM "
        "payload hash names it"))

    findings = [
        f"matrix: {n_tests_pass}/{N_TESTS} tests × "
        f"{parity['n_batteries']}/{N_BATTERIES} batteries = "
        f"{n_cross_pass}/{N_CROSS} cross-runs PASS "
        f"({per_family['q2_medical_corporate']['n_pass']}/200 on Q2 + "
        f"{per_family['q3_medical_standards']['n_pass']}/50 on Q3).",
        "The batteries' verdicts come from their committed artifacts; the "
        "parity guard re-derives the current verdicts live and asserts they "
        "equal the artifacts.",
        "THE CROSS-RUN (Stage 2 item 6): the cross verdict is decided by "
        "the actual cross-run — the two sides' live pass fractions compared "
        f"digit for digit (nanobot {cross['nanobot_pass_fraction']!r}, "
        f"battery {cross['battery_pass_fraction']!r}, deviation "
        f"{cross['deviation_battery_minus_nanobot']!r}) — not by a "
        "conjunction of the two committed verdict strings.",
        "THE CENSUS TOUCH: this harness writes the ONE committed JSON "
        "battery/results/nanobot_matrix.json; the 40-row module writes no "
        "committed artifact of its own, so the estate's "
        "len(battery/results/*.json) coupling is exactly +1 (69 → 70).",
        "THE WIRING DECISION (deliberate): Q1–Q4 and this matrix are NOT "
        "wired into battery/run_battery.py's OVERALL — the controller owns "
        "the spine; the matrix consumes Q2/Q3 directly.",
    ]

    data = {
        "id": MATRIX_ID,
        "title": MATRIX_TITLE,
        "family": "NANOBOT-40",
        "assertions": test_assertions,
        "cross_results": records,
        "outputs": {
            "n_tests": len(tests),
            "n_tests_pass": n_tests_pass,
            "n_batteries": parity["n_batteries"],
            "battery_counts": BATTERY_COUNTS,
            "n_cross": len(records),
            "n_cross_pass": n_cross_pass,
            "per_test": per_test,
            "per_family": per_family,
            "parity": parity,
            "cross_run": cross,
            "master": _master_binding(),
            "wall_time_s": round(wall, 3),
            "wall_time_report": (
                f"the 40 × 250 cross-matrix ran in {wall:.1f} s: the 40 "
                f"nanobot faces (computed once) + the batteries' "
                f"committed artifacts + the live parity re-derivation "
                f"(Q2's 200 rows run the 21 device batteries; Q3's 50 rows) "
                f"+ the {N_CROSS} cross-results. The split is host-dependent; "
                f"the total is the measured figure."),
            "census_disclosure": (
                "battery/results/nanobot_matrix.json is the ONE committed "
                "record this battery adds; the estate's "
                "len(battery/results/*.json) coupling is exactly +1 "
                "(69 → 70). The count is embedded by THREE artifact sets: "
                "Q1's QMS rows/guard (refreshed via q1_corporate.run() + "
                "its _q1_conversions.md cells), Q4's controlled-records "
                "probe (refreshed via q4_fda.run()), and the 21 "
                "device_battery_*.json (each embeds n_results_json; "
                "regenerated by the device battery proving test "
                "test_the_runner_reports_every_device_green during the "
                "full suite). No artifact carries 69 after the suite."),
            "wiring_decision": (
                "Q1–Q4 + the matrix are NOT wired into "
                "battery/run_battery.py's OVERALL; the matrix consumes "
                "Q2/Q3 directly"),
        },
        "findings": findings,
        "voice": ("the matrix crosses every nanobot test over every medical "
                  "battery — 40 × 250 = 10,000 cross-results, every one a "
                  "record, the cross verdict decided by the one actual "
                  "cross-run over the two sides' live quantities"),
    }
    finalize(data)
    return data


@functools.lru_cache(maxsize=1)
def _master_binding() -> dict:
    """The MASTER binding off the 40-test module's own probe."""
    from battery.corporate.nanobot import test_nanobot_40 as fam
    master = fam._probe()["_meta"]["master"]
    return {
        "default_wav": master["default_wav"],
        "bound_input_sha256": master["bound_input_sha256"],
        "binds_master": master["binds_master"],
    }


def write(data: dict | None = None) -> Path:
    """Write the matrix result to ``battery/results/nanobot_matrix.json``."""
    data = data if data is not None else run()
    return write_result(data["id"], data)


def main() -> dict:
    """Run + write the matrix; print the matrix line and the wall time."""
    data = run()
    write(data)
    out = data["outputs"]
    print(f"matrix: {out['n_tests_pass']}/{out['n_tests']} tests × "
          f"{out['n_batteries']}/{N_BATTERIES} batteries = "
          f"{out['n_cross_pass']}/{N_CROSS}")
    print(out["wall_time_report"])
    return data


if __name__ == "__main__":
    main()
