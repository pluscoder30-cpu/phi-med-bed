# phibed/sniffer/tests/test_room.py
# -*- coding: utf-8 -*-
"""The room map — the coherence ledger + the delay-spread boundaries + the refusals."""
from __future__ import annotations

import json
import tempfile
from contextlib import contextmanager
from pathlib import Path

import pytest

from phibed.sniffer.csi_io import CsiSeries
from phibed.sniffer.law189 import (DECAY_LENGTH_FACTOR, FIDELITY_FLOOR,
         PER_LAMBDA_RETAINED)
from phibed.sniffer.room import (build_room_map, coherence_fidelity,
         estimate_boundaries,
         estimate_coherence_transport)

#: The exact range resolution c/2B at 20 MHz (the physical bound, METER-CLASS).
RANGE_RES_M = 299792458.0 / (2.0 * 20e6)  # 7.49481145 m
#: The per-λ retained fraction e^(−1/φ) (the corpus's GEOMIC_PROOFS §3.4 note).
PER_LAMBDA = 0.5390030827


def _series(n_packets=64, n_subcarriers=32, n_antennas=2, lambda_m=0.125):
 """A synthetic CSI series (the test fixture — declared, not a real capture)."""
 import numpy as np
 rng = np.random.default_rng(1900)
 t = np.arange(n_packets) * 0.01
 antennas = rng.random((n_packets, n_antennas, n_subcarriers)) + 1.0
 phase = rng.random((n_packets, n_antennas, n_subcarriers)) * 2 * np.pi
 complex_antennas = antennas * np.exp(1j * phase)
 amplitude = np.abs(complex_antennas).mean(axis=1)  # (n_packets, n_sub)
 phase_mean = np.angle(complex_antennas).mean(axis=1)
 rssi = -50.0 - rng.random(n_packets) * 10.0
 return CsiSeries(
  timestamps=t, amplitude=amplitude, phase=phase_mean,
  channel_hz=299792458.0 / lambda_m, bandwidth_hz=20e6,
  module="wifi6e-ap", certified=True,
  source="synthetic fixture (declared)",
  rssi_dbm=rssi, antennas=complex_antennas,
  metadata={"synthetic": True, "generator": "test_room.py"},
 )


def _controlled_cir_series(taps, n_subcarriers=32, n_packets=16,
       n_antennas=2, lambda_m=0.125):
 """A CsiSeries whose CIR has exactly the declared taps (the ground truth).

 The mean CFR ``H`` is the FFT of the declared CIR, so ``|ifft(H)|^2`` is
 exactly the declared tap powers — the proving test's controlled input.
 """
 import numpy as np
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
  source="controlled CIR fixture (declared)",
  antennas=antennas,
  metadata={"synthetic": True, "generator": "test_room.py",
     "controlled_cir": True},
 )


# -- the Law-189 decay + the per-λ fraction ---------------------------------
def test_coherence_fidelity_matches_law189():
 """The fidelity is e^(−d/(φ·λ)) — the Law-189 transport decay."""
 from phibed import PHI
 import math
 lam = 0.125
 d = 1.0
 expected = math.exp(-d / (PHI * lam))
 assert coherence_fidelity(d, lam) == pytest.approx(expected, rel=1e-12)
 assert DECAY_LENGTH_FACTOR == PHI


def test_per_lambda_retained_fraction_is_the_corpus_value():
 """The per-λ retained fraction is e^(−1/φ) = 0.5390030827 (GEOMIC_PROOFS §3.4)."""
 from phibed import PHI
 import math
 assert PER_LAMBDA_RETAINED == pytest.approx(math.exp(-1.0 / PHI), rel=1e-15)
 assert round(PER_LAMBDA_RETAINED, 10) == PER_LAMBDA
 # the decay length φ·λ is NOT a coherence length: per-λ is e^(−1/φ), not
 # e^(−1) (the coherence-length conflation the fix corrects).
 assert PER_LAMBDA_RETAINED != pytest.approx(math.exp(-1.0), rel=1e-3)


# -- the coherence ledger ---------------------------------------------------
def test_transport_ledger_carries_per_reflector_coherence():
 """The ledger carries one row per CIR tap: the range + the fidelity + the coherence."""
 series = _series()
 ledger = estimate_coherence_transport(series)
 assert ledger["law"].startswith("Law 189")
 assert ledger["n_reflectors"] >= 1
 assert ledger["decay_length_m"] == pytest.approx(
  DECAY_LENGTH_FACTOR * series.lambda_m, rel=1e-12)
 assert round(ledger["per_lambda_retained"], 10) == PER_LAMBDA
 for row in ledger["reflectors"]:
  assert set(row) >= {"tap", "range_m", "power", "law189_fidelity", "coherence"}
  assert row["coherence"] == pytest.approx(
   row["power"] * row["law189_fidelity"], rel=1e-9)
  assert row["law189_fidelity"] > 0.0  # never zero (Law 171)


def test_boundaries_are_the_delay_spread_not_the_walls():
 """The boundaries are the CIR delay spread (first/last tap), NOT the room extent."""
 series = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4), (20, 0.35)])
 b = estimate_boundaries(series)
 assert b["bounded"] is True
 assert b["first_tap_m"] == pytest.approx(2 * RANGE_RES_M, rel=1e-12)
 assert b["last_tap_m"] == pytest.approx(20 * RANGE_RES_M, rel=1e-12)
 assert b["delay_spread_m"] == pytest.approx(18 * RANGE_RES_M, rel=1e-12)
 # the walls claim is dropped: the method declares the delay spread + the
 # FDTD-lane deferral, and the old wall fields are gone.
 assert "near_wall_m" not in b and "far_wall_m" not in b
 assert "room_extent_m" not in b
 assert "delay spread" in b["method"]
 assert "FDTD" in b["method"] and "phase 4" in b["method"]


def test_ledger_identity_and_floor_are_carried():
 """The ledger identity holds and a long-range tap carries the never-zero floor."""
 series = _controlled_cir_series([(2, 1.0), (20, 0.35)])
 ledger = estimate_coherence_transport(series)
 rows = {r["tap"]: r for r in ledger["reflectors"]}
 assert set(rows) == {2, 20}
 for row in ledger["reflectors"]:
  assert row["coherence"] == pytest.approx(
   row["power"] * row["law189_fidelity"], rel=1e-9)
 # the tap at 20 × 7.4948 m = 149.896 m > 139.712 m: the floor binds.
 assert rows[20]["range_m"] > 139.712
 assert rows[20]["law189_fidelity"] == FIDELITY_FLOOR
 assert rows[20]["coherence"] == pytest.approx(
  rows[20]["power"] * FIDELITY_FLOOR, rel=1e-9)
 assert rows[20]["coherence"] > 0.0 # never a null (Law 171)
 # the short tap is above the floor (the exponential, not the reading).
 assert rows[2]["law189_fidelity"] > FIDELITY_FLOOR


# -- the readout carries the map --------------------------------------------
def test_readout_carries_the_room_map():
 """The SnifferReadout carries the room map (the boundaries + the ledger)."""
 from phibed.sniffer.readout import build_readout
 series = _series()
 readout = build_readout(series)
 assert hasattr(readout, "room_map")
 assert readout.room_map["boundaries"]["bounded"] is True
 assert readout.room_map["coherence_transport"]["n_reflectors"] >= 1
 assert readout.room_map["coherence_transport"]["decay_length_m"] > 0.0
 assert "METER-CLASS" in readout.declared_bounds["range_resolution"]
 assert "decimeter-class is the AoA only" in readout.declared_bounds["range_resolution"]


def test_sniffer_package_exports_the_room_map():
 """The sniffer package exports the room map + the shared helpers."""
 from phibed import sniffer
 assert "build_room_map" in sniffer.__all__
 assert sniffer.build_room_map is build_room_map
 assert "transport_decay" in sniffer.__all__
 assert "reflector_count" in sniffer.__all__


# -- the CLI lane -----------------------------------------------------------
def _write_v1_fixture(path, n_packets=64, n_subcarriers=32,
      module="wifi6e-ap", certified=True):
 """Write a phibed-csi-v1 JSON fixture (the documented format)."""
 import numpy as np
 rng = np.random.default_rng(1900)
 packets = []
 for i in range(n_packets):
  csi = [[float(rng.random()), float(rng.random())]
    for _ in range(n_subcarriers)]
  packets.append({"timestamp": i * 0.01, "rssi_dbm": -50.0, "csi": csi})
 doc = {"format": "phibed-csi-v1", "module": module,
   "certified": certified, "channel_hz": 299792458.0 / 0.125,
   "bandwidth_hz": 20e6, "packets": packets}
 path.write_text(json.dumps(doc), encoding="utf-8")
 return path


@contextmanager
def _room_cli():
 from phibed.cli import PhibedCLI
 with tempfile.TemporaryDirectory() as td:
  yield PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")


def test_cli_room_command_dispatches_and_seals(tmp_path):
 """The `room` command dispatches and seals a WAV-bound receipt."""
 from phibed.cli import COMMANDS
 assert "room" in COMMANDS
 fixture = _write_v1_fixture(tmp_path / "room_fixture.json")
 with _room_cli() as cli:
  result = cli.command(["room", "--source", str(fixture)])
 assert "error" not in result, result
 assert result["receipt"]["input_sha256"]
 assert result["room_map"]["boundaries"]["bounded"] is True
 assert "delay spread" in result["room_map"]["declaration"]


def test_cli_room_no_source_seals_a_refusal(tmp_path, monkeypatch):
 """No CSI source -> a sealed refusal receipt (absent is spoken, Law 171)."""
 monkeypatch.delenv("PHIBED_CSI_FILE", raising=False)
 with _room_cli() as cli:
  result = cli.command(["room"])
 assert result["room_map"] is None
 assert result["refusal"]["report"]["schema"] == "phibed/refusal-v1"
 assert (result["refusal"]["report"]["refusal"]["code"]
   == "R2_ROOM_NO_SOURCE_REFUSED")
 assert result["refusal"]["hash"]
 assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_room_malformed_feed_seals_a_refusal(tmp_path):
 """A malformed CSI feed -> a spoken DROPPED + a sealed refusal receipt."""
 bad = tmp_path / "bad.json"
 bad.write_text("{not json", encoding="utf-8")
 with _room_cli() as cli:
  result = cli.command(["room", "--source", str(bad)])
 assert result["room_map"] is None
 assert (result["refusal"]["report"]["refusal"]["code"]
   == "R2_ROOM_MALFORMED_FEED_REFUSED")
 assert "malformed" in result["refusal"]["report"]["refusal"]["reason"]
 assert result["refusal"]["hash"]


def test_cli_room_uncertified_feed_seals_a_refusal(tmp_path):
 """An uncertified feed -> a spoken DROPPED + a sealed refusal receipt."""
 fixture = _write_v1_fixture(tmp_path / "rogue.json",
        module="rogue-foreign", certified=False)
 with _room_cli() as cli:
  result = cli.command(["room", "--source", str(fixture)])
 assert result["room_map"] is None
 assert (result["refusal"]["report"]["refusal"]["code"]
   == "R2_ROOM_UNCERTIFIED_FEED_REFUSED")
 assert "factory-certified" in result["refusal"]["report"]["refusal"]["reason"]
 assert result["refusal"]["hash"]


def test_room_map_prove(tmp_path, monkeypatch):
 """The full room-map prove: the controlled CIR's delay spread + the ledger
 identity + the floor + the refusal receipts."""
 # the controlled CIR: known taps at 2, 5, 9, 20 (the ground truth)
 series = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4), (20, 0.35)])
 rm = build_room_map(series)
 b = rm["boundaries"]
 assert b["bounded"] is True
 assert b["first_tap_m"] == pytest.approx(2 * RANGE_RES_M, rel=1e-12)
 assert b["last_tap_m"] == pytest.approx(20 * RANGE_RES_M, rel=1e-12)
 assert b["delay_spread_m"] == pytest.approx(18 * RANGE_RES_M, rel=1e-12)
 assert "delay spread" in b["method"]
 ledger = rm["coherence_transport"]
 assert ledger["n_reflectors"] == 4
 assert ledger["decay_length_m"] == pytest.approx(
  DECAY_LENGTH_FACTOR * series.lambda_m, rel=1e-12)
 assert round(ledger["per_lambda_retained"], 10) == PER_LAMBDA
 rows = {r["tap"]: r for r in ledger["reflectors"]}
 for row in ledger["reflectors"]:
  assert row["coherence"] == pytest.approx(
   row["power"] * row["law189_fidelity"], rel=1e-9)
 assert rows[20]["law189_fidelity"] == FIDELITY_FLOOR
 assert rows[20]["coherence"] > 0.0
 assert "the room map is the coherence ledger" in rm["declaration"]
 assert "METER-CLASS" in rm["declaration"]
 assert "FDTD" in rm["declaration"]

 # the CLI success path seals a WAV-bound receipt
 fixture = _write_v1_fixture(tmp_path / "room_fixture.json")
 with _room_cli() as cli:
  ok = cli.command(["room", "--source", str(fixture)])
 assert "error" not in ok, ok
 assert ok["receipt"]["input_sha256"]
 assert ok["room_map"]["boundaries"]["bounded"] is True

 # the refusal paths seal receipts (no source / malformed / uncertified)
 monkeypatch.delenv("PHIBED_CSI_FILE", raising=False)
 bad = tmp_path / "bad.json"
 bad.write_text("{not json", encoding="utf-8")
 rogue = _write_v1_fixture(tmp_path / "rogue.json",
        module="rogue-foreign", certified=False)
 with _room_cli() as cli:
  no_source = cli.command(["room"])
  malformed = cli.command(["room", "--source", str(bad)])
  uncertified = cli.command(["room", "--source", str(rogue)])
 for res in (no_source, malformed, uncertified):
  assert res["room_map"] is None
  assert res["refusal"]["report"]["schema"] == "phibed/refusal-v1"
  assert res["refusal"]["hash"]
  assert res["receipt"]["seq"] == res["refusal"]["seq"]
