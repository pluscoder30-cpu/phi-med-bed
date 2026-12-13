# phibed/session_map.py
# -*- coding: utf-8 -*-
"""phibed/session_map.py — the JOINT SESSIONMAP (LC-11; DoD Stage 1).

DoD Stage 1 (the owner's words, verbatim): "The Python runs the echolocation
and maps everything: the whole room, everything in the room, and the subject
in full, inside and out. The map is live, stored, and readable on the UI.
No map, no session — and a map of the body without the room it sits in is
not a map."

Before T03 the room map (``phibed/sniffer/room.py``), the people lane
(``phibed/sniffer/people.py``) and the body read (``diagnose``/``atlas``)
lived as SEPARATE artifacts. This module fuses them into ONE joint,
storable, freshness-stamped object — the object every later stage consumes.

JOINT BY CONSTRUCTION. A SessionMap is BUILT with a non-empty room half AND
a non-empty body half; a room-only or body-only map is REFUSED AT THE
CONSTRUCTOR (a ``ValueError`` naming the missing half). That refusal IS the
owner's Stage-1 rule expressed as an exception — a map of the body without
the room it sits in is not a map, so it cannot even exist here. (The
:meth:`SessionMap.load` face folds the same rule into the typed
:class:`SessionMapError`: a half-map on DISK is a malformed MAP FILE.)

Verdict: [DECLARED]. The map's FACES are spoken on the CLI output
(``room_source`` / ``body_source`` / ``roster_source``) — the map never
silently upgrades its provenance (Law 171). At T03 the body face is the
atlas address book + the rung lane (the structures with their field-carried
rung coherences); the FULL diagnose chain lands in T05+ and DEEPENS that
face — the contract here is the ENVELOPE the deeper read plugs into.

LAW WIRING:

 * Law 171 (the never-zero φ⁻¹ floor; absent is spoken): any MISSING
   coherence reading entering the map — ``None``, NaN, ±inf, or an exact
   0 (zero is a crossing, never a rest state; DBW Axiom 0) — is stored as
   the φ-ground ``PHI_INV`` = 0.6180339887498949 beside an
   ``"absent_spoken": true`` marker. NEVER 0, never NaN. See
   :func:`normalize_reading`; the constructor sweeps the room/body halves
   through it at the DECLARED map-schema border — EXACTLY the reading
   slots ``("coherence", "rung_coherence")`` (``READING_SLOTS``), no more.
   Lane INTERIORS own their own declared floors and are deliberately NOT
   second-guessed: e.g. the room coherence ledger's per-row readings ride
   beside the room lane's declared 1e-300-class floors
   (``phibed/sniffer/law189.py::FIDELITY_FLOOR``), and the echo layers'
   aggregate ``*_coherence`` keys keep the values their lanes spoke.
   Control parameters (``kappa``, depths, taps, counts) are not readings;
   their zeros sail through.
 * Law 189 (the room seen by coherence transport; fidelity ``e^(−1/φ)``
   per λ): the room half carries the ``phibed/sniffer/room.py::
   build_room_map`` SHAPE — the coherence ledger + the delay-spread
   boundaries + the echo/deviation blocks. Accepted dict-in; a live
   capture is NOT required to construct.
 * FRESHNESS: ``created_ts`` is the birth epoch, ``tick`` the latest
   liveness stamp (:meth:`SessionMap.touch` renews it);
   :meth:`SessionMap.is_stale` measures against ``LIVE_BUDGET_S`` = 30.0 s
   — the campaign's declared lock-refresh constant
   (``16_GLOBAL_TECH_CONVERSION/05_WAVE_CLI_DEVICE.md`` LOCK bullet:
   "refresh 30 s").

STORAGE: :meth:`SessionMap.save` writes the CANONICAL JSON
(sort_keys + tight separators) atomically (the temp-twin + ``os.replace``
guard, the same pattern as ``phibed/session.py::atomic_write_text`` —
renamed public at T04, the debt-(b) promotion; this module is a named
consumer of that writer). :meth:`SessionMap.load` roundtrips EXACTLY and
raises the typed :class:`SessionMapError` on a malformed file — data, not
a crash, at the load API — and CHECKS the payload's ``schema`` tag against
:data:`SCHEMA` before trusting the rest (the T04 debt-c enforcement). The
default store is ``datasets/live/session_map/`` anchored to
the CAMPAIGN ROOT (the ``phibed/connectivity.py::DEFAULT_GRAPH`` pattern —
this file's location, never the process CWD); ``PHIBED_SESSION_MAP_DIR``
overrides it.

LIVENESS ENFORCEMENT (T04; DoD Stage 4): staleness SEMANTICS are the
``tick``/``LIVE_BUDGET_S`` pair above; ENFORCEMENT is this module's
:class:`Watchdog` — the session-long heartbeat that refreshes the map
through an injected room callback, touches the tick and saves atomically —
and :meth:`Watchdog.assert_live_for_dispatch`, the refusal wall that raises
the typed :class:`MapStale` (map sha + staleness aboard) when a dispatch
would act on a map past the 30 s budget. A failed refresh is RECORDED on
the map's ``tick_errors`` slot (capped at :data:`WATCHDOG_MAX_TICK_ERRORS`,
each ``{utc, detail}``) and never faked: the map simply ages and the wall
speaks (Law 171 — absent is spoken).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from phibed import PHI_INV
from phibed.ears.contract import DROPPED as EAR_DROPPED
from phibed.ears.contract import check_contract
from phibed.ears.wifi_ear import WifiEar
from phibed.session import atomic_write_text

#: The campaign's declared lock-refresh budget (seconds): the map older than
#: this is STALE. Declared, not derived —
#: 16_GLOBAL_TECH_CONVERSION/05_WAVE_CLI_DEVICE.md, the LOCK bullet:
#: "refresh 30 s; loss of >= 2 locks -> hold-envelope + floors-continue".
LIVE_BUDGET_S = 30.0

#: The watchdog's ``tick_errors`` CAP (T04): the eight MOST RECENT refresh
#: failures ride the map ({utc, detail} each); the oldest fall off the end.
#: A cap, not an unbounded ledger — the store file stays bounded and the
#: recent truth is the actionable truth.
WATCHDOG_MAX_TICK_ERRORS = 8

#: The daemon beat loop's event-wait granularity (seconds). The loop paces
#: by ``stop_event.wait`` at this grain (never a bare sleep) so a stop is
#: honoured promptly without spinning the core.
_BEAT_POLL_S = 0.05

#: The default store dir, CAMPAIGN-ROOT anchored (parents[1] of THIS file —
#: the ``phibed/connectivity.py::DEFAULT_GRAPH`` pattern; identically
#: resolved whichever directory the process runs from).
DEFAULT_STORE = (Path(__file__).resolve().parents[1]
                 / "datasets" / "live" / "session_map")

#: The map payload's schema tag (the store files carry it; the load face
#: CHECKS it — :meth:`SessionMap.load` refuses any payload whose top-level
#: ``schema`` differs from or lacks this tag, naming expected vs found).
#: v2 widens exactly here — emit-side :meth:`SessionMap.to_dict`,
#: accept-side the ``load()`` comparison; never a second check site.
SCHEMA = "phibed/session-map-v1"

#: The coherence READING slots the Law-171 sweep guards — the DECLARED
#: map-schema border, exact not greedy. ``coherence`` names a field-coherence
#: reading throughout the estate (the ledger rows, the lock-ons, the
#: readouts); ``rung_coherence`` names the body half's per-structure rung
#: reading (the atlas address book + the rung lane). Anything ELSE with a
#: coherence-sounding name — the 120+ estate-wide ``*_coherence`` keys that
#: are lane-INTERIOR aggregates (the room ledger's per-row ``coherence``
#: beside its declared 1e-300-class floors; the lock-on echoes) — is
#: deliberately NOT swept: those lanes own their own declared floors, and
#: the sweep must not second-guess a lane's interior. Control PARAMETERS
#: (``kappa``, depths, taps, ids, counts, timestamps) are likewise NOT
#: swept — their zeros are real values, not nulls.
READING_SLOTS: tuple = ("coherence", "rung_coherence")


class SessionMapError(ValueError):
    """A session-map STORE problem: unreadable, malformed, or a half-map on
    disk. Typed so the load face reports DATA about the store, never a
    crash (Law 171)."""


def store_dir() -> Path:
    """The session-map store directory.

    ``PHIBED_SESSION_MAP_DIR`` overrides the campaign-anchored default
    (:data:`DEFAULT_STORE`). Read at CALL time, so tests (and operators)
    re-point the store without reloading the module.
    """
    return Path(os.environ.get("PHIBED_SESSION_MAP_DIR", str(DEFAULT_STORE)))


def default_store_path(created_ts: float) -> Path:
    """The store file for a map born at ``created_ts`` (UTC-stamped name).

    THE SAME-MS TIEBREAKER (T04 debt d): an 8-hex ``uuid4`` tail follows
    the millisecond stamp — two maps born within the SAME millisecond (a
    refresh burst, a test loop) never collapse onto one dangling file.
    ``uuid4`` was chosen over the map's own ``sha256[:8]`` because the
    digest is not computable before the payload exists (the path is an
    INPUT to :meth:`SessionMap.save`, not an output) and over a
    ``time.time_ns()`` microsecond tail because clocks repeat; a random
    tail makes same-ms collisions improbable-by-construction and never
    reads a second clock.
    """
    stamp = datetime.fromtimestamp(float(created_ts), tz=timezone.utc)\
        .strftime("%Y%m%dT%H%M%S.%f")[:-3]
    return store_dir() / f"session_map_{stamp}Z_{uuid.uuid4().hex[:8]}.json"


def canonical_json(payload: dict) -> str:
    """The canonical JSON rendering (sorted keys, tight separators) — the
    ONE serialization every store write and every sha256 hashes."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def normalize_reading(value) -> dict:
    """Floor any MISSING coherence reading at the φ-ground (Law 171).

    The ONE conversion every reading passes through to enter the map.
    Returns the reading RECORD::

        {"value": <float>, "absent_spoken": <bool>[, "given": <float>]}

    ``None`` / NaN / ±inf / a non-numeric / an exact ``0`` (zero is a
    crossing, never a rest state — DBW Axiom 0; a stored 0.0 coherence
    would be a NULL masquerading as a state) become
    ``{"value": PHI_INV, "absent_spoken": True}`` — the φ-ground
    0.6180339887498949, NEVER 0, never NaN. When the refused input was a
    finite number (the upgraded zero case) it rides along as ``given``:
    the upgrade is SPOKEN, not erased. A finite positive value passes
    through unchanged with ``absent_spoken: False``.
    """
    raw = value
    try:
        if isinstance(raw, bool) or raw is None:
            raise TypeError("booleans/None are not numeric readings")
        fv = float(raw)
    except (TypeError, ValueError):
        fv = float("nan")
    if not math.isfinite(fv) or fv <= 0.0:
        rec: dict = {"value": PHI_INV, "absent_spoken": True}
        if (isinstance(raw, (int, float)) and not isinstance(raw, bool)
                and math.isfinite(float(raw))):
            rec["given"] = float(raw)
        return rec
    return {"value": fv, "absent_spoken": False}


def _harden_readings(node):
    """Recursively sweep the DECLARED reading slots (``READING_SLOTS``) through
    :func:`normalize_reading` — the map-schema border, exact not greedy.

    Returns a deep COPY (the map owns its data; the caller's dicts are
    never mutated). Keys OUTSIDE ``READING_SLOTS`` recurse untouched: the
    lane-interior aggregates keep their own declared floors (the room
    ledger's 1e-300-class ``coherence`` rows, the echo layers), and the
    control parameters keep their zeros. ``READING_SLOTS`` values of
    None/NaN/±inf/0 gain the φ-ground + the ``absent_spoken: true`` marker
    alongside (an upgraded finite zero also rides as ``given``).
    """
    if isinstance(node, dict):
        out = {}
        for key, val in node.items():
            if key in READING_SLOTS:
                rec = normalize_reading(val)
                out[key] = rec["value"]
                if rec["absent_spoken"]:
                    out["absent_spoken"] = True
                    if "given" in rec:
                        out["given"] = rec["given"]
            else:
                out[key] = _harden_readings(val)
        return out
    if isinstance(node, list):
        return [_harden_readings(item) for item in node]
    return node


def room_ears_state(csi_source=None, report=None) -> dict:
    """The room's ear state THROUGH the ears face (T25, pair 2 — the
    ``ears``↔``session`` seam).

    The joint map's room truth carries the ear's OWN verdict, never a
    re-derived name: the wifi ear STATE face (``phibed.ears.wifi_ear.
    WifiEar.read``) is asked on the room's capture (``csi_source`` — the
    same feed the room half was built from), or a caller-supplied
    serialized ear report (``report`` — an ``EarReport`` or its dict; the
    contract's designed re-check of a serialized verdict) is taken as the
    face's word. The serialized verdict is re-checked through
    ``phibed.ears.contract.check_contract``; a contract-FAILING ear
    speaks DROPPED through the face — the violations named, the reading
    absent, never a half-legal LIVE claim (Laws 171/2397).

    Returns the VERDICT RECORD the map's room truth carries::

        {"ear": <name>, "status": "LIVE"|"DROPPED",
         "reason": <the face's own spoken reason>,
         "reading_present": <bool>,
         "ears_source": <what the ear was handed, or None>}

    The full reading stays in the ear's own lane (the room half IS the
    room's CSI-derived truth; the verdict record stays light and
    JSON-legal for the store and the receipt body).
    """
    if report is None:
        report = WifiEar(csi_source=csi_source).read()
    block = report.as_dict() if hasattr(report, "as_dict") else dict(report)
    violations = check_contract(block)
    if violations:
        return {"ear": block.get("ear", "<unnamed>"),
                "status": EAR_DROPPED,
                "reason": ("the ear's report failed its contract ("
                           + "; ".join(violations)
                           + ") — the map speaks DROPPED through the "
                             "face, never a half-legal claim (Laws "
                             "171/2397)"),
                "reading_present": False,
                "ears_source": (str(csi_source)
                                if csi_source is not None else None),
                "contract_refused": True}
    return {"ear": block.get("ear"),
            "status": block.get("status"),
            "reason": block.get("reason"),
            "reading_present": block.get("reading") is not None,
            "ears_source": (str(csi_source)
                            if csi_source is not None else None)}


@dataclass
class SessionMap:
    """The joint room + body + roster map (ONE storable, freshness-stamped
    object — the DoD Stage-1 deliverable).

    Attributes:
        room: the room half — the ``phibed/sniffer/room.py::build_room_map``
            SHAPE (the coherence ledger + the boundaries + the echo/
            deviation blocks), accepted dict-in (a live capture is NOT
            required to construct).
        body: the body half — the subject's structures with their rung
            coherences (the ``diagnose --json`` structures shape or the
            atlas readout), accepted dict-in.
        roster: who the session believes is present (labels spoken by the
            lane that produced them — the people lane's detected carrier
            ids, or the operator default with the downgrade spoken).
        created_ts: the birth epoch (float, wall-provenance seconds).
        tick: the latest liveness stamp (renewed by :meth:`touch`);
            freshness is measured against ``LIVE_BUDGET_S``.
        ears: the ROOM-TRUTH's ear face record (T25, the
            ``ears``↔``session`` seam) — the wifi ear's OWN LIVE/DROPPED
            verdict + spoken reason, spoken through
            :func:`room_ears_state` (the ears face, never a re-derived
            name). A BIRTH-TIME record: the watchdog's refreshed maps
            speak no ears verdict (the face is not re-asked on a beat —
            absent is spoken rather than a stale LIVE). ``None`` = no
            ear verdict was asked; the store payload omits the key, so
            an earless map hashes byte-identically to its T03 form.
    """

    room: dict = field(default_factory=dict)
    body: dict = field(default_factory=dict)
    roster: list = field(default_factory=list)
    created_ts: float = 0.0
    tick: float = 0.0
    #: The liveness WATCHDOG's error slot (T04): the most recent refresh
    #: failures, ``{utc, detail}`` records capped at
    #: :data:`WATCHDOG_MAX_TICK_ERRORS`. Empty on an unwatched map. A CONTROL
    #: record, not a reading — the slots never enter the Law-171 sweep.
    tick_errors: list = field(default_factory=list)
    #: The ROOM-TRUTH's ear face record (T25; see the ``ears`` attribute
    #: doc above). The face's OWN verdict — never swept, never re-derived.
    ears: Optional[dict] = None

    # -- construction: the joint rule ----------------------------------------
    def __post_init__(self):
        if not isinstance(self.created_ts, (int, float)):
            raise ValueError("created_ts must be a numeric epoch")
        if not isinstance(self.tick, (int, float)):
            raise ValueError("tick must be a numeric epoch")
        self.created_ts = float(self.created_ts)
        self.tick = float(self.tick)
        missing = []
        if not (isinstance(self.room, dict) and self.room):
            missing.append("room")
        if not (isinstance(self.body, dict) and self.body):
            missing.append("body")
        if missing:
            raise ValueError(
                "a SessionMap requires BOTH halves: the "
                + " and the ".join(missing)
                + " half"
                + ("s are" if len(missing) > 1 else " is")
                + " missing/empty — a map without the room it sits in is "
                  "not a map (DoD Stage 1; the refusal is BY CONSTRUCTION)")
        self.room = _harden_readings(self.room)
        self.body = _harden_readings(self.body)
        self.roster = [str(r) for r in (self.roster or [])]
        # the error slot is copied, never aliased (the map owns its data —
        # the same ownership rule as room/body)
        self.tick_errors = [dict(e) for e in (self.tick_errors or [])
                            if isinstance(e, dict)]
        # the ears record is copied, never aliased — and it is a VERDICT
        # RECORD (a dict), never swept (the face's own words ride as spoken)
        if self.ears is not None:
            if not isinstance(self.ears, dict):
                raise ValueError(
                    "the map's ears record must be the ear face's "
                    f"verdict record (a dict), got "
                    f"{type(self.ears).__name__}")
            self.ears = dict(self.ears)

    # -- the flags + liveness --------------------------------------------------
    @property
    def has_room(self) -> bool:
        """The room half is present and non-empty (always True post-init)."""
        return isinstance(self.room, dict) and bool(self.room)

    @property
    def has_body(self) -> bool:
        """The body half is present and non-empty (always True post-init)."""
        return isinstance(self.body, dict) and bool(self.body)

    def staleness_s(self, now: Optional[float] = None) -> float:
        """Seconds since the last liveness stamp (``now`` defaults to the
        wall clock)."""
        import time
        current = float(time.time()) if now is None else float(now)
        return current - self.tick

    def is_stale(self, budget_s: float = LIVE_BUDGET_S,
                 now: Optional[float] = None) -> bool:
        """True when the map is older than the budget (the campaign's
        declared lock-refresh constant). Exactly at the budget the map is
        still fresh; STRICTLY past it, stale."""
        return self.staleness_s(now=now) > float(budget_s)

    def touch(self, ts: Optional[float] = None) -> float:
        """Renew the liveness stamp (``ts`` defaults to the wall clock) and
        return the new tick."""
        import time
        self.tick = float(time.time()) if ts is None else float(ts)
        return self.tick

    # -- the canonical self ----------------------------------------------------
    def to_dict(self) -> dict:
        """The map as a plain dict (the store payload and the receipt body;
        staleness is now-dependent and deliberately EXCLUDED — the hashed
        self is born-equal, not breath-dependent).

        ``tick_errors`` rides the payload ONLY when non-empty: an
        error-free map hashes byte-identically to its T03 form (the T03
        store files and receipts stay comparable across the debt-b/c/d
        promotion).
        """
        payload = {
            "schema": SCHEMA,
            "room": self.room,
            "body": self.body,
            "roster": list(self.roster),
            "created_ts": self.created_ts,
            "tick": self.tick,
        }
        if self.tick_errors:
            payload["tick_errors"] = [dict(e) for e in self.tick_errors]
        if self.ears:
            # the room-truth's ear face record rides ONLY when a verdict
            # was asked — an earless map hashes byte-identically to its
            # T03 form (the tick_errors comparability pattern)
            payload["ears"] = dict(self.ears)
        return payload

    @property
    def sha256(self) -> str:
        """The sha256 of the map's canonical JSON — recomputed on demand
        (the ticking map's identity evolves with its liveness stamp; a
        stored copy would lie about it)."""
        return hashlib.sha256(
            canonical_json(self.to_dict()).encode("utf-8")).hexdigest()

    # -- the store ---------------------------------------------------------------
    def save(self, path) -> Path:
        """Write the canonical JSON ATOMICALLY (the temp-twin +
        ``os.replace`` guard, the ``session.py::atomic_write_text``
        pattern) and return the path. Parents are created on demand."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(path, canonical_json(self.to_dict()))
        return path

    @classmethod
    def load(cls, path) -> "SessionMap":
        """Roundtrip-faithful load; malformed input raises the TYPED
        :class:`SessionMapError` (data, not a crash, at the load API —
        Law 171)."""
        path = Path(path)
        try:
            raw = path.read_text(encoding="utf-8")
            doc = json.loads(raw)
        except (OSError, ValueError) as exc:
            # OSError: absent/unreadable; ValueError: JSONDecodeError AND
            # UnicodeDecodeError (both ValueError subclasses) — the whole
            # malformed-file family, folded into one typed error.
            raise SessionMapError(
                f"the session-map file {path} is unreadable or malformed: "
                f"{exc}") from exc
        if not isinstance(doc, dict):
            raise SessionMapError(
                f"the session-map file {path} is not a session map: a "
                f"top-level JSON object was expected, got "
                f"{type(doc).__name__}")
        # THE SCHEMA TAG CHECK (T04 debt c — the promised enforcement): the
        # payload declares WHICH map contract it was written under; a file
        # tagged otherwise (or untagged) is not a map this build trusts.
        # The refusal NAMES both tags — expected vs found — never a silent
        # tolerate-and-guess (Law 171).
        found_schema = doc.get("schema")
        if found_schema != SCHEMA:
            raise SessionMapError(
                f"the session-map file {path} carries the wrong schema tag: "
                f"expected {SCHEMA!r}, found {found_schema!r} — not a "
                f"session map this build trusts")
        required = ("room", "body", "roster", "created_ts", "tick")
        absent = [key for key in required if key not in doc]
        if absent:
            raise SessionMapError(
                f"the session-map file {path} is missing the field(s) "
                f"{absent} — not a session map")
        if not isinstance(doc["roster"], list):
            raise SessionMapError(
                f"the session-map file {path}: 'roster' must be a list")
        for key in ("created_ts", "tick"):
            if not isinstance(doc[key], (int, float)):
                raise SessionMapError(
                    f"the session-map file {path}: '{key}' must be a "
                    f"numeric epoch")
        # the ears record (T25) is OPTIONAL but TYPED when present: a
        # non-dict value is a malformed MAP FILE (the same strictness the
        # schema tag and the roster shape carry)
        ears_raw = doc.get("ears")
        if ears_raw is not None and not isinstance(ears_raw, dict):
            raise SessionMapError(
                f"the session-map file {path}: 'ears' must be the "
                f"ear face's verdict record (a dict), got "
                f"{type(ears_raw).__name__}")
        try:
            errs_raw = doc.get("tick_errors")
            tick_errors = ([dict(e) for e in errs_raw
                            if isinstance(e, dict)]
                           if isinstance(errs_raw, list) else [])
            return cls(room=doc["room"], body=doc["body"],
                       roster=[str(r) for r in doc["roster"]],
                       created_ts=float(doc["created_ts"]),
                       tick=float(doc["tick"]),
                       tick_errors=tick_errors,
                       ears=ears_raw)
        except ValueError as exc:
            # a HALF-map on disk is a malformed MAP FILE: the load face
            # speaks it typed (the constructor's joint-rule ValueError,
            # folded into the typed store error).
            raise SessionMapError(
                f"the session-map file {path} is not a valid session map: "
                f"{exc}") from exc


# ---------------------------------------------------------------------------
# The liveness enforcement (T04; DoD Stage 4)
# ---------------------------------------------------------------------------
#: The stale-dispatch refusal code — the T04 wall's SINGLE HOME (the T06
#: consolidation): the ``map --require-live`` face (cli.py) and every
#: downstream dispatch lane (the T06 plan ledger) import and seal THIS
#: constant, never a re-spelled literal.
R2_MAP_STALE_REFUSED = "R2_MAP_STALE_REFUSED"


class MapStale(RuntimeError):
    """A dispatch was attempted on a STALE map — the refusal wall's typed
    exception (DoD Stage 4: the bed does not act on a map it cannot see
    live). Carries the evidence the refusal receipt speaks:

     * ``map_sha``      — the stale map's sha256 (ITS identity, spoken);
     * ``staleness_s``  — the measured seconds since the last tick;
     * ``budget_s``     — the budget that was crossed (the RAISED one —
       a tightened watchdog speaks its own tighter number).
    """

    def __init__(self, map_sha: str, staleness_s: float,
                 message: Optional[str] = None,
                 budget_s: float = LIVE_BUDGET_S):
        self.map_sha = str(map_sha)
        self.staleness_s = float(staleness_s)
        self.budget_s = float(budget_s)
        super().__init__(message or (
            f"the session map is STALE: {self.staleness_s:.3f}s since the "
            f"last tick (past the {self.budget_s:.1f}s live budget), sha "
            f"{self.map_sha[:16]}... — the bed does not dispatch on a map "
            f"it cannot see live (DoD Stage 4; absent is spoken, Law 171)"))


class Watchdog:
    """Owns a :class:`SessionMap`'s liveness for the duration of a working
    session (T04; DoD Stage 4).

    THE OWNER'S WORDS (DoD Stage 4, verbatim): "The echolocation map stays
    live the whole session, so the bed knows where everything in the room
    is — and where every nanoid is — at every moment." T03 gave the map
    staleness SEMANTICS (``tick`` vs ``LIVE_BUDGET_S`` = 30.0 s, the
    campaign's declared lock-refresh constant,
    16_GLOBAL_TECH_CONVERSION/05_WAVE_CLI_DEVICE.md LOCK bullet "refresh
    30 s"); the Watchdog is the ENFORCEMENT: it re-rooms the map on a
    heartbeat, and :meth:`assert_live_for_dispatch` is the wall any
    dispatch path crosses before acting — silently past-through while the
    map is inside the budget, the typed :class:`MapStale` the moment it
    is not. Every beat and every refusal speaks (Law 171: a failed
    refresh is RECORDED on the map's ``tick_errors`` slot, never faked —
    the map simply ages and the wall tells the truth; a stale map is
    absent-from-now, and absent is spoken).

    THREADING (the single-writer contract, no locks): whichever thread
    drives ``refresh``/``beat_forever`` is the SOLE WRITER. A beat never
    edits a map in place — it builds a whole FRESH :class:`SessionMap` and
    swaps the ``wd.sm`` REFERENCE (copy-on-write), so a reader never holds
    a half-folded map. Readers capture ``wd.sm`` ONCE per receipt (as
    :meth:`assert_live_for_dispatch` does at entry): staleness and sha256
    then speak of ONE coherent object, and a concurrent beat merely swaps
    the reference under them. No locking.

    Args:
        sm: the watched map (a :class:`SessionMap` with BOTH halves — the
            joint rule held at construction).
        refresh_room: the injected zero-arg callable returning a FRESH room
            dict (the test-seams rule: the room source is injected, never
            hardwired — no network in tests, no real sleeps in the loop).
        budget_s: the dispatch budget (default :data:`LIVE_BUDGET_S`).
        refresh_interval_s: the daemon heartbeat period (> 0).
        store_path: WHEN given, every successful refresh saves the map
            there atomically (:meth:`SessionMap.save`); when ``None`` the
            watchdog breathes in memory only.
    """

    def __init__(self, sm: SessionMap, refresh_room: Callable[[], dict], *,
                 budget_s: float = LIVE_BUDGET_S,
                 refresh_interval_s: float = 10.0,
                 store_path: Optional[Path] = None):
        if not isinstance(sm, SessionMap):
            raise TypeError(
                f"Watchdog watches a SessionMap, got {type(sm).__name__}")
        if not callable(refresh_room):
            raise TypeError("refresh_room must be a callable returning "
                            "a fresh room dict")
        if not (float(refresh_interval_s) > 0.0):
            raise ValueError("refresh_interval_s must be positive")
        if not (float(budget_s) > 0.0):
            raise ValueError("budget_s must be positive")
        self.sm = sm
        self.refresh_room = refresh_room
        self.budget_s = float(budget_s)
        self.refresh_interval_s = float(refresh_interval_s)
        self.store_path = Path(store_path) if store_path is not None \
            else None

    # -- the heartbeat -------------------------------------------------------
    def _record_tick_error(self, exc: BaseException,
                           now: Optional[float] = None) -> None:
        """Speak a failed beat onto the map's ``tick_errors`` slot (capped;
        the oldest falls off the end)."""
        utc = float(now) if now is not None else time.time()
        errs = list(self.sm.tick_errors) + [
            {"utc": utc,
             "detail": f"{type(exc).__name__}: {exc}"}]
        del errs[:-WATCHDOG_MAX_TICK_ERRORS]
        self.sm.tick_errors = errs

    def refresh(self, *, now: Optional[float] = None,
                ts: Optional[float] = None) -> str:
        """One heartbeat: call the injected room callback, fold the returned
        room into a FRESH map (same birth, same roster, the tick stamped to
        ``ts``/``now``/the wall clock), save atomically when a store path is
        held, and return the refreshed map's sha256 (the OLD map's sha when
        the beat failed).

        THE FAILURE CLAUSE (literally true for BOTH failure classes — the
        room callback raising AND the store save failing): the fresh map is
        assembled and SAVED BEFORE the swap (``self.sm = fresh`` happens
        LAST), so any failure leaves the watched map COMPLETELY UNTOUCHED —
        the old map stays in the dog's grip, the old tick stays unrenewed,
        the callback's room is never half-folded: the map simply AGES, the
        failure is RECORDED on the ``tick_errors`` slot either way
        (:meth:`_record_tick_error`), and the returned sha is the OLD
        map's OWN sha (recomputed — evolved by exactly the spoken error
        record, never the unborn fresh map's). This is what lets the
        daemon loop run forever without dying and without lying (Law 171).

        ``ts`` stamps the tick directly; ``now`` is the wall-reference for
        the error slot (and the tick when ``ts`` is absent) — both injected
        so tests stay deterministic.
        """
        try:
            new_room = self.refresh_room()
            tick = (float(ts) if ts is not None
                    else float(now) if now is not None else time.time())
            # SAVE-BEFORE-SWAP (the failure clause's mechanics): the fresh
            # map is persisted first; the ``self.sm`` swap happens LAST —
            # a failed save leaves the OLD map in place and speaking.
            fresh = SessionMap(room=new_room, body=self.sm.body,
                               roster=self.sm.roster,
                               created_ts=self.sm.created_ts,
                               tick=tick,
                               tick_errors=self.sm.tick_errors)
            if self.store_path is not None:
                fresh.save(self.store_path)
            self.sm = fresh
        except Exception as exc:  # noqa: BLE001 — recorded, never fatal
            self._record_tick_error(exc, now=now)
        return self.sm.sha256

    # -- the refusal wall ------------------------------------------------------
    def assert_live_for_dispatch(self, *, now: Optional[float] = None) -> float:
        """The dispatch gate: return the map's staleness, raising the typed
        :class:`MapStale` when it is STRICTLY past the budget (exactly at
        the budget the map is still fresh — the ``is_stale`` edge). The
        returned float is the evidence a caller may speak further. The
        ``self.sm`` snapshot is taken ONCE at entry — staleness and sha256
        speak of ONE map, never a torn pair (the threading contract)."""
        sm = self.sm  # the torn-evidence guard: ONE capture per receipt
        staleness = sm.staleness_s(now=now)
        if staleness > self.budget_s:
            raise MapStale(sm.sha256, staleness, budget_s=self.budget_s)
        return staleness

    # -- the daemon --------------------------------------------------------------
    def beat_forever(self, stop_event: "threading.Event", *,
                     now_fn: Callable[[], float] = time.monotonic) -> None:
        """The session-long heartbeat: refresh every
        ``refresh_interval_s`` until ``stop_event`` sets. Runs IN the
        calling thread (wrap it in a daemon thread for a background heart)
        and NEVER raises outward: ``refresh`` already records its failures,
        and this loop belt-and-braces records anything that could still
        escape, so one broken beat can never kill the watch (Law 171 — the
        last error is spoken on the map, not buried in a dead thread).

        Pacing is by ``now_fn`` (injectable for tests) with the wait going
        through ``stop_event.wait`` at :data:`_BEAT_POLL_S` granularity —
        never a bare sleep, promptly stoppable.
        """
        next_due = now_fn()
        while not stop_event.is_set():
            if now_fn() >= next_due:
                try:
                    self.refresh()
                except Exception as exc:  # noqa: BLE001 — never fatal
                    self._record_tick_error(exc)
                next_due = now_fn() + self.refresh_interval_s
            stop_event.wait(min(_BEAT_POLL_S, self.refresh_interval_s))
