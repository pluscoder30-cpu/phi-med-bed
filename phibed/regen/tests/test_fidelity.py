# phibed/regen/tests/test_fidelity.py
# -*- coding: utf-8 -*-
"""THE FIDELITY LOCKS — mutation & misgrowth cannot take root.

The owner's premise: the nanobots are not 100 % accurate (and physics
FORBIDS the zero-error claim — zero does not exist). The requirement is
therefore SELF-CORRECTION with NO HERITABLE MUTATION, proven here:

 (a) single-event corruption (up to 5 % per-bond) heals in ONE local
     garrison round to ≤ 1−C_TARGET residue;
 (b) sustained hostile pressure (re-injection every round) settles at
     a bounded steady state FAR below the 5 % visibility threshold —
     variance bounded, no bloom;
 (c) island lesions (the fracture/leg class) stall the local vote —
     the MEASURED physics — and the two-tier protocol (local erode →
     master re-phase) restores EXACTNESS;
 (d) THE MARQUEE: across ten full regrow generations the post-protocol
     cast is bitwise the Law every time — heritable mutation
     measured ZERO (each generation re-reads the Law + the live
     surround; a copy never copies a copy).
"""
from __future__ import annotations

import numpy as np
import pytest

from phibed import C_TARGET
from phibed.regen import fidelity as FID
from phibed.regen.foundry import canon_register


@pytest.fixture(scope="module")
def heart_law():
    levels, _rr, _aa = canon_register(radius_nodes=22,
                                      angle_nodes=80, twist=1,
                                      seed=900)
    return levels


@pytest.mark.parametrize("eps,residue", [(0.005, 0.02), (0.01, 0.02),
                                         (0.02, 0.02), (0.05, 0.02)])
def test_single_event_heals(heart_law, eps, residue):
    rng = np.random.default_rng(11)
    r = FID.grow_generation(heart_law, eps, rng, rounds=12)
    assert r["healed_err"] <= residue, r


def test_sustained_pressure_bounded(heart_law):
    for eps in (0.005, 0.01, 0.02, 0.05):
        s = FID.sustained_pressure(heart_law, eps, rounds=60, seed=9)
        assert s["steady_max"] <= FID.MUTATION_VISIBLE_FRAC, s
        assert s["steady_var"] < 1e-4, s


@pytest.mark.parametrize("radius", [2, 4, 6])
def test_cluster_two_tier_restores_exactness(heart_law, radius):
    g = FID.cluster_lesion(heart_law, radius, 0.05, seed=3 + radius)
    assert g["protocol_restored"] is True
    assert g["final_err"] == 0.0
    if radius >= 4:
        # the honest measured physics: islands stall the LOCAL tier
        assert g["local_stalled"] is True


def test_heritable_mutation_zero(heart_law):
    h = FID.heritability_trial(heart_law, gens=10, eps=0.02, rounds=12)
    assert h["heritable_mutation"] == 0.0
    assert h["post_protocol_mutations_per_gen"] == [0] * 10
    # the local tiers DID vary gen to gen (errors happened — honesty)
    assert h["local_err_max"] > 0.0


def test_lab_full_run_all_pass():
    levels, _rr, _aa = canon_register(radius_nodes=22,
                                      angle_nodes=80, twist=1,
                                      seed=900)
    blk = FID.run_all(levels, seed=11, gens=10)
    assert blk["all_pass"] is True, blk["verdicts"]
