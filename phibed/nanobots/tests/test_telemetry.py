# phibed/nanobots/tests/test_telemetry.py
# -*- coding: utf-8 -*-
"""The SQUAD TELEMETRY — the proving tests.

The contract:

 (a) the PHYSICAL lane (REAL): the Wi-Fi's physiology (the motion signature
  + the respiration, read from the capture's own amplitude — the real RSSI
  micro-variations) + the mic's auscultation (the PC's built-in mic);
 (b) the FIELD lane: the κ-composed coherence's delta toward C_target —
  the LIVE ear reading, the verdict [DECLARED];
 (c) the report's the DELTAS, each with its OWN verdict code ([MEASURED] /
  [NO MEASURED CHANGE] / [DECLARED] / [DROPPED]) — never merged;
 (d) the export is hash-bound (the sha256 of the canonical JSON);
 (e) the floor is φ⁻¹ (Law 171), never zero; the constants are exact.

EVERY fixture is the build's own (the sniffer's series / the motion / the
mission); nothing is invented.
"""
from __future__ import annotations

import pytest

from phibed import C_CRIT, C_TARGET, PHI, PHI_INV
from phibed.nanobots import telemetry
from phibed.nanobots.results import run_mission
from phibed.register.dna_register import LiveEarModel
from phibed.register.seed import build_seed_readout
from phibed.sniffer.csi_io import parse_csi_document


def _person():
 return build_seed_readout(live_ear=LiveEarModel())["person"]


def _series(n=96, amp=1.0):
 """A phibed-csi-v1 document (the lane's own format) -> a CsiSeries."""
 pkts = [{"timestamp": i * 0.1, "rssi_dbm": -58,
    "csi": [[amp, 0.0]] * 8} for i in range(n)]
 doc = {"format": "phibed-csi-v1", "module": "test", "certified": True,
   "channel_hz": 5.805e9, "bandwidth_hz": 20e6, "n_antennas": 1,
   "n_subcarriers": 8, "metadata": {}, "packets": pkts}
 return parse_csi_document(doc)


def _varying_series(n=96, amp=1.0, hz=0.5):
 """A VARYING series (a 0.5 Hz amplitude modulation — the real motion)."""
 import math
 pkts = []
 for i in range(n):
  a = amp * (1.0 + 0.2 * math.sin(2.0 * math.pi * hz * i * 0.1))
  pkts.append({"timestamp": i * 0.1, "rssi_dbm": -58,
      "csi": [[a, 0.0]] * 8})
 doc = {"format": "phibed-csi-v1", "module": "test", "certified": True,
   "channel_hz": 5.805e9, "bandwidth_hz": 20e6, "n_antennas": 1,
   "n_subcarriers": 8, "metadata": {}, "packets": pkts}
 return parse_csi_document(doc)


# -- (a) the PHYSICAL lane ---------------------------------------------------
def test_the_wifi_physiology_is_measured_on_the_real_series():
 """The Wi-Fi physiology reads the capture's OWN amplitude (the real lane)."""
 s = _series()
 p = telemetry.wifi_physiology(s)
 assert p["refused"] is False
 assert p["verdict"] == telemetry.V_MEASURED
 assert p["n_packets"] == 96
 assert "motion" in p and "respiration" in p
 assert p["grade"]


def test_a_varying_series_reads_a_measured_motion():
 """A VARYING series reads the MOTION (the real [MEASURED] path)."""
 s = _varying_series()
 p = telemetry.wifi_physiology(s)
 assert p["verdict"] == telemetry.V_MEASURED
 assert p["motion"]["detected"] is True
 assert p["motion"]["peak_deviation"] > 0.0
 assert p["motion"]["dominant_freq_hz"] is not None


def test_an_absent_side_is_dropped_never_reported_as_no_change():
 """An absent side is [DROPPED] — never merged into [NO MEASURED CHANGE]."""
 row = telemetry._delta_row("x", None, 1.5)
 assert row["delta"] is None
 assert row["verdict"] == telemetry.V_DROPPED
 row2 = telemetry._delta_row("x", 1.0, 1.0)
 assert row2["delta"] == 0.0 and row2["verdict"] == telemetry.V_NO_CHANGE


def test_an_empty_wifi_series_is_dropped():
 """An empty Wi-Fi series is DROPPED (never an invented reading, Law 171)."""
 p = telemetry.wifi_physiology(None)
 assert p["refused"] is True
 assert p["verdict"] == telemetry.V_DROPPED


def test_the_mic_auscultation_is_measured_or_dropped_never_invented():
 """The mic's auscultation is [MEASURED] or [DROPPED] — never invented."""
 m = telemetry.mic_auscultation(seconds=1.0)
 assert m["verdict"] in (telemetry.V_MEASURED, telemetry.V_DROPPED)
 if m["verdict"] == telemetry.V_MEASURED:
  assert m["rms"] >= 0.0 and m["n_samples"] > 0
  assert m["grade"]


# -- (b) the FIELD lane ------------------------------------------------------
def test_the_field_lane_carries_the_coherence_delta_toward_target():
 """The field lane's per-rung delta is toward C_target (the [DECLARED])."""
 person = _person()
 m = run_mission(person)
 f = telemetry.field_lane(person, mission=m)
 assert f["refused"] is False
 assert f["verdict"] == telemetry.V_FIELD
 assert f["n_targeted"] == m["n_targeted"] > 0
 assert f["ground"] > 0.0 and f["ground_source"]
 by_rung = {int(r["rung"]): r for r in m["structures"] if r.get("targeted")}
 for r in f["rows"]:
  src = by_rung[r["rung"]]
  assert r["c_before"] == pytest.approx(float(src["coherence"]))
  assert r["c_after"] == pytest.approx(float(src["c_restored"]))
  assert r["delta"] == pytest.approx(r["c_after"] - r["c_before"])
  assert r["c_after"] >= r["c_before"]
 assert f["sum_delta"] > 0.0
 assert f["declaration"]


def test_the_field_lane_kappa_outside_the_domain_is_refused():
 """κ outside [0, 1] is REFUSED (Law 171)."""
 f = telemetry.field_lane(_person(), kappa=-0.5)
 assert f["refused"] is True
 assert f["refusal_code"] == telemetry.R2_TELEMETRY_KAPPA_RANGE_REFUSED


# -- (c)/(d) the telemetry ---------------------------------------------------
def test_the_telemetry_reports_the_deltas_each_with_its_verdict():
 """The telemetry's deltas carry their OWN verdict codes (never merged)."""
 person = _person()
 rep = telemetry.telemetry({"series": _series()}, {"series": _series()},
        person=person, with_mic=False)
 assert rep["refused"] is False
 assert rep["n_rows"] > 0
 keys = {r["key"] for r in rep["deltas"]}
 assert any(k.startswith("motion.") for k in keys)
 assert any(k.startswith("field.rung") for k in keys)
 verdicts = {r["verdict"] for r in rep["deltas"]}
 assert telemetry.V_FIELD in verdicts
 assert telemetry.V_MEASURED in verdicts or telemetry.V_NO_CHANGE in verdicts


def test_the_export_is_hash_bound():
 """The export's sha256 is the canonical JSON's digest (hash-bound)."""
 import hashlib
 import json
 rep = telemetry.telemetry({"series": _series()}, {"series": _series()},
        person=_person(), with_mic=False)
 body = {k: v for k, v in rep.items() if k != "machine_readable"}
 expect = hashlib.sha256(json.dumps(body, sort_keys=True,
          ensure_ascii=False,
          default=str).encode("utf-8")).hexdigest()
 assert rep["machine_readable"]["sha256"] == expect
 assert rep["machine_readable"]["format"] == "phibed-squad-telemetry-v1"


def test_the_diagnostics_carry_the_icd10_chapters():
 """The diagnostics are the person's readouts' ICD-10-CM chapters."""
 rep = telemetry.telemetry({"series": _series()}, {"series": _series()},
        person=_person(), with_mic=False)
 assert len(rep["diagnostics"]) > 0
 assert all(d["code"] for d in rep["diagnostics"])


def test_an_absent_capture_is_dropped():
 """An absent before/after capture is DROPPED (never an invented delta)."""
 rep = telemetry.telemetry(None, None)
 assert rep["refused"] is True
 assert rep["refusal_code"] == telemetry.R2_TELEMETRY_NO_BEFORE_REFUSED


def test_the_floor_is_never_zero_and_the_constants_exact():
 """The floor is φ⁻¹ (Law 171), never zero; the constants are exact."""
 rep = telemetry.telemetry({"series": _series()}, {"series": _series()},
        person=_person(), with_mic=False)
 assert rep["floor"] == PHI_INV > 0.0
 assert C_CRIT == 0.563263 and C_TARGET == 0.95 and PHI == 1.618033988749895
