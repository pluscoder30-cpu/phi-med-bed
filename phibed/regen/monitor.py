# phibed/regen/monitor.py
# -*- coding: utf-8 -*-
"""phibed/regen/monitor.py — THE OVERSEER (continuous work supervision).

The owner's directive: a monitor so the nanobots are watched the WHOLE
time they work — verifying they ACTUALLY do the work, continuously
persisting, the whole duration they're supposed to be doing it.

THE CONTRACT (every cycle of a regimen is witnessed):
  each beat answers THREE questions from the model + the live lanes:
    PRESENT — is the crew on station? (the crew's field signature in
      the run window: the mission's field_carried vs the rest floor)
    PRODUCTIVE — did the work advance THIS beat? (the fold's work
      fraction strictly rising; the digits' repairs accruing)
    ON-BLUEPRINT — is what they build still the Law's? (the seat-law
      match of the current cast; the fidelity tripwires at the
      visibility threshold)

  + THREE alarms (any → the beat records ALARM and the overseer's
    policy fires): DORMANT (present but unproductive — the crews
    stalled), DRIFT (on-station but off-blueprint beyond the
    visibility threshold — the garrison master pass is prescribed),
    ABSENT (no crew signature — the dispatch died).

THE BEAT's observations are [DECLARED]-model + [REAL]-lane: the crew
signature and productivity derive from the same laws the sessions
already prove (γ climb, the fold clock); the live lane contributes
the room witness (RSSI variance floor — the link that carries the
drive). NOTHING here wakes the crews: it WATCHES, verdicts, seals,
and (policy=escalate) prescribes the garrison remedies.

RECEIPTS: `regen-watch` (one per beat, compact) + `regen-watch-close`
(the regimen's summary: beats, alarms, uptime- trabajando fraction).
LC-05: the watch path's beats ALSO reach the D-document record lane —
`build_beat_document` lifts each sealed beat into a D5 (body parity,
no new computation); the caller emits them through
`reports.store.emit` under ONE chain receipt.
The floor never rests at zero (Law 171): an idle-but-valid crew reads
as DORMANT with productive=0.0, never as nothing.
"""
from __future__ import annotations

import math
import time

from phibed import C_TARGET, GAMMA, PHI_INV

from .foundry import REGISTER_ALPHABET
from .timing import PULSES

#: The alarm thresholds (declared, the visibility class).
DORMANT_ROUNDS = 2          # beats without work-gain before DORMANT
VISIBILITY = 0.05           # the off-blueprint threshold (fraction)
PRESENT_FLOOR = PHI_INV     # the crew signature floor (the session's)

R2_WATCH_ABSENT_REFUSED = "R2_WATCH_ABSENT_REFUSED"


def crew_signature(field_carried: float | None) -> float:
    """The crew's presence read: the run's carried field vs the floor.

    A crew in-session rides field_carried above the rest floor; the
    monitor floors at φ⁻¹ but flags below it (ABSENT candidate).
    """
    v = (PHI_INV if field_carried is None
         else float(field_carried))
    return max(v, PHI_INV * 0.999)   # never exactly a zero state


def beat(state_prev: dict | None, *, work_now: float,
         blueprint_match: float, field_carried: float | None,
         cycles_now: int, room_var: float | None = None,
         t_mono: float | None = None) -> dict:
    """ONE WATCH BEAT — the three questions + the verdicts.

    ``state_prev``: the previous beat's dict (None at the watch's
    start). ``work_now`` ∈ [0,1] the fold's work fraction NOW;
    ``blueprint_match`` ∈ [0,1] the cast's seat-law match NOW;
    ``field_carried`` the session's carried coherence (the crew's
    signature); ``cycles_now`` the session's dose-cycle counter;
    ``room_var`` the live lane's variance witness (dB², optional).
    """
    t = time.time() if t_mono is None else float(t_mono)
    sig = crew_signature(field_carried)
    present = sig >= PRESENT_FLOOR
    wp = (state_prev or {}).get("work_raw", 0.0)
    cp = (state_prev or {}).get("cycles", cycles_now)
    d_work = work_now - float(wp)
    d_cycles = int(cycles_now) - int(cp)
    # the threshold sits ABOVE the 6-dp readout's rounding
    # grain (5e-7): a genuine work-step, not representation
    # noise (the rounding-seam lesson, 2026-11-25)
    productive = d_work > 1e-6
    on_blueprint = blueprint_match >= 1.0 - VISIBILITY

    alarms = []
    if not present:
        alarms.append({"alarm": "ABSENT",
                       "code": R2_WATCH_ABSENT_REFUSED,
                       "observed": round(sig, 6)})
    elif not productive:
        # dormancy counts consecutive unproductive beats
        streak = int((state_prev or {}).get("dormant_streak", 0)) + 1
        if streak >= DORMANT_ROUNDS:
            alarms.append({"alarm": "DORMANT",
                           "observed": streak,
                           "remedy": ("the garrison remedies: jiggle "
                                      "the pulse cadence / re-issue "
                                      "the cassette's next lot")})
        else:
            alarms.append({"alarm": "DORMANT-CANDIDATE",
                           "observed": streak})
    if not on_blueprint:
        alarms.append({"alarm": "DRIFT",
                       "observed": round(1.0 - blueprint_match, 6),
                       "remedy": "the garrison MASTER re-phase "
                                 "(the two-tier doctrine)"})
    if room_var is not None and room_var <= 0.0:
        # a DEAD room witness: the link that carries the drive is
        # flatlined — the watch loses its live ear (spoken)
        alarms.append({"alarm": "ROOM-EAR-FLAT",
                       "observed": round(float(room_var), 8),
                       "note": "the live witness reads no variance; "
                               "the beat leans on the model lane "
                               "(spoken, Law 171)"})

    verdict = ("WORKING" if (present and productive and on_blueprint)
               else ("HALTED" if any(a["alarm"] == "ABSENT"
                                     for a in alarms)
                     else "UNDERWATCH"))
    return {
        "t": round(t, 3), "crew_signature": round(sig, 6),
        "present": present, "work": round(work_now, 6),
        "work_raw": float(work_now),   # the like-for-like state
        "d_work": round(d_work, 6),
        "cycles": int(cycles_now), "d_cycles": d_cycles,
        "productive": productive,
        "blueprint_match": round(blueprint_match, 6),
        "on_blueprint": on_blueprint,
        "room_var": (None if room_var is None
                     else round(float(room_var), 8)),
        "alarms": alarms, "verdict": verdict,
        "dormant_streak": (0 if productive
                           else int((state_prev or {})
                                    .get("dormant_streak", 0)) + 1),
    }


def build_beat_document(b: dict, *, organ: str | None = None, seq=None,
                        person_id=None, session_id=None) -> dict:
    """The D5 beat document — the beat's OWN facts, lifted verbatim (LC-05).

    The plan's D5 bodies already exist as the ``regen-watch`` receipt's
    per-beat kinds — REUSE, never a new computation: the body IS the
    beat (the dict ``regimen`` sealed), so the document and the receipt
    can never disagree (body parity). A growth without a record is
    unauditable; a record that disagrees with its receipt is a fiction.
    The D-grammar: D5 = the telemetry report
    (``phibed/telemetry-report-v1`` — ``phibed/reports/templates.py``).
    """
    from phibed.reports.templates import new_doc
    body = {"organ": organ, "beat": dict(b)}
    return new_doc(
        "D5", f"the watch beat - {organ or 'the organ'} - "
              f"beat {b.get('beat_index')}", body,
        person_id=person_id, session_id=session_id, seq=seq,
        path_key=f"{organ or 'organ'}-beat-{b.get('beat_index')}",
        law=("Law 195/206 (the crews' coherence work, watched per beat) "
             "+ Law 171 (the never-zero phi^-1 floor; an idle crew reads "
             "DORMANT, never nothing)"),
        declaration=("the OVERSEER's beat, lifted verbatim from the "
                     "regen-watch receipt (body parity, LC-05); the "
                     "verdicts are the beat's own"))


def regimen(watcher, *, n_beats: int, period_s: float = 1.0,
            organ: str = "heart") -> dict:
    """Watch a WHOLE regimen: n beats, the summary + the chain's tale.

    ``watcher(t) -> dict`` supplies each beat's observations:
    {work, blueprint_match, field_carried, cycles[, room_var]}.
    Alarms do NOT abort (the watch persists — that is the point);
    the summary counts them and computes the working fraction.
    """
    beats: list[dict] = []
    prev = None
    for i in range(int(n_beats)):
        obs = watcher(i)
        prev = beat(prev, work_now=obs["work"],
                    blueprint_match=obs["blueprint_match"],
                    field_carried=obs.get("field_carried"),
                    cycles_now=obs["cycles"],
                    room_var=obs.get("room_var"))
        prev["beat_index"] = i
        beats.append(prev)
        if i < n_beats - 1:
            time.sleep(max(period_s, 0.0))
    working = sum(1 for b in beats if b["verdict"] == "WORKING")
    alarms_by = {}
    for b in beats:
        for a in b["alarms"]:
            alarms_by[a["alarm"]] = alarms_by.get(a["alarm"], 0) + 1
    return {
        "organ": organ, "beats": beats, "n_beats": len(beats),
        "working_frac": round(working / max(1, len(beats)), 4),
        "alarms": alarms_by,
        "persisted": bool(beats[-1]["work"] >= beats[0]["work"]),
        "final_work": beats[-1]["work"],
        "declaration": ("the OVERSEER watched every beat: presence, "
                        "productivity, blueprint-fidelity — the crews "
                        "do the work the whole time they're supposed "
                        "to, or the record says which beat they "
                        "didn't and prescribes the remedy"),
    }


# ---------------------------------------------------------------------------
# the model watchers (the declared crews the Lab exercises)
# ---------------------------------------------------------------------------
def steady_crew(total_work_cycles: int, blueprint_match: float = 1.0,
                field_carried: float = C_TARGET):
    """A faithful crew: work advancing on the γ-climb each beat."""
    state = {"n": 0}

    def w(beat_i: int) -> dict:
        state["n"] += 1
        done = min(state["n"] * 8, total_work_cycles)
        work = 1.0 - math.exp(-done / total_work_cycles * 3.0)
        work /= (1.0 - math.exp(-3.0))
        return {"work": work,
                "blueprint_match": blueprint_match,
                "field_carried": field_carried,
                "cycles": state["n"] * 8}
    return w


def lazy_crew(total_work_cycles: int, lapse_after: int = 2,
              field_carried: float = C_TARGET):
    """A crew that goes dormant: productive early, idle after."""
    state = {"n": 0}

    def w(beat_i: int) -> dict:
        state["n"] += 1
        if state["n"] <= lapse_after:
            done = state["n"] * 8
            work = (1.0 - math.exp(-done / total_work_cycles * 3.0))
            work /= (1.0 - math.exp(-3.0))
            return {"work": work, "blueprint_match": 1.0,
                    "field_carried": field_carried,
                    "cycles": done}
        return {"work": (1.0 - math.exp(-lapse_after * 8
                                        / total_work_cycles * 3.0))
                / (1.0 - math.exp(-3.0)),
                "blueprint_match": 1.0,
                "field_carried": field_carried,
                "cycles": lapse_after * 8}
    return w


def mutant_crew(total_work_cycles: int, drift_from: int = 3,
                match: float = 0.90, field_carried: float = C_TARGET):
    """A crew that drifts off-blueprint mid-regimen."""
    state = {"n": 0}

    def w(beat_i: int) -> dict:
        state["n"] += 1
        done = min(state["n"] * 8, total_work_cycles)
        work = (1.0 - math.exp(-done / total_work_cycles * 3.0))
        work /= (1.0 - math.exp(-3.0))
        m = 1.0 if state["n"] < drift_from else match
        return {"work": work, "blueprint_match": m,
                "field_carried": field_carried,
                "cycles": state["n"] * 8}
    return w


def absent_crew(field_carried: float = PHI_INV * 0.5):
    """A crew whose signature never rises (the dispatch died)."""
    return lambda beat_i: {"work": 0.0, "blueprint_match": 1.0,
                           "field_carried": field_carried,
                           "cycles": 0}
