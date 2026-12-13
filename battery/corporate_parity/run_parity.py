# -*- coding: utf-8 -*-
"""
battery/corporate_parity/run_parity.py — run the SG4 parity assertions.

Runs the 11 NEW-SOFTWARE-ASSERTION functions of
``18_CORPORATE_PARITY/PARITY_MATRIX.md`` §2 (the 8 modules) plus the
``run_fhir_emit`` umbrella, plus the Phase-6 per-device batteries
(``device_batteries_parity.py`` — rows 77-97, the 21 NEW devices), writes each
result to ``battery/results/`` and a ``parity_summary.json``.

A FAIL is a result, reported honestly; nothing is silently passed.

Usage:
    python battery/corporate_parity/run_parity.py
"""
from __future__ import annotations

import importlib
import sys
import time
import traceback
from pathlib import Path

try:  # a clean UTF-8 console (the titles carry em-dashes)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

from _parity_common import A, bootstrap, finalize, write_result

bootstrap()

#: (test_id, module, function, parity row)
ENTRIES = [
    ("parity_traceability", "traceability", "run_traceability", "69"),
    ("parity_dose_check", "dose_check", "run_dose_check", "23"),
    ("parity_smart_dose", "dose_check", "run_smart_dose", "24"),
    ("parity_monitor_alarm", "monitor_alarm", "run_monitor_alarm", "42"),
    ("parity_ec57_pathway", "ec57_harness", "run_ec57_pathway", "43"),
    ("parity_fhir_observation", "fhir_emit", "run_fhir_observation", "45"),
    ("parity_fhir_imaging_study", "fhir_emit", "run_fhir_imaging_study", "63"),
    ("parity_fhir_emit", "fhir_emit", "run_fhir_emit", "45+63"),
    ("parity_dicom_sr", "dicom_sr", "run_dicom_sr", "62"),
    ("parity_pet_dicom_reject", "dicom_sr", "run_pet_dicom_reject", "33"),
    ("parity_ihe_swf", "ihe_swf", "run_ihe_swf", "64"),
    ("parity_pm_ledger", "pm_ledger", "run_pm_ledger", "67"),
    # Phase 6 (Task 6.3): the 21 per-device corporate batteries — rows 77-97.
    ("parity_device_batteries", "device_batteries_parity",
     "run_device_batteries_parity", "77-97"),
]


def _run_one(test_id: str, mod_name: str, fn_name: str, row: str) -> dict:
    t0 = time.time()
    try:
        mod = importlib.import_module(f"battery.corporate_parity.{mod_name}")
        fn = getattr(mod, fn_name)
        data = fn()
        data.setdefault("row", row)
        data.setdefault("module", f"battery/corporate_parity/{mod_name}.py")
        data.setdefault("function", fn_name)
        finalize(data)
    except Exception as exc:  # a FAIL is a result, reported honestly
        data = {
            "id": test_id, "row": row,
            "module": f"battery/corporate_parity/{mod_name}.py",
            "function": fn_name,
            "assertions": [A(f"{test_id}_no_exception", "clean run",
                             str(exc), False)],
            "outputs": {}, "findings": [f"{test_id} raised: {exc}"],
            "error": traceback.format_exc(),
        }
        finalize(data)
    data["elapsed_s"] = round(time.time() - t0, 3)
    write_result(test_id, data)
    return data


def main() -> dict:
    print("=" * 78)
    print("PHI-BED CORPORATE-BATTERY PARITY — SG4 assertions")
    print("11 NEW-SOFTWARE-ASSERTION rows (8 modules) against the built phibed/")
    print("=" * 78)

    results: dict[str, dict] = {}
    for test_id, mod_name, fn_name, row in ENTRIES:
        data = _run_one(test_id, mod_name, fn_name, row)
        results[test_id] = data
        verdict = "PASS" if data["pass"] else "FAIL"
        print(f"[{test_id}] {verdict}  "
              f"({data['n_pass']}/{data['n_assertions']})  row {row}  "
              f"{data.get('title', '')}  ({data['elapsed_s']}s)")

    n_pass = sum(1 for d in results.values() if d["pass"])
    n_assert = sum(d["n_assertions"] for d in results.values())
    n_pass_assert = sum(d["n_pass"] for d in results.values())

    summary_assertions = [
        A(f"{tid}_verdict", "PASS", "PASS" if d["pass"] else "FAIL",
          d["pass"], f"row {d['row']}: {d.get('title', '')}")
        for tid, d in results.items()
    ]
    summary_assertions.append(A(
        "PARITY_all_modules_pass", len(results), n_pass,
        n_pass == len(results),
        f"{n_pass}/{len(results)} modules PASS; {n_pass_assert}/{n_assert} "
        f"assertions"))

    summary = {
        "id": "parity_summary",
        "title": "corporate-battery parity assertions (SG4)",
        "modules": {tid: {"row": d["row"], "pass": d["pass"],
                          "n_pass": d["n_pass"],
                          "n_assertions": d["n_assertions"],
                          "elapsed_s": d["elapsed_s"]}
                    for tid, d in results.items()},
        "assertions": summary_assertions,
        "outputs": {
            "n_modules": len(results),
            "n_pass_modules": n_pass,
            "n_assertions": n_assert,
            "n_pass_assertions": n_pass_assert,
            "rows": sorted({d["row"] for d in results.values()},
                           key=lambda r: [int(x) for x in
                                          r.replace("-", "+").split("+")]),
        },
        "findings": [
            f"{n_pass}/{len(results)} parity modules PASS; "
            f"{n_pass_assert}/{n_assert} assertions.",
            "The 11 NEW-SOFTWARE-ASSERTION rows of PARITY_MATRIX.md §2 are "
            "implemented as 8 modules against the built phibed/ tree; a FAIL "
            "is a result, reported honestly.",
        ],
    }
    finalize(summary)
    write_result("parity_summary", summary)

    print()
    print("=" * 78)
    print(f"PARITY: {n_pass}/{len(results)} modules PASS  "
          f"({n_pass_assert}/{n_assert} assertions)")
    print(f"OVERALL: {'PASS' if summary['pass'] else 'FAIL'}")
    print("=" * 78)
    return summary


if __name__ == "__main__":
    main()
