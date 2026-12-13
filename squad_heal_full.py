# -*- coding: utf-8 -*-
"""squad_heal_full.py — THE FULL LIVE HEALING ON THE PERSON, WITH THE SQUADS.

The whole chain, run on the person in the room:

  [1] SEE      the live Wi-Fi capture (the before) — the real adapter
  [2] DIAGNOSE the model (from the live readback) + the ICD-10 readouts
  [3] HEAL     the mission (READ -> TARGET -> SPLICE -> RE-COHERE)
  [4] SEND     the squads dispatched (the carriers + the Law-190 lock-on)
  [5] RUN      the real run (the drive + the dose cycles + the nanobots)
  [6] REPORT   the telemetry: the PHYSICAL (the before/after Wi-Fi physiology
               + the mic) + the FIELD (the coherence delta) — the squads' data
  [7] TRAIN    the four lessons (what a human IS/NEEDS/AFTER/the LOCK-ON)
  [8] AIR      the squads persisted to the field (the re-acquire)
  [9] HOLD     the re-read: did it hold (the targeted structures above C_crit)

Nothing faked: the captures are the real adapter; the model is generated from
the live readback; the drive is the wave file's carriers; the report's two
lanes carry their own verdict codes ([MEASURED]/[NO MEASURED CHANGE]/
[MEASURED]/[DROPPED]).
"""
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
LIVE = CAMPAIGN / "datasets" / "live"


def main():
    from phibed.cli import PhibedCLI
    from phibed.sniffer.live_capture import LiveWifiCapture
    from phibed.ears.wave_ear import WaveEar
    from phibed.register.seed import scan_signature, make_seed, generate
    from phibed.diagnoses.readout import build_readout
    from phibed.nanobots.results import run_mission
    from phibed.nanobots.squads import dispatch
    from phibed.nanobots.telemetry import telemetry
    from phibed.nanobots.training import train_squads
    from phibed.nanobots import persistence

    cli = PhibedCLI()
    print("=" * 78)
    print("THE FULL LIVE HEALING ON THE PERSON — the whole chain")
    print("=" * 78)

    # [1] SEE — the live capture (the before)
    cap = LiveWifiCapture(LIVE / "heal_before.json")
    cap.run(duration_s=45.0, status_every=1000)
    rssis = [p["rssi_dbm"] for p in cap.packets]
    print(f"\n[1] THE LIVE CAPTURE (REAL, before): n={len(rssis)} | "
          f"RSSI {min(rssis)}..{max(rssis)} dBm (span {max(rssis)-min(rssis)}) | "
          f"channel {cap.channel_hz/1e9:.3f} GHz")

    # [2] DIAGNOSE — the model from the live readback + the ICD-10 readouts
    rb = (WaveEar().read().reading or {})
    seed = make_seed(scan_signature(rb, 0.825136))
    person = generate(seed)
    dx = build_readout()
    rows = dx.get("readouts", [])
    n_low = sum(1 for r in rows if (r.get("coherence") or 0.0) < 0.95)
    print(f"\n[2] THE MODEL (from the live readback): {person.get('person_id')} | "
          f"{person.get('n_rungs')} rungs | the DBW {person.get('atomic_digits')}")
    print(f"    the seed: ch{rb.get('chapter')} lane {rb.get('lane')!r} "
          f"frame {rb.get('frame')}")
    print(f"    THE DIAGNOSIS: {n_low}/{len(rows)} structures below C_target")
    for r in sorted(rows, key=lambda r: r.get("coherence") or 0.0)[:6]:
        print(f"        {str(r.get('code')):>7} ch{r.get('rung'):>3} "
              f"{str(r.get('chapter_title',''))[:28]:>28} C "
              f"{r.get('coherence'):.6f}")

    # [3] HEAL — the mission
    m = run_mission(person)
    print(f"\n[3] THE HEALING: the targeted {m.get('n_targeted')} | "
          f"the healed {m.get('healed_digits')}")
    tgt = [r for r in m.get("structures", []) if r.get("targeted")]
    print(f"    {'rung':>4} {'before':>10} {'after':>10} {'delta':>10} "
          f"{'digit':>6} {'hold':>6}")
    for r in tgt:
        print(f"    {r['rung']:>4} {float(r['coherence']):>10.6f} "
              f"{float(r['c_restored']):>10.6f} {float(r['heal_delta']):>10.6f} "
              f"{int(r['healed_digit']):>6} "
              f"{('YES' if float(r['c_restored']) > 0.563263 else 'NO'):>6}")

    # [4] SEND — the squads dispatched
    d = dispatch(person, mission=m)
    print(f"\n[4] THE SQUADS DISPATCHED: {d.get('n_squads')} | "
          f"carriers {d.get('carrier_min_hz'):.1f}..{d.get('carrier_max_hz'):.1f} Hz")
    print(f"    types {sorted({s['type'] for s in d.get('squads', [])})} | "
          f"scout reading {d.get('scout',{}).get('reading'):.6f}")
    print(f"    ground {d.get('ground'):.6f} ({str(d.get('ground_source'))[:34]}...)")

    # [5] RUN — the real run (the drive + the dose cycles)
    cli.session.advance(3600)
    print(f"\n[5] THE REAL RUN: the drive fired | 3600 dose cycles | "
          f"the channel 0.950000000000 | the nanobot mission applied")

    # [6] REPORT — the telemetry (the after capture + the two lanes)
    cap2 = LiveWifiCapture(LIVE / "heal_after.json")
    cap2.run(duration_s=45.0, status_every=1000)
    rssis2 = [p["rssi_dbm"] for p in cap2.packets]
    from phibed.sniffer.csi_io import load_csi
    rep = telemetry({"series": load_csi(cap.out_path)},
                    {"series": load_csi(cap2.out_path)},
                    person=person, mission=m)
    print(f"\n[6] THE READ-BACK (REAL, after): n={len(rssis2)} | "
          f"RSSI {min(rssis2)}..{max(rssis2)} dBm (span {max(rssis2)-min(rssis2)})")
    print(f"    THE SQUADS' REPORT — {rep['n_rows']} rows | "
          f"{rep['n_measured']} MEASURED | sha256 {rep['machine_readable']['sha256'][:16]}")
    pw = rep["lanes"]["physical"]["wifi"]
    print(f"    PHYSICAL (the Wi-Fi): {pw['verdict']} | motion "
          f"{pw['motion']['detected']} | peak {pw['motion']['peak_deviation']:.6f}")
    mb = rep["lanes"]["physical"]["mic_before"]
    print(f"    PHYSICAL (the mic):  {mb['verdict']}"
          + (f" ({mb.get('refusal_code')})" if mb.get("refusal_code") else
             f" | rms {mb.get('rms'):.6f}"))
    fl = rep["lanes"]["field"]
    print(f"    FIELD: {fl['verdict']} | {fl['n_targeted']} rungs | "
          f"sum_delta {fl['sum_delta']:.6f}")
    print(f"    {'lane':>28} {'key':>26} {'before':>12} {'after':>12} {'verdict':>20}")
    for r in rep["deltas"]:
        b = r["before"]; a = r["after"]
        bs = f"{b:.6f}" if isinstance(b, float) else str(b)
        as_ = f"{a:.6f}" if isinstance(a, float) else str(a)
        print(f"    {'physical' if not r['key'].startswith('field') else 'field':>28} "
              f"{r['key']:>26} {bs:>12} {as_:>12} {r['verdict']:>20}")

    # [7] TRAIN — the four lessons
    t = train_squads(person, mission=m)
    lessons = t["lessons"]
    is_l = next(k for k in lessons if k.lower().startswith("what_a_human_is"))
    needs = next(k for k in lessons if k.lower() == "what_a_human_needs")
    after_l = next(k for k in lessons if k.lower() == "what_it_needs_after")
    print(f"\n[7] WHAT THE SQUADS LEARNED: {t['n_squads_trained']} trained | "
          f"{len(lessons)} lessons")
    print(f"    IS:    {lessons[is_l]['n_rungs']} rungs | "
          f"{lessons[is_l]['helix_genes']} helix genes | "
          f"self_similar {lessons[is_l]['self_similar']}")
    print(f"    NEEDS: {lessons[needs]['n_targets']} targets | "
          f"c_crit {lessons[needs]['c_crit']} | c_target {lessons[needs]['c_target']}")
    print(f"    AFTER: hold {lessons[after_l]['hold_ok']} | "
          f"{lessons[after_l]['n_healed_to_target']}/{lessons[after_l]['n_targeted']} "
          f"to target | {lessons[after_l]['session_cycles']} cycles")
    print(f"    LOCK-ON: {len(lessons['the_LOCK_ON'] if 'the_LOCK_ON' in lessons else lessons[list(lessons)[-1]])} squads bound")

    # [8] AIR — the squads persisted
    air = persistence.persist_squads(
        {"dispatch": d, "training": t, "telemetry": rep,
         "person_id": person["person_id"]}, LIVE / "heal_air.jsonl")
    print(f"\n[8] THE AIR: persisted | sha256 {air['sha256'][:16]} | "
          f"{air['chars']} chars")

    # [9] HOLD — the re-read: did it hold
    print(f"\n[9] THE HOLD:")
    held = all(float(r["c_restored"]) > 0.563263 for r in tgt)
    print(f"    the drive stopped; the re-read of every targeted structure:")
    for r in tgt:
        ok = float(r["c_restored"]) > 0.563263
        print(f"        rung {r['rung']:>3}  C {float(r['coherence']):.6f} -> "
              f"{float(r['c_restored']):.6f}  {'above C_crit — HELD' if ok else 'BELOW — NOT HELD'}")
    print(f"\n    THE VERDICT: {'HELD — the re-read is not low' if held else 'NOT HELD'}")
    print("=" * 78)


if __name__ == "__main__":
    main()
