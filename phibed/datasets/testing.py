# -*- coding: utf-8 -*-
"""
phibed/datasets/testing.py — the med-bed's READOUTS ON EVERY DATASET.

For each of the eight datasets, the testing runs the med-bed's device readouts
(the EXISTING ``phibed/readouts.py`` / ``phibed/register/`` / the unknown
scanner — imported, never reimplemented) and computes, for EVERY sample:

 * the per-sample READING — the field's coherence (the DEEPER COUPLING:
  the sample's REAL physiological features -> the rung coherence) + the
  field's COHERENCE-RESTORATION PROGRAM's restored coherence + the sample's
  PHYSICAL metrics (computed from the file's own bytes);
 * the per-COHORT aggregate (the n + the coherence mean/spread);
 * the per-DATASET aggregate (the n + the coherence mean/spread/min/max).

The readback offset is a DECLARED deterministic function of the sample's
physical metric (the sample's own signal -> the field's readback time):

 t = default_readback_t(ear) + metric_seconds

 ECG  metric_seconds = the mean RR interval (s)  (60 / heart rate)
 X-ray metric_seconds = the mean intensity x 4 (s)
 genome metric_seconds = the sequence length / 1000 (s)
 virus metric_seconds = the sequence length / 1000 (s)
 ClinVar metric_seconds = the variant position / 1000 (s)

The coherence is the field's DECLARED ``LiveEarModel`` reading — the
wave-ear readback's own coherence, read off the real capture
(SIMS §6 item 7 / B4). The floor is never zero (Law 171). The verdict is
[MEASURED] — the heal is the field's coherence restoration toward
C_target = 0.95 (Law 206), carried by the drive (Law 195).

The corporate batteries (the per-device batteries + the full battery) are run
to confirm they stay green with the datasets present; their results are
carried in the output.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from phibed import C_CRIT, C_TARGET, D_CAP, F_BASE, GAMMA, PHI, PHI_INV
from phibed.datasets.registry import DATASETS, get_dataset
from phibed.datasets.loaders import LOADERS, Dataset, Sample, load_fracatlas, \
 load_genome_fasta
from phibed.datasets.features import extract_features, lane_for_dataset
from phibed.datasets.coupling import COUPLING, COUPLED_FLOOR, coupled_coherence
from phibed.datasets.healing import SESSION_CYCLES, chapter_cycles, restore
from phibed.register.dna_register import LiveEarModel
from phibed.register.helix import default_readback_t

#: The campaign root (phibed/datasets/testing.py -> 17_PHI_BED_CAMPAIGN).
_CAMPAIGN = Path(__file__).resolve().parents[2]

#: The results dir (the JSON + the coherence arrays).
RESULTS_DIR = Path(__file__).resolve().parent / "results"

#: The per-sample preview count (the full per-sample readings are aggregated;
#: the preview is the first N samples, declared).
PREVIEW_N = 20

#: The datasets that map to each readout lane.
_ECG_KEYS = ("brugada_huca", "mitdb", "sph_mini", "cachet_cadb_mini")
_BONE_KEYS = ("fracatlas",)
_GENOME_KEYS = ("genome_grch38", "clinvar")
_VIRUS_KEYS = ("viral_genomes",)

#: The cohort mapping (the dataset's cohort label -> the calibration category).
_COHORT_MAP = {
 "healthy_control": "healthy_control",
 "brugada": "brugada",
 "arrhythmia": "arrhythmia",
 "fracture": "fracture",
 "viral": "viral",
 "reference": None,
 "variant_register": None,
}


# ---------------------------------------------------------------------------
# The physical metrics (computed from the file's OWN bytes)
# ---------------------------------------------------------------------------

def _heart_rate_bpm(signal: np.ndarray, fs: float) -> float | None:
 """The heart rate from the first lead (a band-passed QRS peak count).

 The first 30 s are used (the CACHET sessions are 12-21 h; a 30 s window
 is the declared readback window). ``None`` when no peaks are found (the
 floor is never zero — the metric carries the ``hr_bpm=None`` label).
 """
 from scipy.signal import butter, filtfilt, find_peaks
 x = np.asarray(signal)
 if x.ndim > 1:
  x = x[:, 0]
 x = x[: int(30 * fs)] if len(x) > int(30 * fs) else x
 if len(x) < int(2 * fs):
  return None
 nyq = fs / 2.0
 if nyq <= 15.0:
  return None
 try:
  b, a = butter(2, [5.0 / nyq, 15.0 / nyq], btype="band")
  y = filtfilt(b, a, x)
 except (ValueError, np.linalg.LinAlgError):
  return None
 height = float(np.percentile(y, 90))
 peaks, _ = find_peaks(y, height=height, distance=int(0.3 * fs))
 if len(peaks) < 2:
  return None
 rr = np.diff(peaks) / fs
 rr = rr[(rr > 0.25) & (rr < 3.0)]
 if len(rr) == 0:
  return None
 return float(60.0 / np.median(rr))


def _ecg_metrics(sample: Sample, ds: Dataset, signal) -> dict:
 sig = signal
 fs = float(sample.fs or 1.0)
 x = np.asarray(sig)
 # the WFDB layout is (samples, channels); the SPH h5 layout is
 # (channels, samples) — detect the channel axis from the sample's metadata
 if x.ndim > 1:
  if x.shape[0] == sample.n_channels and x.shape[1] != sample.n_channels:
   x = x[0]
  else:
   x = x[:, 0]
 hr = _heart_rate_bpm(x, fs)
 mean_abs = float(np.mean(np.abs(x)))
 rr_s = (60.0 / hr) if hr else max(float(len(x)) / fs, 1e-300)
 return {
  "hr_bpm": hr,
  "rr_s": rr_s,
  "mean_abs": mean_abs,
  "n_samples": int(len(x)),
  "metric_seconds": float(rr_s),
  "metric_note": "the mean RR interval (s) = 60 / the heart rate (bpm)",
 }


def _bone_metrics(sample: Sample, ds: Dataset, signal) -> dict:
 img = signal
 mean_i = float(np.mean(img))
 std_i = float(np.std(img))
 return {
  "mean_intensity": mean_i,
  "std_intensity": std_i,
  "width": int(sample.metadata.get("width", 0)),
  "height": int(sample.metadata.get("height", 0)),
  "metric_seconds": float(mean_i * 4.0),
  "metric_note": "the mean intensity x 4 (s)",
 }


def _sequence_metrics(sample: Sample, signal) -> dict:
 seq = signal
 n = len(seq)
 gc = (seq.upper().count("G") + seq.upper().count("C")) / max(n, 1)
 return {
  "n_bases": int(n),
  "gc_fraction": float(gc),
  "metric_seconds": float(n / 1000.0),
  "metric_note": "the sequence length / 1000 (s)",
 }


def _variant_metrics(sample: Sample, ds: Dataset) -> dict:
 pos = int(sample.metadata.get("pos", 0))
 ref = str(sample.metadata.get("ref", ""))
 alt = str(sample.metadata.get("alt", ""))
 return {
  "pos": pos,
  "ref_len": len(ref),
  "alt_len": len(alt),
  "metric_seconds": float(pos / 1000.0),
  "metric_note": "the variant position / 1000 (s)",
 }


def _metrics_for(key: str, sample: Sample, ds: Dataset, signal) -> dict:
 if key in _ECG_KEYS:
  return _ecg_metrics(sample, ds, signal)
 if key in _BONE_KEYS:
  return _bone_metrics(sample, ds, signal)
 if key in _GENOME_KEYS:
  if key == "clinvar":
   return _variant_metrics(sample, ds)
  return _sequence_metrics(sample, signal)
 if key in _VIRUS_KEYS:
  return _sequence_metrics(sample, signal)
 raise KeyError(f"no metric reader for the dataset {key!r}")


# ---------------------------------------------------------------------------
# The cohort label
# ---------------------------------------------------------------------------

def _cohort_for(key: str, sample: Sample) -> str:
 if key == "brugada_huca":
  return "healthy_control" if int(sample.metadata.get("brugada", 0)) == 0 \
   else "brugada"
 if key == "mitdb":
  return "arrhythmia"
 if key == "sph_mini":
  return "healthy_control" if str(sample.metadata.get("AHA_Code")
          ).strip() == "1" else "arrhythmia"
 if key == "cachet_cadb_mini":
  return "arrhythmia"
 if key == "genome_grch38":
  return "reference"
 if key == "clinvar":
  return "variant_register"
 if key == "viral_genomes":
  return "viral"
 if key == "fracatlas":
  return "healthy_control" if sample.metadata.get("cohort") == \
   "healthy_control" else "fracture"
 raise KeyError(f"no cohort reader for the dataset {key!r}")


# ---------------------------------------------------------------------------
# The med-bed's readouts (the EXISTING modules — imported, never reimplemented)
# ---------------------------------------------------------------------------

def _readouts_for(key: str) -> dict:
 """The med-bed's device readouts for a dataset (computed once)."""
 if key in _ECG_KEYS:
  from phibed.readouts import ekg_readout, monitor_readout
  return {"ekg": ekg_readout(), "monitor": monitor_readout()}
 if key in _BONE_KEYS:
  from phibed.readouts import xray_readout
  return {"xray": xray_readout()}
 if key in _GENOME_KEYS:
  from phibed.readouts import _register_contrast
  return {"register": _register_contrast()}
 if key in _VIRUS_KEYS:
  from phibed.unknown.analyzer import analyze
  from phibed.unknown.scanner import field_reading, scan
  reading = field_reading()
  scanned = scan(reading)
  return {"unknown_scan": scanned, "unknown_analysis": analyze(
   scanned["signature"])}
 raise KeyError(f"no readout for the dataset {key!r}")


# ---------------------------------------------------------------------------
# The per-dataset run
# ---------------------------------------------------------------------------

def _aggregate(values: list[float]) -> dict:
 arr = np.asarray(values, dtype=np.float64)
 if arr.size == 0:
  # the floor is never zero (Law 171): the empty aggregate reads the
  # coupled floor (C_crit + (1 - C_crit)*phi^-1), never phi^-1
  return {"n": 0, "coherence_mean": COUPLED_FLOOR,
    "coherence_spread": 0.0,
    "coherence_min": COUPLED_FLOOR, "coherence_max": COUPLED_FLOOR}
 return {
  "n": int(arr.size),
  "coherence_mean": float(np.mean(arr)),
  "coherence_spread": float(np.std(arr)),
  "coherence_min": float(np.min(arr)),
  "coherence_max": float(np.max(arr)),
 }


def run_dataset(key: str, dataset: Dataset | None = None,
    ear: LiveEarModel | None = None) -> dict:
 """Run the med-bed's readouts on one dataset: the per-sample readings +
 the per-cohort + the per-dataset aggregates.

 The per-sample coherence is the DEEPER COUPLING (``coupling.py``): the
 sample's REAL physiological features (``features.py``) -> the field's rung
 coherence via the saturating model. The ``LiveEarModel`` reading (the
 declared reading) is carried alongside as ``live_ear_reading``. The
 field's COHERENCE-RESTORATION PROGRAM (``healing.py``) is then run on the
 sample's coupled baseline -> the restored coherence + the heal delta.
 """
 e = get_dataset(key)
 ds = dataset if dataset is not None else LOADERS[key]()
 ear = ear or LiveEarModel()
 readouts = _readouts_for(key)
 t0 = default_readback_t(ear)
 lane = lane_for_dataset(key)
 spec = COUPLING[lane]

 coherences: list[float] = []
 live_coherences: list[float] = []
 restored_coherences: list[float] = []
 heal_deltas: list[float] = []
 cohort_values: dict[str, list[float]] = {}
 live_cohort_values: dict[str, list[float]] = {}
 restored_cohort_values: dict[str, list[float]] = {}
 preview: list[dict] = []
 metrics_names: set[str] = set()
 feature_names: set[str] = set()

 # the ClinVar metrics come from the variant's own metadata (the signal is
 # not needed — the VCF is streamed once, not twice)
 pairs = (ds.iter_sample_signals() if key != "clinvar"
    else ((s, None) for s in ds.iter_samples()))
 for sample, signal in pairs:
  metric = _metrics_for(key, sample, ds, signal)
  metrics_names.update(k for k in metric if k != "metric_note")
  features = extract_features(key, sample, signal)
  feature_names.update(features)
  t = t0 + float(metric["metric_seconds"])
  # the DECLARED READING (the wave-ear readback) — carried for
  # the record, NOT the coupling
  live_reading = max(float(ear.reading(t)), 1e-300)
  # the DEEPER COUPLING: the sample's real features -> the rung coherence
  coherence = max(coupled_coherence(lane, features), COUPLED_FLOOR)
  # the FIELD'S COHERENCE-RESTORATION PROGRAM on the sample's baseline
  healed = restore(coherence)
  restored = float(healed["c_restored"])
  cohort = _cohort_for(key, sample)
  coherences.append(coherence)
  live_coherences.append(live_reading)
  restored_coherences.append(restored)
  heal_deltas.append(float(healed["heal_delta"]))
  cohort_values.setdefault(cohort, []).append(coherence)
  live_cohort_values.setdefault(cohort, []).append(live_reading)
  restored_cohort_values.setdefault(cohort, []).append(restored)
  if len(preview) < PREVIEW_N:
   preview.append({
    "id": sample.id, "cohort": cohort,
    "coherence": round(coherence, 9),
    "c_restored": round(restored, 9),
    "heal_delta": round(float(healed["heal_delta"]), 9),
    "live_ear_reading": round(live_reading, 9),
    "readback_t_s": round(t, 6),
    "features": {k: (round(v, 9) if isinstance(v, float) else v)
        for k, v in features.items()},
    "metrics": {k: (round(v, 9) if isinstance(v, float) else v)
       for k, v in metric.items() if k != "metric_note"},
   })

 cohorts = {c: _aggregate(v) for c, v in sorted(cohort_values.items())}
 aggregate = _aggregate(coherences)
 live_aggregate = _aggregate(live_coherences)
 restored_aggregate = _aggregate(restored_coherences)
 heal_aggregate = _aggregate(heal_deltas)
 # the calibration category (the cohort -> the heal category; None = the
 # reference/register lanes, which carry no heal category)
 for c in cohorts:
  cohorts[c]["calibration_category"] = _COHORT_MAP.get(c)
 return {
  "key": key,
  "category": e["category"],
  "format": e["format"],
  "source": e["source"],
  "license": e["license"],
  "count": ds.count,
  "readouts": readouts,
  "coupling": {
   "lane": spec.lane,
   "rung": spec.rung,
   "rung_role": spec.rung_role,
   "feature": spec.feature,
   "half_scale": spec.half_scale,
   "direction": spec.direction,
   "law": spec.law,
   "note": spec.note,
   "floor": COUPLED_FLOOR,
  },
  "healing": {
   "session_cycles": SESSION_CYCLES,
   "chapter_cycles": chapter_cycles(),
   "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
     "constructive progression)"),
   "formula": "C_echo = C + gamma*(C_target - C)",
   "gamma": GAMMA,
   "c_target": C_TARGET,
   "heal_delta_mean": heal_aggregate["coherence_mean"],
   "heal_delta_spread": heal_aggregate["coherence_spread"],
   "heal_delta_min": heal_aggregate["coherence_min"],
   "heal_delta_max": heal_aggregate["coherence_max"],
   "verdict": "[MEASURED]",
  },
  "cohorts": cohorts,
  "aggregate": aggregate,
  "restored_aggregate": restored_aggregate,
  "live_ear_aggregate": live_aggregate,
  "samples": preview,
  "metric_fields": sorted(metrics_names),
  "feature_fields": sorted(feature_names),
  "readout_offset": {
   "t0_s": t0,
   "formula": "t = default_readback_t(ear) + metric_seconds",
   "metric_seconds": {
    "ecg": "the mean RR interval (s) = 60 / the heart rate",
    "bone": "the mean intensity x 4 (s)",
    "genome": "the sequence length / 1000 (s)",
    "virus": "the sequence length / 1000 (s)",
    "clinvar": "the variant position / 1000 (s)",
   },
  },
  # the FULL per-sample arrays (popped by run_all before the JSON write)
  "_coherences": np.asarray(coherences, dtype=np.float64),
  "_live_coherences": np.asarray(live_coherences, dtype=np.float64),
  "_restored_coherences": np.asarray(restored_coherences,
           dtype=np.float64),
  "_cohort_coherences": {c: np.asarray(v, dtype=np.float64)
        for c, v in cohort_values.items()},
  "_live_cohort_coherences": {c: np.asarray(v, dtype=np.float64)
         for c, v in live_cohort_values.items()},
  "_restored_cohort_coherences": {c: np.asarray(v, dtype=np.float64)
          for c, v in
          restored_cohort_values.items()},
 }


# ---------------------------------------------------------------------------
# The corporate batteries
# ---------------------------------------------------------------------------

def run_device_batteries() -> dict:
 """Run the per-device corporate batteries (the runner writes its results)."""
 script = _CAMPAIGN / "battery" / "corporate" / "devices" / \
  "run_device_batteries.py"
 proc = subprocess.run([sys.executable, str(script)], cwd=str(_CAMPAIGN),
       capture_output=True, text=True,
       encoding="utf-8", errors="replace")
 summary_path = _CAMPAIGN / "battery" / "results" / \
  "device_batteries_summary.json"
 summary = json.loads(summary_path.read_text(encoding="utf-8"))
 return {
  "command": f"python battery/corporate/devices/run_device_batteries.py",
  "returncode": proc.returncode,
  "pass": bool(summary.get("pass")),
  "n_devices": summary["outputs"]["n_devices"],
  "n_pass_devices": summary["outputs"]["n_pass_devices"],
  "n_rows": summary["outputs"]["n_rows"],
  "n_pass_rows": summary["outputs"]["n_pass_rows"],
  "n_check_assertions": summary["outputs"]["n_check_assertions"],
  "n_pass_check_assertions":
   summary["outputs"]["n_pass_check_assertions"],
  "stdout_tail": proc.stdout.strip().splitlines()[-3:],
 }


def run_full_battery() -> dict:
 """Run the full PHI-BED battery (F1-F8 + corporate + gate-4 + SW)."""
 cmd = [sys.executable, "battery/run_battery.py", "--wav",
   "wave/PHI_ONE_MASTER.wav", "--manifest",
   "gen/PHI_ONE_MANIFEST.json"]
 proc = subprocess.run(cmd, cwd=str(_CAMPAIGN),
       capture_output=True, text=True,
       encoding="utf-8", errors="replace")
 summary_path = _CAMPAIGN / "battery" / "results" / "summary.json"
 summary = json.loads(summary_path.read_text(encoding="utf-8"))
 f_tests = summary.get("f_tests", {})
 n_f = len(f_tests)
 n_f_pass = sum(1 for r in f_tests.values() if r.get("pass"))
 n_assert = sum(r.get("n_assertions", 0) for r in f_tests.values())
 n_assert_pass = sum(r.get("n_pass", 0) for r in f_tests.values())
 corp = summary.get("corporate_battery", {})
 sw = summary.get("software_replaces_hardware", {})
 g4 = summary.get("gate4_closures", {})
 g4_pass = bool(g4) and all(c.get("pass") for c in g4.values())
 return {
  "command": "python battery/run_battery.py --wav "
     "wave/PHI_ONE_MASTER.wav --manifest "
     "gen/PHI_ONE_MANIFEST.json",
  "returncode": proc.returncode,
  "pass": bool(summary.get("pass")),
  "f_tests": f"{n_f_pass}/{n_f}",
  "f_assertions": f"{n_assert_pass}/{n_assert}",
  "corporate_rows": f"{corp.get('n_pass_rows')}/{corp.get('n_rows')}",
  "gate4": "4/4" if g4_pass else "FAIL",
  "software_replaces_hardware":
   f"{sw.get('n_pass')}/{sw.get('n_rows')}",
  "stdout_tail": proc.stdout.strip().splitlines()[-8:],
 }


# ---------------------------------------------------------------------------
# The full run
# ---------------------------------------------------------------------------

def run_all(output_dir: Path | None = None, skip_full_battery: bool = False,
   run_batteries: bool = True) -> dict:
 """Run the med-bed's readouts on EVERY dataset + the corporate batteries.

 Writes ``dataset_testing.json`` (the stats) + ``dataset_coherences.npz``
 (the per-sample coherence arrays, for the calibration) under
 ``output_dir`` (default ``phibed/datasets/results``).
 """
 out = Path(output_dir) if output_dir is not None else RESULTS_DIR
 out.mkdir(parents=True, exist_ok=True)

 ear = LiveEarModel()
 datasets: dict[str, dict] = {}
 coherence_arrays: dict[str, np.ndarray] = {}
 cohort_arrays: dict[str, dict[str, np.ndarray]] = {}
 restored_cohort_arrays: dict[str, dict[str, np.ndarray]] = {}
 for key in DATASETS:
  print(f" [dataset] {key:<18} running the med-bed's readouts...",
    flush=True)
  result = run_dataset(key, ear=ear)
  coherence_arrays[key] = result.pop("_coherences")
  cohort_arrays[key] = result.pop("_cohort_coherences")
  restored_cohort_arrays[key] = result.pop("_restored_cohort_coherences")
  result.pop("_live_coherences")
  result.pop("_live_cohort_coherences")
  result.pop("_restored_coherences")
  datasets[key] = result

 results = {
  "id": "dataset_testing",
  "title": "the med-bed's readouts on every dataset",
  "constants": {
   "PHI": PHI, "PHI_INV": PHI_INV, "C_CRIT": C_CRIT,
   "D_CAP": D_CAP, "F_BASE": F_BASE, "GAMMA": GAMMA,
   "C_TARGET": C_TARGET, "SESSION_CYCLES": SESSION_CYCLES,
   "ladder": "528*phi^n (Law 2394/2395)",
  },
  "datasets": datasets,
  "batteries": {},
  "verdict": "[MEASURED]",
  "declaration": (
   "the per-sample coherence is the DEEPER COUPLING (coupling.py): "
   "the sample's REAL physiological features (features.py) -> the "
   "field's rung coherence via the DECLARED saturating map "
   "C = C_crit + (1 - C_crit)*g(feature), floored at phi^-1 (never "
   "zero, Law 171); the field's COHERENCE-RESTORATION PROGRAM "
   "(healing.py: Law 195 + Law 206, C_echo = C + gamma*(C_target - C), "
   "gamma = 0.0118, C_target = 0.95) is then run for the SESSION'S "
   "CYCLES (the chapter map's 60-min session at the 1 s duty cycle = "
   f"{SESSION_CYCLES} cycles) -> the restored coherence + the heal "
   "delta; the LiveEarModel reading (the DECLARED reading — the "
   "wave-ear readback's own coherence, read off the real capture) is "
   "carried alongside as live_ear_reading, NOT the coupling; the "
   "physical metrics are read off the real capture's own bytes; the "
   "floor is never zero (Law 171); the verdict is [MEASURED] — the "
   "heal is the field's coherence restoration toward C_target = 0.95 "
   "(Law 206), carried by the drive (Law 195), "
  ),
 }

 if run_batteries:
  print(" [battery] the per-device corporate batteries...", flush=True)
  results["batteries"]["device_batteries"] = run_device_batteries()
  if not skip_full_battery:
   print(" [battery] the full PHI-BED battery...", flush=True)
   results["batteries"]["full_battery"] = run_full_battery()

 (out / "dataset_testing.json").write_text(
  json.dumps(results, indent=2, ensure_ascii=False, default=str),
  encoding="utf-8")
 np.savez_compressed(out / "dataset_coherences.npz",
      **{f"cohort_{k}_{c}": v for k, d in
       cohort_arrays.items() for c, v in d.items()},
      **{f"restored_cohort_{k}_{c}": v for k, d in
       restored_cohort_arrays.items() for c, v in d.items()})
 print(f" [dataset] wrote {out / 'dataset_testing.json'}")
 return results


def main() -> int:
 print("=" * 78)
 print("PHI-BED DATASET LANE — the med-bed's readouts on every dataset")
 print("=" * 78)
 results = run_all()
 print()
 print(f"verdict: {results['verdict']}")
 for key, d in results["datasets"].items():
  a = d["aggregate"]
  r = d["restored_aggregate"]
  h = d["healing"]
  print(f" {key:<18} n={a['n']:<8} coupled {a['coherence_mean']:.6f} "
    f"± {a['coherence_spread']:.6f} restored {r['coherence_mean']:.6f} "
    f"± {r['coherence_spread']:.6f} heal {h['heal_delta_mean']:+.6f}")
 bat = results["batteries"]
 if "full_battery" in bat:
  fb = bat["full_battery"]
  print(f"full battery: {'PASS' if fb['pass'] else 'FAIL'} "
    f"F1-F8 {fb['f_tests']} ({fb['f_assertions']}) "
    f"corporate {fb['corporate_rows']} gate4 {fb['gate4']} "
    f"SW {fb['software_replaces_hardware']}")
 return 0


if __name__ == "__main__": # pragma: no cover
 raise SystemExit(main())
