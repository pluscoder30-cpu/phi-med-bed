# phibed/tests/test_seam_wiring.py
# -*- coding: utf-8 -*-
"""T25 — the TWO open-declared seams WIRED, the consumptions PROVEN
load-bearing (the T24 sign-off's residue; the connections report §2).

The T24 evidence ruled both matrix pairs honestly open-declared — an
indirect format-level bond cannot satisfy an import-edge assertion, and a
dead import to satisfy a graph is a lie wearing a wire (the house refuses
it). These tests pin the GENUINE consumptions, both directions:

 * Pair 1 ``live_capture``↔``ears`` — the capture boundary consumes the
   ears face BEFORE it seals: the capture speaks the packet's ear report
   in the ears' OWN grammar (``phibed.ears.contract.check_contract``) and
   runs the allowlist check the wifi ear itself runs on any feed it is
   handed (``phibed.ears.wifi_ear.CERTIFIED_MODULES``, doc 02 A4/A20). A
   contract-violating CSI is REFUSED AS DATA (``R2_CAPTURE_CONTRACT_REFUSED``
   — the capture lane's R2 grammar, the ``room_signature.py`` pattern),
   never sealed as a certified packet; the mirror proof is that the ear
   reading the SEALED file comes back LIVE (the producer's gate matches
   the consumer's verdict). The miss path speaks DROPPED through the
   contract too — absent is spoken, no reading invented (Laws 171/2397).
 * Pair 2 ``ears``↔``session`` — the room-truth assembly
   (``cli._assemble_session_map``, the ONE construction point) consumes
   the ears face THROUGH the session-map estate's own face
   (``session_map.room_ears_state``): the wifi ear state face
   (``WifiEar.read``) is asked on the room's capture and the map's room
   truth carries the ear's OWN LIVE/DROPPED verdict + spoken reason,
   never a re-derived name. A contract-failing ear (the serialized
   verdict re-checked through ``check_contract``) speaks DROPPED through
   the face.

THE ADAPTATION, declared: the graph pair is ``ears``↔``session``, so the
ears face is consumed through ``phibed/session_map.py`` (a real, called
every-birth face — not a dead import); the CALL SITE is the named seam
(``_assemble_session_map``). The map carries the verdict RECORD (status +
reason + provenance), not the ~18 KB link-map reading — the room half IS
the room's CSI-derived truth; the full reading stays in the ear's own lane.

ENV ISOLATION: the same per-test store-dir + baseline-registry fixture the
session-map suite runs (never the live ``datasets/`` files).
"""
from __future__ import annotations

import json

import pytest

from phibed import session_map as sm_mod
from phibed.ears.contract import DROPPED, LIVE, check_contract
from phibed.ears.wifi_ear import CERTIFIED_MODULES, WifiEar
from phibed.session_map import SessionMap
from phibed.sniffer import live_capture as lc_mod
from phibed.sniffer.live_capture import (
    R2_CAPTURE_CONTRACT_REFUSED,
    LiveWifiCapture,
    ear_contract_refusal,
)

from phibed.tests.test_session_map import (  # the shared fixtures
    _body_dict,
    _chain_tail_from,
    _map_cli,
    _room_dict,
    _write_v1_fixture,
)


@pytest.fixture(autouse=True)
def _isolated_map_env(tmp_path, monkeypatch):
    """Per-test session-map store + baseline registry (never the live files)."""
    monkeypatch.setenv("PHIBED_SESSION_MAP_DIR",
                       str(tmp_path / "session_map"))
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    monkeypatch.delenv("PHIBED_CSI_FILE", raising=False)


def _reads(seq):
    """The capture lane's established fake-adapter harness (the
    ``test_presence``/``test_baseline_store`` grammar): one observation
    per poll, ``None`` when the adapter reads nothing."""
    def fake():
        return seq.pop(0) if seq else None
    return fake


def _obs(i, rssi=-62, sig=81):
    """One REAL-shaped adapter observation (the AX210's field shape)."""
    return {"rssi_dbm": rssi, "signal_pct": sig, "rx_mbps": 138,
            "tx_mbps": 206, "channel": 161, "band_ghz": 5.0,
            "channel_hz": 5.805e9, "bssid": "aa:bb:cc:dd:ee:ff",
            "t": 1000.0 + i * 0.1}


# ---------------------------------------------------------------------------
# Pair 1 — the capture boundary consumes the ears face before the seal
# ---------------------------------------------------------------------------
def test_capture_seals_contract_legal_csi_and_the_ear_reads_it_live(
        tmp_path, monkeypatch):
    """The happy path through the REAL poll loop: contract-legal packets
    are sealed exactly as before — and the MIRROR proof: the wifi ear
    reading the SEALED file comes back LIVE (the producer's ears-face
    gate matches the consumer ear's own verdict)."""
    out = tmp_path / "legal.json"
    seq = [_obs(i) for i in range(12)]
    monkeypatch.setattr(lc_mod, "read_adapter", _reads(seq))
    cap = LiveWifiCapture(out)
    for _ in range(12):
        ret = cap.poll_once()
        assert ret is not None
        assert "refusal_code" not in ret   # nothing was refused
    assert len(cap.packets) == 12
    assert cap.contract_refusals == 0
    assert out.exists()
    # THE MIRROR: the sealed feed is exactly the ear's accepted reading
    report = WifiEar(csi_source=out).read()
    assert report.status == LIVE
    assert report.live is True
    # and the ears' contract face re-checks the sealed verdict legal
    assert check_contract(report.as_dict()) == []


def test_capture_refuses_contract_violating_csi_as_data(tmp_path, monkeypatch):
    """A capture whose CSI the ears face would refuse (an UNCERTIFIED
    module — the allowlist condition ``WifiEar.read`` itself applies) is
    REFUSED AS DATA at the boundary: the refusal is spoken, nothing is
    appended, and NO file is sealed — a contract-violating CSI is never
    sealed as ``"certified": True`` (Law 171)."""
    out = tmp_path / "foreign.json"
    assert "annika-foreign-scanner" not in CERTIFIED_MODULES
    seq = [_obs(i) for i in range(4)]
    monkeypatch.setattr(lc_mod, "read_adapter", _reads(seq))
    cap = LiveWifiCapture(out, module="annika-foreign-scanner")
    ret = None
    for _ in range(4):
        ret = cap.poll_once()
    assert isinstance(ret, dict) and ret["refused"] is True
    assert ret["refusal_code"] == R2_CAPTURE_CONTRACT_REFUSED
    assert any("not factory-certified" in v for v in ret["violations"])
    assert ret["refusal_reason"].strip()
    assert cap.packets == []           # nothing was sealed
    assert cap.contract_refusals == 4
    assert not out.exists()            # the lie was never written


def test_capture_gate_refuses_a_live_report_with_no_reading():
    """The contract's grammar gate is LOAD-BEARING: a LIVE ear report
    with NO reading behind it — exactly the silent absence the ears
    contract exists to refuse — comes back refused with the violation
    named; a legal report passes the gate clean (``None`` = seal)."""
    silent_absence = {"ear": "wifi6e-ap", "status": LIVE,
                      "reason": "a live claim", "reading": None}
    refusal = ear_contract_refusal(silent_absence, "wifi6e-ap")
    assert refusal is not None and refusal["refused"] is True
    assert refusal["refusal_code"] == R2_CAPTURE_CONTRACT_REFUSED
    assert any("no reading" in v for v in refusal["violations"])
    legal = dict(silent_absence, reading=[[1.0, 0.0]] * 8)
    assert ear_contract_refusal(legal, "wifi6e-ap") is None


def test_capture_miss_speaks_dropped_through_the_contract(tmp_path, monkeypatch):
    """The miss path speaks the ears' vocabulary too: a DROPPED report
    with the reason spoken and NO reading (no ear invents a reading) —
    contract-legal by the ears' own check, and nothing is sealed."""
    out = tmp_path / "misses.json"
    monkeypatch.setattr(lc_mod, "read_adapter", _reads([]))
    cap = LiveWifiCapture(out)
    assert cap.poll_once() is None
    assert cap.misses == 1 and cap.packets == []
    rep = cap.last_ear_report
    assert rep["status"] == DROPPED and rep["reading"] is None
    assert rep["reason"].strip()
    assert check_contract(rep) == []   # the spoken absence is contract-legal
    assert not out.exists()


# ---------------------------------------------------------------------------
# Pair 2 — the room-truth assembly consumes the ears face
# ---------------------------------------------------------------------------
def test_map_room_truth_carries_the_ear_face_verdict_live(tmp_path):
    """END-TO-END through the ``map`` lane: the joint map's room truth
    carries the wifi ear's OWN LIVE verdict on the room's capture — the
    face's own spoken reason (never a re-derived name) — and the verdict
    rides the sealed receipt (JSON-legal by construction)."""
    fixture = _write_v1_fixture(tmp_path / "csi_fixture.json")
    with _map_cli() as cli:
        result = cli.command(["map", "--source", str(fixture)])
        tail = _chain_tail_from(cli.chain.path)
    assert "error" not in result, result
    block = result["session_map"]["ears"]
    assert block["ear"] == "wifi"
    assert block["status"] == LIVE
    # THE FACE'S OWN VOICE: the reason is the ear's, not the cli's
    assert block["reason"].startswith("wifi ear LIVE")
    assert block["reading_present"] is True
    assert block["ears_source"] == str(fixture)
    # the receipt body carries the same verdict (the chain speaks it too)
    assert tail["report"]["session_map"]["ears"] == block


def test_room_ears_state_carries_the_face_dropped_verdict(tmp_path):
    """The state face's DROPPED verdict is carried THROUGH the face: the
    record's status AND reason are the ear's own (asserted against a
    direct ear read), never a re-derived name."""
    ghost = tmp_path / "absent_feed.json"   # no file there
    block = sm_mod.room_ears_state(csi_source=str(ghost))
    direct = WifiEar(csi_source=str(ghost)).read()
    assert block["ear"] == direct.ear
    assert block["status"] == direct.status == DROPPED
    assert block["reason"] == direct.reason   # the face's own words
    assert direct.reason.strip()
    assert block["reading_present"] is False


def test_contract_failing_ear_speaks_dropped_through_the_face():
    """A contract-FAILING ear (a serialized LIVE verdict with no reading
    behind it — the contract's silent-absence case) speaks DROPPED
    through the face: the violations named, the reading absent, and the
    DROPPED verdict the map carries is itself contract-legal."""
    serialized = {"ear": "wifi", "status": LIVE,
                  "reason": "a claimed live verdict", "reading": None}
    block = sm_mod.room_ears_state(report=serialized)
    assert block["status"] == DROPPED
    assert block["reading_present"] is False
    assert "no reading" in block["reason"]
    assert block["contract_refused"] is True
    assert check_contract(
        {"ear": block["ear"], "status": block["status"],
         "reason": block["reason"], "reading": None}) == []


def test_assemble_session_map_consumes_the_ears_face(tmp_path):
    """THE NAMED SEAM (cli ``_assemble_session_map``): with a room
    capture locator set, the assembly consumes the ears face and the born
    map carries the ear's verdict; the verdict is the FACE'S OWN (the
    same a direct ear read speaks)."""
    ghost = tmp_path / "no_feed.json"
    with _map_cli() as cli:
        cli._room_ears_source = str(ghost)
        sm = cli._assemble_session_map(_room_dict(), _body_dict(),
                                       ["operator"], 1000.0)
    assert sm.ears is not None
    assert sm.ears["status"] == DROPPED
    assert sm.ears["reason"] == WifiEar(csi_source=str(ghost)).read().reason


def test_assemble_session_map_without_a_capture_speaks_no_ears_verdict():
    """No room capture locator — no verdict is ASKED: the map speaks no
    ears record (absent is spoken, never an invented LIVE)."""
    with _map_cli() as cli:
        sm = cli._assemble_session_map(_room_dict(), _body_dict(),
                                       ["operator"], 1000.0)
    assert sm.ears is None
    assert "ears" not in sm.to_dict()


# ---------------------------------------------------------------------------
# the record's store contract — additive, comparable, never stale
# ---------------------------------------------------------------------------
def test_map_with_ears_roundtrips_and_earless_maps_stay_t03_comparable(
        tmp_path):
    """The ears record roundtrips the store EXACTLY — and an earless map
    hashes byte-identically to its T03 form (the payload omits the key;
    the T03/T04 store files and receipts stay comparable)."""
    ears = {"ear": "wifi", "status": LIVE,
            "reason": "wifi ear LIVE: 3 certified frames",
            "reading_present": True, "ears_source": "x.json"}
    sm = SessionMap(room=_room_dict(), body=_body_dict(),
                    roster=["operator"], created_ts=1000.0, tick=1000.0,
                    ears=ears)
    store = tmp_path / "m.json"
    sm.save(store)
    loaded = SessionMap.load(store)
    assert loaded.ears == ears
    payload = json.loads(store.read_text(encoding="utf-8"))
    assert payload["ears"] == ears
    plain = SessionMap(room=_room_dict(), body=_body_dict(),
                       roster=["operator"], created_ts=1000.0, tick=1000.0)
    assert "ears" not in plain.to_dict()


def test_watchdog_refresh_speaks_no_stale_ears_verdict(tmp_path):
    """The watchdog's refreshed map speaks NO ears verdict — the face is
    not re-asked on a beat, and a stale LIVE would be a lie: absent is
    spoken (Law 171), never carried forward stale."""
    ears = {"ear": "wifi", "status": LIVE, "reason": "birth-time verdict",
            "reading_present": True, "ears_source": "x.json"}
    sm = SessionMap(room=_room_dict(), body=_body_dict(),
                    roster=["operator"], created_ts=1000.0, tick=1000.0,
                    ears=ears)
    wd = sm_mod.Watchdog(sm, lambda: _room_dict(),
                         store_path=tmp_path / "w.json")
    wd.refresh(now=2000.0)
    assert wd.sm.ears is None
