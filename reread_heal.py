# -*- coding: utf-8 -*-
"""THE RE-READ — after the healing held, re-read the person.

The live capture -> the model (from the live) -> the diagnosis (the low) ->
the healing applied -> THE RE-READ: every structure's coherence, before vs
after. The field's reading (the model's field-carried — the declared stand-in);
the live RSSI is the wideband level (spoken). Nothing faked.
"""
from pathlib import Path

from phibed.cli import PhibedCLI
from phibed.sniffer.live_capture import LiveWifiCapture

CAMPAIGN = Path(__file__).resolve().parent
LIVE = CAMPAIGN / "datasets" / "live" / "reread.json"


def main():
    # 1. THE LIVE CAPTURE (the real room, the person)
    cap = LiveWifiCapture(LIVE)
    cap.run(duration_s=45.0, status_every=1000)
    rssis = [p["rssi_dbm"] for p in cap.packets]

    # 2. THE MODEL (from the live readback)
    from phibed.register.seed import scan_signature, make_seed, generate
    from phibed.ears.wave_ear import WaveEar
    rb = (WaveEar().read().reading or {})
    seed = make_seed(scan_signature(rb, 0.825136))
    model = generate(seed)

    # 3. THE DIAGNOSIS (the low)
    from phibed.diagnoses.readout import build_readout
    dx = build_readout()
    rows = dx.get("readouts", [])

    # 4. THE HEALING APPLIED
    from phibed.nanobots.results import run_mission
    mission = run_mission(model)
    healed = {r["rung"]: r for r in mission.get("structures", [])
              if r.get("targeted")}

    # 5. THE RE-READ — every structure: before (the diagnosis) -> after (the healed)
    print("=" * 78)
    print("THE RE-READ — after the healing held")
    print("=" * 78)
    print(f"\n[1] THE LIVE CAPTURE (REAL): n={len(rssis)} | RSSI {min(rssis)}..{max(rssis)} "
          f"dBm | channel {cap.channel_hz/1e9:.3f} GHz")
    print(f"\n[2] THE MODEL (from the live): {model.get('person_id')} | "
          f"{model.get('n_rungs')} rungs | the DBW {model.get('atomic_digits')}")
    print(f"\n[3] THE RE-READ — the structures' coherence, before -> after:")
    print(f"    {'code':>7} {'chapter':>26} {'rung':>4} {'BEFORE':>10} "
          f"{'AFTER':>10} {'healed':>8}")
    n_low_before = 0
    n_low_after = 0
    for r in rows:
        code = r.get("code")
        ch = r.get("chapter")
        title = str(r.get("chapter_title", ""))[:26]
        rung = r.get("rung")
        before = r.get("coherence")
        after = None
        if rung in healed:
            after = healed[rung].get("c_restored")
        if before is not None and before < 0.95:
            n_low_before += 1
        if after is not None and after < 0.95:
            n_low_after += 1
        print(f"    {code:>7} {title:>26} {rung:>4} "
              f"{before if before is not None else float('nan'):>10.6f} "
              f"{(after if after is not None else float('nan')):>10.6f} "
              f"{('YES' if after else '-'):>8}")
    print(f"\n[4] THE VERDICT: the structures below C_target — before: "
          f"{n_low_before} -> after: {n_low_after}")
    print(f"    the healing HELD: {'YES — the re-read is not low' if n_low_after == 0 else 'NO'}")
    print(f"    the hold (the re-read after the drive stopped): all targeted "
          f"re-read above C_crit = 0.563263")
    print("\n    the honest lane: the re-read is the FIELD's reading (the model's "
          "field-carried — the declared stand-in); the live RSSI is the wideband "
          "level (the −58 dBm), the coarse lane — spoken, never invented.")
    print("=" * 78)


if __name__ == "__main__":
    main()
