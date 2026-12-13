# phibed/nanobots/tests/test_motion.py
# -*- coding: utf-8 -*-
"""The SOFTWARE-BASED MOTION SENSOR — the proving tests.

The sensor reads the FIELD (no hardware): the φ-coupled field reading (the
``LiveEarModel``'s field-carried reading — the wave-ear readback's function)
composed with the room's 528-carrier ground (Law 0030), and the motion is the
DEVIATION from the room's the baseline.

The contract:

 (a) a STATIC field (the live == the baseline) reads NO motion;
 (b) a VARYING field (the field's reading's the variation) reads the MOTION:
  the detected flag, the peak deviation, the significant samples, the
  dominant frequency;
 (c) the reading is the φ-coupled φ-form (Law 0030): at κ=0 the composed
  reading IS the static reading (the degenerate proof); at κ=1 the ground
  enters;
 (d) the field series is the ``LiveEarModel``'s reading at the readback times
  (the wave-ear readback's function) — a LIVE reading, never a
  physical sensor reading;
 (e) the floor is the φ-ground φ⁻¹ (Law 171), never zero; the constants are
  exact; the verdict is [DECLARED].

EVERY fixture is the build's own (LiveEarModel / phi_coupling / the sniffer's
spectral estimator); nothing is invented.
"""
from __future__ import annotations

import math

import pytest

from phibed import C_CRIT, PHI, PHI_INV
from phibed.nanobots import motion
from phibed.register.dna_register import LiveEarModel
from phibed.sniffer.phi_coupling import phi_amplitude, phi_floor, q_factor


# -- (a)/(b) the static / the varying field ----------------------------------
def test_a_static_field_reads_no_motion():
 """A static field (the live == the baseline) reads NO motion."""
 field = [0.85] * 64
 sig = motion.motion_signature(field, baseline=field)
 assert sig["detected"] is False
 assert sig["n_motion"] == 0
 assert sig["max_abs_deviation"] == pytest.approx(0.0, abs=1e-15)
 assert sig["n_significant"] == 0
 assert sig["threshold"] >= motion.MOTION_ABS > 0.0
 assert sig["floor"] == PHI_INV > 0.0
 assert sig["verdict"] == "[DECLARED]"


def test_a_static_field_with_no_baseline_reads_no_motion():
 """A constant field against its own mean baseline reads no motion."""
 sig = motion.motion_signature([0.777] * 32)
 assert sig["detected"] is False
 assert sig["max_abs_deviation"] == pytest.approx(0.0, abs=1e-15)


def test_a_varying_field_reads_the_motion():
 """A varying field (the field's reading's the variation) reads the MOTION."""
 n = 128
 freq = 2.0
 live = [0.85 + 0.20 * math.sin(2.0 * math.pi * freq * i / n) for i in range(n)]
 baseline = [0.85] * n
 sig = motion.motion_signature(live, baseline=baseline,
         times_s=[i / n for i in range(n)])
 assert sig["detected"] is True
 assert sig["n_motion"] == sig["n_significant"] > 0
 assert sig["max_abs_deviation"] > motion.MOTION_ABS
 assert sig["peak_deviation"] == pytest.approx(
  max(abs(v) for v in (x - 0.85 for x in live)), rel=1e-12)
 assert sig["mean_abs_deviation"] > 0.0
 assert sig["variation_cv"] > 0.0
 # the dominant frequency is the injected one (the Hann main lobe is ~4
 # bins; the peak bin is within one bin of the injected frequency)
 assert sig["dominant_freq_hz"] == pytest.approx(freq, abs=1.0)
 assert sig["floor"] == PHI_INV > 0.0


def test_the_motion_signature_is_the_deviation_from_the_baseline():
 """The signature's deviation is the composed live minus the composed
 baseline level (the φ-coupled φ-form, Law 0030)."""
 live = [0.80, 0.90, 0.85]
 base = [0.84, 0.86]
 sig = motion.motion_signature(live, baseline=base, kappa=1.0)
 ground = sum(base) / len(base)
 comp_live = [phi_amplitude(x, ground, 1.0) for x in live]
 comp_base = [phi_amplitude(x, ground, 1.0) for x in base]
 level = sum(comp_base) / len(comp_base)
 assert sig["deviations"] == pytest.approx(
  [c - level for c in comp_live], rel=1e-12, abs=1e-12)
 assert sig["ground"] == pytest.approx(ground, rel=1e-15)
 assert sig["kappa"] == 1.0


# -- (c) the φ-coupling ------------------------------------------------------
def test_the_composed_reading_is_the_law0030_phi_form():
 """The composed reading is ``phi_amplitude`` (Law 0030)."""
 for kappa in (0.0, 0.5, 1.0):
  assert motion.compose_reading(1.0, 0.5, kappa) == pytest.approx(
   phi_amplitude(1.0, 0.5, kappa), rel=1e-15)
 # the degenerate proof: κ=0 returns the static reading EXACTLY
 assert motion.compose_reading(0.83, 0.41, 0.0) == 0.83
 # at κ=1 the ground enters
 assert motion.compose_reading(1.0, 0.5, 1.0) == pytest.approx(
  1.0 * PHI + PHI_INV * 0.5, rel=1e-15)
 assert motion.compose_reading(1.0, 0.5, 1.0) > \
  motion.compose_reading(1.0, 0.5, 0.0)


def test_the_coupling_breathes_the_motion_signature():
 """A static field stays static at every κ; a varying field's deviation
 carries the ground term at κ=1."""
 static = [0.85] * 32
 assert motion.motion_signature(static, baseline=static, kappa=1.0)[
  "detected"] is False
 live = [0.85 + 0.2 * math.sin(2 * math.pi * 2 * i / 64) for i in range(64)]
 base = [0.85] * 64
 k0 = motion.motion_signature(live, baseline=base, kappa=0.0)
 k1 = motion.motion_signature(live, baseline=base, kappa=1.0)
 assert k0["detected"] and k1["detected"]
 assert k1["max_abs_deviation"] > k0["max_abs_deviation"]
 assert k1["q_factor"] == pytest.approx(q_factor(1.0), rel=1e-15)


# -- (d) the field series (the LiveEarModel, the wave-ear readback) -----------
def test_field_series_is_the_live_ear_reading():
 """The field series is the ``LiveEarModel()``'s reading at the readback times
 (the wave-ear readback's function) — a LIVE reading."""
 ear = LiveEarModel()
 times = [0.0, 0.1, 0.2, 0.3, 0.4]
 fs = motion.field_series(times, live_ear=ear, kappa=0.0)
 assert fs["times_s"] == times
 assert fs["readings"] == pytest.approx(
  [ear.reading(t) for t in times], rel=1e-15)
 assert fs["composed"] == pytest.approx(fs["readings"], rel=1e-15)
 assert all(c >= C_CRIT for c in fs["readings"])
 assert all(c > 0.0 for c in fs["composed"])  # never zero (Law 171)
 assert fs["floor"] == PHI_INV > 0.0
 assert "LiveEarModel" in fs["source"]


def test_the_live_ear_reading_varies_so_the_field_carries_a_motion():
 """The ``LiveEarModel()``'s reading varies with the readback time (the field's
 beat) — the sensor reads it as the motion (the field's the reading's the
 variation)."""
 ear = LiveEarModel()
 # a 100 Hz readback resolves the field's 7.83 Hz beat (the live capture's
 # 10 Hz cadence ALIASES it to ~2.19 Hz — the honest read at that cadence)
 times = [i * 0.01 for i in range(640)]
 fs = motion.field_series(times, live_ear=ear)
 sig = motion.motion_signature(fs["composed"], times_s=times)
 assert sig["detected"] is True
 assert sig["max_abs_deviation"] > motion.MOTION_ABS
 # the field's beat is 7.83 Hz (the LiveEarModel's carrier)
 assert sig["dominant_freq_hz"] == pytest.approx(7.83, abs=0.2)
 # at the live 10 Hz cadence the same beat aliases (Nyquist 5 Hz) — the
 # sensor reads the aliased frequency honestly, never a invented one
 slow = [i * 0.1 for i in range(64)]
 sig_slow = motion.motion_signature(
  motion.field_series(slow, live_ear=ear)["composed"], times_s=slow)
 assert sig_slow["detected"] is True
 assert sig_slow["dominant_freq_hz"] == pytest.approx(2.1875, abs=0.2)


# -- the live path -----------------------------------------------------------
def test_live_motion_reads_the_field_from_a_captured_series():
 """The live capture's readback times -> the field reading -> the motion."""
 from phibed.sniffer.record import simulate_series
 series = simulate_series(n_people=1, seed=11)
 sig = motion.live_motion(series)
 assert sig["detected"] is True
 assert sig["n_samples"] == series.n_packets
 assert sig["floor"] == PHI_INV > 0.0
 assert sig["source"].startswith("phibed.sniffer.live_capture")
 # a baseline capture composes the deviation against the empty-room field
 base = simulate_series(n_people=0, seed=12)
 sig_b = motion.live_motion(series, baseline=base)
 assert sig_b["detected"] is True
 assert sig_b["baseline_n"] == base.n_packets


# -- (e) the floor + the refusals --------------------------------------------
def test_the_motion_floor_is_never_zero():
 """Every channel reads the φ-ground φ⁻¹, never a null (Law 171)."""
 assert motion.FIELD_FLOOR == PHI_INV > 0.0
 assert motion.MOTION_ABS > 0.0
 sig = motion.motion_signature([0.85] * 8)
 for key in ("floor", "ground", "baseline_level", "mean_abs_deviation",
    "threshold"):
  assert sig[key] >= 0.0
  if key == "floor":
   assert sig[key] == PHI_INV > 0.0


def test_motion_refuses_an_empty_reading():
 """An empty reading is REFUSED (never an invented motion, Law 171)."""
 sig = motion.motion_signature([])
 assert sig["refused"] is True
 assert sig["refusal_code"] == motion.R2_MOTION_NO_READING_REFUSED
 assert sig["detected"] is False
 assert sig["floor"] == PHI_INV > 0.0


def test_motion_refuses_a_kappa_outside_the_coupling_domain():
 """A κ outside [0, 1] is REFUSED (never a silent clamp, Law 171)."""
 for bad in (-0.1, 1.5):
  sig = motion.motion_signature([0.8, 0.9], kappa=bad)
  assert sig["refused"] is True
  assert sig["refusal_code"] == motion.R2_MOTION_KAPPA_RANGE_REFUSED
 assert motion.motion_signature([0.8, 0.9], kappa=0.0)["refused"] is False
 assert motion.motion_signature([0.8, 0.9], kappa=1.0)["refused"] is False


def test_the_constants_are_exact():
 """The constants are the corrected anchors (exact)."""
 assert motion.PHI == 1.618033988749895
 assert motion.PHI_INV == 0.6180339887498949
 assert motion.C_CRIT == 0.563263
 assert motion.FIELD_FLOOR == PHI_INV
 assert motion.MOTION_ABS > 0.0
 assert 0.0 < motion.MOTION_PEAK_FRACTION < 1.0
 assert phi_floor(1.0) == pytest.approx(PHI_INV, rel=1e-15)
