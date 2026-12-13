# -*- coding: utf-8 -*-
"""phibed/sniffer/tests/test_lane.py — the Wi-Fi sniffer lane's proving tests.

The five registered proving tests (the lane's contract):

 (a) presence - a recorded CSI series with a known presence ->
     the ear reports presence (and the empty room does not);
 (b) count  — a known people count -> the count matches within the
     declared +/-1 tolerance;
 (c) position — a known AoA/range -> the coarse position is within the
     declared bounds (AoA decimeter-class, range meter-class);
 (d) default  — no CSI feed -> DROPPED, no invented reading;
 (e) the UI panel renders the real readout (in ui/tests).

Plus the ingestion/refusal rows: a file is ingested; a malformed feed and an
uncertified feed are DROPPED with the reason spoken; the readout carries the
declared bounds and the range resolution c/2B.

EVERY fixture is ``[RECORDED]`` (``phibed.sniffer.record``), never a hardware
capture; the readout says so in its metadata.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_CAMPAIGN = _HERE.parents[2]   # phibed/sniffer/tests -> 17_PHI_BED_CAMPAIGN
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

from phibed.ears.contract import DROPPED, LIVE, check_contract   # noqa: E402
from phibed.ears.wifi_ear import WifiEar        # noqa: E402
from phibed.sniffer import (           # noqa: E402
    COUNT_TOLERANCE,
    POSITION_AOA_TOLERANCE_DEG,
    POSITION_RANGE_TOLERANCE_M,
    POSITION_TOLERANCE_M,
    CsiFormatError,
    build_readout,
    load_csi_file,
    simulate_document,
    simulate_series,
    series_document,
)
from phibed.sniffer.csi_io import CsiSeries       # noqa: E402
from phibed.sniffer.record import write_json_fixture     # noqa: E402


# (a) presence ───────────────────────────────────────────────────────────
def test_presence_empty_room_is_absent():
    """The empty-room series is present=False (the 802.11bf presence method)."""
    empty = simulate_series(n_people=0, seed=1)
    r = build_readout(empty)
    assert r.present is False
    assert r.people_count == 0
    assert r.presence["method"].startswith("temporal variance")


def test_presence_occupied_room_is_present_with_baseline():
    """The occupied series is present=True against the empty-room baseline."""
    empty = simulate_series(n_people=0, seed=2)
    occ = simulate_series(n_people=2, seed=3)
    r = build_readout(occ, baseline=empty)
    assert r.present is True
    assert r.presence["ratio"] > 1.0
    assert r.presence["baseline_variance"] is not None
    # the empty room against its own baseline is a ~1.0 ratio (no presence)
    r_empty = build_readout(empty, baseline=empty)
    assert r_empty.present is False


def test_presence_absolute_threshold_without_baseline():
    """Without a baseline the declared absolute floor is used (and spoken)."""
    occ = simulate_series(n_people=1, seed=4)
    r = build_readout(occ)
    assert r.present is True
    assert "absolute floor" in r.presence["method"]


# (b) people count ───────────────────────────────────────────────────────
@pytest.mark.parametrize("n_people", [0, 1, 2, 3, 4])
def test_count_matches_within_declared_tolerance(n_people):
    """A known people count -> the estimate is within +/-1 (the declared tol)."""
    s = simulate_series(n_people=n_people, seed=20 + n_people)
    r = build_readout(s)
    assert abs(r.people_count - n_people) <= COUNT_TOLERANCE, (
        n_people, r.people_count, r.count["peaks"])
    assert r.count["tolerance"] == COUNT_TOLERANCE
    # the count is a declared heuristic, and the readout says so
    assert "DECLARED HEURISTIC" in r.declared_bounds["people_count"]


def test_count_peaks_are_the_declared_doppler_components():
    """The count peaks are the declared micro-Doppler components."""
    s = simulate_series(n_people=3, seed=30)
    r = build_readout(s)
    assert len(r.count["peaks"]) == 3
    assert [round(p["freq_hz"], 3) for p in r.count["peaks"]] == [
        0.391, 1.562, 2.734]


# (c) coarse position ────────────────────────────────────────────────────
def test_position_within_declared_decimeter_bounds():
    """A known AoA/range -> the coarse position is within the declared bounds."""
    truth_aoa, truth_range = 30.0, 2.0
    doc = simulate_document(n_people=2, aoa_deg=truth_aoa,
                            range_m=truth_range, seed=40)
    r = build_readout(_doc_to_series(doc))
    aoa = r.coarse_position["aoa_deg"]
    rng = r.coarse_position["range_m"]
    assert aoa is not None and rng is not None
    assert abs(aoa - truth_aoa) <= POSITION_AOA_TOLERANCE_DEG, aoa
    assert abs(rng - truth_range) <= POSITION_RANGE_TOLERANCE_M, rng
    # the combined position tolerance is declared
    assert r.coarse_position["position_tolerance_m"] == POSITION_TOLERANCE_M
    assert r.declared_bounds["coarse_position"].startswith("AoA")


def test_position_aoa_only_needs_two_antennas():
    """A 2-antenna feed resolves the AoA; a single-antenna feed does not."""
    doc2 = simulate_document(n_people=1, aoa_deg=-20.0, range_m=1.5,
                                n_antennas=2, seed=41)
    r2 = build_readout(_doc_to_series(doc2))
    assert r2.coarse_position["aoa_deg"] is not None
    assert abs(r2.coarse_position["aoa_deg"] - (-20.0)) <= POSITION_AOA_TOLERANCE_DEG

    doc1 = simulate_document(n_people=1, aoa_deg=-20.0, range_m=1.5,
                                n_antennas=1, seed=42)
    r1 = build_readout(_doc_to_series(doc1))
    assert r1.coarse_position["aoa_deg"] is None  # spoken, not invented
    assert r1.coarse_position["range_m"] is not None # the RSSI range still works


# (d) the default / the refusals ─────────────────────────────────────────
def test_default_no_feed_is_dropped_with_no_reading():
    """No CSI feed -> DROPPED, reading None, the reason spoken (test (d))."""
    rep = WifiEar().read()
    assert rep.status == DROPPED
    assert rep.reading is None
    assert rep.reason.strip()
    assert check_contract(rep) == []


def test_malformed_feed_is_dropped_not_partial():
    """A malformed CSI feed is DROPPED with the parse error spoken."""
    bad = Path(__file__).resolve().parent / "_bad_csi.json"
    bad.write_text("{not json", encoding="utf-8")
    try:
        rep = WifiEar(csi_source=str(bad)).read()
        assert rep.status == DROPPED
        assert rep.reading is None
        assert "malformed" in rep.reason
    finally:
        bad.unlink(missing_ok=True)


def test_uncertified_feed_is_refused_by_the_allowlist():
    """A foreign/uncertified CSI feed is refused (doc 02 A4/A20)."""
    doc = simulate_document(n_people=1, seed=43)
    doc["certified"] = False
    doc["module"] = "rogue-foreign"
    s = _doc_to_series(doc)
    rep = WifiEar(csi_source=s).read()
    assert rep.status == DROPPED
    assert rep.reading is None
    assert "factory-certified" in rep.reason


# the ingestion + the readout's declared bounds ──────────────────────────
def test_file_ingestion_round_trip(tmp_path):
    """A recorded JSON file is ingested into the ear and read() back."""
    doc = simulate_document(n_people=2, aoa_deg=15.0, range_m=1.2, seed=50)
    p = write_json_fixture(doc, tmp_path / "occupied.json")
    s = load_csi_file(p)
    assert isinstance(s, CsiSeries)
    assert s.n_packets == len(doc["packets"])
    assert s.n_antennas == doc["n_antennas"]
    assert s.certified is True
    rep = WifiEar(csi_source=str(p)).read()
    assert rep.status == LIVE
    assert rep.reading["sniffer"]["people_count"] == 2
    assert rep.reading["occupancy_proxy"] is True
    assert check_contract(rep) == []


def test_recorded_series_ingestion(tmp_path):
    """The recorded t/y series path is ingested (the existing injected form)."""
    s = simulate_series(n_people=2, seed=51)
    p = tmp_path / "series.json"
    p.write_text(json.dumps(series_document(s)), encoding="utf-8")
    rep = WifiEar(csi_source=str(p)).read()
    assert rep.status == LIVE
    assert rep.reading["sniffer"]["people_count"] == 2


def test_readout_carries_the_range_resolution_bound():
    """The range resolution c/2B is reported (20 MHz -> ~7.5 m), not hidden."""
    s = simulate_series(n_people=1, seed=52)
    r = build_readout(s)
    assert abs(r.range_resolution_m - 7.5) <= 0.1
    assert "c/2B" in r.declared_bounds["range_resolution"]
    assert "NO room mesh" in r.declared_bounds["not_provided"]


def test_readout_declares_every_method_and_tolerance():
    """Every readout field carries its declared method + tolerance."""
    s = simulate_series(n_people=2, seed=53)
    d = build_readout(s).to_dict()
    assert d["presence"]["method"]
    assert d["count"]["method"]
    assert d["count"]["tolerance"] == COUNT_TOLERANCE
    assert d["coarse_position"]["method"]
    assert d["coarse_position"]["aoa_tolerance_deg"] == POSITION_AOA_TOLERANCE_DEG
    assert d["coarse_position"]["range_tolerance_m"] == POSITION_RANGE_TOLERANCE_M
    assert d["law189_transport"]["decay_at_1m"] > 0.0
    assert d["meta"]["certified"] is True


def test_a_simulated_fixture_is_labelled_not_a_capture():
    """The synthetic series declares itself [RECORDED] (never a hardware capture)."""
    s = simulate_series(n_people=1, seed=54)
    assert "[RECORDED]" in s.source
    assert s.metadata["synthetic"] is True


def test_reflector_count_is_the_physical_power_delay_profile():
    """A LOS channel has one dominant tap: |ifft(H)|^2, not |irfft(H)|^2.

 ``irfft`` assumes a Hermitian (real-CIR) spectrum; a complex CFR mirrors
 the channel and inflates the count (a LOS link reads 2). The physical
 power delay profile is the magnitude squared of the complex ``ifft``.
 """
    doc = simulate_document(n_people=0, aoa_deg=0.0, range_m=1.0, seed=80)
    r = build_readout(_doc_to_series(doc))
    assert r.reflector_count == 1


# the helper ─────────────────────────────────────────────────────────────
def _doc_to_series(doc: dict) -> CsiSeries:
    """Parse a synthetic document through the real parser (not a shortcut)."""
    from phibed.sniffer import parse_csi_document
    return parse_csi_document(doc, source="[RECORDED] test document")


# the CSV ingestion + the feed ───────────────────────────────────────────
def test_csv_ingestion_parses_but_is_not_certified(tmp_path):
    """A raw CSV sniffer capture parses, but carries no factory certification.

 The CSV format has no module/certified field, so the ear refuses it (the
 allowlist: sensing only on certified modules, doc 02 A20). The parse
 itself is exercised here; the refusal is the honest outcome.
 """
    p = tmp_path / "csi.csv"
    rows = ["timestamp,rssi,ch0_re,ch0_im,ch1_re,ch1_im"]
    for i in range(20):
        rows.append("%g,-45,%f,%f,%f,%f" % (
            i * 0.02, 1.0 + 0.2 * (i % 2), 0.01, 0.9, 0.1))
    p.write_text("\n".join(rows), encoding="utf-8")
    s = load_csi_file(p)
    assert s.n_packets == 20 and s.n_subcarriers == 2
    rep = WifiEar(csi_source=str(p)).read()
    assert rep.status == DROPPED
    assert "factory-certified" in rep.reason


@pytest.mark.parametrize("bad_row", [
    "not-a-time,-45,1.0,0.0,0.9,0.1", # a bad timestamp (ValueError)
    "1.0,-45,1.0",      # a short row (IndexError)
    "0.01,-45,1.0,0.0,0.9,0.1",   # a non-increasing timestamp
])
def test_malformed_csv_raises_format_error_and_is_dropped(tmp_path, bad_row):
    """A malformed CSI CSV raises CsiFormatError, so the ear DROPs it whole.

 The CSV coercion must never leak a bare ValueError/IndexError: the ear
 catches only CsiFormatError, and a leak would error /api/sniffer and
 /api/ears instead of returning a spoken DROPPED (Laws 171/2397).
 """
    p = tmp_path / "bad.csv"
    rows = ["timestamp,rssi,ch0_re,ch0_im,ch1_re,ch1_im"]
    for i in range(8):
        rows.append("%g,-45,1.0,0.0,0.9,0.1" % (i * 0.02))
    rows.append(bad_row)
    p.write_text("\n".join(rows), encoding="utf-8")
    with pytest.raises(CsiFormatError):
        load_csi_file(p)
    rep = WifiEar(csi_source=str(p)).read()
    assert rep.status == DROPPED
    assert rep.reading is None
    assert "malformed" in rep.reason


def test_feed_rereads_the_source(tmp_path):
    """A CsiFeed re-reads the file on every load (a live series)."""
    from phibed.sniffer import CsiFeed
    s = simulate_series(n_people=2, seed=60)
    p = write_json_fixture(series_document(s), tmp_path / "live.json")
    feed = CsiFeed(str(p), label="live")
    assert feed.load().n_packets == s.n_packets
    assert feed.load().n_packets == s.n_packets
    assert feed.describe()["label"] == "live"


def test_env_binding_is_absent_by_default(monkeypatch):
    """No PHIBED_CSI_FILE -> no feed (the honest default)."""
    from phibed.sniffer import feed_from_env
    monkeypatch.delenv("PHIBED_CSI_FILE", raising=False)
    assert feed_from_env() is None
    monkeypatch.setenv("PHIBED_CSI_FILE", "/tmp/does-not-exist.json")
    assert feed_from_env() is not None
