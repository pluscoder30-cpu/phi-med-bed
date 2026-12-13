# phibed/tests/test_kappa_carriers.py
# -*- coding: utf-8 -*-
"""The κ wiring of the carrier surfaces — the default identity + the κ sweep.

The deferred D6 contract: every carrier surface takes a ``kappa`` parameter
whose DEFAULT (``kappa=0``) reproduces the built numbers BIT-FOR-BIT, and the
invariant ``528·φ⁹ = 40,134.946166 Hz`` is conserved at every kappa (the
reciprocal breathing of the Q-clock register, Law 250 + Laws 2394/2395).

 * helix.ladder_rung_hz / ladder_depth / dbw_digit_frequency
 * readouts._rung_lane
 * nanobots.registry.digit_carrier / carrier_lattice
 * seed.generate / seed.retrieve / build_seed_readout
"""
from __future__ import annotations

import pytest

from phibed import F_BASE, PHI
from phibed.qclock import DEFAULT_KAPPA, q_multiplier
from phibed.readouts import _rung_lane
from phibed.nanobots.registry import carrier_lattice, digit_carrier
from phibed.register.helix import (
 dbw_digit_frequency,
 ladder_depth,
 ladder_rung_hz,
)
from phibed.register.seed import (
 N_RUNGS,
 build_seed_readout,
 generate,
 make_seed,
 retrieve,
)

#: The κ sweep (the coupling 0 -> 1).
KAPPAS = (0.0, 0.25, 0.5, 0.75, 1.0)
#: The conserved invariant (the exact recomputation).
INVARIANT = F_BASE * PHI ** 9


def _seed() -> dict:
 return make_seed({"chapter": 3, "lane": "ch3", "frame": 7, "coherence": 0.75})


# -- the default identity (the built values do not drift) -------------------
def test_default_ladder_is_bit_for_bit_the_built_528_phi_n():
 """ladder_rung_hz(n) == 528*phi^n exactly (no κ coupling at the default)."""
 for n in range(0, 10):
  assert ladder_rung_hz(n) == F_BASE * PHI ** n
  assert ladder_rung_hz(n, DEFAULT_KAPPA) == F_BASE * PHI ** n
 assert ladder_rung_hz(9) == 40134.94616603813


def test_default_depth_is_bit_for_bit_the_built_phi_9_minus_n():
 """ladder_depth(n) == phi^(9-n) exactly."""
 for n in range(0, 10):
  assert ladder_depth(n) == PHI ** (9 - n)
  assert ladder_depth(n, DEFAULT_KAPPA) == PHI ** (9 - n)


def test_default_dbw_digit_frequency_is_bit_for_bit_the_built_map():
 """dbw_digit_frequency(d) == 528*phi^(d-1) exactly."""
 for d in range(1, 10):
  assert dbw_digit_frequency(d) == F_BASE * PHI ** (d - 1)


def test_default_rung_lane_is_the_built_reading():
 """_rung_lane(n) carries the built rung_hz + depth (and the κ fields)."""
 for n in range(10):
  lane = _rung_lane(n)
  assert lane["rung_hz"] == F_BASE * PHI ** n
  assert lane["depth"] == PHI ** (9 - n)
  assert lane["kappa"] == DEFAULT_KAPPA
  assert lane["q_multiplier"] == 1.0


def test_default_digit_carrier_is_the_built_carrier():
 """digit_carrier carries the built rung/depth/digit frequencies."""
 c = digit_carrier(0, 3, 5)
 assert c["rung_hz"] == F_BASE * PHI ** 3
 assert c["depth"] == PHI ** 6
 assert c["digit_frequency_hz"] == F_BASE * PHI ** 4
 assert c["invariant_hz"] == pytest.approx(INVARIANT, rel=1e-12)
 assert c["kappa"] == DEFAULT_KAPPA


def test_default_seed_ladder_is_the_built_ladder():
 """generate/retrieve carry the built rung_hz + depth at the default."""
 person = generate(_seed())
 for r in person["dbw"]:
  assert r["rung_hz"] == F_BASE * PHI ** r["rung"]
  assert r["depth"] == PHI ** (9 - r["rung"])
 assert person["kappa"] == DEFAULT_KAPPA
 frag = {"person_id": person["person_id"], "octave": 0,
   "rungs": {n: person["atomic_digits"][n] for n in range(N_RUNGS)}}
 retr = retrieve(frag)
 assert retr["kappa"] == DEFAULT_KAPPA
 for r in retr["dbw"]:
  assert r["rung_hz"] == F_BASE * PHI ** r["rung"]
  assert r["depth"] == PHI ** (9 - r["rung"])


# -- the κ sweep ------------------------------------------------------------
@pytest.mark.parametrize("kappa", KAPPAS)
def test_the_ladder_breathes_with_the_q_clock(kappa):
 """ladder_rung_hz = 528·φⁿ·q(kappa); ladder_depth = φ^(9−n)/q(kappa)."""
 q = q_multiplier(kappa)
 for n in range(0, 10):
  assert ladder_rung_hz(n, kappa) == pytest.approx(
   F_BASE * PHI ** n * q, rel=1e-15)
  assert ladder_depth(n, kappa) == pytest.approx(
   PHI ** (9 - n) / q, rel=1e-15)
 for d in range(1, 10):
  assert dbw_digit_frequency(d, kappa) == pytest.approx(
   F_BASE * PHI ** (d - 1) * q, rel=1e-15)


@pytest.mark.parametrize("kappa", KAPPAS)
def test_the_invariant_is_conserved_at_every_kappa(kappa):
 """freq·depth = 528·φ⁹ = 40,134.946166 Hz at every kappa (every surface)."""
 for n in range(0, 10):
  assert ladder_rung_hz(n, kappa) * ladder_depth(n, kappa) == pytest.approx(
   INVARIANT, rel=1e-12)
  lane = _rung_lane(n, kappa)
  assert lane["rung_hz"] * lane["depth"] == pytest.approx(
   INVARIANT, rel=1e-12)
  assert lane["kappa"] == kappa
  assert lane["q_multiplier"] == q_multiplier(kappa)
 lat = carrier_lattice(kappa=kappa)
 assert lat["kappa"] == kappa
 assert lat["q_multiplier"] == q_multiplier(kappa)
 assert lat["invariant_conserved"] is True
 assert lat["invariant_max_deviation_hz"] <= 1e-9 * INVARIANT


@pytest.mark.parametrize("kappa", KAPPAS)
def test_the_digit_carrier_invariant_at_every_kappa(kappa):
 """The registry's per-rung invariant holds at every kappa."""
 for n in (0, 3, 9, 54):
  c = digit_carrier(0, n, 5, kappa=kappa)
  assert c["ok"] is True
  assert c["rung_hz"] == pytest.approx(
   F_BASE * PHI ** n * q_multiplier(kappa), rel=1e-15)
  assert c["depth"] == pytest.approx(
   PHI ** (9 - n) / q_multiplier(kappa), rel=1e-15)
  assert c["digit_frequency_hz"] == pytest.approx(
   F_BASE * PHI ** 4 * q_multiplier(kappa), rel=1e-15)
  assert c["invariant_hz"] == pytest.approx(INVARIANT, rel=1e-12)


@pytest.mark.parametrize("kappa", KAPPAS)
def test_the_seed_ladder_invariant_at_every_kappa(kappa):
 """The generated person's DBW carries the coupled readings + the invariant."""
 person = generate(_seed(), kappa=kappa)
 assert person["kappa"] == kappa
 assert person["q_multiplier"] == q_multiplier(kappa)
 for r in person["dbw"]:
  assert r["rung_hz"] == pytest.approx(
   F_BASE * PHI ** r["rung"] * q_multiplier(kappa), rel=1e-15)
  assert r["depth"] == pytest.approx(
   PHI ** (9 - r["rung"]) / q_multiplier(kappa), rel=1e-15)
  assert r["rung_hz"] * r["depth"] == pytest.approx(INVARIANT, rel=1e-12)
 frag = {"person_id": person["person_id"], "octave": 0,
   "rungs": {n: person["atomic_digits"][n] for n in range(N_RUNGS)}}
 retr = retrieve(frag, kappa=kappa)
 assert retr["kappa"] == kappa
 for r in retr["dbw"]:
  assert r["rung_hz"] * r["depth"] == pytest.approx(INVARIANT, rel=1e-12)


def test_the_full_coupling_ladder_is_the_built_ladder_shifted_one_rung():
 """At kappa=1 the rung-n reading is the built rung-(n+1) reading (×phi)."""
 for n in range(0, 9):
  assert ladder_rung_hz(n, 1.0) == pytest.approx(
   F_BASE * PHI ** (n + 1), rel=1e-15)
  assert ladder_depth(n, 1.0) == pytest.approx(
   PHI ** (9 - (n + 1)), rel=1e-15)


def test_the_seed_readout_threads_kappa():
 """build_seed_readout carries the kappa + the q_multiplier."""
 out = build_seed_readout(kappa=1.0)
 assert out["kappa"] == 1.0
 assert out["q_multiplier"] == q_multiplier(1.0)
 assert out["person"]["kappa"] == 1.0
