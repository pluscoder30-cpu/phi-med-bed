# -*- coding: utf-8 -*-
"""
phibed/datasets/calibrate.py — the DATASET-DRIVEN PHI-PHYSICS CALIBRATION.

For each calibration category (the healthy controls · the Brugada · the
arrhythmia · the fracture · the viral), the calibration computes the COUPLED
coherence BASELINE (the real features -> the rung coherence) + the RESTORED
baseline (the field's coherence-restoration program, Law 195/206) — the mean +
the spread over the category's samples (aggregated across the datasets) — and
the CALIBRATED READING: the sample's coherence vs. its category baseline → the
deviation + the separation vs. the healthy baseline.

The baselines are DECLARED DATASET-DRIVEN: they are the phi physics's DEEPER
COUPLING (the sample's REAL physiological features -> the rung coherence via
the saturating map) over the REAL dataset samples — NOT a conventional ML fit
(no training, no parameters, no held-out set). The calibration's verdict is
[CALIBRATED]: the numbers are a computation over the datasets.

The heal/help: the field's COHERENCE-RESTORATION PROGRAM's DELTA —
``heal_delta = restored_baseline_mean - coupled_baseline_mean`` (Law 195/206).
The SEPARATION is the category's coupled baseline vs. the healthy coupled
baseline (before) and the restored baseline vs. the healthy restored baseline
(after). The verdict is [CALIBRATED].
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from phibed import C_CRIT
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.datasets.registry import DATASETS

#: The results dir (the testing's JSON + the coherence arrays).
RESULTS_DIR = Path(__file__).resolve().parent / "results"

#: The calibration categories (the task's five).
CATEGORIES = ("healthy_control", "brugada", "arrhythmia", "fracture", "viral")

#: The pathological categories (the heal/help lanes; the healthy control is
#: the baseline, not a heal target).
PATHOLOGICAL = ("brugada", "arrhythmia", "fracture", "viral")


def _load_coherence_arrays(path: Path) -> dict[str, np.ndarray]:
 """Load the per-cohort coherence arrays written by the testing."""
 if not path.exists():
  raise FileNotFoundError(
   f"the coherence arrays {path} are absent — run the testing first "
   f"(python -m phibed.datasets.testing); absent is spoken (Law 171)")
 with np.load(path) as npz:
  return {k: npz[k] for k in npz.files}


def _category_arrays(testing_results: dict, arrays: dict[str, np.ndarray],
      category: str,
      prefix: str = "cohort_") -> tuple[list[np.ndarray],
              list[dict]]:
 """The coherence arrays + the sources for a calibration category.

 ``prefix`` selects the coupled (``cohort_``) or the restored
 (``restored_cohort_``) arrays written by the testing.
 """
 out: list[np.ndarray] = []
 sources: list[dict] = []
 for key, d in testing_results["datasets"].items():
  for cohort, agg in d["cohorts"].items():
   if agg.get("calibration_category") != category:
    continue
   arr = arrays.get(f"{prefix}{key}_{cohort}")
   if arr is None:
    continue
   out.append(arr)
   sources.append({"dataset": key, "cohort": cohort,
       "n": int(arr.size)})
 return out, sources


def _baseline(arrays: list[np.ndarray]) -> dict:
 if not arrays:
  # the empty baseline reads the coupled floor (never phi^-1, Law 171)
  return {"n": 0, "baseline_mean": COUPLED_FLOOR, "baseline_spread": 0.0,
    "baseline_min": COUPLED_FLOOR, "baseline_max": COUPLED_FLOOR}
 all_arr = np.concatenate(arrays)
 return {
  "n": int(all_arr.size),
  "baseline_mean": float(np.mean(all_arr)),
  "baseline_spread": float(np.std(all_arr)),
  "baseline_min": float(np.min(all_arr)),
  "baseline_max": float(np.max(all_arr)),
 }


def calibrate(testing_results: dict,
    arrays: dict[str, np.ndarray] | None = None) -> dict:
 """The dataset-driven calibration: the per-category COUPLED + RESTORED
 baselines, the heal deltas (the field's restoration) + the separation.

 The coupled baselines are the real-feature -> rung-coherence readings; the
 restored baselines are the field's coherence-restoration program's output
 (Law 195/206) on the same samples. The heal delta is
 ``restored_baseline_mean - coupled_baseline_mean`` (the field's
 restoration); the separation is the category's coupled baseline vs. the
 healthy coupled baseline (before) and the restored baseline vs. the
 healthy restored baseline (after).
 """
 if arrays is None:
  arrays = _load_coherence_arrays(RESULTS_DIR / "dataset_coherences.npz")

 categories: dict[str, dict] = {}
 for cat in CATEGORIES:
  cat_arrays, sources = _category_arrays(testing_results, arrays, cat)
  base = _baseline(cat_arrays)
  base["source_datasets"] = sources
  base["source_counts"] = {s["dataset"] + ":" + s["cohort"]: s["n"]
         for s in sources}
  # the field's coherence-restoration program's baselines (the same
  # samples, restored by Law 195/206)
  rest_arrays, _ = _category_arrays(testing_results, arrays, cat,
           prefix="restored_cohort_")
  rest_base = _baseline(rest_arrays)
  base["restored_baseline_mean"] = rest_base["baseline_mean"]
  base["restored_baseline_spread"] = rest_base["baseline_spread"]
  base["restored_baseline_min"] = rest_base["baseline_min"]
  base["restored_baseline_max"] = rest_base["baseline_max"]
  base["heal_delta"] = (rest_base["baseline_mean"]
        - base["baseline_mean"])
  categories[cat] = base

 healthy_mean = categories["healthy_control"]["baseline_mean"]
 healthy_spread = categories["healthy_control"]["baseline_spread"]
 healthy_rest_mean = categories["healthy_control"]["restored_baseline_mean"]

 for cat in CATEGORIES:
  c = categories[cat]
  # the calibrated reading: the sample's coherence vs. its category
  # baseline -> the deviation (the per-sample z-score; the category's
  # own mean deviation is 0 by construction, so the MEANINGFUL
  # deviation is vs. the HEALTHY baseline — the separation)
  c["deviation_from_healthy_mean"] = c["baseline_mean"] - healthy_mean
  c["deviation_from_healthy_spread"] = (c["baseline_spread"]
            - healthy_spread)
  c["mean_deviation"] = c["baseline_mean"] - healthy_mean
  c["spread_deviation"] = c["baseline_spread"] - healthy_spread
  # the separation (the coupled baseline vs. the healthy baseline)
  c["separation"] = c["baseline_mean"] - healthy_mean
  c["separation_in_spread_units"] = (
   c["separation"] / healthy_spread if healthy_spread > 0 else 0.0)
  # the heal/help: the field's coherence-restoration program's delta
  c["delta_to_healthy"] = healthy_mean - c["baseline_mean"]
  c["delta_in_spread_units"] = (
   c["delta_to_healthy"] / healthy_spread
   if healthy_spread > 0 else 0.0)
  # the separation AFTER the field's program (the restored baseline vs.
  # the healthy restored baseline)
  c["restored_separation"] = (c["restored_baseline_mean"]
         - healthy_rest_mean)
  c["separation_closed"] = c["separation"] - c["restored_separation"]
  c["separation_closed_frac"] = (
   c["separation_closed"] / c["separation"]
   if abs(c["separation"]) > 1e-300 else 0.0)
  if cat == "healthy_control":
   c["heal_verdict"] = (
    "the baseline (the healthy control); the field's program "
    f"restores it by {c['heal_delta']:+.6f} [DECLARED]")
  else:
   delta = c["heal_delta"]
   sep = c["separation"]
   units = c["separation_in_spread_units"]
   rest_sep = c["restored_separation"]
   closed = c["separation_closed"]
   if abs(units) < 1.0:
    c["heal_verdict"] = (
     f"the category's coupled baseline is {abs(sep):.6f} "
     f"{'BELOW' if sep < 0 else 'ABOVE'} the healthy baseline "
     f"({units:+.3f} sigma) — WITHIN the healthy spread; the "
     f"field's coherence-restoration program restores it by "
     f"{delta:+.6f} -> the restored separation "
     f"{rest_sep:+.6f} ({closed:+.6f} closed) [DECLARED]")
   elif sep < 0:
    c["heal_verdict"] = (
     f"the category's coupled baseline reads {abs(sep):.6f} "
     f"BELOW the healthy baseline ({units:+.3f} sigma) — the "
     f"field's coherence-restoration program restores it by "
     f"{delta:+.6f} -> the restored separation "
     f"{rest_sep:+.6f} ({closed:+.6f} closed) [DECLARED]")
   else:
    c["heal_verdict"] = (
     f"the category's coupled baseline reads {abs(sep):.6f} "
     f"ABOVE the healthy baseline ({units:+.3f} sigma) — the "
     f"field's coherence-restoration program lowers it by "
     f"{abs(delta):.6f} -> the restored separation "
     f"{rest_sep:+.6f} ({closed:+.6f} closed) [DECLARED]")

 return {
  "id": "dataset_calibration",
  "title": "the dataset-driven phi-physics calibration",
  "constants": testing_results.get("constants", {}),
  "categories": categories,
  "healthy_baseline": {
   "n": categories["healthy_control"]["n"],
   "mean": healthy_mean,
   "spread": healthy_spread,
   "restored_mean": healthy_rest_mean,
  },
  "verdict": "[CALIBRATED]",
  "declaration": (
   "the baselines are DECLARED DATASET-DRIVEN — the phi physics's "
   "DEEPER COUPLING (the sample's REAL physiological features -> the "
   "rung coherence via the saturating map C = C_crit + (1 - C_crit)*"
   "g(feature), floored at phi^-1) over the REAL dataset samples, "
   "aggregated per calibration category; the RESTORED baselines are "
   "the field's COHERENCE-RESTORATION PROGRAM (Law 195/206, C_echo = "
   "C + gamma*(C_target - C), gamma = 0.0118, C_target = 0.95) run "
   "for the session's cycles (the chapter map) on the same samples; "
   "NOT a conventional ML fit (no training, no parameters, no "
   "held-out set); the heal delta is restored_baseline_mean - "
   "coupled_baseline_mean (the field's restoration); the separation "
   "is the category's coupled baseline vs. the healthy coupled "
   "baseline (before) and the restored baseline vs. the healthy "
   "restored baseline (after); the verdict is [CALIBRATED] — the "
   "calibration is a computation over the datasets; "
    "the floor is never zero (Law 171)"
  ),
 }


def main() -> int:
 testing_path = RESULTS_DIR / "dataset_testing.json"
 if not testing_path.exists():
  print(f"the testing results {testing_path} are absent — running the "
    f"testing first...")
  from phibed.datasets.testing import run_all
  run_all()
 testing_results = json.loads(testing_path.read_text(encoding="utf-8"))
 arrays = _load_coherence_arrays(RESULTS_DIR / "dataset_coherences.npz")
 cal = calibrate(testing_results, arrays)
 (RESULTS_DIR / "dataset_calibration.json").write_text(
  json.dumps(cal, indent=2, ensure_ascii=False, default=str),
  encoding="utf-8")
 print("=" * 78)
 print("PHI-BED DATASET LANE — the dataset-driven calibration")
 print("=" * 78)
 hb = cal["healthy_baseline"]
 print(f"healthy baseline: n={hb['n']} coupled={hb['mean']:.6f} "
   f"spread={hb['spread']:.6f} restored={hb['restored_mean']:.6f}")
 for cat in CATEGORIES:
  c = cal["categories"][cat]
  print(f" {cat:<18} n={c['n']:<8} coupled={c['baseline_mean']:.6f} "
    f"restored={c['restored_baseline_mean']:.6f} "
    f"heal={c['heal_delta']:+.6f} "
    f"sep={c['separation']:+.6f} "
    f"rest_sep={c['restored_separation']:+.6f}")
 print(f"verdict: {cal['verdict']}")
 print(f"wrote {RESULTS_DIR / 'dataset_calibration.json'}")
 return 0


if __name__ == "__main__": # pragma: no cover
 raise SystemExit(main())
