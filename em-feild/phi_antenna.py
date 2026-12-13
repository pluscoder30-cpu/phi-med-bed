#!/usr/bin/env python3
"""
EM-FEILD / PHI-ANTENNA — code-based antennas that propagate.

A code antenna is a feed site on the FDTD grid: a soft source on Ez that
radiates outward through the solver. An ARRAY is a set of feeds at
phi-spaced positions (Law 2900):

    element spacing  d_n = d0 * phi^n
    array gain       G = G0 * N * (1 + 1/phi)   (phi-array vs uniform)

This module builds both:
    1. Analytic array factor: |AF(theta)| = |sum exp(j k d_n sin(theta))|
       - compares phi-spaced vs uniform spacing peak gain
    2. Grid-fed antenna: feeds the FDTD engine with an N-element array
       and measures radiated amplitude at a probe ring
"""
import numpy as np
from phi_constants import PHI, PHI_INV, C_LIGHT
from phi_fdtd import PhiFDTD


def array_factor(spacings, theta, wavelength):
    """|AF| for element positions (m) at angle theta (rad)."""
    k = 2 * np.pi / wavelength
    phase = np.array([k * d * np.sin(theta) for d in spacings])
    af = np.abs(np.exp(1j * phase).sum())
    return af


def phi_spacings(d0, n):
    """Law 2900: d_n = d0 * phi^n."""
    return [d0 * PHI**k for k in range(n)]


def uniform_spacings(d0, n):
    return [d0 for _ in range(n)]


def array_gain_comparison(n=8, d0_frac=0.125, freq=3e9):
    """Law 2900 validation: peak |AF| of phi-array vs uniform array.

    d0_frac = d0/wavelength; phi-spacings d_k = d0*phi^k (Law 2900).
    theta grid is fine enough to resolve the fast AF oscillation of the
    largest spacing (d_max ~ 3.6 wavelengths).
    """
    wavelength = C_LIGHT / freq
    d0 = d0_frac * wavelength
    thetas = np.linspace(-np.pi / 2, np.pi / 2, 20001)

    af_phi = max(array_factor(phi_spacings(d0, n), t, wavelength) for t in thetas)
    af_uni = max(array_factor(uniform_spacings(d0, n), t, wavelength) for t in thetas)
    ratio = af_phi / af_uni

    return {
        "n_elements": n,
        "af_phi": float(af_phi),
        "af_uniform": float(af_uni),
        "gain_ratio_measured": float(ratio),
        "law2900_prediction": float(PHI),          # G = G0*N*(1+1/phi) -> phi*N vs N
        "law2900_error": float(abs(ratio - PHI) / PHI),
    }


def grid_antenna_radiation(n_elements=5, d0=6, steps=800,
                           kappa_phi=0.0, dx=1e-3):
    """Feed an N-element phi-spaced array into the FDTD grid; measure radiation.

    Returns mean |Ez| on a probe ring and total radiated energy.
    Element spacing on grid: d_n = d0 * phi^n cells (Law 2900 geometry).
    The array is a row of feeds (code dipole array) along x at mid-height.
    """
    sim = PhiFDTD(nx=320, ny=320, dx=dx, kappa_phi=kappa_phi)
    dt = sim.dt
    f_grid = 1.0 / (56.0 * dt)   # ~20 cells/wavelength: low dispersion

    cx, cy = sim.nx // 2, sim.ny // 2
    # phi-spaced feed positions along x (Law 2900: d_n = d0*phi^n)
    feed_is = [int(round(d0 * PHI**k / dx)) for k in range(n_elements)]
    feed_is = [cx + fi - feed_is[len(feed_is) // 2] for fi in feed_is]

    for s in range(steps):
        for fi in feed_is:
            sim.inject_soft_source(fi, cy, 1.0, s * dt, f_grid)
        sim.step()

    # probe ring at radius 90 cells (interior of the sponge)
    e = np.abs(sim.ez)
    yy, xx = np.mgrid[0:sim.nx, 0:sim.ny]
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    ring = (rr > 88) & (rr < 92)
    ring_amp = float(e[ring].mean()) if ring.any() else 0.0

    return {
        "elements": n_elements,
        "kappa": kappa_phi,
        "ring_mean_amplitude": ring_amp,
        "ring_peak_amplitude": float(e[ring].max()) if ring.any() else 0.0,
        "total_energy": sim.energy(),
        "steps": steps,
    }


if __name__ == "__main__":
    print("=" * 68)
    print("LAW 2900 — PHI ARRAY GAIN (analytic array factor)")
    print("=" * 68)
    g = array_gain_comparison()
    for k, v in g.items():
        print(f"  {k:>24}: {v}")
    ok = "PASS" if g["law2900_error"] <= 0.01 else "DEVIATION"
    print(f"  Law 2900 check: ratio={g['gain_ratio_measured']:.4f} "
          f"vs phi=1.6180 -> {ok}")

    print()
    print("=" * 68)
    print("GRID-FED PHI ARRAY RADIATION (FDTD)")
    print("=" * 68)
    for kappa in (0.0, 0.5, 1.0):
        r = grid_antenna_radiation(kappa_phi=kappa)
        print(f"  kappa={kappa:.2f}  ring_mean={r['ring_mean_amplitude']:.6e}  "
              f"ring_peak={r['ring_peak_amplitude']:.6e}  "
              f"energy={r['total_energy']:.6e}")
