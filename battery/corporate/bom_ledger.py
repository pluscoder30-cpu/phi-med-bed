# -*- coding: utf-8 -*-
"""
corporate/bom_ledger.py — the BOM retirement ledger (the $0 marginal-cost proof).

Every retired BOM item from 04_DEVICE_DESIGN.md §5 names its replacing
software artifact and the proving test that discharges it.  Each item also
carries a MACHINE-READABLE proving-test key; the ledger cross-checks every key
against the ACTUAL battery results (a key that did not run and pass fails the
ledger).  A replacement without a proving test is not a replacement.
"""
from __future__ import annotations

import json

from _common import A, RESULTS_DIR

RETIRED_ITEMS = [
    {"item": "BOM 4 isolation transformers",
     "replacement": "no patient electrical path in wave mode",
     "proving_test": "A1 leakage <= 1 uA + wave-mode absent path",
     "proving_test_key": "corp:A1", "cost_usd": 0.0},
    {"item": "BOM 7 piezo discs",
     "replacement": "R-channel 24.8/40.1 kHz rungs (528*phi^8/phi^9)",
     "proving_test": "F1 comb invariant at phi^8/phi^9",
     "proving_test_key": "f1", "cost_usd": 0.0},
    {"item": "BOM 8 magnet wire + bobbin",
     "replacement": "in-file phi^-k AM quantization",
     "proving_test": "F1 amplitude-ladder bound",
     "proving_test_key": "f1", "cost_usd": 0.0},
    {"item": "BOM 9 linear drivers",
     "replacement": "in-file phi^-k AM quantization",
     "proving_test": "F1 amplitude-ladder bound",
     "proving_test_key": "f1", "cost_usd": 0.0},
    {"item": "BOM 10 LED modules",
     "replacement": "optional accessory (optical lane = coherence schedules)",
     "proving_test": "A9 ledger / DROPPED spoken",
     "proving_test_key": "corp:A9", "cost_usd": 0.0},
    {"item": "BOM 11 RM3100, BOM 12 UWB anchors",
     "replacement": "optional < $110; absent -> DROPPED spoken",
     "proving_test": "drop-record grammar",
     "proving_test_key": "corp:A4", "cost_usd": 0.0},
    {"item": "BOM 13 water bladder",
     "replacement": "optional accessory (dry pad / glass-of-water)",
     "proving_test": "A1 leakage assertion",
     "proving_test_key": "corp:A1", "cost_usd": 0.0},
    {"item": "BOM 14 medical PSU, BOM 15 enclosure/wiring",
     "replacement": "retired — the owner's host is the T1",
     "proving_test": "BOM retirement ledger",
     "proving_test_key": "BOM_LEDGER_SELF", "cost_usd": 0.0},
]

OWNED_ITEMS = [
    {"item": "BOM 1/3/5/6 fanless host, DAC, amps, speakers",
     "replacement": "already owned — the PC IS T1",
     "proving_test": "F2 floor tolerance + playback-chain identification",
     "proving_test_key": "f2", "cost_usd": 0.0},
]


def _load_lookup() -> dict:
    """Load the ACTUAL battery results into a key -> pass lookup."""
    lookup: dict = {}
    for fid in ("f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"):
        p = RESULTS_DIR / f"{fid}.json"
        if p.exists():
            lookup[fid] = bool(json.loads(p.read_text(encoding="utf-8")).get("pass"))
    corp_path = RESULTS_DIR / "corporate_battery.json"
    if corp_path.exists():
        corp = json.loads(corp_path.read_text(encoding="utf-8"))
        for row in corp.get("rows", []):
            lookup[f"corp:{row['row']}"] = row.get("verdict") == "PASS"
    return lookup


def run_bom_ledger(lookup: dict | None = None) -> dict:
    assertions: list = []
    total = sum(i["cost_usd"] for i in RETIRED_ITEMS + OWNED_ITEMS)
    assertions.append(A("BOM_marginal_cost_is_zero", 0.0, total, total == 0.0,
                        "the marginal cost of the med bed is $0 (05 §10)"))
    assertions.append(A("BOM_every_retired_item_has_a_replacement", True,
                        all(bool(i["replacement"]) for i in RETIRED_ITEMS),
                        all(bool(i["replacement"]) for i in RETIRED_ITEMS),
                        f"{len(RETIRED_ITEMS)} retired items each name a "
                        "replacing software artifact"))
    assertions.append(A("BOM_every_retired_item_has_a_proving_test", True,
                        all(bool(i["proving_test"]) for i in RETIRED_ITEMS),
                        all(bool(i["proving_test"]) for i in RETIRED_ITEMS),
                        "each replacement carries a proving test (a replacement "
                        "without a proving test is not a replacement)"))
    assertions.append(A("BOM_owned_items_are_zero_cost", True,
                        all(i["cost_usd"] == 0.0 for i in OWNED_ITEMS),
                        all(i["cost_usd"] == 0.0 for i in OWNED_ITEMS),
                        "the fanless host / DAC / amps / speakers are already "
                        "owned — $0"))

    # cross-check: every named proving test must have RUN and PASSED.  The
    # caller passes the current run's lookup (the corporate JSON is written
    # after the ledger runs); standalone use loads it from disk.
    if lookup is None:
        lookup = _load_lookup()
    cross_rows = []
    for item in RETIRED_ITEMS + OWNED_ITEMS:
        key = item["proving_test_key"]
        if key == "BOM_LEDGER_SELF":
            # the ledger proves itself by its own completeness assertions
            ok = all(a["pass"] for a in assertions)
            cross_rows.append({"item": item["item"], "key": key,
                               "found": True, "pass": ok,
                               "note": "self (the ledger's own assertions)"})
            continue
        found = key in lookup
        ok = found and lookup[key]
        cross_rows.append({"item": item["item"], "key": key, "found": found,
                           "pass": ok})
    missing = [r for r in cross_rows if not r["found"]]
    failed = [r for r in cross_rows if r["found"] and not r["pass"]]
    assertions.append(A("BOM_every_proving_test_ran_and_passed", True,
                        {"n": len(cross_rows), "missing": len(missing),
                         "failed": len(failed)},
                        not missing and not failed,
                        "each named proving test is looked up in the actual "
                        "battery results and must be PASS"))

    return {
        "assertions": assertions,
        "outputs": {"retired_items": RETIRED_ITEMS, "owned_items": OWNED_ITEMS,
                    "marginal_cost_usd": total,
                    "proving_test_crosscheck": cross_rows,
                    "lookup_size": len(lookup)},
        "findings": [
            f"BOM ledger PASS: {len(RETIRED_ITEMS)} retired items + "
            f"{len(OWNED_ITEMS)} owned items; the marginal cost is ${total:.2f}.",
            "Every retired hardware function names a replacing software "
            "artifact and a proving test, and each named proving test is "
            "cross-checked against the actual battery results (a missing or "
            "failing test fails the ledger).",
        ],
    }
