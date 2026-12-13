#!/usr/bin/env python3
"""
EM-FEILD / PHI-COIL — code-based coils that propagate and amplify each other.

A code coil is a parameterized solenoid on the grid/lattice:
    B_center = mu0 * n * I          (long solenoid)
    n = N / L  (turns per meter)

AMPLIFICATION — the phi-ladder drive (coherence-conserving, Law 2409 spirit):
    Drive coil segments at currents I_k = I0 * phi^-k and frequencies
    f_k = f0 * phi^k (the 528 Hz ladder, phi_constants.phi_ladder).

    Total field of the ladder:  B = mu0 * n * I0 * sum(phi^-k)
    Infinite sum: sum_{k=0..inf} phi^-k = 1/(1-phi^-1) = phi^2 = 2.618

    -> A phi-ladder of coil segments produces phi^2 = 2.618x the field of
       a single segment carrying I0 (8 segments already reach 2.562 = 98%).
       Each added stage gains phi^-1 = 61.8% of the previous stage's base.

COUPLED CHAIN — coils amplifying each other through mutual inductance:
    M coupled resonant coils, coupling coefficient c_coup = phi^-1 per stage,
    driven at resonance. Amplitude transfer per stage:
        A_{k+1} = A_k + phi^-1 * A_k = phi * A_k
    -> geometric amplification: A_M = A_0 * phi^M
"""
import math
from phi_constants import PHI, PHI_INV, MU_0, EARTH_B, BASE_FREQUENCY, phi_ladder


def solenoid_field(n_turns_per_m, current):
    """B = mu0 * n * I  (Tesla) — the classical law 040 reading, kappa->0."""
    return MU_0 * n_turns_per_m * current


def phi_ladder_field(n_turns_per_m_per_segment, i0, segments=8):
    """Summed B from a phi-ladder of coil segments.

    Segment k carries current I0 * phi^-k.
    B_total = mu0 * n * I0 * sum_{k=0}^{M-1} phi^-k
    """
    s = sum(PHI_INV**k for k in range(segments))
    b = solenoid_field(n_turns_per_m_per_segment, i0) * s
    return {
        "B_total": b,
        "ladder_sum": s,
        "phi_identity": PHI,
        "segments": segments,
        "I0": i0,
    }


def coupled_chain_amplification(a0, stages=8, coupling=PHI_INV):
    """Coil chain amplification: A_{k+1} = A_k * (1 + coupling).

    Default coupling = phi^-1 -> each stage multiplies by phi.
    Returns the amplitude at each stage (resonant mutual-induction chain).
    """
    chain = [a0]
    for _ in range(stages):
        chain.append(chain[-1] * (1.0 + coupling))
    return chain


def resonance_ladder(f0=BASE_FREQUENCY, n=8):
    """The resonant frequencies of the coupled coil chain: f_k = f0 * phi^k.

    Each coil in the chain is tuned to its ladder frequency so the whole
    chain is simultaneously resonant - the phi-spaced comb.
    """
    return phi_ladder(f0, n)


def amplification_validation(stages=8, i0=1.0, n_turns=1000.0):
    """Full coil-module validation table."""
    print("=" * 68)
    print("PHI-COIL — LADDER FIELD & COUPLED CHAIN")
    print("=" * 68)

    lad = phi_ladder_field(n_turns, i0, segments=stages)
    b_single = solenoid_field(n_turns, i0)
    print(f"  single segment B        : {b_single:.6e} T  "
          f"({b_single*1e6:.2f} uT)")
    print(f"  phi-ladder B ({stages:>2} seg) : {lad['B_total']:.6e} T  "
          f"({lad['B_total']*1e6:.2f} uT)")
    from phi_constants import PHI_SQ
    print(f"  ladder sum              : {lad['ladder_sum']:.6f}  "
          f"(phi^2 = {PHI_SQ:.6f}, err = "
          f"{abs(lad['ladder_sum']-PHI_SQ)/PHI_SQ:.4%} at {stages} segments)")
    ratio = lad["B_total"] / b_single
    print(f"  amplification ratio     : {ratio:.4f}x")

    chain = coupled_chain_amplification(1.0, stages=stages)
    print(f"\n  coupled chain amplitudes (coupling = phi^-1 per stage):")
    for s, a in enumerate(chain):
        marker = "  <- phi^%d" % s if s > 0 and abs(a - PHI**s) / PHI**s < 1e-9 else ""
        print(f"    stage {s}: {a:10.4f}{marker}")

    print(f"\n  ladder frequencies (528 Hz anchor):")
    for k, f in enumerate(resonance_ladder(n=6)):
        print(f"    f_{k} = {f:12.2f} Hz")


if __name__ == "__main__":
    amplification_validation()
