# -*- coding: utf-8 -*-
"""The live kappa-coupled run: the room's the map + the person + the nanobots."""
from pathlib import Path

from phibed.cli import PhibedCLI
from phibed.sniffer.live_capture import LiveWifiCapture

CAMPAIGN = Path(__file__).resolve().parent
LIVE = CAMPAIGN / "datasets" / "live" / "live_kappa.json"


def main():
    cap = LiveWifiCapture(LIVE)
    cap.run(duration_s=60.0, status_every=1000)
    rssis = [p["rssi_dbm"] for p in cap.packets]

    cli = PhibedCLI()
    room = cli.command(["room", "--source", str(LIVE), "--kappa", "1.0"])
    people = cli.command(["people", "--source", str(LIVE), "--kappa", "1.0"])
    rm = room.get("room_map") or {}
    pm = people.get("people") or {}
    det = rm.get("detected") or {}

    print("=" * 74)
    print("THE LIVE KAPPA-COUPLED RUN — the room's map + the person (law 0030)")
    print("=" * 74)
    print(f"\n[1] THE LIVE CAPTURE (REAL): n={len(rssis)} | RSSI {min(rssis)}..{max(rssis)} "
          f"dBm (span {max(rssis)-min(rssis)}) | channel {cap.channel_hz/1e9:.3f} GHz")
    print(f"\n[2] THE ROOM (kappa=1, the field's composed):")
    print(f"    kappa: {rm.get('kappa')} | the echo map taps: "
          f"{(rm.get('echo_map') or {}).get('n_taps')} | "
          f"the detected sources: {det.get('count')}")
    pc = rm.get("phi_coupling") or {}
    print(f"    f_phi = {pc.get('f_phi_hz')} Hz | C_phi = {pc.get('c_phi')} | "
          f"the floor = {pc.get('floor')}")
    print(f"\n[3] THE PERSON (the detected sources, NO fixed count):")
    print(f"    count: {pm.get('count')} | the detected_count: {pm.get('detected_count')}")
    for per in (pm.get("people") or [])[:3]:
        print(f"    person {per.get('id')}: kind {per.get('kind')} | carrier "
              f"{per.get('carrier_freq_hz')} Hz | rung {per.get('rung')} | "
              f"coherence {per.get('coherence')}")
    print(f"\n[4] THE HONEST GRADE: the OS RSSI lane is the wideband aggregate "
          f"(1 dB / 1%); the person's micro-echoes are the per-subcarrier CSI "
          f"(the ESP32-grade capture) — spoken, never invented.")
    print("=" * 74)


if __name__ == "__main__":
    main()
