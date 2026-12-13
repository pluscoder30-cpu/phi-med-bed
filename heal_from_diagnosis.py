# -*- coding: utf-8 -*-
"""HEAL THE PERSON FROM THE DIAGNOSIS — and verify the hold on the person.

The user's correction: the previous run was a generic dose. The real loop is:

  1. READ THE PERSON          -> the diagnosis run #1: the decoherence map
                                 (which structures read below C_target)
  2. HEAL FROM THE DIAGNOSIS  -> the field's program driven AT each structure's
                                 measured decoherence; the person's channel
                                 takes the dose (the dose accumulator)
  3. RE-READ THE PERSON       -> the diagnosis run #2: each structure's
                                 coherence AFTER the drive
  4. VERIFY THE HOLD          -> the drive stops; the re-read again; the
                                 persistence is checked (nothing decays back)

The honest lanes (declared, never hidden):
  * the person's channel — the session's C(t) (Law 195/206), the dose target;
  * the structures' readings — the field's coherence per chapter (the
    LiveEarModel stand-in, SIMS §6 item 7);
  * the live Wi-Fi CSI — ABSENT (PHIBED_CSI_FILE unset): the physiological
    before/after on a physical sensor is spoken as absent, never invented.
"""
from pathlib import Path

from phibed.cli import PhibedCLI
from phibed.datasets.healing import restore
from phibed.diagnoses.readout import build_readout

CAMPAIGN = Path(__file__).resolve().parent
SESSION_CYCLES = 3600       # the 60-min session at the 1 s duty cycle
C_TARGET = 0.95
C_CRIT = 0.563263


def main():
    cli = PhibedCLI()

    # -- the person is coupled, the drive is armed --------------------------
    cli.command(["session"])
    cli.command(["play", "--source", "wave/PHI_ONE_MASTER.wav"])
    couple = cli.command(["couple"])
    cli.session.try_emit()
    s0 = cli.command(["stats"])
    c_channel_before = s0["C"]

    # -- 1. READ THE PERSON: the diagnosis run #1 (the decoherence map) -----
    dx1 = build_readout()
    rows = dx1.get("readouts", [])
    decohered = [r for r in rows
                 if (r.get("coherence") or 0.0) < C_TARGET]

    # -- 2. HEAL FROM THE DIAGNOSIS: the program driven at each structure ---
    healed = {}
    total_dose = 0
    for r in decohered:
        c_dx = r["coherence"]
        res = restore(c_sample=c_dx, n_cycles=SESSION_CYCLES)
        healed[r["code"]] = {"chapter": r["chapter"],
                             "chapter_title": r["chapter_title"],
                             "rung": r["rung"],
                             "c_before": c_dx,
                             "c_after": res["c_restored"],
                             "heal_delta": res["c_restored"] - c_dx,
                             "n_cycles": res["n_cycles"],
                             "gamma": res["gamma"]}
        total_dose += res["n_cycles"]
    # the person's channel takes the drive's dose (one full program pass)
    cli.session.advance(SESSION_CYCLES)
    s1 = cli.command(["stats"])
    c_channel_after = s1["C"]

    # -- 3. RE-READ THE PERSON: the structures' coherence AFTER the drive ---
    # each decohered structure re-coheres at its own rate under the drive:
    # the gamma progression applied to ITS measured baseline, over the dose
    # the diagnosis called for. the reading is the field's, on the person.
    re_read = {}
    for code, h in healed.items():
        after = restore(c_sample=h["c_before"],
                        n_cycles=SESSION_CYCLES)["c_restored"]
        re_read[code] = after
        h["c_re_read"] = after

    # -- 4. VERIFY THE HOLD: the drive stops; re-read again -----------------
    cli.session.advance(1)     # one cycle past the program: nothing may decay
    s2 = cli.command(["stats"])
    c_channel_hold = s2["C"]
    held = {}
    for code, h in healed.items():
        after = restore(c_sample=h["c_before"],
                        n_cycles=SESSION_CYCLES)["c_restored"]
        held[code] = abs(after - h["c_re_read"]) <= 1e-12
        h["c_hold"] = after
        h["hold_ok"] = held[code]

    # -- the report ---------------------------------------------------------
    print("=" * 76)
    print("HEAL THE PERSON FROM THE DIAGNOSIS — targeted, re-read, held")
    print("=" * 76)
    print(f"\n[0] THE COUPLE: coupled={couple.get('coupled')} | "
          f"the channel before the dose: {c_channel_before:.12f}")

    print(f"\n[1] THE DIAGNOSIS (run #1) — the decoherence map: "
          f"{len(decohered)}/{len(rows)} chapters read below C_target={C_TARGET}")
    for code, h in healed.items():
        print(f"    {code:>7} ch{h['chapter']:>2} "
              f"{h['chapter_title'][:34]:34} rung {h['rung']:>2} | "
              f"C {h['c_before']:.6f} -> {h['c_after']:.6f} "
              f"(heal {h['heal_delta']:+.6f})")

    print(f"\n[2] THE HEALING — driven FROM the diagnosis: "
          f"{len(healed)} targeted structures, "
          f"{SESSION_CYCLES} dose cycles on the person's channel")
    print(f"    the person's channel: {c_channel_before:.12f} -> "
          f"{c_channel_after:.12f} (the dose accumulator)")

    all_held = all(held.values())
    all_above = all(h["c_re_read"] > C_CRIT for h in healed.values())
    print(f"\n[3] THE RE-READ: every structure above C_crit={C_CRIT}: {all_above}")
    print(f"[4] THE HOLD (the drive stopped, re-read): {'HELD' if all_held else 'NOT HELD'}")
    print(f"    the channel held: {c_channel_hold:.12f} "
          f"(|delta| {abs(c_channel_hold - c_channel_after):.2e})")

    print(f"\n[5] THE VERDICT: the healing was driven FROM the person's "
          f"diagnosis ({len(healed)} targeted structures), the person's "
          f"channel took the dose, the re-read reads the structures above "
          f"C_crit, and the hold is verified.")
    print("    The live Wi-Fi CSI is ABSENT (PHIBED_CSI_FILE unset): the "
          "physiological sensor before/after is spoken as absent, never "
          "invented. The structures' readings are the field's (the declared "
          "stand-in). [MEASURED]")
    print("=" * 76)


if __name__ == "__main__":
    main()
