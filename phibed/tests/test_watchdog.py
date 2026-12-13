# phibed/tests/test_watchdog.py
# -*- coding: utf-8 -*-
"""The MAP-LIVENESS WATCHDOG + the stale-dispatch refusal wall (T04; DoD
Stage 4).

The owner's Stage-4 words (verbatim): "The echolocation map stays live the
whole session, so the bed knows where everything in the room is — and where
every nanoid is — at every moment."

T03 gave the SessionMap staleness SEMANTICS (``is_stale`` /
``LIVE_BUDGET_S``); nothing ENFORCED liveness during a working session.
These tests pin the enforcement:

 * ``Watchdog.refresh`` re-rooms the map through an INJECTED callback (the
   test-seams rule — no real network, no real sleeps), touches the tick and
   saves ATOMICALLY through ``SessionMap.save`` (test 1);
 * ``assert_live_for_dispatch`` is the refusal wall: silent while fresh,
   raising the typed ``MapStale`` (map sha + staleness aboard) strictly
   past the 30 s budget, with ``touch`` renewing the lease (test 2);
 * a refresh FAILURE is recorded on the map (``tick_errors``, capped) —
   never fatal, never a fabricated fresh room: the map simply ages and the
   wall speaks (test 3, Law 171: absent is spoken);
 * the daemon loop beats on the injected clock, stops on the event, and
   NEVER raises outward (test 4);
 * the ``map --require-live`` CLI face is the wired CONSUMER: a stale map
   seals ``R2_MAP_STALE_REFUSED`` (test 5) while a born-live map passes
   trivially (test 5b) — the pattern every T08+ dispatch path inherits.

ENV ISOLATION: the same per-test store-dir + baseline-registry fixture the
session-map suite runs (never the live ``datasets/`` files).
"""
from __future__ import annotations

import threading

import pytest

from phibed import session_map as sm_mod
from phibed.session_map import LIVE_BUDGET_S, MapStale, SessionMap, Watchdog
from phibed.tests.test_session_map import (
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


def _born_map() -> SessionMap:
    """A joint map born at a FIXED epoch (deterministic staleness math)."""
    return SessionMap(room=_room_dict(), body=_body_dict(),
                      roster=["operator"], created_ts=1000.0, tick=1000.0)


# -- 1. refresh: the injected re-room ------------------------------------------
def test_refresh_updates_room_touches_and_saves(tmp_path):
    """``refresh`` calls the INJECTED room callback, folds the returned room
    into the map (the map's sha EVOLVES), touches the tick, and saves
    ATOMICALLY to the store path — a file re-read matches the refreshed map."""
    sm = _born_map()
    store = tmp_path / "map_store.json"
    sm.save(store)
    new_room = _room_dict(detected={"count": 1, "sources": ["ap-east"]})

    wd = Watchdog(sm, lambda: new_room, store_path=store)
    sha_before = wd.sm.sha256
    tick_before = wd.sm.tick

    sha_after = wd.refresh(now=2000.0)

    # the room half is the CALLBACK's room, folded live
    assert wd.sm.room["detected"]["count"] == 1
    assert wd.sm.room["detected"]["sources"] == ["ap-east"]
    # the tick is TOUCHED to the declared instant; the birth is preserved
    assert wd.sm.tick == 2000.0
    assert wd.sm.created_ts == 1000.0
    # the map's identity evolved (a refreshed map is NOT the old map)
    assert sha_after != sha_before
    assert wd.sm.sha256 == sha_after
    # and the ATOMIC SAVE happened: the file re-read IS the refreshed map
    loaded = SessionMap.load(store)
    assert loaded.sha256 == sha_after
    assert loaded.room["detected"]["count"] == 1
    assert loaded.tick == 2000.0
    # nothing fabricated: a refresh touches no error slot
    assert wd.sm.tick_errors == []
    assert tick_before == 1000.0  # (guard: the fixture tick, for the record)


# -- 2. the refusal wall ---------------------------------------------------------
def test_assert_live_raises_past_budget_then_touch_renews():
    """``assert_live_for_dispatch`` returns the staleness while the map is
    inside the budget, raises the typed ``MapStale`` STRICTLY past it (the
    exception carries the map sha + the staleness), and a ``touch`` renews
    the liveness lease."""
    assert LIVE_BUDGET_S == 30.0  # the campaign's declared budget, cited
    sm = _born_map()
    wd = Watchdog(sm, lambda: _room_dict())

    # fresh: the wall is SILENT and hands back the measured staleness
    assert wd.assert_live_for_dispatch(now=1010.0) == pytest.approx(10.0)
    assert wd.assert_live_for_dispatch(now=1030.0) == pytest.approx(30.0)

    # past the budget: MapStale, speaking the map's identity + the age
    with pytest.raises(MapStale) as caught:
        wd.assert_live_for_dispatch(now=2000.0)
    exc = caught.value
    assert exc.staleness_s == pytest.approx(1000.0)
    assert exc.map_sha == sm.sha256
    assert sm.sha256[:16] in str(exc)       # the sha is SPOKEN (Law 171)
    assert "stale" in str(exc).lower()
    # the typed error rides the house broad net (RuntimeError family, and
    # every reasonable except-clause still catches it as Exception)
    assert isinstance(exc, RuntimeError)

    # the renewal: touch, and the wall goes silent again
    sm.touch(2000.0)
    assert wd.assert_live_for_dispatch(now=2005.0) == pytest.approx(5.0)


def test_stale_message_names_raised_budget():
    """THE RAISED BUDGET IS THE SPOKEN BUDGET (Minor 3): a watchdog with a
    tightened ``budget_s`` raises ``MapStale`` whose message (and
    ``budget_s`` attribute) carries THAT budget — never the module
    default's 30.0s."""
    sm = _born_map()
    wd = Watchdog(sm, lambda: _room_dict(), budget_s=5.0)
    with pytest.raises(MapStale) as caught:
        wd.assert_live_for_dispatch(now=1010.0)   # 10 s stale > 5 s budget
    exc = caught.value
    assert exc.budget_s == 5.0
    assert "5.0s" in str(exc)
    assert "30.0s" not in str(exc)
    assert exc.staleness_s == pytest.approx(10.0)


# -- 3. the refresh FAILURE is recorded, never fatal -----------------------------
def test_refresh_failure_recorded_not_fatal(tmp_path):
    """When the room callback RAISES, the watchdog records the failure on the
    map's ``tick_errors`` slot ({utc, detail}, capped at 8) — it does NOT
    die, does NOT fabricate a fresh room, and does NOT touch the tick: the
    map simply AGES and the refusal wall will speak (absent is spoken,
    Law 171)."""
    store = tmp_path / "map_store.json"
    sm = _born_map()
    room_before = sm.room
    wd = Watchdog(sm, lambda: (_ for _ in ()).throw(
        RuntimeError("the antenna fell off")), store_path=store)

    out = wd.refresh(now=2000.0)

    # nothing was faked: same map, same room, same tick — it just AGES
    assert out == sm.sha256
    assert wd.sm.room == room_before
    assert wd.sm.tick == 1000.0
    assert wd.sm.staleness_s(now=3000.0) == pytest.approx(2000.0)

    # the failure is SPOKEN on the error slot (utc + detail)
    errs = wd.sm.tick_errors
    assert len(errs) == 1
    assert errs[0]["utc"] == pytest.approx(2000.0)
    assert "the antenna fell off" in errs[0]["detail"]

    # the cap: eight records, the OLDEST falling off the end
    for i in range(12):
        wd.refresh(now=2001.0 + i)
    assert len(wd.sm.tick_errors) == 8
    details = [e["detail"] for e in wd.sm.tick_errors]
    assert all("the antenna fell off" in d for d in details)
    utcs = [e["utc"] for e in wd.sm.tick_errors]
    assert utcs[0] == pytest.approx(2005.0)   # the first four aged off
    assert utcs[-1] == pytest.approx(2012.0)

    # and the store file still round-trips the error slot honestly
    wd.sm.save(store)
    loaded = SessionMap.load(store)
    assert len(loaded.tick_errors) == 8


def test_refresh_save_failure_leaves_old_map(tmp_path):
    """THE SAVE-FAILURE CLASS (Minor 2 — the failure clause made literally
    true for BOTH classes): the fresh map is saved BEFORE the swap, so a
    failing store leaves the watched map UNTOUCHED — the OLD map (same
    object, same sha, same tick, same room) survives, the failure rides
    ``tick_errors``, and the returned sha is the OLD map's. No fabrication,
    aging honest."""
    blocker = tmp_path / "store_blocker"
    blocker.mkdir()                       # a DIRECTORY where the file would go
    sm = _born_map()
    wd = Watchdog(
        sm, lambda: _room_dict(detected={"count": 9, "sources": []}),
        store_path=blocker)
    out = wd.refresh(now=2000.0)
    # no swap: the OLD map object stays in the dog's grip (a swap would
    # have leaked the FRESH map — tick 2000, count 9 — into wd.sm)
    assert wd.sm is sm
    assert out == wd.sm.sha256            # the OLD map's OWN (spoken) sha
    assert wd.sm.tick == 1000.0           # the tick did NOT renew
    assert wd.sm.room["detected"]["count"] == 0   # no fabricated room folded
    errs = wd.sm.tick_errors
    assert len(errs) == 1
    assert errs[0]["utc"] == pytest.approx(2000.0)
    detail = errs[0]["detail"]
    assert detail.split(":", 1)[0]        # the record speaks "<ExcType>: ..."
    # the save's own failure, portably named (Windows denies the access;
    # POSIX calls the destination a directory)
    assert ("denied" in detail.lower()) or ("directory" in detail.lower())


# -- 4. the daemon loop ------------------------------------------------------------
def test_daemon_beats_and_stops(tmp_path):
    """``beat_forever`` beats on the INJECTED clock (no real sleeps beyond
    the event wait), refreshes every ``refresh_interval_s``, and stops
    CLEANLY when the event sets — the loop never raises outward."""
    stop = threading.Event()
    beats = {"n": 0}

    def room_fn():
        beats["n"] += 1
        if beats["n"] >= 2:
            stop.set()
        return _room_dict(detected={"count": beats["n"], "sources": []})

    clock = {"t": 0.0}

    def now_fn():
        clock["t"] += 0.01
        return clock["t"]

    sm = _born_map()
    store = tmp_path / "beat_store.json"
    wd = Watchdog(sm, room_fn, store_path=store, refresh_interval_s=0.05)
    wd.beat_forever(stop, now_fn=now_fn)

    assert beats["n"] == 2          # exactly the two beats, then the stop
    assert stop.is_set()
    assert wd.sm.room["detected"]["count"] == 2
    assert wd.sm.tick_errors == []  # a healthy beat never invents an error
    loaded = SessionMap.load(store)
    assert loaded.room["detected"]["count"] == 2


# -- 5. the wired consumer: ``map --require-live`` ---------------------------------
def test_cli_map_require_live_seals_stale_refusal(tmp_path):
    """``map --require-live`` on a STALE map seals the ``R2_MAP_STALE_REFUSED``
    receipt (the house grammar) — the proof consumer for the T08+ dispatch
    paths. The map's tick is aged through the assembly seam (the one
    construction point), never by sleeping."""
    fixture = _write_v1_fixture(tmp_path / "csi_fixture.json")
    with _map_cli() as cli:
        def stale_birth(room_map, body, roster, now):
            return sm_mod.SessionMap(room=room_map, body=body,
                                     roster=roster, created_ts=now,
                                     tick=now - 999.0)
        cli._assemble_session_map = stale_birth
        result = cli.command(["map", "--source", str(fixture),
                              "--require-live"])
        tail = _chain_tail_from(cli.chain.path)
    refusal = result["refusal"]["report"]["refusal"]
    assert refusal["code"] == "R2_MAP_STALE_REFUSED"
    assert "stale" in refusal["reason"].lower()
    assert "999" in refusal["reason"]        # the measured staleness, spoken
    assert result["session_map"] is None
    assert result["note"] == refusal["reason"]
    # the refusal is SEALED on the chain (the standard grammar)
    assert tail["report"]["refusal"]["code"] == "R2_MAP_STALE_REFUSED"
    assert tail["input"]["sha256"]


def test_cli_map_require_live_passes_when_fresh(tmp_path):
    """The trivially-fresh birth (the flag's everyday fate): a just-born map
    is 0 s stale — the wall stays silent and the map command returns its
    normal sealed receipt."""
    fixture = _write_v1_fixture(tmp_path / "csi_fixture.json")
    with _map_cli() as cli:
        result = cli.command(["map", "--source", str(fixture),
                              "--require-live"])
    assert "error" not in result, result
    assert "refusal" not in result
    assert result["session_map"]["room"]
    assert result["map_sha256"]
    assert result["staleness_s"] == 0.0
