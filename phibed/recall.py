# phibed/recall.py
# -*- coding: utf-8 -*-
"""phibed/recall.py — THE RECALL + CENSUS CLOSE-OUT (T11; LC-07 close-out
arm; DoD Stage 5 close).

**Verdict: [DECLARED]** — the DoD Stage-5 close in the owner's words,
verbatim: *"After the nanoids do their work, the bed MEASURES whether the
subject moved in the planned direction — rung by rung, structure by
structure — and shows the measured delta."* Recall is the arm that brings
the swarm HOME so the measurement lands on a balanced account: every
in-flight and working soul is walked back to :data:`RETURNED` through the
roster's own mutation door (:meth:`Roster.mark`), the census is CLOSED,
the account is SEALED as evidence — and the delta verification, when the
caller hands over before/after maps, rides along as the ``measurement``.

THE CENSUS LAW (verbatim, Law 7): **served + owed == granted** — the
closure rule :meth:`Roster.census_balanced` proves (``out == in`` ⇔
every granted soul served). The happy path BALANCES: recall walks every
owed soul home first, so the close goes through. An unbalanced close is
POSSIBLE but SPOKEN — **a lost soul is a reportable event, never a silent
one**: if any soul cannot lawfully reach RETURNED, the close refusal
``R2_NANOID_CENSUS_UNBALANCED_REFUSED`` is CAUGHT and returned as DATA
(``balanced: False`` + both counts + the refusal verbatim), the account
stands OPEN with the debt named. The engine NEVER fakes a return: a soul
that could not walk carries not one fabricated stamp.

THE LADDER WALK (the T07 transition law holds at recall; no skip
semantics anywhere): the ladder is FORWARD-ONLY, ONE STEP PER MARK::

    ISSUED -> IN_FLIGHT -> WORKING -> RETURNED

so "recall" is per soul a WALK: an IN_FLIGHT soul crosses IN_FLIGHT ->
WORKING -> RETURNED (two lawful marks), a WORKING soul crosses WORKING ->
RETURNED (one), an ISSUED soul crosses all three. Every mark is the
house's lawful next rung (each appends its event; a sideway/backward/
skipping move raises the typed refusal and recall leaves the soul's
truth standing — never heals it). The walk order is ISSUANCE order.

THE STORE-PATH DOOR (T06, binding): recall's first argument IS the
RETURNED STORE PATH — never a directory scan (sibling ledgers in the
store dir are legit; recall reads exactly the flight it is handed, the
one ``roster_summary.store`` named at dispatch). An unreadable store
(missing file, wrong schema tag, non-JSON garbage — the
:class:`~phibed.nanoid.roster.RosterStoreError` family underneath) is
REFUSED AS DATA: ``R2_RECALL_STORE_UNREADABLE_REFUSED`` with the path +
cause spoken, never a crash, never a silent skip.

THE MAP TRUTH (T07/T09, binding): the loaded roster is bound to whatever
map it carries — a store-loaded roster arrives UNBOUND, so every return
stamp speaks ``"map-unbound"`` (Law 171: absent is spoken, never a silent
zero); recall invents no map it was not given and never touches a bound
map (capture-once, the roster's own door).

ONE CENSUS PER FLIGHT — THE IDEMPOTENCE RULING (T06's census-per-flight
law + the T11 flag): the MINIMAL sanctioned roster flag
:data:`Roster.census_sealed` latches True exactly when a census RECEIPT
was sealed at a close, and rides the store (save/load). Re-recalling a
fully-RETURNED store therefore balances INSTANTLY, and recall reports
``already_closed: True`` — sealing NO duplicate census receipt (the
prior seal stands in the chain; its absence from THIS return is spoken).
The "unless none was sealed" arm: an all-RETURNED store whose close was
never sealed (no flag) takes its FIRST census receipt through this
recall — a first seal is a duty, not a duplicate. Pre-T11 stores carry
no flag and load it False: the honest default (worst case, a first seal
happens late — never a second seal, never a silence).

THE MEASURED DELTA (T10, binding): when the caller provides
``before_map`` / ``after_map`` AND a ``plan``, recall lifts them through
:data:`phibed.verify_delta.verify_from_sessions` — its OWN public wire
face, SessionMaps and map-body dicts and flat reading dicts alike (the
adapter never re-derives a verdict; the aggregate lamp passes through
VERBATIM into ``measurement`` and the receipt's
``measurement_verdict``). Absent maps (or a missing piece) →
``measurement: None`` + SPOKEN: the recall HAPPENED and the measurement
was not PROVIDED — absent is spoken, not failed (Law 171).

THE RECEIPTS (the session chain; Law 171): with a ``session`` bound, the
census receipt seals through the session's seal door (``session._seal``,
the D7 chain path — a real chain beneath it in production) and the
RECALL receipt seals after it, kind ``recall``, body = store, recalled
nids, counts_after, balanced, the measurement verdict (or None), the
plan ref when derivable (the loaded roster's ``plan_id``), the injected
recall instant. Without a session both absences are SPOKEN — receipt
absent, Law 171. The census receipt kind stays the roster's own
``nanoid-census``; recall adds no seal of its own to it (T07's grammar).

LC LEDGER: LC-07 close-out arm — this module is the DoD Stage 5 CLOSE
(the accounting half); the measurement half lives in
:mod:`phibed.verify_delta` (T10/LC-09) and neither reaches into the
other's internals.
"""
from __future__ import annotations

import json
import time

from phibed.nanoid.roster import (
    RETURNED,
    STATES,
    STATE_ORDER,
    CensusUnbalancedRefused,
    NanoidRefused,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
    Roster,
    RosterStoreError,
)
from phibed.verify_delta import verify_from_sessions

#: The refusal code this lane OWNS (house grammar: code string, spoken
#: reason, no silent clamps): the handed store could not be opened as a
#: roster store — the recall is refused as DATA, path + cause spoken.
R2_RECALL_STORE_UNREADABLE_REFUSED = "R2_RECALL_STORE_UNREADABLE_REFUSED"

#: The recall receipt's model block (the chain-seal grammar requires the
#: model/version/calibration/classical stamp; the label wears the owner's
#: Stage-5 words).
_RECALL_MODEL = {
    "name": "phibed_nanoid_recall",
    "version": "1.0.0",
    "calibration_id": "LC-07-close-out",
    "physics": "classical",
    "label": "[nanoid recall: the bed measures whether the subject moved — "
             "the swarm comes home so the account can show it]",
}


class _BodyHolder:
    """The smallest face :func:`verify_from_sessions` accepts: anything
    with a ``.body``. It lets a caller hand recall RAW map-body dicts
    (or flat reading dicts) and ride verify_delta's OWN wire face — the
    lift stays verify_delta's, never re-derived here (T10)."""

    __slots__ = ("body",)

    def __init__(self, body: dict):
        self.body = body


def _as_body_holder(map_like):
    """Coerce a caller's map face to the ``.body`` holder form: a real
    SessionMap (or any duck with ``.body``) passes THROUGH untouched; a
    dict is wrapped as-is (flat reading dicts and ``{"structures": ...}``
    body dicts are BOTH lifted correctly by ``_body_readings`` inside
    verify_delta). Anything else is a TypeError — named, never guessed."""
    if hasattr(map_like, "body"):
        return map_like
    if isinstance(map_like, dict):
        return _BodyHolder(map_like)
    raise TypeError(
        f"expected a SessionMap or a map-body dict, got "
        f"{type(map_like).__name__}")


def _walk_home(roster: Roster, nid: str) -> list:
    """Walk ONE soul home ONE LAWFUL RUNG PER MARK; return the marks.

    The T07 transition law does the policing (a wrong move raises the
    typed refusal and leaves the ledger untouched); this loop only ever
    offers the NEXT rung, so the event log grows exactly one rung per
    mark — the walk-order proof lives in the returned marks and the
    row's own events. Termination is the ladder's: at most three marks
    from ISSUED to RETURNED, the state strictly advancing each step."""
    marks: list = []
    while True:
        state = roster.row(nid)["state"]
        if state == RETURNED:
            return marks
        nxt = STATES[STATE_ORDER[state] + 1]   # the ONLY next rung
        roster.mark(nid, nxt)
        marks.append({"nanoid_id": nid, "from": state, "to": nxt})


def recall(store_path, *, transport=None, offline=True, session=None,
           now=None, before_map=None, after_map=None, plan=None) -> dict:
    """Recall every owed soul home, close the census, seal the account.

    Args:
        store_path: the RETURNED STORE PATH (T06: the caller passes the
            dispatch flight's ``roster_summary.store``; never a directory
            scan). Unreadable → the refusal-as-data
            ``R2_RECALL_STORE_UNREADABLE_REFUSED`` (below).
        transport: accepted for call-site symmetry with the air lane; a
            passed transport is HELD ASIDE (spoken) — recall flies no
            wire, it walks the roster's ledger door.
        offline: declared-rehearsal posture; recall carries no live/lane
            split (the marks are ledger-local either way) — a non-default
            value is spoken, nothing else changes.
        session: optional phibed Session (or duck exposing ``_seal``).
            Bound → the census receipt seals through the session's seal
            door, then the kind-``recall`` receipt seals after it. Absent
            → both receipts are absent AND SPOKEN (Law 171).
        now: the recall instant (wall epoch) for the receipt's
            provenance; ``time.time()`` when absent. Provenance only.
        before_map / after_map: optional SessionMaps, map-body dicts, or
            flat reading dicts — BOTH forms accepted (the lift is
            verify_delta's own). Both + ``plan`` → the measured delta
            rides as ``measurement``. Any piece absent →
            ``measurement: None`` + SPOKEN.
        plan: ``{structure: {"target_state": ..., "rung": ...}}`` — the
            verify_delta plan grammar, passed through untouched.

    Returns the account::

        {"ok": True|False, "store": <path>,
         "refused": bool,                    # True on the unreadable-store face
         "code": <R2 code>|None,             # the owning refusal code, top-level
         "reason": <spoken cause>|None,      # the cause, spoken ( refusal face )
         "recalled": [nids brought home this call, issuance order],
         "counts_before": {"out","in"}, "counts_after": {"out","in"},
         "balanced": True|False|None,
         "census_receipt": {...}|None,       # the roster's own close seal
         "measurement": {...}|None,          # verify_delta's verdict table
         "receipt": {...}|None,              # the kind-'recall' receipt
         "already_closed": bool,             # the idempotence face
         "refusal": {"code","reason"["path"]}|None,   # verbatim refusals
         "marks": [{"nanoid_id","from","to"}...],     # the walk proof
         "spoken": [<every absence and judgment, Law 171>]}

    Faces: happy close (balanced True), already-closed re-recall
    (``already_closed: True`` — no duplicate census seal), unbalanced
    close (``balanced: False`` + the census refusal caught and spoken
    verbatim — a lost soul is a reportable event, never a silent one),
    and the unreadable-store refusal (``ok: False`` — nothing happened,
    the cause is data). The store itself is never rewritten here: recall
    closes the account in the ledger's memory and seals it into the
    receipt chain; re-filing the store stays the caller's hand (the
    loaded-roster marks are witnessed by the receipts, which is the
    account the DoD reads).
    """
    spoken: list = []
    store_str = str(store_path)
    now_ts = time.time() if now is None else float(now)

    # -- 1. the store-path door (T06: exactly the flight it is handed) ------
    try:
        roster = Roster.load(store_path)
    except RosterStoreError as exc:
        reason = str(exc)
        return {
            "ok": False, "refused": True, "store": store_str,
            "code": R2_RECALL_STORE_UNREADABLE_REFUSED,
            "reason": reason,
            "recalled": [], "counts_before": None, "counts_after": None,
            "balanced": None, "census_receipt": None, "measurement": None,
            "receipt": None, "already_closed": False,
            "refusal": {"code": R2_RECALL_STORE_UNREADABLE_REFUSED,
                        "path": store_str, "reason": reason},
            "marks": [],
            "spoken": [(
                f"{R2_RECALL_STORE_UNREADABLE_REFUSED}: the roster store "
                f"{store_str} could not be opened as a returned store — "
                f"the recall is REFUSED AS DATA (path + cause spoken, "
                f"never a crash, never a silent skip). Cause: {reason}")],
        }

    counts_before = roster.counts()
    rows = roster.rows()                       # the judged views (T09)
    order = [r["nanoid_id"] for r in rows]
    home_now = {r["nanoid_id"] for r in rows if r["state"] == RETURNED}
    pending = [nid for nid in order if nid not in home_now]

    # -- the absences spoken BEFORE any walk (Law 171: observables speak) --
    if roster.census_face()["map_state"] == "unbound":   # the PUBLIC face
        spoken.append(
            "no liveness map rides the loaded store — every return stamp "
            "this recall makes speaks 'map-unbound' (Law 171: absent is "
            "spoken, never a silent zero)")
    if home_now:
        spoken.append(
            f"{len(home_now)} soul(s) were already home (RETURNED) — "
            f"untouched: a returned story is complete, the walk never "
            f"touches it")
    if transport is not None:
        spoken.append(
            "the passed transport is HELD ASIDE — recall flies no wire; "
            "it walks the roster's ledger door (the marks are local "
            "bookkeeping, no air lane is involved)")
    if offline is not True:
        spoken.append(
            "offline=False was declared — recall carries no live/lane "
            "split: the marks walk the same lawful ladder either way")

    # -- 2. the walk home: ONE LAWFUL RUNG PER MARK, never a fake -----------
    marks: list = []
    stuck: list = []
    for nid in pending:
        try:
            marks.extend(_walk_home(roster, nid))
        except NanoidRefused as exc:
            # THE LOST SOUL IS SPOKEN, NEVER SILENT: the row keeps its
            # true state (no return is faked, no stamp invented); the
            # census close below will refuse and name the debt.
            stuck.append(nid)
            spoken.append(
                f"a lost soul is spoken, never silent: {nid} could not be "
                f"walked home lawfully ({exc}) — its row keeps its true "
                f"state, not one stamp faked; the census will name the "
                f"debt")

    counts_after = roster.counts()
    stuck_set = set(stuck)
    recalled = [nid for nid in order
                if nid not in home_now and nid not in stuck_set]
    spoken.append(
        f"recall closes with recalled={len(recalled)} soul(s) walked home "
        f"in {len(marks)} lawful mark(s) (one rung per mark, no skip); "
        f"the census face follows")

    # -- 3. the census close (Law 7; the already-closed idempotence) --------
    all_home = counts_after["out"] == counts_after["in"]
    already_closed = bool(all_home and roster.census_sealed)
    balanced: bool = False
    census_receipt = None
    refusal = None
    if already_closed:
        balanced = True
        spoken.append(
            "already closed — a census receipt was sealed for this roster "
            "at its prior close; recall re-balances (out == in) instantly "
            "and seals NO duplicate census receipt (one census per "
            "flight, T06; the prior seal stands in the chain)")
    else:
        sealer = getattr(session, "_seal",
                         None) if session is not None else None
        try:
            closed = roster.close(receipt_sealer=sealer)
            balanced = True
            census_receipt = closed["receipt"]
            if census_receipt is not None:
                # FIRST SEAL: the latch lives in the STORE, and the store
                # is only re-filed by the caller's hand — the reminder is
                # SPOKEN at the call site (Law 171: the duty is visible,
                # never a silent hope that a re-recall sees the latch).
                spoken.append(
                    "census receipt sealed in the chain — re-file the "
                    "store (`roster.save(store_path)`) so a re-recall "
                    "sees the latch")
        except CensusUnbalancedRefused as exc:
            # CAUGHT AND SPOKEN: the account may show owed souls — as
            # DATA, with both counts and the refusal verbatim.
            balanced = False
            refusal = {"code": R2_NANOID_CENSUS_UNBALANCED_REFUSED,
                       "reason": str(exc)}
            spoken.append(
                f"the census close was REFUSED — "
                f"{R2_NANOID_CENSUS_UNBALANCED_REFUSED} caught and spoken: "
                f"out={counts_after['out']} in={counts_after['in']} (the "
                f"account stands OPEN with the debt named — a lost soul "
                f"is a reportable event, never a silent one)")

    # -- 4. the measured delta (T10: verify_delta's own lamp, verbatim) -----
    measurement = None
    missing_faces = [name for name, val in
                     (("before_map", before_map), ("after_map", after_map),
                      ("plan", plan)) if val is None]
    if len(missing_faces) == 3:
        spoken.append(
            "no before/after maps were provided — the measurement was not "
            "run (the recall happened; the measurement wasn't provided: "
            "absent is SPOKEN, not failed — Law 171)")
    elif missing_faces:
        spoken.append(
            f"the measurement was not run — {', '.join(missing_faces)} "
            f"absent from the handover (the recall happened; the "
            f"measurement wasn't provided: absent is SPOKEN, not "
            f"failed — Law 171)")
    else:
        try:
            measurement = verify_from_sessions(
                _as_body_holder(before_map), _as_body_holder(after_map),
                plan)
            spoken.append(
                f"measured delta attached — aggregate verdict "
                f"{measurement['verdict']} (verify_delta's own lamp, "
                f"passed through verbatim)")
        except TypeError as exc:
            spoken.append(
                f"the delta comparison refused a malformed map face "
                f"({exc}) — measurement stays None, spoken")

    # -- 5. the recall receipt (kind recall, through the session chain) -----
    recall_report = {
        "kind": "recall",
        "provenance": "instrument",
        "model": dict(_RECALL_MODEL),
        "store": store_str,
        "recalled": list(recalled),
        "counts_after": dict(counts_after),
        "balanced": balanced,
        "measurement_verdict": (measurement or {}).get("verdict"),
        "plan_id": roster.plan_id,           # the plan ref, derivable
        "already_closed": already_closed,
        "n_marks": len(marks),
        "recall_ts": now_ts,
    }
    if stuck:
        recall_report["lost_souls"] = list(stuck)
    receipt = None
    if session is None:
        spoken.append(
            "no session bound — the recall receipt stands unsealed (the "
            "census receipt stood with it): receipt absent is SPOKEN, "
            "Law 171")
    else:
        seal_door = getattr(session, "_seal", None)
        if callable(seal_door):
            receipt = seal_door(recall_report)
        else:
            spoken.append(
                "the bound session carries no _seal door — the recall "
                "receipt stands unsealed (spoken, Law 171)")

    return {
        "ok": True, "store": store_str, "recalled": recalled,
        "counts_before": dict(counts_before),
        "counts_after": dict(counts_after),
        "balanced": balanced, "census_receipt": census_receipt,
        "measurement": measurement, "receipt": receipt,
        "already_closed": already_closed, "refusal": refusal,
        "marks": marks, "spoken": spoken,
    }


if __name__ == "__main__":  # pragma: no cover
    import sys

    out = recall(sys.argv[1] if len(sys.argv) > 1 else "unset")
    print(json.dumps(out, indent=2, ensure_ascii=True, default=str))
