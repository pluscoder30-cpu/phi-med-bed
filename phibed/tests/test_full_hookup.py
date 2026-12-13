# phibed/tests/test_full_hookup.py
# -*- coding: utf-8 -*-
"""THE HOOKUP LOCKS — every subsystem connected, proven end to end.

 W1  the `regen` plan: all 23 organs, bands held, receipt sealed;
 W2  the `regen` cassette: cast→clock→dispatch, the φ-ladder lots,
     conservation, the snapshot stamped after a live lane ran;
 W3  the refusals: unknown organ / bad remnant / ledger shortfall /
     empty cast — the safe states fire;
 W4  `regen --fidelity` and `--compliance --quick` seal their receipts;
 W5  `regen --trickle` hands the garrison to the trickle cadence;
 W6  the `body --regen` overlay paints the holographic walls onto the
     anatomical canvas (the same sealed receipt);
 W7  the symbiosis feed knows the foundry sense (the planner can cite
     the regrowth cast);
 W8  the command surface carries `regen`.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

MODULE = "wifi6e-ap"


def _mk_feed(tmp_path, name, *, n=48):
    packets = [{
        "timestamp": round(i * 0.25, 4), "rssi_dbm": -62.0,
        "signal_pct": (81, 81, 81, 82, 84, 82)[i % 6],
        "rx_mbps": 138, "tx_mbps": 206,
        "csi": [[1.0, 0.0]] * 4,
    } for i in range(n)]
    doc = {"format": "phibed-csi-v1", "module": MODULE,
           "certified": True, "channel_hz": 5.805e9,
           "bandwidth_hz": 20e6, "n_antennas": 1,
           "n_subcarriers": 4, "packets": packets}
    p = tmp_path / name
    p.write_text(json.dumps(doc), encoding="utf-8")
    return p


@pytest.fixture()
def cli(tmp_path, monkeypatch):
    from phibed.cli import PhibedCLI
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    return PhibedCLI()


def test_w8_command_surface(cli):
    assert "regen" in cli.COMMANDS
    assert "regen" in cli.command(["help"])["commands"]


def test_w1_plan_sealed(cli):
    r = cli.command(["regen"])
    assert r["command"] == "regen" and r["mode"] == "plan"
    assert r["n_organs"] == 23
    assert r["worst_walls_hours"] <= 12.0
    keys = {row["organ"] for row in r["rows"]}
    assert {"heart", "femur", "prostate",
            "clitore nevus_voidguard"} <= keys
    assert r["receipt"]["seq"] > 0


def test_w2_cassette_with_live_snapshot(cli, tmp_path):
    live = _mk_feed(tmp_path, "live.json")
    pres = cli.command(["presence", "--source", str(live)])
    assert pres["presence"]["occupancy"]
    r = cli.command(["regen", "--organ", "heart",
                     "--remnant", "0.9", "--ledger", "50"])
    cas = r["cassette"]
    assert cas["refused"] is False
    assert abs(cas["lots_sum_g"] - cas["void_mass_g"]) < 1e-3
    assert len(cas["lots"]) == 8
    assert cas["cascade_hours"] > 0
    assert r["receipt"]["seq"] > 0


def test_w3_safe_states_fire(cli):
    unk = cli.command(["regen", "--organ", "toenail"])
    assert unk["plan"] is None and "unknown organ" in unk["note"]
    rng = cli.command(["regen", "--organ", "heart",
                       "--remnant", "3.7"])
    assert "R2_REGEN_REMNANT_RANGE_REFUSED" in rng["note"] or \
        "out of range" in rng["note"]
    short = cli.command(["regen", "--organ", "heart",
                         "--ledger", "0.001"])
    assert short["cassette"]["refused"] is True
    assert short["cassette"]["refusal_code"] == \
        "R2_DISPATCH_LEDGER_SHORTFALL_REFUSED"
    empt = cli.command(["regen", "--organ", "heart",
                        "--ledger", "50", "--remnant", "1.0"])
    assert empt["cassette"]["refused"] is True


def test_w4_fidelity_and_compliance_seal(cli):
    f = cli.command(["regen", "--fidelity"])
    assert f["all_pass"] is True
    assert f["heritable_mutation"] == 0.0
    c = cli.command(["regen", "--compliance", "--quick"])
    assert c["verdict"] == "PASS"
    assert c["advanced_all_pass"] is True


def test_w5_residency_handshake(cli):
    r = cli.command(["regen", "--trickle", "femur"])
    hs = r["residency"]
    assert hs["garrison_startup_pulses"] == 192
    assert "trickle" in hs["command"]
    assert r["receipt"]["seq"] > 0
    bad = cli.command(["regen", "--trickle", "spleen xyz"])
    assert "unknown organ" in bad["note"]


def test_w6_body_regen_overlay(cli):
    r = cli.command(["body", "--regen"])
    doc = r["display"]
    ov = doc.get("regen_overlay")
    assert ov is not None and ov["organs"], "overlay absent"
    for row in ov["organs"]:
        assert row["walls_hours"] > 0
        assert row["organ"] in {sp["key"] for sp in __import__(
            "phibed.regen.organs", fromlist=["CATALOG"]).CATALOG}


def test_w7_symbiosis_foundry_sense():
    from phibed.symbiosis import INSTRUMENTS, INSTRUMENT_FEED
    assert "foundry" in INSTRUMENT_FEED
    assert "foundry" in INSTRUMENTS
    row = INSTRUMENT_FEED["foundry"]
    assert "scaffold_build" in row["techniques"]
    assert "the regrowth cast" in row["targets"]
