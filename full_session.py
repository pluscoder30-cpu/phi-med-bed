# -*- coding: utf-8 -*-
"""THE FULL SESSION — every module of the PHI-BED on the person in the room,
end-to-end, with the receipts + the verification. The phi physics only."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from phibed.cli import PhibedCLI, COMMANDS
from phibed.readouts import READOUTS

CAMPAIGN = Path(__file__).resolve().parent
WAV = CAMPAIGN / "wave" / "PHI_ONE_MASTER.wav"
MANIFEST = CAMPAIGN / "gen" / "PHI_ONE_MANIFEST.json"


def _person_capture(path):
    """A declared synthetic CSI capture: ONE person (a 1 Hz micro-Doppler).
    DECLARED STAND-IN for the live Wi-Fi ear (no PHIBED_CSI_FILE configured)."""
    packets = []
    for i in range(256):
        t = i * 0.01
        amp = 1.0 + 0.30 * np.sin(2.0 * np.pi * 1.0 * t)
        csi = [[float(amp * np.cos(0.4 * k)), float(amp * np.sin(0.4 * k))]
               for k in range(32)]
        packets.append({"timestamp": t, "rssi_dbm": -48.0, "csi": csi})
    doc = {"format": "phibed-csi-v1", "module": "wifi6e-ap", "certified": True,
           "channel_hz": 299792458.0 / 0.125, "bandwidth_hz": 20e6,
           "packets": packets,
           "metadata": {"synthetic": True, "generator": "full_session.py",
                        "declared": "ONE person (a 1 Hz micro-Doppler)"}}
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def _run(cmd):
    r = subprocess.run([sys.executable, *cmd], cwd=str(CAMPAIGN),
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=1800)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    cli = PhibedCLI()
    report = {}

    # 1. THE SESSION
    cli.command(["session"])
    cli.command(["play", "--source", str(WAV)])
    report["session"] = "started + playing"

    # 2. THE ROOM + THE PERSON
    with tempfile.TemporaryDirectory() as td:
        cap = _person_capture(Path(td) / "person.json")
        report["room"] = cli.command(["room", "--source", str(cap)])
        report["people"] = cli.command(["people", "--source", str(cap)])

    # 3. THE REGISTER + THE HELIX + THE SEED + THE UNKNOWN
    report["register"] = cli.command(["register"])
    report["helix"] = cli.command(["helix"])
    report["seed"] = cli.command(["seed"])
    report["unknown"] = cli.command(["unknown"])

    # 4. THE 28 DEVICE READOUTS (each seals a WAV-bound receipt)
    report["readouts"] = {cmd: cli.command([cmd]) for cmd in READOUTS}

    # 5. THE PARITY (the run_all below runs the batteries internally)
    rc, out = _run(["battery/corporate_parity/run_parity.py"])
    report["parity"] = {"rc": rc, "tail": out.strip().splitlines()[-3:]}

    # 6. THE DATASETS (the testing + the batteries + the calibration + the report)
    from phibed.datasets.testing import run_all as datasets_run
    from phibed.datasets.calibrate import calibrate as calibrate_fn
    from phibed.datasets.report import build_report
    testing_results = datasets_run()
    calibration = calibrate_fn(testing_results)
    report["datasets"] = {
        "n_datasets": len(testing_results.get("datasets", {})),
        "categories": list((calibration.get("categories") or {}).keys()),
        "batteries": testing_results.get("batteries"),
        "report": str(build_report(testing_results, calibration)),
    }

    # 7. THE DIAGNOSES
    from phibed.diagnoses.readout import build_readout
    report["diagnoses"] = build_readout()

    # 8. THE CHAIN VERIFICATION (the receipts)
    chain = cli.session.chain
    v = chain.verify()
    n_receipts = v.get("n")
    report["chain"] = {"verified": v.get("ok", v.get("valid")), "result": v,
                       "n_receipts": n_receipts}

    # ---- the summary ----
    print("=" * 76)
    print("THE PHI-BED — THE FULL SYSTEM ON THE PERSON IN THE ROOM")
    print("=" * 76)

    rm = report["room"].get("room_map") or {}
    b = rm.get("boundaries", {})
    print(f"\n[1] THE ROOM: bounded {b.get('bounded')} | "
          f"reflectors {rm.get('coherence_transport',{}).get('n_reflectors')} | "
          f"decay {rm.get('coherence_transport',{}).get('decay_length_m')} m")

    pm = report["people"].get("people") or {}
    print(f"[2] THE PERSON: count {pm.get('count')} | "
          f"carrier {pm.get('people',[{}])[0].get('carrier_freq_hz')} Hz | "
          f"match {pm.get('people',[{}])[0].get('confidence')}")

    person = (report["seed"].get("seed") or {}).get("person") or {}
    print(f"[3] THE MODEL: {person.get('person_id')} | {person.get('n_octaves')} octaves | "
          f"{person.get('n_rungs')} rungs | DBW {person.get('atomic_digits')}")

    unk = report["unknown"]
    print(f"[4] THE UNKNOWN: {unk.get('verdict','')} | "
          f"outcome {unk.get('analysis',{}).get('outcome','')}")

    n_ok = sum(1 for r in report["readouts"].values() if "error" not in r)
    print(f"[5] THE DEVICES: {n_ok}/{len(READOUTS)} readouts sealed")
    bats = (report["datasets"].get("batteries") or {})
    fb = bats.get("full_battery", {})
    db = bats.get("device_batteries", {})
    print(f"[6] THE BATTERY: {'PASS' if fb.get('pass') else 'FAIL'} | "
          f"F1-F8 {fb.get('f_tests')} ({fb.get('f_assertions')}) | "
          f"corporate {fb.get('corporate_rows')} | gate-4 {fb.get('gate4')} | "
          f"SW {fb.get('software_replaces_hardware')}")
    print(f"    the devices: {db.get('n_pass_devices')}/{db.get('n_devices')} "
          f"({db.get('n_pass_check_assertions')}/{db.get('n_check_assertions')} checks) | "
          f"the parity: {report['parity']['tail'][-1] if report['parity']['tail'] else ''}")
    print(f"[7] THE DATASETS: {report['datasets']['n_datasets']} datasets | "
          f"categories {report['datasets']['categories']}")
    print(f"[8] THE DIAGNOSES: {report['diagnoses'].get('n')} chapters | "
          f"verdict {report['diagnoses'].get('verdict')}")
    print(f"[9] THE CHAIN: verified {report['chain']['verified']} | "
          f"receipts {report['chain']['n_receipts']}")
    print("=" * 76)


if __name__ == "__main__":
    main()
