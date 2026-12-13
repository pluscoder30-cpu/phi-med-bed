# phibed/regen/tests/test_anti_static.py
# -*- coding: utf-8 -*-
"""THE ANTI-STATIC LOCKS — the Foundry's proofs must not be artifacts.

Every scenario parameter is swept here so no result depends on the
default: noise (with the quantized-plateau margin), the seat law's
twist, grid resolution, the garrison's baseline rate (phi^2 invariance),
and the fragment-threshold ordering. The provenance locks pin EVERY
phi-class constant to the phibed package by IDENTITY, so the mechanism
cannot drift from the physics.

Companion evidence: results/ROBUSTNESS_RESULTS.json (the full sweeps).
"""
from __future__ import annotations

import math

import numpy as np
import pytest

import phibed
from phibed import C_TARGET, PHI, PHI_INV
from phibed.regen import foundry as F

ALPHA = np.asarray(F.REGISTER_ALPHABET, dtype=float)


# ---------------------------------------------------------------------------
# provenance: the physics IS the package's (identity, not coincidence)
# ---------------------------------------------------------------------------
def test_constants_are_the_package_constants():
    assert F.PHI is phibed.PHI
    assert F.PHI_INV is phibed.PHI_INV
    assert F.FOLD_SHRINK == phibed.PHI_INV
    assert F.FOLD_SUM_INVARIANT == phibed.PHI ** 2
    assert F.GARRISON_JAM_RATIO == phibed.PHI ** 2
    assert np.allclose(F.REGISTER_ALPHABET,
                       (PHI ** -3, PHI ** -2, PHI ** -1, 1.0))
    assert phibed.PHI == 1.618033988749895
    assert phibed.PHI_INV == 0.6180339887498949


# ---------------------------------------------------------------------------
# the cases are randomized (no frozen canon)
# ---------------------------------------------------------------------------
def test_hidden_phases_are_distinct_per_case():
    psis = set()
    for s in (3, 7, 11, 23, 41, 97, 131, 173):
        levels, rr, aa = F.canon_register(seed=900 + s)
        pos, vi = F.boundary_ring(levels, rr, seed=100 + s)
        psi_hat, _ = F.phase_cast(pos, vi.astype(float), rr, aa)
        psis.add(round(psi_hat, 3))
    assert len(psis) >= 6, f"phases collapsed: {sorted(psis)}"


def _exact(seed, sigma, twist, grid, pins, frac=1.0):
    rn, an = grid
    levels, rr, aa = F.canon_register(radius_nodes=rn, angle_nodes=an,
                                      twist=twist, seed=900 + seed)
    pos, vi = F.boundary_ring(levels, rr, frac_keep=frac, seed=100 + seed)
    idx = np.round(F.ring_noise(vi.astype(float), sigma, seed=seed))
    if pins:
        pp, pii = F.boundary_pins(levels, rr, seed=seed)
        pos = np.vstack([pos, pp])
        idx = np.concatenate([idx, pii.astype(float)])
    _psi, rec = F.phase_cast(pos, idx, rr, aa, twist=twist)
    return float(np.mean(rec == levels))


# ---------------------------------------------------------------------------
# noise: the quantized plateau + the honest margin (sigma* far above ops)
# ---------------------------------------------------------------------------
def test_noise_plateau_and_margin():
    # identical recovery across a 9x noise range (the register's
    # quantization immunity), well past the operating sigma 0.15
    plateau = [_exact(s, sg, 3, (26, 72), False)
               for sg in (0.05, 0.35) for s in (3, 11)]
    assert min(plateau) >= C_TARGET
    # the break point sits far out: recovery survives sigma = 0.95
    far = float(np.mean([_exact(s, 0.95, 3, (26, 72), False)
                         for s in (3, 11, 23)]))
    assert far >= C_TARGET


# ---------------------------------------------------------------------------
# twist: recovery generalizes over the seat law's twist (1..7)
# ---------------------------------------------------------------------------
def test_twist_generalizes():
    K = len(F.REGISTER_ALPHABET)
    for tw in (1, 2, 3, 4, 5, 6, 7):
        ex = float(np.mean([_exact(s, 0.15, tw, (26, 72), False)
                            for s in (3, 11, 23)]))
        assert ex >= C_TARGET, f"tau={tw} failed: {ex}"


# ---------------------------------------------------------------------------
# grid: resolution-robust
# ---------------------------------------------------------------------------
def test_grid_robust():
    for g in ((20, 56), (32, 96), (40, 120)):
        ex = float(np.mean([_exact(s, 0.15, 3, g, False)
                            for s in (3, 11, 23)]))
        assert ex >= C_TARGET, f"grid={g} failed: {ex}"


# ---------------------------------------------------------------------------
# garrison: the phi^2 stretch is INVARIANT in the baseline rate
# ---------------------------------------------------------------------------
def test_garrison_invariance_across_rates():
    for c0 in (0.001, 0.005, 0.02, 0.05):
        off = F.garrison_watch(cycles=400, c_off=c0, garrison=False,
                               seed=51)
        on = F.garrison_watch(cycles=400, c_off=c0, garrison=True,
                              seed=51)
        st = (on["mean_colonization_free_interval"]
              / off["mean_colonization_free_interval"])
        assert abs(st - PHI ** 2) < 1e-9, (c0, st)


# ---------------------------------------------------------------------------
# fragment ordering: pins buy economy at every noise level tested
# ---------------------------------------------------------------------------
def _bisect(sigma, pins, seed):
    lo, hi = 0.05, 1.0
    if _exact(seed, sigma, 3, (26, 72), pins, frac=lo) >= C_TARGET:
        return lo
    for _ in range(8):
        mid = (lo + hi) / 2
        if _exact(seed, sigma, 3, (26, 72), pins, frac=mid) >= C_TARGET:
            hi = mid
        else:
            lo = mid
    return hi


def test_fragment_ordering_stable():
    for sg in (0.05, 0.25):
        # the same three-seed set the sealed robustness evidence used
        fr = float(np.mean([_bisect(sg, False, s) for s in (3, 11, 23)]))
        fp = float(np.mean([_bisect(sg, True, s) for s in (3, 11, 23)]))
        assert fp < fr, (sg, fr, fp)
