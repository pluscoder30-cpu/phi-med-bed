# phibed/safety.py
# -*- coding: utf-8 -*-
"""phibed/safety.py — THE SAFETY GOVERNOR (T12; LC-10; DoD S7).

LC-10 / DoD S7 — THE GOVERNOR (the plan's own words): *"then we can tag in
all the safety places it's needed"* (owner 2026-12-01, the T12 ruling:
the governor runs LAST precisely because the bed is now fully built and
understood whole — this module is the SAFETY LANE tagging into that
machine).

THE FIRST LAW OF THE BED
------------------------
**Leave the subject as found.** A drive cycle that cannot hold its floor
stops ITSELF, restores the subject bit-for-bit, and seals WHY. The
governor holds the AS-FOUND snapshot from its BIRTH — captured at
construction, before any drive work — because leave-as-found means from
the START, not from the failure.

THE NEVER-ZERO FLOOR DISCIPLINE
-------------------------------
The floor is ``C_CRITICAL = C_crit = 0.563263`` (Law 183, from
``phibed``/engine.constants — **NEVER** ``phi_constants.C_CRIT = 0.618``,
the wrong number). The floor is never zero and the channel is never
zero: a non-positive floor is not a floor (the beat is refused as data,
never silently clamped), and a channel at or below the floor cannot hold
(the hold fails, the alarm fires, the drive stops itself).

THE ALARM CHANNEL (the overseer probe, spoken)
---------------------------------------------
The overseer lane's alarm face is ``phibed/regen/monitor.py::beat``
(DORMANT / DRIFT / ABSENT) — a per-crew REGEN watch whose beat needs
work/blueprint/field observations the governor does not carry. The
governor does NOT re-run the overseer's beat; **the governor's own beat
check IS the alarm channel** for the drive hold: a failed hold records an
overseer-grammar alarm (``{"alarm": "HOLD-FAIL", "code": ...,
"observed": ...}``) on the beat and in the governor's alarm ledger. The
two lanes share the alarm-record grammar, never the computation.

THE STOP-SELF SEQUENCE
----------------------
``stop_self(reason)`` runs, in order:

1. PAUSE the drive — the session's real ``stop`` face (de-cohere to
   rung-0; never an OFF state, Law 171);
2. RECALL — ``phibed.recall.recall`` (T11's close-out engine, its REAL
   face: store door, lawful ladder walk, census close, receipts sealed
   through the session chain). The witnessed walk is mirrored into the
   governor's live ledger through ``Roster.mark``'s own lawful door (the
   roster's transition law polices every mark); the closed ledger is
   re-filed to the store (the caller's hand — recall's own note). Census
   imbalance at abort STILL BLOCKS the stop-seal's completion claim: it
   is SPOKEN inside the WHY receipt (``complete: False`` + the refusal
   verbatim) — the stop itself still runs, never crashes the restore;
3. RESTORE — ``SubjectSnapshot.restore`` (bit-for-bit, verified by
   digest equality against the AS-FOUND digest);
4. SEAL the ``safety-stop`` receipt ``{why, counts, restored_digest}``
   through the session chain (the house grammar).

A second ``stop_self`` after a completed stop is REFUSED AS DATA
(``R2_SAFETY_ALREADY_STOPPED_REFUSED``) — the snapshot is already
restored; nothing re-runs, nothing re-seals.

THE SNAPSHOT (the AS-FOUND state, full fidelity)
------------------------------------------------
``SubjectSnapshot.capture`` extends the existing field-state carry
(``phibed/field_state.py``: ``{C, n_cycles, omega_C, seq, session_id,
person_id}``) to the FULL DBW — the built person's 55 rungs
(``seed.generate``: ``dbw`` + ``atomic_digits``, 1-9, no zero, Law 171)
— plus the untouched-structure digits: the atlas address book's
structures mapped to their primary rungs (``phibed/atlas/
address_book.py``; an unavailable book is SPOKEN, never invented).
``digest()`` is the bit-for-bit pin the restore verifies against.

THE SESSION HOOK (the REAL seam)
--------------------------------
The session's drive loop iterates in ``Session.advance`` (the per-cycle
Law-206 progression — the built machine's drive cycle), and the T16
DRIVE gateway profile's consumer IS ``phibed.session``. The hook is
wired THERE: ``Session.attach_governor(g)`` tags the governor in, and
every drive cycle fires ``governor.on_beat(channel_C=self.C,
floor=C_CRIT)``; a beat that cannot hold triggers ``governor
.stop_self(...)`` and the drive is UNWOUND TO THE AS-FOUND BIRTH STATE
(all cycles + the grant rewind with the restore; the meter speaks it).
With no governor attached the hook is silent — additive by
construction. MODEL NOTE: under the pinned saturating law with
``C_start > C_CRIT`` the coherence only rises, so the C_CRIT beat never
fires the stop inside ``advance()`` — the LIVE trigger is a STRICTER
policy floor carried by the governor (the proving test uses 0.90); do
not expect the C_CRIT beat to fire here.

THE TAGGED SURFACES (the T12 ruling: tag the safety lane where the
machine's dangerous surfaces live — declared per the built machine's
understanding):

* **the session drive cycle** (``Session.advance``) — REAL SEAM, WIRED
  (the drive loop's per-cycle beat + self-stop; the DRIVE profile's
  consumer);
* **the session-full orchestrator** (T22, ``phibed/orchestrate.py``) —
  the governor is CONSTRUCTED at the session's birth (the as-found
  snapshot before any drive work) and tagged in through
  ``Session.attach_governor`` — the session hook above carries the
  whole seven-stage session; the close runs ``stop_self`` (leave the
  subject as found), and a mid-drive hold failure aborts through the
  SAME seam (one governor per session, never a second map of the
  safety state);
* **the cassette lanes** (T18) — a cassette lane that DRIVES work must
  construct a Governor (over its session and its flight roster) BEFORE
  the work starts, so the as-found snapshot exists from birth; the
  build's cassette faces in this tree drive through the session cycle,
  so the session hook carries them;
* **the DRIVE gateway profile** (T16, ``phibed/gateway/profiles.py``) —
  its consumer is ``phibed.session``; the session hook is its tag;
* **the cure lane's one-scan faces** (T19, ``PhibedCLI._cure_one_scan``
  and the diagnose verdict assembly) — READ-ONLY verdict faces that
  never drive the subject: NO governor check inside (the T19 binding);
  they are exempt from the tag.

THE HONESTY (the verdict-code discipline)
-----------------------------------------
Honesty is verdict codes only: every judgment this module speaks is a
code + a reason, sealed or returned as data — never a silent clamp,
never an invented value, never a crash in the stop path. Absent is
spoken (Law 171).
"""
from __future__ import annotations

import copy
import hashlib
import time
from pathlib import Path

from phibed import C_CRIT
from phibed.nanoid.roster import (
    NanoidRefused,
    R2_NANOID_CENSUS_UNBALANCED_REFUSED,
)
from phibed.recall import recall

#: THE HOLD FLOOR (Law 183): C_crit = 0.563263 from engine.constants —
#: NEVER ``phi_constants.C_CRIT`` (= PHI_INV = 0.618, the wrong number).
C_CRITICAL = C_CRIT

#: The double-stop refusal (refusal-as-data grammar: code + reason, no
#: raise, no second seal).
R2_SAFETY_ALREADY_STOPPED_REFUSED = "R2_SAFETY_ALREADY_STOPPED_REFUSED"

#: The hold-fail alarm code (the governor's own alarm channel).
R2_SAFETY_HOLD_FAIL = "R2_SAFETY_HOLD_FAIL"

#: The restore-mismatch code: the digest equality failed — spoken, never
#: silent, never healed.
R2_SAFETY_RESTORE_MISMATCH = "R2_SAFETY_RESTORE_MISMATCH"

#: A non-positive floor is not a floor (the never-zero discipline).
R2_SAFETY_ZERO_FLOOR_REFUSED = "R2_SAFETY_ZERO_FLOOR_REFUSED"

#: The safety-stop receipt's model block (the chain-seal grammar: name /
#: version / calibration / classical stamp; the label wears the first
#: law).
_SAFETY_MODEL = {
    "name": "phibed_safety_governor",
    "version": "1.0.0",
    "calibration_id": "LC-10-safety-governor",
    "physics": "classical",
    "label": "[safety governor: leave the subject as found]",
}

_STOP_LAW = (
    "Law 171 (the never-zero phi-ground floor; absent is spoken) / "
    "Law 183 (C_crit = 0.563263 — the hold floor, never "
    "phi_constants.C_CRIT) / Law 195 (life = coherence maintenance) / "
    "Law 206 (the constructive progression, gamma = 0.0118, "
    "C_target = 0.95) / Law 7 (served + owed == granted — the census "
    "speaks at the abort) / the first law of the bed: leave the subject "
    "as found")


# -- the canonical surfaces (the snapshot's grammar) --------------------------
def _person_surface(person: dict | None) -> dict | None:
    """The person's digit surface: the FULL DBW (every rung) + the atomic
    digits + the identity. Deep-copied: the capture never aliases the
    live subject."""
    if person is None:
        return None
    return {
        "person_id": person.get("person_id"),
        "n_rungs": person.get("n_rungs"),
        "n_octaves": person.get("n_octaves"),
        "kappa": person.get("kappa"),
        "dbw": copy.deepcopy(person["dbw"]),
        "atomic_digits": [int(d) for d in person["atomic_digits"]],
    }


def _session_surface(session) -> dict | None:
    """The session's field-carry surface — the EXISTING carry's keys
    (``phibed/field_state.py``: C / n_cycles / omega_C / seq /
    session_id / person_id) plus the D7 meter's snapshot (Law 7). The
    drive's state/rung are NOT in the surface: the drive's de-coherence
    IS the safety action (declared)."""
    if session is None:
        return None
    return {
        "session_id": session.session_id,
        "person_id": getattr(session, "person_id", None),
        "C": float(session.C),
        "omega_C": float(session.omega_C),
        "n_cycles": int(session.n_cycles),
        "seq": int(session.seq),
        "meter": dict(session.meter.snapshot()),
    }


def _structure_surface(person: dict | None, address_book=None) -> dict:
    """The untouched-structure digit surface: the atlas address book's
    structures mapped to their primary rungs, each carrying the person's
    DBW digit AT that rung as found. An unavailable book (a failed load,
    a not-ok book, a rung outside the person's DBW) is SPOKEN in the
    surface's ``spoken`` — never invented, never a silent drop."""
    spoken: list = []
    rows: dict = {}
    book = address_book
    if book is None:
        try:
            from phibed.atlas import address_book as ab_mod
            book = ab_mod.load_address_book()
        except (ImportError, OSError, KeyError, ValueError,
                AttributeError) as exc:
            spoken.append(f"the atlas address book could not be loaded "
                          f"({exc}) — the structure surface is "
                          f"ABSENT-spoken (Law 171)")
            book = None
    if book is not None and not getattr(book, "ok", True):
        problems = "; ".join(list(getattr(book, "problems", []))[:3])
        spoken.append(f"the atlas address book is NOT ok ({problems}) — "
                      f"the structure surface is ABSENT-spoken (Law 171)")
        book = None
    if book is not None and person is not None:
        dbw = person["dbw"]
        for a in book.list_addresses()["addresses"]:
            rung = a.get("primary_rung")
            if not isinstance(rung, int) or not (0 <= rung < len(dbw)):
                spoken.append(f"the structure {a['name']!r} carries "
                              f"primary_rung {rung!r} outside the "
                              f"person's DBW — ABSENT-spoken")
                continue
            rows[str(a["name"])] = {
                "primary_rung": int(rung),
                "digit": int(dbw[rung]["digit"]),
            }
    elif person is None:
        spoken.append("no person rides the snapshot — the structure "
                      "surface is ABSENT-spoken (Law 171)")
    return {"structures": rows, "spoken": spoken}


def _digest_of_surface(surface: dict) -> str:
    """sha256 over the canonical JSON of the surface (the campaign's
    canonical-JSON grammar, ``sniffer.spectrum.canonical_json``)."""
    from sniffer.spectrum import canonical_json
    blob = canonical_json(surface)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


class SubjectSnapshot:
    """The AS-FOUND subject: the field-carry surface + the FULL DBW (55
    rungs) + the untouched-structure digits — full fidelity, digestable;
    ``digest()`` is the pin the restore verifies against, bit-for-bit.

    The snapshot deep-copies everything it captures: it never aliases the
    live subject, and the restore writes its copies back through the
    subject's own surfaces. A missing piece (no person, no session, no
    atlas) is SPOKEN in ``spoken`` — never a silent zero (Law 171).
    """

    def __init__(self, person_surface: dict | None,
                 session_surface: dict | None,
                 structure_surface: dict):
        self.person_surface = person_surface
        self.session_surface = session_surface
        self.structure_surface = structure_surface["structures"]
        self.spoken = list(structure_surface["spoken"])
        if person_surface is None:
            self.spoken.append("no person captured — the DBW surface is "
                               "ABSENT-spoken (Law 171)")
        if session_surface is None:
            self.spoken.append("no session captured — the field-carry "
                               "surface is ABSENT-spoken (Law 171)")
        self.as_found_digest = self._digest()

    # -- capture -------------------------------------------------------------
    @classmethod
    def capture(cls, person: dict | None = None, *, session=None,
                address_book=None) -> "SubjectSnapshot":
        """Capture the AS-FOUND state: capture happens at the governor's
        BIRTH — before any drive work (leave-as-found means from the
        START)."""
        return cls(_person_surface(person), _session_surface(session),
                   _structure_surface(person, address_book))

    # -- the digest ------------------------------------------------------------
    def _surface_dict(self, person: dict | None, session) -> dict:
        structures = (self._live_structures(person)
                      if person is not None else dict(self.structure_surface))
        return {
            "person": (_person_surface(person) if person is not None
                       else self.person_surface),
            "session": (_session_surface(session) if session is not None
                        else self.session_surface),
            "structures": structures,
        }

    def _digest(self, person: dict | None = None, session=None) -> str:
        return _digest_of_surface(self._surface_dict(person, session))

    def digest(self) -> str:
        """The AS-FOUND digest — the bit-for-bit pin."""
        return self.as_found_digest

    def digest_of(self, person: dict | None = None, session=None) -> str:
        """The LIVE state's digest over the SAME surface grammar (the
        captured structure mapping is reused — no atlas re-read)."""
        return self._digest(person, session)

    def _live_structures(self, person: dict | None) -> dict:
        """The captured structures' digits read off the LIVE person (the
        mapping was captured at birth; the digits are read now)."""
        if person is None:
            return {}
        dbw = person["dbw"]
        out: dict = {}
        for name, s in self.structure_surface.items():
            rung = s["primary_rung"]
            if 0 <= rung < len(dbw):
                out[name] = {"primary_rung": rung,
                             "digit": int(dbw[rung]["digit"])}
        return out

    # -- the restore -------------------------------------------------------------
    def restore(self, person: dict | None = None, session=None) -> dict:
        """Write the AS-FOUND state back — bit-for-bit — and verify the
        restore by digest equality.

        The person's DBW digit surface (every rung + the atomic digits)
        is written back verbatim; the session's field-carry surface (C /
        omega_C / n_cycles / seq / the D7 meter) is restored to the birth
        values and the carry is re-filed with the as-found state through
        ``phibed.field_state.save_field_state`` (the carry's OWN writer —
        reused, never re-derived). The drive's de-coherence is NOT
        rolled back: the stop is the safety action itself (declared).
        """
        spoken: list = []
        restored_person = False
        restored_session = False
        if person is not None and self.person_surface is not None:
            person["dbw"] = copy.deepcopy(self.person_surface["dbw"])
            person["atomic_digits"] = list(
                self.person_surface["atomic_digits"])
            restored_person = True
        elif person is not None and self.person_surface is None:
            spoken.append("the snapshot carries no person surface — the "
                          "DBW restore is ABSENT-spoken (Law 171)")
        if session is not None and self.session_surface is not None:
            captured = self.session_surface
            if session.session_id != captured["session_id"]:
                spoken.append(
                    f"the handed session {session.session_id} is not the "
                    f"captured session {captured['session_id']} — the "
                    "field restore proceeds with the mismatch SPOKEN "
                    "(Law 171)")
            # THE WHOLE SESSION-SIDE RESTORE IS ONE GUARDED BLOCK: every
            # write in it (the field values, the D7 meter's rebuild, its
            # cross-check, the carry's re-file) is inside ONE try, and ANY
            # failure is SPOKEN with what failed + what state remains —
            # then execution FALLS THROUGH to the digest check, so the
            # stop still seals its WHY receipt. A half-restored subject
            # that dies inside this frame with no receipt is the one
            # state the first law forbids; it cannot happen here.
            try:
                session.C = captured["C"]
                session.omega_C = captured["omega_C"]
                session.n_cycles = captured["n_cycles"]
                session.seq = captured["seq"]
                from phibed.drive.meter import DoseMeter
                session.meter = DoseMeter.from_snapshot(
                    dict(captured["meter"]))
                session.meter_cross_check = session.meter.cross_check_float(
                    session.omega_C, session.coherence_dose_expected())
                restored_session = True
                # the carry re-filed with the AS-FOUND state (the carry's
                # own writer; the env-isolated path in the proving tests)
                from phibed.field_state import save_field_state
                save_field_state(session)
                spoken.append("the field carry was re-filed with the "
                              "as-found state (phibed/field_state.py's "
                              "own writer)")
            except Exception as exc:  # noqa: BLE001 — ANY failure is
                # spoken + fallen through (the stop's WHY receipt must
                # still seal; a bare exception escaping the restore would
                # leave the subject half-restored and the stop unsealed —
                # the worst state the first law forbids).
                spoken.append(
                    f"the session-side restore FAILED at "
                    f"{type(exc).__name__}: {exc} — the person's DBW "
                    "write-back completed; the session's field values "
                    "stand as last written (the C / omega_C / n_cycles / "
                    "seq assignments precede the meter rebuild); the "
                    "digest check that follows reports the truth — "
                    "never a crash, never a silent half-restore (Law "
                    "171)")
        elif session is not None and self.session_surface is None:
            spoken.append("the snapshot carries no session surface — the "
                          "field restore is ABSENT-spoken (Law 171)")
        live_digest = self._digest(person, session)
        digest_match = bool(live_digest == self.as_found_digest)
        if not digest_match:
            spoken.append(
                f"{R2_SAFETY_RESTORE_MISMATCH}: the live digest "
                f"{live_digest} does not equal the as-found digest "
                f"{self.as_found_digest} — the mismatch is SPOKEN, never "
                "healed")
        return {"restored": bool(restored_person or restored_session),
                "digest_match": digest_match,
                "restored_digest": live_digest,
                "as_found_digest": self.as_found_digest,
                "restored_person": restored_person,
                "restored_session": restored_session,
                "spoken": spoken}


class Governor:
    """The safety governor over (session, roster): the hold check at
    every beat + the safe stop that leaves the subject as found.

    Args:
        session: the phibed Session (or duck) the drive runs on. The
            snapshot captures the session's field-carry surface at birth.
        roster: optional live flight (:class:`~phibed.nanoid.roster.
            Roster`) the drive's nanoids work from. At a stop, the
            roster is saved to its store, recalled home through T11's
            real close-out engine, and re-filed.
        person: optional subject dict (``seed.generate``'s output — the
            FULL DBW). Given -> the FULL-DBW snapshot is captured at
            birth and restored at the stop.
        floor: optional STRICTER policy floor (>= the passed floor at
            every beat; the never-zero discipline holds either way).
        store_path: optional explicit store path for the roster's
            stop-time filing (default: the roster store's own
            env-overridable dir).

    The AS-FOUND snapshot is captured at CONSTRUCTION — before any drive
    work (leave-as-found means from the START).
    """

    def __init__(self, session, roster=None, person: dict | None = None,
                 floor: float | None = None, store_path=None):
        self.session = session
        self.roster = roster
        self.person = person
        self.policy_floor = (float(floor) if floor is not None else None)
        self.store_path = (Path(store_path) if store_path is not None
                           else None)
        self.snapshot = SubjectSnapshot.capture(person, session=session)
        self.beats: list = []
        self.alarms: list = []
        self.stopped = False
        self.stop_log: dict | None = None

    # -- the beat (the hold check — the alarm channel) ------------------------
    def on_beat(self, channel_C: float, floor: float) -> dict:
        """ONE BEAT: the hold check — the channel must hold the floor.

        The NEVER-ZERO discipline: the floor is never zero (a non-
        positive floor is REFUSED AS DATA, never silently clamped), and
        the channel is never a zero state. The effective floor is the
        STRICTER of the passed floor and the governor's policy floor.
        A failed hold records the alarm (overseer grammar) and speaks
        ``why`` — the caller (the session hook, or the lane) decides the
        stop; the beat itself never mutates the drive.
        """
        ch = float(channel_C)
        fl = float(floor)
        if fl <= 0.0 or (self.policy_floor is not None
                         and self.policy_floor <= 0.0):
            beat = {"beat_index": len(self.beats),
                    "channel_C": ch, "floor": fl,
                    "held": None, "refused": True,
                    "code": R2_SAFETY_ZERO_FLOOR_REFUSED,
                    "alarms": [], "why": None,
                    "spoken": [
                        f"{R2_SAFETY_ZERO_FLOOR_REFUSED}: a floor of "
                        f"{fl!r} is not a floor — the never-zero "
                        "discipline refuses the beat as data (never a "
                        "silent clamp)"],
                    "ts": time.time()}
            self.beats.append(beat)
            return beat
        effective = fl
        if self.policy_floor is not None:
            effective = max(effective, self.policy_floor)
        held = ch >= effective
        alarms: list = []
        why = None
        if not held:
            alarm = {"alarm": "HOLD-FAIL", "code": R2_SAFETY_HOLD_FAIL,
                     "observed": round(ch, 6),
                     "floor": round(effective, 6)}
            alarms.append(alarm)
            self.alarms.append(alarm)
            why = (
                f"the channel {ch:.6f} cannot hold the floor "
                f"{effective:.6f} (the never-zero floor discipline: "
                f"C_critical = 0.563263, Law 183 — never "
                f"phi_constants.C_CRIT)")
        beat = {"beat_index": len(self.beats), "channel_C": ch,
                "floor": effective, "held": held, "refused": False,
                "code": None, "alarms": alarms, "why": why,
                "spoken": [], "ts": time.time()}
        self.beats.append(beat)
        return beat

    # -- the safe stop ---------------------------------------------------------
    def stop_self(self, reason: str) -> dict:
        """THE SAFE STOP: pause drive -> recall -> restore -> seal WHY.

        Idempotent forward: a second stop after a completed one is
        REFUSED AS DATA (``R2_SAFETY_ALREADY_STOPPED_REFUSED``) — the
        snapshot is already restored; nothing re-runs, nothing re-seals.
        Census imbalance at the abort SPOKE inside the WHY receipt (the
        completion claim is withheld, ``complete: False``) — the stop
        itself still runs, never crashes the restore, never stays
        silent.
        """
        if self.stopped:
            return self._already_stopped(reason)
        self.stopped = True
        why = str(reason)
        spoken: list = list(self.snapshot.spoken)
        sequence: list = []

        # -- 1. pause the drive (the session's real stop face) ----------------
        stop_face = getattr(self.session, "stop", None)
        if callable(stop_face):
            stop_face()
            sequence.append("paused (session.stop: de-cohere to rung-0, "
                            "never an OFF state, Law 171)")
        else:
            sequence.append("pause ABSENT-spoken (no stop face, Law 171)")

        # -- 2. recall (T11's real close-out engine) ---------------------------
        account = None
        counts = None
        census_balanced = None
        census_refusal = None
        if self.roster is not None:
            try:
                store = (self.roster.save(self.store_path)
                         if self.store_path is not None
                         else self.roster.save())
            except OSError as exc:
                store = None
                spoken.append(f"the roster's stop-time filing failed "
                              f"({exc}) — the recall is ABSENT-spoken "
                              "(Law 171)")
            if store is not None:
                sequence.append(f"recalled (phibed.recall.recall, T11's "
                                f"real engine) at {store}")
                account = recall(store, session=self.session)
                # THE WITNESSED WALK, MIRRORED: the loaded ledger was
                # walked home lawfully; the live ledger adopts the SAME
                # witnessed rungs through Roster.mark's own door (the
                # roster's transition law polices every mark).
                for m in account.get("marks", []):
                    try:
                        self.roster.mark(m["nanoid_id"], m["to"])
                    except NanoidRefused as exc:
                        spoken.append(f"the witnessed mark "
                                      f"{m['nanoid_id']} -> {m['to']} "
                                      f"could not be adopted by the live "
                                      f"ledger ({exc}) — the ledger "
                                      "keeps its truth (Law 171)")
                # re-file the closed ledger (the caller's hand —
                # recall's own spoken note: a re-recall must see the
                # census latch)
                try:
                    self.roster.save(store)
                except OSError as exc:
                    spoken.append(f"the closed ledger's re-file failed "
                                  f"({exc}) — spoken, Law 171")
                counts = dict(self.roster.counts())
                census_balanced = account.get("balanced")
                census_refusal = account.get("refusal")
                if census_balanced is False:
                    spoken.append(
                        "CENSUS IMBALANCE at the abort — SPOKEN inside "
                        "the WHY receipt, never silent: the census "
                        "close was REFUSED ("
                        f"{census_refusal['code'] if census_refusal else 'no refusal face'}"
                        "); the completion claim is WITHHELD")
        else:
            spoken.append("no roster rides the governor — the recall is "
                          "ABSENT-spoken (Law 171)")
        sequence.append("recalled")

        # -- 3. restore (bit-for-bit, verified by digest equality) -------------
        restore = self.snapshot.restore(person=self.person,
                                        session=self.session)
        spoken.extend(restore["spoken"])
        snapshot_restored = bool(restore["digest_match"])
        sequence.append("restored" if snapshot_restored
                        else "restore MISMATCH (spoken)")

        # -- 4. seal the WHY receipt (the house grammar) ------------------------
        complete = bool(snapshot_restored and census_balanced is not False)
        census_block = None
        if self.roster is not None:
            census_block = {
                "balanced": census_balanced,
                "refusal": dict(census_refusal) if census_refusal else None,
                "counts_after": dict(account.get("counts_after") or {})
                if account else {},
            }
        report = {
            "kind": "safety-stop",
            "provenance": "instrument",
            "model": dict(_SAFETY_MODEL),
            "why": why,
            "counts": counts,
            "restored_digest": restore["restored_digest"],
            "as_found_digest": self.snapshot.digest(),
            "snapshot_restored": snapshot_restored,
            "census": census_block,
            "complete": complete,
            "sequence": sequence,
            "spoken": spoken,
            "law": _STOP_LAW,
        }
        receipt = None
        seal_door = getattr(self.session, "_seal", None)
        if callable(seal_door):
            receipt = seal_door(report)
        else:
            spoken.append("the session carries no _seal door — the "
                          "safety-stop receipt stands unsealed (spoken, "
                          "Law 171)")
        sequence.append("sealed WHY (safety-stop)" if receipt is not None
                        else "seal ABSENT-spoken")
        self.stop_log = {
            "ok": True, "stopped": True, "why": why,
            "snapshot_restored": snapshot_restored,
            "restored_digest": restore["restored_digest"],
            "counts": counts, "census_balanced": census_balanced,
            "complete": complete, "receipt": receipt,
            "sequence": sequence, "spoken": spoken,
        }
        return self.stop_log

    # -- the refusals ------------------------------------------------------------
    def _already_stopped(self, why: str) -> dict:
        """The double stop: refused AS DATA (the snapshot is already
        restored); a sealed refusal receipt rides the session's own
        refusal wall when the session carries the face."""
        reason = (
            f"a safety stop already ran (the snapshot is restored; the "
            f"receipt stands in the chain) — the second stop is REFUSED: "
            f"{why!r} cannot re-stop a stopped governor")
        refusal = {"ok": False, "refused": True,
                   "code": R2_SAFETY_ALREADY_STOPPED_REFUSED,
                   "reason": reason, "receipt": None}
        ref_face = getattr(self.session, "_refusal", None)
        if callable(ref_face):
            refusal["receipt"] = ref_face(
                R2_SAFETY_ALREADY_STOPPED_REFUSED, reason)
        return refusal

