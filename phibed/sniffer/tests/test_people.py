# phibed/sniffer/tests/test_people.py
# -*- coding: utf-8 -*-
"""The person targeting — the lock-on (Law 190) + the identity + the spacing + the cap.

The proving tests (the phase-2 contract):

 (a) the lock-on matches a known peak to its rung (the resonance matching,
  R = <peak|rung>^(phi^-1), C02's phi-resonance router);
 (b) the identity is distinct per peak (the carrier signature: the peak
  frequency + the coherence + the matched rung + the confidence);
 (c) the spacing is the peak-frequency separation (the separability measure)
  + the room-level position (the existing AoA/range);
 (d) the count is capped at MAX_PEOPLE = 6 (the declared capacity);
 (e) the absent dimension (no AoA on a single-antenna feed) is spoken;
 (f) the readout carries the people + the CLI dispatches and seals a receipt.

EVERY fixture is ``[RECORDED]`` (``phibed.sniffer.record``), never a hardware
capture; the people map says so in its declaration.
"""
from __future__ import annotations

import math
import tempfile
from contextlib import contextmanager
from pathlib import Path

import pytest

from phibed import F_BASE, PHI, PHI_INV
from phibed.sniffer.people import (
 COHERENCE_FLOOR,
 MAX_PEOPLE,
 estimate_people,
 ladder_rung_hz,
 lock_on,
)
from phibed.sniffer.record import (
 simulate_document,
 simulate_series,
 write_json_fixture,
)


# -- the ladder -------------------------------------------------------------
def test_ladder_rung_hz_is_the_exact_528_phi_n():
 """The ladder is the exact 528·φⁿ sequence (the invariant 528·φ⁹ = 40134.946166)."""
 for n in range(10):
  assert ladder_rung_hz(n) == pytest.approx(F_BASE * PHI ** n, rel=1e-15)
 assert ladder_rung_hz(0) == pytest.approx(528.0, rel=1e-15)
 assert ladder_rung_hz(9) == pytest.approx(40134.946166, rel=1e-9)


# -- the lock-on (Law 190) --------------------------------------------------
def test_lock_on_matches_a_known_peak_to_its_rung():
 """A peak on a ladder rung locks onto that rung with coherence 1."""
 for n in range(10):
  f = ladder_rung_hz(n)
  lock = lock_on(f)
  assert lock["rung"] == n
  assert lock["rung_hz"] == pytest.approx(f, rel=1e-12)
  assert lock["coherence"] == pytest.approx(1.0, rel=1e-12)
  assert lock["match_strength"] == pytest.approx(1.0, rel=1e-12)
  assert lock["on_ladder"] is True
  assert lock["confidence"] == pytest.approx(1.0, rel=1e-12)
  assert lock["law"].startswith("Law 190")


def test_lock_on_matches_a_sub_water_peak_to_its_rung():
 """A micro-Doppler-scale peak locks onto the nearest (sub-water) rung."""
 lock = lock_on(0.390625)
 assert lock["rung"] == -15
 assert lock["on_ladder"] is False
 assert lock["coherence"] > 0.99
 assert lock["match_strength"] == pytest.approx(
  lock["coherence"] ** PHI_INV, rel=1e-12)
 assert lock["rung_hz"] == pytest.approx(ladder_rung_hz(-15), rel=1e-12)


def test_lock_on_never_reads_zero():
 """The coherence + the match strength never read an exact zero (Law 171)."""
 for f in (1e-9, 1e-3, 1.0, 528.0, 1e6, 1e12):
  lock = lock_on(f)
  assert lock["coherence"] > 0.0
  assert lock["match_strength"] > 0.0
  assert lock["coherence"] >= COHERENCE_FLOOR
  assert lock["match_strength"] >= COHERENCE_FLOOR ** PHI_INV


def test_lock_on_clamps_a_non_positive_carrier_to_the_floor():
 """A non-positive carrier is clamped to the never-zero floor (the original
 value is lost; the count estimator excludes DC) — the clamp is declared."""
 for f in (0.0, -1.0, -528.0):
  lock = lock_on(f)
  assert lock["carrier_freq_hz"] == COHERENCE_FLOOR
  assert lock["coherence"] > 0.0


def test_lock_on_worst_case_coherence_is_the_exact_bound():
 """The nearest-rung coherence's exact minimum is 2/φ^1.5 = 0.9717365435132913
 at the midpoint f = 528·φ^(n+0.5): the declared bound is >= 0.9717 and
 strictly below 0.9718 (the old 0.9718 claim was false)."""
 for n in (-6, -1, 0, 1, 4, 9, 12, 20):
  lock = lock_on(F_BASE * PHI ** (n + 0.5))
  assert lock["coherence"] >= 0.9717
  assert lock["coherence"] < 0.9718
  assert lock["coherence"] == pytest.approx(
   2.0 * math.sqrt(PHI) / (1.0 + PHI), rel=1e-9)


def test_octave_labels_the_body_rungs_zero():
 """The octave is 0 for the 10 body rungs (n = 0..9); the first self-similar
 extension block (n = 10..18) is octave 1 (the old n // 9 read rung 9 -> 1
 and rung 18 -> 2)."""
 for n in range(10):
  assert lock_on(ladder_rung_hz(n))["octave"] == 0
 for n in range(10, 19):
  assert lock_on(ladder_rung_hz(n))["octave"] == 1
 assert lock_on(ladder_rung_hz(18))["octave"] == 1
 assert lock_on(ladder_rung_hz(19))["octave"] == 2


def test_identity_is_distinct_per_peak():
 """Each peak's carrier signature is distinct (the peak freq + the rung)."""
 locks = [lock_on(ladder_rung_hz(n)) for n in range(4)]
 sigs = [(l["carrier_freq_hz"], l["coherence"], l["rung"], l["confidence"])
   for l in locks]
 assert len(set(sigs)) == 4
 assert [l["rung"] for l in locks] == [0, 1, 2, 3]
 assert [l["carrier_freq_hz"] for l in locks] == [
  pytest.approx(ladder_rung_hz(n), rel=1e-12) for n in range(4)]


# -- estimate_people --------------------------------------------------------
def test_people_count_matches_the_known_peaks():
 """A known people count -> the estimate matches (the declared ±1 tolerance)."""
 series = simulate_series(n_people=3, seed=23)
 people = estimate_people(series)
 assert people["law"].startswith("Law 190")
 assert people["count"] == 3
 assert len(people["people"]) == 3
 assert people["max_people"] == MAX_PEOPLE
 assert people["tolerance"] == 1
 assert people["capped"] is False


def test_spacing_is_the_peak_separation():
 """The spacing is the peak-frequency separation (the separability measure)."""
 series = simulate_series(n_people=2, seed=24)
 people = estimate_people(series)
 assert people["count"] == 2
 freqs = [p["carrier_freq_hz"] for p in people["people"]]
 expected = abs(freqs[1] - freqs[0])
 for p in people["people"]:
  assert p["spacing_hz"] == pytest.approx(expected, rel=1e-9)
 assert len(people["peak_separations_hz"]) == 1
 assert people["peak_separations_hz"][0] == pytest.approx(
  expected, rel=1e-9)


def test_cap_at_six():
 """A series with more than 6 carriers is capped at MAX_PEOPLE = 6."""
 series = simulate_series(n_people=9, seed=25)
 people = estimate_people(series)
 assert people["count"] == MAX_PEOPLE == 6
 assert len(people["people"]) == 6
 assert people["capped"] is True
 known = {round(f, 6) for f in series.metadata["doppler_hz"]}
 kept = {round(p["carrier_freq_hz"], 6) for p in people["people"]}
 assert kept <= known


def test_absent_dimension_is_spoken():
 """A feed with < 2 antennas -> the AoA is ABSENT, spoken (never invented)."""
 series = simulate_series(n_people=1, seed=26)  # no antennas
 people = estimate_people(series)
 assert people["room_position"]["aoa_deg"] is None
 assert "ABSENT" in people["declaration"]
 assert "< 2 antennas" in people["declaration"]
 assert "never invented" in people["declaration"]


def test_room_position_carries_the_declared_tolerances():
 """The room-level position carries the declared AoA/range tolerances."""
 series = simulate_series(n_people=1, seed=27)
 people = estimate_people(series)
 rp = people["room_position"]
 assert rp["aoa_tolerance_deg"] == 10.0
 assert rp["range_tolerance_m"] == 2.7
 assert rp["position_tolerance_m"] == 3.0
 assert "decimeter-class" in people["declaration"]
 assert "meter-class" in people["declaration"]


def test_declaration_states_the_honest_bound_and_measures():
 """The sealed declaration carries the honest bound + the chosen overlap
 measure + the separability label + the clamp (never the false 0.9718)."""
 series = simulate_series(n_people=2, seed=33)
 people = estimate_people(series)
 decl = people["declaration"]
 assert ">= 0.9717" in decl
 assert "0.9718" not in decl
 assert "CHOSEN normalized measure" in decl
 assert "C02's φ-resonance router" in decl
 assert "separability measure" in decl
 assert "clamped to the never-zero floor" in decl
 assert "excludes DC" in decl


# -- the readout carries the people -----------------------------------------
def test_readout_carries_the_people():
 """The SnifferReadout carries the people map (the lock-on + the spacing)."""
 from phibed.sniffer.readout import build_readout
 series = simulate_series(n_people=3, seed=28)
 readout = build_readout(series)
 assert hasattr(readout, "people")
 assert readout.people["count"] == 3
 assert len(readout.people["people"]) == 3
 assert readout.people["law"].startswith("Law 190")
 assert "DECLARED HEURISTIC" in readout.people["declaration"]
 # the existing count is unchanged (the people map extends, never replaces)
 assert readout.people_count == 3


def test_sniffer_package_exports_the_people_map():
 """The sniffer package exports the people map + the lock-on."""
 from phibed import sniffer
 assert "estimate_people" in sniffer.__all__
 assert sniffer.estimate_people is estimate_people
 assert "lock_on" in sniffer.__all__
 assert "MAX_PEOPLE" in sniffer.__all__


# -- the CLI lane -----------------------------------------------------------
@contextmanager
def _people_cli():
 from phibed.cli import PhibedCLI
 with tempfile.TemporaryDirectory() as td:
  yield PhibedCLI(chain_path=Path(td) / "chain.jsonl",
      chain_dir=Path(td) / "sessions")


def test_cli_people_command_dispatches_and_seals(tmp_path):
 """The `people` command dispatches and seals a WAV-bound receipt."""
 from phibed.cli import COMMANDS
 assert "people" in COMMANDS
 doc = simulate_document(n_people=3, aoa_deg=30.0, range_m=2.0, seed=29)
 fixture = write_json_fixture(doc, tmp_path / "people.json")
 with _people_cli() as cli:
  result = cli.command(["people", "--source", str(fixture)])
 assert "error" not in result, result
 assert result["receipt"]["input_sha256"]
 assert result["people"]["count"] == 3
 assert result["people"]["room_position"]["aoa_deg"] is not None


def test_cli_people_no_source_seals_a_refusal(tmp_path, monkeypatch):
 """No CSI source -> a sealed refusal receipt (absent is spoken, Law 171)."""
 monkeypatch.delenv("PHIBED_CSI_FILE", raising=False)
 with _people_cli() as cli:
  result = cli.command(["people"])
 assert result["people"] is None
 assert (result["refusal"]["report"]["refusal"]["code"]
   == "R2_PEOPLE_NO_SOURCE_REFUSED")
 assert result["refusal"]["hash"]
 assert result["receipt"]["seq"] == result["refusal"]["seq"]


def test_cli_people_malformed_feed_seals_a_refusal(tmp_path):
 """A malformed CSI feed -> a spoken DROPPED + a sealed refusal receipt."""
 bad = tmp_path / "bad.json"
 bad.write_text("{not json", encoding="utf-8")
 with _people_cli() as cli:
  result = cli.command(["people", "--source", str(bad)])
 assert result["people"] is None
 assert (result["refusal"]["report"]["refusal"]["code"]
   == "R2_PEOPLE_MALFORMED_FEED_REFUSED")
 assert "malformed" in result["refusal"]["report"]["refusal"]["reason"]
 assert result["refusal"]["hash"]


def test_cli_people_uncertified_feed_seals_a_refusal(tmp_path):
 """An uncertified feed -> a spoken DROPPED + a sealed refusal receipt."""
 doc = simulate_document(n_people=1, seed=30)
 doc["certified"] = False
 doc["module"] = "rogue-foreign"
 fixture = write_json_fixture(doc, tmp_path / "rogue.json")
 with _people_cli() as cli:
  result = cli.command(["people", "--source", str(fixture)])
 assert result["people"] is None
 assert (result["refusal"]["report"]["refusal"]["code"]
   == "R2_PEOPLE_UNCERTIFIED_FEED_REFUSED")
 assert "factory-certified" in result["refusal"]["report"]["refusal"]["reason"]
 assert result["refusal"]["hash"]


# -- the proving test -------------------------------------------------------
def test_people_prove(tmp_path):
 """The full person-targeting prove: a controlled multi-peak series ->
 the known people + the lock-on + the spacing + the readout + the receipt."""
 series = simulate_series(n_people=3, seed=31)
 people = estimate_people(series)
 assert people["law"].startswith("Law 190")
 assert people["count"] == 3

 # the known carriers (the declared micro-Doppler components)
 known = series.metadata["doppler_hz"]
 freqs = [p["carrier_freq_hz"] for p in people["people"]]
 for f, k in zip(freqs, known):
  assert f == pytest.approx(k, rel=1e-6)

 # the lock-on: distinct rungs + the coherence identity + the confidence
 rungs = [p["rung"] for p in people["people"]]
 assert len(set(rungs)) == 3
 for p in people["people"]:
  assert p["coherence"] > 0.9
  assert p["match_strength"] == pytest.approx(
   p["coherence"] ** PHI_INV, rel=1e-12)
  assert p["confidence"] == pytest.approx(p["match_strength"], rel=1e-12)
  assert p["rung_hz"] == pytest.approx(ladder_rung_hz(p["rung"]), rel=1e-12)

 # the spacing = the peak-frequency separations (the separability measure)
 distances = people["peak_separations_hz"]
 assert len(distances) == 3
 for d in distances:
  assert d > 0.0
 for p in people["people"]:
  if p["spacing_hz"] is not None:
   assert p["spacing_hz"] == pytest.approx(
    min(distances), rel=1e-9) or p["spacing_hz"] in distances

 # the declarations (the honesty)
 assert "DECLARED HEURISTIC" in people["declaration"]
 assert "+/-1" in people["declaration"]
 assert "decimeter-class" in people["declaration"]
 assert "meter-class" in people["declaration"]
 assert "ABSENT" in people["declaration"]
 assert "C02" in people["declaration"]

 # the readout carries the people
 from phibed.sniffer.readout import build_readout
 readout = build_readout(series)
 assert readout.people["count"] == 3

 # the CLI success path seals a WAV-bound receipt
 doc = simulate_document(n_people=3, aoa_deg=30.0, range_m=2.0, seed=32)
 fixture = write_json_fixture(doc, tmp_path / "people_prove.json")
 with _people_cli() as cli:
  ok = cli.command(["people", "--source", str(fixture)])
 assert "error" not in ok, ok
 assert ok["receipt"]["input_sha256"]
 assert ok["people"]["count"] == 3
