# -*- coding: utf-8 -*-
"""
phibed/datasets/features.py — the DATASET FEATURE EXTRACTORS (Task O.1).

The DEEPER COUPLING's first half: the dataset's REAL physiological features,
computed from the files' OWN bytes (never synthesized, never cached). Each
extractor returns a dict of named features; the coupling (``coupling.py``) maps
the lane's primary feature to the field's rung coherence.

 ECG  the RR intervals -> the HRV (the RMSSD / the SDNN / the pNN50),
   the heart rate, the rhythm regularity (the CV of the RR), the QRS
   width (the peak width at half prominence). The scipy/wfdb.
 genome the sequence's length, the GC fraction, the ACGT (non-N) fraction,
   the GC at the 3rd codon position (the codon-usage bias).
 VCF  the variant's position, the REF/ALT lengths, the ClinVar CLNSIG +
   its DECLARED pathogenicity score.
 X-ray the intensity (the mean/std), the bone density (the top-quartile
   mean), the texture (the gradient stats: the mean/std/p90/p99, the
   edge density), the dark/bright fractions. The PIL/numpy.

The honesty: a feature that cannot be computed (a record with no detectable
QRS, an empty sequence) is returned as ``None`` — the coupling reads the floor
(the declared minimum coherence), never a synthesized value. The floor is
never zero (Law 171).
"""
from __future__ import annotations

import numpy as np

#: The datasets that map to each feature lane.
ECG_KEYS = ("brugada_huca", "mitdb", "sph_mini", "cachet_cadb_mini")
BONE_KEYS = ("fracatlas",)
GENOME_KEYS = ("genome_grch38", "clinvar")
VIRUS_KEYS = ("viral_genomes",)

#: The QRS detection band (Hz) — the diagnostic QRS energy band.
ECG_BAND_HZ = (5.0, 15.0)
#: The readback window (s): the CACHET sessions are 12-21 h; 30 s is declared.
ECG_WINDOW_S = 30.0
#: The RR plausibility bounds (s).
RR_MIN_S = 0.25
RR_MAX_S = 3.0
#: The minimum peak separation (s) — the QRS refractory period.
QRS_MIN_SEPARATION_S = 0.4
#: The pNN50 threshold (s): a successive RR difference > 50 ms.
PNN50_THRESHOLD_S = 0.05

#: The X-ray texture: the gradient magnitude threshold for an "edge" pixel.
EDGE_GRAD_THRESHOLD = 8.0
#: The intensity thresholds for the dark/bright fractions.
DARK_THRESHOLD = 60.0
BRIGHT_THRESHOLD = 200.0

#: The ClinVar CLNSIG -> the DECLARED pathogenicity score in [0, 1].
#: 1.0 = pathogenic (the most decohering), 0.0 = benign, 0.5 = the uncertain
#: midpoint (the default for an unlisted/missing term). The map is DECLARED
#: (an ordinal convention), NOT a fitted model.
CLNSIG_SCORES = {
 "Pathogenic": 1.0,
 "Likely_pathogenic": 0.8,
 "Uncertain_significance": 0.5,
 "Likely_benign": 0.2,
 "Benign": 0.0,
 "Conflicting_classifications_of_pathogenicity": 0.5,
 "Conflicting_interpretations_of_pathogenicity": 0.5,
 "not_provided": 0.5,
 "drug_response": 0.5,
 "risk_factor": 0.6,
 "association": 0.6,
 "protective": 0.3,
 "Affects": 0.5,
 "other": 0.5,
}
CLNSIG_DEFAULT = 0.5


# ---------------------------------------------------------------------------
# The shared helpers
# ---------------------------------------------------------------------------

def _ecg_axis(signal, n_channels: int) -> np.ndarray:
 """The first lead of an ECG signal (the WFDB is (samples, channels); the
 SPH h5 is (channels, samples))."""
 x = np.asarray(signal)
 if x.ndim > 1:
  if x.shape[0] == int(n_channels) and x.shape[1] != int(n_channels):
   x = x[0]
  else:
   x = x[:, 0]
 return x


def _empty_ecg(n_samples: int = 0) -> dict:
 """The ECG features when no QRS is detectable (the floor, never a null)."""
 return {"hr_bpm": None, "rr_s": None, "rmssd_ms": None, "sdnn_ms": None,
   "pnn50": None, "cv_rr": None, "qrs_width_ms": None, "n_rr": 0,
   "n_samples": int(n_samples)}


# ---------------------------------------------------------------------------
# The ECG features (the RR intervals -> the HRV / the rate / the rhythm / QRS)
# ---------------------------------------------------------------------------

def ecg_features(signal, fs: float, n_channels: int) -> dict:
 """The ECG's HRV/rate/rhythm/QRS features from the record's own samples.

 The QRS is detected on the first lead (a 5-15 Hz band-pass + a peak search
 with a 0.4 s refractory period); the RR intervals feed the RMSSD (the
 root mean square of the successive differences), the SDNN (their std), the
 pNN50 (the fraction of successive differences > 50 ms), the CV (the rhythm
 regularity) and the heart rate. The QRS width is the mean peak width at
 half prominence (ms).
 """
 from scipy.signal import butter, filtfilt, find_peaks, peak_widths

 x = _ecg_axis(signal, n_channels)
 fs = float(fs or 1.0)
 n = int(ECG_WINDOW_S * fs)
 x = x[:n] if len(x) > n else x
 if len(x) < int(2 * fs):
  return _empty_ecg(len(x))
 nyq = fs / 2.0
 if nyq <= ECG_BAND_HZ[1]:
  return _empty_ecg(len(x))
 try:
  b, a = butter(2, [ECG_BAND_HZ[0] / nyq, ECG_BAND_HZ[1] / nyq],
      btype="band")
  y = filtfilt(b, a, x)
 except (ValueError, np.linalg.LinAlgError):
  return _empty_ecg(len(x))
 height = float(np.percentile(y, 90))
 peaks, _ = find_peaks(y, height=height,
       distance=int(QRS_MIN_SEPARATION_S * fs))
 if len(peaks) < 2:
  return _empty_ecg(len(x))
 rr = np.diff(peaks) / fs
 rr = rr[(rr > RR_MIN_S) & (rr < RR_MAX_S)]
 if len(rr) == 0:
  return _empty_ecg(len(x))
 try:
  widths, _, _, _ = peak_widths(y, peaks, rel_height=0.5)
  qrs_width_ms = float(np.mean(widths) / fs * 1000.0)
 except (ValueError, FloatingPointError): # pragma: no cover - scipy guard
  qrs_width_ms = None
 d = np.diff(rr)
 return {
  "hr_bpm": float(60.0 / np.median(rr)),
  "rr_s": float(np.median(rr)),
  "rmssd_ms": float(np.sqrt(np.mean(d ** 2)) * 1000.0),
  "sdnn_ms": float(np.std(rr) * 1000.0),
  "pnn50": float(np.mean(np.abs(d) > PNN50_THRESHOLD_S) * 100.0),
  "cv_rr": float(np.std(rr) / np.mean(rr)),
  "qrs_width_ms": qrs_width_ms,
  "n_rr": int(len(rr)),
  "n_samples": int(len(x)),
 }


# ---------------------------------------------------------------------------
# The X-ray features (the intensity / the density / the texture)
# ---------------------------------------------------------------------------

def _empty_xray(shape) -> dict:
 """The X-ray features when the image is empty or too small to gradient
 (a truncated read): the floor, never a null."""
 return {"mean_intensity": None, "std_intensity": None, "bone_density": None,
   "edge_density": None, "grad_mean": None, "grad_std": None,
   "grad_p90": None, "grad_p99": None, "dark_frac": None,
   "bright_frac": None,
   "width": int(shape[1]) if len(shape) > 1 else 0,
   "height": int(shape[0]) if len(shape) > 0 else 0}


def xray_features(image) -> dict:
 """The X-ray's intensity/density/texture features from the image's pixels.

 ``bone_density`` is the mean of the top-quartile intensities (the dense
 bone region); ``edge_density`` is the fraction of pixels whose gradient
 magnitude exceeds ``EDGE_GRAD_THRESHOLD`` (the fracture-line / texture
 proxy); the gradient stats (the mean/std/p90/p99) carry the texture's
 distribution.

 A read with no pixels or a dimension < 2 (a 0x0 / 1x1 / 1xN / Nx1 image —
 the loader reads a truncated JPG as far as its bytes go) returns the floor
 dict (``None`` features), never a crash: the coupling reads the floor (the
 declared minimum coherence), never a synthesized value.
 """
 g = np.asarray(image, dtype=np.float64)
 if g.ndim == 3:
  g = g.mean(axis=2)
 # np.gradient raises ValueError on any dimension < 2; a single truncated
 # X-ray must not abort the run — read the floor instead (Law 171).
 if g.size == 0 or g.ndim < 2 or min(g.shape) < 2:
  return _empty_xray(g.shape)
 gy, gx = np.gradient(g)
 mag = np.hypot(gx, gy)
 hi = float(np.percentile(g, 75))
 dense = g[g >= hi]
 return {
  "mean_intensity": float(g.mean()),
  "std_intensity": float(g.std()),
  "bone_density": float(dense.mean()) if dense.size else float(g.mean()),
  "edge_density": float((mag > EDGE_GRAD_THRESHOLD).mean()),
  "grad_mean": float(mag.mean()),
  "grad_std": float(mag.std()),
  "grad_p90": float(np.percentile(mag, 90)),
  "grad_p99": float(np.percentile(mag, 99)),
  "dark_frac": float((g < DARK_THRESHOLD).mean()),
  "bright_frac": float((g > BRIGHT_THRESHOLD).mean()),
  "width": int(g.shape[1]),
  "height": int(g.shape[0]),
 }


# ---------------------------------------------------------------------------
# The sequence features (the genome / the viral FASTA)
# ---------------------------------------------------------------------------

def sequence_features(seq: str) -> dict:
 """The FASTA sequence's length/GC/ACGT/codon-usage features.

 ``gc_fraction`` is the GC content; ``acgt_fraction`` is the non-N fraction
 (the sequence integrity); ``gc3_fraction`` is the GC at the 3rd codon
 position (the codon-usage bias).
 """
 s = str(seq).upper()
 n = len(s)
 if n == 0:
  return {"n_bases": 0, "length_kb": 0.0, "gc_fraction": None,
    "acgt_fraction": None, "gc3_fraction": None}
 arr = np.frombuffer(s.encode("ascii", "replace"), dtype=np.uint8)
 gc = int(np.count_nonzero((arr == ord("G")) | (arr == ord("C"))))
 acgt = int(np.count_nonzero((arr == ord("A")) | (arr == ord("C"))
        | (arr == ord("G")) | (arr == ord("T"))))
 third = arr[2::3]
 gc3 = (int(np.count_nonzero((third == ord("G")) | (third == ord("C"))))
   / max(len(third), 1))
 return {
  "n_bases": int(n),
  "length_kb": float(n / 1000.0),
  "gc_fraction": float(gc / n),
  "acgt_fraction": float(acgt / n),
  "gc3_fraction": float(gc3),
 }


# ---------------------------------------------------------------------------
# The ClinVar variant features (the position / the CLNSIG pathogenicity)
# ---------------------------------------------------------------------------

def parse_clnsig(info: str) -> str:
 """The CLNSIG term from a VCF INFO string (``""`` when absent)."""
 if not info:
  return ""
 if "CLNSIG=" not in info:
  return ""
 for field in str(info).split(";"):
  if field.startswith("CLNSIG="):
   return field[len("CLNSIG="):]
 return ""


def clnsig_score(clnsig: str) -> float:
 """The DECLARED pathogenicity score of a CLNSIG term (the max of its
 comma-separated parts; the uncertain midpoint when unlisted)."""
 if not clnsig:
  return CLNSIG_DEFAULT
 parts = [p.strip() for p in str(clnsig).split(",") if p.strip()]
 if not parts:
  return CLNSIG_DEFAULT
 return float(max(CLNSIG_SCORES.get(p, CLNSIG_DEFAULT) for p in parts))


def variant_features(sample) -> dict:
 """The ClinVar variant's position/REF/ALT/CLNSIG features."""
 info = str(sample.metadata.get("info", ""))
 clnsig = parse_clnsig(info)
 return {
  "pos": int(sample.metadata.get("pos", 0)),
  "ref_len": len(str(sample.metadata.get("ref", ""))),
  "alt_len": len(str(sample.metadata.get("alt", ""))),
  "clnsig": clnsig,
  "pathogenicity_score": clnsig_score(clnsig),
 }


# ---------------------------------------------------------------------------
# The dispatch
# ---------------------------------------------------------------------------

def extract_features(key: str, sample, signal) -> dict:
 """The feature dict for a dataset sample (the dispatch by the lane)."""
 if key in ECG_KEYS:
  return ecg_features(signal, sample.fs, sample.n_channels)
 if key in BONE_KEYS:
  return xray_features(signal)
 if key == "clinvar":
  return variant_features(sample)
 if key in GENOME_KEYS or key in VIRUS_KEYS:
  return sequence_features(signal)
 raise KeyError(f"no feature extractor for the dataset {key!r}")


def lane_for_dataset(key: str) -> str:
 """The coupling lane for a dataset key."""
 if key in ECG_KEYS:
  return "ecg"
 if key in BONE_KEYS:
  return "bone"
 if key == "clinvar":
  return "clinvar"
 if key in GENOME_KEYS:
  return "genome"
 if key in VIRUS_KEYS:
  return "virus"
 raise KeyError(f"no coupling lane for the dataset {key!r}")
