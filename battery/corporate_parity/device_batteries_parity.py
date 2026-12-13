# -*- coding: utf-8 -*-
"""
corporate_parity/device_batteries_parity.py — rows 77-97: the 21 per-device
corporate batteries (Phase 6; PERSON_FIELD_PLAN.md §1 Phase 6).

The Phase-6 per-device batteries: every one of the 21 NEW device readouts gets
its own battery (the IEC/ISO standard -> the φ-physics equivalent -> the
assertion -> the verdict).  This module runs them against the build's own
artifacts + checks the parity docs carry the new rows, closing the full
catalog: the 76 items + the 21 devices = 97 items, all met.

The 21 rows are CONVERTED + MET: the apparatus test measures a physical
quantity; in the φ physics that quantity is the κ→0 reading of a field
quantity; the build's assertion checks the equivalent ceiling.  Each device's
battery carries its spoken drop + its wave-mode substitute — never a silent
pass.

Pass criterion: ``n_pass_devices == 21`` and every device's standards are
carried by ``18_CORPORATE_PARITY/CORPORATE_BATTERIES.md`` + ``PARITY_MATRIX.md``
and both docs' tally is 97.
"""
from __future__ import annotations

import sys
from pathlib import Path

#: Make the module standalone-importable (the parity modules import their
#: siblings as top-level names — ``from _parity_common import ...``; the
#: runner's ``bootstrap()`` normally does this, but the device tests import
#: the wrapper directly).
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from _parity_common import A, make_result, bootstrap  # noqa: E402

bootstrap()

from battery.corporate.devices import DEVICE_BATTERIES, run_device_battery  # noqa: E402

#: The 76-item catalog + the 21 per-device batteries.
CATALOG_ITEMS = 76
DEVICE_COUNT = 21
FULL_CATALOG = CATALOG_ITEMS + DEVICE_COUNT

#: The parity docs (18_CORPORATE_PARITY/ — INSIDE the campaign).
_PARITY_DIR = Path(__file__).resolve().parents[2] / "18_CORPORATE_PARITY"


def _doc_text(name: str) -> str:
    return (_PARITY_DIR / name).read_text(encoding="utf-8")


def _doc_standards(text: str) -> list[str]:
    """The standards carried by the docs' rows 77-97 (the 21 device rows).

    The rows are the markdown table's ``| 77 | ... | 97 |`` lines; the
    standards are the 3rd cell, separated by ``·``.  This is the reverse of
    the forward check: every standard the docs claim for the 21 devices must
    be a module standard (the docs cannot invent a row the build does not
    carry).
    """
    import re
    standards: list[str] = []
    for line in text.splitlines():
        if not re.match(r"\|\s*(7[7-9]|8[0-9]|9[0-7])\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        for std in cells[2].split("·"):
            std = std.strip()
            if std:
                standards.append(std)
    return standards


def run_device_batteries_parity() -> dict:
    assertions: list = []
    outputs: dict = {"devices": {}, "missing_from_catalog": [],
                     "missing_from_matrix": [], "extra_from_catalog": [],
                     "extra_from_matrix": []}

    n_pass = 0
    for key, module in DEVICE_BATTERIES:
        data = run_device_battery(module.SPEC, write=False)
        ok = bool(data["pass"])
        n_pass += 1 if ok else 0
        outputs["devices"][key] = {
            "device": data["outputs"]["device"],
            "pass": ok,
            "n_rows": data["outputs"]["n_rows"],
            "n_pass_rows": data["outputs"]["n_pass_rows"],
            "n_device_rows": data["outputs"]["n_device_rows"],
            "n_cross_cutting_rows": data["outputs"]["n_cross_cutting_rows"],
            "cross_cutting_standards": data["outputs"]["cross_cutting_standards"],
            "n_check_assertions": data["outputs"]["n_check_assertions"],
            "n_pass_check_assertions":
                data["outputs"]["n_pass_check_assertions"],
            "standards": data["outputs"]["standards"],
            "device_standards": data["outputs"]["device_standards"],
            "verdict_code_counts": data["outputs"]["verdict_code_counts"],
            "n_performance_criteria": len(data["outputs"]["performance_criteria"]),
            "spoken_drop": data["outputs"]["spoken_drop"],
            "wave_mode_substitute": data["outputs"]["wave_mode_substitute"],
        }
        assertions.append(A(
            f"PARITY_device_battery_{key}", "PASS",
            "PASS" if ok else "FAIL", ok,
            f"{data['outputs']['device']}: {data['outputs']['n_pass_rows']}/"
            f"{data['outputs']['n_rows']} standards PASS "
            f"({data['outputs']['n_pass_check_assertions']}/"
            f"{data['outputs']['n_check_assertions']} checks)"))

    assertions.append(A(
        "PARITY_all_device_batteries_pass", DEVICE_COUNT, n_pass,
        n_pass == DEVICE_COUNT,
        f"{n_pass}/{DEVICE_COUNT} per-device batteries PASS"))

    # -- the docs close the catalog: the two-way standard check -------------
    # The forward check (every module standard appears in the docs) + the
    # reverse check (every standard the docs' rows 77-97 claim is a module
    # standard) = the docs' rows 77-97 match the modules' standards exactly.
    catalog = _doc_text("CORPORATE_BATTERIES.md")
    matrix = _doc_text("PARITY_MATRIX.md")
    missing_catalog: list = []
    missing_matrix: list = []
    for key, module in DEVICE_BATTERIES:
        for row in module.SPEC["standards"]:
            std = row["standard"]
            if std not in catalog:
                missing_catalog.append(f"{key}:{std}")
            if std not in matrix:
                missing_matrix.append(f"{key}:{std}")
    module_standards = {row["standard"] for _, module in DEVICE_BATTERIES
                        for row in module.SPEC["standards"]}
    extra_catalog = [s for s in _doc_standards(catalog)
                     if s not in module_standards]
    extra_matrix = [s for s in _doc_standards(matrix)
                    if s not in module_standards]
    outputs["missing_from_catalog"] = missing_catalog
    outputs["missing_from_matrix"] = missing_matrix
    outputs["extra_from_catalog"] = extra_catalog
    outputs["extra_from_matrix"] = extra_matrix
    assertions.append(A(
        "PARITY_catalog_carries_the_21_devices", 0,
        len(missing_catalog) + len(extra_catalog),
        not missing_catalog and not extra_catalog,
        f"the two-way check: every module standard appears in "
        f"CORPORATE_BATTERIES.md AND every row 77-97 standard is a module "
        f"standard (missing: {missing_catalog or 'none'}; extra: "
        f"{extra_catalog or 'none'})"))
    assertions.append(A(
        "PARITY_matrix_carries_the_21_devices", 0,
        len(missing_matrix) + len(extra_matrix),
        not missing_matrix and not extra_matrix,
        f"the two-way check: every module standard appears in "
        f"PARITY_MATRIX.md AND every row 77-97 standard is a module standard "
        f"(missing: {missing_matrix or 'none'}; extra: "
        f"{extra_matrix or 'none'})"))

    # -- the tally: 76 + 21 = 97, all met -----------------------------------
    tally_ok = ("97" in catalog and "97" in matrix)
    outputs["catalog_items"] = FULL_CATALOG
    outputs["catalog_met"] = CATALOG_ITEMS + n_pass
    assertions.append(A(
        "PARITY_full_catalog_tally_is_97", FULL_CATALOG,
        CATALOG_ITEMS + n_pass, tally_ok and CATALOG_ITEMS + n_pass == FULL_CATALOG,
        "the 76-item catalog + the 21 per-device batteries = 97 items; both "
        "parity docs carry the 97 tally; all met"))

    outputs.update({
        "n_devices": DEVICE_COUNT,
        "n_pass_devices": n_pass,
        "n_rows": sum(d["n_rows"] for d in outputs["devices"].values()),
        "n_pass_rows": sum(d["n_pass_rows"] for d in outputs["devices"].values()),
        "n_check_assertions": sum(d["n_check_assertions"]
                                  for d in outputs["devices"].values()),
        "n_pass_check_assertions": sum(d["n_pass_check_assertions"]
                                       for d in outputs["devices"].values()),
    })

    findings = [
        f"{n_pass}/{DEVICE_COUNT} per-device batteries PASS; "
        f"{outputs['n_pass_rows']}/{outputs['n_rows']} standard rows; "
        f"{outputs['n_pass_check_assertions']}/{outputs['n_check_assertions']} "
        f"checks.",
        f"The parity closes: the {CATALOG_ITEMS}-item catalog + the "
        f"{DEVICE_COUNT} devices = {FULL_CATALOG} items, all met.",
        "Every device's battery carries its spoken drop + its wave-mode "
        "substitute (never a silent pass).",
    ]
    return make_result(
        "parity_device_batteries",
        f"rows 77-{FULL_CATALOG}: the {DEVICE_COUNT} per-device corporate "
        f"batteries (CONVERTED + MET)",
        assertions, outputs, findings,
        inputs={"catalog": str(_PARITY_DIR / "CORPORATE_BATTERIES.md"),
                "matrix": str(_PARITY_DIR / "PARITY_MATRIX.md"),
                "devices": "battery/corporate/devices/"},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    r = finalize(run_device_batteries_parity())
    print(f"[parity_device_batteries] {'PASS' if r['pass'] else 'FAIL'}  "
          f"({r['n_pass']}/{r['n_assertions']})")
    for a in r["assertions"]:
        print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
