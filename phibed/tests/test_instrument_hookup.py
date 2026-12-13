# phibed/tests/test_instrument_hookup.py
# -*- coding: utf-8 -*-
"""THE INSTRUMENT HOOKUP — the live wifi lane and the nanobot dispatch.

The owner's ruling (2026-11-22): the nanobots and the live capture must
COMMUNICATE — the nanobot dispatch receipts STAMP the room's live sense
(the presence occupancy + the people map), and the release-gate feed table
names the live_wifi sense. The chain carries the coupling; nobody keeps it
in their head.

The proving tests:

 (a) the live_wifi sense is a RECOGNIZED instrument (the release gate's
     feed table + the INSTRUMENTS tuple; techniques guard/escort);
 (b) the dispatch receipts STAMP the sense: presence first, then
     ``nanobots`` / ``treatments`` / ``nanoweaver`` / ``heal`` each carry
     the [REAL] snapshot with the live verdicts inside;
 (c) the ABSENCE is spoken: a fresh session with no live lane ran reads
     ``{"absent": ...}`` — never an invented reading (Law 171).

EVERY fixture is [RECORDED] (the controlled feeds); the live proof is the
campaign's sealed run.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from phibed.cli import PhibedCLI
from phibed.symbiosis import INSTRUMENTS, INSTRUMENT_FEED

MODULE = "wifi6e-ap"


def _mk_feed(tmp_path, name, *, n=48, sig_cycle=(81, 81, 81, 82, 84, 82)):
    packets = [{
        "timestamp": round(i * 0.25, 4),
        "rssi_dbm": -62.0,
        "signal_pct": sig_cycle[i % len(sig_cycle)],
        "rx_mbps": 138, "tx_mbps": 206,
        "csi": [[1.0, 0.0], [1.001, 0.0], [0.999, 0.0]],
    } for i in range(n)]
    doc = {
        "format": "phibed-csi-v1", "module": MODULE, "certified": True,
        "channel_hz": 5.805e9, "bandwidth_hz": 20e6,
        "n_antennas": 1, "n_subcarriers": 3,
        "packets": packets,
    }
    p = tmp_path / name
    p.write_text(json.dumps(doc), encoding="utf-8")
    return p


def test_live_wifi_is_a_recognized_sense():
    assert "live_wifi" in INSTRUMENT_FEED
    assert "live_wifi" in INSTRUMENTS
    row = INSTRUMENT_FEED["live_wifi"]
    assert set(row["techniques"]) == {"guard", "escort"}
    assert "presence" in row["targets"]


def test_dispatch_receipts_carry_the_instrument_snapshot(tmp_path,
                                                          monkeypatch):
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    cli = PhibedCLI()
    live = _mk_feed(tmp_path, "live.json")
    r = cli.command(["presence", "--source", str(live)])
    assert r["presence"]["occupancy"] in ("PERSON DETECTED",
                                          "NO OCCUPANCY EVIDENCE")
    occupancy = r["presence"]["occupancy"]

    nb = cli.command(["nanobots"])
    snap_nb = nb["instrument_snapshot"]
    assert snap_nb["grade"].startswith("[REAL]")
    assert snap_nb["presence"]["occupancy"] == occupancy
    assert snap_nb["people"] is None            # people hasn't run yet
    rt = json.loads(json.dumps(nb["receipt"], default=str))
    assert rt["seq"] > 0

    ppl = cli.command(["people", "--source", str(live)])
    assert ppl["people"]["count"] >= 0

    tr = cli.command(["treatments"])
    snap_tr = tr["instrument_snapshot"]
    assert snap_tr["presence"]["occupancy"] == occupancy
    assert snap_tr["people"]["count"] == ppl["people"]["count"]

    nw = cli.command(["nanoweaver"])
    assert "presence" in nw["instrument_snapshot"]

    hl = cli.command(["heal"])
    assert "instrument_snapshot" in hl
    assert hl["instrument_snapshot"]["people"]["count"] == \
        ppl["people"]["count"]


def test_absence_spoken_when_no_live_ran(tmp_path, monkeypatch):
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    cli = PhibedCLI()          # a FRESH session: the wifi lane never ran
    nb = cli.command(["nanobots"])
    snap = nb["instrument_snapshot"]
    assert "absent" in snap
    assert "Law 171" in snap["absent"]
