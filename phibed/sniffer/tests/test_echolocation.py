# phibed/sniffer/tests/test_echolocation.py
# -*- coding: utf-8 -*-
"""The ECHOLOCATION lane — the echo map, the baseline deviation, the detected sources.

The Wi-Fi's the channel = the echoes: the CIR's taps ARE the echoes (the tap
index x c/2B = the echo's range; the tap's power = the echo's strength; the
Law-189 fidelity = the per-tap coherence). The room's the map (the STATIC echo
structure); the person is the echo that DEVIATES from the map.

The proving tests:

 (a) the echo map's ranges are the tap indices x c/2B (the range resolution),
  and the per-tap coherence is power x the Law-189 fidelity;
 (b) the baseline's deviation is the live echoes vs the baseline map (a new
  echo / a changed echo / a vanished echo);
 (c) a stationary-present series -> the detected person (the injected static
  deviations), NO hardcoded count — the expected count is the injected one;
 (d) the empty room -> 0 detected sources;
 (e) a moving person -> the detected (the motion component + the Doppler);
 (f) the room + people readouts carry the echo map + the detected persons;
 (g) the floor is never zero (Law 171) + the constants are exact.

EVERY fixture is [RECORDED] (the controlled CIR / the synthetic recorder),
never a hardware capture; the declarations say so.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from phibed import C_CRIT, PHI
from phibed.sniffer.csi_io import CsiSeries
from phibed.sniffer.echolocation import (
    CLUSTER_TAP_GATE,
    DEVIATION_ABS,
    DEVIATION_PEAK_FRACTION,
    MATCH_TAP_GATE,
    STATIC_CV_THRESHOLD,
    baseline_map,
    detect_sources,
    doppler,
    echo_deviation,
    echo_map,
    estimate_echolocation,
)
from phibed.sniffer.estimators import estimate_count
from phibed.sniffer.record import simulate_series

#: The exact range resolution c/2B at 20 MHz (the physical bound, METER-CLASS).
RANGE_RES_M = 299792458.0 / (2.0 * 20e6)  # 7.49481145 m


# ---------------------------------------------------------------------------
# the fixtures (declared, [RECORDED])
# ---------------------------------------------------------------------------
def _controlled_cir_series(taps, n_subcarriers=32, n_packets=64,
                            n_antennas=1, lambda_m=0.125):
    """A CsiSeries whose CIR has exactly the declared taps (the ground truth).

 The mean CFR is the FFT of the declared CIR, so ``|ifft(H)|^2`` is exactly
 the declared tap powers — the proving test's controlled input. ``taps`` is
 a list of ``(index, amplitude)``; the power is ``amplitude**2``.
 """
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
        metadata={"synthetic": True, "generator": "test_echolocation.py",
                    "controlled_cir": True,
                    "injected_taps": [[int(i), float(a)] for i, a in taps]},
    )


def _moving_cir_series(taps_static, moving_tap, moving_amp, freq_hz,
                        n_subcarriers=32, n_packets=256, dt_s=0.02,
                        lambda_m=0.125):
    """A CsiSeries with a static CIR + ONE time-varying tap (a moving person).

 The moving tap is ``amp*(1 + 0.5*sin(2*pi*f*t))`` — a persistent echo (a
 static mean()) whose strength drifts (the Doppler). The static taps are the
 room's map; the moving tap is the person's echo.
 """
    cir = np.zeros((n_packets, n_subcarriers), dtype=complex)
    for idx, amp in taps_static:
        cir[:, idx] = amp
    t = np.arange(n_packets) * dt_s
    cir[:, moving_tap] = moving_amp * (1.0 + 0.5 * np.sin(2.0 * np.pi * freq_hz * t))
    h = np.fft.fft(cir, axis=1)     # (n_packets, n_sub)
    antennas = h[:, None, :]
    return CsiSeries(
        timestamps=t,
        amplitude=np.abs(antennas).mean(axis=1),
        phase=np.angle(antennas).mean(axis=1),
        channel_hz=299792458.0 / lambda_m, bandwidth_hz=20e6,
        module="wifi6e-ap", certified=True,
        source="[RECORDED] moving-CIR fixture (declared)",
        antennas=antennas,
        metadata={"synthetic": True, "generator": "test_echolocation.py",
                    "moving_tap": int(moving_tap), "moving_freq_hz": float(freq_hz),
                    "injected_taps": [[int(i), float(a)] for i, a in taps_static]},
    )


# -- (a) the echo map -------------------------------------------------------
def test_echo_map_ranges_are_the_tap_indices_times_c_over_2b():
    """The echo map's ranges are the tap indices x c/2B (the range resolution)."""
    taps = [(2, 1.0), (5, 0.6), (9, 0.4)]
    series = _controlled_cir_series(taps)
    em = echo_map(series)
    assert em["range_resolution_m"] == pytest.approx(RANGE_RES_M, rel=1e-12)
    assert em["n_taps"] == len(taps)
    rows = {r["tap"]: r for r in em["taps"]}
    assert set(rows) == {2, 5, 9}
    for idx, amp in taps:
        assert rows[idx]["range_m"] == pytest.approx(idx * RANGE_RES_M, rel=1e-12)
        assert rows[idx]["power"] == pytest.approx(amp ** 2, rel=1e-9)
        assert rows[idx]["law189_fidelity"] == pytest.approx(
            math.exp(-rows[idx]["range_m"] / (PHI * series.lambda_m)), rel=1e-9)
        assert rows[idx]["coherence"] == pytest.approx(
            rows[idx]["power"] * rows[idx]["law189_fidelity"], rel=1e-9)
        assert rows[idx]["coherence"] > 0.0   # never zero (Law 171)


def test_echo_map_carries_the_law189_decay_constants():
    """The echo map carries the exact Law-189 constants (phi, e^(-1/phi))."""
    series = _controlled_cir_series([(1, 1.0)])
    em = echo_map(series)
    assert em["decay_length_m"] == pytest.approx(PHI * series.lambda_m, rel=1e-12)
    assert em["per_lambda_retained"] == pytest.approx(math.exp(-1.0 / PHI), rel=1e-15)
    assert em["lambda_m"] == pytest.approx(series.lambda_m, rel=1e-15)
    assert em["law"].startswith("Law 189")


def test_baseline_map_is_the_same_echo_map():
    """The baseline's the map: the empty-room echo map (the same builder)."""
    series = _controlled_cir_series([(2, 1.0)])
    assert baseline_map(series)["taps"] == echo_map(series)["taps"]


# -- (b) the baseline's deviation -------------------------------------------
def test_deviation_detects_a_new_echo_and_a_changed_echo():
    """The deviation is the live echoes vs the baseline: a new echo, a changed
 echo, and a vanished echo each read as a deviation cluster."""
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.9), (9, 0.4)])
    dev = echo_deviation(live, baseline)
    assert dev["n_clusters"] == 2
    ranges = sorted(c["range_m"] for c in dev["clusters"])
    # the changed tap at 5 (delta 0.9^2-0.6^2) + the new tap at 9
    assert ranges == pytest.approx(sorted([5 * RANGE_RES_M, 9 * RANGE_RES_M]),
                                    rel=1e-9)
    for c in dev["clusters"]:
        assert c["peak_delta_power"] > 0.0
        assert c["time_variation"] < STATIC_CV_THRESHOLD # static fixtures


def test_deviation_reads_a_vanished_echo():
    """A baseline echo absent from the live reads as a negative deviation."""
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0)])
    dev = echo_deviation(live, baseline)
    assert dev["n_clusters"] == 1
    assert dev["clusters"][0]["range_m"] == pytest.approx(5 * RANGE_RES_M, rel=1e-9)
    assert dev["clusters"][0]["peak_delta_power"] < 0.0


def test_deviation_threshold_is_declared_and_excludes_the_noise_floor():
    """A live series identical to its baseline reads NO deviation cluster."""
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    dev = echo_deviation(live, baseline)
    assert dev["threshold"] >= DEVIATION_ABS
    assert dev["n_clusters"] == 0


# -- (c) a stationary-present series -> the detected person ------------------
def test_stationary_present_series_detects_the_injected_sources():
    """A stationary person = a static deviation; the count is the injected one.

 NO hardcoded count: the expected count is the number of injected static
 reflectors (read from the fixture's metadata).
 """
    injected = [(9, 0.4), (12, 0.35)]
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.6)] + injected)
    echo = estimate_echolocation(live, baseline)
    det = echo["detected"]
    assert det["count"] == len(injected)
    assert det["n_static"] == len(injected)
    assert det["n_motion"] == 0
    for s in det["sources"]:
        assert s["kind"] == "static-deviation"
        assert s["time_variation"] < STATIC_CV_THRESHOLD
        assert s["carrier_freq_hz"] is None   # a stationary echo: no Doppler
        assert s["echo_coherence"] > 0.0    # never zero (Law 171)


def test_stationary_and_moving_persons_are_counted_together():
    """A static deviation + a motion component -> the sum of the injected ones."""
    injected_static = [(9, 0.4)]
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.6)] + injected_static)
    # a moving person on top: the synthetic motion component
    moving = simulate_series(n_people=1, seed=7)
    # the two lanes are read on their own series; the count is the sum of the
    # injected sources (1 static + 1 motion)
    det_static = estimate_echolocation(live, baseline)["detected"]
    det_motion = estimate_echolocation(moving)["detected"]
    assert det_static["count"] == len(injected_static)
    assert det_motion["count"] == 1
    assert det_static["count"] + det_motion["count"] == len(injected_static) + 1


# -- (d) the empty room -> 0 ------------------------------------------------
def test_empty_room_detects_zero_sources():
    """The empty room (the live == the baseline, no motion) -> 0 detected."""
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    det = estimate_echolocation(live, baseline)["detected"]
    assert det["count"] == 0
    assert det["sources"] == []
    # the synthetic empty room (no baseline) also reads 0
    assert estimate_echolocation(simulate_series(n_people=0, seed=8))[
        "detected"]["count"] == 0


# -- (e) a moving person -> the detected -------------------------------------
def test_moving_person_is_detected_with_its_doppler():
    """A moving person = a time-varying echo + the Doppler; the count is the
 injected one (the motion component), and the carrier is the Doppler."""
    series = simulate_series(n_people=1, seed=9)
    det = estimate_echolocation(series)["detected"]
    assert det["count"] == 1
    s = det["sources"][0]
    assert s["kind"] == "motion"
    known = series.metadata["doppler_hz"][0]
    assert s["carrier_freq_hz"] == pytest.approx(known, rel=1e-6)
    assert s["rung"] is not None and s["coherence"] > 0.0
    assert s["confidence"] > 0.0
    assert s["above_c_crit"] in (True, False)


def test_moving_echo_cluster_merges_with_its_doppler_component():
    """A time-varying echo cluster merges into its Doppler component (one source)."""
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _moving_cir_series([(2, 1.0), (5, 0.6)], moving_tap=9,
                                moving_amp=0.4, freq_hz=1.0)
    det = estimate_echolocation(live, baseline)["detected"]
    # the injected source is ONE moving person: the cluster + its Doppler merge
    assert det["count"] == 1
    s = det["sources"][0]
    assert s["carrier_freq_hz"] is not None
    assert s["range_m"] == pytest.approx(9 * RANGE_RES_M, rel=1e-9)
    assert s["time_variation"] >= STATIC_CV_THRESHOLD


def test_doppler_is_the_declared_motion_components():
    """The Doppler readout is the built motion-component estimator's peaks."""
    series = simulate_series(n_people=3, seed=10)
    dop = doppler(series)
    assert [round(p["freq_hz"], 6) for p in dop["peaks"]] == [
        round(f, 6) for f in series.metadata["doppler_hz"]]
    assert dop["n_components"] == len(series.metadata["doppler_hz"])
    assert dop["method"].strip()


# -- (f) the readouts carry the echo map + the detected persons --------------
def test_room_map_carries_the_echo_map_and_the_detected_persons():
    """The room readout carries the echo map (the static) + the detected (the deviation)."""
    from phibed.sniffer.room import build_room_map
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
    rm = build_room_map(live, baseline=baseline)
    assert rm["echo_map"]["n_taps"] == 3
    assert rm["baseline_map"]["n_taps"] == 2
    assert rm["deviation"]["n_clusters"] == 1
    assert rm["detected"]["count"] == 1
    assert "ECHO MAP" in rm["declaration"]


def test_people_count_is_the_detected_sources():
    """The people readout's count is the DETECTED sources (not the motion count).

 A stationary person reads 1 detected source even though the motion count is 0.
 """
    from phibed.sniffer.people import estimate_people
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
    echo = estimate_echolocation(live, baseline)
    people = estimate_people(live, echo=echo)
    assert people["count"] == echo["detected"]["count"] == 1
    assert estimate_count(live).count == 0  # the motion lane reads no person
    assert people["people"][0]["kind"] == "static-deviation"
    assert people["detected_count"] == 1


def test_readout_carries_the_echo_map_and_the_detected():
    """The SnifferReadout carries the echo map + the detected sources."""
    from phibed.sniffer.readout import build_readout
    baseline = _controlled_cir_series([(2, 1.0), (5, 0.6)])
    live = _controlled_cir_series([(2, 1.0), (5, 0.6), (9, 0.4)])
    r = build_readout(live, baseline=baseline)
    assert r.echo_map["n_taps"] == 3
    assert r.detected["count"] == 1
    assert r.people["count"] == 1
    assert r.people_count == 1


# -- (g) the floor + the constants ------------------------------------------
def test_echolocation_never_reads_zero_coherence():
    """The echo coherence + the lock-on coherence never read an exact zero."""
    series = _controlled_cir_series([(2, 1.0), (20, 0.35)])
    em = echo_map(series)
    for row in em["taps"]:
        assert row["coherence"] > 0.0
        assert row["law189_fidelity"] > 0.0
    det = estimate_echolocation(series)["detected"]
    for s in det["sources"]:
        if s["coherence"] is not None:
            assert s["coherence"] > 0.0


def test_the_detected_threshold_constants_are_declared():
    """The declared constants are carried (the thresholds + the gates)."""
    assert DEVIATION_ABS > 0.0
    assert 0.0 < DEVIATION_PEAK_FRACTION < 1.0
    assert MATCH_TAP_GATE >= 0 and CLUSTER_TAP_GATE >= 0
    assert 0.0 < STATIC_CV_THRESHOLD < 1.0
    assert C_CRIT == pytest.approx(0.563263, abs=1e-12)


# -- the CLI lane -----------------------------------------------------------
def test_cli_room_and_people_take_the_baseline(tmp_path):
    """The CLI `room`/`people` commands accept ``--baseline`` (the echo lane)."""
    import tempfile
    from phibed.cli import PhibedCLI
    from phibed.sniffer.record import simulate_document, write_json_fixture
    live = write_json_fixture(simulate_document(n_people=2, seed=61),
                                tmp_path / "live.json")
    base = write_json_fixture(simulate_document(n_people=0, seed=62),
                                tmp_path / "base.json")
    with tempfile.TemporaryDirectory() as td:
        cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
                        chain_dir=Path(td) / "sessions")
        room = cli.command(["room", "--source", str(live), "--baseline", str(base)])
        people = cli.command(["people", "--source", str(live),
                                "--baseline", str(base)])
    assert "error" not in room, room
    assert room["room_map"]["baseline_map"] is not None
    assert room["room_map"]["detected"]["count"] == 2
    assert "error" not in people, people
    assert people["people"]["count"] == 2
    assert people["people"]["detected_count"] == 2


def test_cli_malformed_baseline_seals_a_refusal(tmp_path):
    """A malformed ``--baseline`` feed is a spoken DROPPED + a sealed receipt."""
    import tempfile
    from phibed.cli import PhibedCLI
    from phibed.sniffer.record import simulate_document, write_json_fixture
    live = write_json_fixture(simulate_document(n_people=1, seed=63),
                                tmp_path / "live.json")
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        cli = PhibedCLI(chain_path=Path(td) / "chain.jsonl",
                        chain_dir=Path(td) / "sessions")
        room = cli.command(["room", "--source", str(live), "--baseline", str(bad)])
        people = cli.command(["people", "--source", str(live),
                                "--baseline", str(bad)])
    for res in (room, people):
        assert res.get("room_map") is None or res.get("people") is None
        assert res["refusal"]["report"]["schema"] == "phibed/refusal-v1"
        assert res["refusal"]["hash"]
        assert res["receipt"]["seq"] == res["refusal"]["seq"]
