# battery/tests/test_owner_baseline.py
# -*- coding: utf-8 -*-
"""THE OWNER'S BASELINE, WIRED + A READING COMES BACK (the working proof).

The owner's ruling (2026-12-09): *"All you needed was the baseline… Get the
fucking thing working."*  This test pins exactly that — no certification
theatre:

 (a) the owner's five EMPTY captures are converted through the estate's own
     feed shape (``phibed-csi-v1``) and REGISTERED in the estate's own
     persistent-baseline registry (``phibed.sniffer.baseline_store``) at a
     NEW store file under ``calibration_runs/2026-12-09/`` — never
     ``datasets/live/``, never the sealed ``calibration/``;
 (b) the estate's OWN read lane (``phibed presence``) then runs a DANCE
     capture against that baseline and returns a REAL reading — an occupancy
     verdict + the baseline differential (baseline value / captured value /
     ratio) — with the registry provenance (label + sha256) on the receipt;
 (c) the per-path delta table: every Wi-Fi path the scan heard, its baseline
     value, its captured value, the delta, and the estate's verdict codes —
     with the ZERO DISCIPLINE (a NO-MOVE is spoken, never a bare 0.0).

Every fixture is the OWNER'S OWN CAPTURES (read-only); every artefact the
test writes lands in ``tmp_path``.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from battery import owner_baseline as ob

#: The owner's live run (read-only input).
RUN_DIR = Path(__file__).resolve().parents[2] / "calibration_runs" / "2026-12-09"

#: The link present in all ten captures (the lane's single-link read).
PRIMARY = ob.PRIMARY_LINK

#: The label the baseline is registered under (the room it belongs to).
LABEL = ob.BASELINE_LABEL


@pytest.fixture()
def wired(tmp_path, monkeypatch):
    """The baseline wired + the read lane run — every artefact in tmp."""
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    return ob.run(run_dir=RUN_DIR, out_dir=tmp_path / "feeds",
                  store_path=tmp_path / "baselines.json",
                  chain_path=tmp_path / "chain.jsonl")


# ---------------------------------------------------------------------------
# (a) the baseline is WIRED — the estate's registry, its own shape
# ---------------------------------------------------------------------------
def test_baseline_wired_into_the_estates_registry(wired):
    store = json.loads(Path(wired["store"]).read_text(encoding="utf-8"))
    assert store["version"] == "phibed-baselines-v1"
    assert isinstance(store["baselines"], list) and store["baselines"]

    rec = wired["record"]
    assert store["active"] == rec["sha256"]
    assert rec["active"] is True
    assert rec["label"] == LABEL
    assert rec["roster"] == ["owner"]
    # the fingerprint pins the link the owner's ten captures share
    assert rec["fingerprint"]["module"] == "wifi6e-ap"
    assert rec["fingerprint"]["bssid"] == PRIMARY
    # the registered feed is the five EMPTY captures, on disk, readable
    feed = Path(rec["path"])
    assert feed.is_file()
    assert feed.name == ob.BASELINE_FEED_NAME
    doc = json.loads(feed.read_text(encoding="utf-8"))
    assert doc["certified"] is True
    assert len(doc["packets"]) == 300        # 5 captures x 60 samples

    # the estate's OWN loader resolves it (the auto-load face)
    from phibed.sniffer import baseline_store
    active = baseline_store.active_record()
    assert active is not None and active["sha256"] == rec["sha256"]


def test_wiring_is_idempotent_registered_once():
    """The owner's policy: registered ONCE per (room, roster), never re-run."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        first = ob.run(run_dir=RUN_DIR, out_dir=td / "feeds",
                       store_path=td / "baselines.json",
                       chain_path=td / "chain.jsonl")
        second = ob.run(run_dir=RUN_DIR, out_dir=td / "feeds",
                        store_path=td / "baselines.json",
                        chain_path=td / "chain.jsonl")
        store = json.loads((td / "baselines.json").read_text(encoding="utf-8"))
        assert len(store["baselines"]) == 1
        assert store["active"] == first["record"]["sha256"]
        assert second["record"]["sha256"] == first["record"]["sha256"]


# ---------------------------------------------------------------------------
# (b) a DANCE capture vs the EMPTY baseline -> a REAL reading (not a refusal)
# ---------------------------------------------------------------------------
def test_read_lane_returns_a_reading_against_the_wired_baseline(wired):
    readings = wired["readings"]
    assert len(readings) == 5
    for row in readings:
        assert row["refusal"] is None, row["refusal"]
        presence = row["presence"]
        # the estate's own verdict codes, carried verbatim
        assert presence["occupancy"] in ("PERSON DETECTED",
                                         "NO OCCUPANCY EVIDENCE")
        assert presence["grade"].startswith("[REAL]")
        # THE WIRING: the lane picked up OUR registered baseline, no flag
        auto = row["baseline_auto"]
        assert auto is not None, row["baseline_note"]
        assert auto["label"] == LABEL
        assert auto["sha256"] == wired["record"]["sha256"]
        # the baseline VALUE and the captured VALUE, side by side
        diff = presence["baseline_differential"]
        assert diff is not None
        assert diff["baseline_activity_db"] is not None
        stats = {s["stat"]: s for s in diff["stats"]}
        mean = stats["window_std_mean_db"]
        assert mean["baseline"] is not None and mean["live"] is not None
        assert row["receipt"]["seq"] >= 1


# ---------------------------------------------------------------------------
# (c) the per-path table: baseline / captured / delta + the zero discipline
# ---------------------------------------------------------------------------
def test_delta_table_baseline_captured_delta_and_spoken_zeros(wired):
    rows = wired["rows"]
    assert len(rows) == 23
    no_move = [r for r in rows if r["verdict"] == "NO-MOVE"]
    assert len(no_move) == 22, [r["path"] for r in rows
                                if r["verdict"] != "NO-MOVE"]
    # the ONE path that moved — the owner's own +0.0133% finding
    top = [r for r in rows if r["path"] == PRIMARY]
    assert len(top) == 1
    top = top[0]
    assert top["pairs"] == 5 and top["moves"] == 5
    assert abs(top["delta"] - 0.013333333333332576) < 1e-9
    assert top["verdict"] == "MOVE"

    for r in rows:
        assert r["grade"] == "[MEASURED]"
        assert r["verdict"] in ("NO-MOVE", "MOVE", "UNDETERMINED")
        # ZERO DISCIPLINE: a zero delta is always SPOKEN, never bare
        if r["delta"] == 0.0:
            assert r["verdict"] == "NO-MOVE"
            assert "NO-MOVE" in r["spoken"]
        assert r["spoken"].strip()

    # the report the owner sees speaks every zero
    text = wired["text"]
    assert "[MEASURED]" in text
    assert "NO-MOVE" in text
    assert "PERSON DETECTED" in text or "NO OCCUPANCY EVIDENCE" in text
    assert ob.BASELINE_LABEL in text
