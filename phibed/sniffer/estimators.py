# -*- coding: utf-8 -*-
"""phibed/sniffer/estimators.py — the honest 802.11bf readout estimators.

Three estimators, each carrying its DECLARED method and tolerance:

* **presence** — the temporal variance of the CSI amplitude (the 802.11bf
 presence method: a static room is flat, a moving body makes the CFR
 fluctuate). A baseline series (an empty-room capture) is used when present;
 otherwise an absolute threshold is declared (hardware-dependent).

* **people count** — the number of dominant temporal-frequency components in
 the CSI amplitude spectrum (each moving person contributes a distinct
 micro-Doppler / Doppler component). This is a DECLARED HEURISTIC: it assumes
 each person has a distinct dominant motion frequency; the tolerance is +/-1.

* **coarse position** — the AoA from the inter-antenna phase differences
 (``sin(theta) = slope * lambda / (2*pi*d_ant)``) plus a coarse range from the
 RSSI Friis path loss. The AoA tolerance is decimeter-class (the literature:
 MapFi 80% of localization error within 1.15 m office / 0.74 m open space);
 the RSSI range inversion is METER-CLASS and EIRP-DEPENDENT (a passive
 sniffer does not know the AP's EIRP/TPC; the campaign cites ~2.7 m RSSI
 error, 03_EMITTER_ARCHITECTURE.md:82).

NO room mesh, NO 3D model, NO point cloud. The range resolution ``c/2B`` is
reported (20 MHz -> ~7.5 m) so the physical bound is spoken, not hidden.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# HOOKUP (Hookup Piece 6, map row H8): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path.
# The deciding quantities below — the presence variance
# (np.mean(np.var)), the spectral peaks (np.fft.rfft over the Hann window),
# the AoA slope (np.polyfit / np.unwrap / np.angle) and its angle, the RSSI
# range, and the position x/y — run through it and are read back at those
# sites (see the record). The former math.* sites on that chain (the
# position x/y, the AoA angle, the range's pi) are routed through the bound
# library in this hookup, in the code's own form.
import numpy as np

from .csi_io import CsiSeries

# ---------------------------------------------------------------------------
# the DECLARED constants (the tolerances are spoken in the readout)
# ---------------------------------------------------------------------------
#: Presence: the current/baseline variance ratio above which presence is True.
PRESENCE_RATIO_THRESHOLD = 2.0
#: Presence: the absolute variance floor (hardware-dependent, declared).
PRESENCE_ABS_THRESHOLD = 1e-2
#: Presence: the variance floor used to avoid a divide-by-zero.
PRESENCE_EPS = 1e-12

#: Count: a spectral peak must exceed this fraction of the largest peak.
COUNT_PEAK_FRACTION = 0.25
#: Count: a spectral peak must also exceed this absolute floor (in the
#: normalized amplitude units: a sinusoid of amplitude A gives a peak of ~A).
#: The floor keeps a noise-only spectrum from reporting a false count.
COUNT_PEAK_ABS = 0.01
#: Count: the declared tolerance (the estimator is a heuristic).
COUNT_TOLERANCE = 1

#: Position: the default antenna spacing (half a wavelength, declared).
POSITION_D_ANTENNA_FRACTION = 0.5
#: Position: the declared AoA tolerance (degrees).
POSITION_AOA_TOLERANCE_DEG = 10.0
#: Position: the declared range tolerance (m; METER-CLASS, EIRP-dependent: the
#: RSSI Friis inversion assumes an EIRP the passive sniffer does not know).
POSITION_RANGE_TOLERANCE_M = 2.7
#: Position: the declared combined position tolerance (m; the range bound
#: dominates the AoA cross-range term).
POSITION_TOLERANCE_M = 3.0
#: Range: the declared TX power (dBm) and antenna gain (dBi) for the Friis
#: path-loss inversion (declared, because a passive sniffer does not know the
#: AP's EIRP; the tolerance carries the uncertainty).
RANGE_TX_DBM = 15.0
RANGE_GAIN_DBI = 0.0

#: The minimum packets the spectral estimators need.
_MIN_SPECTRAL_PACKETS = 16


@dataclass
class PresenceResult:
 present: bool
 variance: float
 baseline_variance: Optional[float]
 ratio: Optional[float]
 threshold: float
 method: str
 confidence: float


@dataclass
class CountResult:
 count: int
 method: str
 tolerance: int
 confidence: float
 peaks: list = field(default_factory=list) # [(freq_hz, magnitude)...]


@dataclass
class PositionResult:
 aoa_deg: Optional[float]
 range_m: Optional[float]
 x_m: Optional[float]
 y_m: Optional[float]
 method: str
 aoa_tolerance_deg: float
 range_tolerance_m: float
 position_tolerance_m: float
 confidence: float


# ---------------------------------------------------------------------------
# presence
# ---------------------------------------------------------------------------
def _amplitude_variance(series: CsiSeries) -> float:
 """The mean per-subcarrier temporal variance of the CSI amplitude."""
 if series.n_packets < 2 or series.n_subcarriers < 1:
  return 0.0
 return float(np.mean(np.var(series.amplitude, axis=0)))


def estimate_presence(series: CsiSeries,
      baseline: Optional[CsiSeries] = None) -> PresenceResult:
 """The 802.11bf presence readout: a variance/energy threshold.

 With a baseline (an empty-room capture) the decision is the ratio of the
 current variance to the baseline variance; without one it is the absolute
 variance against a declared floor. The method and threshold are spoken.
 """
 var = _amplitude_variance(series)
 if baseline is not None:
  var0 = max(_amplitude_variance(baseline), PRESENCE_EPS)
  ratio = var / var0
  present = ratio > PRESENCE_RATIO_THRESHOLD
  threshold = PRESENCE_RATIO_THRESHOLD
  confidence = _confidence_ratio(ratio, PRESENCE_RATIO_THRESHOLD)
  return PresenceResult(
   present=bool(present), variance=var, baseline_variance=var0,
   ratio=ratio, threshold=threshold,
   method=("temporal variance of the CSI amplitude, ratio to an "
     "empty-room baseline (802.11bf presence method)"),
   confidence=confidence)
 present = var > PRESENCE_ABS_THRESHOLD
 confidence = min(1.0, abs(var - PRESENCE_ABS_THRESHOLD)
      / max(PRESENCE_ABS_THRESHOLD, PRESENCE_EPS))
 return PresenceResult(
  present=bool(present), variance=var, baseline_variance=None,
  ratio=None, threshold=PRESENCE_ABS_THRESHOLD,
  method=("temporal variance of the CSI amplitude against a declared "
    "absolute floor (no baseline capture; hardware-dependent)"),
  confidence=float(confidence))


def _confidence_ratio(ratio: float, threshold: float) -> float:
 """A declared confidence: the normalised distance past the threshold."""
 if threshold <= 1.0:
  return 1.0 if ratio > threshold else 0.0
 return float(min(1.0, max(0.0, (ratio - 1.0) / (threshold - 1.0))))


# ---------------------------------------------------------------------------
# people count
# ---------------------------------------------------------------------------
def _mean_amplitude(series: CsiSeries) -> np.ndarray:
 """The per-packet mean amplitude across subcarriers."""
 return series.amplitude.mean(axis=1)


def _spectral_peaks(t: np.ndarray, y: np.ndarray,
     fraction: float = COUNT_PEAK_FRACTION,
     min_packets: int = _MIN_SPECTRAL_PACKETS) -> list:
 """The dominant temporal-frequency peaks of ``y(t)`` (DC excluded).

 A Hann window + ``rfft``; a peak is a local maximum above ``fraction`` of
 the largest peak. Returns ``[(freq_hz, magnitude)...]`` sorted by
 frequency.
 """
 n = len(y)
 if n < min_packets:
  return []
 mu = float(np.mean(y))
 y0 = np.asarray(y, dtype=float) - mu
 w = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / (n - 1))
 dt = float(np.median(np.diff(t))) if n > 1 else 0.0
 if dt <= 0:
  return []
 # normalize by the Hann coherent gain (0.5) * n/2 so a sinusoid of
 # amplitude A gives a peak of ~A (the units are the amplitude itself)
 spec = np.abs(np.fft.rfft(y0 * w)) / (0.5 * n / 2.0)
 freqs = np.fft.rfftfreq(n, d=dt)
 if len(spec) < 3:
  return []
 peaks = []
 for i in range(1, len(spec) - 1):
  if spec[i] > spec[i - 1] and spec[i] >= spec[i + 1]:
   peaks.append((float(freqs[i]), float(spec[i])))
 if not peaks:
  return []
 peak_max = max(m for _, m in peaks)
 if peak_max <= 0:
  return []
 thresh = max(fraction * peak_max, COUNT_PEAK_ABS)
 return [(f, m) for f, m in peaks if m >= thresh]


def estimate_count(series: CsiSeries,
     presence: Optional[PresenceResult] = None) -> CountResult:
 """The people count: the number of dominant CSI motion components.

 DECLARED HEURISTIC: each moving person is assumed to contribute a distinct
 dominant micro-Doppler / Doppler component in the CSI amplitude spectrum.
 The tolerance is +/-1; a count is only issued when presence is True (an
 empty room reports 0, never a guess).
 """
 if presence is not None and not presence.present:
  return CountResult(
   count=0, peaks=[], method=(
    "dominant temporal-frequency peak count of the CSI amplitude "
    "(each person = one motion component)"),
   tolerance=COUNT_TOLERANCE, confidence=0.0)
 peaks = _spectral_peaks(series.timestamps, _mean_amplitude(series))
 # a count is only meaningful above the presence floor
 if presence is None and _amplitude_variance(series) <= PRESENCE_ABS_THRESHOLD:
  return CountResult(
   count=0, peaks=[], method=(
    "dominant temporal-frequency peak count of the CSI amplitude "
    "(each person = one motion component)"),
   tolerance=COUNT_TOLERANCE, confidence=0.0)
 confidence = _count_confidence(peaks)
 return CountResult(
  count=len(peaks), peaks=peaks, method=(
   "dominant temporal-frequency peak count of the CSI amplitude "
   "(each person = one motion component)"),
  tolerance=COUNT_TOLERANCE, confidence=confidence)


def _count_confidence(peaks: list) -> float:
 """A declared confidence: the sharpness of the peak set (0..1)."""
 if not peaks:
  return 0.0
 mags = np.asarray([m for _, m in peaks], dtype=float)
 if len(mags) == 1:
  return 0.5
 # the ratio of the smallest to the largest peak: a tight set is confident
 return float(min(1.0, float(np.min(mags) / max(np.max(mags), 1e-12))))


# ---------------------------------------------------------------------------
# coarse position
# ---------------------------------------------------------------------------
def estimate_position(series: CsiSeries,
      d_antenna_m: Optional[float] = None,
      tx_dbm: float = RANGE_TX_DBM,
      gain_dbi: float = RANGE_GAIN_DBI) -> PositionResult:
 """The coarse position: AoA from the phase differences + RSSI range.

 ``aoa_deg`` needs >= 2 antennas (the ESP32 CSI toolkit gives one antenna
 per packet; a multi-antenna feed is required for the angle). ``range_m``
 needs an RSSI series. When either is unavailable the field is ``None`` —
 an absent dimension is spoken, never invented.
 """
 method = ("AoA from the inter-antenna phase differences "
    "(sin(theta) = slope*lambda/(2*pi*d_ant)) + range from the RSSI "
    "Friis path loss")
 aoa = _estimate_aoa(series, d_antenna_m)
 rng = _estimate_range(series, tx_dbm, gain_dbi)
 x = y = None
 if aoa is not None and rng is not None:
  x = float(rng * float(np.cos(np.radians(aoa))))
  y = float(rng * float(np.sin(np.radians(aoa))))
 confidence = _position_confidence(series, aoa, rng)
 return PositionResult(
  aoa_deg=aoa, range_m=rng, x_m=x, y_m=y, method=method,
  aoa_tolerance_deg=POSITION_AOA_TOLERANCE_DEG,
  range_tolerance_m=POSITION_RANGE_TOLERANCE_M,
  position_tolerance_m=POSITION_TOLERANCE_M,
  confidence=confidence)


def _estimate_aoa(series: CsiSeries,
     d_antenna_m: Optional[float] = None) -> Optional[float]:
 """The angle of arrival from the inter-antenna phase progression."""
 if series.antennas is None or series.n_antennas < 2:
  return None
 n_ant = series.n_antennas
 # the per-antenna phase: mean over packets and subcarriers
 phi = np.angle(series.antennas.mean(axis=(0, 2))) # (n_ant,)
 phi = np.unwrap(phi)
 # remove the common offset, fit a linear phase progression
 a = np.arange(n_ant, dtype=float)
 slope = float(np.polyfit(a, phi, 1)[0])
 lam = series.lambda_m
 d = (d_antenna_m if d_antenna_m is not None
   else POSITION_D_ANTENNA_FRACTION * lam)
 if d <= 0:
  return None
 sin_theta = slope * lam / (2.0 * float(np.pi) * d)
 sin_theta = max(-1.0, min(1.0, sin_theta))
 return float(np.degrees(np.arcsin(sin_theta)))


def _estimate_range(series: CsiSeries, tx_dbm: float,
     gain_dbi: float) -> Optional[float]:
 """The coarse range from the RSSI Friis path loss (declared EIRP).

 The inversion assumes ``tx_dbm + gain_dbi``; a passive sniffer does not know
 the AP's EIRP/TPC, so the range is meter-class and EIRP/calibration-
 dependent (the campaign cites ~2.7 m RSSI error).
 """
 if series.rssi_dbm is None or len(series.rssi_dbm) == 0:
  return None
 rssi = float(np.median(series.rssi_dbm))
 lam = series.lambda_m
 # Friis: P_rx = P_tx + G - 20log10(4*pi*d/lambda)
 return float(lam / (4.0 * float(np.pi))
     * 10.0 ** ((tx_dbm + gain_dbi - rssi) / 20.0))


def _position_confidence(series: CsiSeries, aoa: Optional[float],
       rng: Optional[float]) -> float:
 """A declared confidence: 0.5 per resolved dimension (max 1.0)."""
 dims = sum(1 for v in (aoa, rng) if v is not None)
 return 0.5 * dims
