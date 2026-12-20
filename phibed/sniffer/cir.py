# phibed/sniffer/cir.py
# -*- coding: utf-8 -*-
"""phibed/sniffer/cir.py — the CIR taps (the power delay profile), shared.

The single source of truth for the channel impulse response taps. The room
map (``room.py``) and the readout (``readout.py``) both import it — the
extension rule: weave, don't duplicate.

The physical power delay profile is ``|ifft(H)|**2``. ``ifft`` (not
``irfft``) is required: the mean CFR is complex, and ``irfft`` assumes a
Hermitian (real-CIR) spectrum, which mirrors a complex channel and inflates
the tap count (a LOS link reads 2, a 2-tap complex channel 4).
"""
from __future__ import annotations

from typing import Optional

# HOOKUP (Hookup Piece 6, map row H8): this module's numpy is the finished
# converted NumPy (Dec-14 board F1 — RUN, Python layer only, at its label),
# bound by the overlay road in the piece record: the converted tree's Python
# layer overlaid on the upstream wheel build of the same release (2.5.5),
# which is the converted build's own call path.
# The deciding quantities below — the power delay profile
# (|ifft(mean CFR)|**2 via np.exp / np.fft.ifft / np.abs) and the tap peak
# (np.max) — run through it and are read back at those sites (see the record).
import numpy as np

from .csi_io import CsiSeries

#: The CIR tap threshold (the fraction of the peak power — the sniffer's declared).
TAP_PEAK_FRACTION = 0.10


def power_delay_profile(series: CsiSeries) -> Optional[np.ndarray]:
 """The power delay profile ``|ifft(mean CFR)|**2`` (None if too short)."""
 if series.antennas is not None:
  h = series.antennas.mean(axis=(0, 1))
 else:
  h = (series.amplitude * np.exp(1j * series.phase)).mean(axis=0)
 if len(h) < 4:
  return None
 return np.abs(np.fft.ifft(h)) ** 2


def _detect_taps(power: np.ndarray, peak_fraction: float) -> list:
 """The local maxima at or above ``peak_fraction`` of the peak power."""
 peak_max = float(np.max(power))
 if peak_max <= 0:
  return []
 thresh = peak_fraction * peak_max
 taps = []
 for i in range(len(power)):
  left = power[i - 1] if i > 0 else -1.0
  right = power[i + 1] if i < len(power) - 1 else -1.0
  if power[i] >= left and power[i] > right and power[i] >= thresh:
   taps.append((i, float(power[i])))
 return taps


def cir_taps(series: CsiSeries,
    peak_fraction: float = TAP_PEAK_FRACTION) -> list:
 """The CIR taps ``[(index, power)...]`` (the sniffer's declared method)."""
 power = power_delay_profile(series)
 if power is None:
  return []
 return _detect_taps(power, peak_fraction)


def reflector_count(series: CsiSeries,
     peak_fraction: float = TAP_PEAK_FRACTION) -> Optional[int]:
 """The CSI-derived reflector count: the number of dominant CIR taps.

 DECLARED: the number of dominant multipath taps. A single-line-of-sight
 link gives ~1; a rich multipath room gives more. This is a count of
 channel taps, NOT a room mesh.
 """
 power = power_delay_profile(series)
 if power is None:
  return None
 return len(_detect_taps(power, peak_fraction))
