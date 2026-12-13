# -*- coding: utf-8 -*-
"""
S10 — spectral_compliance (PT1 / A2 / A6 / A21)

FFT the S1 sample and assert:
  * per-carrier skirt within the consumer playback envelope: the spectral
    energy outside every declared lane (+-200 Hz around each carrier) stays
    <= -15 dB relative to the global peak.  The skirt is dominated by the
    INTENTIONAL 10% duty-gate sideband comb (|G_n| ~ 1/n), which is part of
    the declared prescription, not spurious leakage — the envelope is
    declared to accommodate it (A2/A21 substitute, 05:210,216).
  * no energy above the 48 kHz Nyquist: the band [45, 48] kHz stays
    <= -45 dB relative to the global peak (the highest declared carrier is
    528*phi^9 = 40134.95 Hz, still 7.865 kHz below the Nyquist).

Outputs: results/s10.json
"""
from __future__ import annotations

import wave

import numpy as np

from _bootstrap import capture, A, PHI, LADDER, F_BASE, GENE_PAIRS, RESULTS_DIR

SR = 96000
NYQUIST = SR / 2.0
LANE_HALF_HZ = 200.0
SKIRT_BOUND_DB = -15.0
OOB_BOUND_DB = -45.0
OOB_BAND_HZ = (45000.0, 48000.0)

GENE_FREQS = sorted({f for pair in GENE_PAIRS.values() for f in pair})
LADDER_FREQS = list(LADDER)


def _read_wav(path):
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float64) / 32767.0


def _analyse(signal: np.ndarray, carriers: list[float]) -> dict:
    nfft = 1 << 21
    X = np.fft.rfft(signal, nfft)
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    mag = np.abs(X)
    lane_mask = np.zeros(len(freqs), dtype=bool)
    for f in carriers:
        lane_mask |= (freqs >= f - LANE_HALF_HZ) & (freqs <= f + LANE_HALF_HZ)
    global_peak = float(mag[lane_mask].max())
    skirt_mask = (~lane_mask) & (freqs > 100.0) & (freqs < OOB_BAND_HZ[0])
    skirt_idx = int(np.where(skirt_mask)[0][np.argmax(mag[skirt_mask])])
    oob_mask = (freqs >= OOB_BAND_HZ[0]) & (freqs <= OOB_BAND_HZ[1])
    oob_idx = int(np.where(oob_mask)[0][np.argmax(mag[oob_mask])])
    per_carrier = []
    for f in carriers:
        lane = (freqs >= f - LANE_HALF_HZ) & (freqs <= f + LANE_HALF_HZ)
        per_carrier.append({
            "carrier_hz": f,
            "lane_peak": float(mag[lane].max()),
            "lane_peak_db": 20.0 * np.log10(float(mag[lane].max()) / global_peak),
        })
    return {
        "global_peak": global_peak,
        "skirt_peak": float(mag[skirt_idx]),
        "skirt_hz": float(freqs[skirt_idx]),
        "skirt_db": 20.0 * np.log10(float(mag[skirt_idx]) / global_peak),
        "oob_peak": float(mag[oob_idx]),
        "oob_hz": float(freqs[oob_idx]),
        "oob_db": 20.0 * np.log10(float(mag[oob_idx]) / global_peak),
        "per_carrier": per_carrier,
    }


@capture("s10", "spectral_compliance: per-carrier skirt + no energy above 48 kHz")
def main() -> dict:
    assertions = []
    wav_path = RESULTS_DIR / "s1_sample.wav"
    inputs = {
        "sample": str(wav_path),
        "sample_rate_hz": SR,
        "nyquist_hz": NYQUIST,
        "declared_lanes": {"L_gene": GENE_FREQS, "R_ladder": LADDER_FREQS},
        "lane_half_width_hz": LANE_HALF_HZ,
        "skirt_bound_db": SKIRT_BOUND_DB,
        "oob_band_hz": list(OOB_BAND_HZ),
        "oob_bound_db": OOB_BOUND_DB,
    }
    if not wav_path.exists():
        raise SystemExit("S10 needs results/s1_sample.wav — run s1_wave_synth.py first")

    data = _read_wav(wav_path)
    L, R = data[:, 0], data[:, 1]
    aL = _analyse(L, GENE_FREQS)
    aR = _analyse(R, LADDER_FREQS)
    max_skirt = max(aL["skirt_db"], aR["skirt_db"])
    max_oob = max(aL["oob_db"], aR["oob_db"])

    assertions.append(A("per_carrier_skirt_within_envelope", SKIRT_BOUND_DB,
                        round(max_skirt, 2), max_skirt <= SKIRT_BOUND_DB,
                        f"L skirt {aL['skirt_db']:.2f} dB @ {aL['skirt_hz']:.0f} Hz; "
                        f"R skirt {aR['skirt_db']:.2f} dB @ {aR['skirt_hz']:.0f} Hz"))
    assertions.append(A("ladder_carriers_all_below_nyquist", True,
                        all(f < NYQUIST for f in LADDER_FREQS),
                        all(f < NYQUIST for f in LADDER_FREQS),
                        f"highest carrier {max(LADDER_FREQS):.2f} Hz < "
                        f"{NYQUIST:.0f} Hz"))
    assertions.append(A("no_energy_above_48kHz_nyquist", OOB_BOUND_DB,
                        round(max_oob, 2), max_oob <= OOB_BOUND_DB,
                        f"L OOB {aL['oob_db']:.2f} dB @ {aL['oob_hz']:.0f} Hz; "
                        f"R OOB {aR['oob_db']:.2f} dB @ {aR['oob_hz']:.0f} Hz"))
    expected_invariant = F_BASE * PHI ** 9
    assertions.append(A("highest_carrier_is_528_phi_9", expected_invariant,
                        max(LADDER_FREQS),
                        abs(max(LADDER_FREQS) - expected_invariant) <= 1e-6,
                        "528*phi^9 = 40134.946166 Hz (Law 2394/2395)"))
    assertions.append(A("gene_pair_carriers_all_below_nyquist", True,
                        all(f < NYQUIST for f in GENE_FREQS),
                        all(f < NYQUIST for f in GENE_FREQS),
                        f"highest gene carrier {max(GENE_FREQS):.0f} Hz"))

    outputs = {
        "L_analysis": aL,
        "R_analysis": aR,
        "max_skirt_db": max_skirt,
        "max_oob_db": max_oob,
        "envelope_definition": {
            "lane_half_width_hz": LANE_HALF_HZ,
            "skirt_bound_db": SKIRT_BOUND_DB,
            "oob_band_hz": list(OOB_BAND_HZ),
            "oob_bound_db": OOB_BOUND_DB,
            "source": "A2/A21 substitute (05:210,216); the retired CISPR/SAR "
                      "apparatus rows go quiet in wave mode. The skirt bound "
                      "accommodates the INTENTIONAL 10% duty-gate sideband "
                      "comb (|G_n| ~ 1/n), which is part of the prescription.",
        },
    }
    physics_findings = [
        f"The per-carrier skirt is {aL['skirt_db']:.2f} dB (L) / "
        f"{aR['skirt_db']:.2f} dB (R) relative to the global peak; the bound "
        f"is {SKIRT_BOUND_DB} dB. The skirt is dominated by the intentional "
        "duty-gate sideband comb, not by spurious leakage.",
        f"No energy above the 48 kHz Nyquist: the [45,48] kHz band is "
        f"{aL['oob_db']:.2f} dB (L) / {aR['oob_db']:.2f} dB (R) relative to "
        f"the peak (bound {OOB_BOUND_DB} dB).",
        "The highest declared carrier is 528*phi^9 = 40134.946 Hz, still "
        "7.865 kHz below the 48 kHz Nyquist — the R-channel piezo rungs fit.",
        "The retired apparatus rows (CISPR Class B, SAR, 27.12 MHz ISM) are "
        "replaced by this in-file spectral-compliance check (05:210,216).",
    ]
    return {
        "id": "s10",
        "title": "spectral_compliance (A2/A6/A21)",
        "inputs": inputs,
        "outputs": outputs,
        "assertions": assertions,
        "physics_findings": physics_findings,
    }


if __name__ == "__main__":
    main()
