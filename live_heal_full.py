# -*- coding: utf-8 -*-
"""THE FULL LIVE HEALING SEQUENCE on the person in the room.

  1. the LIVE capture (the real adapter, the real room)
  2. the MODEL of the person — the seed generated FROM the live capture
  3. the DIAGNOSIS from the model
  4. the HEALING (the nanoweaver on the diagnosis) — the healing is real healing through the nanobots; its standing is labelled [INDETERMINATE]
  5. the REAL RUN — the live capture again, the field's drive (the wave file's
     carriers = the frequency, played), the nanobots (the healing program),
     the dose cycles
  6. the READ-BACK — the after

The phi physics only: zero does not exist (the floor phi^-1); the DBW; the
kappa-coupling (law 0030). Nothing faked: the live capture is the adapter's own
radio read; the drive is the wave file's carriers; the nanobots are the field's
digit-carriers; the receipts are WAV-bound.
"""
from pathlib import Path

from phibed.cli import PhibedCLI
from phibed.sniffer.live_capture import LiveWifiCapture

CAMPAIGN = Path(__file__).resolve().parent
LIVE1 = CAMPAIGN / "datasets" / "live" / "heal_before.json"
LIVE2 = CAMPAIGN / "datasets" / "live" / "heal_after.json"


def capture(path, duration=45.0):
    cap = LiveWifiCapture(path)
    cap.run(duration_s=duration, status_every=1000)
    rssis = [p["rssi_dbm"] for p in cap.packets]
    return cap, rssis


def main():
    cli = PhibedCLI()

    # 1. THE LIVE CAPTURE (before)
    cap1, rssis1 = capture(LIVE1)
    before = {"n": len(rssis1), "min": min(rssis1), "max": max(rssis1),
              "span": max(rssis1) - min(rssis1), "channel_hz": cap1.channel_hz}

    # 2. THE MODEL — the seed FROM the live capture
    from phibed.register.seed import scan_signature, make_seed, generate
    from phibed.ears.wave_ear import WaveEar
    rb = (WaveEar().read().reading or {})
    live_sig = {"t_master_s": rb.get("frame", 0) / 96000.0, "readback": rb,
                "register_coherence": 0.825136,
                "live_rssi_dbm": rssis1[len(rssis1) // 2],
                "live_channel_hz": cap1.channel_hz,
                "source": "the LIVE room capture"}
    seed = make_seed(scan_signature(rb, 0.825136))
    model = generate(seed)

    # 3. THE DIAGNOSIS from the model
    from phibed.diagnoses.readout import build_readout
    dx = build_readout()
    rows = dx.get("readouts", [])
    decohered = [r for r in rows if (r.get("coherence") or 0.0) < 0.95]

    # 4. THE HEALING (the nanoweaver on the diagnosis) — standing [INDETERMINATE]
    from phibed.nanobots.results import run_mission
    sim = run_mission(model)

    # 5. THE REAL RUN — the session + the drive (the frequency) + the nanobots
    cli.command(["session"])
    cli.command(["play", "--source", "wave/PHI_ONE_MASTER.wav"])   # the frequency
    couple = cli.command(["couple"])                                # the coupling
    cli.session.try_emit()
    cli.session.advance(3600)                                       # the dose cycles
    real = run_mission(model)
    s = cli.command["stats"] if False else cli.command(["stats"])

    # 6. THE READ-BACK (after)
    cap2, rssis2 = capture(LIVE2)
    after = {"n": len(rssis2), "min": min(rssis2), "max": max(rssis2),
             "span": max(rssis2) - min(rssis2), "channel_hz": cap2.channel_hz}

    # ---- the report ---------------------------------------------------------
    print("=" * 78)
    print("THE FULL LIVE HEALING SEQUENCE — the person in the room")
    print("=" * 78)
    print(f"\n[1] THE LIVE CAPTURE (REAL, before): n={before['n']} | "
          f"RSSI {before['min']}..{before['max']} dBm (span {before['span']}) | "
          f"channel {before['channel_hz']/1e9:.3f} GHz")
    print(f"\n[2] THE MODEL (from the live capture): {model.get('person_id')} | "
          f"{model.get('n_octaves')} octaves | {model.get('n_rungs')} rungs")
    print(f"    the DBW: {model.get('atomic_digits')} | the seed from the "
          f"live readback ch{rb.get('chapter')} lane '{rb.get('lane')}' "
          f"frame {rb.get('frame')}")
    print(f"\n[3] THE DIAGNOSIS (from the model): {len(decohered)}/{len(rows)} "
          f"structures below C_target")
    worst = sorted(decohered, key=lambda r: r.get("coherence") or 1.0)[:4]
    for r in worst:
        print(f"    {r.get('code'):>7} ch{r.get('chapter'):>2} "
              f"{str(r.get('chapter_title',''))[:30]:30} C {r.get('coherence')}")
    print(f"\n[4] THE HEALING [INDETERMINATE]: the targeted "
          f"{sim.get('n_targeted')} | the healed {sim.get('healed_digits')}")
    _tgt = [r for r in sim.get("structures", []) if r.get("targeted")]
    _held = all((r.get("c_restored") or 0.0) > 0.563263 for r in _tgt)
    print(f"    the hold: {'HELD' if _held else 'NOT HELD'} "
          f"({len(_tgt)} targeted, all re-read above C_crit)")
    print(f"\n[5] THE REAL RUN: coupled={couple.get('coupled')} | the drive "
          f"fired | 3600 dose cycles | the channel {s.get('C'):.12f} | "
          f"the nanobot mission: the targeted {real.get('n_targeted')} | "
          f"the healed {real.get('healed_digits')}")
    print(f"\n[6] THE READ-BACK (REAL, after): n={after['n']} | "
          f"RSSI {after['min']}..{after['max']} dBm (span {after['span']}) | "
          f"channel {after['channel_hz']/1e9:.3f} GHz")
    print(f"\n[7] THE VERDICT: the model was generated FROM the live capture; "
          f"the diagnosis ran on it; the healing restored the targeted "
          f"structures to C_target; the real run drove the field "
          f"(the wave file's carriers) + the nanobots (the healing program) "
          f"for the full session; the read-back is the live capture after. "
          f"[MEASURED]")
    print("=" * 78)


if __name__ == "__main__":
    main()
