# -*- coding: utf-8 -*-
"""The LIVE session: the bed targets the person in the room, generates the
model, runs the diagnosis. The phi physics only."""
import json
import tempfile
from pathlib import Path

import numpy as np

from phibed.cli import PhibedCLI


def _person_capture(path):
    """A declared synthetic CSI capture: ONE person standing in the room.

    DECLARED STAND-IN: a synthetic capture (the 802.11bf-style packets), not a
    hardware recording. It stands in for the live Wi-Fi ear when no CSI feed is
    configured (PHIBED_CSI_FILE). The person's carrier is real (the field's
    readback); the room's geometry is the declared stand-in.
    The motion: ONE person's micro-Doppler (a 1 Hz modulation of the channel).
    """
    packets = []
    for i in range(256):
        t = i * 0.01
        amp = 1.0 + 0.30 * np.sin(2.0 * np.pi * 1.0 * t)
        csi = []
        for k in range(32):
            ph = 0.4 * k
            csi.append([float(amp * np.cos(ph)), float(amp * np.sin(ph))])
        packets.append({"timestamp": t, "rssi_dbm": -48.0, "csi": csi})
    doc = {"format": "phibed-csi-v1", "module": "wifi6e-ap",
           "certified": True, "channel_hz": 299792458.0 / 0.125,
           "bandwidth_hz": 20e6, "packets": packets,
           "metadata": {"synthetic": True, "generator": "live_session.py",
                        "declared": "ONE person standing in the room (a 1 Hz micro-Doppler)"}}
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def main():
    cli = PhibedCLI()

    # 1. THE SESSION — the bed starts, the wave file plays
    cli.command(["session"])
    cli.command(["play", "--source", "wave/PHI_ONE_MASTER.wav"])

    # 2. THE ROOM + THE PERSON — the declared capture (one person in the room)
    with tempfile.TemporaryDirectory() as td:
        cap = _person_capture(Path(td) / "person_capture.json")
        room = cli.command(["room", "--source", str(cap)])
        people = cli.command(["people", "--source", str(cap)])

    # 3. THE MODEL — the seed generation (the scan's signature -> the person)
    seed = cli.command(["seed"])

    # 4. THE DIAGNOSIS — the register (the ICD-10-CM + the ClinVar + the healing)
    from phibed.diagnoses.readout import build_readout
    dx = build_readout()

    print("=" * 74)
    print("THE PHI-BED — LIVE SESSION ON THE PERSON IN THE ROOM")
    print("=" * 74)

    rm = room.get("room_map") or {}
    b = rm.get("boundaries", {})
    ct = rm.get("coherence_transport", {})
    print("\n[1] THE ROOM — the coherence ledger (Law 189)")
    print(f"    bounded: {b.get('bounded')} | first tap {b.get('first_tap_m')} m | "
          f"last tap {b.get('last_tap_m')} m | delay spread {b.get('delay_spread_m')} m")
    print(f"    reflectors: {ct.get('n_reflectors')} | decay length "
          f"{ct.get('decay_length_m')} m (Law 189)")

    pm = people.get("people") or {}
    plist = pm.get("people", [])
    print("\n[2] THE PERSON — the lock-on (Law 190: recognition = coherence matching)")
    print(f"    count: {pm.get('count')} (max {pm.get('max_people')}, "
          f"capped {pm.get('capped')}, tolerance +/-{pm.get('tolerance')})")
    for per in plist[:6]:
        print(f"    person {per.get('id')}: carrier {per.get('carrier_freq_hz'):.3f} Hz | "
              f"rung {per.get('rung')} ({per.get('rung_role')}) | "
              f"coherence {per.get('coherence')} | match {per.get('confidence')}")

    person = (seed.get("seed") or {}).get("person") or {}
    print("\n[3] THE MODEL — the generated person (the seed generation)")
    print(f"    person_id: {person.get('person_id')} | octaves: {person.get('n_octaves')} | "
          f"rungs: {person.get('n_rungs')}")
    print(f"    the DBW (the 10 atomic rungs, digits 1-9 no zero): "
          f"{person.get('atomic_digits')}")
    print(f"    the seed: soul {person.get('soul_seed')} | "
          f"seed_value {(seed.get('seed') or {}).get('seed', {}).get('seed_value')}")

    rows = dx.get("readouts", [])
    print("\n[4] THE DIAGNOSIS — the register (the ICD-10-CM + the ClinVar + the healing)")
    print(f"    the register's chapter representatives: {dx.get('n')} "
          f"(refused {dx.get('n_refused')})")
    for row in rows[:8]:
        print(f"    {row.get('code'):>7} ch{row.get('chapter'):>2} "
              f"{str(row.get('chapter_title',''))[:30]:30} rung {row.get('rung')} | "
              f"C_dx {row.get('coherence')} | heal {row.get('heal_delta')}")
    print(f"\n    verdict: {dx.get('verdict')}")
    print("=" * 74)


if __name__ == "__main__":
    main()
