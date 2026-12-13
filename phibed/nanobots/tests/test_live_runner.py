# phibed/nanobots/tests/test_live_runner.py
# -*- coding: utf-8 -*-
"""The LIVE NANOWEAVER runner — the proving test.

The live chain: the captured LIVE feed -> the field's reading (the
LiveEarModel) -> the motion sensor -> the room person -> the five variants ->
the equivalence -> the results -> the WAV-bound receipt.

The fixture is the campaign's recorded LIVE capture
(``datasets/live/live_wifi.json`` — the machine's Intel AX210, 125 packets);
the test SKIPS when the capture is absent (absent is spoken, Law 171).
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from phibed import C_CRIT, PHI_INV

CAMPAIGN = Path(__file__).resolve().parents[3]
LIVE = CAMPAIGN / "datasets" / "live" / "live_wifi.json"


@pytest.mark.skipif(not LIVE.exists(), reason="the LIVE capture is absent")()
def test_the_live_chain_reads_the_field_the_motion_and_the_nanobots():
 """The live chain: the capture -> the field reading -> the motion -> the
 room person -> the variants -> the equivalence -> the results -> the seal."""
 from phibed.cli import PhibedCLI
 import live_nanoweaver

 args = live_nanoweaver.argparse.Namespace(
  duration=0.0, out=str(LIVE), use_file=str(LIVE), baseline=None,
  no_capture=True)
 td = tempfile.TemporaryDirectory()
 try:
  cli = PhibedCLI(chain_path=Path(td.name) / "chain.jsonl",
      chain_dir=Path(td.name) / "sessions")
  report = live_nanoweaver.run(args, cli=cli)
 finally:
  td.cleanup()

 # the live capture
 assert report["live"]["n_packets"] > 0
 assert report["live"]["synthetic"] is False
 # the motion sensor (software, no hardware)
 m = report["motion"]
 assert m["detected"] is True
 assert m["n_motion"] > 0
 assert m["peak_deviation"] > 0.0
 assert m["floor"] == PHI_INV > 0.0
 assert m["verdict"] == "[DECLARED]"
 # the nanobots on the room's person
 room = report["room"]
 assert room["carrier_digit"] == 1   # a sub-water motion carrier
 assert set(room["variants"]) == {
  "diagnose", "internal-heal", "external-heal", "virus", "wound"}
 assert room["variants"]["wound"]["closure_min"] == pytest.approx(
  1.0, rel=1e-9)
 assert 0.0 < room["variants"]["virus"]["closure_min"] <= 1.0
 assert room["variants"]["internal-heal"]["hold"] is True
 # the structure-level equivalence
 assert report["equivalence"]["ok"] is True
 assert report["equivalence"]["targeted_match"] is True
 assert report["equivalence"]["deltas_match"] is True
 # the results (the model + the data)
 res = report["results"]
 assert res["model"]["n_structures"] == 10
 assert res["model"]["all_targeted_held_above_crit"] is True
 assert res["model"]["wound_closure"] == pytest.approx(1.0, rel=1e-9)
 assert 0.0 < res["model"]["virus_closure"] <= 1.0
 assert res["data"]["n_cohorts"] == 5
 assert res["data"]["all_hold_above_c_crit"] is True
 # the receipt (the WAV-bound seal)
 assert report["receipt"]["input_sha256"]
 assert report["receipt"]["n_cells"] == 155
 assert report["receipt"]["n_devices"] == 28
 # the hold: every targeted model structure re-read above C_crit
 for row in res["model"]["structures"]:
  if row["targeted"]:
   assert row["held_coherence"] > C_CRIT
