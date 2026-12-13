# phibed/plan_ledger.py
# -*- coding: utf-8 -*-
"""phibed/plan_ledger.py — the PLAN-OF-RECORD LEDGER (T06; LC-08; DoD
Stage 3).

**Verdict: [DECLARED]** — the DoD Stage-3 rule is the owner's law, verbatim:
*the bed does not improvise — the plan precedes the deed*. NOTHING touches
the subject until a plan is SEALED. The :class:`PlanOfRecord` is the
immutable, chain-sealed contract of the session — per step the technique,
the rung, the digit, the structure and the target_state, bound to the
SessionMap sha the plan was planned against (``map_ref``). The wall law:
NO issuance without a sealed plan (the CLI's ``dispatch_plan`` looks the
plan up in this ledger first; an unknown plan id returns the sealed
``R2_PLAN_MISSING_REFUSED`` refusal AS DATA — the bed never improvises on a
body). After the dispatch the plan is the ruler the deed is measured
against: :func:`plan_vs_done` renders each step PENDING (no receipt), DONE
(a receipt with the matching step_seq and its 64-hex packet witness) or
DRIFT (a receipt whose payload mismatches the step — the drifted fields are
NAMED), the pure comparator T10/T11 measure with.

THE ADDRESS LAW IS SINGLE-SOURCED: this lane never re-implements the digit
law. Step validation routes through the roster lane's own gate
(:meth:`phibed.nanoid.roster.Roster._validate_address` — digits 1..9, no
digit 0, rungs >= 1), so a roster refuser's speech
(``R2_NANOID_ZERO_REFUSED``) arrives intact beside this lane's
``R2_PLAN_STEP_UNLAWFUL_REFUSED``. The variant, when a step does not declare
one, resolves through the estate's own rung→variant resolver (the atlas
address book's exact fallback,
``phibed.nanobots.squads.assign_type``) — woven, never re-declared.

THE ID MINT (the LC-17 lesson, learned twice): ``plan_id`` =
``"PLAN-"`` + 12 UPPER-hex of sha256 over the CANONICAL steps JSON — the
estate's own store/sha canonicalizer (:func:`phibed.session_map.
canonical_json`), content-addressed and deterministic. NO wall-clock ever
feeds the id: the same steps re-mint the same id byte-identically (the
rebuild/resume law), one changed step mints a different id, and the map the
plan was planned against is the plan's CONTEXT (``map_ref``), not its
identity — two seals of the same steps against different maps are the same
plan, re-sealed; the CHAIN keeps every seal, the registry is a find-aid.

THE MAP RESOLUTION: a plan's ``map_ref`` must RESOLVE to a session map the
bed actually holds. The scan reads the session-map lane's own store
(:func:`phibed.session_map.store_dir`, the ``PHIBED_SESSION_MAP_DIR``
override honored) — the lexicographically latest ``session_map_*.json`` is
the CURRENT live map; a plan whose ref matches no stored map's sha was
planned against a ghost and is refused ``R2_PLAN_MAP_UNLOADED_REFUSED``
(the bed does not plan against ghosts). At DISPATCH the live map's CURRENT
sha may differ from the plan's ref — that drift is DATA, never a refusal:
plans can outlive a map refresh; the drift is SPOKEN (``map_drift``:
plan_sha / live_sha / the decision-to-proceed speech) and every per-step
receipt carries the LIVE sha (the deed names the map it acted on).

REGISTRY: the in-memory face (:class:`PlanLedger`) + disk persistence, one
content-tied record file per sealed plan under ``datasets/live/
plan_ledger/`` campaign-anchored (the ``phibed/session_map.DEFAULT_STORE``
pattern — this file's location, never the process CWD), written through the
public :func:`phibed.session.atomic_write_text` (the temp-twin + os.replace
writer), schema-tagged ``phibed/plan-ledger-v1`` exactly like the roster and
session-map stores, ``PHIBED_PLAN_LEDGER_DIR`` overriding the dir. The load
face CHECKS the schema tag and re-crosses the address gate — a corrupted
record refuses as typed data (:class:`PlanLedgerStoreError`), never heals.

THE DISPATCH ENGINE: :func:`run_plan_dispatch` is the bridge the CLI's
``dispatch_plan`` drives AFTER its walls (unknown-plan refusal, the T04
``Watchdog.assert_live_for_dispatch`` liveness wall, the pre-flight). Per
step, in seq order: the nanoid is ISSUED through the roster lane (the
roster born bound to the live map), the instruction is sent THROUGH THE AIR
LANE (:func:`phibed.nanoid.air.send_instruction` — the transport posture
resolves exactly as the squads weave does: no transport → the offline
declared-rehearsal loopback, ``[MEASURED]``-graded rows, the mode SPOKEN;
a transport → the live ``[DECLARED]`` lane), the opaque rider
``{"directive", "packet_sha256"}`` rides the row post-deed (recorded by the
air lane itself — a rider follows a DEED), and the roster state advances
ISSUED → IN_FLIGHT (the dispatch's lawful next mark). Each step seals a
``plan-dispatch`` receipt (every dispatch receipt's seq > the plan
receipt's seq — the ordering contract). THE CENSUS IS SPOKEN, NEVER CLOSED
here: the swarm is in flight (out > in), the working set stays open — the
close-out is T11's recall. A transport death mid-air propagates as the
typed :class:`PlanDispatchInterrupted` (cause named, rows kept in memory,
nothing written into the void on disk) for the CLI to convert into the
dispatch-level refusal; the packet bytes are content-deterministic, so a
re-dispatch over a working vehicle replays the same witnesses row for row
(row-for-row replay-safety, the fresh-roster mint's own guarantee).

HOUSE VOCABULARY: this lane owns ``R2_PLAN_*`` (plus
``R2_MAP_STALE_REFUSED`` — the T04 wall's own code, SINGLE-HOMED on
``phibed.session_map`` beside ``MapStale``/``Watchdog`` and imported, never
re-spelled). The certify spine's
``_CERTIFY_SPINE_LANES`` is a different lane's shape and is not reused.
Never ``phi_constants.C_CRIT``: the anchors come from the phibed package
(``phibed.C_CRIT`` = 0.563263; C_TARGET 0.95; the φ⁻¹ floor 0.6180339887498949,
never zero — Law 171).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

from phibed import CAMPAIGN_DIR
from phibed.nanoid.roster import NanoidRefused, Roster
from phibed.session import atomic_write_text
from phibed.session_map import (
    R2_MAP_STALE_REFUSED,
    SessionMap,
    SessionMapError,
    canonical_json,
)
from phibed.session_map import store_dir as session_map_store_dir

#: The plan-ledger payload's schema tag (the store files carry it; the load
#: face CHECKS it — the ``session_map.SCHEMA`` discipline).
SCHEMA = "phibed/plan-ledger-v1"

#: The refusal codes this lane OWNS (house grammar: code string, spoken
#: reason, no silent clamps). ``R2_MAP_STALE_REFUSED`` is the T04 wall's
#: own code, SINGLE-HOMED on :mod:`phibed.session_map` beside
#: :class:`~phibed.session_map.MapStale`/:class:`~phibed.session_map.
#: Watchdog` (the sanctioned T06 consolidation): imported above, never
#: re-spelled at any seal site.
R2_PLAN_MISSING_REFUSED = "R2_PLAN_MISSING_REFUSED"
R2_PLAN_INVALID_REFUSED = "R2_PLAN_INVALID_REFUSED"
R2_PLAN_MAP_UNLOADED_REFUSED = "R2_PLAN_MAP_UNLOADED_REFUSED"
R2_PLAN_STEP_UNLAWFUL_REFUSED = "R2_PLAN_STEP_UNLAWFUL_REFUSED"
R2_PLAN_DISPATCH_INTERRUPTED_REFUSED = "R2_PLAN_DISPATCH_INTERRUPTED_REFUSED"
R2_PLAN_REGISTRY_UNWRITABLE_REFUSED = "R2_PLAN_REGISTRY_UNWRITABLE_REFUSED"

#: The default store dir, CAMPAIGN-ROOT anchored via the package's own
#: :data:`phibed.CAMPAIGN_DIR` (the ``phibed/session_map.DEFAULT_STORE``
#: pattern — the campaign root, never the process CWD).
DEFAULT_STORE = Path(CAMPAIGN_DIR) / "datasets" / "live" / "plan_ledger"

#: The live-map filename glob — the session-map lane's own store-file family
#: (``phibed.session_map.default_store_path`` names every file
#: ``session_map_<utc-stamp>Z_<uuid8>.json``; this lane scans that family).
LIVE_MAP_GLOB = "session_map_*.json"

#: The dispatch's directive — the squads weave's opening command word (the
#: air lane's ``directive`` rides every packet and every roster rider).
PLAN_DIRECTIVE = "BEGIN"

#: The plan step's grammar: the REQUIRED declared fields (the sketch's
#: verbatim contract) + the OPTIONAL declared variant. Anything else in a
#: step is refused (a step is spoken in full, never silently trimmed).
REQUIRED_STEP_FIELDS: tuple = ("seq", "technique", "rung", "digit",
                               "structure", "target_state")
OPTIONAL_STEP_FIELDS: tuple = ("variant",)
STEP_FIELDS: tuple = REQUIRED_STEP_FIELDS + OPTIONAL_STEP_FIELDS

#: The map_ref grammar: the SessionMap sha256 — 64 lowercase hex (the
#: :attr:`phibed.session_map.SessionMap.sha256` rendering).
_MAP_REF_PATTERN = re.compile(r"[0-9a-f]{64}")


# ---------------------------------------------------------------------------
# The typed refusals
# ---------------------------------------------------------------------------
class PlanUnlawful(ValueError):
    """Base class of the plan lane's typed refusals (a ``ValueError`` so the
    broad house net catches it; typed so the caller receives DATA)."""


class PlanStepUnlawful(PlanUnlawful):
    """A plan step is not a lawful step (missing/unknown fields, a non-int
    or out-of-alphabet digit, a rung-0 coast, non-contiguous seqs). The str
    carries ``R2_PLAN_STEP_UNLAWFUL_REFUSED`` AND — when the breach is the
    ADDRESS law — the roster gate's own ``R2_NANOID_ZERO_REFUSED`` speech
    verbatim (single-sourced, never re-spelled)."""


class PlanLedgerStoreError(ValueError):
    """A plan-ledger STORE problem: unreadable, malformed, a foreign schema
    tag, or a record whose id lies about its own steps. Typed so the load
    face reports DATA about the store, never a crash (Law 171)."""


class PlanDispatchInterrupted(RuntimeError):
    """A dispatch DEATH mid-air: a step's send raised after the wall and the
    pre-flight — the flight is interrupted, the souls issued before the
    death stand issued (kept in memory, nothing written into the void on
    disk), and the underlying cause rides ``cause`` (the squads weave's
    dispatch-level-refusal contract; row-for-row replay-safe — the packet
    bytes are content-deterministic, so a re-dispatch over a working vehicle
    reproduces the very same witnesses). ``code`` is the owning lane's
    refusal code (the air lane's dropped-transport code, or this lane's
    interrupted code).

    THE EVIDENCE IS THE ATTRIBUTE SURFACE (the CLI's conversion consumes
    these; evidence that dies inside the frame is a silent refusal —
    forbidden, Law 171)::

        code          the owning lane's refusal code (also speaks in the str)
        cause         the underlying exception — named, never swallowed
        flown         the COUNT of steps that flew (issued + witnessed +
                      receipt-sealed) before the interruption
        pointer_rows  the flown steps' sealed-receipt pointers ({seq, hash,
                      step_seq, nanoid_id, packet_sha256, ...})
        deed_rows     the flown steps' full deed rows
        air_mode      the air posture the flight was flying
                      ("rehearsal" | "live")

    The str is ``"<code>: <cause>"`` — the code SPOKEN (the house grammar:
    the str contains the code, ZeroDigitRefused-style).
    """

    def __init__(self, code: str, cause: BaseException, flown: int,
                 pointer_rows: list, deed_rows: list, air_mode: str):
        self.code = str(code)
        self.cause = cause
        self.flown = int(flown)
        self.pointer_rows = list(pointer_rows)
        self.deed_rows = list(deed_rows)
        self.air_mode = str(air_mode)
        super().__init__(f"{self.code}: {cause}")


# ---------------------------------------------------------------------------
# The store + the map resolution
# ---------------------------------------------------------------------------
def store_dir() -> Path:
    """The plan-ledger store directory.

    ``PHIBED_PLAN_LEDGER_DIR`` overrides the campaign-anchored default
    (:data:`DEFAULT_STORE`). Read at CALL time, so tests (and operators)
    re-point the store without reloading the module.
    """
    return Path(os.environ.get("PHIBED_PLAN_LEDGER_DIR", str(DEFAULT_STORE)))


def stored_session_maps(store=None) -> list:
    """The session maps the bed HOLDS, oldest birth first.

    Scans the session-map lane's own store (:func:`session_map_store_dir`,
    or an explicit ``store``) for :data:`LIVE_MAP_GLOB` files and loads each
    through :meth:`SessionMap.load` (the schema-tagged, typed load face). A
    file that refuses to load is not a map this lane invents truth about:
    it is skipped (the session-map lane's own typed error already spoke at
    ITS api); the returned pairs are the loadable truth. Returns
    ``(path, SessionMap)`` pairs sorted by PARSED ``created_ts`` (the birth
    the map itself vouches for), filename as the same-birth tiebreak —
    NEVER by filename alone: a non-stamp name (a backup, a manual copy)
    can sort anywhere lexicographically, and a hijack name must never
    outrank a real stamp. The LAST pair is the CURRENT map.
    """
    base = Path(store) if store is not None else session_map_store_dir()
    pairs = []
    for path in base.glob(LIVE_MAP_GLOB):
        try:
            pairs.append((path, SessionMap.load(path)))
        except SessionMapError:
            continue
    # THE ORDER IS BIRTH, NOT NAME: the lane's stamp-names happen to sort
    # in birth order, but the SORT KEY is the map's own created_ts (only
    # the filename breaks same-birth ties, the T04 tiebreaker's spirit).
    pairs.sort(key=lambda pair: (float(pair[1].created_ts), pair[0].name))
    return pairs


def current_session_map(store=None) -> SessionMap | None:
    """The CURRENT live session map — the newest stored one — or ``None``
    when the bed holds no map at all (absent is spoken by every caller)."""
    pairs = stored_session_maps(store)
    return pairs[-1][1] if pairs else None


# ---------------------------------------------------------------------------
# The step law (single-sourced through the roster gate)
# ---------------------------------------------------------------------------
def _assign_variant(rung: int) -> str:
    """The variant a step carries when it declares none — the estate's own
    rung→variant resolver (the atlas address book's exact fallback:
    ``d["variant"] or squads.assign_type(primary_rung)``). Lazy import: the
    nanobots graph is heavy at module import and this is a dispatch-time
    concern. Woven, never re-declared."""
    from phibed.nanobots.squads import assign_type
    return assign_type(int(rung))


def resolve_variant(step: dict) -> str:
    """The variant the DISPATCH issues with: the step's declared
    ``variant``, else the estate's rung→variant resolver. The SAME
    resolution the validator used, so the validated address is the issued
    address, byte for byte."""
    if "variant" in step:
        return str(step["variant"])
    return _assign_variant(step["rung"])


def normalize_step(raw: dict) -> dict:
    """Validate ONE plan step against the declared grammar + the ADDRESS
    law; return its normalized copy.

    The grammar: exactly :data:`REQUIRED_STEP_FIELDS` (plus the optional
    declared ``variant``) — an unknown field or a missing one is refused
    (a step is spoken in full, never trimmed and never guessed). The seq is
    a real int >= 1; ``technique``/``structure``/``target_state`` (and the
    optional ``variant``) are non-empty strings. The ADDRESS law is NOT
    re-implemented here: ``rung``/``digit`` cross the roster lane's own gate
    (:meth:`Roster._validate_address`) with the resolved variant, so an
    unlawful digit (0 above all — φ replaces zero) raises the roster's OWN
    speech, wrapped in :class:`PlanStepUnlawful` carrying BOTH codes.
    """
    if not isinstance(raw, dict):
        raise PlanStepUnlawful(
            f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: a plan step must be a dict, "
            f"got {type(raw).__name__} — the plan speaks every step in full")
    unknown = sorted(set(raw) - set(STEP_FIELDS))
    if unknown:
        raise PlanStepUnlawful(
            f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: the step carries unknown "
            f"field(s) {unknown} — the declared grammar is "
            f"{list(REQUIRED_STEP_FIELDS)} (+ the optional 'variant'); the "
            f"plan speaks every step in full, never a silent trim")
    missing = sorted(f for f in REQUIRED_STEP_FIELDS if f not in raw)
    if missing:
        raise PlanStepUnlawful(
            f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: the step is missing the "
            f"declared field(s) {missing} — the plan cannot command what it "
            f"does not name")
    seq = raw["seq"]
    if isinstance(seq, bool) or not isinstance(seq, int) or seq < 1:
        raise PlanStepUnlawful(
            f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: step seq {seq!r} is not a "
            f"positive integer — the plan's rungs are counted from 1")
    for field in ("technique", "structure", "target_state"):
        val = raw[field]
        if not isinstance(val, str) or not val.strip():
            raise PlanStepUnlawful(
                f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: step field {field!r} must "
                f"be a non-empty string, got {val!r}")
    if "variant" in raw and (not isinstance(raw["variant"], str)
                             or not raw["variant"].strip()):
        raise PlanStepUnlawful(
            f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: the declared 'variant' must "
            f"be a non-empty string, got {raw['variant']!r}")
    # THE ADDRESS LAW, SINGLE-SOURCED: the roster lane's own gate (digits
    # 1..9, no digit 0, rungs >= 1) — never a second digit law in this lane.
    variant = resolve_variant(raw)
    try:
        Roster(plan_id="plan-address-law-probe")._validate_address(
            raw["technique"], raw["rung"], raw["digit"], variant,
            raw["structure"])
    except NanoidRefused as exc:
        raise PlanStepUnlawful(
            f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: plan step seq {seq} is not a "
            f"lawful address — the roster lane's own gate refused it "
            f"({exc}); first, do no stray injections") from exc
    step = {
        "seq": int(seq),
        "technique": str(raw["technique"]),
        "rung": int(raw["rung"]),
        "digit": int(raw["digit"]),
        "structure": str(raw["structure"]),
        "target_state": str(raw["target_state"]),
    }
    if "variant" in raw:
        step["variant"] = str(raw["variant"])
    return step


def canonical_steps_json(steps) -> str:
    """The CANONICAL steps JSON — the estate's own store/sha canonicalizer
    (:func:`phibed.session_map.canonical_json`, sorted keys + tight
    separators). The ONE rendering the plan-id hash eats, so the id is
    independent of the caller's dict key order and immune to wall-clock
    noise (the LC-17 lesson)."""
    return canonical_json([dict(s) for s in steps])


# ---------------------------------------------------------------------------
# The PlanOfRecord
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class PlanOfRecord:
    """The IMMUTABLE sealed-contract candidate: the plan precedes the deed.

    Attributes:
        steps: the tuple of normalized step dicts — each carrying
            ``seq`` (contiguous from 1), ``technique``, ``rung``, ``digit``,
            ``structure``, ``target_state`` (+ the declared ``variant``
            when given). Validated at BIRTH through the roster lane's own
            address gate (single-sourced digit law; the draft is frozen, so
            validation cannot be outlived).
        map_ref: the SessionMap sha256 the plan was planned AGAINST (64-hex,
            the :attr:`SessionMap.sha256` grammar). Resolved against the
            live store at seal time by the CLI lane; the map is the plan's
            context, not its identity.
        plan_id: ``"PLAN-"`` + 12 UPPER hex of sha256 over the CANONICAL
            steps JSON (:func:`canonical_steps_json`) — content-addressed,
            deterministic, NEVER wall-clock-fed (the LC-17 lesson). Computed
            at birth; a caller-supplied id that disagrees with its own steps
            is refused (an id that lies about content is not an id).

    The dataclass is FROZEN: attribute writes raise. The birth COPIES the
    caller's step dicts (normalized), so post-birth mutations of the
    caller's data never reach the record. ``seq``s must be contiguous from
    1 — a plan with a hole is not a plan the bed can walk.
    """

    steps: tuple
    map_ref: str
    plan_id: str = ""

    def __post_init__(self):
        raw_steps = self.steps
        if not isinstance(raw_steps, (list, tuple)) or not raw_steps:
            raise PlanUnlawful(
                "a PlanOfRecord requires a non-empty list/tuple of step "
                f"dicts, got {type(raw_steps).__name__} — a plan of no "
                "steps is no plan")
        steps = tuple(normalize_step(dict(s)) for s in raw_steps)
        seqs = [s["seq"] for s in steps]
        if seqs != list(range(1, len(steps) + 1)):
            raise PlanStepUnlawful(
                f"{R2_PLAN_STEP_UNLAWFUL_REFUSED}: the step seqs {seqs} are "
                f"not contiguous from 1 — the plan walks 1..N in order, "
                f"never a hole, never a sideways numbering")
        object.__setattr__(self, "steps", steps)

        map_ref = self.map_ref
        if (not isinstance(map_ref, str)
                or not _MAP_REF_PATTERN.fullmatch(map_ref)):
            raise PlanUnlawful(
                f"map_ref must be the SessionMap sha256 (64 lowercase hex), "
                f"got {map_ref!r} — the plan binds to the map it was "
                f"planned against, never to a vibe")

        computed = ("PLAN-" + hashlib.sha256(
            canonical_steps_json(self.steps).encode("utf-8")
        ).hexdigest()[:12].upper())
        given = self.plan_id
        if given in ("", None):
            object.__setattr__(self, "plan_id", computed)
        elif str(given) != computed:
            raise PlanUnlawful(
                f"the supplied plan_id {str(given)!r} does not match the "
                f"id its own steps mint ({computed!r}) — the id is "
                f"CONTENT-ADDRESSED over the canonical steps JSON; an id "
                f"that lies about content is refused, never adopted")

    # -- the borders --------------------------------------------------------
    def revalidate(self) -> tuple:
        """The BORDER re-crossing: every step re-runs the SAME normalization
        + address gate (:func:`normalize_step`) it passed at birth — the
        seal wall and the dispatch wall call this before ANY flight (first,
        do no stray injections). Returns the re-validated step tuple."""
        return tuple(normalize_step(dict(s)) for s in self.steps)

    # -- the store shapes ------------------------------------------------------
    def to_dict(self) -> dict:
        """The record shape the registry stores (a plain dict; JSON-safe)."""
        return {"plan_id": self.plan_id, "map_ref": self.map_ref,
                "steps": [dict(s) for s in self.steps]}

    @classmethod
    def from_dict(cls, record: dict) -> "PlanOfRecord":
        """Rebuild the plan from its stored record; the id is re-derived
        from the steps and CHECKED against the stored one — a record whose
        id no longer matches its own steps is corrupt store, refused (typed,
        spoken, never healed). The steps re-cross the SAME address gate
        (birth validation) on the way up, so a disk-corrupted digit 0
        refuses here as the STEP refusal, roster speech intact."""
        if not isinstance(record, dict):
            raise PlanLedgerStoreError(
                f"a plan record must be a dict, got "
                f"{type(record).__name__}")
        for key in ("steps", "map_ref"):
            if key not in record:
                raise PlanLedgerStoreError(
                    f"the plan record is missing {key!r} — not a record "
                    f"this lane trusts")
        por = cls(steps=record["steps"], map_ref=record["map_ref"])
        given = record.get("plan_id")
        if given is not None and str(given) != por.plan_id:
            raise PlanLedgerStoreError(
                f"the plan record's plan_id does not match its own steps: "
                f"expected {por.plan_id!r} (content-addressed over the "
                f"canonical steps JSON), found {str(given)!r} — a plan "
                f"record whose id lies about its content is refused, "
                f"never healed")
        return por


# ---------------------------------------------------------------------------
# The registry (the in-memory face + the disk persistence)
# ---------------------------------------------------------------------------
def _safe_token(token: str) -> str:
    """Filename-safe token (the roster's sanitizer — content-tied names)."""
    return "".join(c if c.isalnum() or c in "-_" else "_"
                   for c in str(token))


class PlanLedger:
    """The sealed-plan registry: the in-memory face over the disk store.

    ``register`` keeps the sealed plan instantly reachable in memory AND
    persists one content-tied record file (``plan_<plan_id>.json`` — the
    id IS the content tie) through :func:`atomic_write_text`, schema-tagged
    :data:`SCHEMA`. ``get`` consults memory, then disk; the disk load face
    checks the schema tag and re-crosses the address gate (via
    :meth:`PlanOfRecord.from_dict`), so a corrupted or foreign record
    refuses as typed data (:class:`PlanLedgerStoreError`), never heals and
    never crashes the caller's frame.

    The registry is a FIND-AID: the chain keeps every seal (immutable
    history); re-sealing the same plan-id refreshes the record (last seal
    wins on disk, every seal's receipt stays on the chain).
    """

    def __init__(self, store=None):
        self._store_override = (Path(store)
                                if store is not None else None)
        self._memory: dict = {}

    @property
    def store(self) -> Path:
        """The store directory (env-overridable, campaign-anchored)."""
        return (self._store_override if self._store_override is not None
                else store_dir())

    def _record_path(self, plan_id: str) -> Path:
        return self.store / f"plan_{_safe_token(plan_id)}.json"

    def register(self, por: PlanOfRecord, *, sealed_seq: int,
                 receipt_hash: str, receipt_input_sha256,
                 sealed_ts: float | None = None) -> dict:
        """Register a sealed plan (memory + disk); returns the record.

        ``sealed_seq``/``receipt_hash``/``receipt_input_sha256`` carry the
        plan-of-record receipt's sealing provenance (the ordering contract's
        anchor: every dispatch receipt must seal LATER than ``sealed_seq``).
        ``sealed_ts`` is wall provenance ONLY — it never feeds the id (the
        id is content-addressed; the LC-17 lesson holds at every layer).
        """
        record = {
            "plan_id": por.plan_id,
            "map_ref": por.map_ref,
            "steps": [dict(s) for s in por.steps],
            "n_steps": len(por.steps),
            "sealed_seq": int(sealed_seq),
            "receipt_hash": str(receipt_hash),
            "receipt_input_sha256": (None if receipt_input_sha256 is None
                                     else str(receipt_input_sha256)),
            "sealed_ts": (float(time.time()) if sealed_ts is None
                          else float(sealed_ts)),
        }
        self._memory[por.plan_id] = record
        path = self._record_path(por.plan_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(path, canonical_json(
            {"schema": SCHEMA, "record": record}))
        return dict(record)

    def get(self, plan_id: str) -> dict | None:
        """The sealed plan's record — DISK first (the load face: the store's
        truth, validated FRESH on every lookup), memory as the fallback when
        the record file is absent (a store-less process that sealed in
        memory only). Returns ``None`` when no such plan is sealed (the
        dispatch wall's missing-plan face). The disk face checks the schema
        tag + the record's identity (the re-derived id MUST match the
        stored one) and re-crosses the address gate — a corrupted or
        tampered record refuses as typed data (a :class:`PlanStepUnlawful`
        carrying the roster gate's own speech, or a
        :class:`PlanLedgerStoreError`), never heals, never hides behind a
        stale memory copy."""
        plan_id = str(plan_id)
        path = self._record_path(plan_id)
        if path.exists():
            return self._load_record(path, plan_id)
        if plan_id in self._memory:
            return dict(self._memory[plan_id])
        return None

    def _load_record(self, path: Path, plan_id: str) -> dict:
        """Read + validate ONE record file (the disk load face)."""
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise PlanLedgerStoreError(
                f"the plan-ledger record {path} is unreadable or "
                f"malformed: {exc}") from exc
        if not isinstance(doc, dict):
            raise PlanLedgerStoreError(
                f"the plan-ledger record {path} is not a record: a "
                f"top-level JSON object was expected, got "
                f"{type(doc).__name__}")
        found = doc.get("schema")
        if found != SCHEMA:
            raise PlanLedgerStoreError(
                f"the plan-ledger record {path} carries the wrong schema "
                f"tag: expected {SCHEMA!r}, found {found!r} — not a plan "
                f"record this build trusts")
        record = doc.get("record")
        if not isinstance(record, dict) or "plan_id" not in record:
            raise PlanLedgerStoreError(
                f"the plan-ledger record {path} carries no 'record' object")
        PlanOfRecord.from_dict(record)  # the gate re-crossed; corrupt = typed refusal
        self._memory[plan_id] = record
        return dict(record)


# ---------------------------------------------------------------------------
# THE COMPARATOR — the ruler T10/T11 measure with
# ---------------------------------------------------------------------------
def plan_vs_done(plan, dispatch_receipts) -> list:
    """Measure the DEED against the PLAN, per step: PENDING / DONE / DRIFT.

    Pure function — no state, no I/O. ``plan`` is a :class:`PlanOfRecord`
    (anything exposing ``.steps`` works). ``dispatch_receipts`` is the
    per-step pointer rows the dispatch returned (``done["dispatch_
    receipts"]``) — each carrying ``step_seq`` + ``packet_sha256`` (the
    deed's 64-hex witness) + the deed's ``address``/``target_state`` when
    it flew:

    * ``PENDING`` — no receipt names the step's seq (the step never flew);
    * ``DONE``   — a receipt matches the seq AND carries its packet witness
      AND its payload agrees with the plan's address/target;
    * ``DRIFT``  — a receipt matches the seq but the deed drifted: a field
      (technique/rung/digit/structure/target_state, plus ``variant`` when
      the plan step declares one) mismatched the plan, or
      the packet witness is absent — every drifted field is NAMED in
      ``drift`` ({"plan": ..., "deed": ...}) and summarized in ``note``.

    Returns one row per plan step, in plan order::

        {"seq": <int>, "technique": <str>,
         "verdict": "PENDING" | "DONE" | "DRIFT",
         "packet_sha256": <the deed's witness or None>,
         "drift": {<field>: {"plan": x, "deed": y}},   # {} when clean
         "note": <the drift speech, or None>}

    When several receipts name one step, the LAST wins (the latest deed).
    Receipts naming seqs outside the plan are ignored — the ruler measures
    the plan's own steps, never someone else's deed.
    """
    steps = list(getattr(plan, "steps", None) or [])
    by_seq: dict = {}
    for row in (dispatch_receipts or []):
        if isinstance(row, dict) and "step_seq" in row:
            try:
                by_seq[int(row["step_seq"])] = row
            except (TypeError, ValueError):
                continue
    out = []
    for step in steps:
        seq = int(step["seq"])
        row = by_seq.get(seq)
        base = {"seq": seq, "technique": step["technique"],
                "packet_sha256": None, "drift": {}, "note": None}
        if row is None:
            base["verdict"] = "PENDING"
            out.append(base)
            continue
        base["packet_sha256"] = row.get("packet_sha256")
        deed_addr = (row.get("address")
                     if isinstance(row.get("address"), dict) else {})
        drift: dict = {}
        for field in ("technique", "rung", "digit", "structure"):
            if field in deed_addr and deed_addr[field] != step[field]:
                drift[field] = {"plan": step[field], "deed": deed_addr[field]}
        # the variant drifts TOO when the plan step declares one (the deed's
        # roster address carries the variant the flight actually flew with)
        if "variant" in step and deed_addr.get("variant") != step["variant"]:
            drift["variant"] = {"plan": step["variant"],
                                "deed": deed_addr.get("variant")}
        deed_target = row.get("target_state")
        if (deed_target is not None
                and deed_target != step["target_state"]):
            drift["target_state"] = {"plan": step["target_state"],
                                     "deed": deed_target}
        if not row.get("packet_sha256"):
            drift["packet_sha256"] = {
                "plan": "the deed's 64-hex packet witness",
                "deed": None}
        if drift:
            base["verdict"] = "DRIFT"
            base["drift"] = drift
            base["note"] = ("the deed drifted from the plan: "
                            + ", ".join(sorted(drift)))
        else:
            base["verdict"] = "DONE"
        out.append(base)
    return out


# ---------------------------------------------------------------------------
# THE BRIDGE — the dispatch engine (the CLI lane's walls run BEFORE this)
# ---------------------------------------------------------------------------
def run_plan_dispatch(por: PlanOfRecord, *, chain, live_map: SessionMap,
                      transport=None, offline=None,
                      now: float | None = None) -> dict:
    """Fly the sealed plan, step by step, in seq order. THE BRIDGE.

    Preconditions (the CLI's walls ran BEFORE this — the engine assumes
    them): the plan is sealed and lawful (:meth:`PlanOfRecord.revalidate`
    crossed the address gate for EVERY step before anything flew), the live
    map passed the T04 ``assert_live_for_dispatch`` wall, and the map-drift
    decision was spoken. Per step:

      1. the nanoid is ISSUED through the ROSTER LANE — the roster is born
         bound to the LIVE map (the roster's own gate re-checks the address;
         nothing is issued into the void);
      2. the instruction is sent THROUGH THE AIR LANE
         (:func:`phibed.nanoid.air.send_instruction`) — the transport
         posture resolves exactly as the squads weave does: no transport →
         the offline declared-rehearsal loopback (``[MEASURED]``-graded
         rows, the mode SPOKEN); a transport → the live ``[DECLARED]`` lane;
      3. the opaque rider ``{"directive", "packet_sha256"}`` rides the row
         POST-DEED (the air lane records it only after the bytes crossed);
      4. the roster state advances to IN_FLIGHT (the dispatch's lawful next
         mark after ISSUED — the ladder is forward only);
      5. a ``plan-dispatch`` receipt seals through ``chain.append``, naming
         the step, the nanoid, the witness, and the LIVE map sha.

    After the flight the roster persists (the accounting lands on the T07
    disk ledger for T11's recall) and the census is SPOKEN — out == granted,
    in == served, owed == the souls in flight; the working set is NEVER
    closed here (close-out is T11's recall; Law 7 balances at the close).

    CENSUS PER FLIGHT: every dispatch mints its own roster ledger (a
    sibling store file per flight — the content-tied store names never
    clobber). The returned ``roster_summary.store`` path is THIS flight's
    authoritative ledger. Recall (T11) keys on returned store paths —
    NEVER a directory scan (the same soul ids re-mint deterministically
    per flight; each sibling ledger counts its OWN flight only).

    Args:
        por: the sealed plan (lawful, pre-flighted).
        chain: the receipt chain (``ReceiptChain``-like: ``.append(report)
            -> receipt``) the per-step receipts seal through — the CLI's
            session chain, so every dispatch receipt seq orders AFTER the
            plan-of-record receipt's seq.
        live_map: the CURRENT live :class:`SessionMap` (the wall's survivor)
            the roster binds to; its sha rides every receipt.
        transport: the air vehicle (``None`` → the declared rehearsal).
        offline: the air posture override (``None`` → auto, as the squads
            weave; ``True`` forces the rehearsal, ``False`` the live lane).
        now: optional wall ts for the air rows (provenance; it never feeds
            the packet bytes — replay-safety).

    Returns::

        {"dispatched": [...per-step deed rows...],
         "dispatch_receipts": [...per-step pointer rows (seq, hash,
                               step_seq, nanoid_id, packet_sha256,
                               address, target_state, map_sha256)...],
         "roster_summary": {"counts", "owed", "balanced", "n_rows",
                            "closeable", "store", "spoken"},
         "air_mode": "rehearsal" | "live",
         "spoken": <the air + census speech>}

    Raises:
        PlanDispatchInterrupted: a send died mid-air — ``cause`` named,
            ``flown``/``deed_rows`` carrying the partial deed (the rows kept
            in memory; nothing written into the void on disk), ``code`` the
            owning lane's refusal code. Row-for-row replay-safe: a
            re-dispatch re-mints the same ids (the fresh roster's deterministic
            mint) and reproduces the very same witnesses.
    """
    from phibed.nanoid.air import (
        R2_AIR_TRANSPORT_DROPPED_REFUSED,
        TransportDropped,
        send_instruction,
    )
    from phibed.nanoid.roster import IN_FLIGHT

    resolved_offline = (transport is None) if offline is None \
        else bool(offline)
    air_mode = "rehearsal" if resolved_offline else "live"
    live_sha = live_map.sha256

    roster = Roster(plan_id=por.plan_id, map=live_map)
    deed_rows: list = []
    pointer_rows: list = []
    try:
        for step in por.steps:
            seq = int(step["seq"])
            variant = resolve_variant(step)
            nid = roster.issue(step_seq=seq,
                               technique=str(step["technique"]),
                               rung=int(step["rung"]),
                               digit=int(step["digit"]),
                               variant=variant,
                               structure=str(step["structure"]))
            air = send_instruction(
                transport,
                nanoid_id=nid,
                address={"technique": str(step["technique"]),
                         "rung": int(step["rung"]),
                         "digit": int(step["digit"]),
                         "structure": str(step["structure"])},
                directive=PLAN_DIRECTIVE,
                protocol=str(step["technique"]),
                variant=variant,
                structure=str(step["structure"]),
                offline=resolved_offline,
                roster=roster,
                now=now,
            )
            roster.mark(nid, IN_FLIGHT)
            granted = roster.row(nid)
            receipt = chain.append({
                "kind": "plan-dispatch",
                "provenance": "instrument",
                "model": {"name": "phibed_plan_dispatch",
                          "version": "1.0.0",
                          "calibration_id": "LC-08-plan-ledger",
                          "physics": "classical",
                          "label": "[DECLARED]"},
                "plan_id": por.plan_id,
                "step_seq": seq,
                "nanoid_id": nid,
                "packet_sha256": air["packet_sha256"],
                "map_sha256": live_sha,
                "map_ref": por.map_ref,
                "drifted": bool(live_sha != por.map_ref),
                "address": dict(granted["address"]),
                "target_state": str(step["target_state"]),
                "air_mode": air_mode,
                "transport": air["transport"],
                "verdict": air["verdict"],
                "law": ("DoD Stage 3 (the plan precedes the deed — the "
                        "sealed step flew as planned) + DoD Stage 4 (the "
                        "live map sha rides the receipt — the bed knows "
                        "where everything is at every moment)"),
            })
            deed_rows.append({
                "seq": seq,
                "nanoid_id": nid,
                "state": granted["state"],
                "address": dict(granted["address"]),
                "target_state": str(step["target_state"]),
                "protocol": str(step["technique"]),
                "directive": PLAN_DIRECTIVE,
                "packet_sha256": air["packet_sha256"],
                "transport": air["transport"],
                "verdict": air["verdict"],
                "receipt": {"seq": receipt["seq"],
                            "hash": receipt["hash"]},
            })
            pointer_rows.append({
                "seq": receipt["seq"],
                "hash": receipt["hash"],
                "step_seq": seq,
                "nanoid_id": nid,
                "packet_sha256": air["packet_sha256"],
                "address": dict(granted["address"]),
                "target_state": str(step["target_state"]),
                "map_sha256": live_sha,
            })
    except Exception as exc:  # noqa: BLE001 — the death is CONVERTED, named
        code = (R2_AIR_TRANSPORT_DROPPED_REFUSED
                if isinstance(exc, TransportDropped)
                else R2_PLAN_DISPATCH_INTERRUPTED_REFUSED)
        raise PlanDispatchInterrupted(
            code=code, cause=exc, flown=len(pointer_rows),
            pointer_rows=pointer_rows, deed_rows=deed_rows,
            air_mode=air_mode) from exc

    store_str = None
    store_note = None
    try:
        store_str = str(roster.save())
    except OSError as exc:
        store_note = (f"the roster store is unwritable: {exc} — the rows "
                      f"live in the return and the sealed receipts; "
                      f"spoken, Law 171")
    counts = roster.counts()
    owed = counts["out"] - counts["in"]
    store_frag = (store_str if store_str is not None
                  else "an unwritable store (the store_note speaks it)")
    summary = {
        "counts": counts,
        "owed": owed,
        "balanced": roster.census_balanced(),
        "n_rows": len(roster.rows()),
        # the dispatch CLOSES NOTHING: the working set's close-out is T11's
        # recall (Law 7 balances at the close, and the swarm is in flight)
        "closeable": False,
        "store": store_str,
        "spoken": (
            f"census OPEN: out={counts['out']} in={counts['in']} — {owed} "
            f"soul(s) in flight; the working set is not closeable until the "
            f"recall brings every issued soul home (Law 7: served + owed == "
            f"granted; the close-out is the recall's, never the dispatch's) "
            f"— CENSUS PER FLIGHT: this flight's roster ledger lives at "
            f"{store_frag}; recall (T11) keys on the returned store path, "
            f"NEVER a directory scan (a sibling ledger per flight — each "
            f"counts its own flight only)"),
    }
    if store_note is not None:
        summary["store_note"] = store_note

    air_grade = ("the declared-rehearsal loopback — every air row grades "
                 "[MEASURED]" if resolved_offline else
                 "the built bytewire transport — every air row grades "
                 "[DECLARED]")
    spoken = (
        f"the sealed plan {por.plan_id} commanded {len(por.steps)} step(s) "
        f"in seq order over the {air_mode} air ({air_grade}); every nanoid "
        f"was issued through the roster lane bound to the live map, every "
        f"witness is the sha256 of the actual transmitted bytes, and the "
        f"rider rode each row post-deed; {summary['spoken']}")
    return {"dispatched": deed_rows,
            "dispatch_receipts": pointer_rows,
            "roster_summary": summary,
            "air_mode": air_mode,
            "spoken": spoken}
