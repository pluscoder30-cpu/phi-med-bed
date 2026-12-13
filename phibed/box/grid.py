# -*- coding: utf-8 -*-
"""
phibed/box/grid.py — the voxel lattice + D-cap projection (PT4a; Task 4).

``em-feild/phi_fdtd.py``-backed 2D projection. The solver is DECLARED as
``"phi_fdtd-2D-TMz"`` (2D TMz only — MAP.md R9/O6): the voxel D-cap is a
2D-solver-backed projection until a 3D solver exists.

D-cap (3D-008): D <= 0.436737 over the person-sized voxel set before EMIT.

D-CAP CATEGORY MAPPING (stated, SIMS §6 item 3): the ``D = 1 - C_fdtd`` computed
here is the **05-doc box-receipt model** (05_WAVE_CLI_DEVICE.md:134), NOT
3D-008's literal ratio-distance density. The category mapping is declared in
the receipt so the two are never conflated.

Law 2900 deviation (MAP.md R8): the phi-array gain claim is REFUTED in the
corpus's own validation (``em_feild_results.json:49-51,61``: measured ratio
0.9999999999999998 vs prediction 1.618, ``law2900_pass: false``). This module
does NOT claim phi-array gain anywhere.

Zero-forcing walls are V2 (05:99,131): multi-output playback does not exist in
wave mode, so the zero-force claim is spoken as a V2 statement, never as a
delivered capability.
"""
from __future__ import annotations

import numpy as np
from phi_fdtd import PhiFDTD, C_LIGHT

from phibed import C_CRIT, D_CAP

#: The declared solver (2D TMz; MAP.md R9/O6).
SOLVER_NAME = "phi_fdtd-2D-TMz"

#: The D-cap category mapping (the 05-doc box-receipt model, not 3D-008's
#: literal ratio-distance density).
D_CAP_CATEGORY_MAPPING = {
 "computed": "D = 1 - C_fdtd over the person-sized voxel set",
 "model": "the 05-doc box-receipt model (05_WAVE_CLI_DEVICE.md:134)",
 "not": "3D-008's literal ratio-distance density",
 "source": "SIMS/README.md §6 item 3; BUILD_PLAN Task 4",
}

#: Zero-forcing walls are V2 until multi-output playback exists (05:99,131).
ZERO_FORCING_V2 = (
 "V2 STATEMENT: zero-forcing walls (w = H^H (eps I + H H^H)^-1) are a V2 "
 "capability until multi-output playback exists (05:99,131); wave mode "
 "makes no zero-force claim.")

#: Law 2900 deviation (MAP.md R8): the phi-array gain claim is refuted.
LAW_2900_DEVIATION = (
 "Law 2900 phi-array gain is REFUTED (em_feild_results.json:49-51,61: "
 "measured ratio 0.9999999999999998 vs prediction 1.618, law2900_pass: "
 "false). This module claims no phi-array gain.")

#: The default grid (the S4 parameters: 2 m x 2 m, 20 cells/wavelength).
NX = 400
NY = 400
DX = 5e-3
STEPS = 2000
SPONGE = 40
SRC_FREQ = C_LIGHT / (20.0 * DX)   # 3 GHz, ~20 cells/wavelength
# the person-sized voxel set: an ellipse 200 x 80 cells (1.0 m x 0.4 m)
VOX_A = 100
VOX_B = 40
VOX_CX = NX // 2
VOX_CY = NY // 2


class VoxelGrid:
 """The phi_fdtd-2D-TMz voxel lattice + the D-cap projection."""

 SOLVER = SOLVER_NAME

 def __init__(self, nx: int = NX, ny: int = NY, dx: float = DX,
     kappa_phi: float = 1.0, c_vacuum: float = 0.7,
     steps: int = STEPS, sponge: int = SPONGE,
     inject: bool = True):
  self.nx, self.ny, self.dx = int(nx), int(ny), float(dx)
  self.kappa = float(kappa_phi)
  self.c_vacuum = float(c_vacuum)
  self.steps = int(steps)
  self.sponge = int(sponge)
  self.inject = bool(inject)
  #: The cached coherence field (the field view's heatmap source). The
  #: 2000-step FDTD is a ONE-TIME cost, never a 1 s loop (UI_DESIGN §7.5).
  self._field_cache: dict | None = None

 def _voxel_mask(self) -> np.ndarray:
  yy, xx = np.mgrid[0:self.nx, 0:self.ny]
  return (((xx - VOX_CX) / VOX_A) ** 2
    + ((yy - VOX_CY) / VOX_B) ** 2 <= 1.0)

 def _solve(self):
  """The single solver path: run the 2D-TMz FDTD, return (sim, mask).

  Both ``run`` and ``field_snapshot`` call this, so the physics has
  exactly one implementation (UI_DESIGN §7.5: the field view must not
  drift from the box receipt's D-cap).
  """
  sim = PhiFDTD(nx=self.nx, ny=self.ny, dx=self.dx,
      kappa_phi=self.kappa, c_vacuum=self.c_vacuum,
      sponge_x=self.sponge, sponge_y=self.sponge)
  dt = sim.dt
  src_i, src_j = self.nx // 2, self.ny // 2
  for s in range(self.steps):
   if self.inject:
    sim.inject_soft_source(src_i, src_j, 1.0, s * dt, SRC_FREQ)
   sim.step()
  return sim, self._voxel_mask()

 def field_snapshot(self) -> dict:
  """The full coherence field + the D-cap stats (CACHED).

  The field view's heatmap source: the real ``sim.coh`` lattice (nx, ny)
  plus the voxel D-cap projection. The 2000-step FDTD runs ONCE per
  instance; the UI refreshes the heatmap from this snapshot on a slow
  cadence (never a 1 s loop — UI_DESIGN §7.5).
  """
  if self._field_cache is None:
   sim, mask = self._solve()
   coh = sim.coh[mask]
   d_mean = 1.0 - float(coh.mean())
   self._field_cache = {
    "solver": SOLVER_NAME,
    "nx": self.nx, "ny": self.ny, "dx": self.dx,
    "steps": self.steps,
    "coh": sim.coh.copy(),
    "mask": mask.copy(),
    "n_voxel_cells": int(mask.sum()),
    "C_mean_voxel": float(coh.mean()),
    "C_min_voxel": float(coh.min()),
    "C_max_voxel": float(coh.max()),
    "D_mean": d_mean,
    "D_max": 1.0 - float(coh.min()),
    "D_cap": D_CAP,
    "C_crit": C_CRIT,
    "pass": d_mean <= D_CAP,
    "energy": sim.energy,
    "ez_peak": float(np.abs(sim.ez).max()),
   }
  return self._field_cache

 def coherence_array(self) -> np.ndarray:
  """The full 2D coherence field (nx, ny) — the heatmap's source."""
  return self.field_snapshot["coh"]

 def run(self) -> dict:
  """Run the 2D-TMz solver and compute the voxel D-cap projection."""
  sim, mask = self._solve()
  coh = sim.coh[mask]
  d_mean = 1.0 - float(coh.mean())
  d_max = 1.0 - float(coh.min())
  return {
   "solver": SOLVER_NAME,
   "kappa": self.kappa,
   "c_vacuum": self.c_vacuum,
   "inject": self.inject,
   "steps": self.steps,
   "dt_s": sim.dt,
   "c_phi_over_c": sim.c / C_LIGHT,
   "n_voxel_cells": int(mask.sum()),
   "C_mean_voxel": float(coh.mean()),
   "C_min_voxel": float(coh.min()),
   "C_max_voxel": float(coh.max()),
   "D_mean": d_mean,
   "D_max": d_max,
   "D_cap": D_CAP,
   "C_crit": C_CRIT,
   "pass": d_mean <= D_CAP,
   "energy": sim.energy,
   "ez_peak": float(np.abs(sim.ez).max()),
  }

 def d_cap_receipt(self) -> dict:
  """The D-cap box receipt (the G2 gate's input; PT4b seals it)."""
  r = self.run()
  return {
   "solver": SOLVER_NAME,
   "D_mean": r["D_mean"],
   "D_cap": D_CAP,
   "C_crit": C_CRIT,
   "kappa": r["kappa"],
   "c_vacuum": r["c_vacuum"],
   "n_voxel_cells": r["n_voxel_cells"],
   "pass": r["pass"],
   "category_mapping": D_CAP_CATEGORY_MAPPING,
   "zero_forcing": ZERO_FORCING_V2,
   "law_2900_deviation": LAW_2900_DEVIATION,
  }
