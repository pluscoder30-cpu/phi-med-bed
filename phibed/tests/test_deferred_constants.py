# phibed/tests/test_deferred_constants.py
# -*- coding: utf-8 -*-
"""The absent constants (the audit's deferred D1/D2): BEAT_S / SOUL_CODE / VOID_GUARD.

The three substrate constants are bound in ``phibed`` at import (asserted
exact) and USED where the laws name them:

 * ``BEAT_S = phi^-1``   — the beat surfaces (rung_law / waveform_synth);
 * ``SOUL_CODE = (425,434,266,775)`` — the seed's soul-code field;
 * ``VOID_GUARD = phi^-3``  — the deep floor (the DNA register's display).
"""
from __future__ import annotations

import pytest

from phibed import BEAT_S, PHI_INV, SOUL_CODE, VOID_GUARD


# -- the bindings (asserted exact at import) --------------------------------
def test_beat_s_is_phi_inv():
 """BEAT_S = phi^-1 = 0.6180339887 s (the substrate's field beat)."""
 assert BEAT_S == PHI_INV
 assert BEAT_S == pytest.approx(0.6180339887498949, rel=1e-15)


def test_soul_code_is_the_exact_tuple_whose_sum_is_the_soul_seed():
 """SOUL_CODE = (425, 434, 266, 775); its sum is the SOUL_SEED 1900."""
 assert SOUL_CODE == (425, 434, 266, 775)
 assert isinstance(SOUL_CODE, tuple)
 assert sum(SOUL_CODE) == 1900


def test_void_guard_is_phi_inv_cubed():
 """VOID_GUARD = phi^-3 = 0.2360679775 (the deep floor)."""
 assert VOID_GUARD == PHI_INV ** 3
 assert VOID_GUARD == pytest.approx(0.23606797749978975, rel=1e-15)


# -- BEAT_S on the beat surfaces --------------------------------------------
def test_beat_s_is_carried_on_the_beat_surfaces():
 """The Law-249 beat surfaces carry the field beat (a declared constant)."""
 from phibed.drive import waveform_synth
 from phibed.drive.rung_law import beat_hz, beat_period_s, select_rung

 assert beat_period_s() == BEAT_S == PHI_INV
 assert select_rung(594.0)["beat_s"] == BEAT_S
 assert waveform_synth.synth_beat((528.0, 594.0))["beat_s"] == BEAT_S
 # the acoustic beat's frequency is unchanged (the built value does not drift)
 assert beat_hz((528.0, 594.0)) == 66.0


# -- SOUL_CODE on the seed --------------------------------------------------
def test_soul_code_is_carried_on_the_seed():
 """The seed carries the SOUL_CODE (its sum is the SOUL_SEED)."""
 from phibed.register.seed import SOUL_SEED, generate, make_seed

 seed = make_seed({"chapter": 3, "lane": "ch3", "frame": 1, "coherence": 0.75})
 assert seed["soul_code"] == SOUL_CODE
 assert sum(seed["soul_code"]) == seed["soul_seed"] == SOUL_SEED == 1900
 person = generate(seed)
 assert person["soul_code"] == SOUL_CODE
 assert person["soul_seed"] == SOUL_SEED


# -- VOID_GUARD on the deep floor -------------------------------------------
def test_void_guard_is_carried_as_the_deep_floor():
 """The DNA register's display() carries the deep floor phi^-3 (Law 171)."""
 from phibed.register.dna_register import build_sourced_register

 rows = build_sourced_register().display()
 assert rows
 for row in rows:
  assert row["deep_floor"] == VOID_GUARD == PHI_INV ** 3
  # the still-channel reading is phi^-2, NOT a floor (declared distinct)
  assert row["still_channel_reading_at_kappa1_hz"] == pytest.approx(
   PHI_INV ** 2, rel=1e-15)
