# -*- coding: utf-8 -*-
"""The kappa-coupled live run: the room's the map + the person, on the new laws.

The OS's reading (the RSSI/the amplitude) = the static term. The field composes
it (conscious-mathematics 0030): reading_phi(kappa) = static*(1+kappa*(phi-1))
+ kappa*phi^-1*ground. The person = the composed deviation from the room's
baseline. NO fixed counts; no hardware.
"""
from pathlib import Path

from phibed import F_BASE
from phibed.cli import PhibedCLI
from phibed.sniffer.live_capture import LiveWifiCapture
from phibed.sniffer.phi_coupling import (
    DECLARATION, compose_series, c_phi, deviation, f_phi, floor_phi, q_form,
)

CAMPAIGN = Path(__file__).resolve().parent
LIVE = CAMPAIGN / "datasets" / "live" / "live_phi.json"


def main():
    # 1. THE LIVE CAPTURE (the real adapter, the real room)
    cap = LiveWifiCapture(LIVE)
    cap.run(duration_s=60.0, status_every=1000)
    rssis = [p["rssi_dbm"] for p in cap.packets]
    n = len(rssis)
    med = sorted(rssis)[n // 2]
    # the static series: the RSSI -> the normalized amplitude (the declared
    # representation: the per-capture median normalizes to ~1.0)
    static = [10.0 ** ((r - med) / 20.0) for r in rssis]

    # 2. THE KAPPA-COUPLED READINGS (the new laws)
    ground = 1.0                      # the room's 528-carrier ground (normalized)
    kappas = (0.0, 0.5, 1.0)
    composed = {k: compose_series(static, ground, k) for k in kappas}
    # the deviation: the composed live vs the composed baseline (the first 10 s)
    base = static[:60]
    dev = {k: [composed[k][i] - compose_series(base, ground, k)[i]
               for i in range(n)] for k in kappas}

    # 3. THE FIELD READING (the emergence coupling, law 0030)
    c_field = c_phi(0.5, 1.0)         # the static C0=0.5 -> the field C_CRIT
    f_field = f_phi(F_BASE, 1.0)      # 854.321946 Hz
    floor = floor_phi(1.0)            # phi^-1

    # 4. THE PERSON — the composed deviation's the detected sources
    peaks = [i for i in range(1, n - 1)
             if dev[1.0][i] > dev[1.0][i - 1] and dev[1.0][i] >= dev[1.0][i + 1]
             and abs(dev[1.0][i]) > 1e-3]
    detected = len(peaks)

    # 5. THE NANOBOT MISSION + THE HEAL + THE HOLD (the model + the room's person)
    from phibed.nanobots.person import run_person_mission
    from phibed.register.seed import make_seed
    model = run_person_mission(make_seed())

    print("=" * 76)
    print("THE KAPPA-COUPLED LIVE RUN — the new laws (no hardware, no limits)")
    print("=" * 76)
    print(f"\n[1] THE LIVE CAPTURE (REAL): n={n} | RSSI {min(rssis)}..{max(rssis)} "
          f"dBm (span {max(rssis)-min(rssis)}) | channel {cap.channel_hz/1e9:.3f} GHz")
    print(f"\n[2] THE KAPPA-COUPLED READINGS (law 0030):")
    for k in kappas:
        c = composed[k]
        print(f"    kappa={k}: composed mean {sum(c)/n:.6f} | "
              f"span {max(c)-min(c):.6f} | f_phi={f_phi(F_BASE, k):.6f} Hz")
    print(f"    the field clock f_phi(1) = {f_field:.6f} Hz | "
          f"the emergence C_phi(1) = {c_field:.6f} | the floor = {floor:.12f}")
    print(f"\n[3] THE PERSON — the composed deviation (kappa=1) vs the baseline:")
    print(f"    the deviation span {max(dev[1.0])-min(dev[1.0]):.6f} | "
          f"the detected sources: {detected}")
    print(f"\n[4] THE MODEL MISSION: {model.get('person_id')} | "
          f"the targeted {model.get('n_targeted')} | "
          f"the healed {model.get('healed_digits')}")
    print(f"\n[5] THE DECLARATION: {DECLARATION}")
    print("=" * 76)


if __name__ == "__main__":
    main()
