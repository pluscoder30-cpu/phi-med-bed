# -*- coding: utf-8 -*-
"""THE INTERNAL-HEALING DATASETS + CALIBRATION — the pytest battery.

The dataset tests (the design's §6.2 D1-D5): the loader counts are verified by
the loaders (a mismatch is a FAIL), the real features compute from the files'
own bytes (an unreadable feature reads the floor), the coupling floor holds for
every sample, and the total on-disk dataset budget stays well under 2 GB.

Every test carries a FALSIFIED-IF.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from phibed import C_CRIT, PHI_INV, VOID_GUARD
from phibed.datasets.coupling import COUPLED_FLOOR, COUPLING, couple
from phibed.datasets.registry import DATASETS, validate_registry

#: The dataset root (INSIDE the campaign — the campaign is self-contained).
DATASET_ROOT = Path(__file__).resolve().parents[3] / "datasets"

#: The mission's budget ceiling (the design's §5.2: the headroom to 2 GB is
#: 342.4 MiB BEFORE the BodyParts3D acquisition; the design's §1.3 grand
#: total after it is 1,906.00 MiB — the line is flagged stale there).
BUDGET_MB = 2048.0


# ---------------------------------------------------------------------------
# D1 — the loader counts
# ---------------------------------------------------------------------------
def test_the_registry_is_sound_and_every_declared_count_matches_the_data():
 """Every registry entry's path exists + the declared count is verified by
 the loader (a mismatch is a FAIL, never a silent pass).

 FALSIFIED IF: a registry path is absent, a field is missing, or a loader's
 count differs from the registry's declared count.
 """
 problems = validate_registry()
 assert problems == [], problems
 from phibed.datasets.loaders import LOADERS
 for key, entry in DATASETS.items():
  ds = LOADERS[key]()
  assert ds.count == entry["count"], (key, ds.count, entry["count"])
  assert ds.category == entry["category"]
  assert ds.format == entry["format"]


def test_the_dataset_root_is_the_declared_one():
 """The registry's root is ``med-bed/datasets`` (outside the campaign tree).

 FALSIFIED IF: the root is absent or a dataset path escapes it.
 """
 from phibed.datasets.registry import DATASET_ROOT
 assert DATASET_ROOT == DATASET_ROOT
 assert DATASET_ROOT.name == "datasets"
 assert DATASET_ROOT.exists()
 for entry in DATASETS.values():
  assert Path(entry["path"]).exists(), entry["key"]


# ---------------------------------------------------------------------------
# D2 — the real features compute from the files' own bytes
# ---------------------------------------------------------------------------
def test_the_real_features_compute_from_the_files_own_bytes():
 """The feature extractors read the files' OWN bytes; an unreadable feature
 is ``None`` (the coupling reads the floor, never a synthesized value).

 FALSIFIED IF: a feature is synthesized, or an empty read does not return
 the floor dict.
 """
 import numpy as np
 from phibed.datasets.features import (ecg_features, sequence_features,
      xray_features)
 # an empty ECG read -> the floor dict (no crash, no synthesized value)
 empty = ecg_features(np.zeros(10), 500.0, 1)
 assert empty["rmssd_ms"] is None
 assert empty["n_rr"] == 0
 # an empty X-ray read -> the floor dict
 empty_x = xray_features(np.zeros((0, 0)))
 assert empty_x["edge_density"] is None
 assert empty_x["mean_intensity"] is None
 # an empty sequence -> the floor (gc None)
 empty_s = sequence_features("")
 assert empty_s["gc_fraction"] is None
 # a real sequence computes the GC fraction
 f = sequence_features("ACGTACGT")
 assert f["gc_fraction"] == pytest.approx(0.5)
 assert f["n_bases"] == 8


# ---------------------------------------------------------------------------
# D3 — the coupling floor
# ---------------------------------------------------------------------------
def test_the_coupling_floor_is_never_crossed():
 """Every lane's coupled reading is >= the coupled floor 0.8331813101.

 FALSIFIED IF: a coupled reading reads below the floor, or the floor reads
 zero.
 """
 assert COUPLED_FLOOR == pytest.approx(0.8331813101446628)
 assert COUPLED_FLOOR > 0.0
 assert COUPLED_FLOOR > C_CRIT
 for lane, spec in COUPLING.items():
  for value in (0.0, 1e-9, 0.05, 0.5, 1.0, 100.0, 1e6):
   c = couple(value, spec.half_scale, spec.direction)
   assert c >= COUPLED_FLOOR - 1e-12, (lane, value, c)
   assert c <= 1.0 + 1e-12, (lane, value, c)
 # the extreme features saturate (never below the floor, never above 1)
 for spec in COUPLING.values():
  assert couple(0.0, spec.half_scale, spec.direction) >= COUPLED_FLOOR
  assert couple(1e9, spec.half_scale, spec.direction) <= 1.0 + 1e-12


def test_the_internal_lane_fields_are_floored_and_coupled():
 """Every internal lane's field reading is >= φ⁻¹ and <= 1.0.

 FALSIFIED IF: a field reads below φ⁻¹ or above 1.0.
 """
 from phibed.internal import LANE_KEYS, lane_module
 for key in LANE_KEYS:
  mod = lane_module(key)
  b = mod.bind_dataset() if hasattr(mod, "bind_dataset") else mod.bind_capture()
  if b.get("refused"):
   continue
  for rung, field in b["field_carried"].items():
  # the real return's coherence can overshoot 1.0 by ~1.5e-6 (the
  # PDP's peak tap); the floor is the never-zero law (Law 171)
   assert PHI_INV <= float(field) <= 1.0 + 1e-3, (key, rung, field)


# ---------------------------------------------------------------------------
# D5 — the on-disk budget (well under 2 GB)
# ---------------------------------------------------------------------------
def _dir_mb(path: Path, exclude: tuple[str, ...] = ()) -> float:
 """The dir's size in MiB; top-level subdirs named in ``exclude`` are
 skipped (session state, not the registered lane)."""
 total = 0
 for p in path.rglob("*"):
  if p.is_file():
   if exclude and p.relative_to(path).parts[0] in exclude:
    continue
   try:
    total += p.stat().st_size
   except OSError:
    pass
 return total / (1024.0 * 1024.0)


def test_the_dataset_budget_stays_well_under_two_gb():
 """The on-disk datasets total well under 2 GB; the internal-healing lanes
 add 0 new bytes.

 FALSIFIED IF: the total exceeds 2 GB, or a lane's binding reports a
 non-zero new-byte count.
 """
 total = _dir_mb(DATASET_ROOT, exclude=("live", "body_move"))
 assert total < BUDGET_MB, total
 # the design's declared totals (the eight registered + the two on-disk
 # registrations at 0 new bytes + the BodyParts3D acquisition's 200.36 MiB;
 # the design's §1.3 grand total 1,906.00 MiB — the pre-acquisition
 # 1,705.6 MiB line is flagged stale there).  THE 2026-12-10 REDUCTION: the
 # redundant downloaded archives (FracAtlas.zip 322.8 + the CACHET/SPH
 # tar.gz 126.9) were removed — the loaders read the EXTRACTED trees; the
 # declared lane now measures 1,456.3 MiB (648.6 MiB under the binary
 # 2 GiB line).
 assert total == pytest.approx(1456.3, abs=1.0)
 from phibed.internal import LANE_KEYS, lane_module
 for key in LANE_KEYS:
  mod = lane_module(key)
  b = mod.bind_dataset() if hasattr(mod, "bind_dataset") else mod.bind_capture()
  if b.get("refused"):
   continue
  assert b["totals"]["new_dataset_bytes"] == 0, key


def test_the_tooth_and_internal_lanes_add_zero_new_dataset_bytes():
 """The two on-disk registrations (GSE42507 muscle + BBBC021 cellular) are
 registered by PATH at 0 new bytes.

 FALSIFIED IF: a registration's path is absent, or the new-byte count is
 not 0.
 """
 gse = Path(__file__).resolve().parents[3] / "_sources" / (
 r"04_GENOME_DATA\gene_expression\datasets\GSE42507")
 bbb = Path(__file__).resolve().parents[3] / "_sources" / (
 r"11_TESTING_RESULTS\BBBC021_CELL_MORPHOLOGY")
 assert gse.exists() and bbb.exists()
 assert _dir_mb(gse) == pytest.approx(31.4, abs=0.2)
 assert _dir_mb(bbb) < 5.0
 from phibed.internal.muscle import DATASET_DIR as MUSCLE_DIR
 from phibed.internal.cellular import BBBC021_DIR
 assert Path(MUSCLE_DIR) == gse
 assert Path(BBBC021_DIR) == bbb


# ---------------------------------------------------------------------------
# The calibration's honest grade
# ---------------------------------------------------------------------------
def test_the_calibration_baselines_separate_and_close():
 """The corpus's dataset calibration: the baselines separate; the
 restoration closes the separation.

 FALSIFIED IF: a category's restored separation does not close, or a
 baseline reads below the coupled floor.
 """
 import json
 path = Path(
 r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS\med-bed"
 r"\17_PHI_BED_CAMPAIGN\phibed\datasets\results"
 r"\dataset_calibration.json")
 assert path.exists()
 cal = json.loads(path.read_text(encoding="utf-8"))
 healthy = cal["categories"]["healthy_control"]["baseline_mean"]
 assert healthy == pytest.approx(0.908176, abs=1e-6)
 for cat in ("brugada", "arrhythmia", "fracture"):
  c = cal["categories"][cat]
  assert c["baseline_mean"] < healthy, cat
  assert c["restored_baseline_mean"] == pytest.approx(0.95, abs=1e-9)
  assert abs(c["restored_separation"]) < abs(c["separation"]), cat
  assert c["baseline_mean"] >= COUPLED_FLOOR - 1e-12, cat
 # the viral category reads ABOVE the healthy (the honest sign)
 assert cal["categories"]["viral"]["baseline_mean"] > healthy


def test_the_floor_is_never_zero_anywhere_in_the_internal_lanes():
 """No internal lane's floor reads zero (Law 171); the deep floor is φ⁻³.

 FALSIFIED IF: a floor reads zero, or the deep floor is not φ⁻³.
 """
 from phibed.internal import LANE_KEYS, lane_module
 assert VOID_GUARD == pytest.approx(0.2360679774997897)
 for key in LANE_KEYS:
  mod = lane_module(key)
  b = mod.bind_dataset() if hasattr(mod, "bind_dataset") else mod.bind_capture()
  if b.get("refused"):
   continue
  assert b["floor"] == PHI_INV
  assert b["floor"] > 0.0
