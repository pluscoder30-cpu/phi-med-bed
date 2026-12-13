# phibed/sniffer/tests/test_presence.py
# -*- coding: utf-8 -*-
"""The OCCUPANCY lane — the person-pickup fix, proven end to end.

The fault this locks shut: the live capture rendered the CSI amplitude from
the 1-dB RSSI lane alone — which sits FROZEN on a strong link (measured live
2026-11-22: Rssi = -62 for 120 consecutive polls while Signal ticked
81 <-> 82 and the rates flipped). With a constant amplitude the person lane
downstream read representation jitter only, and a person — ESPECIALLY one
lying still — was structurally invisible, and the ``--baseline`` differencing
was never wired into any session.

The proving tests:

 (a) the CAPTURE REGRESSION: frozen Rssi + ticking Signal% -> the CSI
     amplitude now VARIES (the room's real sub-dB perturbation flows);
 (b) the degenerate parity: Signal absent -> exactly the built rssi-only
     residual (the weights collapse to the Rssi lane);
 (c) the representation is REPLAYABLE (the same observations render the
     same CSI — the seed is the observation, not the wall clock);
 (d) the occupied feed (a rhythmic Signal oscillation in the respiratory
     band) -> PERSON DETECTED + the breathing peak in the declared band;
 (e) the constant feed -> NO OCCUPANCY EVIDENCE (never a made-up person,
     Law 171);
 (f) the step-only feed -> motion events, PERSON DETECTED without a
     breathing claim riding on it;
 (g) the baseline differential: live activity >> empty-room activity ->
     the built presence-ratio threshold passes;
 (h) the CLI surface: ``presence`` seals a receipt; a foreign module is a
     sealed refusal; ``--baseline`` is accepted;
 (i) the END-TO-END person pickup: baseline (flat) vs live (ticking) ->
     ``estimate_echolocation`` with the baseline detects the person the
     old setup never could.

EVERY fixture is [RECORDED] (the controlled observable sequences), never a
hardware capture; the live proof is sealed in the campaign reports.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from phibed.sniffer import live_capture as lc_mod
from phibed.sniffer.csi_io import load_csi
from phibed.sniffer.echolocation import estimate_echolocation
from phibed.sniffer.live_capture import LiveWifiCapture
from phibed.sniffer.presence import (
    BR_HI_HZ,
    BR_LO_HZ,
    SIGNAL_PCT_LSB_DB,
    RSSI_LSB_DB,
    analyze_presence,
)

MODULE = "wifi6e-ap"


# ---------------------------------------------------------------------------
# the fixtures (declared, [RECORDED])
# ---------------------------------------------------------------------------
def _fake_reads(seq):
    """A scripted ``read_adapter``: the sequence of observable dicts."""

    def fake():
        return seq.pop(0) if seq else None

    return fake


def _writes(tmp_path, name, rssi, sigs, dt=0.25, n=None):
    """Write a phibed-csi-v1 feed whose fused amplitude carries the
    observable sequence (the same fusion the live capture performs)."""
    n = n or len(sigs)
    rssi = float(rssi)
    med_r = float(np.median([rssi] * n))
    finite = [s for s in sigs if s is not None]
    med_s = float(np.median(finite)) if finite else None
    w_r = 1.0 / RSSI_LSB_DB ** 2
    w_s = 1.0 / SIGNAL_PCT_LSB_DB ** 2
    packets = []
    for i in range(n):
        s = sigs[i] if i < len(sigs) else sigs[-1]
        dr = rssi - med_r
        if s is None or med_s is None:
            off = float(dr)
        else:
            ds = float(s - med_s)
            off = (w_r * dr + w_s * ds) / (w_r + w_s)
        amp = max(10.0 ** (off / 20.0), 1e-6)
        packets.append({
            "timestamp": round(i * dt, 4),
            "rssi_dbm": rssi,
            "signal_pct": s,
            "rx_mbps": 138,
            "tx_mbps": 206,
            "csi": [[amp, 0.0]] * 8,
        })
    doc = {
        "format": "phibed-csi-v1",
        "module": MODULE,
        "certified": True,
        "channel_hz": 5.805e9,
        "bandwidth_hz": 20e6,
        "n_antennas": 1,
        "n_subcarriers": 8,
        "metadata": {"synthetic": False},
        "packets": packets,
    }
    p = tmp_path / name
    p.write_text(json.dumps(doc), encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# (a) the capture regression: frozen Rssi + ticking Signal% must reach the CSI
# ---------------------------------------------------------------------------
def test_capture_regression_signal_ticks_reach_csi(tmp_path, monkeypatch):
    out = tmp_path / "regression.json"
    seq = []
    for i in range(40):
        # Rssi FROZEN at -62 (the measured AX210 behaviour); Signal tick:
        # 81 for most polls, 82 in a stretched window (the person's sway)
        sig = 82 if 12 <= i < 28 else 81
        seq.append({"rssi_dbm": -62, "signal_pct": sig, "rx_mbps": 138,
                    "tx_mbps": 206, "channel": 161, "band_ghz": 5.0,
                    "channel_hz": 5.805e9, "bssid": "aa:bb:cc:dd:ee:ff",
                    "t": 1000.0 + i * 0.1})
    monkeypatch.setattr(lc_mod, "read_adapter", _fake_reads(list(seq)))
    cap = LiveWifiCapture(out)
    for _ in range(40):
        cap.poll_once()

    amps = np.array([[row[0] for row in pk["csi"]]
                     for pk in cap.packets])
    # THE FAULT LOCKED SHUT: with Rssi frozen the old build rendered
    # amp == 1.0 on every packet (plus jitter); the fused build MOVES.
    assert float(np.std(amps[:, 0])) > 1e-3
    # the early-flat window vs the tick window differ beyond the jitter
    early = float(np.mean(amps[:12, 0]))
    late = float(np.mean(amps[14:26, 0]))
    assert abs(late - early) > 0.01
    # the observables ride the packets (nothing dropped on the floor)
    assert cap.packets[0]["signal_pct"] == 81
    assert cap.packets[15]["signal_pct"] == 82


def test_capture_degenerate_parity_without_signal(tmp_path, monkeypatch):
    """Signal absent everywhere -> EXACTLY the built rssi-only residual."""
    out = tmp_path / "parity.json"
    rs = [-62, -62, -63, -63, -62, -61, -62, -62, -62, -63]
    seq = [{"rssi_dbm": r, "signal_pct": None, "rx_mbps": None,
            "tx_mbps": None, "channel": 161, "band_ghz": 5.0,
            "channel_hz": 5.805e9, "bssid": "aa:bb:cc:dd:ee:ff",
            "t": 2000.0 + i * 0.1} for i, r in enumerate(rs)]
    monkeypatch.setattr(lc_mod, "read_adapter", _fake_reads(list(seq)))
    cap = LiveWifiCapture(out)
    for _ in range(len(rs)):
        cap.poll_once()

    for i, pk in enumerate(cap.packets):
        # the parity reference replicates the capture EXACTLY: the RUNNING
        # median over the samples so far (the built normalisation)
        med = float(np.median(rs[:i + 1]))
        legacy = 10.0 ** ((rs[i] - med) / 20.0) if i > 0 else 1.0
        got = float(np.mean([row[0] for row in pk["csi"]]))
        # the represented amplitude sits ON the legacy value (the tiny
        # declared jitter is the only difference)
        assert abs(got - legacy) < 4.0 * 0.002 + 1e-9


def test_capture_representation_is_replayable(tmp_path, monkeypatch):
    """Same observations -> the same rendered CSI (the seed is the
    observation, never the wall clock)."""

    def run(name):
        out = tmp_path / name
        seq = [{"rssi_dbm": -62, "signal_pct": 82 if i % 7 == 0 else 81,
                "rx_mbps": 155, "tx_mbps": 206, "channel": 161,
                "band_ghz": 5.0, "channel_hz": 5.805e9,
                "bssid": "aa:bb:cc:dd:ee:ff", "t": 3000.0 + i * 0.1}
               for i in range(12)]
        monkeypatch.setattr(lc_mod, "read_adapter", _fake_reads(list(seq)))
        cap = LiveWifiCapture(out)
        for _ in range(12):
            cap.poll_once()
        return cap.packets

    a = run("one.json")
    b = run("two.json")
    assert [pk["csi"] for pk in a] == [pk["csi"] for pk in b]


# ---------------------------------------------------------------------------
# (d)-(g) the occupancy verdicts
# ---------------------------------------------------------------------------
def _pk(t, rssi, sig, rx=138, tx=206):
    return {"timestamp": round(t, 4), "rssi_dbm": rssi, "signal_pct": sig,
            "rx_mbps": rx, "tx_mbps": tx}


def test_occupied_feed_person_detected_and_breathing_in_band():
    # 120 s @ 0.25 s: a resting respiratory rhythm on the Signal lane
    # (0.25 Hz, ~1.5 dB swing), Rssi parked (the measured regime)
    dt, n, f0 = 0.25, 480, 0.25
    pkts = []
    for i in range(n):
        t = i * dt
        sig = int(round(81.5 + 1.5 * math.sin(2.0 * math.pi * f0 * t)))
        pkts.append(_pk(t, -62, sig))
    res = analyze_presence(pkts, seed=2026)
    assert res["occupancy"] == "PERSON DETECTED"
    assert res["signal_lane_present"] is True
    br = res["breathing"]
    assert br["analyzed"] is True
    assert br["detected"] is True
    assert BR_LO_HZ <= br["freq_hz"] <= BR_HI_HZ
    assert br["confidence"] >= 0.95


def test_constant_feed_no_occupancy_evidence():
    dt, n = 0.25, 480
    pkts = [_pk(i * dt, -62, 81) for i in range(n)]
    res = analyze_presence(pkts, seed=7)
    assert res["occupancy"] == "NO OCCUPANCY EVIDENCE"
    assert res["n_motion_events"] == 0
    assert res["breathing"]["detected"] is False
    # never a made-up person (Law 171): the grade says REAL, the verdict
    # says no evidence — both honest
    assert res["grade"].startswith("[REAL]")


def test_step_only_feed_motion_events_person_detected():
    dt, n = 0.25, 480
    rng = np.random.default_rng(11)
    base = 81.0
    pkts = []
    level_steps = {60: 0.8, 180: -0.7, 320: 0.5}
    drift = 0.0
    for i in range(n):
        if i in level_steps:
            base += level_steps[i]
        drift += float(rng.normal(0.0, 0.05))
        drift -= 0.02 * drift
        pkts.append(_pk(i * dt, -62, int(round(base + drift))))
    res = analyze_presence(pkts, seed=3)
    assert res["n_motion_events"] >= 1
    assert res["occupancy"] == "PERSON DETECTED"


def test_baseline_differential_ratio_passes():
    dt, n = 0.25, 480
    rng = np.random.default_rng(5)
    # the percent integers: the empty room FLUTTERS within one percent
    # step; the occupant pushes the spread across several steps
    base = [_pk(i * dt, -62, 81 + int(rng.integers(0, 2)))
            for i in range(n)]
    live = [_pk(i * dt, -62, 82 + int(rng.integers(0, 4)))
            for i in range(n)]
    res = analyze_presence(live, baseline_packets=base, seed=17)
    diff = res["baseline_differential"]
    assert diff is not None
    assert diff["ratio_threshold"] == 2.0
    assert diff["ratio_pass"] is True
    assert res["occupancy"] == "PERSON DETECTED"


def test_baseline_differential_sparse_transitions_event_rate():
    """Long flat stretches with sparse steps: the median-std statistic's
    denominator reads 0 (that stat is ABSENT, spoken) — the EVENT-RATE
    statistic carries the differential instead."""
    dt, n = 0.25, 480
    base = [_pk(i * dt, -62, 81) for i in range(n)]
    base[100] = _pk(100 * dt, -62, 84)     # one isolated step -> one event
    live = [_pk(i * dt, -62, 81) for i in range(n)]
    for k in (40, 120, 200, 280):          # four isolated steps -> four
        live[k] = _pk(k * dt, -62, 84)
    res = analyze_presence(live, baseline_packets=base, seed=9)
    diff = res["baseline_differential"]
    names = {s["stat"]: s for s in diff["stats"]}
    assert names["window_std_median_db"]["absent"] is True
    er = names["event_rate_per_min"]
    assert er["pass"] is True
    assert er["ratio"] >= 2.0
    assert diff["ratio_pass"] is True
    assert res["occupancy"] == "PERSON DETECTED"


def test_insufficient_feed_spoken_absent():
    res = analyze_presence([_pk(0.0, -62, 81), _pk(0.25, -62, 81)])
    assert res["occupancy"] == "INSUFFICIENT FEED"
    assert res["grade"] == "ABSENT"


# ---------------------------------------------------------------------------
# (h) the CLI surface
# ---------------------------------------------------------------------------
def _cli_fixture(tmp_path):
    from phibed.cli import PhibedCLI
    base = _writes(tmp_path, "base_feed.json", -62,
                   [81] * 24)
    live = _writes(tmp_path, "live_feed.json", -62,
                   [82 if i % 4 < 2 else 81 for i in range(24)])
    foreign = tmp_path / "foreign.json"
    doc = {
        "format": "phibed-csi-v1", "module": "foreign-esp32",
        "certified": True, "channel_hz": 5.805e9, "bandwidth_hz": 20e6,
        "n_antennas": 1, "n_subcarriers": 8,
        "packets": [{"timestamp": float(i), "rssi_dbm": -62.0,
                     "csi": [[1.0, 0.0]] * 8} for i in range(16)],
    }
    foreign.write_text(json.dumps(doc), encoding="utf-8")
    return PhibedCLI(), base, live, foreign


def test_cli_presence_receipt_and_verdict(tmp_path):
    cli, base, live, foreign = _cli_fixture(tmp_path)
    r = cli.command(["presence", "--source", str(live)])
    assert r["command"] == "presence"
    assert r["presence"] is not None
    assert r["presence"]["n_samples"] == 24
    assert r["receipt"]["seq"] > 0
    # with the baseline accepted
    rb = cli.command(["presence", "--source", str(live),
                      "--baseline", str(base)])
    assert rb["presence"]["baseline_differential"] is not None


def test_cli_presence_foreign_module_sealed_refusal(tmp_path):
    cli, _base, _live, foreign = _cli_fixture(tmp_path)
    r = cli.command(["presence", "--source", str(foreign)])
    assert r["presence"] is None
    code = ((r.get("refusal") or {}).get("report") or {}).get(
        "refusal", {}).get("code", "")
    assert code == "R2_PRESENCE_UNCERTIFIED_FEED_REFUSED"
    assert r["receipt"]["seq"] > 0


def test_cli_presence_in_command_surface(tmp_path):
    cli, *_ = _cli_fixture(tmp_path)
    assert "presence" in cli.COMMANDS
    help_rsp = cli.command(["help"])
    assert "presence" in help_rsp["commands"]


# ---------------------------------------------------------------------------
# (i) the END-TO-END person pickup (the old setup never saw this person)
# ---------------------------------------------------------------------------
def test_end_to_end_people_with_baseline_detects_static_person(tmp_path):
    """Baseline flat / live ticking -> the echolocation lane detects the
    person; without the baseline the OLD session pattern saw nobody."""
    live = _writes(tmp_path, "e2e_live.json", -62,
                   [82 if 40 <= i < 200 else 81 for i in range(240)],
                   dt=0.25, n=240)
    base = _writes(tmp_path, "e2e_base.json", -62, [81] * 240,
                   dt=0.25, n=240)
    s_live = load_csi(live)
    s_base = load_csi(base)
    echo = estimate_echolocation(s_live, s_base)
    assert echo["detected"]["count"] >= 1
    src = echo["detected"]["sources"][0]
    assert (src["kind"] == "static-deviation"
            or src["carrier_freq_hz"] is not None)
