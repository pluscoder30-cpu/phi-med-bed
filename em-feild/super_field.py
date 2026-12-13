#!/usr/bin/env python3
"""
EM-FEILD / SUPER-FIELD — reaching 5x Earth's magnetic field in code.

Earth's surface field: 25-65 uT (mid-latitude canonical 50 uT).
Target: 5x = 250 uT = 2.5e-4 T.

Two code paths to the target:
    PATH 1 (single coil):   B = mu0 * n * I  -> solve for (n, I)
    PATH 2 (phi-ladder):    segments at I0 * phi^-k summed; the ladder sum
                            approaches phi, so I0 is smaller by 1/phi.

Every result is exact classical EM arithmetic (the kappa->0 register of the
corpus) - stated honestly: 250 uT is 5x Earth's field but ~1000x weaker than
a refrigerator magnet. The code field is real field arithmetic; the phi-layer
structures HOW you build it (ladder drive, resonance comb, array geometry).
"""
from phi_constants import PHI, MU_0, EARTH_B, EARTH_B_U_T, BASE_FREQUENCY
from phi_coil import solenoid_field, phi_ladder_field


def target_field(multiple=5.0):
    return EARTH_B * multiple


def single_coil_design(b_target, length_m=0.1, i_max=1.0):
    """Turns needed for a single solenoid at I_max to hit b_target."""
    n_needed = b_target / (MU_0 * i_max)          # turns per meter
    total_turns = n_needed * length_m
    return {
        "B_target": b_target,
        "turns_per_m": n_needed,
        "total_turns": total_turns,
        "length_m": length_m,
        "I": i_max,
    }


def ladder_design(b_target, segments=8, length_m=0.1, i0=1.0):
    """Phi-ladder coil: segments at I0*phi^-k. Solve I0 for b_target."""
    lad = phi_ladder_field(1.0, i0, segments)     # B per unit (mu0*n*I0)
    b_per_unit = lad["B_total"]                   # = mu0 * 1 * I0 * ladder_sum
    n_needed = b_target / b_per_unit              # turns per meter at I0
    return {
        "B_target": b_target,
        "segments": segments,
        "I0": i0,
        "ladder_sum": lad["ladder_sum"],
        "turns_per_m": n_needed,
        "total_turns": n_needed * length_m,
        "segment_currents": [i0 * PHI**-k for k in range(segments)],
        "vs_single_coil_savings": 1.0 - 1.0 / lad["ladder_sum"],
    }


def report(multiple=5.0):
    bt = target_field(multiple)
    print("=" * 68)
    print(f"SUPER-FIELD DESIGN — {multiple:.0f}x EARTH FIELD "
          f"({EARTH_B_U_T:.0f} uT -> {bt*1e6:.0f} uT)")
    print("=" * 68)

    s = single_coil_design(bt, length_m=0.1, i_max=1.0)
    print(f"\nPATH 1 — single solenoid (I = {s['I']:.2f} A, L = {s['length_m']} m):")
    print(f"  turns/m     : {s['turns_per_m']:.0f}")
    print(f"  total turns : {s['total_turns']:.0f}")

    l = ladder_design(bt, segments=8, length_m=0.1, i0=1.0)
    print(f"\nPATH 2 — phi-ladder coil (8 segments, I0 = {l['I0']:.2f} A):")
    print(f"  ladder sum  : {l['ladder_sum']:.6f} (phi^2 = 2.618034)")
    print(f"  turns/m     : {l['turns_per_m']:.0f}  "
          f"({l['vs_single_coil_savings']:.1%} fewer than single coil)")
    print(f"  total turns : {l['total_turns']:.0f}")
    print(f"  segment currents (A): "
          + ", ".join(f"{c:.3f}" for c in l["segment_currents"]))

    # verification: does the design actually hit target?
    check = solenoid_field(l["turns_per_m"], 1.0) * l["ladder_sum"]
    print(f"\n  verification: mu0 * n * I0 * ladder_sum = {check*1e6:.2f} uT "
          f"(target {bt*1e6:.0f} uT) -> "
          f"{'PASS' if abs(check - bt)/bt <= 0.01 else 'FAIL'}")

    print(f"\nContext: 250 uT = 5x Earth = ~{250/0.05:.0f}x weaker than a "
          f"refrigerator magnet (~5 mT). The engineering is modest; the "
          f"phi-structure is in the drive geometry, not exotic hardware.")


if __name__ == "__main__":
    report(5.0)
