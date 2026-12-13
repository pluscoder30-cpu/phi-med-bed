# phibed/nanoid/roster.py
# -*- coding: utf-8 -*-
"""phibed/nanoid/roster.py — the NANOID ROSTER + CENSUS (T07; LC-07; DoD
Stage 4 accounting / Stage 5 close-out).

**Verdict: [DECLARED]** — the DoD Stage-4 rule is the owner's accounting
law, verbatim: *every nanoid the bed sends gets a row and a fate;
nothing is issued into the void; the swarm must BALANCE* — served + owed
== granted (**Law 7**) — *and the census proves the dose crossed both
ways*: :meth:`Roster.census_balanced` → out == in, sealed as a
``nanoid-census`` receipt when the working set closes (:meth:`Roster.close`).

THE DIGIT-0 LAW (enforced at issuance, never clamped silently): digit 0
NEVER issues — φ replaces zero, and an address with digit 0 is not an
address in this physics (the DBW codec carries digits 1–9, no digit 0;
zero is a crossing, never a rest state — DBW Axiom 0; Law 171: absent is
spoken). The same law covers every unlawful address: a ``None`` /
non-int / boolean digit, a digit outside the 1..9 alphabet, and rung 0
(the standby coast is not a destination) or a ``None``/non-int rung.
Each refusal is SEALED as ``R2_NANOID_ZERO_REFUSED`` raised as the typed
:class:`ZeroDigitRefused` whose str CONTAINS the code.

THE STATE LADDER (forward only, never sideways, never backward)::

    ISSUED -> IN_FLIGHT -> WORKING -> RETURNED

Exactly as a nanoid's story walks: issued by the plan's step, in flight
over the air, working at its address, returned home. A nanoid's story
never falls: any sideways/backward/stage-skipping/unknown target raises
the typed :class:`TransitionRefused` sealing
``R2_NANOID_TRANSITION_REFUSED`` with the from→to pair spoken. Every
transition APPENDS an event ``{state, ts, map_tick[, map_sha]}``;
``map_tick`` is the LATEST MAP TICK of the bound :class:`~phibed.session_map.SessionMap`
— captured ONCE at the stamping instant, the thread-model law (a reader
captures once; the roster NEVER mutates the map) — or the spoken
``"map-unbound"`` when no map is bound (Law 171: absent is spoken, never
a silent zero). The WORKING-freshness wall hangs on this same door,
ENFORCED AS READ-TIME JUDGMENT (T09): the flag judges the latest stamp
against the LIVING map's current tick at read time
(:meth:`Roster.census_face`).

THE FRESHNESS JUDGMENT (T09; DoD Stage 4 — the owner's words: *the
echolocation map stays live the whole session, so the bed knows where
every nanoid is at every moment*): a transition stamps WHICH map it saw
ONCE (above); :meth:`Roster.map_stale_flag` / ``_view`` /
:meth:`Roster.census_face` JUDGE that recorded deed at READ time::

    stale ⇔ (living_map.tick − stamp.map_tick > LIVE_BUDGET_S)
            OR the bound map itself reads ``is_stale()`` at this instant

with ``LIVE_BUDGET_S = 30.0`` IMPORTED from
:mod:`phibed.session_map` (the campaign's declared lock-refresh
constant — never retyped), exactly AT the budget still fresh (the
strictly-past law, the session_map convention).

THE LAZY-EVALUATION LAW (why no daemon and no re-stamp loop): the plan's
"watchdog refresh re-stamps every interval" is SATISFIED by read-time
evaluation — equivalent because the only observable a re-stamp could
change (WHICH tick the row is judged against) is read through the LIVING
map at every inspection anyway. The stamp records the deed; the flag
judges it against the living map. The T04 Watchdog's save-cycle keeps
the MAP alive (advancing ``tick`` every refresh); the rows just READ it —
no polling thread is required for honesty, and the judgment is inherently
correct at the instant it is asked. Absence is spoken (Law 171): an
UNBOUND roster's rows carry ``map_stale_flag: None`` with the spoken
``"map-unbound"`` (the stamp word), never a silent False. A stale flag is
DATA — it surfaces on views and receipts and HALTS NOTHING in this lane
(the refusal wall for dispatch lives at T04/T06; this is the row-side
witness). The judgment reads the ledger and the map and MUTATES NEITHER
(the append-only ledger and its digest stand inviolate; T07's
copy-on-read sanctity).

THE COUNTS COLUMNS (Law 7, settled against the campaign's own
contracts): the T07 plan probe pins one mid-flight nanoid at
``{"out": 1, "in": 0}``; the T11 recall contract pins three recalled
working nanoids at ``{"out": 3, "in": 3}``. Together they fix::

    counts()["out"] = GRANTED — every row this roster ISSUED, ever
                      (each issuance grants one soul to the swarm);
    counts()["in"]  = SERVED  — the rows RETURNED (came home);
    owed = out - in           — the swarm's open debt;
    census_balanced() ⇔ owed == 0 ⇔ served + owed == granted
                      ⇔ every issued soul came home.

Nothing issued this roster is outside the accounting: an append-only row
per nanoid exists from the instant of issuance, so ``out`` is simply the
number of rows and no soul can hide in the void.

THE ID MINT (deterministic + collision-proof; the LC-17 lesson): the
estate grammar for ids is ``PREFIX-HEX`` (``session_id`` =
``PHIBED-XXXXXXXXXXXX`` in ``phibed/session.py``); nanoid ids follow it
as ``N-`` + 8 UPPER-hex of ``sha256`` over the canonical issuance payload
— plan_id, step_seq, the full address — chained with the roster's
monotone issuance counter as the collision-proof discriminator. Two
byte-identical issuances therefore mint DISTINCT ids (the counter
advances), and the same issuance SEQUENCE re-mints byte-identical ids
(rebuild/resume law) — never wall-clock noise in the mint (the wall
``issued_ts`` stamp is provenance only; it never feeds the id).

STORAGE: append-only in memory, resumable on disk. :meth:`Roster.save`
writes the CANONICAL JSON atomically (the public
``phibed.session.atomic_write_text`` temp-twin + ``os.replace`` writer —
T04's promotion; this module is a named consumer). Rows persist their
events verbatim; on :meth:`Roster.load` the ledger continues FORWARD —
the issuance counter returns with the rows, so a reload never re-mints a
spent id. The default store is ``datasets/live/nanoid_rosters/``
campaign-anchored (the ``phibed/session_map.DEFAULT_STORE`` pattern —
this file's location, never the process CWD);
``PHIBED_NANOID_ROSTER_DIR`` overrides it. A malformed store file raises
the typed :class:`RosterStoreError` with the schema tag named — data,
not a crash, at the load API (the ``session_map`` discipline).

NOTE FOR T06: ``plan_id`` is an OPAQUE string at this layer. The
PlanOfRecord lane will add the enforcement wall that no issuance happens
without a sealed plan — deliberately NOT built here; the field is present
so that wall bolts straight on.

HOUSE VOCABULARY: this lane owns ``R2_NANOID_*`` — code string, spoken
reason, no silent clamps. The certify spine is a different lane's shape
and is not reused.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

from phibed import CAMPAIGN_DIR
from phibed.session import atomic_write_text
from phibed.session_map import LIVE_BUDGET_S

#: The ladder, in the only direction it walks (forward only).
ISSUED = "ISSUED"
IN_FLIGHT = "IN_FLIGHT"
WORKING = "WORKING"
RETURNED = "RETURNED"
STATE_ORDER: dict = {ISSUED: 0, IN_FLIGHT: 1, WORKING: 2, RETURNED: 3}
STATES: tuple = (ISSUED, IN_FLIGHT, WORKING, RETURNED)

#: The refusal codes this lane OWNS (house grammar: code string, spoken
#: reason, no silent clamps).
R2_NANOID_ZERO_REFUSED = "R2_NANOID_ZERO_REFUSED"
R2_NANOID_TRANSITION_REFUSED = "R2_NANOID_TRANSITION_REFUSED"
R2_NANOID_CENSUS_UNBALANCED_REFUSED = "R2_NANOID_CENSUS_UNBALANCED_REFUSED"
R2_NANOID_RIDER_REFUSED = "R2_NANOID_RIDER_REFUSED"

#: The roster payload's schema tag (the store files carry it; the load face
#: CHECKS it, the ``session_map.SCHEMA`` discipline).
SCHEMA = "phibed/nanoid-roster-v1"

#: The DBW alphabet: the codec carries digits 1..9 — no digit 0, ever.
DIGITS = tuple(range(1, 10))

#: The default store dir, CAMPAIGN-ROOT anchored via the package's own
#: :data:`phibed.CAMPAIGN_DIR` (the ``phibed/session_map.DEFAULT_STORE``
#: pattern — the campaign root, never the process CWD; anchored off the
#: PACKAGE rather than ``__file__`` parents because this module nests one
#: level deeper than the session-map lane: ``phibed/nanoid/roster.py``).
DEFAULT_STORE = Path(CAMPAIGN_DIR) / "datasets" / "live" / "nanoid_rosters"


class NanoidRefused(ValueError):
    """Base class of the roster lane's typed refusals (a ``ValueError`` so
    the broad house net catches it; typed so the caller receives DATA)."""


class ZeroDigitRefused(NanoidRefused):
    """An unlawful ADDRESS was offered at issuance (digit 0 above all — φ
    replaces zero; an address with digit 0 is not an address in this
    physics — plus the None/non-int/bool/out-of-alphabet digits and the
    rung-0 coast). Sealed ``R2_NANOID_ZERO_REFUSED``; the str CONTAINS
    the code."""


class TransitionRefused(NanoidRefused):
    """An unlawful STATE TRANSITION was attempted (sideways, backward,
    stage-skipping, or an unknown state). Sealed
    ``R2_NANOID_TRANSITION_REFUSED`` with the from→to pair spoken."""


class CensusUnbalancedRefused(NanoidRefused):
    """A close-out was attempted while the swarm still owes (out != in).
    Sealed ``R2_NANOID_CENSUS_UNBALANCED_REFUSED`` with BOTH counts
    spoken — Law 7 does not balance, so the set cannot close."""


class RosterStoreError(ValueError):
    """A roster STORE problem: unreadable, malformed, or a foreign schema
    tag on disk. Typed so the load face reports DATA about the store,
    never a crash (Law 171)."""


def store_dir() -> Path:
    """The roster store directory.

    ``PHIBED_NANOID_ROSTER_DIR`` overrides the campaign-anchored default
    (:data:`DEFAULT_STORE`). Read at CALL time, so tests (and operators)
    re-point the store without reloading the module.
    """
    return Path(os.environ.get("PHIBED_NANOID_ROSTER_DIR",
                               str(DEFAULT_STORE)))


def _capture_map(bound_map):
    """Capture the bound map's ``(tick, sha256)`` ONCE — the thread-model
    law: readers capture once, and a later ``touch`` on the map evolves
    the map without rewriting any past stamp. Any duck-typed map carrying
    ``tick`` + ``sha256`` is accepted (the roster never mutates it)."""
    return (float(bound_map.tick), str(bound_map.sha256))


class Roster:
    """The append-only nanoid ledger: one row per nanoid, one fate each.

    Row shape (never narrowed)::

        {"nanoid_id":  "N-XXXXXXXX",
         "plan_id":    <opaque str — T06's wall bolts on later>,
         "step_seq":   <int, the plan step that issued it>,
         "address":    {"technique", "rung", "digit", "variant",
                        "structure"},
         "state":      one of :data:`STATES` (forward only),
         "issued_ts":  <float wall epoch — provenance, never id-feed>,
         "events":     [{"state", "ts", "map_tick"[, "map_sha"]}...]}

    Args:
        plan_id: the opaque plan string this roster serves (stored on
            every row; NOT validated here — the sealed-plan gate is T06's).
        map: optional :class:`~phibed.session_map.SessionMap` to bind at
            birth (equivalent to :meth:`bind_map`).
    """

    def __init__(self, plan_id: str = "P1", map=None):  # noqa: A002 — the
        # plan's own vocabulary names the argument ``map``; kept verbatim.
        self.plan_id = str(plan_id)
        self._map = map
        self._rows: dict = {}
        self._order: list = []
        self._seq = 0  # the mint counter: never resets but by load()
        # THE ONE-CENSUS-PER-FLIGHT FLAG (T11): True exactly when a census
        # RECEIPT was sealed for this roster at a close() — persisted by
        # save(), restored by load(), read by the recall lane's
        # already-closed idempotence face (never a duplicate census seal).
        self._census_sealed = False

    # -- the id mint ---------------------------------------------------------
    @staticmethod
    def mint_id(plan_id: str, step_seq: int, address: dict,
                seq: int) -> str:
        """``N-`` + 8 UPPER-hex of sha256 over the canonical issuance
        payload chained with the monotone counter.

        Deterministic given identical payloads + distinct counter (the
        rebuild law), collision-proof across byte-identical issuances
        (the counter discriminates), and never fed a clock (the LC-17
        lesson: determinism is the CONTRACT).
        """
        material = "|".join((
            "PHIBED-NANOID-V1",
            str(plan_id), str(int(step_seq)),
            str(address["technique"]), str(int(address["rung"])),
            str(int(address["digit"])), str(address["variant"]),
            str(address["structure"]),
            str(int(seq)),
        ))
        digest = hashlib.sha256(material.encode("utf-8")).hexdigest()
        return "N-" + digest[:8].upper()

    # -- issuance ------------------------------------------------------------
    def _validate_address(self, technique, rung, digit, variant,
                          structure) -> dict:
        """The DIGIT-0 LAW at the address border (raise, never clamp).

        An address is lawful iff: the digit is a real ``int`` (bool is
        NOT an int here — a flag is not a numeral) inside the 1..9 DBW
        alphabet, and the rung is a real ``int`` >= 1 (rung 0 is the
        standby coast, not a destination). Digit 0 above all: φ replaces
        zero — an address with digit 0 is not an address in this physics.
        Every breach speaks ``R2_NANOID_ZERO_REFUSED``.
        """
        # -- the digit: a real int in the 1..9 alphabet --------------------
        if isinstance(digit, bool) or not isinstance(digit, int):
            raise ZeroDigitRefused(
                f"{R2_NANOID_ZERO_REFUSED}: digit {digit!r} is not a "
                f"DBW digit — the alphabet is {list(DIGITS)}, integers "
                f"only (a boolean is a flag, not a numeral); digit 0 is "
                f"refused outright (φ replaces zero — an address with "
                f"digit 0 is not an address in this physics)")
        if digit not in DIGITS:
            raise ZeroDigitRefused(
                f"{R2_NANOID_ZERO_REFUSED}: digit {digit} is outside the "
                f"DBW alphabet {list(DIGITS)}"
                + (" — digit 0 is refused outright (φ replaces zero — "
                   "an address with digit 0 is not an address in this "
                   "physics)" if digit == 0 else ""))
        # -- the rung: a real int >= 1 (0 is the standby coast) ------------
        if isinstance(rung, bool) or not isinstance(rung, int) or rung < 1:
            raise ZeroDigitRefused(
                f"{R2_NANOID_ZERO_REFUSED}: rung {rung!r} is not a "
                f"destination — rungs are integers >= 1 (rung 0 is the "
                f"standby coast, not an address)")
        return {"technique": str(technique), "rung": int(rung),
                "digit": int(digit), "variant": str(variant),
                "structure": str(structure)}

    def issue(self, step_seq, technique, rung, digit, variant,
              structure) -> str:
        """Issue ONE nanoid against the plan step's address; returns its id.

        The row exists from this instant (nothing is issued into the
        void) with state :data:`ISSUED` and its first event already
        appended. An unlawful address raises :class:`ZeroDigitRefused`
        and NOTHING is issued. The wall ``issued_ts`` is the issuance
        instant (wall provenance; never an id input).
        """
        address = self._validate_address(technique, rung, digit, variant,
                                        structure)
        step_seq = int(step_seq)
        self._seq += 1
        nid = self.mint_id(self.plan_id, step_seq, address, self._seq)
        now = time.time()
        event = {"state": ISSUED, "ts": now}
        if self._map is not None:
            map_tick, map_sha = _capture_map(self._map)
            event["map_tick"] = map_tick
            event["map_sha"] = map_sha
        else:
            event["map_tick"] = "map-unbound"  # spoken: no map is bound
        self._rows[nid] = {
            "nanoid_id": nid,
            "plan_id": self.plan_id,
            "step_seq": step_seq,
            "address": dict(address),
            "state": ISSUED,
            "issued_ts": now,
            "events": [event],
        }
        self._order.append(nid)
        return nid

    # -- the state ladder ------------------------------------------------------
    def _unknown_nid(self, nid) -> KeyError:
        """The unknown-soul refusal, worded once and raised by the faces
        that address a nanoid (:meth:`mark`, :meth:`row`, :meth:`record`)
        — the ledger names every soul it issued, the same speech
        everywhere."""
        return KeyError(
            f"no nanoid {nid!r} rides this roster — the ledger "
            f"names every soul it issued; {nid} is not among them")

    def mark(self, nid: str, new_state: str) -> dict:
        """Advance the nanoid's story ONE rung forward; appends the event.

        Forward only: the lawful move from ``state`` is exactly the next
        rung of ISSUED → IN_FLIGHT → WORKING → RETURNED. Sideways, back-
        ward, stage-skipping, and unknown states raise the typed
        :class:`TransitionRefused` (``R2_NANOID_TRANSITION_REFUSED``,
        from→to spoken). An unknown nanoid id is a KeyError with the id
        spoken. The event stamps the wall ts and the bound map's tick +
        sha CAPTURED ONCE at this instant — or ``"map-unbound"`` spoken
        when no map is bound (Law 171).
        """
        if nid not in self._rows:
            raise self._unknown_nid(nid)
        new_state = str(new_state)
        if new_state not in STATE_ORDER:
            raise TransitionRefused(
                f"{R2_NANOID_TRANSITION_REFUSED}: unknown state "
                f"{new_state!r} — the ladder is "
                f"{' -> '.join(STATES)}")
        row = self._rows[nid]
        cur = row["state"]
        cur_idx = STATE_ORDER[cur]
        terminal = cur_idx + 1 >= len(STATES)
        nxt = None if terminal else STATES[cur_idx + 1]
        if new_state != nxt:
            # the terminal rung SPEAKS its own truth — a None "next step"
            # is never interpolated into the record (Law 171: observable
            # speech; from RETURNED the story is complete, not directionless).
            if terminal:
                detail = (f"{cur} is the top rung — a returned soul's "
                          f"story is complete; the roster's story "
                          f"continues with a NEW issuance, never a walk "
                          f"backward or sideways")
            else:
                detail = (f"the ladder is {' -> '.join(STATES)}; the "
                          f"lawful next step from {cur} is {nxt}")
            raise TransitionRefused(
                f"{R2_NANOID_TRANSITION_REFUSED}: a nanoid's story never "
                f"falls — {cur} -> {new_state} is not the forward rung "
                f"({detail})")
        event = {"state": new_state, "ts": time.time()}
        if self._map is not None:
            map_tick, map_sha = _capture_map(self._map)
            event["map_tick"] = map_tick
            event["map_sha"] = map_sha
        else:
            event["map_tick"] = "map-unbound"  # spoken: no map is bound
        row["state"] = new_state
        row["events"].append(event)
        return dict(row)

    # -- the rider face (the T07 judge's rider grammar) ----------------------
    def record(self, nid: str, event: dict) -> dict:
        """Append an OPAQUE LEDGER RIDER to the nanoid's event log.

        Added at T08 (the air lane) as the MINIMAL sanctioned extension the
        T07 judge ruled for: the T08 dispatch is recorded on the row's
        event log as the opaque rider ``{"directive": ..., "packet_sha256":
        ...}`` — riders are dict events WITHOUT a ladder state, rode
        verbatim and counted by nothing (the load face already tolerates
        them — ``test_load_accepts_t08_rider_events``); a ``state``-valued
        rider would corrupt the ladder count and make the load refuse, so
        the rider-write face refuses it here, at the only sanctioned door
        (call the lane's API, never hand-edit stores).

        Refusals, each leaving the ledger untouched:

        * unknown nid — ``KeyError`` with the id spoken (the ledger names
          every soul it issued; the ``mark``/``row`` speech);
        * a non-dict event — ``NanoidRefused`` sealing
          ``R2_NANOID_RIDER_REFUSED`` (a rider is a dict, verbatim, or
          nothing);
        * an event carrying a ``"state"`` key — ``TransitionRefused``
          sealing ``R2_NANOID_TRANSITION_REFUSED``: the ladder belongs to
          :meth:`mark` alone; a state-shaped rider is the smuggled
          transition it pretends not to be.

        The event is appended VERBATIM (copied — the caller never aliases
        the ledger); no ts/map stamp is added: the rider arrives
        self-contained from the sending lane. Tamper evidence unchanged:
        :meth:`ledger_sha256` hashes the FULL ledger, riders included.
        Returns the row's full immutable ``_view`` — deeper than
        :meth:`mark`'s shallow ``dict(row)`` return (whose ``events``
        value still aliases the ledger's list): the rider face's return
        never aliases the ledger.
        """
        if nid not in self._rows:
            raise self._unknown_nid(nid)
        if not isinstance(event, dict):
            raise NanoidRefused(
                f"{R2_NANOID_RIDER_REFUSED}: a ledger rider must be a "
                f"dict (ridden verbatim, counted by nothing) — got "
                f"{type(event).__name__}; the append is REFUSED")
        if "state" in event:
            raise TransitionRefused(
                f"{R2_NANOID_TRANSITION_REFUSED}: a rider may not carry a "
                f"'state' key — the ladder belongs to mark() alone; a "
                f"state-valued rider would corrupt the ladder count and "
                f"the load face would refuse the store (the T07 judge's "
                f"rider grammar: {{'directive', 'packet_sha256'}}-shaped "
                f"opaque riders only)")
        row = self._rows[nid]
        row["events"].append(dict(event))
        return self._view(row)

    # -- the map binding ---------------------------------------------------------
    def bind_map(self, session_map) -> "Roster":
        """Bind (or re-bind) the liveness map; returns ``self``.

        From here on every transition event stamps the map's tick + sha,
        CAPTURED ONCE per stamp (the thread-model law: readers capture
        once; the roster NEVER mutates the watched map). The
        WORKING-freshness wall hangs on this same door — enforced as
        read-time judgment, T09: staleness is judged against THIS map's
        LIVING tick at READ time (:meth:`census_face`).
        """
        self._map = session_map
        return self

    # -- the freshness judgment (T09; DoD Stage 4) -----------------------------
    def _map_reads_stale(self) -> bool:
        """The bound MAP's own liveness at READ time — the T04 semantics
        borrowed verbatim: ``is_stale()`` against :data:`LIVE_BUDGET_S`
        (imported from :mod:`phibed.session_map`, never retyped). A
        duck-typed map without the face cannot be judged aged: the
        tick-lag clause alone judges then, and nothing is invented in its
        place (Law 171 — the roster fabricates no staleness it cannot
        observe). THE DUCK CONTRACT, SPOKEN: a bound map MUST carry a
        numeric ``.tick`` — without it the capture/judgment raises the
        raw AttributeError, loud and Law-171-conformant, by design —
        while a present-but-NON-callable ``is_stale`` attribute is
        IGNORED by design (only a callable face can declare the map's
        own death; a bare datum is not a verdict)."""
        is_stale = getattr(self._map, "is_stale", None)
        return bool(is_stale()) if callable(is_stale) else False

    def _judge_row(self, row: dict) -> tuple:
        """The READ-TIME staleness judgment for ONE row — the lazy
        evaluation law (see :meth:`census_face` for the doctrine). Returns
        the pair the views speak: ``(map_stale_flag, map_freshness)``.

        THE WHOLE RULE: the row's LATEST transition event (riders are
        transparent to this scan — only ladder states count, the load
        face's grammar) must carry a NUMERIC map stamp, and::

            stale ⇔ (living_map.tick − stamp.map_tick > LIVE_BUDGET_S)
                    OR the bound map reads ``is_stale()`` at this instant

        Exactly AT the budget is still fresh (strictly past it — the
        session_map convention, inherited verbatim). A row whose latest
        witness saw NO map (an unbound roster, or a stamp made before
        ``bind_map``) is UNJUDGED: flag ``None``, freshness spoken
        ``"map-unbound"`` — absent is spoken, never a silent False.

        The judgment READS the map and the ledger and MUTATES NEITHER:
        a flag is data, a view — the append-only ledger is inviolate and
        the refusal wall stays dispatch-side (T04/T06)."""
        if self._map is None:
            return None, "map-unbound"
        latest = None
        for event in reversed(row["events"]):
            ev_state = event.get("state")
            if isinstance(ev_state, str) and ev_state in STATE_ORDER:
                latest = event
                break
        stamp = (latest or {}).get("map_tick")
        if not isinstance(stamp, (int, float)) or isinstance(stamp, bool):
            # the latest transition witnessed NO map — the same spoken
            # absence the stamp itself carries ("map-unbound")
            return None, "map-unbound"
        lag = float(self._map.tick) - float(stamp)
        if lag > LIVE_BUDGET_S or self._map_reads_stale():
            return True, "stale"
        return False, "fresh"

    def map_stale_flag(self, nid: str):
        """The row's map-freshness judgment — ``True`` / ``False``, or
        ``None`` when the row's latest witness saw no map (spoken
        ``"map-unbound"`` on the view). A VIEW: the ledger is never
        touched. Unknown ids raise the same spoken KeyError every
        addressing face raises (:meth:`_unknown_nid`)."""
        if nid not in self._rows:
            raise self._unknown_nid(nid)
        return self._judge_row(self._rows[nid])[0]

    def flag_stale_rows(self) -> list:
        """The nids whose LATEST map stamp trails the LIVING map past the
        budget (or whose map reads dead at read time) — issuance order,
        judged AT READ time. Rows with no judgable stamp (``None``) are
        neither fresh nor stale: they are absent from this list BY
        SPEECH, not by silence (their views say ``"map-unbound"``)."""
        return [nid for nid in self._order
                if self._judge_row(self._rows[nid])[0] is True]

    def census_face(self) -> dict:
        """The census FACE — the summary T11/T22 read: the Law-7 columns
        (spread VERBATIM from :meth:`counts` — the out/in arithmetic is
        Law-7-frozen and never recomputed here) plus the T09
        map-freshness truth::

            {"out": .., "in": ..,
             "stale": [nids...],                  # :meth:`flag_stale_rows`
             "map_state": "live" | "stale" | "unbound",
             "spoken": <the Law-171 sentence>}

        THE LAZY-EVALUATION LAW (DoD Stage 4, the owner's words: *the
        echolocation map stays live the whole session, so the bed knows
        where every nanoid is at every moment*): satisfied WITHOUT a
        re-stamp daemon. A transition stamps WHICH map it saw ONCE (T07's
        capture-once); this face JUDGES the recorded deed against the
        LIVING map's current tick at READ time. The plan's "watchdog
        refresh re-stamps every interval" is thereby SATISFIED by
        read-time evaluation — the equivalence holds because the only
        observable a re-stamp could change (which tick the row is judged
        against) is read through the living map at every inspection
        anyway: staleness computed vs the CURRENT tick + budget needs
        zero polling and is inherently correct at the instant it is
        asked. The T04 Watchdog's save-cycle keeps the MAP alive; the
        rows just read it. A stale flag HALTS NOTHING here — flags are
        data, spoken and receipt-visible (the dispatch wall is
        T04/T06's)."""
        stale = self.flag_stale_rows()
        if self._map is None:
            state = "unbound"
            spoken = ("map-unbound — no liveness map is bound to this "
                      "roster; row freshness is unjudged (absent is "
                      "spoken, Law 171): flags ride None, nothing halts")
        elif self._map_reads_stale():
            state = "stale"
            spoken = (f"map stale — the bound map reads past the "
                      f"{LIVE_BUDGET_S:g}s liveness budget at read time; "
                      f"{len(stale)} stamped row(s) flagged — flags are "
                      f"data, spoken, halting nothing")
        elif stale:
            state = "live"
            spoken = (f"map live — {len(stale)} row(s) ride a stale "
                      f"witness (their latest map stamp trails the living "
                      f"tick past the {LIVE_BUDGET_S:g}s budget); flagged "
                      f"as data, spoken, halting nothing")
        else:
            state = "live"
            spoken = (f"map live — every row's latest map stamp sits "
                      f"within the {LIVE_BUDGET_S:g}s liveness budget")
        face = dict(self.counts())   # Law-7 columns, VERBATIM arithmetic
        face["stale"] = stale
        face["map_state"] = state
        face["spoken"] = spoken
        return face

    # -- the read-only views (copy-on-read; the ledger owns its data) --------------
    def _view(self, row: dict, judged: bool = True) -> dict:
        """The immutable row view (a copy — callers never reach into the
        ledger; T07's copy-on-read sanctity).

        With ``judged`` (the default for every USER-facing face —
        :meth:`row`, :meth:`rows`, :meth:`record`) the T09 computed fields
        ride along: ``map_stale_flag`` (True/False/None) and
        ``map_freshness`` ("fresh"/"stale"/"map-unbound"), both computed
        AT READ time by :meth:`_judge_row` against the LIVING map — and
        mutating nothing.

        ``judged=False`` is the PLAIN LEDGER view — the shape
        :meth:`ledger_sha256` digests and :meth:`save` persists (both
        T07-frozen): the digest must remain a function of the FACTS alone
        (a living map's tick breathing under a bound roster must never
        wobble the tamper evidence or the content-tied store name), and
        the store file carries deeds, not judgments (a reloaded ledger
        re-judges against ITS bound map)."""
        view = {"nanoid_id": row["nanoid_id"], "plan_id": row["plan_id"],
                "step_seq": row["step_seq"],
                "address": dict(row["address"]), "state": row["state"],
                "issued_ts": row["issued_ts"],
                "events": [dict(e) for e in row["events"]]}
        if judged:
            flag, freshness = self._judge_row(row)
            view["map_stale_flag"] = flag
            view["map_freshness"] = freshness
        return view

    def row(self, nid: str) -> dict:
        """The live row as an IMMUTABLE VIEW (a copy — callers never reach
        into the ledger). Unknown ids raise KeyError, spoken."""
        if nid not in self._rows:
            raise self._unknown_nid(nid)
        return self._view(self._rows[nid])

    def rows(self) -> list:
        """All rows, issuance order, as immutable views."""
        return [self._view(self._rows[nid]) for nid in self._order]

    # -- the census (Law 7) ----------------------------------------------------------
    def counts(self) -> dict:
        """The census columns: ``out`` = GRANTED (every row issued, ever —
        nothing leaves the ledger, so out == len(rows));
        ``in`` = SERVED (rows in :data:`RETURNED`).
        Owner-language: served + owed == granted, where
        owed = out − in is the swarm's open debt.
        """
        served = sum(1 for nid in self._order
                     if self._rows[nid]["state"] == RETURNED)
        return {"out": len(self._order), "in": served}

    def census_balanced(self) -> bool:
        """True when the swarm BALANCES: served + owed == granted ⇔
        out == in ⇔ owed = out − in == 0 ⇔ every issued soul came home."""
        c = self.counts()
        return c["out"] == c["in"]

    def ledger_sha256(self) -> str:
        """The sha256 of the FULL event ledger (rows in issuance order,
        canonical JSON) — the census receipt's integrity carry.

        Hashed over the PLAIN ledger views (``judged=False``): the digest
        is a function of the FACTS alone — riders included, nothing on
        disk invisible — and never of the T09 read-time freshness
        judgment, whose verdict legitimately breathes with the living
        map's tick (a stable digest under a breathing map is the resume
        contract)."""
        payload = [self._view(self._rows[nid], judged=False)
                   for nid in self._order]
        blob = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    # -- the close-out ------------------------------------------------------------------
    @property
    def census_sealed(self) -> bool:
        """True when a census RECEIPT was SEALED for this roster at a
        close — the T11 one-census-per-flight flag (Law 7's accounting
        keeps ONE census per flight; the recall lane reads it through the
        store — save/load — so a re-recall of an already-closed roster
        balances without sealing a duplicate census receipt). A close with
        no sealer bound (the spoken-unsealed face) latches NOTHING: no
        receipt reached the world, so the first capable closer still owes
        the seal."""
        return bool(self._census_sealed)

    def close(self, receipt_sealer=None) -> dict:
        """Close the working set: refuse an unbalanced census, else seal
        ``nanoid-census``.

        An unbalanced swarm (some soul still owed) raises the typed
        :class:`CensusUnbalancedRefused`
        (``R2_NANOID_CENSUS_UNBALANCED_REFUSED``) with BOTH counts
        spoken — the set cannot close while the bed's dose has not
        crossed both ways (Law 7).

        With a ``receipt_sealer`` the census report ``{"kind":
        "nanoid-census", "provenance": "instrument", "model": {...},
        "plan_id", "counts", "balanced", "ledger_sha256", "n_rows"}`` is
        handed over: a zero-arg-report callable (the capturing-stub /
        seal-fn pattern) or a :class:`~phibed.receipts.chain.ReceiptChain`
        (sealed through ``.append`` — the CLI/chain pattern). Without a
        sealer the census verdict still returns; ``receipt`` is None and
        the absence is spoken (Law 171). EITHER WAY the census report
        itself rides the return as ``"report"`` — the no-sealer speech
        lives on that report (``report["sealer"]``) and is OBSERVABLE at
        the call site (a refusal/utterance that dies inside a frame never
        handed back would be a silent absence — forbidden here; DoD S6's
        UI reads the same key for both faces).

        T09 (ADDITIVE): the report also carries the map-freshness truth —
        ``"map_state"`` (``"live"`` | ``"stale"`` | ``"unbound"``) and
        ``"map_stale"`` (the stale nids, :meth:`census_face`'s list) —
        passed through from :meth:`census_face` so the receipt speaks
        WHAT the closing swarm's rows witnessed. Additive keys only: the
        legacy receipt grammar above is untouched.
        """
        counts = self.counts()
        if counts["out"] != counts["in"]:
            raise CensusUnbalancedRefused(
                f"{R2_NANOID_CENSUS_UNBALANCED_REFUSED}: the swarm does "
                f"not balance — out={counts['out']} in={counts['in']} "
                f"(served + owed == granted, Law 7; "
                f"owed={counts['out'] - counts['in']} soul(s) still "
                f"outside) — the working set cannot close while the "
                f"dose has not crossed both ways")
        ledger_sha = self.ledger_sha256()
        face = self.census_face()   # T09: the map truth rides the receipt
        report = {
            "kind": "nanoid-census",
            "provenance": "instrument",
            "model": {"name": "phibed_nanoid_census", "version": "1.0.0",
                      "calibration_id": "LC-07-law7-census",
                      "physics": "classical",
                      "label": "[nanoid census: served + owed == granted]"},
            "plan_id": self.plan_id,
            "counts": counts,
            "balanced": True,
            "n_rows": len(self._order),
            "ledger_sha256": ledger_sha,
            "law": ("Law 7 (served + owed == granted) — the census "
                    "proves the dose crossed both ways: out == in"),
            "map_state": face["map_state"],      # T09, additive
            "map_stale": list(face["stale"]),    # T09, additive
        }
        receipt = None
        if receipt_sealer is not None:
            if hasattr(receipt_sealer, "append"):
                receipt = receipt_sealer.append(report)
            else:
                receipt = receipt_sealer(report)
            if receipt is not None:
                # T11: a census RECEIPT reached the world — latch the
                # one-census-per-flight flag (the already-closed face
                # of the recall lane reads it through the store).
                self._census_sealed = True
        else:
            report["sealer"] = ("none bound — the census verdict stands "
                                "unsealed (absent is spoken, Law 171)")
        return {"balanced": True, "counts": counts,
                "ledger_sha256": ledger_sha,
                "n_rows": len(self._order), "receipt": receipt,
                "report": report}

    # -- persistence (resumable; the append continues forward) ---------------------------
    def save(self, path=None) -> Path:
        """Write the roster atomically (the public
        ``phibed.session.atomic_write_text`` writer — T04's promotion)
        and return the path.

        Default: the env-overridable store dir (:func:`store_dir`),
        filename ``nanoid_roster_<plan>-<n-rows>-<ledger8>.json`` — the
        plan token is sanitized for a filename, the row count and the
        ledger digest's first 8 hex ride the stem (the CONTENT-TIED name):
        two distinct same-plan rosters at the same row count never clobber
        each other's store file, and the name is deterministic given the
        ledger (the resume contract: a restarted roster re-points at its
        own store). An explicit ``path`` bypasses the derivation.
        """
        if path is None:
            safe = "".join(c if c.isalnum() or c in "-_" else "_"
                           for c in self.plan_id)
            path = (store_dir() / f"nanoid_roster_{safe}-"
                    f"{len(self._order)}-{self.ledger_sha256()[:8]}.json")
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema": SCHEMA,
            "plan_id": self.plan_id,
            "seq": self._seq,           # the mint counter: forward after load
            # T11: the one-census-per-flight flag rides the store, so a
            # reloaded roster KNOWS its census receipt was already sealed
            # (the recall lane's already-closed idempotence face reads it).
            "census_sealed": bool(self._census_sealed),
            # PLAIN ledger views (deeds, not judgments — the T09 freshness
            # flags are read-time truth and are NOT persisted; a reloaded
            # roster re-judges against ITS OWN bound map)
            "rows": [self._view(self._rows[nid], judged=False)
                     for nid in self._order],
        }
        atomic_write_text(path, json.dumps(payload, indent=2,
                                           ensure_ascii=False))
        return path

    @classmethod
    def load(cls, path) -> "Roster":
        """Roundtrip-faithful load; malformed input raises the TYPED
        :class:`RosterStoreError` — data, not a crash, at the load API
        (the ``session_map`` discipline: the schema tag is CHECKED,
        expected vs found named).

        The validations, all SPEAKED never healed: the ``plan_id`` is
        REQUIRED (a census never floats plan-free); nanoid ids are unique
        (an accounting lane never double-counts a soul); every address
        passes the SAME gate issuance does (:meth:`_validate_address` —
        single source of the digit-0 law, so a disk-corrupted digit 0 /
        rung 0 / non-int refuses as malformed); and the transition-shaped
        events must sit exactly on the ladder implied by ``state``.

        RIDERS (T08's plan mandate — 'record packet_sha256 into the
        census row event log'; later lanes bolt onto the same rows): any
        dict event WITHOUT a ladder state is an opaque ledger rider, rode
        verbatim and counted by nothing; a non-dict event is malformed
        either way. The tamper evidence is unchanged: :meth:`ledger_sha256`
        hashes the FULL ledger — riders included — so nothing on disk is
        invisible to the digest.

        On load the ledger continues FORWARD: the rows return verbatim
        (states, addresses, events) and the mint counter returns with
        them, so a resumed roster never re-mints a spent id. The T11
        one-census-per-flight flag (``census_sealed``) returns too;
        pre-T11 stores default it False — spoken, never healed.
        """
        path = Path(path)
        try:
            raw = path.read_text(encoding="utf-8")
            doc = json.loads(raw)
        except (OSError, ValueError) as exc:
            # OSError: absent/unreadable; ValueError: JSONDecodeError AND
            # UnicodeDecodeError — the whole malformed-file family.
            raise RosterStoreError(
                f"the nanoid-roster file {path} is unreadable or "
                f"malformed: {exc}") from exc
        if not isinstance(doc, dict):
            raise RosterStoreError(
                f"the nanoid-roster file {path} is not a roster: a "
                f"top-level JSON object was expected, got "
                f"{type(doc).__name__}")
        found_schema = doc.get("schema")
        if found_schema != SCHEMA:
            raise RosterStoreError(
                f"the nanoid-roster file {path} carries the wrong schema "
                f"tag: expected {SCHEMA!r}, found {found_schema!r} — not "
                f"a roster this build trusts")
        rows = doc.get("rows")
        if not isinstance(rows, list):
            raise RosterStoreError(
                f"the nanoid-roster file {path}: 'rows' must be a list")
        seq = doc.get("seq")
        if not isinstance(seq, int) or isinstance(seq, bool):
            raise RosterStoreError(
                f"the nanoid-roster file {path}: 'seq' must be an integer "
                f"(the mint counter)")
        # the plan_id is REQUIRED (never defaulted): a census that floats
        # plan-free is not a census — the T06 wall hangs on this field.
        if "plan_id" not in doc or doc["plan_id"] is None:
            raise RosterStoreError(
                f"the nanoid-roster file {path}: 'plan_id' is required — "
                f"a census never floats plan-free")
        roster = cls(plan_id=str(doc["plan_id"]))
        seen_ids: set = set()
        for stored in rows:
            # re-validate the stored shapes WITHOUT clamping: a truncated
            # row on disk is a malformed store, spoken — never healed.
            nid = (stored or {}).get("nanoid_id")
            if not isinstance(nid, str) or not nid:
                raise RosterStoreError(
                    f"the nanoid-roster file {path}: a row lacks its "
                    f"'nanoid_id'")
            if nid in seen_ids:
                raise RosterStoreError(
                    f"the nanoid-roster file {path}: duplicate row for "
                    f"nanoid {nid!r} — an accounting lane never "
                    f"double-counts a soul; a corrupt store is refused, "
                    f"not healed")
            seen_ids.add(nid)
            try:
                addr_in = stored["address"]
                if not isinstance(addr_in, dict):
                    raise TypeError("'address' must be an object")
                # SINGLE SOURCE OF THE ADDRESS LAW: the disk row passes
                # the SAME gate issuance does (:meth:`_validate_address`)
                # — a disk-corrupted digit 0 / rung 0 / non-int refuses
                # here as malformed (the wrapped code carries the same
                # R2_NANOID_ZERO_REFUSED speech), never healed.
                address = dict(roster._validate_address(
                    addr_in.get("technique"), addr_in.get("rung"),
                    addr_in.get("digit"), addr_in.get("variant"),
                    addr_in.get("structure")))
                events_raw = stored["events"]
                if not isinstance(events_raw, list):
                    raise TypeError("'events' must be a list")
                # RIDER-TOLERANT LADDER CHECK: only TRANSITION-shaped
                # events count against the ladder; every OTHER dict event
                # is an opaque ledger rider, rode verbatim (T08's
                # packet_sha256 dispatch records and later lanes'). The
                # ladder subsequence must be EXACTLY the rungs implied by
                # ``state``, in order — count AND order, both spoken on
                # mismatch. A non-dict event is malformed either way.
                transitions: list = []
                events: list = []
                for e in events_raw:
                    if not isinstance(e, dict):
                        raise TypeError(
                            "every event (riders included) must be a dict")
                    ev_state = e.get("state")
                    if (isinstance(ev_state, str)
                            and ev_state in STATE_ORDER):
                        transitions.append(ev_state)
                    events.append(dict(e))
                state = stored["state"]
                if state not in STATE_ORDER:
                    raise KeyError(state)
                want = list(STATES[:STATE_ORDER[state] + 1])
                if transitions != want:
                    raise KeyError(
                        f"state {state} implies the transition ladder "
                        f"{want} in order; the row carries "
                        f"{transitions}")
                roster._rows[nid] = {
                    "nanoid_id": nid,
                    "plan_id": str(stored["plan_id"]),
                    "step_seq": int(stored["step_seq"]),
                    "address": address,
                    "state": state,
                    "issued_ts": float(stored["issued_ts"]),
                    "events": events,
                }
            except (KeyError, TypeError, ValueError) as exc:
                raise RosterStoreError(
                    f"the nanoid-roster file {path}: row {nid!r} is "
                    f"malformed: {exc}") from exc
            roster._order.append(nid)
        roster._seq = int(seq)
        # T11: the one-census-per-flight flag returns with the store.
        # BACKWARD COMPATIBILITY (spoken, never healed): a pre-T11 store
        # carries no key — the honest default is False (nothing known to
        # have been sealed; a capable re-close seals the FIRST census
        # receipt, still never a duplicate).
        roster._census_sealed = bool(doc.get("census_sealed", False))
        return roster
