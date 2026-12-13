# -*- coding: utf-8 -*-
"""tests/test_body_move_kit.py — THE BODY-MOVE TEST KIT (the five pairs).

The owner's brief (verbatim): "The before and after will do five of them. So
you have five different before and afters to measure from. One where the
room's silent, one where I'm moving. And we'll have such ten total."  Five
pairs = ten captures through the estate's REAL capture lane
(``phibed/sniffer/live_capture.py`` — the lane that made
``heal_before``/``heal_after``), each pair bracketing one stated condition,
each scored by the estate's own ``phibed/verify_delta`` (the five-lamp
direction-of-change comparator, γ = 0.0118 imported, never re-spelled).

Every claim carries its falsified-if:

  (a) the REGISTRY names the five pairs with their conditions and their
      declared reading lanes, and ``protocol()`` renders the owner's exact
      run-sheet (ten capture commands + the between-line + ``measure``);
      FALSIFIED IF a pair is missing, a condition is empty, the treatment
      names drift from ``decoherence_repair``/``digit_splice``/
      ``scale_cascade``, or the run-sheet does not carry ten captures;
  (b) the CAPTURE FILES ARE LABELLED + READABLE: a kit capture carries its
      ``body_move`` label block (pair/side/condition), still parses through
      the estate's own ``load_csi`` lane, and the manifest records it;
      FALSIFIED IF the label does not round-trip, the estate lane refuses
      the file, or the manifest loses the entry;
  (c) the MEASUREMENT SCORES A KNOWN PAIR: the plan-verbatim heart
      0.749654 -> 0.949966 against ``heal_to_0.95`` measures VERIFIED with
      exactly one structure moved past the γ bar;
      FALSIFIED IF the known move does not verify or the bar does not count
      it;
  (d) THE ZERO-MOTION CONTROL SCORES ZERO — honest UNVERIFIED, zero
      structures moved — both through the pure comparator AND through the
      capture-lane read path (two quiet synthetic captures);
      FALSIFIED IF the control dresses up as motion, or a refusal dresses up
      as a score;
  (e) A FAKE/MOVED BODY IS NOT DRESSED (the bar holds): sub-γ "motion" is
      COASTED and NOT counted, motion AWAY is REGRESSED and NOT counted, an
      AT-TARGET static reading (delta 0) is NOT motion, and an absent marker
      is UNMEASURED and NOT compared to a ghost;
      FALSIFIED IF any of those counts as a moved structure;
  (f) the DRY-RUN prints the table (a synthetic pair through the
      measurement); FALSIFIED IF the table does not render or the synthetic
      pair does not score;
  (g) MISSING or UNLABELLED captures are REFUSED AS DATA (the R2 grammar,
      verdict UNMEASURED, zero moved) — never a fabricated reading;
      FALSIFIED IF an absent capture yields numbers.

ENV ISOLATION: the root conftest isolates ``PHIBED_FIELD_STATE`` tree-wide;
the kit itself writes ONLY into the directory it is handed (the tests hand it
a ``tmp_path`` — the campaign's ``datasets/live`` is never touched).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

UI_DIR = Path(__file__).resolve().parents[1]
CAMPAIGN_DIR = UI_DIR.parent
for _p in (str(UI_DIR), str(CAMPAIGN_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from phibed import C_TARGET, GAMMA, PHI_INV  # noqa: E402
from phibed.sniffer.csi_io import load_csi  # noqa: E402

from battery import body_move_test as bmt  # noqa: E402

#: The five named pairs, in the owner's declared order.
FIVE = ("silent", "moving", "treat_repair", "treat_splice", "treat_scale")

#: The treatment conditions' names (the estate's treatment registry keys).
TREATMENTS = {"treat_repair": "decoherence_repair",
              "treat_splice": "digit_splice",
              "treat_scale": "scale_cascade"}


def _flat_capture(path: Path, n: int = 40) -> Path:
    """A valid synthetic phibed-csi-v1 capture (the LiveWifiCapture shape:
    56 tones, flat aggregate, strictly increasing timestamps)."""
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


# -- (a) the registry + the owner's run-sheet ---------------------------------
def test_the_registry_names_the_five_pairs_and_the_run_sheet():
    """The five named pairs, their conditions, their declared lanes, and the
    exact commands the owner runs — ten captures in order."""
    assert tuple(bmt.PAIRS) == FIVE
    for key in FIVE:
        spec = bmt.PAIRS[key]
        assert spec.key == key
        assert spec.condition and isinstance(spec.condition, str)
        assert spec.between and isinstance(spec.between, str)
    # the control + the motion pair read the CAPTURES (the room's own lane)
    assert bmt.PAIRS["silent"].lane == "capture"
    assert bmt.PAIRS["moving"].lane == "capture"
    # the three treatment pairs name the estate's treatment registry keys
    for key, treatment in TREATMENTS.items():
        assert bmt.PAIRS[key].lane == "treatment"
        assert bmt.PAIRS[key].treatment == treatment
    # the run-sheet: ten capture commands + the treatment runners + measure
    sheet = bmt.protocol()
    assert sheet.count("capture --pair") == 10
    for key in FIVE:
        assert f"capture --pair {key} --side before" in sheet
        assert f"capture --pair {key} --side after" in sheet
    assert "--treatment decoherence_repair" in sheet
    assert "--treatment digit_splice" in sheet
    assert "--treatment scale_cascade" in sheet
    assert "measure" in sheet


# -- (b) the capture files are labelled + readable ----------------------------
def test_capture_files_are_labelled_and_readable(tmp_path: Path):
    """A kit capture carries its label (pair/side/condition), the estate's
    own loader still reads it, and the manifest records the entry."""
    path = bmt.capture_path("silent", "before", directory=tmp_path)
    assert path.name == "silent_before.json"       # the label in the name
    _flat_capture(path)
    label = bmt.label_capture(path, "silent", "before", duration_s=45.0)
    assert label["pair"] == "silent"
    assert label["side"] == "before"
    assert label["condition"] == bmt.PAIRS["silent"].condition
    # the label round-trips off the file itself
    assert bmt.read_label(path) == label
    # the file is still READABLE by the estate's capture lane
    series = load_csi(str(path))
    assert series.n_packets == 40
    assert series.module == "wifi6e-ap"
    # the manifest (beside the captures) records the labelled entry
    manifest = json.loads((tmp_path / "manifest.json").read_text(
        encoding="utf-8"))
    entry = next(e for e in manifest["captures"]
                 if e["file"] == path.name)
    assert entry["pair"] == "silent"
    assert entry["side"] == "before"
    assert entry["condition"] == bmt.PAIRS["silent"].condition


# -- (c) the measurement scores a known pair ----------------------------------
def test_the_measurement_scores_a_known_pair():
    """The plan-verbatim move (heart 0.749654 -> 0.949966 against
    heal_to_0.95) measures VERIFIED with exactly one structure past the bar."""
    plan = {"heart": {"target_state": f"heal_to_{C_TARGET}", "rung": 5}}
    score = bmt.score_pair({"heart": 0.749654}, {"heart": 0.949966}, plan)
    assert score["verdict"] == "VERIFIED"
    assert score["structures"]["heart"]["delta"] > 0
    assert score["n_moved"] == 1
    assert score["moved"] == ["heart"]
    assert score["bar_met"] is True
    assert score["gamma"] == GAMMA == 0.0118
    assert score["C_TARGET"] == C_TARGET == 0.95


# -- (d) the zero-motion control scores zero ----------------------------------
def test_the_zero_motion_control_scores_zero(tmp_path: Path):
    """The silent control: identical readings score honest UNVERIFIED with
    zero structures moved — through the pure comparator AND through the
    capture-lane read path (two quiet synthetic captures)."""
    plan = {"heart": {"target_state": f"heal_to_{C_TARGET}", "rung": 5},
            "lung": {"target_state": f"heal_to_{C_TARGET}", "rung": 6}}
    readings = {"heart": 0.70, "lung": 0.80}
    score = bmt.score_pair(readings, dict(readings), plan)
    assert score["verdict"] == "UNVERIFIED"
    assert score["n_moved"] == 0
    assert score["bar_met"] is False
    # ... and through the CAPTURE lane: two quiet captures, same honest zero
    before = bmt.capture_path("silent", "before", directory=tmp_path)
    after = bmt.capture_path("silent", "after", directory=tmp_path)
    _flat_capture(before)
    _flat_capture(after)
    bmt.label_capture(before, "silent", "before", duration_s=5.0)
    bmt.label_capture(after, "silent", "after", duration_s=5.0)
    rows = bmt.measure(["silent"], directory=tmp_path)
    assert len(rows) == 1
    row = rows[0]
    assert row["pair"] == "silent"
    assert row["refused"] is False
    assert row["verdict"] == "UNVERIFIED"
    assert row["n_moved"] == 0


# -- (e) a fake/moved body is not dressed (the bar holds) ----------------------
def test_a_fake_moved_body_is_not_dressed():
    """Sub-γ "motion" is COASTED and NOT counted; motion AWAY is REGRESSED
    and NOT counted; an at-target static reading is NOT motion; an absent
    marker is UNMEASURED and never compared to a ghost."""
    plan = {"heart": {"target_state": f"heal_to_{C_TARGET}", "rung": 5}}
    # (1) motion below γ toward the target: COASTED — noise, not motion
    s = bmt.score_pair({"heart": 0.70}, {"heart": 0.70 + GAMMA - 1e-9}, plan)
    assert s["structures"]["heart"]["verdict"] == "COASTED"
    assert s["n_moved"] == 0 and s["bar_met"] is False
    # (2) measured motion AWAY from the target: REGRESSED — never counted
    s = bmt.score_pair({"heart": 0.70}, {"heart": 0.60}, plan)
    assert s["structures"]["heart"]["verdict"] == "REGRESSED"
    assert s["n_moved"] == 0 and s["bar_met"] is False
    # (3) an AT-TARGET static reading (delta 0) is NOT motion
    s = bmt.score_pair({"heart": C_TARGET}, {"heart": C_TARGET}, plan)
    assert s["n_moved"] == 0 and s["bar_met"] is False
    # (4) an absent marker is UNMEASURED — a number never meets a ghost
    s = bmt.score_pair(
        {"heart": 0.70},
        {"heart": {"coherence": PHI_INV, "absent_spoken": True}}, plan)
    assert s["structures"]["heart"]["verdict"] == "UNMEASURED"
    assert s["n_moved"] == 0 and s["bar_met"] is False
    # (5) zero delta is UNVERIFIED — the control never dresses as motion
    s = bmt.score_pair({"heart": 0.70}, {"heart": 0.70}, plan)
    assert s["structures"]["heart"]["verdict"] == "UNVERIFIED"
    assert s["n_moved"] == 0 and s["bar_met"] is False


# -- (f) the dry-run prints the table -----------------------------------------
def test_the_dry_run_prints_the_table():
    """A synthetic pair through the measurement renders the table (the kit's
    own gate): the four columns, the synthetic row, and its scored lamp."""
    out = bmt.dry_run()
    for cell in ("pair", "condition", "structures moved", "verdict"):
        assert cell in out
    assert "dry_run" in out
    # the synthetic pair scored: one mover past γ, two held -> PARTIAL
    assert "PARTIAL" in out


# -- (g) missing / unlabelled captures are refused as data ---------------------
def test_missing_and_unlabelled_captures_are_refused_as_data(tmp_path: Path):
    """An absent capture is a refusal (UNMEASURED, zero moved, the code
    spoken); a present-but-unlabelled capture is not one of the kit's ten
    and is refused the same way — never a fabricated reading."""
    rows = bmt.measure(["silent"], directory=tmp_path)   # nothing captured
    assert len(rows) == 1
    row = rows[0]
    assert row["refused"] is True
    assert row["code"] == "R2_BODY_MOVE_CAPTURE_REFUSED"
    assert row["verdict"] == "UNMEASURED"
    assert row["n_moved"] == 0
    assert row["score"] is None
    # present, but carrying no body_move label — refused, named
    _flat_capture(bmt.capture_path("silent", "before", directory=tmp_path))
    _flat_capture(bmt.capture_path("silent", "after", directory=tmp_path))
    rows = bmt.measure(["silent"], directory=tmp_path)
    assert rows[0]["refused"] is True
    assert rows[0]["verdict"] == "UNMEASURED"
    assert "label" in rows[0]["reason"]


# -- the treatment pair measures real motion when it exists --------------------
def test_the_treatment_pair_measures_real_motion():
    """The treat_repair pair's readings — the estate's own treatment mission
    rows (decoherence_repair) — score real per-structure motion past γ:
    >= 1 structure moved toward target, the bar met."""
    spec = bmt.PAIRS["treat_repair"]
    readings = bmt.readings_treatment(spec)
    assert readings["refused"] is False
    score = bmt.score_pair(readings["before"], readings["after"],
                           readings["plan"])
    assert score["verdict"] == "VERIFIED"
    assert score["n_moved"] >= 1
    assert score["bar_met"] is True
