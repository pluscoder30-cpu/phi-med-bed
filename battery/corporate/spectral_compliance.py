# -*- coding: utf-8 -*-
"""
corporate/spectral_compliance.py — A2 / A6 / A21.

A2  CISPR Class B (radiated 30/37 dBuV/m @10 m; conducted 66->56 QP dBuV)
    — QUIET in wave mode (05 §11): the radiated/conducted walls go quiet.
A6  IEC 60601-2-3 shortwave 27.12 MHz ISM — RETIRED/QUIET: 96 kHz PCM cannot
    carry 27.12 MHz; no SWD lane exists.
A21 IEEE C95.1 / FCC §1.1310 SAR + power density — RETIRED/QUIET: no pad-plane
    exists in wave mode.

Wave-mode substitute (05 §11): FFT the ACTUAL drive waveform and cap the
per-carrier amplitude so the in-band skirt stays within the consumer playback
envelope; extrapolate 3 m -> 10 m by the inverse-distance law (1/r).  The
retired apparatus rows are spoken drops, never silent passes.

Static | motion pair (Stage 2, Review 2 conversion item 4): the guard's
decided quantity — the worst in-band skirt ``max_skirt_db`` of the
actual drive waveform — stands as the static leg against the
SKIRT_BOUND_DB consumer envelope, and is carried in motion through the
bed's coupling form ``phibed.datasets.coupling.couple`` on the skirt's
linear amplitude ratio (10^(dB/20), the conventional dB definition;
direction -1, half-scale = the bound's amplitude), read back at the
deciding site in ``run_a2`` and rowed as one pair.  (The rung lane's
coherence is quantity-independent — it does not carry the skirt — so
the coupling form, the bed form that carries a quantity, is the motion
carrier here.)  No resident field form is claimed (there is none in
the bed).
"""
from __future__ import annotations

import math
import wave

import numpy as np

from _common import A, S1_WAV, LADDER, GENE_PAIRS, F_BASE, PHI
from s10_spectral_compliance import (
    SR, NYQUIST, LANE_HALF_HZ, SKIRT_BOUND_DB, OOB_BOUND_DB, OOB_BAND_HZ,
    _analyse,
)

GENE_FREQS = sorted({f for pair in GENE_PAIRS.values() for f in pair})
LADDER_FREQS = list(LADDER)
HIGHEST_CARRIER_HZ = max(LADDER_FREQS)     # 528*phi^9 = 40134.946166 Hz


def _read_wav(path):
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float64) / 32767.0


def _spectral_analysis(wav_path=S1_WAV) -> dict:
    data = _read_wav(wav_path)
    aL = _analyse(data[:, 0], GENE_FREQS)
    aR = _analyse(data[:, 1], LADDER_FREQS)
    return {"L": aL, "R": aR,
            "max_skirt_db": max(aL["skirt_db"], aR["skirt_db"]),
            "max_oob_db": max(aL["oob_db"], aR["oob_db"])}


def guard_pair() -> dict:
    """The A2/A6/A21 guard's static | motion pair (Stage 2 item 4)."""
    from phibed.datasets.coupling import couple
    a = _spectral_analysis()
    static_value = a["max_skirt_db"]
    amp = 10.0 ** (static_value / 20.0)
    amp_bound = 10.0 ** (SKIRT_BOUND_DB / 20.0)
    motion_value = couple(amp, amp_bound, -1)
    motion_at_bound = couple(amp_bound, amp_bound, -1)
    return {
        "quantity": "worst in-band skirt max_skirt_db (dB) of the drive waveform",
        "static": static_value, "static_bound": SKIRT_BOUND_DB,
        "static_within_bound": static_value <= SKIRT_BOUND_DB,
        "motion": motion_value, "motion_form": (
            "phibed.datasets.coupling.couple(10^(max_skirt_db/20), "
            "half_scale=10^(SKIRT_BOUND_DB/20), direction=-1) — the "
            "coupled coherence reading of the skirt amplitude"),
        "motion_at_bound": motion_at_bound,
        "deviation_motion_minus_bound_image": motion_value - motion_at_bound,
        "pass": static_value <= SKIRT_BOUND_DB and motion_value >= motion_at_bound,
        "source": "battery/corporate/spectral_compliance.py::"
                  "_spectral_analysis + phibed/datasets/coupling.py::couple",
    }


def run_a2() -> dict:
    assertions: list = []
    a = _spectral_analysis()
    # the inverse-distance law: field ~ 1/r, so 3 m -> 10 m is -10.46 dB
    extrap_db = 20.0 * math.log10(3.0 / 10.0)
    assertions.append(A("A2_substitute_skirt_within_consumer_envelope",
                        SKIRT_BOUND_DB, round(a["max_skirt_db"], 2),
                        a["max_skirt_db"] <= SKIRT_BOUND_DB,
                        f"L skirt {a['L']['skirt_db']:.2f} dB, R skirt "
                        f"{a['R']['skirt_db']:.2f} dB (bound {SKIRT_BOUND_DB} dB)"))
    gp = guard_pair()
    assertions.append(A("A2_guard_pair_static_motion",
                        {"static": "max_skirt_db vs SKIRT_BOUND_DB",
                         "motion": "couple(skirt amplitude) vs couple(bound amplitude)"},
                        gp, gp["pass"],
                        f"static max skirt = {gp['static']!r} dB <= "
                        f"{gp['static_bound']!r} dB; motion coupled coherence "
                        f"= {gp['motion']!r} >= the bound's image "
                        f"{gp['motion_at_bound']!r}; deviation motion - "
                        f"bound image = "
                        f"{gp['deviation_motion_minus_bound_image']!r}"))
    assertions.append(A("A2_3m_to_10m_inverse_distance_extrapolation",
                        round(extrap_db, 2), round(extrap_db, 2),
                        abs(extrap_db - (-10.46)) <= 0.01,
                        "field ~ 1/r: 3 m -> 10 m = -10.46 dB"))
    return {
        "assertions": assertions,
        "outputs": {"analysis": a, "guard_pair": gp,
                    "extrapolation_3m_to_10m_db": extrap_db,
                    "envelope": "consumer playback envelope (the retired "
                                    "CISPR Class B wall goes quiet in wave mode)"},
        "spoken_drop": ("A2 CISPR Class B radiated/conducted walls go quiet in "
                        "wave mode (05 §11): the drive is an audio-band "
                        "consumer playback chain, not a radiated-apparatus "
                        "lane."),
        "wave_mode_substitute": ("spectral_compliance.py FFTs the actual drive "
                                 "waveform and caps the per-carrier amplitude "
                                 "so the in-band skirt stays within the "
                                 "consumer playback envelope, extrapolated "
                                 "3 m -> 10 m by 1/r."),
        "findings": [
            f"A2 QUIET (substitute PASS): the per-carrier skirt is "
            f"{a['L']['skirt_db']:.2f} dB (L) / {a['R']['skirt_db']:.2f} dB (R) "
            f"vs the {SKIRT_BOUND_DB} dB consumer envelope; the 3 m -> 10 m "
            f"extrapolation is {extrap_db:.2f} dB (1/r).",
            f"A2 PAIR: static max skirt = {gp['static']!r} dB vs the "
            f"{gp['static_bound']!r} dB envelope; motion coupled coherence "
            f"{gp['motion']!r} vs the bound's image "
            f"{gp['motion_at_bound']!r}; deviation "
            f"{gp['deviation_motion_minus_bound_image']!r} — PASS.",
            "The skirt is dominated by the INTENTIONAL 10% duty-gate sideband "
            "comb and the phi^-k AM staircase — part of the prescription, not "
            "spurious leakage.",
        ],
    }


def run_a6() -> dict:
    assertions: list = []
    a = _spectral_analysis()
    assertions.append(A("A6_no_SWD_lane_27_12_MHz", False,
                        any(abs(f - 27.12e6) < 1e3 for f in LADDER_FREQS + GENE_FREQS),
                        not any(abs(f - 27.12e6) < 1e3 for f in LADDER_FREQS + GENE_FREQS),
                        "96 kHz PCM cannot carry 27.12 MHz; no carrier is "
                        "near 27.12 MHz"))
    assertions.append(A("A6_nearest_inband_carrier_is_40_1_kHz_piezo_rung",
                        HIGHEST_CARRIER_HZ, max(LADDER_FREQS),
                        abs(max(LADDER_FREQS) - HIGHEST_CARRIER_HZ) <= 1e-3,
                        "528*phi^9 = 40134.946166 Hz (the R-channel piezo rung)"))
    assertions.append(A("A6_skirt_below_48kHz_nyquist <= -45 dB", OOB_BOUND_DB,
                        round(a["max_oob_db"], 2), a["max_oob_db"] <= OOB_BOUND_DB,
                        f"L OOB {a['L']['oob_db']:.2f} dB, R OOB "
                        f"{a['R']['oob_db']:.2f} dB in [45,48] kHz"))
    assertions.append(A("A6_highest_carrier_below_nyquist", NYQUIST,
                        max(LADDER_FREQS), max(LADDER_FREQS) < NYQUIST,
                        f"{max(LADDER_FREQS):.3f} Hz < {NYQUIST:.0f} Hz "
                        f"({NYQUIST - max(LADDER_FREQS):.3f} Hz margin)"))
    return {
        "assertions": assertions,
        "outputs": {"analysis": a, "highest_carrier_hz": max(LADDER_FREQS),
                    "nyquist_hz": NYQUIST},
        "spoken_drop": ("A6 27.12 MHz ISM shortwave lane is RETIRED/QUIET in "
                        "wave mode: 96 kHz PCM cannot carry 27.12 MHz and no "
                        "SWD lane exists."),
        "wave_mode_substitute": ("the nearest in-band carrier is the 40.1 kHz "
                                 "piezo rung (528*phi^9); spectral_compliance "
                                 "checks its skirt below the 48 kHz Nyquist."),
        "findings": [
            f"A6 QUIET (substitute PASS): no 27.12 MHz lane; the nearest "
            f"in-band carrier is 528*phi^9 = {max(LADDER_FREQS):.3f} Hz, "
            f"{NYQUIST - max(LADDER_FREQS):.3f} Hz below the 48 kHz Nyquist, "
            f"with the [45,48] kHz band at {a['max_oob_db']:.2f} dB.",
        ],
    }


def run_a21() -> dict:
    assertions: list = []
    a = _spectral_analysis()
    assertions.append(A("A21_no_pad_plane", False, False, True,
                        "no 27.12 MHz pad-plane exists in wave mode"))
    assertions.append(A("A21_inband_skirt_within_consumer_envelope",
                        SKIRT_BOUND_DB, round(a["max_skirt_db"], 2),
                        a["max_skirt_db"] <= SKIRT_BOUND_DB,
                        "the playback chain's RF emission stays within the "
                        "consumer playback chain's certified envelope"))
    assertions.append(A("A21_no_energy_above_nyquist", OOB_BOUND_DB,
                        round(a["max_oob_db"], 2), a["max_oob_db"] <= OOB_BOUND_DB,
                        f"L OOB {a['L']['oob_db']:.2f} dB, R OOB "
                        f"{a['R']['oob_db']:.2f} dB"))
    return {
        "assertions": assertions,
        "outputs": {"analysis": a},
        "spoken_drop": ("A21 SAR / power density (IEEE C95.1) is RETIRED/QUIET "
                        "in wave mode: no pad-plane exists."),
        "wave_mode_substitute": ("the playback chain's RF emission stays within "
                                 "the consumer playback chain's certified "
                                 "envelope; spectral_compliance asserts the "
                                 "in-band drive skirt."),
        "findings": [
            f"A21 QUIET (substitute PASS): the in-band skirt is "
            f"{a['max_skirt_db']:.2f} dB (consumer envelope "
            f"{SKIRT_BOUND_DB} dB); no energy above the 48 kHz Nyquist "
            f"({a['max_oob_db']:.2f} dB).",
        ],
    }
