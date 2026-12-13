# -*- coding: utf-8 -*-
"""THE READ LANE (the internal lidar) — the pytest battery.

Every test carries a FALSIFIED-IF (the design's §6/§7 discipline). The tests
read the REAL captured ``phibed-csi-v1`` series on disk (0 new bytes) and the
DECLARED phi-physics model; the floor is never zero (Law 171); the digits are
1-9, no zero.

The module-scoped ``READ`` fixture binds the real capture ONCE; the ``SIM``
fixture runs the whole lane with a THROWAWAY carry path (the campaign's carry
is never touched).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, VOID_GUARD
from phibed.datasets.healing import SESSION_CYCLES
from phibed.internal import common, read_lane
from phibed.internal.common import (
 DEGENERATE_TOL,
 DOSE_TOL,
 GROUND,
 KAPPAS,
 bin_of_range,
 degenerate_limit_check,
 digit_bin_table,
 digit_bins,
)
from phibed.nanobots.registry import LADDER_INVARIANT_HZ
from phibed.sniffer.law189 import PER_LAMBDA_RETAINED


@pytest.fixture(scope="module")
def READ() -> dict:
 """The REAL captured CSI series bound to the digit bins (loaded once)."""
 return read_lane.bind_capture()


@pytest.fixture(scope="module")
def SIM(READ, tmp_path_factory) -> dict:
 """The whole read lane (a throwaway carry path; the real capture)."""
 carry = tmp_path_factory.mktemp("read_carry") / "read_carry.json"
 return read_lane.simulate_read_lane(READ, carry_path=carry)


# ---------------------------------------------------------------------------
# The digit bins (the ranging grid)
# ---------------------------------------------------------------------------
def test_the_digit_bins_are_the_ranging_grid():
 """The 9 DBW digits are the range bins: f_d = 528·φ^(d−1), δ(d) = φ^(10−d).

 FALSIFIED IF: a bin's depth is not φ^(10−d), a bin's carrier is not
 528·φ^(d−1), or a digit reads zero.
 """
 table = digit_bin_table()
 assert table["n_bins"] == 9
 assert table["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
 assert table["zero_free"] is True
 for r in table["bins"]:
  d = int(r["digit"])
  assert r["depth"] == pytest.approx(PHI ** (10 - d), rel=1e-15), d
  assert r["bin_width"] == pytest.approx(PHI ** (8 - d), rel=1e-15), d
  assert r["digit_frequency_hz"] == pytest.approx(
  F_BASE * PHI ** (d - 1), rel=1e-15), d
  assert r["carrier"] == pytest.approx(d / 9.0), d
 # the digit 9 is the surface (depth φ); the digit 1 is the deep (depth φ⁹)
 assert table["bins"][-1]["depth"] == pytest.approx(PHI, rel=1e-15)
 assert table["bins"][0]["depth"] == pytest.approx(PHI ** 9, rel=1e-15)


def test_the_resolution_limit_is_phi_inv_and_never_zero():
 """The finest bin is φ⁻¹ = 0.6180339887 — the resolution limit, never zero.

 FALSIFIED IF: a bin is finer than φ⁻¹, or the finest bin reads zero.
 """
 table = digit_bin_table()
 assert table["resolution_limit"] == PHI_INV
 assert table["finest_bin"] == pytest.approx(PHI_INV, rel=1e-15)
 assert table["finest_bin"] > 0.0
 assert table["coarsest_bin"] == pytest.approx(PHI ** 7, rel=1e-15)
 assert table["deepest_bin"] == pytest.approx(PHI ** 9, rel=1e-15)
 assert table["shallowest_depth"] == pytest.approx(PHI, rel=1e-15)
 for r in table["bins"]:
  assert r["bin_width"] >= PHI_INV - 1e-15, r
  assert r["depth"] >= PHI - 1e-15, r
  assert r["depth"] > 0.0, r


def test_the_invariant_is_conserved_on_every_bin():
 """The invariant ``528·φ⁹ = 40,134.946166 Hz`` holds on every bin.

 FALSIFIED IF: a bin's ``f_d·δ(d)`` deviates from the invariant by more than
 ``1e-9·K``.
 """
 table = digit_bin_table()
 assert table["invariant_conserved"] is True
 assert table["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ)
 assert table["invariant_hz"] == pytest.approx(40134.946166, rel=1e-9)
 assert table["invariant_max_deviation_hz"] <= 1e-9 * LADDER_INVARIANT_HZ
 for r in digit_bins():
  inv = float(r["digit_frequency_hz"]) * float(r["depth"])
  assert inv == pytest.approx(LADDER_INVARIANT_HZ, rel=1e-9), r["digit"]
 # the Q-clock coupling breathes the carriers; the invariant is conserved
 for kappa in KAPPAS:
  t = digit_bin_table(kappa)
  assert t["invariant_conserved"] is True, kappa


def test_the_bin_of_range_is_the_nearest_phi_scaled_depth():
 """A range bins to the nearest φ-scaled depth: the digit 9 is the SURFACE
 (the nearest range, 0); the digit 1 is the DEEP (a very long range).

 FALSIFIED IF: a range bins outside 1-9, or the bin is not the nearest.
 """
 for r in (0.0, -1.0, 1e-9, 0.5, 1.618, 5.0, 20.0, 76.0, 1e6):
  assert 1 <= bin_of_range(r) <= 9
 # the surface (the range 0) is the digit 9; the deep (a long range) is the 1
 assert bin_of_range(0.0) == 9
 assert bin_of_range(-1.0) == 9
 assert bin_of_range(1e6) == 1
 # the depth φ (the digit 9) is the nearest to a range of φ
 assert bin_of_range(float(PHI)) == 9


# ---------------------------------------------------------------------------
# The real capture
# ---------------------------------------------------------------------------
def test_the_capture_binds_the_real_radio_series(READ):
 """The capture's RSSI/CSI series is REAL (the adapter's own radio state).

 FALSIFIED IF: the capture is absent/malformed, the packet count is not the
 file's, or the RSSI series is absent (a synthesized return).
 """
 assert READ["refused"] is False
 cap = READ["capture"]
 assert cap["format"] == "phibed-csi-v1"
 assert cap["certified"] is True
 assert cap["n_packets"] == 232
 assert cap["n_subcarriers"] == 56
 assert cap["channel_hz"] == pytest.approx(5.805e9)
 assert cap["bandwidth_hz"] == pytest.approx(2.0e7)
 assert cap["range_resolution_m"] == pytest.approx(299792458.0 / 4.0e7)
 assert cap["rssi_min_dbm"] is not None
 assert cap["rssi_max_dbm"] >= cap["rssi_min_dbm"]
 assert READ["echo_map"]["n_taps"] >= 1
 assert READ["totals"]["n_pdp_bins"] == 56


def test_the_return_bins_at_the_digit_bins(READ):
 """The return's coherence bins at the φ-scaled digit bins; a bin with no
 echo reads the floor (never zero).

 FALSIFIED IF: a bin's coherence reads below φ⁻¹, a bin's source is not the
 PDP / the echo map / the floor, or the bin count is not 9.
 """
 assert READ["totals"]["n_bins"] == 9
 assert len(READ["bins"]) == 9
 for r in READ["bins"]:
  assert 1 <= int(r["digit"]) <= 9
  assert r["bin_coherence"] >= PHI_INV
  assert r["source"] in ("pdp", "echo_map", "floor")
  assert r["n_pdp_bins"] + r["n_taps"] >= 0
  assert 1 <= int(r["readout_digit"]) <= 9
  assert r["invariant_hz"] == pytest.approx(LADDER_INVARIANT_HZ, rel=1e-9)
 # the read lane's field is floored, never zero
 for rung, field in READ["field_carried"].items():
  assert field >= PHI_INV, rung


def test_the_read_lane_model_carries_the_law189_fidelity(READ):
 """The per-λ retained fraction is e^(−1/φ) = 0.5390030827 (the Law-189
 fidelity; the built echo map's own value).

 FALSIFIED IF: the retained fraction is not e^(−1/φ).
 """
 assert READ["echo_map"]["per_lambda_retained"] == pytest.approx(
 PER_LAMBDA_RETAINED, rel=1e-15)
 assert PER_LAMBDA_RETAINED == pytest.approx(0.5390030827, abs=1e-10)
 assert READ["echo_map"]["decay_length_m"] > 0.0


# ---------------------------------------------------------------------------
# The run's cross-checks
# ---------------------------------------------------------------------------
def test_the_kappa_sweep_reproduces_the_built_reading_at_zero(SIM):
 """The κ→0 limit reproduces the built reading EXACTLY (<= 1%).

 FALSIFIED IF: the reading at κ=0 drifts from the static by more than the
 standing 1% tolerance.
 """
 deg = SIM["degenerate_limit"]
 assert deg["ok"] is True
 assert deg["error"] <= DEGENERATE_TOL
 assert deg["reading_phi_0"] == pytest.approx(deg["static"], rel=1e-15)
 assert SIM["kappa_sweep"]["rows"][0]["reading_phi"] == pytest.approx(
 SIM["kappa_sweep"]["static"], rel=1e-15)
 assert SIM["kappa_sweep"]["rows"][-1]["q_factor"] == pytest.approx(
 PHI, rel=1e-15)
 vals = [r["reading_phi"] for r in SIM["kappa_sweep"]["rows"]]
 assert all(b >= a - 1e-12 for a, b in zip(vals, vals[1:]))


def test_the_composed_reading_never_reads_zero_at_kappa_one(SIM):
 """At κ=1 the composed reading's floor is φ⁻¹·ground (never zero).

 FALSIFIED IF: the floor at κ=1 reads zero, or the composed reading at κ=1
 is below the floor.
 """
 fl = SIM["coherence_floor_kappa1"]
 assert fl["ok"] is True
 assert fl["never_zero"] is True
 assert fl["floor_kappa1"] == pytest.approx(PHI_INV * GROUND, rel=1e-15)
 assert fl["floor_kappa1"] > 0.0
 assert fl["reading_phi_1"] >= fl["floor_kappa1"]


def test_the_dose_ledger_matches_its_closed_form(SIM):
 """The coherence dose matches its closed form (rel 1e-12) + the Law-7 ledger.

 FALSIFIED IF: the accumulator's Ω_C deviates from the closed form by more
 than 1e-12 (relative), or the integer ledger does not balance.
 """
 d = SIM["dose_ledger"]
 assert d["dose_ok"] is True
 assert d["cross_check"]["delta"] <= DOSE_TOL * max(
 1.0, abs(d["omega_C_closed_form"]))
 assert d["ledger_balanced"] is True
 assert d["ledger"]["served"] + d["ledger"]["owed"] == d["ledger"]["granted"]


def test_the_carry_round_trip_preserves_the_read_state(SIM):
 """The carry persists + re-reads the SAME state (never the ground).

 FALSIFIED IF: the re-read coherence differs from the written value, or the
 re-read digits differ from the written digits.
 """
 c = SIM["carry"]
 assert c["ok"] is True
 assert c["lane"] == "read"
 assert c["mean_coherence_written"] == c["mean_coherence_read"]
 assert c["mean_coherence_read"] > PHI_INV
 assert 0 not in c["healed_digits"] and 0 not in c["rebuilt_digits"]


def test_the_whole_read_lane_passes_every_check(SIM):
 """The read lane's cross-checks all pass.

 FALSIFIED IF: any check is False (the degenerate limit, the κ=1 floor, the
 invariant, the dose, the ledger, the carry, the full ladder, the zero-free,
 the above-C_crit-after).
 """
 assert SIM["all_checks_ok"] is True
 assert all(SIM["checks"].values())
 assert SIM["verdict"] == "[DECLARED]"
 assert SIM["floor"] == PHI_INV
 assert SIM["deep_floor"] == VOID_GUARD
 assert SIM["receipt"]["sha256"]


def test_the_read_lane_repair_is_bounded_and_clears_c_crit(SIM):
 """Every targeted bin's splice clears C_crit; the restoration is bounded.

 FALSIFIED IF: a splice decoheres (refused), a restored coherence leaves
 [min(C_spliced, C_target), max(C_spliced, C_target)], or a healed digit
 reads zero.
 """
 rep = SIM["repair"]
 assert rep["n_refused"] == 0
 for r in rep["rungs"]:
  assert 1 <= int(r["healed_digit"]) <= 9
  if not r["targeted"]:
   assert r["heal_delta"] == 0.0
   continue
  assert r["coherence_after_splice"] > C_CRIT
  lo = min(r["coherence_after_splice"], C_TARGET)
  hi = max(r["coherence_after_splice"], C_TARGET)
  assert lo - 1e-12 <= r["c_restored"] <= hi + 1e-12
  assert r["heal_delta"] > 0.0


def test_the_read_lane_rebuild_restores_the_full_digit_ladder(SIM):
 """The rebuild restores the FULL digit ladder 1-9 (every rebuilt digit 9).

 FALSIFIED IF: a rebuilt digit is not 9, a digit reads zero, or the rebuild
 delta is not positive.
 """
 rb = SIM["rebuild"]
 assert rb["n_digits"] == 9
 assert rb["digits"] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
 assert rb["full_ladder_restored"] is True
 assert rb["zero_free"] is True
 assert rb["rebuild_delta"] > 0.0
 assert rb["invariant_conserved"] is True


# ---------------------------------------------------------------------------
# The prediction register + the CLI
# ---------------------------------------------------------------------------
def test_the_prediction_register_labels_every_new_claim():
 """Every new claim carries a [PREDICTED] verdict + a falsified-if; the
 corpus's anchors are [VALIDATED]; the reading is [DECLARED]; the absent
 lane is spoken.

 FALSIFIED IF: a prediction lacks a falsified-if, or a claim is sold as
 [VALIDATED] when it is new.
 """
 reg = read_lane.predictions()
 assert reg["verdict"] == "[PREDICTED]"
 assert len(read_lane.PREDICTIONS) >= 3
 for p in read_lane.PREDICTIONS:
  assert p["verdict"] == "[PREDICTED]"
  assert p["falsified_if"]
  assert p["claim"]
 assert reg["validated_anchors"] and reg["declared"]
 assert "per-subcarrier CSI" in " ".join(reg["absent"])


def test_the_cli_internal_command_is_on_the_surface_and_seals_a_receipt(
 READ, tmp_path):
 """``internal`` / ``read`` are CLI commands; the lane runs + seals a
 WAV-bound receipt.

 FALSIFIED IF: ``internal`` is not in COMMANDS, the command errors, or the
 receipt's seq/hash is absent.
 """
 from phibed.cli import COMMANDS, PhibedCLI
 from phibed.internal import LANE_KEYS
 assert "internal" in COMMANDS
 assert "read" in COMMANDS
 # every lane is a command (the one command surface)
 for key in LANE_KEYS:
  assert key in COMMANDS, key
 cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
 out = cli.command(["read", "--cycles", "60"])
 assert "error" not in out, out
 assert out["command"] == "read"
 assert out["internal"]["lane"] == "read"
 assert out["internal"]["cycles"] == 60
 assert out["receipt"]["seq"] >= 1
 assert out["receipt"]["hash"]
 v = cli.session.verify()
 assert v["ok"] is True, v["errors"]


def test_the_cli_internal_refuses_a_bad_lane_and_a_bad_kappa(READ, tmp_path):
 """An unknown lane / an out-of-domain κ is REFUSED (never a silent clamp).

 FALSIFIED IF: the command accepts the bad value and runs.
 """
 from phibed.cli import PhibedCLI
 cli = PhibedCLI(chain_path=tmp_path / "chain.jsonl",
   chain_dir=tmp_path / "sessions")
 bad_lane = cli.command(["internal", "--lane", "nope"])
 assert bad_lane.get("note")
 assert "REFUSED" in bad_lane["note"]
 assert bad_lane["receipt"]["hash"]
 bad_kappa = cli.command(["internal", "--kappa", "1.5"])
 assert "REFUSED" in bad_kappa["note"]
 assert bad_kappa["receipt"]["hash"]


def test_the_degenerate_limit_check_is_exact_for_the_ground():
 """The degenerate-limit helper reproduces the static EXACTLY at κ=0.

 FALSIFIED IF: the error exceeds the 1% tolerance.
 """
 for static in (0.6180339887498949, 0.8331813101446628, 0.95, 1.0):
  d = degenerate_limit_check(static, GROUND)
  assert d["ok"] is True, static
  assert d["reading_phi_0"] == pytest.approx(static, rel=1e-15)
 assert common.LANE_KEYS == ("read", "muscle", "lung", "bone", "organ",
    "cellular", "molecular", "dna")
 assert SESSION_CYCLES == 3600
 assert GAMMA == 0.0118
