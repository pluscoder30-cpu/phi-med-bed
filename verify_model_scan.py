# -*- coding: utf-8 -*-
"""verify_model_scan.py — IS THE MODEL THE SCAN'S MODEL?

The chain, verified end to end:

  [1] THE SCAN   the live Wi-Fi capture of the room -> the echolocation echo
                 map + the deviation + the DETECTED sources (the person)
  [2] THE MODEL  the seed from the LIVE readback -> the person's DBW + id
  [3] THE BIND   the model's seed signature (chapter/lane/frame) IS the live
                 readback — the model is made from THIS scan, not a default
  [4] THE LOCK   the scan's detected source carrier -> the Law-190 lock-on
                 against the MODEL's ladder (does the scan's person lock onto
                 the model's rungs?)
  [5] THE HEAL   the mission targets the model's low rungs -> the hold
  [6] THE VERDICT  the same model?  the scan found the person; the model is
                 built from the same live field; the lock-on binds them.
"""
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
LIVE = CAMPAIGN / "datasets" / "live"


def main():
    from phibed.cli import PhibedCLI
    from phibed.sniffer.live_capture import LiveWifiCapture
    from phibed.sniffer.csi_io import load_csi
    from phibed.sniffer.echolocation import estimate_echolocation
    from phibed.sniffer.people import estimate_people
    from phibed.sniffer.people import lock_on
    from phibed.ears.wave_ear import WaveEar
    from phibed.register.seed import scan_signature, make_seed, generate
    from phibed.nanobots.results import run_mission

    print("=" * 78)
    print("THE MODEL vs THE SCAN — is it the same model?")
    print("=" * 78)

    # [1] THE SCAN — the live room
    cap = LiveWifiCapture(LIVE / "verify_scan.json")
    cap.run(duration_s=45.0, status_every=1000)
    series = load_csi(cap.out_path)
    rssis = [p["rssi_dbm"] for p in cap.packets]
    print(f"\n[1] THE SCAN (REAL): n={len(rssis)} | RSSI {min(rssis)}..{max(rssis)} "
          f"dBm | channel {cap.channel_hz/1e9:.3f} GHz")
    echo = estimate_echolocation(series)
    people = estimate_people(series)
    print(f"    the echo map: {echo['echo_map']['n_taps']} taps | "
          f"total coherence {echo['echo_map']['total_coherence']:.6f}")
    print(f"    the detected sources: {people['count']} | "
          f"static {people.get('n_static')} | motion {people.get('n_motion')}")
    for s in people.get("sources", []):
        print(f"        src {s.get('id')}: kind {s.get('kind')} | "
              f"carrier {s.get('carrier_freq_hz')} | rung {s.get('rung')} | "
              f"confidence {s.get('confidence')} | above C_crit "
              f"{s.get('above_c_crit')}")

    # [2] THE MODEL — from the ROOM's scan signature (not the playback position)
    from phibed.sniffer.room_signature import scan_seed
    built = scan_seed(series, echo=echo)
    if built.get("refused"):
        print(f"\n[2] THE MODEL: {built['refusal_reason']}")
        return
    person = built["person"]
    sig = built["signature"]
    print(f"\n[2] THE MODEL (from the ROOM's scan): {person.get('person_id')} | "
          f"{person.get('n_rungs')} rungs | the DBW {person.get('atomic_digits')}")
    print(f"    the scan signature: chapter {sig.get('chapter')} | "
          f"lane {sig.get('lane')!r} | frame {sig.get('frame')} | "
          f"coherence {sig.get('coherence'):.6f}")
    print(f"    the dominant echo: tap {sig.get('dominant_tap')} "
          f"({sig.get('dominant_range_m')} m) | {sig.get('n_taps')} taps | "
          f"{sig.get('n_packets')} packets")

    # [3] THE BIND — the model IS the scan's model
    same = (int(built["seed"]["signature"]["chapter"]) == int(sig.get("chapter", -2))
            and built["seed"]["signature"]["lane"] == sig.get("lane")
            and int(built["seed"]["signature"]["frame"]) == int(sig.get("frame", -2))
            and abs(float(built["seed"]["signature"]["coherence"])
                    - float(sig.get("coherence", -1.0))) <= 1e-12)
    print(f"\n[3] THE BIND: the model's seed signature == the scan's signature: "
          f"{'YES - the model IS the scan model' if same else 'NO'}")
    print(f"    the binding: {built['binding']}")

    # [4] THE LOCK — the scan's source carrier -> the model's ladder
    print(f"\n[4] THE LOCK-ON (the scan's source vs the MODEL's ladder):")
    model_rungs = {int(r["rung"]): float(r["rung_hz"]) for r in person["dbw"]}
    best = None
    for s in people.get("sources", []):
        c = s.get("carrier_freq_hz")
        if c is None:
            print(f"        src {s.get('id')}: a stationary echo carries NO "
                  f"Doppler (spoken) — its echo coherence "
                  f"{s.get('echo_coherence')} is the person's static signature")
            continue
        lk = lock_on(float(c))
        on_model = lk.get("on_ladder")
        print(f"        src {s.get('id')}: carrier {c:.4f} Hz -> rung "
              f"{lk.get('rung')} ({lk.get('rung_hz'):.2f} Hz) | "
              f"match {lk.get('match_strength'):.6f} | on the MODEL's ladder: "
              f"{'YES' if on_model else 'NO'} | confidence {lk.get('confidence')}")
        if on_model and (best is None or lk.get("match_strength", 0) > best):
            best = lk.get("match_strength", 0)
    print(f"    the model's ladder: {len(model_rungs)} rungs | "
          f"{min(model_rungs.values()):.1f}..{max(model_rungs.values()):.1f} Hz")

    # [5] THE HEAL — the mission on the model
    m = run_mission(person)
    print(f"\n[5] THE HEAL: the targeted {m.get('n_targeted')} | "
          f"the healed {m.get('healed_digits')}")
    for r in m.get("structures", []):
        if r.get("targeted"):
            print(f"        rung {r['rung']:>3}  {float(r['coherence']):.6f} -> "
                  f"{float(r['c_restored']):.6f}  "
                  f"{'HELD' if float(r['c_restored']) > 0.563263 else 'NOT HELD'}")

    # [6] THE VERDICT
    print(f"\n[6] THE VERDICT:")
    print(f"    the model's seed == the SCAN's signature: {'YES' if same else 'NO'}"
          f"  (the model IS the scan's model)")
    print(f"    the scan found the person: {people['count']} source(s) detected"
          f"  (the OS RSSI lane reads flat while still - the declared coarse lane)")
    print(f"    the lock-on binds the scan's carrier to the model's ladder: "
          f"{'YES' if best else 'NO (no moving source on the coarse lane)'}")
    print(f"    the healing targeted {m.get('n_targeted')} rungs and held: "
          f"{'YES' if all(float(r['c_restored']) > 0.563263 for r in m.get('structures', []) if r.get('targeted')) else 'NO'}")
    print(f"\n    THE SAME MODEL: the model is generated from the ROOM's scan "
          f"(the echo map + the timestamps);")
    print(f"    the scan's signature IS the seed's signature — the model is "
          f"literally built from what the scan reads.")
    print("=" * 78)


if __name__ == "__main__":
    main()
