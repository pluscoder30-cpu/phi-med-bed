# phibed/regen/tests/test_monitor.py
# -*- coding: utf-8 -*-
"""THE OVERSEER LOCKS — the crews are watched the whole time.

 (a) the faithful crew: every beat WORKING, work persisting, zero
     blocking alarms, working_frac = 1.0;
 (b) the lazy crew: the DORMANT alarms accrue after the lapse (the
     watch NAMES the stall and counts it);
 (c) the mutant crew: the DRIFT alarm fires exactly when the cast
     leaves the blueprint (the master re-phase prescribed);
 (d) the absent crew: ABSENT → the verdict HALTS (the dispatch death
     is witnessed, never averaged away);
 (e) the room-ear witness: a flatlined live lane is SPOKEN (the beat
     declares it leaned on the model lane).
"""
from __future__ import annotations

from phibed.regen import monitor as M


def test_faithful_crew_working_throughout():
    w = M.steady_crew(total_work_cycles=64)
    run = M.regimen(w, n_beats=8, period_s=0.0, organ="heart")
    assert run["working_frac"] == 1.0
    assert run["persisted"] is True
    assert run["alarms"].get("ABSENT") is None
    assert all(b["verdict"] == "WORKING" for b in run["beats"])


def test_lazy_crew_named_dormant():
    w = M.lazy_crew(total_work_cycles=64, lapse_after=2)
    run = M.regimen(w, n_beats=8, period_s=0.0)
    assert run["working_frac"] < 1.0
    assert run["alarms"].get("DORMANT", 0) >= 1
    assert run["beats"][0]["verdict"] == "WORKING"
    assert run["beats"][-1]["verdict"] == "UNDERWATCH"
    assert run["beats"][-1]["dormant_streak"] >= 5


def test_mutant_crew_drift_alarm():
    w = M.mutant_crew(total_work_cycles=64, drift_from=3,
                      match=0.90)
    run = M.regimen(w, n_beats=8, period_s=0.0)
    drifts = [b for b in run["beats"]
              if any(a["alarm"] == "DRIFT" for a in b["alarms"])]
    # the crew increments n BEFORE the check: beat 2 carries n=3 ->
    # drift_from=3 means beats 2..7 drift (six beats, two clean)
    assert len(drifts) == 6, len(drifts)
    assert run["beats"][0]["on_blueprint"] is True
    assert run["beats"][1]["on_blueprint"] is True
    assert run["beats"][2]["on_blueprint"] is False


def test_absent_crew_halts():
    w = M.absent_crew()
    run = M.regimen(w, n_beats=4, period_s=0.0)
    assert all(b["verdict"] == "HALTED" for b in run["beats"])
    assert all(b["alarms"] and b["alarms"][0]["alarm"] == "ABSENT"
               for b in run["beats"])
    assert run["alarms"].get("ABSENT") == 4


def test_room_ear_flat_spoken():
    b = M.beat(None, work_now=0.1, blueprint_match=1.0,
               field_carried=0.95, cycles_now=8, room_var=0.0)
    assert any(a["alarm"] == "ROOM-EAR-FLAT" for a in b["alarms"])
    assert b["verdict"] == "WORKING"   # the witness note, not a halt


def test_work_persists_never_negative():
    w = M.steady_crew(total_work_cycles=40)
    run = M.regimen(w, n_beats=6, period_s=0.0)
    xs = [b["work"] for b in run["beats"]]
    assert all(b >= a for a, b in zip(xs, xs[1:]))
    assert run["final_work"] > 0.0    # the floor: never zero
