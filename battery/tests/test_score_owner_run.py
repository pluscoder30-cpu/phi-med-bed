# battery/tests/test_score_owner_run.py
# -*- coding: utf-8 -*-
"""SCORE THE OWNER'S OWN RUN — ten captures, read-only, never a capture.

THE OWNER'S RULING (2026-12-09): *"That's the same thing as I gave you was
the body move run. Stop trying to run another one."* — their zip
``assembler/CALIBRATION_RUN_2026-12-09.zip`` IS the body-move run: five
pairs, ten captures (``calib_empty_1..5.json`` = the before, the owner out
of the middle; ``calib_dance_1..5.json`` = the after, the owner moving at
the middle), already extracted at ``calibration_runs/2026-12-09/``.  This
file pins the ``score-owner`` face that SCORES them and never captures.

Every claim carries its falsified-if:

  (a) THE TABLE FROM THEIR FILES ONLY: ``score-owner`` prints the
      four-column table (pair / condition / structures moved / verdict)
      with five rows ``owner_pair_1..5`` under the registry's ``moving``
      condition, every pair MEASURED (not refused), and the honest
      commodity-ear result — 0 structures moved, verdict ``UNVERIFIED`` —
      plus the per-path delta that rides along (22 NO-MOVE / 1 MOVE
      +0.0133%, the owner's own finding).  FALSIFIED IF a row is missing,
      refused, or dressed as motion;
  (b) NO CAPTURE IS EVER INVOKED: the capture seam (``capture()``, the
      run seam ``_make_take`` and the radio lane ``LiveWifiCapture``)
      RAISES if touched — the face still returns the whole table.
      FALSIFIED IF the face reaches for the radio;
  (c) READ-ONLY: neither ``datasets/live/`` nor the sealed ``calibration/``
      (nor the owner's own run folder) changes a single file's mtime
      across the whole face.  FALSIFIED IF anything is written there;
  (d) THEIR FILES ONLY, NO FALLBACK: an absent folder refuses all five
      pairs (verdict ``UNMEASURED``, zero moved) — never a silent score
      off ``datasets/body_move``; one missing capture refuses exactly that
      pair and speaks its absence while the other four still measure.
      FALSIFIED IF a refusal invents a reading.

ENV ISOLATION: the root conftest isolates ``PHIBED_FIELD_STATE``
tree-wide; every artefact this file writes lands in ``tmp_path``.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

BATTERY_DIR = Path(__file__).resolve().parents[1]
CAMPAIGN_DIR = BATTERY_DIR.parent
for _p in (str(BATTERY_DIR), str(CAMPAIGN_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from battery import body_move_test as bmt  # noqa: E402

#: The owner's run (read-only input — their ten captures).
RUN_DIR = CAMPAIGN_DIR / "calibration_runs" / "2026-12-09"

#: Their five pairs, in run order (the kit's own mapping).
OWNER_FIVE = tuple(f"owner_pair_{i}" for i in range(1, 6))


def _tree_snapshot(root: Path) -> dict:
    """Every file under ``root`` with its mtime — the read-only proof."""
    if not root.is_dir():
        return {}
    return {str(p.relative_to(root)): p.stat().st_mtime_ns
            for p in root.rglob("*") if p.is_file()}


def _boom(*_a, **_kw):
    """The capture seam: RAISE if touched (never a real capture here)."""
    raise AssertionError("the capture seam was called — score-owner must "
                         "never capture")


# -- (a) THE TABLE: their ten captures, five pairs, the honest verdicts --------
def test_score_owner_prints_the_five_pair_table_from_their_files(
        tmp_path: Path, capsys):
    """``score-owner`` over THEIR folder: five rows ``owner_pair_1..5``
    under the registry's ``moving`` condition, every pair measured, the
    structures-moved column honest (0), the verdict ``UNVERIFIED`` — and
    the per-path delta that rides along (22 NO-MOVE / 1 MOVE +0.0133%)."""
    rc = bmt.main(["score-owner", "--owner-dir", str(RUN_DIR),
                   "--work-dir", str(tmp_path / "feeds")])
    out = capsys.readouterr().out
    assert rc == 0
    # the header says what this face is and whose files it read
    assert "no capture was taken" in out
    assert "calib_empty_1..5.json = before" in out
    assert "calib_dance_1..5.json = after" in out
    # the four columns the owner asked for
    for cell in ("pair", "condition", "structures moved", "verdict"):
        assert cell in out
    # the five rows, in order, under the moving condition
    lines = [ln for ln in out.splitlines() if ln.startswith("owner_pair_")]
    assert [ln.split()[0] for ln in lines] == list(OWNER_FIVE)
    for ln in lines:
        cells = ln.split()
        assert cells[0] in OWNER_FIVE
        assert "the owner moving between the captures" in ln
        # THE HONESTY: the commodity ear's floor — zero moved, plainly
        assert cells[-2] == "0"
        assert cells[-1] == "UNVERIFIED"
    assert out.count("UNVERIFIED") >= 5      # the table + verify's speech
    # the record under the table: the bar NOT MET, the floored rungs spoken
    assert out.count("0 moved - NOT MET") == 5
    assert "read EXACTLY the φ⁻¹ = 0.6180339887498949 floor on BOTH sides" \
        in out
    # the room's physical lane rides as CONTEXT, never in the verdict
    assert out.count("the room's physical lane (CONTEXT") == 5
    # the per-path delta rides along — the owner's own finding, verbatim
    assert "22 of 23 paths NO-MOVE" in out
    assert "1 MOVE, 0 UNDETERMINED" in out
    assert "4a:06:00:47:c8:38 nets +0.0133% over 5 pair(s)" in out
    # every row's verdict is the comparator's OWN vocabulary, never invented
    rows = bmt.measure_owner(owner_dir=RUN_DIR, work_dir=tmp_path / "f2")
    assert [r["pair"] for r in rows] == list(OWNER_FIVE)
    for row in rows:
        assert row["refused"] is False
        assert row["condition"] == bmt.PAIRS["moving"].condition
        assert row["grade"] == "[DECLARED]"
        assert row["n_moved"] == 0 and row["moved"] == []
        assert row["verdict"] == "UNVERIFIED"
        assert row["score"]["bar_met"] is False
        assert row["physical"]["before"]["verdict"] == "[MEASURED]"


# -- (b) NO CAPTURE: the seam RAISES if touched ---------------------------------
def test_score_owner_never_invokes_the_capture_seam(monkeypatch, tmp_path):
    """The gate: ``capture()``, the run seam ``_make_take`` and the radio
    lane ``LiveWifiCapture`` all RAISE if touched — the face still returns
    the full five-pair table from their files."""
    import phibed.sniffer.live_capture as live_capture

    monkeypatch.setattr(bmt, "capture", _boom, raising=True)
    monkeypatch.setattr(bmt, "_make_take", _boom, raising=True)
    monkeypatch.setattr(live_capture, "LiveWifiCapture", _boom, raising=True)
    body_move = _tree_snapshot(bmt.BODY_MOVE_DIR)   # the capture folder
    text = bmt.score_owner(owner_dir=RUN_DIR, work_dir=tmp_path / "feeds")
    assert [ln.split()[0] for ln in text.splitlines()
            if ln.startswith("owner_pair_")] == list(OWNER_FIVE)
    assert text.count("UNVERIFIED") >= 5
    # nothing was captured anywhere: the kit's own capture folder is untouched
    assert _tree_snapshot(bmt.BODY_MOVE_DIR) == body_move


# -- (c) READ-ONLY: datasets/live + calibration + their run folder unchanged ----
def test_score_owner_touches_nothing_sealed(capsys):
    """The gate: across the WHOLE face, ``datasets/live/`` and the sealed
    ``calibration/`` carry byte-identical mtimes (the family-J seal still
    seals what it sealed) — and the owner's own run folder is read, never
    rewritten."""
    live = _tree_snapshot(CAMPAIGN_DIR / "datasets" / "live")
    sealed = _tree_snapshot(CAMPAIGN_DIR / "calibration")
    theirs = _tree_snapshot(RUN_DIR)
    rc = bmt.main(["score-owner", "--owner-dir", str(RUN_DIR)])
    capsys.readouterr()
    assert rc == 0
    assert _tree_snapshot(CAMPAIGN_DIR / "datasets" / "live") == live
    assert _tree_snapshot(CAMPAIGN_DIR / "calibration") == sealed
    assert _tree_snapshot(RUN_DIR) == theirs


# -- (d) THEIR FILES ONLY: a refusal is data, never an invented reading ---------
def test_an_absent_folder_refuses_all_five_pairs(tmp_path):
    """No fallback: a folder with none of their captures refuses every pair
    (``R2_OWNER_SCORE_REFUSED``, verdict ``UNMEASURED``, zero moved) — the
    face never scores ``datasets/body_move`` instead (Law 171)."""
    rows = bmt.measure_owner(owner_dir=tmp_path / "no-such-run")
    assert len(rows) == len(bmt.owner_pairs(tmp_path / "no-such-run")) == 5
    for row in rows:
        assert row["refused"] is True
        assert row["code"] == bmt.R2_OWNER_SCORE_REFUSED
        assert row["verdict"] == bmt.V_UNMEASURED
        assert row["n_moved"] == 0 and row["score"] is None
        assert "ABSENT" in row["reason"]


def test_one_missing_capture_refuses_exactly_that_pair(tmp_path: Path):
    """Their ten files copied read-only, ONE deleted: exactly that pair
    refuses (spoken, sealed) while the other four still measure — a
    partial bracket is never half-scored."""
    run = tmp_path / "run"
    run.mkdir()
    for name in [f"calib_{side}_{i}.json"
                 for side in ("empty", "dance") for i in range(1, 6)]:
        shutil.copy2(RUN_DIR / name, run / name)
    (run / "calib_dance_3.json").unlink()

    rows = bmt.measure_owner(owner_dir=run, work_dir=tmp_path / "feeds")
    by_pair = {r["pair"]: r for r in rows}
    assert list(by_pair) == list(OWNER_FIVE)
    bad = by_pair["owner_pair_3"]
    assert bad["refused"] is True
    assert bad["code"] == bmt.R2_OWNER_SCORE_REFUSED
    assert bad["verdict"] == bmt.V_UNMEASURED
    assert bad["n_moved"] == 0
    assert "calib_dance_3.json" in bad["reason"]
    for key in OWNER_FIVE:
        if key == "owner_pair_3":
            continue
        assert by_pair[key]["refused"] is False
        assert by_pair[key]["verdict"] == "UNVERIFIED"
        assert by_pair[key]["n_moved"] == 0
    # and the printed face says so — a refusal is SPOKEN, never dropped
    text = bmt.render_owner_score(rows, run)
    assert "REFUSED (R2_OWNER_SCORE_REFUSED)" in text
