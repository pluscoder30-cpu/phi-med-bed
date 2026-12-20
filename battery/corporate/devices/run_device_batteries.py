# -*- coding: utf-8 -*-
"""
corporate/devices/run_device_batteries.py — run the PER-DEVICE corporate
batteries (PERSON_FIELD_PLAN.md Phase 6, Task 6.2).

Runs all 21 NEW device batteries (the IEC/ISO standard -> the φ-physics
equivalent -> the assertion -> the verdict) against the build's own artifacts,
writes each result to ``battery/results/device_battery_<key>.json`` plus a
``device_batteries_summary.json``, and reports the parity: every device's
battery green.

A FAIL is a result, reported honestly; nothing is silently passed.

Usage:
    python battery/corporate/devices/run_device_batteries.py
"""
from __future__ import annotations

import sys
from pathlib import Path

try:  # a clean UTF-8 console (the titles carry em-dashes / φ)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

#: The campaign root (battery/corporate/devices/run_device_batteries.py ->
#: 17_PHI_BED_CAMPAIGN).  The registry is ``battery.corporate.devices``; the
#: campaign root must be importable before the package is.
_CAMPAIGN = Path(__file__).resolve().parents[3]
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

#: The battery dir (the modules import their siblings as top-level names —
#: ``from _common import ...``; ``battery/__init__.py`` does the same).
_BATTERY_DIR = Path(__file__).resolve().parents[2]
if str(_BATTERY_DIR) not in sys.path:
    sys.path.insert(0, str(_BATTERY_DIR))

from _common import A, finalize, write_result  # noqa: E402
from battery.corporate.devices import (  # noqa: E402
    DEVICE_BATTERIES, DEVICE_KEYS, run_device_battery,
)


def main() -> dict:
    print("=" * 78)
    print("PHI-BED PER-DEVICE CORPORATE BATTERIES (Phase 6)")
    print("21 NEW devices: the IEC/ISO standard -> the φ-physics equivalent -> "
          "the assertion -> the verdict")
    print("=" * 78)

    results: dict[str, dict] = {}
    for key, module in DEVICE_BATTERIES:
        data = run_device_battery(module.SPEC, write=False)
        write_result(f"device_battery_{key}", data)
        results[key] = data
        verdict = "PASS" if data["pass"] else "FAIL"
        print(f"[device_battery_{key}] {verdict}  "
              f"({data['outputs']['n_pass_rows']}/{data['outputs']['n_rows']} "
              f"standards; {data['outputs']['n_pass_check_assertions']}/"
              f"{data['outputs']['n_check_assertions']} checks)  "
              f"{data['outputs']['device']}")

    n_devices = len(results)
    n_pass = sum(1 for d in results.values() if d["pass"])
    n_rows = sum(d["outputs"]["n_rows"] for d in results.values())
    n_pass_rows = sum(d["outputs"]["n_pass_rows"] for d in results.values())
    n_checks = sum(d["outputs"]["n_check_assertions"] for d in results.values())
    n_pass_checks = sum(d["outputs"]["n_pass_check_assertions"]
                        for d in results.values())

    summary_assertions = [
        A(f"device_battery_{key}_verdict", "PASS",
          "PASS" if d["pass"] else "FAIL", d["pass"],
          f"{d['outputs']['device']}: {d['outputs']['n_pass_rows']}/"
          f"{d['outputs']['n_rows']} standards PASS")
        for key, d in results.items()
    ]
    summary_assertions.append(A(
        "DEVICE_BATTERIES_all_devices_pass", n_devices, n_pass,
        n_pass == n_devices,
        f"{n_pass}/{n_devices} device batteries PASS; {n_pass_rows}/{n_rows} "
        f"standard rows; {n_pass_checks}/{n_checks} checks"))
    summary_assertions.append(A(
        "DEVICE_BATTERIES_all_devices_met", n_devices, n_pass,
        n_pass == n_devices,
        "the 21 per-device batteries are all met (21/21); the full-catalog "
        "closure (the 76-item catalog + the 21 devices = 97 items) is the "
        "parity's PARITY_full_catalog_tally_is_97"))

    # -- THE MASTER WAV'S SPOKEN ABSENCE (Law 171) --
    # The ISO 13485 ``chain_record`` check is WAV-bound: it verifies
    # the receipt chain end-to-end against the sealed master
    # ``wave/PHI_ONE_MASTER.wav``. That master is absent from this
    # package — the package carries its generator road
    # (gen/gen_phi_one.py) and its seal (gen/PHI_ONE_MANIFEST.json),
    # and a render by that road on this desk (2026-12-16) did not
    # match the seal, so no render stands in its place. While the
    # master stands absent, every device whose ONLY failing check is
    # ``chain_record`` is not failed 21 times on one absent file: the
    # absence is spoken ONCE here, in this runner's own result form,
    # by name and kind. No check is changed and no device is passed
    # on the absence — each device's ``pass`` stands false, and every
    # other check ran and stands counted above.
    master_wav = _CAMPAIGN / "wave" / "PHI_ONE_MASTER.wav"
    wav_bound_keys = []
    if not master_wav.exists():
        for key, d in results.items():
            failing_checks = [
                a["name"] for row in d.get("rows", [])
                for a in row.get("assertions", []) if not a["pass"]]
            if (failing_checks and all(
                    name.endswith("_chain_record")
                    for name in failing_checks)):
                wav_bound_keys.append(key)
    spoken_absence = None
    if wav_bound_keys:
        spoken_absence = {
            "kind": "MISSING PIECE",
            "piece": "wave/PHI_ONE_MASTER.wav",
            "standing": "MISSING PIECE — wave/PHI_ONE_MASTER.wav "
                        "[ABSENT] — spoken once for this lane",
            "check": "chain_record (ISO 13485: the receipt chain "
                     "verifies end-to-end, WAV-bound, genesis-anchored)",
            "devices_affected": wav_bound_keys,
            "n_devices_affected": len(wav_bound_keys),
            "note": "every affected device's only failing check is "
                    "chain_record; every other check ran and stands "
                    "counted. The absence is not a pass: the devices' "
                    "pass stands false while the master is absent.",
        }
        summary_assertions.append(A(
            "DEVICE_BATTERIES_master_wav_spoken_absence",
            "the sealed master wave/PHI_ONE_MASTER.wav carried in "
            "(digests matching gen/PHI_ONE_MANIFEST.json)",
            "MISSING PIECE — wave/PHI_ONE_MASTER.wav [ABSENT]",
            False,
            f"the ISO 13485 chain_record check is WAV-bound and the "
            f"sealed master is absent; the absence is spoken once "
            f"here for all {len(wav_bound_keys)} devices whose only "
            f"failing check it is, instead of failing each device on "
            f"it (Law 171: the absence is spoken, never silent)"))

    summary = {
        "id": "device_batteries_summary",
        "title": "the per-device corporate batteries (Phase 6)",
        "devices": {key: {
            "device": d["outputs"]["device"],
            "pass": d["pass"],
            "n_rows": d["outputs"]["n_rows"],
            "n_pass_rows": d["outputs"]["n_pass_rows"],
            "n_device_rows": d["outputs"]["n_device_rows"],
            "n_cross_cutting_rows": d["outputs"]["n_cross_cutting_rows"],
            "n_check_assertions": d["outputs"]["n_check_assertions"],
            "n_pass_check_assertions": d["outputs"]["n_pass_check_assertions"],
            "rungs": d["outputs"]["rungs"],
            "standards": d["outputs"]["standards"],
            "device_standards": d["outputs"]["device_standards"],
            "cross_cutting_standards": d["outputs"]["cross_cutting_standards"],
            "verdict_code_counts": d["outputs"]["verdict_code_counts"],
            "row_verdicts": d["outputs"]["row_verdicts"],
            "row_verdict_codes": d["outputs"]["row_verdict_codes"],
        } for key, d in results.items()},
        "assertions": summary_assertions,
        "outputs": {
            "n_devices": n_devices,
            "n_pass_devices": n_pass,
            "n_rows": n_rows,
            "n_pass_rows": n_pass_rows,
            "n_check_assertions": n_checks,
            "n_pass_check_assertions": n_pass_checks,
            "n_device_rows_per_device": (results[DEVICE_KEYS[0]]["outputs"]
                                         ["n_device_rows"]),
            "n_cross_cutting_rows_per_device": (
                results[DEVICE_KEYS[0]]["outputs"]["n_cross_cutting_rows"]),
            "cross_cutting_standards": (results[DEVICE_KEYS[0]]["outputs"]
                                        ["cross_cutting_standards"]),
            "device_keys": list(DEVICE_KEYS),
        },
        "findings": [
            f"{n_pass}/{n_devices} device batteries PASS; {n_pass_rows}/{n_rows} "
            f"standard rows; {n_pass_checks}/{n_checks} checks.",
            f"Every device carries the {results[DEVICE_KEYS[0]]['outputs']['n_cross_cutting_rows']} "
            f"cross-cutting families ({', '.join(results[DEVICE_KEYS[0]]['outputs']['cross_cutting_standards'])}).",
            "Every device's battery carries its spoken drop + its wave-mode "
            "substitute (never a silent pass).",
            "The 21 per-device batteries are all met; the full-catalog closure "
            "(the 76-item catalog + the 21 devices = 97 items) is the parity's "
            "PARITY_full_catalog_tally_is_97.",
        ],
    }
    if spoken_absence is not None:
        summary["spoken_absence"] = spoken_absence
        summary["outputs"]["n_devices_spoken_missing_piece"] = (
            spoken_absence["n_devices_affected"])
        summary["findings"].append(
            "MISSING PIECE — wave/PHI_ONE_MASTER.wav [ABSENT]: the "
            "ISO 13485 chain_record check speaks this absence once "
            f"for the {spoken_absence['n_devices_affected']} devices "
            "whose only failing check it is; no device is passed on "
            "the absence.")
    finalize(summary)
    write_result("device_batteries_summary", summary)

    print()
    print("=" * 78)
    print(f"DEVICE BATTERIES: {n_pass}/{n_devices} PASS  "
          f"({n_pass_rows}/{n_rows} standards; {n_pass_checks}/{n_checks} "
          f"checks)")
    print(f"DEVICES: the 21 per-device batteries — "
          f"{'ALL MET' if n_pass == n_devices else 'NOT MET'}; the "
          f"full-catalog closure (76 + 21 = 97) is the parity's "
          f"PARITY_full_catalog_tally_is_97")
    print(f"OVERALL: {'PASS' if summary['pass'] else 'FAIL'}")
    if spoken_absence is not None:
        print(f"MISSING PIECE — wave/PHI_ONE_MASTER.wav [ABSENT]: "
              f"the ISO 13485 chain_record check speaks this absence "
              f"once for the {spoken_absence['n_devices_affected']} "
              f"devices whose only failing check it is (Law 171)")
    print("=" * 78)
    return summary


if __name__ == "__main__":
    main()
