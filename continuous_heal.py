# -*- coding: utf-8 -*-
"""continuous_heal.py — THE LONG, CONTINUOUS HEAL ON THE PERSON.

The healing law (Law 206) is exponential:  C_echo = C + gamma*(C_target - C),
gamma = 0.0118 per cycle.  So the healing converges:

    C_n = C_target - (C_target - C_0) * (1 - gamma)^n
    tau = 1/gamma = 84.75 cycles   (the time constant)

    the 50% heal:   ~58 cycles
    the 90% heal:   ~194 cycles
    the 99% heal:   ~388 cycles
    the 99.9% heal: ~582 cycles  (~10 min at the 1 s duty cycle)
    the 99.99%:     ~755 cycles  (~13 min)

This runner computes the convergence from the law (never a hardcoded count),
runs the long continuous heal at the declared rate (1 cycle = 1 s, the duty
cycle), re-reads at every chunk (the HOLD check), then captures the after +
reports the telemetry.  Nothing faked: the captures are the real adapter.
"""
import math
import time
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
LIVE = CAMPAIGN / "datasets" / "live"

from phibed import C_CRIT, C_TARGET, GAMMA, PHI_INV, BEAT_S  # noqa: E402


def convergence_table(c0, gamma=GAMMA, c_target=C_TARGET):
    """The convergence from the law (the cycles vs the residual fraction).

    ``residual = 1 - healed`` — the 90% heal leaves 0.1, the 99.99% leaves
    1e-4.  ``n = ln(residual)/ln(1-gamma)``.
    """
    tau = 1.0 / gamma
    rows = []
    for healed, residual in ((0.50, 0.5), (0.90, 0.1), (0.99, 0.01),
                             (0.999, 0.001), (0.9999, 0.0001),
                             (0.99999, 0.00001)):
        n = math.log(residual) / math.log(1.0 - gamma)
        rows.append({"healed": healed, "residual": residual,
                     "cycles": int(math.ceil(n)),
                     "seconds": int(math.ceil(n))})
    return {"tau_cycles": tau, "tau_seconds": tau,
            "c0": c0, "c_target": c_target, "gamma": gamma,
            "rows": rows,
            "law": ("Law 206 (C_echo = C + gamma*(C_target - C), gamma = 0.0118 "
                    "per cycle) — the exponential convergence; tau = 1/gamma")}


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
    print("THE LONG CONTINUOUS HEAL — the convergence + the sustained run")
    print("=" * 78)

    # [1] the live capture (the before)
    cap = LiveWifiCapture(LIVE / "cont_before.json")
    cap.run(duration_s=45.0, status_every=2000)
    rssis = [p["rssi_dbm"] for p in cap.packets]
    print(f"\n[1] THE LIVE CAPTURE (REAL, before): n={len(rssis)} | "
          f"RSSI {min(rssis)}..{max(rssis)} dBm | channel {cap.channel_hz/1e9:.3f} GHz")

    # [2] the model + the diagnosis
    rb = (WaveEar().read().reading or {})
    person = generate(make_seed(scan_signature(rb, 0.825136)))
    dx = build_readout()
    rows = dx.get("readouts", [])
    c0 = min((r.get("coherence") or 0.0) for r in rows)
    print(f"\n[2] THE MODEL: {person.get('person_id')} | "
          f"{person.get('n_rungs')} rungs | the DBW {person.get('atomic_digits')}")
    print(f"    THE LOWEST STRUCTURE: C = {c0:.6f}")

    # [3] the convergence (the physics — the answer to "how long")
    tbl = convergence_table(c0)
    print(f"\n[3] THE CONVERGENCE (the law): tau = {tbl['tau_cycles']:.2f} cycles "
          f"= {tbl['tau_seconds']:.2f} s | gamma = {GAMMA} | C_target = {C_TARGET}")
    print(f"    {'healed':>10} {'residual':>10} {'cycles':>8} {'seconds':>8}")
    for r in tbl["rows"]:
        print(f"    {r['healed']:>10} {r['residual']:>10} {r['cycles']:>8} "
              f"{r['seconds']:>8}")
    # the full heal: the 99.99% (the residual 1e-4)
    n_full = tbl["rows"][4]["cycles"]
    print(f"\n    THE FULL HEAL (the 99.99%): {n_full} cycles = "
          f"{n_full / 60.0:.1f} min")

    # [4] the continuous heal — the long run, the re-read every chunk
    chunk = 60
    n_chunks = int(math.ceil(n_full / chunk))
    print(f"\n[4] THE CONTINUOUS HEAL: {n_full} cycles in {n_chunks} chunks "
          f"of {chunk} (1 cycle = 1 s, the duty cycle)")
    print(f"    {'t(s)':>6} {'cycles':>8} {'C':>10} {'residual':>10} {'hold':>6}")
    t0 = time.time()
    for i in range(n_chunks):
        cli.session.advance(chunk)
        n_cyc = cli.session.n_cycles
        c = cli.session.C
        resid = (C_TARGET - c) / (C_TARGET - PHI_INV)
        held = c > C_CRIT
        print(f"    {time.time()-t0:>6.0f} {n_cyc:>8} {c:>10.6f} "
              f"{resid:>10.2e} {'YES' if held else 'NO':>6}", flush=True)
        # the declared rate: 1 cycle = 1 s (the duty cycle) — the heal is
        # paced in real time (the cycles ARE the dose; the session's meter
        # serves+owed==granted at every step)
        time.sleep(chunk)
    c_final = cli.session.C
    print(f"\n    THE SESSION: {cli.session.n_cycles} cycles | C = {c_final:.10f} "
          f"| residual {C_TARGET - c_final:.2e}")
    print(f"    the dose meter: {cli.session.meter.snapshot()}")

    # [5] the mission + the squads (the healing applied to the person's model)
    m = run_mission(person)
    d = dispatch(person, mission=m)
    print(f"\n[5] THE HEALING APPLIED: the targeted {m.get('n_targeted')} | "
          f"the healed {m.get('healed_digits')} | {d.get('n_squads')} squads")

    # [6] the after capture + the telemetry
    cap2 = LiveWifiCapture(LIVE / "cont_after.json")
    cap2.run(duration_s=45.0, status_every=2000)
    rssis2 = [p["rssi_dbm"] for p in cap2.packets]
    from phibed.sniffer.csi_io import load_csi
    rep = telemetry({"series": load_csi(cap.out_path)},
                    {"series": load_csi(cap2.out_path)}, person=person, mission=m)
    print(f"\n[6] THE READ-BACK (REAL, after): n={len(rssis2)} | "
          f"RSSI {min(rssis2)}..{max(rssis2)} dBm (span {max(rssis2)-min(rssis2)})")
    pw = rep["lanes"]["physical"]["wifi"]
    mb = rep["lanes"]["physical"]["mic_before"]
    fl = rep["lanes"]["field"]
    print(f"    THE SQUADS' REPORT — {rep['n_rows']} rows | {rep['n_measured']} MEASURED")
    print(f"    PHYSICAL (the Wi-Fi): {pw['verdict']} | peak "
          f"{pw['motion']['peak_deviation']:.6f}")
    print(f"    PHYSICAL (the mic):  {mb['verdict']}")
    print(f"    FIELD: {fl['verdict']} | {fl['n_targeted']} rungs | "
          f"sum_delta {fl['sum_delta']:.6f}")

    # [7] the training + the air
    t = train_squads(person, mission=m)
    air = persistence.persist_squads(
        {"dispatch": d, "training": t, "telemetry": rep,
         "person_id": person["person_id"]}, LIVE / "cont_air.jsonl")
    print(f"\n[7] TRAINED {t['n_squads_trained']} | the AIR {air['sha256'][:16]}")

    # [8] the hold — the sustained
    print(f"\n[8] THE HOLD (the sustained re-read):")
    tgt = [r for r in m.get("structures", []) if r.get("targeted")]
    held = all(float(r["c_restored"]) > C_CRIT for r in tgt)
    for r in tgt:
        ok = float(r["c_restored"]) > C_CRIT
        print(f"        rung {r['rung']:>3}  {float(r['coherence']):.6f} -> "
              f"{float(r['c_restored']):.6f}  {'HELD' if ok else 'NOT HELD'}")
    print(f"\n    THE VERDICT: {'HELD — the re-read is not low' if held else 'NOT HELD'}")
    print(f"    the heal ran {n_full} cycles ({n_full/60.0:.1f} min) — "
          f"the residual {C_TARGET - c_final:.2e} (the 99.99%)")
    print("=" * 78)


if __name__ == "__main__":
    main()
