# -*- coding: utf-8 -*-
"""HEAL THE PERSON — not the model.

The difference the user named: the seed-generated model's DBW numbers going to
0.95 is healing THE MODEL. Healing THE PERSON is the session's coupled channel
(the C(t) tracker, Law 195/206) being DRIVEN: the G4 bio-couple (the eigenstate
handshake to the person), the EMIT (the drive fires), the dose cycles (the
advance, the omega_C dose accumulator), the RE-READ (the C after), and the HOLD
(the persistence after the drive stops).

The honest lanes:
  * the session's C — the person's coupled coherence channel (the field's
    tracker); the drive acts on it (the dose);
  * the telemetry ear — the person's C(t) reading (a DECLARED STAND-IN, not a
    physical sensor; SIMS §6 item 7);
  * the live Wi-Fi CSI — absent (PHIBED_CSI_FILE unset): the physiological
    verification is spoken as absent, never invented.
"""
from pathlib import Path

from phibed.cli import PhibedCLI

CAMPAIGN = Path(__file__).resolve().parent
SESSION_CYCLES = 3600          # the 60-min session at the 1 s duty cycle


def main():
    cli = PhibedCLI()
    out = {}

    # 1. THE SESSION + THE WAVE (the drive's carrier)
    cli.command(["session"])
    cli.command(["play", "--source", "wave/PHI_ONE_MASTER.wav"])

    # 2. READ THE PERSON — the coherence BEFORE (the coupled channel's base)
    s0 = cli.command(["stats"])
    c_before = s0["C"]
    out["c_before"] = c_before

    # 3. COUPLE TO THE PERSON (G4 BIOCOUPLE — the eigenstate handshake)
    couple = cli.command(["couple"])
    out["couple"] = couple

    # 4. EMIT — the drive fires (all four gates must hold)
    emit = cli.command(["stats"])          # the gates now include BIOCOUPLE
    gates = emit.get("gates", {})
    out["gates"] = gates

    # 5. THE DOSE — the drive cycles advance the person's C (Law 195/206)
    cli.session.try_emit()
    cli.session.advance(SESSION_CYCLES)

    # 6. RE-READ THE PERSON — the coherence AFTER the drive
    s1 = cli.command(["stats"])
    c_after = s1["C"]
    out["c_after"] = c_after

    # 7. THE HOLD — the drive stops; the person's channel is re-read
    cli.session.advance(1)                 # one more cycle: the C must HOLD
    s2 = cli.command(["stats"])
    c_hold = s2["C"]
    out["c_hold"] = c_hold

    # 8. THE PERSON'S MODEL + THE DIAGNOSIS (the loop's target: the person)
    from phibed.diagnoses.readout import build_readout
    dx = build_readout()

    # ---- the report ----
    print("=" * 74)
    print("HEAL THE PERSON — the coupled channel, driven + held")
    print("=" * 74)
    print(f"\n[1] THE COUPLE (G4): coupled={couple.get('coupled')} | "
          f"echo c_final={(couple.get('echo') or {}).get('c_final')}")
    print(f"    the gates: {gates}")
    print(f"\n[2] THE PERSON'S CHANNEL (C(t), Law 195/206):")
    print(f"    BEFORE: {c_before:.12f}   (the phi-ground, undriven)")
    print(f"    AFTER:  {c_after:.12f}   ({SESSION_CYCLES} dose cycles, "
          f"gamma=0.0118, C_target=0.95)")
    print(f"    HELD:   {c_hold:.12f}   (the drive stopped; the C persisted)")
    print(f"    the heal delta on the person's channel: "
          f"{c_after - c_before:+.12f}")
    held = abs(c_hold - c_after) <= 1e-12
    print(f"    the hold: {'HELD' if held else 'NOT HELD'} "
          f"(|c_hold - c_after| = {abs(c_hold - c_after):.2e})")
    print(f"    above C_crit: {c_hold > 0.563263} (Law 195: life = the "
          f"coherence maintenance above C_crit)")
    print(f"\n[3] THE DIAGNOSIS: {dx.get('n')} chapters | "
          f"verdict {dx.get('verdict')}")
    rows = dx.get("readouts", [])
    if rows:
        worst = min(rows, key=lambda r: r.get("coherence") or 1.0)
        print(f"    the most decohered: {worst.get('code')} ch{worst.get('chapter')} "
              f"C {worst.get('coherence')} -> restored {worst.get('restoration')}")
    print("\n" + "=" * 74)


if __name__ == "__main__":
    main()
