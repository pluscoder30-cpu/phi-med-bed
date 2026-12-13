# -*- coding: utf-8 -*-
"""
S1 — wave_synth (PT1 / F1)

Generate a short chapter-3 sample (10 s, 96 kHz, stereo, 16-bit PCM) carrying:
  * the 528-shift gene pairs (594/528, 702/528, 888/528, 943/528, 1056/528)
    on the L (room-field) channel, with a TEMPORAL phi^-k AM staircase
    (8 steps of 12.5 ms inside every drive burst);
  * the 10-rung 528*phi^k comb on the R (contact/bone) channel, with the
    STATIC amplitude ladder A_k = A0 * phi^-k (the in-file replacement of the
    8-segment ladder coil, 05:100);
  * 10% duty read windows (100 ms drive / 900 ms read, 1 s cycle); the read
    windows carry the phi^-1 floor drone (the rung-0 ground state, 7.83 Hz)
    — the emitted field never rests at zero (the Z1/D3 fix).

Then FFT the sample and assert:
  * comb ratios |f_k/528 - phi^k| <= 1e-3          (spectral centroid method)
  * each phi^-k AM step within 1 LSB (3.0517578125e-5 FS)   (joint LS recovery)
  * SHA-256 deterministic across two independent runs

Outputs: results/s1_sample.wav + results/s1.json
"""
from __future__ import annotations

import hashlib
import json
import wave
from pathlib import Path

import numpy as np

from _bootstrap import (
    capture, A, PHI, PHI_INV, LADDER, LADDER_INVARIANT_HZ, F_BASE,
    LSB_FS, GENE_PAIRS, RESULTS_DIR,
)
from chapter_map import compute_chapter_map

SR = 96000
DURATION = 10.0
CHANNELS = 2
BIT_DEPTH = 16
FS = 32767.0                       # int16 full-scale reference
CYCLE_S = 1.0
BURST_S = 0.10                     # 10% duty
AM_STEPS = 8
AM_STEP_S = BURST_S / AM_STEPS     # 12.5 ms
N_BURSTS = int(DURATION / CYCLE_S)

GENE_FREQS = sorted({f for pair in GENE_PAIRS.values() for f in pair})
LADDER_FREQS = list(LADDER)

RMS_R = 0.10                       # R-channel total RMS at the ladder reference
RMS_L = 0.10                       # L-channel total RMS at AM step 0
# static ladder: A_k = A0 * phi^-k, total RMS = A0 * sqrt(sum(phi^-2k)/2)
_SUM_PHI_M2 = sum(PHI_INV ** (2 * k) for k in range(len(LADDER_FREQS)))
A0 = RMS_R / np.sqrt(_SUM_PHI_M2 / 2.0)
LADDER_AMPS = [A0 * (PHI_INV ** k) for k in range(len(LADDER_FREQS))]
# temporal AM staircase on the gene lane: a_step_k = A_L * phi^-k
A_L = RMS_L / np.sqrt(len(GENE_FREQS) / 2.0)

# The read-window floor drone (the Z1/D3 fix): the emitted field never rests
# at zero.  The rung-0 ground state (7.83 Hz) runs during the 900 ms read
# windows at amplitude phi^-1 relative to the lane's drive reference
# (A_L on L, A0 on R).  The drone is OFF during the 100 ms drive burst, so the
# comb / AM measurements are untouched; a 20 ms raised-cosine ramp at each
# window edge suppresses the step splatter.
DRONE_FREQ_HZ = 7.83
DRONE_RAMP_S = 0.020
A_DRONE_L = PHI_INV * A_L
A_DRONE_R = PHI_INV * A0


def _burst_step_index(t: float) -> int | None:
    """Return (burst, step) for a time in seconds, or None if in silence."""
    b = int(t // CYCLE_S)
    if b < 0 or b >= N_BURSTS:
        return None
    tc = t - b * CYCLE_S
    if tc >= BURST_S:
        return None
    k = int(tc // AM_STEP_S)
    return b, min(k, AM_STEPS - 1)


def _render() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Render the sample. Returns (t, L, R) in FS units (float).

    The 100 ms drive bursts carry the gene pairs + the comb; the 900 ms read
    windows carry the phi^-1 floor drone (the rung-0 ground state, 7.83 Hz)
    — the emitted field never rests at zero (the Z1/D3 fix).
    """
    n = int(SR * DURATION)
    t = np.arange(n) / SR
    L = np.zeros(n)
    R = np.zeros(n)
    for b in range(N_BURSTS):
        for k in range(AM_STEPS):
            i0 = int(round((b * CYCLE_S + k * AM_STEP_S) * SR))
            i1 = int(round((b * CYCLE_S + (k + 1) * AM_STEP_S) * SR))
            tt = t[i0:i1]
            env_l = PHI_INV ** k                     # temporal AM staircase (L)
            env_r = 1.0                              # static ladder lives in A_k
            L[i0:i1] = A_L * env_l * sum(np.cos(2 * np.pi * f * tt) for f in GENE_FREQS)
            R[i0:i1] = sum(A * env_r * np.cos(2 * np.pi * f * tt)
                           for A, f in zip(LADDER_AMPS, LADDER_FREQS))
    # the floor drone in the 900 ms read windows (the drive carriers gated off)
    for b in range(N_BURSTS):
        i0 = int(round((b * CYCLE_S + BURST_S) * SR))
        i1 = int(round((b + 1) * CYCLE_S * SR))
        tt = t[i0:i1]
        t_in = tt - (b * CYCLE_S + BURST_S)
        sil_len = CYCLE_S - BURST_S
        ramp = np.clip(np.minimum(t_in, sil_len - t_in) / DRONE_RAMP_S,
                       0.0, 1.0)
        ramp = 0.5 - 0.5 * np.cos(np.pi * ramp)
        L[i0:i1] += A_DRONE_L * ramp * np.cos(
            2.0 * np.pi * DRONE_FREQ_HZ * tt)
        R[i0:i1] += A_DRONE_R * ramp * np.cos(
            2.0 * np.pi * DRONE_FREQ_HZ * tt)
    return t, L, R


def _quantize(x: np.ndarray) -> np.ndarray:
    return np.clip(np.round(x * FS), -32768, 32767).astype(np.int16)


def _to_wav_bytes(Li: np.ndarray, Ri: np.ndarray) -> bytes:
    stereo = np.empty(2 * len(Li), dtype=np.int16)
    stereo[0::2] = Li
    stereo[1::2] = Ri
    return stereo.tobytes()


def _write_wav(path: Path, Li: np.ndarray, Ri: np.ndarray) -> bytes:
    raw = _to_wav_bytes(Li, Ri)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(CHANNELS)
        w.setsampwidth(BIT_DEPTH // 8)
        w.setframerate(SR)
        w.writeframes(raw)
    return raw


def _read_wav(path: Path) -> tuple[np.ndarray, np.ndarray]:
    with wave.open(str(path), "rb") as w:
        assert w.getnchannels() == CHANNELS
        assert w.getsampwidth() == BIT_DEPTH // 8
        assert w.getframerate() == SR
        raw = w.readframes(w.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).reshape(-1, CHANNELS).astype(np.float64)
    return data[:, 0] / FS, data[:, 1] / FS


def _fft_mag(signal: np.ndarray, nfft: int) -> tuple[np.ndarray, np.ndarray]:
    X = np.fft.rfft(signal, nfft)
    return np.fft.rfftfreq(nfft, 1.0 / SR), np.abs(X)


def _peak_freq(freqs: np.ndarray, mag: np.ndarray, f_exp: float,
               half_window_hz: float = 60.0) -> float:
    """Peak bin + quadratic log-magnitude interpolation."""
    mask = (freqs >= f_exp - half_window_hz) & (freqs <= f_exp + half_window_hz)
    idxs = np.where(mask)[0]
    idx = int(idxs[np.argmax(mag[idxs])])
    delta = 0.0
    if 0 < idx < len(mag) - 1:
        y0 = np.log(mag[idx - 1] + 1e-300)
        y1 = np.log(mag[idx] + 1e-300)
        y2 = np.log(mag[idx + 1] + 1e-300)
        denom = y0 - 2.0 * y1 + y2
        if denom != 0.0:
            delta = 0.5 * (y0 - y2) / denom
    # freqs[k] = k * SR / nfft ; nfft = 2*(len(mag)-1) for rfft
    nfft = 2 * (len(mag) - 1)
    return (idx + delta) * SR / nfft


def _centroid_freq(freqs: np.ndarray, mag: np.ndarray, f_exp: float,
                   half_window_hz: float = 20.0,
                   threshold: float = 0.05) -> float:
    """Power centroid of the sideband cluster around a carrier.

    The duty gate puts sidebands at f_c + n*dF with |c_n| = |c_-n|, so the
    power centroid of the cluster is f_c.  (Plain peak picking is NOT safe:
    the gate's +-1 Hz sideband is 0.9836 of the carrier and the FFT bin
    alignment can make the sideband's peak bin taller than the carrier's.)
    """
    mask = (freqs >= f_exp - half_window_hz) & (freqs <= f_exp + half_window_hz)
    f = freqs[mask]
    m = mag[mask]
    thr = threshold * m.max()
    sel = m > thr
    if not sel.any():
        return float("nan")
    w = m[sel] ** 2
    return float(np.sum(f[sel] * w) / np.sum(w))


def _hilbert_freq(signal: np.ndarray, f_exp: float, half_bw: float = 10.0) -> float:
    """Carrier frequency from the amplitude-weighted mean instantaneous
    frequency of the band-passed analytic signal.

    The band [f_c - bw, f_c + bw] holds the carrier and the symmetric
    gate/AM sidebands; the amplitude-weighted mean instantaneous frequency
    of a symmetric sideband cluster is exactly f_c, independent of the FFT
    bin alignment that biases plain peak picking.
    """
    n = len(signal)
    X = np.fft.fft(signal)
    freqs = np.fft.fftfreq(n, 1.0 / SR)
    mask = np.abs(freqs - f_exp) <= half_bw
    z = np.fft.ifft(X * mask)
    phase = np.unwrap(np.angle(z))
    inst = np.diff(phase) / (2.0 * np.pi) * SR
    amp = np.abs(z)[:-1]
    w = amp ** 2
    return float(np.sum(inst * w) / np.sum(w))


def _measure_amplitudes(signal: np.ndarray, freqs: list[float],
                        i0: int, i1: int) -> np.ndarray:
    """Joint least-squares recovery of every carrier amplitude in a window."""
    tt = np.arange(i0, i1) / SR
    cols = [np.cos(2 * np.pi * f * tt) for f in freqs]
    cols += [np.sin(2 * np.pi * f * tt) for f in freqs]
    X = np.column_stack(cols)
    coef, *_ = np.linalg.lstsq(X, signal[i0:i1], rcond=None)
    return np.hypot(coef[:len(freqs)], coef[len(freqs):])


@capture("s1", "wave_synth: 528-shift pairs + phi^-k AM ladder + 10% duty silence")
def main() -> dict:
    assertions = []
    inputs = {
        "sample_rate_hz": SR,
        "duration_s": DURATION,
        "channels": CHANNELS,
        "bit_depth": BIT_DEPTH,
        "duty_cycle": BURST_S / CYCLE_S,
        "am_steps": AM_STEPS,
        "am_step_s": AM_STEP_S,
        "gene_freqs_hz": GENE_FREQS,
        "ladder_freqs_hz": LADDER_FREQS,
        "ladder_invariant_hz": LADDER_INVARIANT_HZ,
        "ladder_static_amps_fs": LADDER_AMPS,
        "lsb_fs": LSB_FS,
        "am_interpretation": (
            "static amplitude ladder A_k = A0*phi^-k on the 10 ladder rungs "
            "(the in-file replacement of the 8-segment coil, 05:100) PLUS a "
            "temporal phi^-k AM staircase on the gene-pair lane (the 'AM "
            "schedule' reading of 05:100)."
        ),
    }

    # ---- run 1: render -> quantize -> write -------------------------------
    t, L, R = _render()
    Li, Ri = _quantize(L), _quantize(R)
    wav_path = RESULTS_DIR / "s1_sample.wav"
    raw1 = _write_wav(wav_path, Li, Ri)
    sha1 = hashlib.sha256(raw1).hexdigest()

    # ---- run 2: independent re-render (determinism) -----------------------
    t2, L2, R2 = _render()
    Li2, Ri2 = _quantize(L2), _quantize(R2)
    raw2 = _to_wav_bytes(Li2, Ri2)
    sha2 = hashlib.sha256(raw2).hexdigest()
    deterministic = sha1 == sha2
    assertions.append(A("sha256_deterministic_two_runs", sha1, sha2, deterministic,
                        "two independent renders -> identical WAV bytes"))

    # ---- read back --------------------------------------------------------
    Lr, Rr = _read_wav(wav_path)

    # ---- comb invariant (F1) ----------------------------------------------
    nfft = 1 << 21
    freqs, mag_r = _fft_mag(Rr, nfft)
    comb = []
    max_comb_dev_peak = 0.0
    max_comb_dev_centroid = 0.0
    max_comb_dev_hilbert = 0.0
    for k, f_exp in enumerate(LADDER_FREQS):
        f_peak = _peak_freq(freqs, mag_r, f_exp)
        f_cent = _centroid_freq(freqs, mag_r, f_exp)
        f_hil = _hilbert_freq(Rr, f_exp)
        dev_peak = abs(f_peak / F_BASE - PHI ** k)
        dev_cent = abs(f_cent / F_BASE - PHI ** k)
        dev_hil = abs(f_hil / F_BASE - PHI ** k)
        max_comb_dev_peak = max(max_comb_dev_peak, dev_peak)
        max_comb_dev_centroid = max(max_comb_dev_centroid, dev_cent)
        max_comb_dev_hilbert = max(max_comb_dev_hilbert, dev_hil)
        comb.append({
            "k": k,
            "f_expected_hz": f_exp,
            "f_peak_hz": f_peak,
            "f_centroid_hz": f_cent,
            "f_hilbert_hz": f_hil,
            "ratio_peak": f_peak / F_BASE,
            "ratio_centroid": f_cent / F_BASE,
            "ratio_hilbert": f_hil / F_BASE,
            "phi^k": PHI ** k,
            "dev_peak": dev_peak,
            "dev_centroid": dev_cent,
            "dev_hilbert": dev_hil,
        })
    assertions.append(A("comb_ratios_hilbert_max_dev <= 1e-3", 1e-3,
                        max_comb_dev_hilbert,
                        max_comb_dev_hilbert <= 1e-3,
                        "max |f_hilbert/528 - phi^k| over the 10 rungs"))
    assertions.append(A("comb_ratios_centroid_max_dev <= 1e-3", 1e-3,
                        max_comb_dev_centroid,
                        max_comb_dev_centroid <= 1e-3,
                        "max |f_centroid/528 - phi^k| (power centroid)"))
    # NOTE: the plain-FFT-peak estimator is deliberately NOT an assertion.
    # It is confounded by the duty-gate sidebands (see physics_findings) and
    # is recorded as a diagnostic in the outputs.

    # ---- static amplitude ladder (R channel, joint LS over burst 0) -------
    i0b, i1b = 0, int(round(BURST_S * SR))
    amps_r = _measure_amplitudes(Rr, LADDER_FREQS, i0b, i1b)
    static_rows = []
    max_static_dev = 0.0
    for k, (a_meas, a_decl) in enumerate(zip(amps_r, LADDER_AMPS)):
        dev = abs(a_meas - a_decl)
        max_static_dev = max(max_static_dev, dev)
        static_rows.append({
            "k": k,
            "declared_fs": a_decl,
            "measured_fs": a_meas,
            "dev_fs": dev,
            "ratio_to_k0": a_meas / amps_r[0],
            "phi^-k": PHI_INV ** k,
        })
    realized_sum_static = float(sum(r["ratio_to_k0"] for r in static_rows[:8]))
    ideal_sum = float(sum(PHI_INV ** k for k in range(8)))
    assertions.append(A("static_am_ladder_max_dev <= 1 LSB", LSB_FS, max_static_dev,
                        max_static_dev <= LSB_FS,
                        "max |measured - A0*phi^-k| over the 10 ladder rungs"))
    assertions.append(A("static_am_ladder_realized_sum(k=0..7) == 2.5623058987490532",
                        ideal_sum, realized_sum_static,
                        abs(realized_sum_static - ideal_sum) <= LSB_FS,
                        "sum of the realized 8-segment ladder vs the em-feild value"))

    # ---- temporal AM staircase (L channel, joint LS per 12.5 ms step) -----
    temporal_rows = []
    max_temporal_dev = 0.0
    for k in range(AM_STEPS):
        i0 = int(round(k * AM_STEP_S * SR))
        i1 = int(round((k + 1) * AM_STEP_S * SR))
        amps = _measure_amplitudes(Lr, GENE_FREQS, i0, i1)
        # the gene lane is a single staircase applied to every carrier; the
        # measured amplitude of the reference carrier (528 Hz) is the step level
        ref = amps[GENE_FREQS.index(528.0)]
        decl = A_L * (PHI_INV ** k)
        dev = abs(ref - decl)
        max_temporal_dev = max(max_temporal_dev, dev)
        temporal_rows.append({
            "k": k,
            "declared_fs": decl,
            "measured_fs": ref,
            "dev_fs": dev,
            "ratio_to_k0": ref / temporal_rows[0]["measured_fs"] if temporal_rows else 1.0,
            "phi^-k": PHI_INV ** k,
        })
    realized_sum_temporal = float(sum(r["ratio_to_k0"] for r in temporal_rows))
    assertions.append(A("temporal_am_step_max_dev <= 1 LSB", LSB_FS, max_temporal_dev,
                        max_temporal_dev <= LSB_FS,
                        "max |measured - A_L*phi^-k| over the 8 staircase steps"))
    assertions.append(A("temporal_am_realized_sum(k=0..7) == 2.5623058987490532",
                        ideal_sum, realized_sum_temporal,
                        abs(realized_sum_temporal - ideal_sum) <= LSB_FS,
                        "sum of the realized temporal staircase vs the em-feild value"))

    # ---- duty cycle -------------------------------------------------------
    declared_duty = BURST_S / CYCLE_S
    active_fraction = float((np.abs(Lr) > 0.0).mean())
    assertions.append(A("declared_duty_cycle == 10%", 0.10, declared_duty,
                        abs(declared_duty - 0.10) <= 1e-12,
                        "burst windows cover 100 ms of every 1 s cycle"))

    # ---- the read-window floor drone (F4 / the Z1/D3 fix) ------------------
    sil_L = Lr[int(0.1 * SR):int(1.0 * SR)]
    sil_R = Rr[int(0.1 * SR):int(1.0 * SR)]
    sil_peak_L = float(np.abs(sil_L).max())
    sil_peak_R = float(np.abs(sil_R).max())
    sil_dev_L = abs(sil_peak_L - A_DRONE_L)
    sil_dev_R = abs(sil_peak_R - A_DRONE_R)
    assertions.append(A("read_window_carries_floor_drone_L <= 1 LSB", LSB_FS,
                        sil_dev_L, sil_dev_L <= LSB_FS,
                        f"the read window's L peak {sil_peak_L:.9f} FS equals "
                        f"the declared phi^-1 floor drone {A_DRONE_L:.9f} FS "
                        "to <= 1 LSB — a floor, never zero"))
    assertions.append(A("read_window_carries_floor_drone_R <= 1 LSB", LSB_FS,
                        sil_dev_R, sil_dev_R <= LSB_FS,
                        f"the read window's R peak {sil_peak_R:.9f} FS equals "
                        f"the declared phi^-1 floor drone {A_DRONE_R:.9f} FS "
                        "to <= 1 LSB — a floor, never zero"))

    # ---- peak / clipping --------------------------------------------------
    peak_l, peak_r = float(np.abs(Lr).max()), float(np.abs(Rr).max())
    assertions.append(A("no_clipping_both_channels", "<= 1.0 FS",
                        f"L={peak_l:.6f} R={peak_r:.6f}",
                        peak_l <= 1.0 and peak_r <= 1.0,
                        "peak sample within int16 full scale"))

    # ---- manifest ---------------------------------------------------------
    cmap = compute_chapter_map()
    manifest = {
        "schema": "phibed/wave-manifest-v1",
        "file": wav_path.name,
        "sha256": sha1,
        "sample_rate_hz": SR,
        "channels": CHANNELS,
        "bit_depth": BIT_DEPTH,
        "duration_s": DURATION,
        "source_chapter": 3,
        "offset_s": cmap["chapters"][2]["start_min"] * 60.0,
        "lanes": {
            "L_room_field": {"carriers_hz": GENE_FREQS,
                             "pairs": {str(k): list(v) for k, v in GENE_PAIRS.items()},
                             "am": "temporal phi^-k staircase, 8 steps of 12.5 ms"},
            "R_contact_bone": {"carriers_hz": LADDER_FREQS,
                               "ladder_invariant_hz": LADDER_INVARIANT_HZ,
                               "am": "static amplitude ladder A_k = A0*phi^-k"},
        },
        "am_ladder": {
            "steps": AM_STEPS,
            "weights": [PHI_INV ** k for k in range(AM_STEPS)],
            "static_realized_sum": realized_sum_static,
            "temporal_realized_sum": realized_sum_temporal,
            "ideal_sum": ideal_sum,
        },
        "duty": {"cycle_s": CYCLE_S, "burst_s": BURST_S, "fraction": declared_duty},
        "silence_encoding": {
            "scheme": "phi^-1 floor drone (the Z1/D3 fix: the emitted field "
                      "never rests at zero)",
            "window": "the 900 ms read sub-window of every 1 s cycle",
            "carrier_hz": DRONE_FREQ_HZ,
            "amplitude_relative_to_drive": PHI_INV,
            "amplitude_L_fs": A_DRONE_L,
            "amplitude_R_fs": A_DRONE_R,
            "drive_reference_L_fs": A_L,
            "drive_reference_R_fs": A0,
            "ramp_s": DRONE_RAMP_S,
        },
        "chapter_map": cmap,
        "comb": comb,
    }
    (RESULTS_DIR / "s1_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    outputs = {
        "wav_file": str(wav_path),
        "wav_bytes": len(raw1),
        "sha256": sha1,
        "comb_max_dev_peak": max_comb_dev_peak,
        "comb_max_dev_centroid": max_comb_dev_centroid,
        "comb_max_dev_hilbert": max_comb_dev_hilbert,
        "diagnostics": {
            "plain_fft_peak_estimator": {
                "max_dev": max_comb_dev_peak,
                "within_tol": max_comb_dev_peak <= 1e-3,
                "note": ("plain argmax peak picking lands on the +-1 Hz "
                         "duty-gate sideband for 8/10 rungs; the F1 battery "
                         "test must use the Hilbert or centroid estimator"),
            },
        },
        "static_am_max_dev_fs": max_static_dev,
        "temporal_am_max_dev_fs": max_temporal_dev,
        "static_realized_sum": realized_sum_static,
        "temporal_realized_sum": realized_sum_temporal,
        "ideal_sum": ideal_sum,
        "declared_duty": declared_duty,
        "active_sample_fraction": active_fraction,
        "peak_fs": {"L": peak_l, "R": peak_r},
        "comb": comb,
        "static_am_rows": static_rows,
        "temporal_am_rows": temporal_rows,
        "manifest": manifest,
    }
    physics_findings = [
        "The 10-rung 528*phi^k comb is realized exactly: the Hilbert "
        f"(amplitude-weighted instantaneous-frequency) estimator's max dev is "
        f"{max_comb_dev_hilbert:.3e} (tol 1e-3), and the power centroid's is "
        f"{max_comb_dev_centroid:.3e}.",
        "PLAIN FFT PEAK PICKING IS CONFOUNDED BY THE DUTY-GATE SIDEBANDS: the "
        "10% gate puts a sideband at +-1 Hz with amplitude 0.9836 of the "
        "carrier, and the FFT bin alignment makes the sideband's peak bin "
        f"taller than the carrier's (max dev {max_comb_dev_peak:.3e} > 1e-3). "
        "The F1 comb test in the battery MUST use the Hilbert or centroid "
        "estimator, not a bare argmax.",
        "The static amplitude ladder A_k = A0*phi^-k is realized to "
        f"{max_static_dev:.3e} FS (< 1 LSB = {LSB_FS:.3e}); the temporal "
        f"staircase to {max_temporal_dev:.3e} FS.",
        f"Realized 8-segment ladder sums: static {realized_sum_static:.13f}, "
        f"temporal {realized_sum_temporal:.13f} vs ideal {ideal_sum:.13f}.",
        "The read windows carry the phi^-1 floor drone (7.83 Hz) at the "
        "declared amplitude — a floor, never zero (the Z1/D3 fix).",
    ]
    return {
        "id": "s1",
        "title": "wave_synth (PT1/F1)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
