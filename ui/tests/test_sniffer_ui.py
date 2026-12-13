# -*- coding: utf-8 -*-
"""tests/test_sniffer_ui.py — the Wi-Fi-sniffer panel's proving test (test (e)).

  1. the server's ``/api/sniffer`` + ``/api/ears`` bind the wifi ear to the
     configured CSI feed and return the REAL readout (presence / count /
     coarse position / reflector count / Law-189 / FFT peaks);
  2. the default (no feed) stays DROPPED with the spoken reason;
  3. the panel's renderer (``sniffer_panel.mjs``) renders the readout — the
     node test is run through subprocess (skipped when node is absent);
  4. the panel's data contract: every field the renderer reads is present in
     the server's readout.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

import server as srv                       # noqa: E402
from phibed.sniffer import (POSITION_RANGE_TOLERANCE_M, simulate_document,
                            simulate_series)             # noqa: E402
from phibed.sniffer.record import write_json_fixture                     # noqa: E402


@pytest.fixture(scope="module")
def csi_file(tmp_path_factory):
    """A [RECORDED] CSI fixture with a known ground truth (a declared synthetic stand-in)."""
    doc = simulate_document(n_people=3, aoa_deg=30.0, range_m=2.0, seed=70)
    return write_json_fixture(
        doc, tmp_path_factory.mktemp("sniffer_ui") / "occupied_3p.json")


@pytest.fixture(scope="module")
def baseline_file(tmp_path_factory):
    """The empty-room baseline ([RECORDED]) for the presence differential."""
    doc = simulate_document(n_people=0, seed=71)
    return write_json_fixture(
        doc, tmp_path_factory.mktemp("sniffer_ui_base") / "empty_room.json")


def test_the_env_wiring_reads_both_csi_sources(csi_file, baseline_file,
                                               monkeypatch):
    """``PHIBED_CSI_FILE`` + ``PHIBED_CSI_BASELINE`` -> the server's sources."""
    monkeypatch.setenv("PHIBED_CSI_FILE", str(csi_file))
    monkeypatch.setenv("PHIBED_CSI_BASELINE", str(baseline_file))
    source, baseline = srv._env_csi_sources()
    assert source == str(csi_file)
    assert baseline == str(baseline_file)


def test_the_baseline_source_reaches_the_readout(csi_file, baseline_file):
    """AppState/report wiring: the baseline rides into the wifi ear's readout.

    The readout's presence carries the baseline variance: ``None`` with no
    baseline configured, a real number when ``PHIBED_CSI_BASELINE`` is bound.
    """
    without = srv.sniffer_report(csi_source=str(csi_file))
    assert without["reading"]["sniffer"]["presence"]["baseline_variance"] is None
    with_base = srv.sniffer_report(csi_source=str(csi_file),
                                   csi_baseline_source=str(baseline_file))
    assert with_base["status"] == "LIVE"
    assert with_base["violations"] == []
    assert (with_base["reading"]["sniffer"]["presence"]["baseline_variance"]
            is not None)
    ears = srv.ears_report(csi_source=str(csi_file),
                           csi_baseline_source=str(baseline_file))
    wifi = next(e for e in ears["ears"] if e["ear"] == "wifi")
    assert wifi["status"] == "LIVE"
    assert wifi["violations"] == []
    assert wifi["reading"]["sniffer"]["presence"]["baseline_variance"] is not None


def test_app_state_carries_the_baseline_source(csi_file, baseline_file):
    """The shared state holds the live feed + its empty-room baseline."""
    state = srv.AppState("proving-token", csi_source=str(csi_file),
                         csi_baseline_source=str(baseline_file))
    assert state.csi_source == str(csi_file)
    assert state.csi_baseline_source == str(baseline_file)


def test_sniffer_endpoint_returns_the_real_readout(csi_file):
    rep = srv.sniffer_report(csi_source=str(csi_file))
    assert rep["status"] == "LIVE"
    assert rep["violations"] == []
    sn = rep["reading"]["sniffer"]
    assert sn["present"] is True
    assert sn["people_count"] == 3
    assert abs(sn["coarse_position"]["aoa_deg"] - 30.0) <= 10.0
    assert abs(sn["coarse_position"]["range_m"] - 2.0) <= POSITION_RANGE_TOLERANCE_M
    assert sn["reflector_count"] >= 1
    assert sn["law189_transport"]["decay_at_1m"] > 0.0
    assert len(sn["fft_peaks_hz"]) >= 1
    assert "c/2B" in sn["declared_bounds"]["range_resolution"]
    assert "NO room mesh" in sn["declared_bounds"]["not_provided"]
    assert "field validation" in sn["declared_bounds"]["field_validation"]
    # the fixture's synthetic stand-in flag survives into the readout meta
    assert sn["meta"]["synthetic"] is True
    assert sn["meta"]["generator"]


def test_ears_endpoint_binds_the_wifi_ear(csi_file):
    report = srv.ears_report(csi_source=str(csi_file))
    wifi = next(e for e in report["ears"] if e["ear"] == "wifi")
    assert wifi["status"] == "LIVE"
    assert wifi["violations"] == []
    assert wifi["reading"]["occupancy_proxy"] is True
    assert wifi["reading"]["sniffer"]["people_count"] == 3


def test_default_no_feed_is_dropped():
    rep = srv.sniffer_report(csi_source=None)
    assert rep["status"] == "DROPPED"
    assert rep["reading"] is None
    assert rep["reason"].strip()
    assert rep["violations"] == []


def test_the_panel_reads_the_fields_the_server_provides(csi_file):
    """The data contract: every field sniffer_panel.mjs reads is present."""
    sn = srv.sniffer_report(csi_source=str(csi_file))["reading"]["sniffer"]
    for key in ("present", "presence", "count", "coarse_position",
                "reflector_count", "fft_peaks_hz", "law189_transport",
                "range_resolution_m", "declared_bounds"):
        assert key in sn, key
    for key in ("present", "confidence", "method"):
        assert key in sn["presence"], key
    for key in ("count", "tolerance", "confidence", "method"):
        assert key in sn["count"], key
    for key in ("aoa_deg", "range_m", "x_m", "y_m", "aoa_tolerance_deg",
                "range_tolerance_m", "position_tolerance_m", "confidence"):
        assert key in sn["coarse_position"], key
    assert "not_provided" in sn["declared_bounds"]


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_the_panel_renders_in_node():
    """The pure renderer is exercised in node (the real DOM-free test)."""
    proc = subprocess.run(
        ["node", str(UI_DIR / "tests" / "test_sniffer_panel.mjs")],
        capture_output=True, text=True, cwd=str(UI_DIR))
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "PASS" in proc.stdout
