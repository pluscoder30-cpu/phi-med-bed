# -*- coding: utf-8 -*-
"""tests/test_body_move_run.py — THE RUN FACE: one command, five pairs, ten captures.

The owner's brief (verbatim): *"you're going to run it all in one thing you
can do like 30 second weights in between I'll go leave I'll come back in
I'll leave I'll come back in we'll do it ten times well not ten
technically only five each but ten total"* — the runner runs every beat,
the owner just MOVES (no keyboard): the instruction spoken/printed, the
wait, the capture BEFORE, the between-line (the treatment runs for the
treatment pairs), the wait, "Stop and stand still.", the capture AFTER —
five times — then ``measure()`` and the table.

Every claim carries its falsified-if:

  (a) the SEQUENCING: ``run_test`` walks the five pairs in registry order
      with instruction -> wait -> capture before -> between -> wait ->
      stop -> capture after, and ``measure()`` exactly ONCE after the last
      capture; FALSIFIED IF a phase is out of order, a wait is missing, or
      the measurement runs early/never;
  (b) the INSTRUCTIONS: each pair speaks its condition line ("PAIR n of 5
      — {condition}. Stand still in the room.") and its between-line
      (silent / moving / treatment), with "Stop and stand still." before
      every after-capture; FALSIFIED IF any pair's condition never reaches
      the owner or a between-line is wrong for its condition;
  (c) the FINAL TABLE: the run prints ``measure()``'s table (the pair, the
      condition, the structures moved, the verdict) + the record, and only
      AFTER the fifth pair; FALSIFIED IF the table never prints;
  (d) THE HONESTY: a zero-motion run stays zero — flat captures through
      the run's real capture/measure path score the silent control
      UNVERIFIED with zero structures moved (and the moving pair too: what
      the radio gives on a still room is zero, said plainly), while the
      treatment pair keeps its own lane's real motion; FALSIFIED IF the
      control dresses as motion;
  (e) the DRY REHEARSAL: ``run --dry`` prints the full sequence (every
      instruction, every wait marker, every capture marker, every
      treatment marker), takes NO capture, waits NOTHING, measures
      NOTHING, touches neither ``datasets/body_move`` nor
      ``datasets/live``, and exits 0; FALSIFIED IF dry sleeps, writes, or
      exits non-zero;
  (f) a NON-POSITIVE duration is refused BEFORE the first capture (sealed
      data, the R2 code, incomplete run) — never ten doomed waits;
      FALSIFIED IF the run starts capturing with duration 0.

ENV ISOLATION: the root conftest isolates ``PHIBED_FIELD_STATE`` tree-wide;
the dry test snapshots both dataset folders; the sequencing/instruction/
table tests inject every seam (no radio, no sleeps, no subprocesses).
"""
from __future__ import annotations

import sys
from pathlib import Path

UI_DIR = Path(__file__).resolve().parents[1]
CAMPAIGN_DIR = UI_DIR.parent
for _p in (str(UI_DIR), str(CAMPAIGN_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from battery import body_move_test as bmt  # noqa: E402

#: The five named pairs, in the owner's declared order.
FIVE = ("silent", "moving", "treat_repair", "treat_splice", "treat_scale")


def _flat_capture(path: Path, n: int = 40) -> Path:
    """A valid synthetic phibed-csi-v1 capture (the LiveWifiCapture shape:
    56 tones, flat aggregate, strictly increasing timestamps)."""
    import json
    packets = [
        {"timestamp": round(i * 0.1, 4), "rssi_dbm": -57, "signal_pct": 82,
         "csi": [[1.0 + (i % 3) * 0.0005, 0.0] for _ in range(56)]}
        for i in range(n)
    ]
    doc = {"format": "phibed-csi-v1", "module": "wifi6e-ap", "certified": True,
           "channel_hz": 5.805e9, "bandwidth_hz": 20e6, "n_antennas": 1,
           "n_subcarriers": 56, "packets": packets}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def _ok_take(pair: str, side: str) -> dict:
    """A capture seam that succeeds (the real capture is the kit's own
    ``capture()`` — already proven by the kit's test file)."""
    return {"refused": False, "pair": pair, "side": side,
            "path": f"<{pair}_{side}>", "n_packets": 40}


def _ok_treatment(treatment: str) -> dict:
    """A treatment seam that succeeds (the real runner is the estate's
    ``battery.treatment_harness`` — its own face owns its own tests)."""
    return {"refused": False, "treatment": treatment}


def _noop_pause(seconds: float) -> None:
    """A wait seam that never sleeps (the tests must not wait 30 s)."""
    return None


def _no_measure() -> list:
    """A measurement seam that returns no rows (the real ``measure()``
    is the kit's own, exercised in the honesty test below)."""
    return []


def _tree_snapshot(root: Path) -> dict:
    """Every file under ``root`` with its mtime — the dry test's
    nothing-was-touched proof."""
    if not root.is_dir():
        return {}
    return {str(p.relative_to(root)): p.stat().st_mtime_ns
            for p in root.rglob("*") if p.is_file()}


# -- (a) the sequencing: pairs in order, before -> wait -> after, measure last --
def test_run_walks_the_five_pairs_in_order():
    """One pair at a time, in registry order: say -> wait -> capture before
    -> between (the treatment runs for treatment pairs) -> wait -> stop ->
    capture after; then the closing line and ``measure()`` exactly once,
    after the tenth capture.  Every wait carries the requested seconds."""
    events: list = []

    def say(text: str) -> None:
        events.append(("say", text))

    def pause(seconds: float) -> None:
        events.append(("pause", seconds))

    def take(pair: str, side: str) -> dict:
        events.append(("take", pair, side))
        return _ok_take(pair, side)

    def run_treatment(treatment: str) -> dict:
        events.append(("treatment", treatment))
        return _ok_treatment(treatment)

    def measure_rows() -> list:
        events.append(("measure",))
        return []

    bmt.run_test(duration=11, wait=7, say=say, pause=pause, take=take,
                 run_treatment=run_treatment, measure_rows=measure_rows)

    kinds = [e[0] for e in events]
    expected_kinds: list = []
    expected_takes: list = []
    for spec in bmt.PAIRS.values():
        expected_kinds += ["say", "pause", "take", "say"]
        if spec.lane == "treatment":
            expected_kinds.append("treatment")
        expected_kinds += ["pause", "say", "take"]
        expected_takes += [(spec.key, "before"), (spec.key, "after")]
    expected_kinds += ["say", "measure"]
    # the exact phase order, the ten captures in registry order, the ten
    # waits at the requested seconds, and the measurement LAST
    assert kinds == expected_kinds
    assert [(e[1], e[2]) for e in events if e[0] == "take"] == expected_takes
    assert [e[1] for e in events if e[0] == "pause"] == [7.0] * 10
    assert events[-1] == ("measure",)
    assert kinds.count("measure") == 1
    # the three treatment pairs each ran the estate's runner between their
    # captures, named by their registry treatment key
    assert [e[1] for e in events if e[0] == "treatment"] == [
        "decoherence_repair", "digit_splice", "scale_cascade"]


# -- (b) the instruction sequence: each pair speaks its condition ---------------
def test_run_speaks_each_pairs_condition_in_order():
    """Every pair's opening line carries its number and its condition
    verbatim; the between-line matches the condition (silent / moving /
    treatment); "Stop and stand still." precedes every after-capture; the
    closing line precedes the measurement."""
    spoken: list = []
    bmt.run_test(duration=1, wait=1, say=spoken.append, pause=_noop_pause,
                 take=_ok_take, run_treatment=_ok_treatment,
                 measure_rows=_no_measure)

    expected: list = []
    for i, spec in enumerate(bmt.PAIRS.values(), start=1):
        expected.append(f"PAIR {i} of 5 — {spec.condition}. "
                        f"Stand still in the room.")
        if spec.lane == "treatment":
            expected.append("Applying the treatment now.")
        elif spec.key == "moving":
            expected.append("Now walk around the room.")
        else:
            expected.append("Stay still, the room stays silent.")
        expected.append("Stop and stand still.")
    expected.append("All five pairs captured — the measurement follows.")
    assert spoken == expected
    # the brief's verbatim lines, pinned directly
    assert spoken[0].startswith("PAIR 1 of 5 — ")
    assert spoken[3].startswith("PAIR 2 of 5 — ")
    assert "Stay still, the room stays silent." in spoken
    assert "Now walk around the room." in spoken
    assert spoken.count("Applying the treatment now.") == 3
    assert spoken.count("Stop and stand still.") == 5


# -- (c) the final measure() table is printed ----------------------------------
def test_run_prints_the_final_measure_table(tmp_path: Path, capsys):
    """After the fifth pair the run prints ``measure()``'s own table (the
    pair, the condition, the structures moved, the verdict) and its record
    — the measurement seam is called exactly once."""
    for side in bmt.SIDES:
        path = bmt.capture_path("silent", side, directory=tmp_path)
        _flat_capture(path)
        bmt.label_capture(path, "silent", side, duration_s=1.0)
    rows = bmt.measure(["silent"], directory=tmp_path)   # the kit's own
    calls: list = []

    def measure_rows() -> list:
        calls.append(1)
        return rows

    bmt.run_test(duration=1, wait=0, say=lambda t: None,
                 pause=_noop_pause, take=_ok_take,
                 run_treatment=_ok_treatment, measure_rows=measure_rows)
    out = capsys.readouterr().out
    assert calls == [1]
    assert bmt.render_table(rows) in out
    assert bmt.render_details(rows) in out
    for cell in ("pair", "condition", "structures moved", "verdict"):
        assert cell in out


# -- (d) the honesty: a zero-motion run stays zero ------------------------------
def test_run_honesty_a_zero_motion_run_stays_zero(tmp_path: Path, capsys):
    """Flat captures through the run's REAL capture/measure path: the
    silent control scores honest UNVERIFIED with zero structures moved
    (the moving pair too — a still room gives the radio zero, said
    plainly), while the treatment pair keeps its own lane's real motion.
    Nothing refused; the table says what the lanes measured."""
    def take(pair: str, side: str) -> dict:
        path = bmt.capture_path(pair, side, directory=tmp_path)
        _flat_capture(path)
        bmt.label_capture(path, pair, side, duration_s=1.0)
        return {"refused": False, "pair": pair, "side": side,
                "path": str(path), "n_packets": 40}

    result = bmt.run_test(duration=1, wait=1, say=lambda t: None,
                          pause=_noop_pause, take=take,
                          run_treatment=_ok_treatment, directory=tmp_path)
    out = capsys.readouterr().out
    assert result["incomplete"] is False
    rows = {r["pair"]: r for r in result["rows"]}
    assert tuple(rows) == FIVE
    # the control: zero motion, honestly unverified — never dressed
    silent = rows["silent"]
    assert silent["refused"] is False
    assert silent["verdict"] == "UNVERIFIED"
    assert silent["n_moved"] == 0
    assert silent["score"]["bar_met"] is False
    # the moving pair on a still room: the radio gives zero, plainly
    moving = rows["moving"]
    assert moving["refused"] is False
    assert moving["n_moved"] == 0
    # the treatment pair: its OWN lane's real motion, measured
    repair = rows["treat_repair"]
    assert repair["refused"] is False
    assert repair["n_moved"] >= 1
    # the printed table carries the honest verdicts
    assert "UNVERIFIED" in out


# -- (e) the dry rehearsal: full sequence, nothing touched, exit 0 --------------
def test_run_dry_prints_the_full_sequence_and_touches_nothing(capsys):
    """``run --duration 1 --wait 1 --dry`` (the gate's own command): every
    instruction in order, ten wait markers, ten capture markers, three
    treatment markers, no measurement — and neither dataset folder's files
    change (mtime-identical) — exit 0."""
    live = _tree_snapshot(CAMPAIGN_DIR / "datasets" / "live")
    body_move = _tree_snapshot(bmt.BODY_MOVE_DIR)
    rc = bmt.main(["run", "--duration", "1", "--wait", "1", "--dry"])
    out = capsys.readouterr().out
    assert rc == 0
    # every instruction the owner will hear, in order
    for i, spec in enumerate(bmt.PAIRS.values(), start=1):
        assert f"PAIR {i} of 5 — {spec.condition}. Stand still in the room." \
            in out
    assert "Stay still, the room stays silent." in out
    assert "Now walk around the room." in out
    assert out.count("Applying the treatment now.") == 3
    assert out.count("Stop and stand still.") == 5
    # the markers: ten waits at the asked seconds, ten captures at the
    # asked duration, three treatments the real run would launch
    assert out.count("[dry] would wait 1 s") == 10
    assert out.count("[dry] would capture") == 10
    assert out.count("[dry] would run python -m battery.treatment_harness "
                     "--treatment") == 3
    assert "(1 s)" in out
    # no measurement in a rehearsal, said plainly
    assert "no table was measured" in out
    # a rehearsal never CLAIMS work it did not do: the runner's own status
    # lines ([body-move] ...) are the header alone — everything else is a
    # would-do marker or a rehearsed >>> instruction
    status_lines = [ln for ln in out.splitlines()
                    if ln.startswith("[body-move]")]
    assert len(status_lines) == 1
    assert "DRY REHEARSAL" in status_lines[0]
    # nothing was written anywhere the run writes
    assert _tree_snapshot(CAMPAIGN_DIR / "datasets" / "live") == live
    assert _tree_snapshot(bmt.BODY_MOVE_DIR) == body_move


# -- (f) a bad duration is refused before the first capture ---------------------
def test_run_refuses_a_bad_duration_before_the_first_capture(capsys):
    """duration 0 is sealed refusal data (the capture lane's own R2 code)
    BEFORE the owner stands through a single wait — no seam is called."""
    events: list = []
    result = bmt.run_test(
        duration=0, wait=1,
        say=lambda t: events.append(("say", t)),
        pause=lambda s: events.append(("pause", s)),
        take=lambda p, s: events.append(("take", p, s)) or _ok_take(p, s),
        run_treatment=lambda k: events.append(("treatment", k))
        or _ok_treatment(k),
        measure_rows=lambda: events.append(("measure",)) or [])
    out = capsys.readouterr().out
    assert events == []                 # not one beat ran
    assert result["incomplete"] is True
    assert result["captures"] == []
    assert result["rows"] is None
    assert "R2_BODY_MOVE_CAPTURE_REFUSED" in out
