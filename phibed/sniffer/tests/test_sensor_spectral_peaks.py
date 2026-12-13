# -*- coding: utf-8 -*-
"""THE SPECTRAL PEAKS BATTERY — the sniffer's readout FFT peaks, own battery.

Commission B0 (2026-12-12). The readout's spectral peaks
(``readout._fft_peaks_hz`` / ``SnifferReadout.fft_peaks_hz``: the top 6
peaks of the mean CSI amplitude spectrum) stood with NO battery of their
own: the lane suites grade the count estimator's peaks, and the readout
suites check only that the readout carries its blocks. This battery
exercises the spectral-peaks read itself and grades it in the bed's
register against the declared recorder's known ground truth.

Every fixture is [RECORDED] (phibed.sniffer.record.simulate_series, the
declared recorder, synthetic flag aboard), never a hardware capture.
"""

from __future__ import annotations

from phibed.sniffer.readout import _fft_peaks_hz, build_readout
from phibed.sniffer.record import simulate_series


def _bin_hz(series) -> float:
    return 1.0 / (series.n_packets * (series.timestamps[1] - series.timestamps[0]))


def test_spectral_peaks_read_the_declared_tones():
    """[READ] the two declared micro-Doppler tones stand in the peaks."""
    s = simulate_series(n_people=2, seed=71)
    truth = sorted(s.metadata["doppler_hz"])
    peaks = _fft_peaks_hz(s)
    bin_hz = _bin_hz(s)
    assert peaks, "the spectral peaks are ABSENT — never a bare zero list"
    for f in truth:
        assert any(abs(p - f) <= bin_hz for p in peaks), (
            f"the declared tone {f:.6f} Hz not in the peaks {peaks}")


def test_spectral_peaks_carry_at_most_six_and_never_zero():
    """[VERIFIED] top-6 bound; no peak at the bare zero (Law 171)."""
    s = simulate_series(n_people=3, seed=72)
    peaks = _fft_peaks_hz(s)
    assert 1 <= len(peaks) <= 6
    assert all(p > 0.0 for p in peaks)


def test_spectral_peaks_stand_in_the_readout():
    """[READ] the readout carries the same peaks the sensor read gives."""
    s = simulate_series(n_people=2, seed=73)
    readout = build_readout(s)
    assert readout.fft_peaks_hz == _fft_peaks_hz(s)
    truth = sorted(s.metadata["doppler_hz"])
    bin_hz = _bin_hz(s)
    for f in truth:
        assert any(abs(p - f) <= bin_hz for p in readout.fft_peaks_hz)


def test_spectral_peaks_empty_room_no_declared_tone_claimed():
    """[VERIFIED] an empty room claims none of the occupied room's tones."""
    empty = simulate_series(n_people=0, seed=74)
    occ = simulate_series(n_people=1, seed=74)
    tone = occ.metadata["doppler_hz"][0]
    bin_hz = _bin_hz(empty)
    assert not any(abs(p - tone) <= bin_hz * 0.5
                   for p in _fft_peaks_hz(empty) if p > bin_hz), (
        "the empty room claimed the occupied room's tone")
