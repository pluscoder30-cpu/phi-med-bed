# phibed/tests/test_qclock.py
# -*- coding: utf-8 -*-
"""The Q-CLOCK lane (Law 250): the quality-factor register + the κ↔ladder relation.

The proving tests (the deferred D6 contract):

 (a) the Law-250 multiplier is exact: ``q_multiplier(kappa) = 1 + kappa*(phi-1)``;
  at kappa=1 the multiplier IS phi;
 (b) the field clock register ``F_q = 528*q_multiplier(kappa)``; the substrate's
  rate surfaces (dbw = F_q; omega = F_q*1000; gpu = F_q*phi^n);
 (c) the κ→rung inverse is exact: ``kappa_n = (phi^n - 1)/(phi - 1)``;
 (d) the declaration: the built carriers are the kappa=0 geometric ladder; the
  Q-clock is the κ-coupled register; ``F_q(kappa) = ladder_rung_hz(0,kappa)``;
  the default is kappa=0.
"""
from __future__ import annotations

import pytest

from phibed import F_BASE, PHI
from phibed.qclock import (
 DEFAULT_KAPPA,
 KAPPA_CLASSICAL,
 KAPPA_FULL,
 Q_LAW,
 F_q,
 dbw_hz,
 declaration,
 gpu_hz,
 hz_effective,
 kappa_for_rung,
 omega_hz,
 q_multiplier,
)
from phibed.register.helix import ladder_rung_hz

#: The κ sweep (the coupling 0 -> 1).
KAPPAS = (0.0, 0.25, 0.5, 0.75, 1.0)


# -- (a) the Law-250 multiplier --------------------------------------------
def test_q_multiplier_is_the_exact_stage2_form():
 """q_multiplier(kappa) = 1 + kappa*(phi-1) — exact, unclamped."""
 assert q_multiplier(0.0) == 1.0
 assert q_multiplier(0.5) == pytest.approx(1.0 + 0.5 * (PHI - 1.0), rel=1e-15)
 assert q_multiplier(0.5) == pytest.approx(1.3090169943749475, rel=1e-15)
 for k in KAPPAS:
  assert q_multiplier(k) == pytest.approx(1.0 + k * (PHI - 1.0), rel=1e-15)


def test_q_multiplier_at_full_coupling_is_phi():
 """At kappa=1 the multiplier IS phi (exactly)."""
 assert q_multiplier(1.0) == PHI
 assert KAPPA_FULL == 1.0


def test_the_default_kappa_is_the_classical_limit():
 """The campaign's default is kappa=0 (the built carriers, exactly)."""
 assert DEFAULT_KAPPA == KAPPA_CLASSICAL == 0.0


# -- (b) the field clock register + the rate surfaces -----------------------
def test_F_q_is_the_multiplied_base_register():
 """F_q(kappa) = 528*q_multiplier(kappa); F_q(0)=528, F_q(1)=528*phi."""
 assert F_q(0.0) == F_BASE == 528.0
 assert F_q(0.5) == pytest.approx(528.0 * 1.3090169943749475, rel=1e-15)
 assert F_q(1.0) == F_BASE * PHI
 assert F_q(1.0) == pytest.approx(854.3219460599445, rel=1e-15)


def test_the_substrate_rate_surfaces_read_the_field_clock():
 """dbw = F_q; omega = F_q*1000; gpu = F_q*phi^n (the substrate's constitution)."""
 for k in KAPPAS:
  assert dbw_hz(k) == F_q(k)
  assert omega_hz(k) == F_q(k) * 1000.0
  assert gpu_hz(k, 85) == F_q(k) * PHI ** 85
 assert hz_effective("dbw", 1.0) == dbw_hz(1.0)
 assert hz_effective("omega", 1.0) == omega_hz(1.0)
 assert hz_effective("gpu", 1.0, 85) == gpu_hz(1.0, 85)


def test_hz_effective_refuses_an_unknown_kind():
 """An unknown rate-surface kind is REFUSED with a spoken reason (Law 171)."""
 with pytest.raises(ValueError, match="kind"):
  hz_effective("nope")


# -- (c) the κ -> rung inverse ---------------------------------------------
def test_kappa_for_rung_is_the_exact_inverse():
 """kappa_n = (phi^n - 1)/(phi - 1): q_multiplier(kappa_n) == phi^n."""
 for n in range(10):
  kappa_n = kappa_for_rung(n)
  assert q_multiplier(kappa_n) == pytest.approx(PHI ** n, rel=1e-12)
  assert F_q(kappa_n) == pytest.approx(F_BASE * PHI ** n, rel=1e-12)


def test_the_full_coupling_register_is_rung_one():
 """kappa_0 = 0 and kappa_1 = 1 (the Q-clock's full coupling IS rung 1)."""
 assert kappa_for_rung(0) == 0.0
 assert kappa_for_rung(1) == 1.0
 # n >= 2 leaves the physical coupling domain [0, 1] — declared, not clamped
 for n in range(2, 10):
  assert kappa_for_rung(n) > 1.0


# -- (d) the declaration ----------------------------------------------------
def test_F_q_is_the_rung0_reading_of_the_coupled_ladder():
 """The exact relationship: F_q(kappa) == ladder_rung_hz(0, kappa)."""
 for k in KAPPAS:
  assert F_q(k) == ladder_rung_hz(0, k)


def test_the_default_reproduces_the_built_ladder():
 """At the default kappa=0 the carriers are the built geometric ladder."""
 assert DEFAULT_KAPPA == 0.0
 assert F_q(DEFAULT_KAPPA) == F_BASE
 assert ladder_rung_hz(0, DEFAULT_KAPPA) == F_BASE


def test_the_declaration_states_the_relationship_and_default():
 """The honesty: the relationship + the default + the inverse's domain."""
 d = declaration()
 assert "F_q(kappa) = ladder_rung_hz(0,kappa)" in d
 assert "DEFAULT is kappa=0" in d
 assert "kappa_n = (phi^n-1)/(phi-1)" in d
 assert "C_CONSCIOUSNESS" in d
 assert Q_LAW.startswith("Law 250")
