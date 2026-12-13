# -*- coding: utf-8 -*-
"""
battery/software_replaces_hardware.py — the software-replaces-hardware table.

Every retired hardware function from PLAN.md §4 (04_DEVICE_DESIGN.md §2/§5)
names a replacing software artifact and a proving test.  The verdict for each
row is computed from the ACTUAL battery / sim results: a row is PASS only if
every proving test it names is PASS.  A replacement without a proving test is
not a replacement.

Read-only w.r.t. PLAN.md / MAP.md / RESEARCH.md / SIMS/.
"""
from __future__ import annotations

import json

from _common import A, write_result, finalize, RESULTS_DIR, SIMS_RESULTS

# The 18 PLAN §4 rows.  Each proving_test is a key into the result lookup:
#   f1..f7            -> battery/results/fN.json
#   corp:A1..A24      -> corporate_battery.json rows
#   gate4:a..d        -> gate4_closures.json closures
#   sim:s3, sim:s7    -> SIMS/results/sN.json
VERDICT_ROWS = [
    {"hw_function": "T2 ESP32-S3 safety tier: 8-ch coil current control, duty gate, watchdogs, E-stop (§2.1)",
     "replaced_by": "Caps amplitude-encoded in the FILE; battery/f_tests.py + exposure_cap_table.py verify the file (the device cannot exceed the file)",
     "proving_tests": ["f1", "f4", "corp:A5", "corp:A7", "corp:A19"],
     "test_type": "measurement",
     "note": "F1/F4/A7/A19 are measurements; A5 is a declaration (no coil)."},
    {"hw_function": "Beat-lane hardware: DAC, isolation transformers, Class-D amps, speakers, piezo (§2.2)",
     "replaced_by": "Owner's existing playback chain (the PC IS T1)",
     "proving_tests": ["f1", "f2"], "test_type": "measurement", "note": ""},
    {"hw_function": "Ladder coil + 8 linear driver channels, I0*phi^-k (§2.3)",
     "replaced_by": "In-file phi^-k amplitude-ladder quantization",
     "proving_tests": ["f1"], "test_type": "measurement", "note": ""},
    {"hw_function": "Duty-cycle gate, hardware (§2.2/§3)",
     "replaced_by": "Encoded silence windows in chapter 3",
     "proving_tests": ["f4"], "test_type": "measurement", "note": ""},
    {"hw_function": "Super-field mode, 250 uT coil (§2.3)",
     "replaced_by": "Chapter-4 replay at owner-selected playback gain; magnetic role declared, not oversold",
     "proving_tests": ["corp:A5"], "test_type": "declaration",
     "note": "DECLARATION: there is no coil in wave mode, so the magnetic role is a declared statement; the playback-gain envelope is a real table assertion."},
    {"hw_function": "Light lane, 660/850 nm LEDs (§2.4)",
     "replaced_by": "Optional accessory; optical-lane functions as coherence schedules",
     "proving_tests": ["corp:A9"], "test_type": "measurement",
     "note": "A9 computes the fluence from the declared lamp parameters."},
    {"hw_function": "Water pad, vinyl bladder (§2.7)",
     "replaced_by": "Optional accessory (dry pad / glass-of-water)",
     "proving_tests": ["corp:A1"], "test_type": "measurement",
     "note": "A1 now tests the WAVE-MODE replacement (no patient electrical path) plus the accessory-present netlist."},
    {"hw_function": "Sense lane: RM3100, UWB, mmWave, OPM, Rydberg (§2.5)",
     "replaced_by": "Software ears; mag/UWB optional",
     "proving_tests": ["corp:A4", "corp:A20", "sim:s3", "sim:s7"],
     "test_type": "measurement",
     "note": "The ear-drop-record grammar is the S3 session machine (LIVE/DROPPED, spoken)."},
    {"hw_function": "Gateway lane, 8165 client (§2.6)",
     "replaced_by": "Software client (healing_transmission.py grammar)",
     "proving_tests": ["f3"], "test_type": "measurement",
     "note": "F3 now sends a REAL packet through a gateway-8165 loopback using the real healing_transmission.py grammar."},
    {"hw_function": "Power & safety chain: medical PSU, battery bridge, T2 watchdog, E-stop (§2.8)",
     "replaced_by": "E-stop = de-coherence (stop = rung-0); watchdog = process supervisor + F5",
     "proving_tests": ["f5", "corp:A3", "sim:s3"],
     "test_type": "measurement",
     "note": "stop = rung-0 is the S3 session machine."},
    {"hw_function": "BOM 1/3/5/6 fanless host, DAC, amps, speakers (§5)",
     "replaced_by": "Already owned — $0",
     "proving_tests": ["f2"], "test_type": "measurement", "note": ""},
    {"hw_function": "BOM 4 isolation transformers (§5)",
     "replaced_by": "Retired — no patient electrical path in wave mode",
     "proving_tests": ["corp:A1", "corp:A18"], "test_type": "measurement", "note": ""},
    {"hw_function": "BOM 7 piezo discs (§5)",
     "replaced_by": "R-channel 24.8/40.1 kHz rungs (528*phi^8/phi^9)",
     "proving_tests": ["f1"], "test_type": "measurement", "note": ""},
    {"hw_function": "BOM 8 magnet wire + bobbin, BOM 9 linear drivers (§5)",
     "replaced_by": "Retired — in-file AM quantization",
     "proving_tests": ["f1"], "test_type": "measurement", "note": ""},
    {"hw_function": "BOM 10 LED modules (§5)",
     "replaced_by": "Optional accessory",
     "proving_tests": ["corp:A9"], "test_type": "measurement",
     "note": "A9 computes the fluence from the declared lamp parameters."},
    {"hw_function": "BOM 11 RM3100, BOM 12 UWB anchors (§5)",
     "replaced_by": "Optional < $110; absent -> DROPPED spoken",
     "proving_tests": ["corp:A4", "sim:s3", "sim:s7"],
     "test_type": "measurement",
     "note": "The ear-drop-record grammar is the S3 session machine (LIVE/DROPPED, spoken)."},
    {"hw_function": "BOM 13 water bladder (§5)",
     "replaced_by": "Optional accessory",
     "proving_tests": ["corp:A1"], "test_type": "measurement",
     "note": "A1 tests the wave-mode absent patient electrical path."},
    {"hw_function": "BOM 14 medical PSU, BOM 15 enclosure/wiring (§5)",
     "replaced_by": "Retired — $0",
     "proving_tests": ["corp:BOM_ledger"], "test_type": "measurement",
     "note": "The BOM ledger cross-checks every named proving test against the actual results."},
]


def _load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build_lookup(f_results: dict, corp_results: dict, gate4_results: dict) -> dict:
    lookup: dict = {}
    for fid, res in f_results.items():
        lookup[fid] = bool(res.get("pass"))
    for row in corp_results.get("rows", []):
        lookup[f"corp:{row['row']}"] = row["verdict"] == "PASS"
    bom = corp_results.get("bom_ledger", {})
    if bom:
        lookup["corp:BOM_ledger"] = all(a["pass"] for a in bom.get("assertions", []))
    for key, closure in gate4_results.get("closures", {}).items():
        lookup[f"gate4:{key.split('_')[0]}"] = bool(closure.get("pass"))
    for sid in ("s3", "s7"):
        p = SIMS_RESULTS / f"{sid}.json"
        if p.exists():
            d = _load_json(p)
            lookup[f"sim:{sid}"] = bool(d.get("pass"))
    return lookup


def build_verdict_table(f_results: dict, corp_results: dict,
                        gate4_results: dict) -> dict:
    lookup = build_lookup(f_results, corp_results, gate4_results)
    rows: list = []
    top_assertions: list = []
    for i, row in enumerate(VERDICT_ROWS, start=1):
        tests = row["proving_tests"]
        verdicts = {t: lookup.get(t) for t in tests}
        missing = [t for t, v in verdicts.items() if v is None]
        ok = (not missing) and all(v for v in verdicts.values())
        rows.append({
            "n": i,
            "hw_function": row["hw_function"],
            "replaced_by": row["replaced_by"],
            "proving_tests": tests,
            "proving_test_verdicts": {t: ("PASS" if v else "FAIL")
                                      for t, v in verdicts.items()},
            "test_type": row["test_type"],
            "note": row["note"],
            "missing_tests": missing,
            "verdict": "PASS" if ok else "FAIL",
        })
        top_assertions.append(A(f"SW-{i:02d}_{'PASS' if ok else 'FAIL'}",
                                "PASS", "PASS" if ok else "FAIL", ok,
                                f"{row['hw_function'][:60]}... -> "
                                + ", ".join(tests)))
    n_pass = sum(1 for r in rows if r["verdict"] == "PASS")
    data = {
        "id": "software_replaces_hardware",
        "title": "the software-replaces-hardware verdict table (PLAN §4)",
        "rows": rows,
        "assertions": top_assertions,
        "outputs": {
            "n_rows": len(rows),
            "n_pass": n_pass,
            "n_fail": len(rows) - n_pass,
            "verdict": "PASS" if n_pass == len(rows) else "FAIL",
            "n_measurement_rows": sum(1 for r in rows if r["test_type"] == "measurement"),
            "n_declaration_rows": sum(1 for r in rows if r["test_type"] == "declaration"),
            "lookup": lookup,
        },
        "physics_findings": [
            f"{n_pass}/{len(rows)} retired hardware functions are replaced by "
            "a software artifact with a PASSING proving test.",
            f"{sum(1 for r in rows if r['test_type'] == 'measurement')} rows "
            f"are measurements; {sum(1 for r in rows if r['test_type'] == 'declaration')} "
            "rows are declarations (no measurement runs — the magnetic-role "
            "row is a declaration, not a measurement).",
            "A replacement without a proving test is not a replacement: every "
            "row names its tests and the verdict is computed from the actual "
            "battery / sim results.",
        ],
    }
    finalize(data)
    write_result("software_replaces_hardware", data)
    verdict = "PASS" if data["pass"] else "FAIL"
    print(f"[software_replaces_hardware] {verdict}  "
          f"({data['n_pass']}/{data['n_assertions']} rows)  {data['title']}")
    return data


if __name__ == "__main__":
    # standalone: load the results that exist
    f_results = {}
    for fid in ("f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"):
        p = RESULTS_DIR / f"{fid}.json"
        if p.exists():
            f_results[fid] = _load_json(p)
    corp = _load_json(RESULTS_DIR / "corporate_battery.json")
    gate4 = _load_json(RESULTS_DIR / "gate4_closures.json")
    build_verdict_table(f_results, corp, gate4)
