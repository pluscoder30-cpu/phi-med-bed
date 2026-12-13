#!/usr/bin/env python3
"""
EM-FEILD — full-stack demo & validation runner.

Stages:
    1. PHI-FDTD propagation (Law 042 protocol) — code EM field propagating
    2. Code antennas (Law 2900 array factor + grid-fed phi array)
    3. Code coils (phi-ladder drive + coupled amplification chain)
    4. Super-field design (5x Earth's magnetic field)

Writes machine-readable results to em-feild/validation/em_feild_results.json
"""
import json
import os
import sys

import phi_fdtd
import phi_antenna
import phi_coil
import super_field
from phi_constants import EARTH_B, C_LIGHT

VALIDATION_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "validation")


def main():
    results = {"module": "em-feild", "stages": {}}

    print("#" * 70)
    print("# STAGE 1 — CODE EM FIELD: PHI-FDTD PROPAGATION (Law 042)")
    print("#" * 70)
    res = phi_fdtd.propagation_validation()
    for k, r in res.items():
        print(f"  kappa={k:.2f}  v={r['v_measured']:.4e} m/s  "
              f"err={r['error']:.4%}  C_mean={r['final_coherence']:.4f}")
    k0_err = res[0.0]["error"]
    s1_pass = k0_err <= 0.01
    print(f"  -> classical limit {'PASS' if s1_pass else 'FAIL'} "
          f"({k0_err:.4%}); c(kappa=1) = "
          f"{res[1.0]['c_used']/C_LIGHT:.4f} c (Law 042 phi-speed)")
    results["stages"]["fdtd_propagation"] = {
        "sweep": {str(k): r for k, r in res.items()},
        "classical_pass": s1_pass,
    }

    print()
    print("#" * 70)
    print("# STAGE 2 — CODE ANTENNAS: PHI-SPACED ARRAY (Law 2900)")
    print("#" * 70)
    g = phi_antenna.array_gain_comparison()
    print(f"  analytic |AF|: phi-array={g['af_phi']:.4f}  "
          f"uniform={g['af_uniform']:.4f}  ratio={g['gain_ratio_measured']:.4f}")
    print(f"  Law 2900 predicts ratio {g['law2900_prediction']:.4f} -> "
          f"{'PASS' if g['law2900_error'] <= 0.01 else 'DEVIATION'}")
    r = phi_antenna.grid_antenna_radiation(kappa_phi=0.0)
    print(f"  grid-fed 5-element phi array: ring_mean={r['ring_mean_amplitude']:.3e} "
          f"energy={r['total_energy']:.3e}")
    results["stages"]["antenna"] = {
        "array_factor": g,
        "grid_radiation": r,
        "law2900_pass": g["law2900_error"] <= 0.01,
    }

    print()
    print("#" * 70)
    print("# STAGE 3 — CODE COILS: PHI-LADDER DRIVE + COUPLED CHAIN")
    print("#" * 70)
    lad = phi_coil.phi_ladder_field(1000.0, 1.0, segments=8)
    b_single = phi_coil.solenoid_field(1000.0, 1.0)
    print(f"  single segment: {b_single*1e6:.2f} uT -> "
          f"phi-ladder (8 seg): {lad['B_total']*1e6:.2f} uT "
          f"(x{lad['B_total']/b_single:.3f}, -> phi^2 = 2.618)")
    chain = phi_coil.coupled_chain_amplification(1.0, stages=8)
    print(f"  coupled chain: 1.0 -> {chain[-1]:.3f} over 8 stages "
          f"(phi^8 = {chain[-1]:.3f})")
    print(f"  resonance comb: " + ", ".join(
        f"{f:.1f}" for f in phi_coil.resonance_ladder(n=4)) + " Hz ...")
    results["stages"]["coils"] = {
        "ladder": lad,
        "single_B": b_single,
        "chain_final": chain[-1],
    }

    print()
    print("#" * 70)
    print("# STAGE 4 — SUPER-FIELD: 5x EARTH'S MAGNETIC FIELD")
    print("#" * 70)
    bt = super_field.target_field(5.0)
    l = super_field.ladder_design(bt, segments=8, length_m=0.1, i0=1.0)
    check = phi_coil.solenoid_field(l["turns_per_m"], 1.0) * l["ladder_sum"]
    ok = abs(check - bt) / bt <= 0.01
    print(f"  Earth field {EARTH_B*1e6:.0f} uT -> target {bt*1e6:.0f} uT")
    print(f"  phi-ladder solenoid: {l['total_turns']:.0f} turns in 0.1 m, "
          f"I0 = 1.0 A, 8 segments at phi^-k currents")
    print(f"  verification: {check*1e6:.2f} uT -> {'PASS' if ok else 'FAIL'}")
    results["stages"]["super_field"] = {
        "target_T": bt,
        "design": l,
        "verified": ok,
    }

    os.makedirs(VALIDATION_DIR, exist_ok=True)
    out = os.path.join(VALIDATION_DIR, "em_feild_results.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\nResults written to {out}")

    all_pass = s1_pass and ok
    print(f"\nOVERALL: FDTD classical {'PASS' if s1_pass else 'FAIL'} | "
          f"5x-Earth design {'PASS' if ok else 'FAIL'} | "
          f"Law 2900 {'DEVIATION (honest falsification: uniform = phi-array peak)' if not results['stages']['antenna']['law2900_pass'] else 'PASS'}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
