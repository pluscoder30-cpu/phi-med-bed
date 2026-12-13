# -*- coding: utf-8 -*-
"""tests/test_session_views.py — T13: the UI's SESSION-MAP views (LC-01, DoD S6).

The three session-view routes read ONLY the chain receipts (the UI invents
nothing — no computed C, no re-derived verdicts):

  1. ``/api/map``    — the freshest ``session-map`` receipt's OWN halves:
                       the Stage-1 pairing (``has_room`` AND ``has_body``;
                       "a map of the body without the room it sits in is
                       not a map").  An absent kind speaks absence
                       (``has_room: false``), never a fabricated map.
  2. ``/api/census`` — the freshest ``nanoid-census`` receipt's OWN
                       ``balanced`` figure (Law 7), as given; absent is
                       spoken (``balanced: None``), never a made-up count.
  3. ``/api/delta``  — the bed's OWN comparator (``phibed.verify_delta``,
                       the ``say delta`` lane's verify face) over the TWO
                       freshest ``session-map`` receipts, plus the chain's
                       one-scan verdict rows (``c_eff`` / ``verdict`` /
                       ``verdict_rule`` / ``binding_law`` — the T19 row
                       shape, rendered as given) and the freshest
                       ``regen-watch`` receipt's beat rows (the WORKING
                       verdicts the pane's nanoid dots read).

The client is a REAL loopback HTTP client over the UI's own server
(``srv.PhibedHTTPServer`` on port 0) — the plan's ``client_with_receipts``
fixture, adapted to the REAL server framework (a stdlib
``ThreadingHTTPServer``, not a Flask test client; the existing suite's
fixture style — a temp chain per module, the campaign chain never touched,
UI_DESIGN §7.11).

The redaction rule holds at the route: the pane payload carries the WORK
(the readings, the verdicts, the counts) and NEVER the mechanism (no
receipt hashes / signatures, none of the atlas display's
``MECHANISM_TOKENS`` — the lane's own falsifier list is reused here).
"""
from __future__ import annotations

import json
import secrets
import sys
import threading
import urllib.request
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
if str(UI_DIR) not in sys.path:
    sys.path.insert(0, str(UI_DIR))

import server as srv                                    # noqa: E402
from phibed.atlas.display import MECHANISM_TOKENS       # noqa: E402
from phibed.cli import PhibedCLI                        # noqa: E402
from phibed.sniffer import simulate_document            # noqa: E402
from phibed.sniffer.record import write_json_fixture    # noqa: E402


#: The campaign's DEFAULT session-map store, snapshotted at module start:
#: if the env re-pointing ever stops wrapping ``session_chain``, the map
#: runs write into this store and the snapshot assertion fails (the
#: review's Critical 1, pinned).
_CAMPAIGN_STORE_SNAPSHOT: list = []


def _campaign_store_files() -> list:
    from phibed.session_map import DEFAULT_STORE
    root = Path(DEFAULT_STORE)
    if not root.exists():
        return []
    return sorted(p.name for p in root.iterdir() if p.is_file())


@pytest.fixture(scope="module", autouse=True)
def isolated_stores(tmp_path_factory):
    """The proving run's env re-pointing — MODULE-scoped so it wraps the
    module-scoped ``session_chain`` builder (the review's Critical 1: a
    FUNCTION-scoped autouse fixture is instantiated AFTER a module fixture,
    so the two ``map`` runs inside ``session_chain`` executed with the
    store envs UNSET and wrote real session-map files into the campaign's
    live ``datasets/live/session_map/`` store).  Also carries the
    field-carry isolation for the module setup (the conftest's
    function-scoped autouse runs after module setup too).  Declared ABOVE
    ``session_chain``, which takes it as an explicit parameter, so the
    order is deterministic either way; ``pytest.MonkeyPatch`` + ``undo()``
    keeps the teardown strict.  A proving run never writes into the
    campaign tree (UI_DESIGN §7.11)."""
    mp = pytest.MonkeyPatch()
    base = tmp_path_factory.mktemp("session-views-stores")
    mp.setenv("PHIBED_SESSION_MAP_DIR", str(base / "session_map"))
    mp.setenv("PHIBED_NANOID_ROSTER_DIR", str(base / "roster"))
    mp.setenv("PHIBED_FIELD_STATE", str(base / "field_state.json"))
    _CAMPAIGN_STORE_SNAPSHOT.extend(_campaign_store_files())
    yield base
    mp.undo()


class _ApiClient:
    """A REAL loopback HTTP client over the UI's own HTTP server (port 0).

    The server's registry holds ONE console bound to the fixture's temp
    chain, so ``?console=views-console`` reads exactly that chain.
    """

    def __init__(self, chain_path, chain_dir):
        state = srv.AppState(secrets.token_urlsafe(16))
        state.registry.get("views-console", chain_path=Path(chain_path),
                           chain_dir=Path(chain_dir))
        self._httpd = srv.PhibedHTTPServer(("127.0.0.1", 0), srv.Handler,
                                           state, ws_port=0)
        self._port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever,
                                        daemon=True, name="views-test-http")
        self._thread.start()

    def get(self, path: str):
        """GET the path on the views console: (status, parsed JSON)."""
        url = (f"http://127.0.0.1:{self._port}{path}"
               "?console=views-console")
        with urllib.request.urlopen(url, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def close(self):
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=10)


@pytest.fixture(scope="module")
def session_chain(tmp_path_factory, isolated_stores):
    """The module's ONE temp chain carrying REAL receipts, sealed through
    the built phibed tree (the plan's ``client_with_receipts`` fixture).

    ``isolated_stores`` is an explicit parameter (the module-scoped env
    re-pointing wraps this builder — the review's Critical 1).  The chain:

      * TWO ``map`` runs — the Stage-1 joint session-map receipts (the
        certified [RECORDED] CSI fixture is the INPUT, exactly as in
        test_sniffer_ui.py; the receipts themselves are real seals);
      * ONE ``diagnose`` run — the one-scan verdict rows (``c_eff`` /
        ``verdict`` / ``verdict_rule`` / ``binding_law``, the T19 shape);
      * ONE ``regen --watch`` run — the nanoid watch's beat rows (the
        WORKING verdicts);
      * ONE census closed through the ROSTER LANE itself —
        ``Roster.close`` seals the real ``nanoid-census`` receipt
        (ISSUED -> IN_FLIGHT -> WORKING -> RETURNED, then the Law-7 close).
    """
    base = tmp_path_factory.mktemp("session-views")
    chain_path = base / "PHI_BED_CHAIN.jsonl"
    chain_dir = base / "sessions"
    csi = write_json_fixture(
        simulate_document(n_people=1, aoa_deg=25.0, range_m=2.0, seed=41),
        base / "occupied_1p.json")
    cli = PhibedCLI(chain_path=chain_path, chain_dir=chain_dir,
                    report_dir=base / "reports")
    for _ in range(2):
        res = cli.command(["map", "--source", str(csi)])
        assert "refusal" not in res, res
    res = cli.command(["diagnose"])
    assert "refusal" not in res, res
    res = cli.command(["regen", "--watch", "4"])
    assert "refusal" not in res, res

    # the census: a real roster walked through the lawful ladder, closed
    # through the bed's own close (the receipt seals through the chain)
    from phibed.nanoid.roster import IN_FLIGHT, RETURNED, WORKING, Roster
    from phibed.session_map import SessionMap
    receipts = [json.loads(line) for line
                in chain_path.read_text(encoding="utf-8").splitlines()
                if line.strip()]
    sm_doc = next(r["report"]["session_map"] for r in reversed(receipts)
                  if (r.get("report") or {}).get("kind") == "session-map")
    sm = SessionMap(room=sm_doc["room"], body=sm_doc["body"],
                    roster=sm_doc.get("roster", []),
                    created_ts=sm_doc["created_ts"], tick=sm_doc["tick"])
    roster = Roster(plan_id="T13-VIEWS-PROBE", map=sm)
    nid = roster.issue(step_seq=1, technique="field", rung=1, digit=1,
                       variant="a", structure="heart")
    for st in (IN_FLIGHT, WORKING, RETURNED):
        roster.mark(nid, st)
    closed = roster.close(receipt_sealer=cli.session.chain)
    assert closed["balanced"] is True
    assert closed["receipt"] is not None
    return {"chain_path": chain_path, "chain_dir": chain_dir,
            "store_dir": isolated_stores}


@pytest.fixture(scope="module")
def client_with_receipts(session_chain):
    """The plan's fixture, adapted: a REAL HTTP client over the UI server,
    whose console reads the receipts-bearing temp chain."""
    client = _ApiClient(session_chain["chain_path"], session_chain["chain_dir"])
    yield client
    client.close()


@pytest.fixture(scope="module")
def client_with_full_session(client_with_receipts):
    """The plan's second fixture name folds into the first: the full
    session IS the receipts chain above (two maps + the diagnose one-scan
    rows + the watch + the closed census)."""
    return client_with_receipts


@pytest.fixture(scope="module")
def client_with_empty_chain(tmp_path_factory):
    """A REAL client over a console bound to an EMPTY chain — the honest
    absence faces (map without receipts -> has_room false, SPOKEN)."""
    base = tmp_path_factory.mktemp("session-views-empty")
    client = _ApiClient(base / "PHI_BED_CHAIN.jsonl", base / "sessions")
    yield client
    client.close()


@pytest.fixture(scope="module")
def client_with_corrupt_receipt(tmp_path_factory, isolated_stores):
    """A REAL client over a chain seeded with TWO well-formed session-map
    receipts + ONE parseable-but-CORRUPT one (the freshest map's epoch
    field MISSING and its room half a string — the review's Important 2
    face).  The receipts seal through the REAL chain (``ReceiptChain``),
    so this is exactly the malformed-document scenario the route must
    survive with the ERROR FACE."""
    from phibed.receipts.chain import ReceiptChain
    from phibed.session_map import SessionMap
    base = tmp_path_factory.mktemp("session-views-corrupt")
    chain_path = base / "PHI_BED_CHAIN.jsonl"
    chain = ReceiptChain(chain_path)
    sm = SessionMap(room={"boundaries": {"bounded": False,
                                         "reason": "the corrupt-pin probe"}},
                    body={"face": "probe",
                          "n_structures": 1,
                          "structures": [{"name": "probe-heart",
                                          "rung_coherence": 0.6180339887}]},
                    roster=["operator"],
                    created_ts=1700000100.0, tick=1700000100.0)
    good = {"kind": "session-map", "provenance": "instrument",
            "model": {"name": "phibed_session_map", "version": "1.0.0",
                      "calibration_id": "T13-CORRUPT-PIN",
                      "physics": "classical", "label": "[probe]"},
            "session_map": sm.to_dict()}
    corrupt = json.loads(json.dumps(good))
    corrupt["session_map"]["room"] = "corrupt-not-a-dict"   # junk dict shape
    del corrupt["session_map"]["tick"]                      # the missing epoch
    chain.append(good)
    chain.append(good)
    chain.append(corrupt)
    client = _ApiClient(chain_path, base / "sessions")
    yield client
    client.close()


def test_a_corrupt_receipt_speaks_the_error_face(client_with_corrupt_receipt):
    """A parseable-but-malformed receipt (junk room shape + missing epoch
    on the freshest map) -> the routes return the ERROR FACE (200, status
    error, spoken) — never a stderr crash / dropped connection, never an
    invented epoch-0 map, never a fabricated figure (Law 171)."""
    status, j = client_with_corrupt_receipt.get("/api/map")
    assert status == 200
    assert j["status"] == "error"
    assert j["has_room"] is False and j["has_body"] is False
    assert j["spoken"].strip()
    assert j["error"].strip()

    status, d = client_with_corrupt_receipt.get("/api/delta")
    assert status == 200
    assert d["status"] == "error"
    assert d["spoken"].strip()

    # the corruption does not bleed into the other kinds: the census kind
    # is absent on this chain and stays honestly ABSENT (not "error")
    status, c = client_with_corrupt_receipt.get("/api/census")
    assert status == 200
    assert c["status"] == "absent"
    assert c["balanced"] is None


# 1. /api/map — the Stage-1 pairing, read from the receipt ──────────────
def test_map_route_serves_chain_truth(session_chain, client_with_receipts):
    # THE STORE-CLEANLINESS PIN (the review's Critical 1): the two `map`
    # runs inside the module builder wrote NOTHING into the campaign's
    # live session-map store — its file list is byte-identical to the
    # snapshot taken at module start.
    assert _campaign_store_files() == _CAMPAIGN_STORE_SNAPSHOT
    status, j = client_with_receipts.get("/api/map")
    assert status == 200
    assert j["status"] == "ready"
    assert j["has_room"] and j["has_body"]            # Stage 1 pairing
    # the pane's faces are the receipt's OWN halves (the CIR extents the
    # room canvas draws; the atlas structures the body overlay paints)
    assert j["room"]["boundaries"]["method"].strip()
    assert j["room"]["n_reflectors"] >= 0
    assert j["body"]["n_structures"] >= 1
    assert len(j["body"]["structures"]) == j["body"]["n_structures"]
    assert j["roster"], "the sealed roster rides the map"
    # the work, not the mechanism: no receipt hashes / signatures served
    payload = json.dumps(j)
    for banned in ("signature", "prev_hash", '"hash"'):
        assert banned not in payload, banned


def test_map_without_receipts_speaks_absence(client_with_empty_chain):
    """Map without receipts -> has_room false SPOKEN (never a fabricated
    map; Law 171)."""
    status, j = client_with_empty_chain.get("/api/map")
    assert status == 200
    assert j["status"] == "absent"
    assert j["has_room"] is False
    assert j["has_body"] is False
    assert j["spoken"].strip()


# 2. /api/census + /api/delta ───────────────────────────────────────────
def test_census_and_delta_routes(client_with_full_session):
    status, c = client_with_full_session.get("/api/census")
    assert status == 200
    assert c["status"] == "ready"
    assert c["balanced"] in (True, False)             # as given, Law 7
    assert c["counts"]["out"] >= 0 and c["counts"]["in"] >= 0
    assert c["n_rows"] >= 1

    status, d = client_with_full_session.get("/api/delta")
    assert status == 200
    # The plan's two-lamp expectation meets the comparator's REAL five-lamp
    # ladder here: with two identical before/after maps the bed's own lamp
    # is PARTIAL (one structure — "whole body" — reads at-target within γ,
    # the rest read UNVERIFIED).  The route renders the verdict AS GIVEN and
    # never narrows the bed's vocabulary, so the adapted assertion is the
    # comparator's own aggregate-lamp set (phibed.verify_delta).
    from phibed.verify_delta import (AGG_MEASURE_PARTIAL, AGG_PARTIAL,
                                     V_COASTED, V_REGRESSED, V_UNMEASURED,
                                     V_UNVERIFIED, V_VERIFIED)
    assert d["verdict"] in (V_VERIFIED, V_COASTED, V_UNVERIFIED,
                            V_REGRESSED, V_UNMEASURED,
                            AGG_MEASURE_PARTIAL, AGG_PARTIAL)
    # the one-scan C_eff rows are the receipts' OWN rows (the T19 shape,
    # rendered as given — never re-computed)
    assert d["effects"], "the fixture chain carries real one-scan rows"
    for row in d["effects"]:
        for key in ("structure", "c_eff", "verdict", "verdict_rule",
                    "binding_law", "seq", "t_iso"):
            assert key in row, key
    assert d["spoken"].strip()


def test_census_and_delta_without_receipts_speak_absence(
        client_with_empty_chain):
    _, c = client_with_empty_chain.get("/api/census")
    assert c["status"] == "absent"
    assert c["has_census"] is False
    assert c["balanced"] is None                      # no made-up count
    assert c["spoken"].strip()

    _, d = client_with_empty_chain.get("/api/delta")
    assert d["status"] == "absent"
    assert d["verdict"] == "UNMEASURED"               # the honest empty account
    assert d["note"].strip()                          # the absence is SPOKEN
    assert d["effects"] == []
    assert d["watch"]["status"] == "absent"
    assert d["watch"]["spoken"].strip()


# 3. the pane's timeline reads the one-scan rows; the dots read WORKING ──
def test_the_watch_rows_carry_the_working_verdicts(client_with_receipts):
    """The nanoid dots read the freshest regen-watch receipt's beat rows —
    the WORKING verdicts as the watch sealed them."""
    _, d = client_with_receipts.get("/api/delta")
    w = d["watch"]
    assert w["status"] == "ready"
    verdicts = [b["verdict"] for b in w["beats"]]
    assert verdicts, "the fixture's watch sealed real beats"
    assert "WORKING" in verdicts
    for b in w["beats"]:
        assert b["verdict"] in ("WORKING", "UNDERWATCH", "HALTED")
        assert "work" in b


# 4. the redaction rule: the routes serve the WORK, never the mechanism ──
def test_the_routes_render_no_mechanism(client_with_receipts):
    """The atlas display's own falsifier list (``MECHANISM_TOKENS``) and the
    receipt hashes / signatures never reach the pane payloads."""
    for path in ("/api/map", "/api/census", "/api/delta"):
        _, j = client_with_receipts.get(path)
        payload = json.dumps(j).lower()
        for token in MECHANISM_TOKENS:
            assert token.lower() not in payload, (path, token)
        for banned in ('"signature"', '"prev_hash"', '"hash"'):
            assert banned not in payload, (path, banned)
