# phibed/sniffer/tests/test_law_wiring.py
# -*- coding: utf-8 -*-
"""The sniffer's law wiring (the deferred D6): Law 189's κ coupling + Law 190's
true projection on the lock-on.

 (a) ``law189.transport_decay(distance, lambda, kappa=0, c_channel=C_CRIT)``
  applies the law's Stage-2 coupling ``(1 + kappa*(phi-1)*(1-C_channel))``;
  the default kappa=0 reproduces the built ``e^(-d/(phi*lambda))`` EXACTLY;
 (b) ``people.lock_on`` keeps the built chosen scalar measure (the projection
  is NOT a drop-in) and carries the TRUE Law-190 form ``⟨input|stored⟩²``,
  reused from ``nanobots/template.py``, with the relationship declared.
"""
from __future__ import annotations

import math

import pytest

from phibed import C_CRIT, F_BASE, PHI, PHI_INV
from phibed.sniffer.law189 import FIDELITY_FLOOR, transport_decay
from phibed.sniffer.people import (
    LAW190_LADDER_RUNGS,
    _ladder_profile,
    estimate_people,
    law190_projection,
    lock_on,
)
from phibed.sniffer.record import simulate_series


# -- (a) Law 189's κ coupling ----------------------------------------------
def test_transport_decay_default_is_the_built_exponential():
    """The default kappa=0 reproduces e^(-d/(phi*lambda)) EXACTLY."""
    for d, lam in ((1.0, 0.125), (5.0, 0.125), (0.0, 0.125), (139.0, 0.125)):
        assert transport_decay(d, lam) == pytest.approx(
            math.exp(-d / (PHI * lam)), rel=1e-15)
        assert transport_decay(d, lam, kappa=0.0) == pytest.approx(
            math.exp(-d / (PHI * lam)), rel=1e-15)


def test_transport_decay_applies_the_stage2_coupling():
    """C_received = C_sent*(1 + kappa*(phi-1)*(1-C_channel))*e^(-d/(phi*lam))."""
    d, lam = 1.0, 0.125
    decay = math.exp(-d / (PHI * lam))
    for kappa in (0.0, 0.25, 0.5, 0.75, 1.0):
        factor = 1.0 + kappa * (PHI - 1.0) * (1.0 - C_CRIT)
        assert transport_decay(d, lam, kappa=kappa) == pytest.approx(
            factor * decay, rel=1e-15)
    # the channel coherence is a parameter (the law's C_channel)
    assert transport_decay(d, lam, kappa=1.0, c_channel=0.0) == pytest.approx(
        (1.0 + (PHI - 1.0)) * decay, rel=1e-15)


def test_transport_decay_floors_at_the_never_zero_ground():
    """A long-range channel reads the floor, never an exact zero (Law 171)."""
    assert transport_decay(1e6, 0.125) == FIDELITY_FLOOR > 0.0
    assert transport_decay(1e6, 0.125, kappa=1.0) > 0.0


# -- (b) Law 190's true projection on the lock-on ---------------------------
def test_lock_on_keeps_the_built_measure():
    """The built chosen scalar measure is unchanged (the projection is not a
 drop-in): on-rung coherence/match_strength/confidence = 1."""
    for n in range(10):
        lock = lock_on(F_BASE * PHI ** n)
        assert lock["coherence"] == pytest.approx(1.0, rel=1e-12)
        assert lock["match_strength"] == pytest.approx(1.0, rel=1e-12)
        assert lock["confidence"] == pytest.approx(1.0, rel=1e-12)
        assert lock["rung"] == n
    # the declared worst-case bound is unchanged
    lock = lock_on(F_BASE * PHI ** 3.5)
    assert lock["coherence"] >= 0.9717
    assert lock["coherence"] < 0.9718
    assert lock["match_strength"] == pytest.approx(
        lock["coherence"] ** PHI_INV, rel=1e-12)


def test_lock_on_carries_the_true_law190_projection():
    """The lock-on carries ⟨input|stored⟩² (the vector projection, reused)."""
    for n in range(10):
        lock = lock_on(F_BASE * PHI ** n)
        assert lock["law190_projection"] == pytest.approx(1.0, rel=1e-12)
        assert 0.0 < lock["law190_projection"] <= 1.0
    # off the rung the projection is < 1 (a genuine resonance strength)
    off = lock_on(F_BASE * PHI ** 3.5)
    assert off["law190_projection"] < 1.0
    assert off["law190_projection"] > 0.0


def test_law190_projection_reuses_the_template_implementation():
    """The projection IS nanobots/template.coherence_projection on the profiles."""
    from phibed.nanobots.template import coherence_projection

    f, r = F_BASE * PHI ** 3.5, F_BASE * PHI ** 3
    expect = coherence_projection(_ladder_profile(f), _ladder_profile(r))
    got = law190_projection(f, r)
    assert got["projection_raw"] == pytest.approx(expect["projection"], rel=1e-15)
    assert got["projection"] == pytest.approx(expect["projection"], rel=1e-15)
    assert got["ok"] is True and got["refused"] is False
    # the profile basis is the 10 body rungs
    assert LAW190_LADDER_RUNGS == tuple(range(10))
    assert len(_ladder_profile(F_BASE)) == 10


def test_the_projection_is_not_a_drop_in_and_the_default_is_kept():
    """The declaration carries the relationship (the built default is kept)."""
    lock = lock_on(F_BASE * PHI ** 3.5)
    rel = lock["law190_relationship"]
    assert "CHOSEN scalar overlap" in rel
    assert "NOT" in rel and "drop-in" in rel
    assert "law190_projection" in rel
    # the built confidence is still the chosen measure (not the projection)
    assert lock["confidence"] == pytest.approx(
        lock["coherence"] ** PHI_INV, rel=1e-12)
    # the projection is a different quantity (not a drop-in replacement)
    assert abs(lock["confidence"] - lock["law190_projection"]) > 1e-6


def test_estimate_people_carries_the_projection():
    """The people map carries the per-person Law-190 projection."""
    people = estimate_people(simulate_series(n_people=3, seed=41))
    assert people["count"] == 3
    for p in people["people"]:
        assert 0.0 < p["law190_projection"] <= 1.0
    assert "law190_projection" in people["declaration"]
