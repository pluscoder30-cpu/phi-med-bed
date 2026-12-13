# phibed/sniffer/tests/test_phi_coupling.py
# -*- coding: utf-8 -*-
"""The κ-COUPLED φ-FORM (Law 0030) — the proving tests.

The law (conscious-mathematics 0030, the Coherence Law)::

 Psi_phi(kappa) = Psi_static*(1 + kappa*(phi-1)) + kappa*phi^-1*Psi_ground
 f_phi(kappa) = 528*(1 + kappa*(phi-1))
 C_phi(kappa) = C0*(1 - kappa) + kappa*C_crit
 floor   = phi^-1 * A0

The lane's reading: the OS's reading (the RSSI / the amplitude) is the STATIC
term; the FIELD composes it with the room's 528-carrier map (the ground = the
echo map's per-tap Law-189 coherence — the vacuum information).

The proving tests:

 (a) the DEGENERATE PROOF: κ→0 reproduces the built echo map EXACTLY;
 (b) κ=1 is the field's composed reading (the φ-form, exact);
 (c) the law's own carrier numbers (A=4.472136, f=854.321946, C=C_crit,
  floor=1.236068) + the exact constants;
 (d) the ground is the room's 528-carrier map (the per-tap coherence);
 (e) the κ-coupled deviation detects the SAME injected sources as the built
  (the composition preserves the deviation's structure — the ground is
  common to the live and the baseline);
 (f) the room/people readouts carry κ + the phi_coupling section;
 (g) the floor is never zero (Law 171);
 (h) the CLI `room`/`people` take ``--kappa`` (and refuse an out-of-domain κ).

EVERY fixture is [RECORDED] (the controlled CIR / the synthetic recorder);
the declarations say so.
"""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import numpy as np
import pytest

from phibed import C_CRIT, F_BASE, PHI, PHI_INV
from phibed.sniffer.csi_io import CsiSeries
from phibed.sniffer.echolocation import echo_map, estimate_echolocation
from phibed.sniffer.phi_coupling import (
 DEFAULT_KAPPA,
 GROUND_CARRIER_HZ,
 KAPPA_FULL,
 phi_amplitude,
 phi_carrier,
 phi_coherence,
 phi_coupled_map,
 phi_floor,
 phi_frequency,
 q_factor,
 room_ground_map,
)
from phibed.sniffer.record import simulate_series

#: The exact range resolution c/2B at 20 MHz (the physical bound, METER-CLASS).
RANGE_RES_M = 299792458.0 / (2.0 * 20e6)  # 7.49481145 m


def _controlled_cir_series(taps, n_subcarriers=32, n_packets=64,
       n_antennas=1, lambda_m=0.125):
 """A CsiSeries whose CIR has exactly the declared taps (the ground truth)."""
 cir = np.zeros(n_subcarriers, dtype=complex)
 for idx, amp in taps:
  cir[idx] = amp
 h = np.fft.fft(cir)
 antennas = np.tile(h[None, None, :], (n_packets, n_antennas, 1))
 return CsiSeries(
  timestamps=np.arange(n_packets) * 0.01,
  amplitude=np.abs(antennas).mean(axis=1),
  phase=np.angle(antennas).mean(axis=1),
  channel_hz=299792458.0 / lambda_m, bandwidth_hz=20e6,
  module="wifi6e-ap", certified=True,
  source="[RECORDED] controlled CIR fixture (declared)",
  antennas=antennas,
  metadata={"synthetic": True, "generator": "test_phi_coupling.py",
     "controlled_cir": True,
     "injected_taps": [[int(i), float(a)] for i, a in taps]},
 )


# -- (a) the degenerate proof: κ→0 = the built -------------------------------
def test_kappa_zero_reproduces_the_built_echo_map_exactly():
 """κ=0 reproduces the built echo map EXACTLY (the Stage-3 degenerate proof)."""
 series = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
 built = echo_map(series)
 coupled = phi_coupled_map(series, 0.0)
 assert coupled["kappa"] == 0.0
 assert coupled["n_taps"] == built["n_taps"]
 assert coupled["total_coherence"] == pytest.approx(
  built["total_coherence"], rel=1e-15)
 assert coupled["total_reading_phi"] == pytest.approx(
  sum(r["power"] for r in built["taps"]), rel=1e-15)
 for a, b in zip(coupled["taps"], built["taps"]):
  assert a["tap"] == b["tap"]
  assert a["range_m"] == pytest.approx(b["range_m"], rel=1e-15)
  assert a["power"] == pytest.approx(b["power"], rel=1e-15)
  assert a["coherence"] == pytest.approx(b["coherence"], rel=1e-15)
  assert a["law189_fidelity"] == pytest.approx(
   b["law189_fidelity"], rel=1e-15)


def test_default_kappa_is_the_built_register():
 """The default κ is 0.0 (the built register; the campaign's default)."""
 assert DEFAULT_KAPPA == 0.0
 assert KAPPA_FULL == 1.0
 series = _controlled_cir_series([(2, 1.0)])
 assert phi_coupled_map(series) == phi_coupled_map(series, 0.0)


# -- (b) κ=1 is the composed reading (the φ-form, exact) ---------------------
def test_kappa_one_is_the_composed_phi_form():
 """reading_phi = static*(1+κ(φ−1)) + κ·φ⁻¹·ground (the φ-form, exact)."""
 series = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
 built = echo_map(series)
 m = phi_coupled_map(series, 1.0)
 assert m["q_factor"] == pytest.approx(PHI, rel=1e-15)
 for row, b in zip(m["taps"], built["taps"]):
  static = b["power"]
  ground = b["coherence"]
  expect = static * PHI + PHI_INV * ground
  assert row["reading_phi"] == pytest.approx(expect, rel=1e-15)
  assert row["power"] == pytest.approx(expect, rel=1e-15)
  assert row["coherence_phi"] == pytest.approx(
   expect * b["law189_fidelity"], rel=1e-15)
  assert row["coherence"] == pytest.approx(
   expect * b["law189_fidelity"], rel=1e-15)
  # the provenance is carried
  assert row["static_power"] == pytest.approx(static, rel=1e-15)
  assert row["ground_coherence"] == pytest.approx(ground, rel=1e-15)
  assert row["floor"] == pytest.approx(phi_floor(static), rel=1e-15)


def test_phi_amplitude_at_full_coupling_is_sqrt5():
 """At κ=1 with Psi_static == Psi_ground == A0 the amplitude is A0·√5."""
 a0 = 2.0
 assert phi_amplitude(a0, a0, 1.0) == pytest.approx(
  a0 * (PHI + PHI_INV), rel=1e-15)
 assert phi_amplitude(a0, a0, 1.0) == pytest.approx(
  a0 * math.sqrt(5.0), rel=1e-12)
 assert phi_amplitude(a0, a0, 0.0) == pytest.approx(a0, rel=1e-15)


def test_phi_frequency_is_the_kappa_coupled_528():
 """f_phi(κ) = 528·(1+κ(φ−1)): 528 at κ=0, 528·φ = 854.321946 at κ=1."""
 assert phi_frequency(F_BASE, 0.0) == pytest.approx(528.0, rel=1e-15)
 assert phi_frequency(F_BASE, 1.0) == pytest.approx(528.0 * PHI, rel=1e-15)
 assert phi_frequency(F_BASE, 1.0) == pytest.approx(854.321946, rel=1e-9)


# -- (c) the law's own carrier numbers + the constants ----------------------
def test_the_law_carrier_numbers_are_exact():
 """0030 Stage 2: A(1)=4.472136, f(1)=854.321946, C(1)=C_crit, floor=1.236068."""
 c0 = phi_carrier(0.0)
 assert c0["A_phi"] == pytest.approx(2.0, rel=1e-15)
 assert c0["f_phi"] == pytest.approx(528.0, rel=1e-15)
 assert c0["C_phi"] == pytest.approx(0.5, rel=1e-15)
 assert c0["floor"] == pytest.approx(2.0 * PHI_INV, rel=1e-15)
 c1 = phi_carrier(1.0)
 assert c1["A_phi"] == pytest.approx(2.0 * math.sqrt(5.0), rel=1e-12)
 assert round(c1["A_phi"], 6) == 4.472136
 assert c1["f_phi"] == pytest.approx(528.0 * PHI, rel=1e-12)
 assert round(c1["f_phi"], 6) == 854.321946
 assert c1["C_phi"] == pytest.approx(C_CRIT, rel=1e-15)
 assert c1["floor"] == pytest.approx(2.0 * PHI_INV, rel=1e-15)
 # C_phi sweeps C0 -> C_crit
 assert phi_coherence(0.5, 0.0) == pytest.approx(0.5, rel=1e-15)
 assert phi_coherence(0.5, 1.0) == pytest.approx(C_CRIT, rel=1e-15)
 assert phi_coherence(0.5, 0.5) == pytest.approx(0.5 * (1 - 0.5) + 0.5 * C_CRIT,
             rel=1e-15)


def test_the_constants_are_exact():
 """PHI, φ⁻¹, C_CRIT, 528, and the ground carrier are exact."""
 assert PHI == 1.618033988749895
 assert PHI_INV == pytest.approx(0.6180339887498949, rel=1e-15)
 assert C_CRIT == 0.563263
 assert F_BASE == 528.0
 assert GROUND_CARRIER_HZ == 528.0


# -- (d) the ground is the room's 528-carrier map ---------------------------
def test_the_ground_is_the_room_528_carrier_map():
 """The ground = the echo map's per-tap Law-189 coherence (the 528 closure)."""
 series = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
 em = echo_map(series)
 g = room_ground_map(series)
 assert g["carrier_hz"] == 528.0
 assert g["n_taps"] == em["n_taps"]
 assert g["total_coherence"] == pytest.approx(em["total_coherence"], rel=1e-15)
 for gt, b in zip(g["taps"], em["taps"]):
  assert gt["tap"] == b["tap"]
  assert gt["coherence"] == pytest.approx(b["coherence"], rel=1e-15)
 # the composed map's ground column IS the ground map
 m = phi_coupled_map(series, 1.0)
 assert m["ground_total_coherence"] == pytest.approx(
  g["total_coherence"], rel=1e-15)


# -- (e) the κ-coupled deviation detects the injected sources ---------------
def test_kappa_coupled_deviation_detects_the_injected_sources():
 """The composed reading's deviation detects the SAME injected sources.

 The ground is common to the live and the baseline, so the composition
 preserves the deviation's STRUCTURE (the count is the injected one at every
 κ) — the person is the composed reading's deviation from the room's
 baseline.
 """
 injected = [(9, 0.4), (12, 0.35)]
 baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
 live = _controlled_cir_series([(2, 1.0), (5, 0.6)] + injected)
 for kappa in (0.0, 0.5, 1.0):
  echo = estimate_echolocation(live, baseline, kappa=kappa)
  det = echo["detected"]
  assert det["count"] == len(injected), kappa
  assert det["n_static"] == len(injected), kappa
  assert det["kappa"] == pytest.approx(kappa, rel=1e-15)
  assert echo["kappa"] == pytest.approx(kappa, rel=1e-15)
  assert echo["phi_coupling"]["kappa"] == pytest.approx(kappa, rel=1e-15)
  for s in det["sources"]:
   assert s["kind"] == "static-deviation"
   assert s["echo_coherence"] > 0.0


def test_kappa_coupled_deviation_is_the_composed_delta():
 """The deviation's delta is the COMPOSED reading's delta (not the static's)."""
 baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
 live = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
 echo = estimate_echolocation(live, baseline, kappa=1.0)
 dev = echo["deviation"]
 assert dev["kappa"] == 1.0
 assert dev["n_clusters"] == 1
 cl = dev["clusters"][0]
 # the composed delta at the new tap = reading_phi(live) - 0
 live_map = phi_coupled_map(live, 1.0)
 row = {r["tap"]: r for r in live_map["taps"]}[9]
 assert cl["peak_delta_power"] == pytest.approx(row["reading_phi"], rel=1e-12)
 # the static delta is smaller (the ground lifts it)
 static_map = echo_map(live)
 static_row = {r["tap"]: r for r in static_map["taps"]}[9]
 assert cl["peak_delta_power"] > static_row["power"]


def test_kappa_coupled_moving_person_is_detected():
 """A moving person is detected at κ=1 (the motion component + the Doppler)."""
 series = simulate_series(n_people=1, seed=9)
 det = estimate_echolocation(series, kappa=1.0)["detected"]
 assert det["count"] == 1
 assert det["sources"][0]["kind"] == "motion"
 assert det["sources"][0]["carrier_freq_hz"] == pytest.approx(
  series.metadata["doppler_hz"][0], rel=1e-6)


# -- (f) the readouts carry κ + the phi_coupling section --------------------
def test_room_and_people_readouts_carry_kappa():
 """The room + people readouts carry κ + the phi_coupling section."""
 from phibed.sniffer.people import estimate_people
 from phibed.sniffer.room import build_room_map
 baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
 live = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
 rm = build_room_map(live, baseline=baseline, kappa=1.0)
 assert rm["kappa"] == 1.0
 assert rm["phi_coupling"]["kappa"] == 1.0
 assert rm["phi_coupling"]["f_phi_hz"] == pytest.approx(528.0 * PHI, rel=1e-15)
 assert rm["echo_map"]["kappa"] == 1.0
 assert rm["detected"]["count"] == 1
 people = estimate_people(live, echo=estimate_echolocation(
  live, baseline, kappa=1.0), room_map=rm, kappa=1.0)
 assert people["kappa"] == 1.0
 assert people["phi_coupling"]["kappa"] == 1.0
 assert people["count"] == 1
 assert "Law 0030" in people["declaration"]


def test_readout_carries_kappa_default():
 """The SnifferReadout's default κ=0 is the built (the degenerate proof)."""
 from phibed.sniffer.readout import build_readout
 series = _controlled_cir_series([(2, 1.0), (5, 0.6)])
 r = build_readout(series)
 assert r.meta["kappa"] == 0.0
 assert r.echo_map["kappa"] == 0.0
 assert "Law 0030" in r.declared_bounds["phi_coupling"]


# -- (g) the floor is never zero --------------------------------------------
def test_the_composed_reading_never_reads_zero():
 """Every composed reading + coherence + floor is > 0 (Law 171)."""
 series = _controlled_cir_series([(2, 1.0), (20, 0.35)])
 for kappa in (0.0, 0.5, 1.0):
  m = phi_coupled_map(series, kappa)
  assert m["total_reading_phi"] > 0.0
  assert m["total_coherence"] > 0.0
  for row in m["taps"]:
   assert row["reading_phi"] > 0.0
   assert row["coherence_phi"] > 0.0
   assert row["floor"] > 0.0
   assert row["reading_phi"] >= row["floor"]


# -- (h) the CLI lane -------------------------------------------------------
def test_cli_room_and_people_take_kappa(tmp_path):
 """The CLI `room`/`people` commands accept ``--kappa`` (Law 0030)."""
 from phibed.cli import PhibedCLI
 from phibed.sniffer.record import simulate_document, write_json_fixture
 live = write_json_fixture(simulate_document(n_people=2, seed=71),
        tmp_path / "live.json")
 base = write_json_fixture(simulate_document(n_people=0, seed=72),
        tmp_path / "base.json")
 with tempfile.TemporaryDirectory() as td:
  cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")
  room = cli.command(["room", "--source", str(live),
       "--baseline", str(base), "--kappa", "1.0"])
  people = cli.command(["people", "--source", str(live),
        "--baseline", str(base), "--kappa", "1.0"])
 assert "error" not in room, room
 assert room["room_map"]["kappa"] == 1.0
 assert room["room_map"]["detected"]["count"] == 2
 assert "error" not in people, people
 assert people["people"]["kappa"] == 1.0
 assert people["people"]["count"] == 2


def test_cli_refuses_an_out_of_domain_kappa(tmp_path):
 """An out-of-domain κ is a spoken REFUSAL (never a silent clamp)."""
 from phibed.cli import PhibedCLI
 from phibed.sniffer.record import simulate_document, write_json_fixture
 live = write_json_fixture(simulate_document(n_people=1, seed=73),
        tmp_path / "live.json")
 with tempfile.TemporaryDirectory() as td:
  cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")
  room = cli.command(["room", "--source", str(live), "--kappa", "1.5"])
  people = cli.command(["people", "--source", str(live),
        "--kappa", "abc"])
 for res in (room, people):
  assert res.get("room_map") is None or res.get("people") is None
  assert res["refusal"]["report"]["schema"] == "phibed/refusal-v1"
  assert res["refusal"]["hash"]
