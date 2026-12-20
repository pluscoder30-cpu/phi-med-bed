# phibed/tests/test_session_map.py
# -*- coding: utf-8 -*-
"""The JOINT SESSIONMAP (T03; LC-11; DoD Stage 1).

The owner's Stage-1 rule (verbatim): "The Python runs the echolocation and
maps everything: the whole room, everything in the room, and the subject in
full, inside and out. The map is live, stored, and readable on the UI. No
map, no session — and a map of the body without the room it sits in is not
a map."

These tests pin the OBJECT the whole campaign consumes from here on:

 * the map is JOINT BY CONSTRUCTION — room-only / body-only refuses (test 1);
 * the store roundtrip is byte-faithful and the sha is stable (test 2);
 * liveness is a wall-stamped tick against the campaign's declared
   lock-refresh budget (test 3);
 * every missing/NaN/zero READING enters at the φ-ground with the
   absent_spoken marker (Law 171) — test 4, whose docstring carries the
   0-upgrade ruling;
 * a malformed store file comes back as a TYPED error, data not a crash
   (test 5);
 * the ``map`` CLI face fuses the three lanes and SEALS the receipt
   (tests 6-7, Part B).

ENV ISOLATION: every test runs against a per-test store dir + registry —
never the live ``datasets/`` files (the root conftest isolates
``PHIBED_FIELD_STATE``; this file additionally isolates the session-map
store and the baseline registry).
"""
from __future__ import annotations

import json
import math

import pytest

from phibed import PHI_INV
from phibed.session_map import (
    DEFAULT_STORE,
    LIVE_BUDGET_S,
    SessionMap,
    SessionMapError,
    default_store_path,
    normalize_reading,
    store_dir,
)


@pytest.fixture(autouse=True)
def _isolated_map_env(tmp_path, monkeypatch):
    """Per-test session-map store + baseline registry (never the live files)."""
    monkeypatch.setenv("PHIBED_SESSION_MAP_DIR",
                       str(tmp_path / "session_map"))
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "baselines.json"))
    monkeypatch.delenv("PHIBED_CSI_FILE", raising=False)


# -- the shared fixtures -----------------------------------------------------
def _room_dict(**overrides) -> dict:
    """A minimal-but-real room half (the shape ``build_room_map`` produces,
    compressed to the fields the map's contract cares about)."""
    room = {
        "kappa": 0.0,  # the Law-0030 classical limit — a CONTROL, not a reading
        "boundaries": {"bounded": True, "first_tap_m": 14.9896229,
                       "last_tap_m": 22.4844344, "delay_spread_m": 7.4948114},
        "coherence_transport": {
            "law": "Law 189", "n_reflectors": 2,
            "reflectors": [
                {"tap": 2, "range_m": 14.9896229, "power": 1.0,
                 "law189_fidelity": 0.29, "coherence": 0.29},
                {"tap": 3, "range_m": 22.4844344, "power": 0.6,
                 "law189_fidelity": 0.20, "coherence": 0.12},
            ],
        },
        "detected": {"count": 0, "sources": []},
        "declaration": "the room map is the coherence ledger (Law 189)",
    }
    room.update(overrides)
    return room


def _body_dict(**overrides) -> dict:
    """A minimal-but-real body half (the diagnose/atlas structures shape)."""
    body = {
        "schema": "phibed/session-map-body-v1",
        "n_structures": 2,
        "structures": [
            {"name": "heart", "concept_id": "FMA7088", "primary_rung": 5,
             "rung_coherence": 0.75},
            {"name": "lung", "concept_id": "FMA7316", "primary_rung": 7,
             "rung_coherence": 0.70},
        ],
    }
    body.update(overrides)
    return body


# -- 1. the joint-by-construction rule ---------------------------------------
def test_joint_map_requires_room_and_body():
    """A half-map is NOT a map: the construction REFUSES, naming the missing
    half (the owner's Stage-1 rule as an exception — 'a map of the body
    without the room it sits in is not a map')."""
    with pytest.raises(ValueError) as room_only:
        SessionMap(room=_room_dict(), body={}, roster=["operator"],
                   created_ts=1000.0, tick=1000.0)
    assert "body" in str(room_only.value).lower()

    with pytest.raises(ValueError) as body_only:
        SessionMap(room={}, body=_body_dict(), roster=["operator"],
                   created_ts=1000.0, tick=1000.0)
    assert "room" in str(body_only.value).lower()

    with pytest.raises(ValueError) as neither:
        SessionMap(room={}, body={}, roster=[], created_ts=1000.0,
                   tick=1000.0)
    msg = str(neither.value).lower()
    assert "room" in msg and "body" in msg


def test_has_room_has_body_flags():
    """The flags read the half-presence truthfully (a UI peek, Law 171:
    never a silent half)."""
    sm = SessionMap(room=_room_dict(), body=_body_dict(),
                    roster=["operator"], created_ts=1000.0, tick=1000.0)
    assert sm.has_room is True and sm.has_body is True


# -- 2. the store roundtrip ----------------------------------------------------
def test_roundtrip_faithful(tmp_path):
    """save -> load -> equality: the canonical JSON roundtrip restores the
    map EXACTLY (dict equality + canonical-json equality), and the sha256 is
    a stable recompute-on-demand property, never a stored mutable copy."""
    sm = SessionMap(room=_room_dict(), body=_body_dict(),
                    roster=["operator", "person-1"],
                    created_ts=1000.0, tick=1000.0)
    path = tmp_path / "sub" / "map.json"   # save() must mkdir the parents
    out_path = sm.save(path)
    assert out_path == path and path.is_file()

    loaded = SessionMap.load(path)
    assert loaded == sm                      # dataclass field equality
    assert loaded.to_dict() == sm.to_dict()
    assert (json.dumps(loaded.to_dict(), sort_keys=True, separators=(",", ":"))
            == json.dumps(sm.to_dict(), sort_keys=True, separators=(",", ":")))
    assert loaded.sha256 == sm.sha256        # the sha travels faithfully
    assert sm.sha256 == sm.sha256            # recompute-on-demand is stable
    assert len(sm.sha256) == 64              # a hex sha256

    # saving again (another path) is byte-identical: canonical, not incidental
    path2 = tmp_path / "again.json"
    sm.save(path2)
    assert path.read_bytes() == path2.read_bytes()


# -- 3. liveness ---------------------------------------------------------------
def test_staleness_and_touch():
    """Fresh at birth (staleness 0), stale past the campaign's declared
    30 s lock-refresh budget, renewed by ``touch``."""
    assert LIVE_BUDGET_S == 30.0  # the declared constant (05: LOCK bullet)
    sm = SessionMap(room=_room_dict(), body=_body_dict(),
                    roster=["operator"], created_ts=1000.0, tick=1000.0)
    assert sm.staleness_s(now=1000.0) == 0.0
    assert sm.is_stale(now=1000.0) is False
    assert sm.staleness_s(now=1031.0) == 31.0
    assert sm.is_stale(now=1031.0) is True          # 31 s > 30 s budget
    assert sm.is_stale(now=1030.0) is False         # exactly at budget = fresh
    tick = sm.touch(1300.0)                          # renew the liveness stamp
    assert tick == 1300.0 and sm.tick == 1300.0
    assert sm.staleness_s(now=1305.0) == 5.0
    assert sm.is_stale(now=1305.0) is False


def test_store_dir_anchor_and_env_override(tmp_path, monkeypatch):
    """The default store is CAMPAIGN-ROOT anchored (the connectivity
    ``DEFAULT_GRAPH`` pattern — parents[1], never the process CWD) and
    ``PHIBED_SESSION_MAP_DIR`` overrides it."""
    assert DEFAULT_STORE.name == "session_map"
    assert DEFAULT_STORE.is_absolute()
    from pathlib import Path

    assert DEFAULT_STORE.parents[2].name == Path(__file__).resolve().parents[2].name
    assert DEFAULT_STORE.parents[1].name == "datasets"
    # the env fixture points the store at this test's tmp dir
    assert store_dir().is_absolute()
    assert str(tmp_path) in str(store_dir())
    with monkeypatch.context() as m:
        m.delenv("PHIBED_SESSION_MAP_DIR", raising=False)
        assert store_dir() == DEFAULT_STORE  # the anchored default returns


# -- 4. the Law-171 reading floor ------------------------------------------------
def test_missing_readings_floor_at_phi_ground():
    """MISSING readings enter the map at the φ-ground with the marker.

    THE 0-UPGRADE RULING (this test's reason to exist): even a reading of
    EXACTLY 0 is upgraded to the floor — in this physics zero is a crossing,
    never a rest state (Law 171; DBW Axiom 0), so a stored 0.0 coherence
    would be a NULL masquerading as a state. ``normalize_reading`` returns
    the φ-ground PHI_INV + ``absent_spoken: true`` (+ the honest ``given``
    marker saying what was upgraded), and the map applies it to every
    coherence READING SLOT that enters room/body.

    SCOPE NOTE: the sweep is reading-slot-scoped (the ``coherence`` key) —
    ``kappa: 0.0`` is a CONTROL PARAMETER (the Law-0030 classical limit),
    not a reading, and must sail through untouched.
    """
    rec_none = normalize_reading(None)
    assert rec_none["value"] == PHI_INV and rec_none["absent_spoken"] is True
    assert "given" not in rec_none

    rec_nan = normalize_reading(float("nan"))
    assert rec_nan["value"] == PHI_INV and rec_nan["absent_spoken"] is True

    rec_zero = normalize_reading(0)
    assert rec_zero["value"] == PHI_INV and rec_zero["absent_spoken"] is True
    assert rec_zero["given"] == 0.0  # the upgraded zero is spoken, not erased

    rec_ok = normalize_reading(0.7496544307606905)
    assert rec_ok["value"] == pytest.approx(0.7496544307606905)
    assert rec_ok["absent_spoken"] is False

    # the map sweeps room/body reading slots at construction
    body = _body_dict(structures=[
        {"name": "heart", "primary_rung": 5, "coherence": None},
        {"name": "lung", "primary_rung": 7, "coherence": float("nan")},
        {"name": "liver", "primary_rung": 6, "coherence": 0},
        {"name": "skin", "primary_rung": 4, "coherence": 0.61},
    ])
    sm = SessionMap(room=_room_dict(), body=body, roster=["operator"],
                    created_ts=1000.0, tick=1000.0)
    sts = {s["name"]: s for s in sm.body["structures"]}
    assert sts["heart"]["coherence"] == PHI_INV
    assert sts["heart"]["absent_spoken"] is True
    assert sts["lung"]["coherence"] == PHI_INV
    assert sts["lung"]["absent_spoken"] is True
    assert sts["liver"]["coherence"] == PHI_INV
    assert sts["liver"]["absent_spoken"] is True
    assert sts["liver"]["given"] == 0.0
    assert sts["skin"]["coherence"] == pytest.approx(0.61)
    assert "absent_spoken" not in sts["skin"]

    # the sweep is reading-scoped: the room's kappa=0.0 control sails through
    assert sm.room["kappa"] == 0.0
    assert "absent_spoken" not in sm.room
    # and the sweep never mutates the CALLER's dicts (the map owns its copy)
    assert body["structures"][0]["coherence"] is None
    assert math.isnan(body["structures"][1]["coherence"]) is True
    assert body["structures"][2]["coherence"] == 0

    # THE BORDER IS EXACT, NOT GREEDY (the review's Finding 1): the body
    # half's OTHER declared reading slot ``rung_coherence`` floors TOO
    # (the probed leak: a literal 0 used to pass straight through), while
    # the kappa-style control ``rung_depth`` keeps its real zero.
    bordered = _body_dict(structures=[
        {"name": "heart", "primary_rung": 5, "rung_coherence": 0,
         "rung_depth": 0, "n_match": 0},
        {"name": "lung", "primary_rung": 7, "rung_coherence": None},
    ])
    sm2 = SessionMap(room=_room_dict(), body=bordered,
                     roster=["operator"], created_ts=1000.0, tick=1000.0)
    st2 = {s["name"]: s for s in sm2.body["structures"]}
    # the rung reading: 0 enters at the phi-ground + the marker + the given
    assert st2["heart"]["rung_coherence"] == PHI_INV
    assert st2["heart"]["absent_spoken"] is True
    assert st2["heart"]["given"] == 0.0
    # ...and None likewise (same slot, same law)
    assert st2["lung"]["rung_coherence"] == PHI_INV
    assert st2["lung"]["absent_spoken"] is True
    assert "given" not in st2["lung"]
    # the kappa-style negative: a NON-reading slot keeps its real zero —
    # the border does not greedy-match every coherence-sounding neighbour
    assert st2["heart"]["rung_depth"] == 0        # NOT floated to the floor
    assert st2["heart"]["n_match"] == 0           # counts keep their zeros


# -- 5. the typed load face ------------------------------------------------------
def test_load_malformed_is_typed_error(tmp_path):
    """A malformed store file raises the TYPED ``SessionMapError`` — data,
    not a crash, at the load API (the CONSTRUCTOR still raises ValueError
    for half-maps; the load face folds those into the typed error too)."""
    garbage = tmp_path / "garbage.json"
    garbage.write_text("{not json", encoding="utf-8")
    with pytest.raises(SessionMapError):
        SessionMap.load(garbage)

    binary = tmp_path / "binary.json"   # not decodable as UTF-8
    binary.write_bytes(b"\xff\xfe{\xfe\xff}")
    with pytest.raises(SessionMapError):
        SessionMap.load(binary)

    with pytest.raises(SessionMapError):
        SessionMap.load(tmp_path / "never_written.json")

    not_an_object = tmp_path / "list.json"
    not_an_object.write_text("[1, 2, 3]", encoding="utf-8")
    with pytest.raises(SessionMapError):
        SessionMap.load(not_an_object)

    # a HALF-map on disk is a malformed MAP FILE (typed at the load API)
    half = tmp_path / "half.json"
    half.write_text(json.dumps({"room": _room_dict()}), encoding="utf-8")
    with pytest.raises(SessionMapError):
        SessionMap.load(half)

    # the typed error IS a ValueError (catchable by the broad house net)
    assert issubclass(SessionMapError, ValueError)


# -- 5b. the schema-tag check (T04 debt c) ---------------------------------------
def test_load_schema_tag_enforced(tmp_path):
    """The store's schema tag is CHECKED at load (``session_map.SCHEMA``; the
    T04 debt closing the loader's promised-but-missing check): a payload
    tagged with a FOREIGN schema — or with NO schema at all — is refused
    with the typed error NAMING BOTH tags (expected vs found; Law 171:
    the mismatch is spoken, never silently tolerated)."""
    doc = {"schema": "phibed/session-map-v0",   # a foreign tag
           "room": _room_dict(), "body": _body_dict(),
           "roster": ["operator"], "created_ts": 1000.0, "tick": 1000.0}
    wrong_tag = tmp_path / "wrong_tag.json"
    wrong_tag.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(SessionMapError) as foreign:
        SessionMap.load(wrong_tag)
    msg = str(foreign.value)
    assert "phibed/session-map-v1" in msg      # the EXPECTED tag, named
    assert "phibed/session-map-v0" in msg      # the FOUND tag, named

    # an ABSENT tag is the same refusal — found is spoken as absent (null)
    del doc["schema"]
    no_tag = tmp_path / "no_tag.json"
    no_tag.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(SessionMapError) as absent:
        SessionMap.load(no_tag)
    msg2 = str(absent.value)
    assert "phibed/session-map-v1" in msg2
    assert "None" in msg2 or "absent" in msg2.lower()


# -- 5c. the same-ms store tiebreaker (T04 debt d) --------------------------------
def test_default_store_path_same_ms_tiebreaker():
    """Two maps born within the SAME millisecond get DISTINCT store files:
    the name carries an 8-hex ``uuid4`` tiebreaker tail after the
    millisecond stamp (deterministic content digests were considered and
    refused in the docstring — the sha is not computable pre-save), so a
    refresh burst never dangles one file under the other."""
    import re
    from datetime import datetime, timezone
    created = 1700000000.123456
    stamp = datetime.fromtimestamp(created, tz=timezone.utc)\
        .strftime("%Y%m%dT%H%M%S.%f")[:-3]
    p1 = default_store_path(created)
    p2 = default_store_path(created)
    assert p1 != p2                            # never the same dangling file
    prefix = f"session_map_{stamp}Z_"
    assert p1.name.startswith(prefix)          # the ms stamp is intact
    assert p2.name.startswith(prefix)
    tail1 = p1.name[len(prefix):]
    tail2 = p2.name[len(prefix):]
    assert re.fullmatch(r"[0-9a-f]{8}\.json", tail1)
    assert re.fullmatch(r"[0-9a-f]{8}\.json", tail2)
    assert tail1 != tail2
    # both land in the (env-overridable) store dir, ready to be written+read
    assert p1.parent == store_dir()
    assert p2.parent == store_dir()


# ----------------------------------------------------------------------------
# Part B — the ``map`` CLI face (the fusion of the three lanes + the seal)
# ----------------------------------------------------------------------------
def _write_v1_fixture(path, n_packets=64, n_subcarriers=32,
      module="wifi6e-ap", certified=True):
    """A phibed-csi-v1 JSON fixture (the documented format; replicated from
    ``phibed/sniffer/tests/test_room.py::_write_v1_fixture``)."""
    import numpy as np
    rng = np.random.default_rng(1900)
    packets = []
    for i in range(n_packets):
        csi = [[float(rng.random()), float(rng.random())]
               for _ in range(n_subcarriers)]
        packets.append({"timestamp": i * 0.01, "rssi_dbm": -50.0, "csi": csi})
    doc = {"format": "phibed-csi-v1", "module": module,
           "certified": certified, "channel_hz": 299792458.0 / 0.125,
           "bandwidth_hz": 20e6, "packets": packets}
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


from contextlib import contextmanager  # noqa: E402


@contextmanager
def _map_cli():
    """A CLI with an isolated chain (the ``room`` tests' pattern)."""
    from pathlib import Path
    from phibed.cli import PhibedCLI
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        yield PhibedCLI(chain_path=Path(td) / "chain.jsonl",
                        chain_dir=Path(td) / "sessions")


def _chain_tail_from(chain_path) -> dict:
    """The chain's last sealed receipt (parsed) — the kind is read back
    from the file, not trusted from the return dict."""
    from pathlib import Path
    lines = [ln for ln
             in Path(chain_path).read_text(encoding="utf-8").splitlines()
             if ln.strip()]
    return json.loads(lines[-1])


def test_cli_map_seals_receipt(tmp_path):
    """``map --source <fixture>`` fuses the room + body + roster into ONE
    joint map, STORES it under the session-map store, SPEAKS its faces and
    downgrades, and SEALS a ``session-map`` receipt (WAV-bound)."""
    from pathlib import Path
    from phibed.cli import COMMANDS
    from phibed.session_map import SessionMap

    assert "map" in COMMANDS
    fixture = _write_v1_fixture(tmp_path / "csi_fixture.json")
    with _map_cli() as cli:
        result = cli.command(["map", "--source", str(fixture)])
        # the sealed receipt, read from the chain WHILE the store lives
        tail = _chain_tail_from(cli.chain.path)
    assert "error" not in result, result

    # the joint map, both halves, born live
    assert result["session_map"]["room"]
    assert result["session_map"]["body"]
    assert result["staleness_s"] == 0.0
    sm = SessionMap.load(Path(result["map_file"]))
    assert sm.has_room and sm.has_body
    assert result["map_sha256"] == sm.sha256

    # the faces + the roster are SPOKEN (Law 171), downgrades named
    assert result["room_source"]
    assert "atlas" in result["body_source"].lower()
    assert isinstance(result["roster"], list) and len(result["roster"]) >= 1
    assert all(isinstance(r, str) for r in result["roster"])
    assert result["roster_source"]

    # the SEALED session-map receipt (kind read back from the chain file)
    assert tail["report"]["kind"] == "session-map"
    assert tail["report"]["session_map"]["room"]
    assert tail["input"]["sha256"]


def test_cli_map_without_room_truth_refuses(tmp_path, monkeypatch):
    """No source + no registered baseline -> the map REFUSES with the SEALED
    ``R2_MAP_ROOM_ABSENT_REFUSED`` receipt: the session cannot scan-blind
    (the owner's Stage-1 rule, spoken — Law 171)."""
    monkeypatch.setenv("PHIBED_BASELINE_STORE",
                       str(tmp_path / "empty_registry.json"))
    with _map_cli() as cli:
        result = cli.command(["map"])
    assert result["session_map"] is None
    assert (result["refusal"]["report"]["refusal"]["code"]
            == "R2_MAP_ROOM_ABSENT_REFUSED")
    assert result["refusal"]["hash"]
    assert result["receipt"]["seq"] == result["refusal"]["seq"]
    assert "cannot scan-blind" in result["note"]


def test_cli_map_stored_baseline_room_face(tmp_path):
    """The STORED room face (Minor 5): with NO ``--source`` and an ACTIVE
    registered baseline, the map builds its room half FROM that capture
    and SAYS so — the session still gets its room truth, never scan-blind,
    never a silent upgrade of provenance (Law 171)."""
    from phibed.sniffer.baseline_store import register_baseline
    fixture = _write_v1_fixture(tmp_path / "empty_room_base.json")
    rec = register_baseline(fixture, "review-room", roster=["tester"])
    with _map_cli() as cli:
        result = cli.command(["map"])
        tail = _chain_tail_from(cli.chain.path)
    assert "error" not in result, result
    assert result["session_map"] is not None
    assert result["session_map"]["room"]          # the joint rule still holds
    # WHICH room truth: the stored face, spoken on the output
    assert result["room_source"].startswith("registered-baseline")
    br = result["baseline_registry"]
    assert br is not None and br["label"] == "review-room"
    assert br["sha256"] == rec["sha256"]
    assert "tester" in (br["roster"] or [])
    # the receipt carries the same registry identity (sealed, WAV-bound)
    assert tail["report"]["kind"] == "session-map"
    assert (tail["report"]["baseline_registry"]["sha256"]
            == rec["sha256"])
