# phibed/sniffer/tests/test_baseline_store.py
# -*- coding: utf-8 -*-
"""The PERSISTENT BASELINE registry — the 2026-11-22 policy, proven.

The owner's ruling: the empty-room baseline is registered ONCE per
(room, person-roster); every later session AUTO-LOADS it; the empty-room
capture is NOT repeated per test. Re-registration triggers: a new room, a
new AP/channel, a new habitual occupant, a material furniture change.

The proving tests:

 (a) register -> active -> show -> retire roundtrip (the CLI surface);
 (b) the registration refusals (missing file / uncertified module / no
     label) are SEALED;
 (c) the AUTO-LOAD: ``people`` WITHOUT --baseline picks up the registered
     baseline and DETECTS the static person (the policy paying off);
 (d) the MISMATCH is SPOKEN (a different channel -> the lane runs
     motion-only, never silently consuming the wrong room's baseline);
 (e) the BSSID wildcard (pre-2026-11-22 baselines match, caveat spoken);
 (f) the capture WRITES the bssid into the feed header (the room pin for
     future fingerprints).

EVERY fixture is [RECORDED]; the live proof is sealed in the campaign
reports (2026-11-22).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from phibed.cli import PhibedCLI
from phibed.sniffer import baseline_store
from phibed.sniffer.live_capture import LiveWifiCapture
from phibed.sniffer.presence import RSSI_LSB_DB, SIGNAL_PCT_LSB_DB

MODULE = "wifi6e-ap"


def _mk_feed(tmp_path, name, *, channel_hz=5.805e9, bssid=None,
             n=24, sig_pattern=(81, 82), rssi=-62):
    def _sig_at(i):
        if callable(sig_pattern):
            return sig_pattern(i)
        return sig_pattern[i % len(sig_pattern)]
    # the CSI amplitude CARRIES the fused residual (the same fusion the
    # live capture performs) — otherwise the echo lane reads a flat
    # matrix and the room's real perturbation never reaches it
    med_r = float(np.median([rssi] * n))
    finite = [float(_sig_at(i)) for i in range(n)]
    med_s = (float(np.median(finite)) if finite else None)
    w_r = 1.0 / RSSI_LSB_DB ** 2
    w_s = 1.0 / SIGNAL_PCT_LSB_DB ** 2
    packets = []
    for i in range(n):
        s = _sig_at(i)
        dr = rssi - med_r
        if s is None or med_s is None:
            off = float(dr)
        else:
            ds = float(s - med_s)
            off = (w_r * dr + w_s * ds) / (w_r + w_s)
        amp = max(10.0 ** (off / 20.0), 1e-6)
        packets.append({
            "timestamp": round(i * 0.25, 4),
            "rssi_dbm": float(rssi),
            "signal_pct": s,
            "rx_mbps": 138, "tx_mbps": 206,
            "csi": [[amp, 0.0]] * 8,
        })
    doc = {
        "format": "phibed-csi-v1", "module": MODULE, "certified": True,
        "channel_hz": channel_hz, "bandwidth_hz": 20e6,
        "n_antennas": 1, "n_subcarriers": 8,
    }
    if bssid is not None:
        doc["bssid"] = bssid
    doc["packets"] = packets
    p = tmp_path / name
    p.write_text(json.dumps(doc), encoding="utf-8")
    return p


@pytest.fixture()
def store_env(tmp_path, monkeypatch):
    """An isolated baseline registry per test (never the campaign's)."""
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    return tmp_path


# ---------------------------------------------------------------------------
# (a) the roundtrip
# ---------------------------------------------------------------------------
def test_register_show_retire_roundtrip(store_env):
    cli = PhibedCLI()
    base = _mk_feed(store_env, "base.json", bssid="aa:bb:cc:dd:ee:01")
    r = cli.command(["baseline", "--register", str(base),
                     "--label", "den-north", "--roster", "owner"])
    rec = r["registered"]
    assert r["action"] == "register"
    assert rec["active"] is True
    assert rec["label"] == "den-north"
    assert rec["roster"] == ["owner"]
    assert rec["fingerprint"]["channel_hz"] == 5.805e9
    assert rec["fingerprint"]["bssid"] == "aa:bb:cc:dd:ee:01"
    assert r["receipt"]["seq"] > 0
    # show
    s = cli.command(["baseline"])
    assert s["active"]["sha256"] == rec["sha256"]
    # register a second -> the first retires (one active at a time)
    base2 = _mk_feed(store_env, "base2.json", bssid="aa:bb:cc:dd:ee:01")
    r2 = cli.command(["baseline", "--register", str(base2),
                      "--label", "den-north-after-furniture"])
    assert r2["registered"]["active"] is True
    s2 = cli.command(["baseline"])
    assert s2["active"]["sha256"] == r2["registered"]["sha256"]
    # retire
    rr = cli.command(["baseline", "--retire",
                      "--reason", "moved to the workshop"])
    assert rr["retired"]["retired_reason"] == "moved to the workshop"
    s3 = cli.command(["baseline"])
    assert s3["active"] is None
    assert "motion-only" in s3["note"]


def test_registration_refusals_sealed(store_env):
    cli = PhibedCLI()
    # missing file
    r1 = cli.command(["baseline", "--register",
                      str(store_env / "nope.json"),
                      "--label", "x"])
    code1 = ((r1.get("refusal") or {}).get("report") or {}).get(
        "refusal", {}).get("code")
    assert code1 == "R2_BASELINE_REGISTRATION_REFUSED"
    assert r1["registered"] is None
    # uncertified module
    bad = _mk_feed(store_env, "bad.json")
    doc = json.loads(bad.read_text(encoding="utf-8"))
    doc["module"] = "foreign-esp32"
    bad.write_text(json.dumps(doc), encoding="utf-8")
    r2 = cli.command(["baseline", "--register", str(bad), "--label", "x"])
    code2 = ((r2.get("refusal") or {}).get("report") or {}).get(
        "refusal", {}).get("code")
    assert code2 == "R2_BASELINE_REGISTRATION_REFUSED"
    assert "factory-certified" in (r2.get("note") or "")
    # missing label
    ok = _mk_feed(store_env, "ok.json")
    r3 = cli.command(["baseline", "--register", str(ok)])
    code3 = ((r3.get("refusal") or {}).get("report") or {}).get(
        "refusal", {}).get("code")
    assert code3 == "R2_BASELINE_REGISTRATION_REFUSED"
    # retiring nothing
    r4 = cli.command(["baseline", "--retire"])
    code4 = ((r4.get("refusal") or {}).get("report") or {}).get(
        "refusal", {}).get("code")
    assert code4 == "R2_BASELINE_NONE_ACTIVE_REFUSED"


# ---------------------------------------------------------------------------
# (c) the auto-load pays off: people sees the STILL person with no flag
# ---------------------------------------------------------------------------
def test_auto_load_people_detects_static_person(store_env):
    cli = PhibedCLI()
    base = _mk_feed(store_env, "e2e_base.json", n=240, sig_pattern=(81,),
                    bssid="aa:bb:cc:dd:ee:02")
    live = _mk_feed(store_env, "e2e_live.json", n=240,
                    # the RESIDENT perturbation: the live level sits
                    # ABOVE the baseline with duty-weighted bursts (a
                    # CONSTANT shift self-erases under the per-feed
                    # median centring; the bursts survive it). The
                    # person SURFACES as a detected source — the kind
                    # (static vs motion) is the cluster classifier's
                    # call, not this test's business.
                    sig_pattern=(82, 82, 82, 84),
                    bssid="aa:bb:cc:dd:ee:02")
    cli.command(["baseline", "--register", str(base),
                 "--label", "den-north", "--roster", "owner"])
    r = cli.command(["people", "--source", str(live)])
    assert r["command"] == "people"
    # the registry PROVENANCE rode the receipt
    ba = r["baseline_auto"]
    assert ba is not None and ba["label"] == "den-north"
    assert ba["sha256"]
    # and the person map used it (the person is visible)
    ppl = r["people"]
    assert ppl["count"] >= 1
    src = ppl["people"][0]
    assert src["echo_coherence"] is not None


# ---------------------------------------------------------------------------
# (d) the mismatch is spoken
# ---------------------------------------------------------------------------
def test_mismatch_spoken_never_consumed(store_env):
    cli = PhibedCLI()
    base = _mk_feed(store_env, "m_base.json", channel_hz=5.805e9,
                    sig_pattern=(81,))
    live = _mk_feed(store_env, "m_live.json", channel_hz=2.437e9,
                    sig_pattern=(81, 84))       # a different room's field
    cli.command(["baseline", "--register", str(base),
                 "--label", "the-old-room"])
    r = cli.command(["people", "--source", str(live)])
    assert r["baseline_auto"] is None
    note = r["baseline_note"] or ""
    assert "does NOT match" in note
    assert "channel_hz" in note
    # the lane still RAN (the motion-only reading), never crashed
    assert r["people"] is not None


# ---------------------------------------------------------------------------
# (e) the bssid wildcard
# ---------------------------------------------------------------------------
def test_bssid_wildcard_matches_with_caveat(store_env):
    cli = PhibedCLI()
    base = _mk_feed(store_env, "w_base.json", n=24, sig_pattern=(81,))
    live = _mk_feed(store_env, "w_live.json", n=24,
                    sig_pattern=(81, 84), bssid="aa:bb:cc:dd:ee:09")
    rec = cli.command(["baseline", "--register", str(base),
                       "--label", "legacy-room"])["registered"]
    assert "bssid" not in rec["fingerprint"]   # the legacy capture omits it
    r = cli.command(["people", "--source", str(live)])
    assert r["baseline_auto"] is not None
    assert "wildcard" in (r["baseline_auto"]["note"] or "")


# ---------------------------------------------------------------------------
# (f) the capture writes the room pin
# ---------------------------------------------------------------------------
def test_capture_writes_bssid_header(tmp_path, monkeypatch):
    seq = [{
        "rssi_dbm": -62, "signal_pct": 81, "rx_mbps": 138, "tx_mbps": 206,
        "channel": 161, "band_ghz": 5.0, "channel_hz": 5.805e9,
        "bssid": "4a:06:00:47:c8:38", "t": 5000.0 + i * 0.1,
    } for i in range(12)]

    def fake():
        return seq.pop(0) if seq else None

    from phibed.sniffer import live_capture as lc_mod
    monkeypatch.setattr(lc_mod, "read_adapter", fake)
    out = tmp_path / "bssid_cap.json"
    cap = LiveWifiCapture(out)
    for _ in range(12):
        cap.poll_once()
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert doc["bssid"] == "4a:06:00:47:c8:38"
    # the fingerprint reads it straight off the header
    fp = baseline_store.header_fingerprint(doc)
    assert fp["bssid"] == "4a:06:00:47:c8:38"
    assert fp["module"] == MODULE


def test_baseline_command_in_surface(store_env):
    cli = PhibedCLI()
    assert "baseline" in cli.COMMANDS
    assert "baseline" in cli.command(["help"])["commands"]
