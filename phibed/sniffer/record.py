# -*- coding: utf-8 -*-
"""phibed/sniffer/record.py — the DECLARED synthetic CSI recorder.

Generates a synthetic CSI series with a KNOWN ground truth (presence, people
count, AoA/range) so the lane's proving tests are falsifiable. Every series
this module produces carries the ``synthetic`` flag in its metadata and a
``[RECORDED]`` source: it is NOT a hardware capture, and the readout never
claims otherwise.

The synthetic model (declared):
 * each moving person contributes one sinusoidal micro-Doppler component at a
 distinct frequency (this is what the count estimator counts);
 * a multi-antenna feed places a plane-wave phase progression
 ``2*pi*(d/lambda)*a*sin(theta)`` across the antennas (this is what the AoA
 estimator inverts);
 * the RSSI is the Friis value for a declared range (this is what the range
 estimator inverts).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Optional

import numpy as np

from .csi_io import (C_LIGHT, DEFAULT_BANDWIDTH_HZ, DEFAULT_CHANNEL_HZ,
      CsiSeries)

#: The synthetic model's noise floor (declared).
NOISE_SIGMA = 0.005
#: The synthetic per-person modulation amplitude (declared).
PERSON_AMPLITUDE = 0.20


def _fft_bin_spacing(n_packets: int, dt_s: float) -> float:
 return 1.0 / (n_packets * dt_s)


def simulate_series(n_people: int = 0,
     n_packets: int = 256,
     dt_s: float = 0.02,
     n_subcarriers: int = 56,
     channel_hz: float = DEFAULT_CHANNEL_HZ,
     bandwidth_hz: float = DEFAULT_BANDWIDTH_HZ,
     noise_sigma: float = NOISE_SIGMA,
     seed: int = 0) -> CsiSeries:
 """A synthetic single-antenna CSI series with a known people count.

 The empty case (``n_people == 0``) is the static-room baseline; each person
 adds one distinct micro-Doppler component at an exact FFT bin.
 """
 rng = np.random.default_rng(seed)
 t = np.arange(n_packets, dtype=float) * dt_s
 bin_hz = _fft_bin_spacing(n_packets, dt_s)
 # distinct, well-separated bins (the Hann main lobe is ~4 bins wide, so a
 # 6-bin step keeps the motion components from merging into one peak)
 freqs = [(2 + 6 * k) * bin_hz for k in range(n_people)]
 phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in freqs]
 y = np.ones(n_packets, dtype=float)
 for f, ph in zip(freqs, phases):
  y += PERSON_AMPLITUDE * np.sin(2.0 * math.pi * f * t + ph)
 y += rng.normal(0.0, noise_sigma, n_packets)
 amp = np.tile(y[:, None], (1, n_subcarriers))
 amp += rng.normal(0.0, noise_sigma, amp.shape)
 return CsiSeries(
  timestamps=t,
  amplitude=np.abs(amp),
  phase=np.zeros_like(amp),
  channel_hz=channel_hz,
  bandwidth_hz=bandwidth_hz,
  module="wifi6e-ap",
  certified=True,
  source="[RECORDED] phibed.sniffer.record.simulate_series",
  rssi_dbm=None,
  antennas=None,
  metadata={"synthetic": True, "n_people": int(n_people),
     "doppler_hz": [float(f) for f in freqs],
     "noise_sigma": float(noise_sigma), "seed": int(seed)},
 )


def simulate_document(n_people: int = 3,
      aoa_deg: float = 30.0,
      range_m: float = 2.0,
      n_antennas: int = 3,
      n_packets: int = 128,
      n_subcarriers: int = 8,
      dt_s: float = 0.02,
      channel_hz: float = DEFAULT_CHANNEL_HZ,
      bandwidth_hz: float = DEFAULT_BANDWIDTH_HZ,
      tx_dbm: float = 15.0,
      gain_dbi: float = 0.0,
      d_antenna_m: Optional[float] = None,
      noise_sigma: float = NOISE_SIGMA,
      seed: int = 0) -> dict:
 """A synthetic ``phibed-csi-v1`` document with a known AoA + range.

 The ground truth (``aoa_deg``, ``range_m``, ``n_people``) is recorded in the
 document metadata so a proving test can compare the readout against it.
 """
 rng = np.random.default_rng(seed)
 lam = C_LIGHT / channel_hz
 d_ant = (d_antenna_m if d_antenna_m is not None else 0.5 * lam)
 bin_hz = _fft_bin_spacing(n_packets, dt_s)
 freqs = [(2 + 6 * k) * bin_hz for k in range(n_people)]
 phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in freqs]
 t = np.arange(n_packets, dtype=float) * dt_s

 rssi = tx_dbm + gain_dbi - 20.0 * math.log10(4.0 * math.pi * range_m / lam)
 packets = []
 for p in range(n_packets):
  # the body motion modulation (shared across antennas/subcarriers)
  motion = 0.0
  for f, ph in zip(freqs, phases):
   motion += PERSON_AMPLITUDE * math.sin(
    2.0 * math.pi * f * t[p] + ph)
  amp = 1.0 + motion
  antennas = []
  for a in range(n_antennas):
   phase = (2.0 * math.pi * (d_ant / lam) * a
      * math.sin(math.radians(aoa_deg)))
   row = []
   for _s in range(n_subcarriers):
    re = amp * math.cos(phase) + rng.normal(0.0, noise_sigma)
    im = amp * math.sin(phase) + rng.normal(0.0, noise_sigma)
    row.append([float(re), float(im)])
   antennas.append(row)
  packets.append({"timestamp": float(t[p]),
      "rssi_dbm": float(rssi + rng.normal(0.0, 0.5)),
      "csi": antennas})
 return {
  "format": "phibed-csi-v1",
  "module": "wifi6e-ap",
  "certified": True,
  "channel_hz": float(channel_hz),
  "bandwidth_hz": float(bandwidth_hz),
  "n_antennas": int(n_antennas),
  "n_subcarriers": int(n_subcarriers),
  "metadata": {
   "synthetic": True,
   "generator": "phibed.sniffer.record.simulate_document",
   "ground_truth": {
    "n_people": int(n_people),
    "aoa_deg": float(aoa_deg),
    "range_m": float(range_m),
    "doppler_hz": [float(f) for f in freqs],
   },
   "noise_sigma": float(noise_sigma),
   "seed": int(seed),
  },
  "packets": packets,
 }


def write_json_fixture(doc: dict, path: Path) -> Path:
 """Write a synthetic document as a recorded JSON fixture."""
 path = Path(path)
 path.parent.mkdir(parents=True, exist_ok=True)
 path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
 return path


def series_document(series: CsiSeries) -> dict:
 """Wrap a ``CsiSeries`` as a recorded ``t``/``y`` document."""
 return {
  "format": "phibed-csi-series",
  "module": series.module,
  "certified": series.certified,
  "channel_hz": series.channel_hz,
  "bandwidth_hz": series.bandwidth_hz,
  "metadata": dict(series.metadata),
  "t": [float(v) for v in series.timestamps],
  "y": [float(v) for v in series.amplitude[:, 0]],
 }
