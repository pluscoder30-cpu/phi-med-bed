# phibed/tests/test_recall.py
# -*- coding: utf-8 -*-
"""THE RECALL + CENSUS CLOSE-OUT (T11; LC-07 close-out arm; DoD Stage 5 close).

The nanoids went out, worked, and come HOME. Recall walks every in-flight/
working soul back (roster marks RETURNED), the census closes BALANCED —
out == in, the owner's accounting law verbatim: *served + owed == granted*
(Law 7) — a delta verification is attached when maps are handed over, and
the whole account seals as evidence. An unbalanced close is POSSIBLE but
SPOKEN: a lost soul is a reportable event, never a silent one; the DEFAULT
happy path balances.

DoD Stage 5 (the owner's words, verbatim): "After the nanoids do their
work, the bed MEASURES whether the subject moved in the planned direction
— rung by rung, structure by structure — and shows the measured delta."

TESTS:

 1. happy path: dispatch-shaped roster (issue x3 -> WORKING) loaded from a
    saved store -> recall -> all RETURNED, out == in == 3, balanced True,
    census + recall receipts sealed (captured sealer), ladder walked
    LAWFULLY (WORKING souls gain one mark; IN_FLIGHT souls gain
    IN_FLIGHT->WORKING->RETURNED — every mark ONE adjacent rung, no skip);
 2. mixed states (ISSUED / IN_FLIGHT / WORKING / RETURNED in one store):
    only non-returned souls are touched — the already-home row appears in
    no mark, the others walk their exact remaining rungs;
 3. already-closed idempotence: a fully-RETURNED store saved POST-close
    (the census-sealed flag rode the save) re-recalls with
    ``already_closed: True`` — balances instantly, seals NO duplicate
    census receipt; the never-closed twin DOES seal (the first census);
    the hinge is PINNED: a None-returning sealer leaves the latch DOWN
    (the seal stays owed — the receipt, not the attempt, latches);
 4. measurement attach: flat dicts, SessionMap BODY dicts, and REAL
    SessionMaps all yield ``measurement["verdict"]``; absent maps ->
    ``measurement: None`` + SPOKEN (absent is spoken, not failed);
 5. store unreadable -> ``R2_RECALL_STORE_UNREADABLE_REFUSED`` returned as
    DATA with the path + cause spoken (missing file; wrong-schema tag;
    non-JSON garbage — the roster store error class underneath);
 6. the receipts go through a REAL chain-isolated ReceiptChain behind a
    REAL session (T07's pattern): census-kind first, recall-kind second,
    counts inside, the chain verifies clean;
 7. no-fake-return proof: every mark the engine makes is ONE adjacent
    ladder rung (state order +1, chained from->to), and a soul whose walk
    is refused stays EXACTLY where it was — the close refusal
    ``R2_NANOID_CENSUS_UNBALANCED_REFUSED`` is CAUGHT and spoken with both
    counts, the account open and the debt named;
 8. edges: the empty roster closes trivially balanced with ``recalled: []``
    spoken; a passed transport is HELD ASIDE (recall flies no wire); the
    injected ``now`` lands in the recall receipt as provenance.

ENV ISOLATION: the roster store dir is pointed at a per-test tmp dir via
``PHIBED_NANOID_ROSTER_DIR`` (the T07 fixture pattern) and the root
conftest isolates ``PHIBED_FIELD_STATE``; the chain-isolated ReceiptChain
and the real Session live wholly under ``tmp_path``. No sleeps anywhere:
the SessionMaps are constructed with injected ticks (the T09 pattern).
"""
from __future__ import annotations

import json

import pytest

from phibed.nanoid.roster import (
    IN_FLIGHT,
    ISSUED,
    RETURNED,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    R2_NANOID_TRANSITION_REFUSED,
    STATES,
    STATE_ORDER,
    WORKING,
    Roster,
    TransitionRefused,
)
from phibed.recall import R2_RECALL_STORE_UNREADABLE_REFUSED, recall


@pytest.fixture(autouse=True)
def _isolated_roster_env(tmp_path, monkeypatch):
    """Per-test roster store dir (never the live files; the T07 pattern)."""
    monkeypatch.setenv("PHIBED_NANOID_ROSTER_DIR",
                       str(tmp_path / "nanoid_rosters"))


# -- builders -----------------------------------------------------------------
def _flight_roster(plan_id: str, states: list, n_started: int = 1):
    """A roster whose souls sit at exactly the requested rungs."""
    r = Roster(plan_id=plan_id)
    nids = []
    for i, st in enumerate(states, start=n_started):
        nid = r.issue(step_seq=i, technique="ping_listen", rung=5,
                      digit=(i % 9) + 1, variant="external-heal",
                      structure=f"struct{i}")
        for nxt in STATES[1:STATE_ORDER[st] + 1]:
            r.mark(nid, nxt)
        nids.append(nid)
    return r, nids


def _save(r: Roster, tmp_path, name="roster.json"):
    path = tmp_path / name
    r.save(path)
    return path


def _marks_for(out: dict, nid: str) -> list:
    """The engine's walk marks for ONE soul, in order."""
    return [m for m in out["marks"] if m["nanoid_id"] == nid]


def _assert_adjacent(marks: list) -> None:
    """Every mark is ONE adjacent forward rung, chained from->to."""
    for m in marks:
        assert STATE_ORDER[m["to"]] == STATE_ORDER[m["from"]] + 1
    for prev, nxt in zip(marks, marks[1:]):
        assert nxt["from"] == prev["to"]


class _CapturingSession:
    """A session-shaped stand-in exposing the SAME door a phibed Session
    has: ``_seal(report)``. When a real chain is aboard the REAL receipt
    seal runs beneath (ReceiptChain.append — hash, linkage, JSONL); with
    no chain it merely captures, the T07 capturing-stub pattern."""

    def __init__(self, chain=None):
        self.chain = chain
        self.receipts: list = []

    def _seal(self, report: dict) -> dict:
        if self.chain is not None:
            receipt = self.chain.append(report)
        else:
            receipt = {"captured": True, "report": report}
        self.receipts.append(receipt)
        return receipt


# -- 1. the happy path: the swarm comes home, the census balances -------------
def test_recall_walks_three_working_souls_home_balanced(tmp_path):
    r, nids = _flight_roster("P-REC1", [WORKING] * 3)
    path = _save(r, tmp_path)
    ses = _CapturingSession()

    out = recall(path, session=ses)

    assert out["ok"] is True
    assert out["store"] == str(path)
    assert out["counts_before"] == {"out": 3, "in": 0}
    assert out["counts_after"] == {"out": 3, "in": 3}
    assert out["balanced"] is True
    assert sorted(out["recalled"]) == sorted(nids)
    assert out["already_closed"] is False
    assert out["refusal"] is None

    # the ladder walked LAWFULLY: one mark per soul, the exact next rung
    for nid in nids:
        marks = _marks_for(out, nid)
        assert [(m["from"], m["to"]) for m in marks] == [(WORKING, RETURNED)]
        _assert_adjacent(marks)

    # both receipts sealed through the session's seal door, census first
    kinds = [rc["report"]["kind"] for rc in ses.receipts]
    assert kinds == ["nanoid-census", "recall"]
    census = out["census_receipt"]["report"]
    assert census["counts"] == {"out": 3, "in": 3}
    assert census["balanced"] is True
    recall_rc = out["receipt"]["report"]
    assert recall_rc["kind"] == "recall"
    assert recall_rc["counts_after"] == {"out": 3, "in": 3}
    assert recall_rc["recalled"] == out["recalled"]
    # the loaded store speaks its unbound map honestly (Law 171)
    assert any("map-unbound" in s for s in out["spoken"])


def test_recall_walks_in_flight_souls_two_rungs(tmp_path):
    """An IN_FLIGHT soul crosses TWO marks — never the WORKING->RETURNED
    shortcut, never a stage-skip: the ladder's own law holds at recall."""
    r, (nid,) = _flight_roster("P-REC1b", [IN_FLIGHT])
    path = _save(r, tmp_path)

    out = recall(path)

    marks = _marks_for(out, nid)
    assert [(m["from"], m["to"]) for m in marks] == [
        (IN_FLIGHT, WORKING), (WORKING, RETURNED)]
    _assert_adjacent(marks)
    assert out["counts_after"] == {"out": 1, "in": 1}


# -- 2. mixed states: only non-returned souls are touched ---------------------
def test_recall_touches_only_non_returned_rows(tmp_path):
    r, (home, issued, inflight, worker) = _flight_roster(
        "P-REC2", [RETURNED, ISSUED, IN_FLIGHT, WORKING])
    path = _save(r, tmp_path)

    out = recall(path)

    assert out["recalled"] == [issued, inflight, worker]
    assert _marks_for(out, home) == []          # the home soul: untouched
    _assert_adjacent(_marks_for(out, issued))
    assert [(m["from"], m["to"])
            for m in _marks_for(out, issued)] == [
        (ISSUED, IN_FLIGHT), (IN_FLIGHT, WORKING), (WORKING, RETURNED)]
    _assert_adjacent(_marks_for(out, inflight))
    _assert_adjacent(_marks_for(out, worker))
    assert out["counts_before"] == {"out": 4, "in": 1}
    assert out["counts_after"] == {"out": 4, "in": 4}
    # the already-home soul is SPOKEN, never silently absorbed
    assert any("already home" in s for s in out["spoken"])
    # no session bound: both receipt absences are spoken (Law 171)
    assert out["receipt"] is None
    assert out["census_receipt"] is None
    assert any("no session" in s.lower() for s in out["spoken"])


# -- 3. the already-closed idempotence ruling ---------------------------------
def test_already_closed_store_rerecalls_without_duplicate_seal(tmp_path):
    """The IDEMPOTENCE RULING (the flag design): a fully-RETURNED store
    whose census receipt was ALREADY sealed re-recalls with
    ``already_closed: True`` — it balances instantly, speaks once, and
    seals NO duplicate census receipt (one census per flight, T06)."""
    r, _ = _flight_roster("P-REC3", [WORKING] * 2)
    for row in r.rows():
        r.mark(row["nanoid_id"], RETURNED)
    first_ses = _CapturingSession()
    r.close(receipt_sealer=first_ses._seal)    # the census was sealed THEN
    assert r.census_sealed is True
    path = _save(r, tmp_path)

    ses = _CapturingSession()
    out = recall(path, session=ses)

    assert out["ok"] is True
    assert out["already_closed"] is True
    assert out["balanced"] is True             # balances INSTANTLY
    assert out["recalled"] == []
    assert out["counts_after"] == {"out": 2, "in": 2}
    assert out["census_receipt"] is None       # no duplicate census seal
    # exactly ONE receipt this time: the recall-kind receipt, spoken once
    assert [rc["report"]["kind"] for rc in ses.receipts] == ["recall"]
    assert any("already closed" in s.lower() for s in out["spoken"])


def test_all_returned_but_never_closed_still_seals_first_census(tmp_path):
    """The 'unless none was sealed' arm: an all-RETURNED store with no
    census yet seals its FIRST census receipt through recall."""
    r, _ = _flight_roster("P-REC3b", [WORKING] * 2)
    for row in r.rows():
        r.mark(row["nanoid_id"], RETURNED)
    assert r.census_sealed is False            # never closed
    path = _save(r, tmp_path)

    ses = _CapturingSession()
    out = recall(path, session=ses)

    assert out["already_closed"] is False
    assert out["balanced"] is True
    assert [rc["report"]["kind"]
            for rc in ses.receipts] == ["nanoid-census", "recall"]


def test_census_sealed_flag_roundtrips_and_defaults_false(tmp_path):
    """The MINIMAL sanctioned roster flag: ``census_sealed`` is set by a
    close that SEALED, persists in the store JSON, restores on load, stays
    False for a sealer-less close, and defaults False for pre-flag stores
    (backward compatibility — spoken in the code, never healed silently)."""
    r, _ = _flight_roster("P-REC3c", [WORKING])
    nid = r.rows()[0]["nanoid_id"]
    r.mark(nid, RETURNED)

    r.close()                                   # no sealer: nothing sealed
    assert r.census_sealed is False
    path = _save(r, tmp_path, "flagless.json")
    assert Roster.load(path).census_sealed is False

    ses = _CapturingSession()
    r.close(receipt_sealer=ses._seal)           # sealed: the flag latches
    assert r.census_sealed is True
    path2 = _save(r, tmp_path, "flagged.json")
    doc = json.loads(path2.read_text(encoding="utf-8"))
    assert doc["census_sealed"] is True
    assert Roster.load(path2).census_sealed is True

    # a pre-flag store (no key) loads False — the honest default
    del doc["census_sealed"]
    (tmp_path / "legacy.json").write_text(
        json.dumps(doc, indent=2), encoding="utf-8")
    assert Roster.load(tmp_path / "legacy.json").census_sealed is False


def test_none_returning_sealer_leaves_the_latch_down(tmp_path):
    """THE HINGE, PINNED: the flag latches only when a census RECEIPT
    actually reached the world (`receipt is not None`). A sealer that
    returns None (a sealer with no return channel) closes balanced but
    leaves ``census_sealed`` False — the seal stays OWED, spoken on the
    report, and the first capable closer still seals the first census
    (never a phantom latch, never a duplicate)."""
    r, _ = _flight_roster("P-REC3d", [WORKING])
    nid = r.rows()[0]["nanoid_id"]
    r.mark(nid, RETURNED)

    out = r.close(receipt_sealer=lambda report: None)
    assert out["receipt"] is None             # nothing reached the world
    assert r.census_sealed is False           # the latch stays DOWN

    # and the owed seal is still collectable: the next capable closer
    # seals the FIRST census (already-closed face never triggers early)
    path = _save(r, tmp_path, "owed.json")
    ses = _CapturingSession()
    recalled_out = recall(path, session=ses)
    assert recalled_out["already_closed"] is False
    assert [rc["report"]["kind"]
            for rc in ses.receipts] == ["nanoid-census", "recall"]


# -- 4. the measured delta attaches (T10 pass-through) ------------------------
_PLAN = {"struct1": {"target_state": "heal_to_0.95", "rung": 5}}
_BEFORE = {"struct1": 0.749654}
_AFTER = {"struct1": 0.949966}


def _one_worker_store(tmp_path):
    r, (nid,) = _flight_roster("P-REC4", [WORKING])
    return _save(r, tmp_path), nid


def test_measurement_attaches_flat_dicts(tmp_path):
    path, _ = _one_worker_store(tmp_path)
    out = recall(path, before_map=dict(_BEFORE), after_map=dict(_AFTER),
                 plan=dict(_PLAN))
    assert out["measurement"] is not None
    assert out["measurement"]["verdict"] == "VERIFIED"
    assert out["measurement"]["structures"]["struct1"]["delta"] > 0
    assert out["receipt"] is None               # no session: spoken absent
    assert out["balanced"] is True


def test_measurement_attaches_body_dicts(tmp_path):
    """A SessionMap BODY dict ({"structures": [...]}) rides the SAME
    verify_delta wire face — the lift is verify_delta's own, never ours."""
    path, _ = _one_worker_store(tmp_path)
    body_before = {"schema": "phibed/session-map-body-v1", "n_structures": 1,
                   "structures": [{"name": "struct1", "concept_id": "FMAS1",
                                   "primary_rung": 5,
                                   "rung_coherence": 0.749654}]}
    body_after = dict(body_before,
                      structures=[dict(body_before["structures"][0],
                                       rung_coherence=0.949966)])
    out = recall(path, before_map=body_before, after_map=body_after,
                 plan=dict(_PLAN))
    assert out["measurement"]["verdict"] == "VERIFIED"


def test_measurement_attaches_real_session_maps(tmp_path):
    from phibed.session_map import SessionMap

    def _room():
        return {"kappa": 0.0,
                "boundaries": {"bounded": True, "first_tap_m": 14.9896229,
                               "last_tap_m": 22.4844344,
                               "delay_spread_m": 7.4948114},
                "coherence_transport": {"law": "Law 189", "n_reflectors": 2,
                                        "reflectors": []},
                "detected": {"count": 0, "sources": []}}

    def _body(coh):
        return {"schema": "phibed/session-map-body-v1", "n_structures": 1,
                "structures": [{"name": "struct1", "concept_id": "FMAS1",
                                "primary_rung": 5, "rung_coherence": coh}]}

    sm_before = SessionMap(room=_room(), body=_body(0.749654),
                           roster=["operator"], created_ts=1000.0,
                           tick=1000.0)      # injected ticks, no sleeps
    sm_after = SessionMap(room=_room(), body=_body(0.949966),
                          roster=["operator"], created_ts=2000.0,
                          tick=2000.0)
    path, _ = _one_worker_store(tmp_path)
    out = recall(path, before_map=sm_before, after_map=sm_after,
                 plan=dict(_PLAN))
    assert out["measurement"]["verdict"] == "VERIFIED"
    assert any("measure" in s.lower() for s in out["spoken"])


def test_measurement_absent_is_none_and_spoken(tmp_path):
    path, _ = _one_worker_store(tmp_path)
    out = recall(path)
    assert out["measurement"] is None
    assert any(("measurement" in s.lower() and "spoken" in s.lower())
               for s in out["spoken"])

    half = recall(path, before_map=dict(_BEFORE))   # a one-sided handover
    assert half["measurement"] is None
    assert any("after_map" in s for s in half["spoken"])


# -- 5. the unreadable store: refusal as DATA ---------------------------------
def test_missing_store_refuses_as_data(tmp_path):
    out = recall(tmp_path / "absent.json")
    assert out["ok"] is False
    assert out["refused"] is True
    assert out["code"] == R2_RECALL_STORE_UNREADABLE_REFUSED
    assert out["refusal"]["code"] == R2_RECALL_STORE_UNREADABLE_REFUSED
    assert out["refusal"]["path"] == str(tmp_path / "absent.json")
    assert "unreadable" in out["reason"]
    assert any(R2_RECALL_STORE_UNREADABLE_REFUSED in s for s in out["spoken"])
    assert out["recalled"] == [] and out["balanced"] is None


def test_wrong_schema_store_refuses_with_cause_named(tmp_path):
    bad = tmp_path / "bad_schema.json"
    bad.write_text(json.dumps({"schema": "some/other-lane-v1",
                               "plan_id": "P", "seq": 0, "rows": []}),
                   encoding="utf-8")
    out = recall(bad)
    assert out["ok"] is False
    assert out["code"] == R2_RECALL_STORE_UNREADABLE_REFUSED
    assert "schema" in out["reason"]           # the cause, spoken


def test_garbage_store_refuses_as_data(tmp_path):
    bad = tmp_path / "garbage.json"
    bad.write_bytes(b"{not json at all")
    out = recall(bad)
    assert out["ok"] is False
    assert out["code"] == R2_RECALL_STORE_UNREADABLE_REFUSED
    assert out["refusal"]["reason"]            # the underlying cause rides


# -- 6. the receipts through a REAL chain-isolated ReceiptChain ----------------
def test_receipts_seal_through_real_session_chain(tmp_path):
    from phibed.receipts.chain import ReceiptChain
    from phibed.session import Session

    chain = ReceiptChain(tmp_path / "chain.jsonl")
    sess = Session(chain=chain)                # the REAL session seal door
    r, nids = _flight_roster("P-REC6", [WORKING, WORKING])
    path = _save(r, tmp_path)

    out = recall(path, session=sess)

    assert out["ok"] is True and out["balanced"] is True
    assert [rc["report"]["kind"]
            for rc in sess.receipts] == ["nanoid-census", "recall"]
    rec_rc = sess.receipts[1]
    assert rec_rc["report"]["counts_after"] == {"out": 2, "in": 2}
    assert sorted(rec_rc["report"]["recalled"]) == sorted(nids)

    lines = [json.loads(ln) for ln
             in (tmp_path / "chain.jsonl").read_text(
                 encoding="utf-8").splitlines() if ln.strip()]
    assert [ln["report"]["kind"] for ln in lines] == [
        "nanoid-census", "recall"]             # census first, T07 order
    assert out["census_receipt"]["hash"] == lines[0]["hash"]
    assert out["receipt"]["hash"] == lines[1]["hash"]
    assert chain.verify()["ok"] is True        # the chain itself verifies


# -- 7. no fake returns: lawful marks only, lost souls caught and spoken ------
def test_every_mark_is_one_adjacent_lawful_rung(tmp_path):
    """The walk-order proof across a mixed store: chaining, adjacency, and
    the census ending balanced — the engine marks each rung IN ORDER."""
    r, nids = _flight_roster("P-REC7a",
                             [ISSUED, IN_FLIGHT, WORKING, RETURNED])
    path = _save(r, tmp_path)

    out = recall(path)

    for nid in nids:
        _assert_adjacent(_marks_for(out, nid))
    assert out["counts_after"] == {"out": 4, "in": 4}
    assert out["balanced"] is True


def test_lost_soul_is_caught_and_spoken_never_faked(tmp_path, monkeypatch):
    """A soul whose lawful walk is REFUSED keeps its true state — not one
    fabricated stamp — and the census close refusal
    ``R2_NANOID_CENSUS_UNBALANCED_REFUSED`` is CAUGHT and spoken as data
    with BOTH counts: the account stands open with the debt named."""
    r, (a, lost, c) = _flight_roster("P-REC7b", [WORKING, WORKING, WORKING])
    path = _save(r, tmp_path)

    real_mark = Roster.mark

    def refusing_mark(self, nid, new_state):
        if nid == lost:
            raise TransitionRefused(
                f"{R2_NANOID_TRANSITION_REFUSED}: the engineered lost-soul "
                f"proof — this walk is refused (the engine must NOT fake "
                f"the return)")
        return real_mark(self, nid, new_state)

    monkeypatch.setattr(Roster, "mark", refusing_mark)
    out = recall(path)

    assert out["ok"] is True                    # the recall SPOKE its account
    assert out["balanced"] is False             # ...and the account is open
    assert out["counts_after"] == {"out": 3, "in": 2}
    assert out["refusal"]["code"] == R2_NANOID_CENSUS_UNBALANCED_REFUSED
    assert "out=3" in out["refusal"]["reason"]
    assert "in=2" in out["refusal"]["reason"]
    assert _marks_for(out, lost) == []          # never faked: zero stamps
    assert lost not in out["recalled"]
    assert any("lost" in s.lower() and "spoken" in s.lower()
               for s in out["spoken"])
    assert out["census_receipt"] is None


# -- 8. the edges -------------------------------------------------------------
def test_empty_roster_closes_trivially_balanced(tmp_path):
    r = Roster(plan_id="P-EMPTY")               # nothing owed
    path = _save(r, tmp_path)
    ses = _CapturingSession()

    out = recall(path, session=ses)

    assert out["ok"] is True
    assert out["balanced"] is True
    assert out["recalled"] == []
    assert out["counts_before"] == {"out": 0, "in": 0}
    assert out["counts_after"] == {"out": 0, "in": 0}
    assert [rc["report"]["kind"]
            for rc in ses.receipts] == ["nanoid-census", "recall"]
    assert any("recalled" in s.lower() and "0" in s for s in out["spoken"])


def test_passed_transport_is_held_aside(tmp_path):
    path, _ = _one_worker_store(tmp_path)
    out = recall(path, transport=object())
    assert out["ok"] is True
    assert any("held aside" in s.lower() for s in out["spoken"])


def test_injected_now_lands_in_the_recall_receipt(tmp_path):
    path, _ = _one_worker_store(tmp_path)
    ses = _CapturingSession()
    out = recall(path, session=ses, now=1700000123.5)
    assert out["receipt"]["report"]["recall_ts"] == 1700000123.5
