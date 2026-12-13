#!/usr/bin/env python3
"""
EM-FEILD / PHI-FDTD — the code-based electromagnetic field engine.

A 2D TMz FDTD (Yee-grid) Maxwell solver with the phi-coupling layer:

    E_phi(kappa) = E_classical + kappa*(phi-1)*E_coherence      (Law 042)
    c_phi(kappa) = c * (1 + kappa * phi^-1 * (1 - C_vacuum))    (Law 042 sim)

Validation protocol (per the corpus harness discipline):
    kappa_phi -> 0  : exact classical Maxwell (<= 1% error)
    kappa_phi -> 1  : phi-aether coupled propagation
    sweep 0 -> 1    : continuous transition

Grid layout (TMz mode):
    Ez[i, j]  at cell centers
    Hx[i, j]  at (i, j+1/2)   - active entries [:, :-1]
    Hy[i, j]  at (i+1/2, j)   - active entries [:-1, :]

Boundaries: graded absorbing sponge, configurable per axis.
"""
import numpy as np
from phi_constants import PHI, PHI_INV, C_LIGHT, MU_0, EPS_0

C_VAC_DEFAULT = 0.7


def _taper(width):
    """Cubic graded sponge profile: edge 0.1 -> 1.0 interior (deep absorber)."""
    if width <= 0:
        return np.ones(1)
    w = np.arange(width)
    return 1.0 - 0.9 * (1.0 - w / width) ** 3


class PhiFDTD:
    def __init__(self, nx=600, ny=60, dx=1e-3, kappa_phi=0.0,
                 c_vacuum=C_VAC_DEFAULT, sponge_x=30, sponge_y=30):
        self.nx, self.ny = nx, ny
        self.dx = dx
        self.dy = dx
        self.kappa = float(kappa_phi)
        self.c_vacuum = c_vacuum

        # Law 042: c_phi = c * (1 + kappa * phi^-1 * (1 - C_vacuum))
        self.c = C_LIGHT * (1.0 + self.kappa * PHI_INV * (1.0 - c_vacuum))

        # Courant-stable dt (2D): dt <= dx/(c*sqrt(2)); 0.5x margin.
        self.dt = 0.5 * dx / (self.c * np.sqrt(2.0))

        # Medium permittivity implements the Law 042 speed exactly:
        #   1/sqrt(mu0 * eps) = c_phi
        self.eps = EPS_0 * (C_LIGHT / self.c) ** 2

        self.ez = np.zeros((nx, ny))
        self.hx = np.zeros((nx, ny))          # active [:, :-1]
        self.hy = np.zeros((nx, ny))          # active [:-1, :]
        self.coh = np.full((nx, ny), c_vacuum)
        self.t = 0.0
        self.step_count = 0

        # multiplicative 2D sponge from per-axis tapers
        # (far edge taper must be REVERSED: strong damping at the edge)
        tx = _taper(min(sponge_x, nx // 4))
        ty = _taper(min(sponge_y, ny // 4))
        damp_x = np.ones(nx)
        if len(tx) > 1:
            damp_x[:len(tx)] = tx
            damp_x[-len(tx):] = tx[::-1]
        damp_y = np.ones(ny)
        if len(ty) > 1:
            damp_y[:len(ty)] = ty
            damp_y[-len(ty):] = ty[::-1]
        self._damp = damp_x[:, None] * damp_y[None, :]

    # ------------------------------------------------------------------ #
    def step(self):
        """One Yee leapfrog update + Eq 1 coherence recursion + sponge."""
        ez, hx, hy = self.ez, self.hx, self.hy

        # H update: dB/dt = -curl E
        #   Hx: dHx/dt = -(1/mu) dEz/dy      Hy: dHy/dt = +(1/mu) dEz/dx
        hx[:, :-1] -= (self.dt / (MU_0 * self.dy)) * (ez[:, 1:] - ez[:, :-1])
        hy[:-1, :] += (self.dt / (MU_0 * self.dx)) * (ez[1:, :] - ez[:-1, :])

        # E update: dE/dt = curl H / eps  — applied to ALL cells.
        # The wrap terms read the inactive frozen-zero H entries
        # (hy[nx-1, :], hx[:, ny-1]) so edge cells get one-sided updates.
        ez += (self.dt / (self.eps * self.dx)) * (
            (hy - np.roll(hy, 1, 0)) - (hx - np.roll(hx, 1, 1))
        )

        # sponge damping
        ez *= self._damp
        hx[:, :-1] *= self._damp[:, :-1]
        hy[:-1, :] *= self._damp[:-1, :]

        # Eq 1 coherence recursion (linearized, on-grid):
        #   C_{n+1} = (1/phi) C_n + phi^-2 C_vac + kappa*(local coupling)
        # Fixed point at kappa=0 is exactly C_vacuum (1 - phi^-1 = phi^-2).
        lap = (
            np.roll(self.coh, 1, 0) + np.roll(self.coh, -1, 0)
            + np.roll(self.coh, 1, 1) + np.roll(self.coh, -1, 1)
            - 4.0 * self.coh
        )
        energy = ez * ez
        e_scale = energy.max()
        e_norm = energy / e_scale if e_scale > 0 else energy
        self.coh = (
            PHI_INV * self.coh
            + PHI_INV**2 * self.c_vacuum
            + self.kappa * (1e-3 * lap + 1e-2 * e_norm)
        )
        np.clip(self.coh, 0.0, 1.0, out=self.coh)

        self.t += self.dt
        self.step_count += 1

    # ------------------------------------------------------------------ #
    def inject_soft_source(self, i, j, amplitude, t, freq):
        """Gaussian-windowed sinusoid soft source on Ez (a code antenna feed)."""
        envelope = np.exp(-((t - 8.0 / freq) ** 2) * (freq / 4.0) ** 2)
        ii = slice(max(0, i - 1), min(self.nx, i + 2))
        jj = slice(max(0, j - 1), min(self.ny, j + 2))
        self.ez[ii, jj] += amplitude * envelope * np.cos(2 * np.pi * freq * t)

    def inject_plane_source(self, i, amplitude, t, freq):
        """Plane-wave soft source: full column of Ez (pure x-propagation)."""
        envelope = np.exp(-((t - 8.0 / freq) ** 2) * (freq / 4.0) ** 2)
        self.ez[i, :] += amplitude * envelope * np.cos(2 * np.pi * freq * t)

    def coherence_field_speed(self):
        """Local wave speed reading: c_phi(C) = c*(1 + kappa*phi^-1*(1 - C))."""
        return C_LIGHT * (1.0 + self.kappa * PHI_INV * (1.0 - self.coh))

    def energy(self):
        return float(0.5 * self.eps * np.sum(self.ez**2)
                     + 0.5 * MU_0 * np.sum(self.hx**2 + self.hy**2))


# ---------------------------------------------------------------------- #
def propagation_validation(nx=600, ny=6, dx=1e-3):
    """Validate: kappa=0 reproduces classical wave propagation; sweep kappa.

    Classical check (kappa -> 0, <= 1%): initialize a cosine packet
    (Gaussian envelope, ~20 cells/wavelength) as a plane wave, record the
    waveform at two probe points as the packet passes, cross-correlate to
    find the time-of-flight, compare the speed to c_used (Law 042: c_phi).
    """
    results = {}

    for kappa in (0.0, 0.25, 0.5, 0.75, 1.0):
        sim = PhiFDTD(nx=nx, ny=ny, dx=dx, kappa_phi=kappa,
                      sponge_x=80, sponge_y=0)
        c_used = sim.c

        # cosine packet centered at x=150, H=0 (splits into +-x packets)
        x = np.arange(nx)
        lam = 20.0
        env = np.exp(-0.5 * ((x - 150.0) / 40.0) ** 2)
        sim.ez[:, :] = (env * np.cos(2 * np.pi * x / lam))[:, None]

        x1, x2 = 300, 500            # +x packet passes at ~424 and ~988
        rec1, rec2 = [], []
        for s in range(1200):
            sim.step()
            rec1.append(sim.ez[x1, :].mean())
            rec2.append(sim.ez[x2, :].mean())

        # first-arrival (front passage) timing
        r1 = np.abs(np.array(rec1))
        r2 = np.abs(np.array(rec2))
        t1 = int(np.argmax(r1 > 0.3 * r1.max()))
        t2 = int(np.argmax(r2 > 0.3 * r2.max()))
        lag = t2 - t1
        v_measured = (x2 - x1) * dx / (lag * sim.dt)
        err = abs(v_measured - c_used) / c_used
        results[kappa] = {
            "c_used": c_used,
            "v_measured": float(v_measured),
            "error": float(err),
            "lag_steps": lag,
            "final_coherence": float(sim.coh.mean()),
        }
    return results


if __name__ == "__main__":
    print("=" * 68)
    print("PHI-FDTD PROPAGATION VALIDATION (Law 042 protocol)")
    print("=" * 68)
    res = propagation_validation()
    print(f"{'kappa':>6} {'c_used':>14} {'v_meas':>14} {'err':>8} "
          f"{'lag':>6} {'C_mean':>8}")
    for k, r in res.items():
        print(f"{k:>6.2f} {r['c_used']:>14.4e} {r['v_measured']:>14.4e} "
              f"{r['error']:>8.4f} {r['lag_steps']:>6d} "
              f"{r['final_coherence']:>8.4f}")
    k0 = res[0.0]
    status = "PASS" if k0["error"] <= 0.01 else "FAIL"
    print(f"\nClassical limit (kappa=0): error = {k0['error']:.4%} -> {status}")
    print(f"Law 042 phi-speed: c(kappa=1) = {res[1.0]['c_used']/C_LIGHT:.4f} c "
          f"= c*(1 + phi^-1*(1-C_vac))")
