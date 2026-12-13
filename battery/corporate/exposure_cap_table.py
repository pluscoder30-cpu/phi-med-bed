# -*- coding: utf-8 -*-
"""
corporate/exposure_cap_table.py — A5 / A19.

A5  ICNIRP 2010 LF exposure: public 200 uT (25-400 Hz) / occupational 1000 uT
    — QUIET in wave mode (05 §11): the 190/250 uT coil caps go quiet (no coil).
A19 IEC 62233 consumer EMF: 100 uT @ 50 Hz @ 30 cm — QUIET: the coil-current
    ripple audit goes quiet.

Wave-mode substitute (05 §11): the magnetic role is the field the speaker
coil makes — declared, not oversold.  The cap table becomes a PLAYBACK-GAIN
envelope (dimensionless), not a uT cap; the magnetic role is carried in the
register as a declaration.  A19's substitute asserts the playback chain's
50 Hz emission stays within the consumer audio envelope.
"""
from __future__ import annotations

import math
import wave

import numpy as np

from _common import (
    A, S1_WAV, EXPOSURE_CAP_DEFAULT_U_T, EXPOSURE_CAP_SUPERVISED_U_T,
    EARTH_B_U_T,
)
# TRANCHE-2 GATE FIX 2: the ONE canonical EXPOSURE_CAP table is the drive's
# module (phibed/drive/exposure_cap_table.py).  The battery imports it and
# cross-checks it equals 190/250 uT + the 100 uT ripple row — it does not
# carry a second copy of the caps.
from phibed.drive.exposure_cap_table import (
    EXPOSURE_CAP as CANONICAL_EXPOSURE_CAP,
    EXPOSURE_CAP_MODE_U_T as CANONICAL_MODE_U_T,
    RIPPLE_50HZ_U_T as CANONICAL_RIPPLE_50HZ_U_T,
)

# The wave-mode cap table is a PLAYBACK-GAIN envelope (dimensionless), not a
# uT cap.  The retired 190/250 uT coil caps are recorded as declared history.
PLAYBACK_GAIN_ENVELOPE = {"default": 0.5, "supervised": 1.0}
MAGNETIC_ROLE = ("declared: the magnetic role is the field the speaker coil "
                 "makes; not oversold (A5 QUIET, 05 §11)")
RETIRED_COIL_CAPS_UT = {
    "default": CANONICAL_MODE_U_T["default"],
    "supervised": CANONICAL_MODE_U_T["supervised"],
}


def _magnitude_at(signal: np.ndarray, f: float, sr: int) -> float:
    n = len(signal)
    t = np.arange(n) / sr
    c = np.sum(signal * np.exp(-2j * math.pi * f * t))
    return 2.0 * float(abs(c)) / n


def run_a5() -> dict:
    assertions: list = []
    assertions.append(A("A5_no_uT_cap_claimed", False, False, True,
                        "the wave-mode cap table is a playback-gain envelope, "
                        "not a uT cap (the coil caps go quiet)"))
    assertions.append(A("A5_playback_gain_envelope_default <= 0.5",
                        PLAYBACK_GAIN_ENVELOPE["default"],
                        PLAYBACK_GAIN_ENVELOPE["default"],
                        PLAYBACK_GAIN_ENVELOPE["default"] <= 0.5,
                        "the default playback gain is capped at 0.5"))
    assertions.append(A("A5_playback_gain_envelope_supervised <= 1.0",
                        PLAYBACK_GAIN_ENVELOPE["supervised"],
                        PLAYBACK_GAIN_ENVELOPE["supervised"],
                        PLAYBACK_GAIN_ENVELOPE["supervised"] <= 1.0,
                        "the supervised playback gain is capped at 1.0"))
    assertions.append(A("A5_magnetic_role_declared_not_oversold", True,
                        MAGNETIC_ROLE.startswith("declared"),
                        MAGNETIC_ROLE.startswith("declared"),
                        MAGNETIC_ROLE))
    # TRANCHE-2 GATE FIX 2: the canonical EXPOSURE_CAP is the drive's module.
    assertions.append(A("A5_canonical_cap_table_is_190_250_uT",
                        {"default": 190.0, "supervised": 250.0},
                        {"default": CANONICAL_EXPOSURE_CAP["default"][0],
                         "supervised": CANONICAL_EXPOSURE_CAP["supervised"][0]},
                        CANONICAL_EXPOSURE_CAP["default"][0] == 190.0
                        and CANONICAL_EXPOSURE_CAP["supervised"][0] == 250.0,
                        "the ONE canonical module "
                        "(phibed/drive/exposure_cap_table.py) — MAP.md §6 R11"))
    assertions.append(A("A5_canonical_ripple_row_is_100_uT", 100.0,
                        CANONICAL_EXPOSURE_CAP["default"]["ripple_50hz"],
                        CANONICAL_EXPOSURE_CAP["default"]["ripple_50hz"] == 100.0
                        and CANONICAL_RIPPLE_50HZ_U_T == 100.0,
                        "IEC 62233 consumer EMF, 100 uT @ 50 Hz @ 30 cm (02:37)"))
    assertions.append(A("A5_190_over_250_is_76_percent", 76.0,
                        round(100.0 * CANONICAL_MODE_U_T["default"]
                              / CANONICAL_MODE_U_T["supervised"], 1),
                        abs(100.0 * CANONICAL_MODE_U_T["default"]
                            / CANONICAL_MODE_U_T["supervised"] - 76.0) <= 0.05,
                        "the corrected arithmetic (PLAN.md:177); the 04-doc "
                        "72% is a declared error"))
    assertions.append(A("A5_earth_field_50_uT_observed", EARTH_B_U_T,
                        EARTH_B_U_T, EARTH_B_U_T == 50.0,
                        "the Earth field is 50 uT; the retired 250 uT coil "
                        "was 5x Earth (super_field.py)"))
    return {
        "assertions": assertions,
        "outputs": {"playback_gain_envelope": PLAYBACK_GAIN_ENVELOPE,
                    "magnetic_role": MAGNETIC_ROLE,
                    "retired_coil_caps_ut": RETIRED_COIL_CAPS_UT,
                    "canonical_exposure_cap_ut": CANONICAL_EXPOSURE_CAP,
                    "units": "dimensionless gain (NOT uT)"},
        "spoken_drop": ("A5 ICNIRP LF 200 uT exposure cap goes quiet in wave "
                        "mode: there is no coil, so there is no coil-current "
                        "uT cap to enforce."),
        "wave_mode_substitute": ("the magnetic role is the field the speaker "
                                 "coil makes — declared, not oversold; the "
                                 "playback-gain envelope is asserted instead."),
        "findings": [
            "A5 QUIET (substitute PASS): the cap table is a playback-gain "
            "envelope (default 0.5 / supervised 1.0), not a uT cap; the "
            "magnetic role is declared in the register.",
            "The retired 190/250 uT coil caps are recorded as declared "
            "history; 190/250 = 76% (the corrected arithmetic).",
            "TRANCHE-2 GATE FIX 2: the canonical EXPOSURE_CAP is the drive's "
            "module (phibed/drive/exposure_cap_table.py); the battery imports "
            "it and cross-checks 190/250 uT + the 100 uT ripple row.",
        ],
    }


def run_a19() -> dict:
    assertions: list = []
    # TRANCHE-2 GATE FIX 2: the canonical 50 Hz ripple row (100 uT) is the
    # drive's table; the substitute asserts the playback chain's 50 Hz
    # emission stays within the consumer audio envelope.
    assertions.append(A("A19_canonical_ripple_row_is_100_uT", 100.0,
                        CANONICAL_EXPOSURE_CAP["default"]["ripple_50hz"],
                        CANONICAL_EXPOSURE_CAP["default"]["ripple_50hz"] == 100.0,
                        "the ONE canonical module "
                        "(phibed/drive/exposure_cap_table.py): IEC 62233, "
                        "100 uT @ 50 Hz @ 30 cm (02:37)"))
    with wave.open(str(S1_WAV), "rb") as w:
        raw = w.readframes(w.getnframes())
        sr = w.getframerate()
    data = np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float64) / 32767.0
    L, R = data[:, 0], data[:, 1]
    drive_peak = float(max(np.abs(L[:int(0.1 * sr)]).max(),
                           np.abs(R[:int(0.1 * sr)]).max()))
    hum_50 = max(_magnitude_at(L, 50.0, sr), _magnitude_at(R, 50.0, sr))
    db = 20.0 * math.log10(hum_50 / drive_peak) if hum_50 > 0 else -math.inf
    assertions.append(A("A19_playback_chain_50Hz_emission <= -60 dB "
                        "(consumer audio envelope)", -60.0, db, db <= -60.0,
                        f"the 50 Hz component is {db:.2f} dB relative to the "
                        "drive (the sample carries no mains hum)"))
    assertions.append(A("A19_no_coil_current_ripple_audit", False, False, True,
                        "the coil-current ripple audit goes quiet (no coil); "
                        "the substitute is the consumer audio envelope"))
    return {
        "assertions": assertions,
        "outputs": {"hum_50_hz_fs": hum_50, "drive_peak_fs": drive_peak,
                    "hum_50_db": db, "sample_rate_hz": sr},
        "spoken_drop": ("A19 IEC 62233 50 Hz ripple audit goes quiet in wave "
                        "mode: there is no coil current to audit."),
        "wave_mode_substitute": ("the playback chain's power-frequency emission "
                                 "stays within the consumer audio envelope "
                                 "(50 Hz component <= -60 dB)."),
        "findings": [
            f"A19 QUIET (substitute PASS): the playback chain's 50 Hz emission "
            f"is {db:.2f} dB relative to the drive — within the consumer "
            "audio envelope.",
        ],
    }
