# -*- coding: utf-8 -*-
"""
gen/gen_phi_one.py — PT1: the PHI_ONE wave generator (BUILD_PLAN Task 1).

Deterministically synthesizes the 60-minute stereo master
``wave/PHI_ONE_MASTER.wav`` — the pharmacy in one file (05_WAVE_CLI_DEVICE §3)
— plus the two declared derivations (48 kHz room-lane copy, 30-min sleep crop),
and the hash-bound manifest ``gen/PHI_ONE_MANIFEST.md`` (+ ``.json``).

Inputs (05 §3):
  * ``engine.phi_laws.ladder_frequencies(n=10)`` — the 10-rung 528*phi^k comb
    (the invariant 528*phi^9 = 40134.946166 Hz is asserted INSIDE the ladder
    module; ``em-feild/phi_constants.phi_ladder`` defaults to 8 rungs and
    asserts nothing — it is NOT the generator's source of truth);
  * the sourced gene sheets (04_GENOME_DATA / GENE_HARMONIZATION_MASTER_KEY):
    the 528-shift pairs 594/528, 702/528, 888/528, 943/528, 1056/528;
  * ``19_COMPLETE_COMPENDIUM.md`` (the phi-ladder + the constants);
  * ``01_PHI_COMPOSITION_RULES.md`` (golden-section pacing, climax 61.8 %);
  * the declared chapter weights (05 §3: ch1 = k4 ... ch5 = k0;
    6.1 / 9.9 / 16.0 / 25.9 / 42.0 %).

Anchors (corrected arithmetic only, RESEARCH §0 / BUILD_PLAN §0):
  * ``C_CRIT := 0.563263`` is bound from ``engine.constants``; the WRONG
    ``phi_constants.C_CRIT`` (= PHI_INV = 0.618) is never imported (MAP R2).
  * ``7.83*phi^6 = 140.5036 Hz``; ``528*phi^8 = 24804.76 Hz``;
    ``528*phi^7 = 15330.19 Hz``; ``190/250 = 76 %``.

The synthesis is VECTORIZED numpy (chunked): the full master is 3.456e8
frames/channel; a naive per-sample loop would take ~24 h.  The chunked
vectorized render runs in minutes and never holds more than one chunk in RAM.

Format: 96 kHz / 16-bit PCM / 2 ch / 60 min (05 §3).
  L = room-field lane (gene pairs + Schumann ladder)
  R = contact/bone lane (the 528*phi^k comb, incl. the 24.8/40.1 kHz rungs)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
import wave
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# sys.path bootstrap (MAP.md §3 build prerequisite, R14)
#   32_PHI_PHYSICS/em-feild/  -> flat phi_constants
#   32_PHI_PHYSICS/XRF/       -> engine/ package
# ---------------------------------------------------------------------------
_HERE = Path(__file__).resolve().parent
CAMPAIGN_DIR = _HERE.parent
WAVE_DIR = CAMPAIGN_DIR / "wave"
WAVE_DIR.mkdir(parents=True, exist_ok=True)
_PHI_PHYSICS = Path(r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS")
# The campaign's OWN engine copy first (the campaign is self-contained);
# the estate's em-feild is the fallback when the copy is absent.
_EM_FEILD = CAMPAIGN_DIR / "em-feild"
if not _EM_FEILD.is_dir():
    _EM_FEILD = _PHI_PHYSICS / "em-feild"
for _p in (_EM_FEILD, _PHI_PHYSICS / "XRF"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import phi_constants as _pc            # noqa: E402
import engine.constants as _ec         # noqa: E402
import engine.phi_laws as _pl          # noqa: E402

# ---------------------------------------------------------------------------
# The corrected anchors (asserted at import — BUILD_PLAN §0)
# ---------------------------------------------------------------------------
PHI = _pc.PHI                          # 1.618033988749895
PHI_INV = _pc.PHI_INV                  # 0.6180339887498949
PHI_SQ = _pc.PHI_SQ                    # 2.618033988749895
PHI_SQ_INV = _pl.PHI_SQ_INV            # 0.3819660112501052
C_CRIT = _ec.C_CRIT                    # 0.563263  (NEVER phi_constants.C_CRIT)
F_BASE = _pl.BASE_FREQUENCY            # 528.0
LADDER = _pl.ladder_frequencies(n=10)  # 10 rungs; the invariant is asserted inside
LADDER_INVARIANT_HZ = _pl.LADDER_INVARIANT_HZ   # 40134.94616603813
GAMMA = 0.0118                         # Law 206, per cycle
#: The declared coherence target.  The source is the REAL GRAMMAR
#: (``AGENTS/gaia-unity/healing_transmission.py``: ``COHERENCE_TARGET = 0.95``),
#: which lives outside this tree — so it is bound here as a NAMED, ASSERTED
#: constant (never a bare literal in the manifest) and cross-checked by
#: ``campaign.anchors()``.
C_TARGET = 0.95
D_CAP = 1.0 - C_CRIT                   # 0.436737 (3D-008)
Q_CRIT = PHI_INV                       # Law 242
# The Fano BW tolerance (RESEARCH O1 / BUILD_PLAN §6): the named kappa=1
# step's ``tolerance = Fano-BW(gen)``; the build pins the default at 5 % of
# the gene target (the corpus's composition-verification tolerance,
# 01_PHI_COMPOSITION_RULES.md:271).  No numeric Fano Gamma is pinned anywhere
# in the corpus (Law 1371 gives the profile, not a value).
FANO_BW_FRACTION = 0.05

assert abs(C_CRIT - 0.563263) <= 1e-12, C_CRIT
assert _pc.C_EMERGENCE == C_CRIT, "phi_constants.C_EMERGENCE drifted"
assert abs(C_TARGET - 0.95) <= 1e-12, C_TARGET
assert abs(LADDER[-1] - 40134.946166) <= 1e-3, LADDER[-1]
assert abs(PHI - 1.618033988749895) <= 1e-15
# the WRONG constant is never used: record that it is the wrong number
_WRONG_C_CRIT = _pc.C_CRIT
assert abs(_WRONG_C_CRIT - PHI_INV) <= 1e-15, "phi_constants.C_CRIT changed"

SR = 96000
CHANNELS = 2
BIT_DEPTH = 16
FS = 32767.0                          # int16 full-scale reference
LSB_FS = 1.0 / FS                     # 3.0517578125e-5 FS (1 LSB)
DURATION_MIN = 60.0
DURATION_S = DURATION_MIN * 60.0      # 3600 s
CHUNK_S = 30.0                        # the vectorized render chunk

# ---------------------------------------------------------------------------
# The chapter map (05 §3: normalized phi^-k, ch1 = k4 ... ch5 = k0)
# ---------------------------------------------------------------------------
CHAPTER_NAMES = [
    "ch1 rung-0 / standby",
    "ch2 biocouple ceremony",
    "ch3 micro band",
    "ch4 macro band",
    "ch5 release / return",
]
CHAPTER_K = [4, 3, 2, 1, 0]
CHAPTER_WEIGHTS_ROUNDED = [6.1, 9.9, 16.0, 25.9, 42.0]   # 1 dp, sum 99.9 %


def exact_weights() -> list[float]:
    raw = [PHI_INV ** k for k in CHAPTER_K]
    s = sum(raw)
    return [w / s for w in raw]


def compute_chapter_map(duration_min: float = DURATION_MIN) -> dict:
    w = exact_weights()
    bounds = [0.0]
    for wi in w:
        bounds.append(bounds[-1] + wi * duration_min)
    bounds[-1] = duration_min
    chapters = []
    for i, name in enumerate(CHAPTER_NAMES):
        chapters.append({
            "index": i + 1,
            "name": name,
            "k": CHAPTER_K[i],
            "weight_exact": w[i],
            "weight_percent_1dp": round(w[i] * 100.0, 1),
            "start_min": bounds[i],
            "end_min": bounds[i + 1],
        })
    golden = PHI_INV * duration_min
    return {
        "duration_min": duration_min,
        "weights_exact": w,
        "weights_percent_1dp": [round(wi * 100.0, 1) for wi in w],
        "weights_rounded_sum_pct": round(sum(CHAPTER_WEIGHTS_ROUNDED), 1),
        "chapters": chapters,
        "golden_point_min": golden,
        "golden_point_chapter": _chapter_at(golden, chapters),
        "climax_event": {
            "name": "CLIMAX reprise (golden point)",
            "t_min": golden,
            "chapter": _chapter_at(golden, chapters),
        },
    }


def _chapter_at(t_min: float, chapters: list[dict]) -> int:
    for ch in chapters:
        if ch["start_min"] <= t_min < ch["end_min"]:
            return ch["index"]
    return chapters[-1]["index"]


# ---------------------------------------------------------------------------
# The lanes (05 §3; the sourced gene sheets; the 54 deck)
# ---------------------------------------------------------------------------
# The 528-shift gene pairs (04_DEVICE_DESIGN.md:58-62; RESEARCH §2)
GENE_PAIRS = {
    66:  (594.0, 528.0),
    174: (702.0, 528.0),
    360: (888.0, 528.0),
    415: (943.0, 528.0),
    528: (1056.0, 528.0),
}
GENE_FREQS = sorted({f for pair in GENE_PAIRS.values() for f in pair})
# [528.0, 594.0, 702.0, 888.0, 943.0, 1056.0]

# The 7.83*phi^n macro loops (54 deck n=0..10; 05 §3 ch4)
SCHUMANN_FREQS = [7.83 * PHI ** n for n in range(11)]

# Duty window (O2 default; 05 §3 ch3 / 04:144,159): 100 ms burst + 900 ms silence
CYCLE_S = 1.0
BURST_S = 0.10
AM_STEPS = 8
AM_STEP_S = BURST_S / AM_STEPS          # 12.5 ms
DUTY = BURST_S / CYCLE_S                # 0.10

# Amplitude references (the playback-gain envelope; the file never clips)
RMS_R = 0.10                            # R-channel total RMS at the ladder ref
RMS_L = 0.10                            # L-channel total RMS at AM step 0
_SUM_PHI_M2 = sum(PHI_INV ** (2 * k) for k in range(len(LADDER)))
A0 = RMS_R / math.sqrt(_SUM_PHI_M2 / 2.0)
LADDER_AMPS = [A0 * (PHI_INV ** k) for k in range(len(LADDER))]
A_GENE = RMS_L / math.sqrt(len(GENE_FREQS) / 2.0)
A_SCHUMANN = RMS_L / math.sqrt(len(SCHUMANN_FREQS) / 2.0)
A_FLOOR = 0.25                          # the rung-0 standby drone (whisper gain)
A_CER = 0.10                            # the biocouple ceremony RMS

# The chapter-3 read-window floor drone (the Z1/D3 fix).  The doctrine: zero
# does not exist — the dynamic binary waveform; zero is phi (a crossing, never
# a rest state).  The 900 ms read windows therefore carry the rung-0 ground
# state (7.83 Hz) at amplitude phi^-1 relative to the lane's drive reference
# (A_GENE on L, A0 on R) — a floor, never a null.  The drone is OFF during the
# 100 ms drive burst, so the comb / AM measurements are untouched; a 20 ms
# raised-cosine ramp at each window edge suppresses the step splatter.
DRONE_FREQ_HZ = 7.83                    # the rung-0 carrier (54 deck)
DRONE_RAMP_S = 0.020
A_DRONE_L = PHI_INV * A_GENE
A_DRONE_R = PHI_INV * A0

# ---------------------------------------------------------------------------
# The vectorized render
# ---------------------------------------------------------------------------
def _chapter_envelope(tm: np.ndarray, t0: float, t1: float,
                      attack: float = 0.08, decay: float = 0.08) -> np.ndarray:
    """A raised-cosine attack/decay envelope over [t0, t1]."""
    T = t1 - t0
    rel = tm - t0
    env = np.ones(len(tm))
    a = max(attack * T, 1e-9)
    d = max(decay * T, 1e-9)
    up = rel < a
    env[up] = 0.5 - 0.5 * np.cos(np.pi * rel[up] / a)
    dn = rel > T - d
    env[dn] = 0.5 + 0.5 * np.cos(np.pi * (rel[dn] - (T - d)) / d)
    return env


def render(t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Render the L/R lanes for an absolute-time array (vectorized).

    Every chapter is a superposition of carriers with its declared envelope;
    chapter 3 carries the 10 % duty read windows, which carry the phi^-1
    floor drone (the rung-0 ground state, 7.83 Hz) — the emitted field never
    rests at zero (the Z1/D3 fix; Law 171).
    """
    n = len(t)
    L = np.zeros(n)
    R = np.zeros(n)
    cmap = _CMAP
    b1 = cmap["chapters"][0]["end_min"] * 60.0
    b2 = cmap["chapters"][1]["end_min"] * 60.0
    b3 = cmap["chapters"][2]["end_min"] * 60.0
    b4 = cmap["chapters"][3]["end_min"] * 60.0
    golden = cmap["golden_point_min"] * 60.0
    t_end = DURATION_S

    # ---- ch1: rung-0 / standby (the never-off floor drone) ----------------
    m = t < b1
    if m.any():
        tm = t[m]
        L[m] = A_FLOOR * np.cos(2.0 * np.pi * 7.83 * tm)
        R[m] = A_FLOOR * np.cos(2.0 * np.pi * 7.83 * tm)

    # ---- ch2: biocouple ceremony (the Schumann ladder + the comb) --------
    m = (t >= b1) & (t < b2)
    if m.any():
        tm = t[m]
        env = _chapter_envelope(tm, b1, b2)
        sig = np.zeros(len(tm))
        for f in SCHUMANN_FREQS:
            sig += np.cos(2.0 * np.pi * f * tm)
        sig *= (A_CER * math.sqrt(2.0 / len(SCHUMANN_FREQS))) * env
        comb = np.zeros(len(tm))
        for k, f in enumerate(LADDER):
            comb += LADDER_AMPS[k] * np.cos(2.0 * np.pi * f * tm)
        L[m] = sig
        R[m] = comb * env

    # ---- ch3: micro band (gene pairs + comb, 10 % duty) ------------------
    m = (t >= b2) & (t < b3)
    if m.any():
        tm = t[m]
        rel = tm - b2
        # The step/duty indices are computed from the absolute time; a naive
        # floor() at an exact boundary is off by one sample because of
        # floating-point cancellation (tm - b2).  A 1 ns epsilon (<< 1 sample
        # = 10.4 us) pins the boundary sample to the correct side.
        eps = 1e-9
        b = np.floor((rel + eps) / CYCLE_S)
        tc = rel - b * CYCLE_S
        drive = (tc < BURST_S - eps).astype(np.float64)
        step = np.minimum(
            np.floor((tc + eps) / AM_STEP_S).astype(np.int64), AM_STEPS - 1)
        env = PHI_INV ** step
        # L: the 528-shift gene pairs with the temporal phi^-k AM staircase
        lm = np.zeros(len(tm))
        for f in GENE_FREQS:
            lm += np.cos(2.0 * np.pi * f * tm)
        lm *= (A_GENE * env * drive)
        # R: the 10-rung comb with the static phi^-k amplitude ladder
        rm = np.zeros(len(tm))
        for k, f in enumerate(LADDER):
            rm += LADDER_AMPS[k] * np.cos(2.0 * np.pi * f * tm)
        rm *= drive
        # The read-window floor drone (the Z1/D3 fix): the emitted field never
        # rests at zero.  The rung-0 ground state (7.83 Hz) runs during the
        # 900 ms read windows at amplitude phi^-1 relative to the lane's drive
        # reference (A_GENE on L, A0 on R).  A 20 ms raised-cosine ramp at each
        # window edge suppresses the step splatter; the drone is OFF during
        # the 100 ms drive burst, so the comb / AM measurements are untouched.
        silence = 1.0 - drive
        t_in = tc - BURST_S
        sil_len = CYCLE_S - BURST_S
        ramp = np.clip(np.minimum(t_in, sil_len - t_in) / DRONE_RAMP_S,
                       0.0, 1.0)
        ramp = 0.5 - 0.5 * np.cos(np.pi * ramp)
        drone_env = silence * ramp
        lm += A_DRONE_L * drone_env * np.cos(
            2.0 * np.pi * DRONE_FREQ_HZ * tm)
        rm += A_DRONE_R * drone_env * np.cos(
            2.0 * np.pi * DRONE_FREQ_HZ * tm)
        L[m] = lm
        R[m] = rm

    # ---- ch4: macro band (the 7.83*phi^n ladder loops + the comb) --------
    m = (t >= b3) & (t < b4)
    if m.any():
        tm = t[m]
        # the "loops": a slow phi-paced amplitude LFO on the Schumann ladder
        lfo = 0.7 + 0.3 * np.cos(2.0 * np.pi * (tm - b3) / (PHI * 60.0))
        lm = np.zeros(len(tm))
        for f in SCHUMANN_FREQS:
            lm += np.cos(2.0 * np.pi * f * tm)
        lm *= (A_SCHUMANN * lfo)
        rm = np.zeros(len(tm))
        for k, f in enumerate(LADDER):
            rm += LADDER_AMPS[k] * np.cos(2.0 * np.pi * f * tm)
        L[m] = lm
        R[m] = rm

    # ---- ch5: release / return (the climax + the rung-descent) -----------
    m = (t >= b4)
    if m.any():
        tm = t[m]
        # the build-up to the climax, the climax hold, then the stand-down
        build = np.clip((tm - b4) / max(golden - b4, 1e-9), 0.0, 1.0)
        env = 0.3 + 0.7 * build
        hold = (tm >= golden) & (tm < golden + 30.0)
        env[hold] = 1.0
        down = tm >= golden + 30.0
        frac = (tm[down] - (golden + 30.0)) / max(t_end - (golden + 30.0), 1e-9)
        env[down] = 1.0 - (1.0 - PHI_INV) * np.clip(frac, 0.0, 1.0)
        # L: the gene pairs + the Schumann ladder
        lm = np.zeros(len(tm))
        for f in GENE_FREQS:
            lm += np.cos(2.0 * np.pi * f * tm)
        for f in SCHUMANN_FREQS:
            lm += np.cos(2.0 * np.pi * f * tm)
        lm *= (A_GENE * math.sqrt(len(GENE_FREQS) /
                                  (len(GENE_FREQS) + len(SCHUMANN_FREQS)))
               * env)
        # R: the comb with the rung-descent (rung k turns off in phi order)
        rm = np.zeros(len(tm))
        n_rungs = len(LADDER)
        for k, f in enumerate(LADDER):
            t_off = golden + 30.0 + (n_rungs - 1 - k) * 60.0
            rung_env = 0.5 - 0.5 * np.tanh((tm - t_off) / 2.0)
            rm += LADDER_AMPS[k] * rung_env * np.cos(2.0 * np.pi * f * tm)
        rm *= env
        # the last 60 s: rung-0 standby only (the never-off floor)
        tail = tm >= t_end - 60.0
        if tail.any():
            lm[tail] = A_FLOOR * np.cos(2.0 * np.pi * 7.83 * tm[tail])
            rm[tail] = A_FLOOR * np.cos(2.0 * np.pi * 7.83 * tm[tail])
        L[m] = lm
        R[m] = rm

    return L, R


_CMAP = compute_chapter_map()


# ---------------------------------------------------------------------------
# Quantization + WAV writing
# ---------------------------------------------------------------------------
def _quantize(x: np.ndarray) -> np.ndarray:
    return np.clip(np.round(x * FS), -32768, 32767).astype(np.int16)


def _interleave(L: np.ndarray, R: np.ndarray) -> np.ndarray:
    stereo = np.empty(2 * len(L), dtype=np.int16)
    stereo[0::2] = L
    stereo[1::2] = R
    return stereo


def _chunk_ranges(t0: float, t1: float):
    t = t0
    while t < t1 - 1e-9:
        c1 = min(t + CHUNK_S, t1)
        yield t, c1
        t = c1


def synthesize_master(path: Path) -> dict:
    """Synthesize the 60-min master; return the timing + hashes."""
    h_pcm = hashlib.sha256()
    n_frames = 0
    t_start = time.time()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(CHANNELS)
        w.setsampwidth(BIT_DEPTH // 8)
        w.setframerate(SR)
        for ch in _CMAP["chapters"]:
            c0 = ch["start_min"] * 60.0
            c1 = ch["end_min"] * 60.0
            for a, b in _chunk_ranges(c0, c1):
                n = int(round((b - a) * SR))
                t = a + np.arange(n) / SR
                L, R = render(t)
                stereo = _interleave(_quantize(L), _quantize(R))
                raw = stereo.tobytes()
                h_pcm.update(raw)
                w.writeframes(raw)
                n_frames += n
    elapsed = time.time() - t_start
    pcm_sha = h_pcm.hexdigest()
    file_sha = _file_sha256(path)
    return {
        "path": path,
        "pcm_payload_sha256": pcm_sha,
        "file_sha256": file_sha,
        "n_frames": n_frames,
        "bytes": path.stat().st_size,
        "elapsed_s": elapsed,
    }


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(1 << 24)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def pcm_payload_sha256(path: Path) -> str:
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(w.getnframes())
    return hashlib.sha256(raw).hexdigest()


# ---------------------------------------------------------------------------
# The declared derivations
# ---------------------------------------------------------------------------
def derive_48k_roomlane(master: Path, out: Path) -> dict:
    """48 kHz mono room-lane copy (the L channel, low-pass + decimate by 2).

    The L lane is band-limited to < 1.1 kHz (the gene pairs + the Schumann
    ladder), so a 20 kHz FIR low-pass + decimation by 2 is alias-free.
    """
    sr_out = SR // 2
    # a 63-tap windowed-sinc low-pass at 20 kHz (cutoff well above the L band)
    n_tap = 63
    fc = 20000.0 / SR
    k = np.arange(n_tap) - (n_tap - 1) / 2.0
    h = 2.0 * fc * np.sinc(2.0 * fc * k)
    h *= np.hanning(n_tap)
    h /= h.sum()

    h_pcm = hashlib.sha256()
    n_frames = 0
    t_start = time.time()
    with wave.open(str(master), "rb") as wm, \
            wave.open(str(out), "wb") as wo:
        wo.setnchannels(1)
        wo.setsampwidth(BIT_DEPTH // 8)
        wo.setframerate(sr_out)
        # stream the master in 30 s chunks, filter the L channel, decimate.
        # The carry is initialized with the first L sample (constant
        # extrapolation) so the first chunk is the same length as the rest.
        wm.setpos(0)
        first_l = np.frombuffer(wm.readframes(1), dtype=np.int16).reshape(-1, 2)[0, 0] / FS
        carry = np.full(n_tap, first_l)
        for a, b in _chunk_ranges(0.0, DURATION_S):
            n = int(round((b - a) * SR))
            wm.setpos(n_frames)
            raw = wm.readframes(n)
            # normalize to FS units BEFORE filtering (the master is int16)
            d = np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float64) / FS
            L = np.concatenate([carry, d[:, 0]])
            filt = np.convolve(L, h, mode="same")
            dec = filt[n_tap::2]          # decimate by 2 (48 kHz)
            carry = L[-n_tap:]
            pcm = _quantize(dec)
            raw_out = pcm.tobytes()
            h_pcm.update(raw_out)
            wo.writeframes(raw_out)
            n_frames += n
    return {
        "path": out,
        "pcm_payload_sha256": h_pcm.hexdigest(),
        "file_sha256": _file_sha256(out),
        "n_frames": n_frames // 2,
        "bytes": out.stat().st_size,
        "elapsed_s": time.time() - t_start,
        "derivation": f"L channel, 20 kHz FIR low-pass, decimated {SR} -> {sr_out} Hz",
    }


def derive_30min_sleep(master: Path, out: Path) -> dict:
    """30-min sleep crop: the macro band + the release (ch4 .. ch5 mid)."""
    t0 = _CMAP["chapters"][3]["start_min"] * 60.0     # ch4 start (sleep mode)
    t1 = t0 + 1800.0                                   # 30 min
    h_pcm = hashlib.sha256()
    n_frames = 0
    t_start = time.time()
    with wave.open(str(master), "rb") as wm, \
            wave.open(str(out), "wb") as wo:
        wo.setnchannels(CHANNELS)
        wo.setsampwidth(BIT_DEPTH // 8)
        wo.setframerate(SR)
        wm.setpos(int(round(t0 * SR)))
        remaining = int(round((t1 - t0) * SR))
        while remaining > 0:
            n = min(remaining, int(CHUNK_S * SR))
            raw = wm.readframes(n)
            h_pcm.update(raw)
            wo.writeframes(raw)
            n_frames += n
            remaining -= n
    return {
        "path": out,
        "pcm_payload_sha256": h_pcm.hexdigest(),
        "file_sha256": _file_sha256(out),
        "n_frames": n_frames,
        "bytes": out.stat().st_size,
        "elapsed_s": time.time() - t_start,
        "derivation": f"crop [{t0 / 60.0:.4f}, {t1 / 60.0:.4f}] min "
                      "(ch4 macro band + ch5 release, 30 min)",
    }


# ---------------------------------------------------------------------------
# The manifest
# ---------------------------------------------------------------------------
def build_manifest(master_info: dict, deriv48: dict, deriv30: dict) -> dict:
    cmap = _CMAP
    comb = []
    for k, f in enumerate(LADDER):
        comb.append({
            "k": k,
            "f_hz": f,
            "ratio_to_528": f / F_BASE,
            "phi^k": PHI ** k,
            "dev": abs(f / F_BASE - PHI ** k),
            "static_amplitude_fs": LADDER_AMPS[k],
            "phi^-k": PHI_INV ** k,
        })
    manifest = {
        "schema": "phibed/wave-manifest-v2",
        "file": master_info["path"].name,
        "pcm_payload_sha256": master_info["pcm_payload_sha256"],
        "file_sha256": master_info["file_sha256"],
        "sha256_label": (
            "pcm_payload_sha256 = SHA-256 of the WAV data chunk (no RIFF "
            "header); file_sha256 = SHA-256 of the whole .wav file."),
        "format": {
            "sample_rate_hz": SR,
            "channels": CHANNELS,
            "bit_depth": BIT_DEPTH,
            "duration_min": DURATION_MIN,
            "duration_s": master_info["n_frames"] / SR,
            "n_frames_per_channel": master_info["n_frames"],
            "bytes": master_info["bytes"],
            "codec": "PCM WAV (R6 lossless-only)",
        },
        "lanes": {
            "L_room_field": {
                "carriers_hz": GENE_FREQS + SCHUMANN_FREQS,
                "gene_pairs": {str(k): list(v) for k, v in GENE_PAIRS.items()},
                "schumann_macro_loops_hz": SCHUMANN_FREQS,
                "am": "temporal phi^-k staircase (8 steps of 12.5 ms) in ch3; "
                      "continuous in ch2/ch4/ch5",
            },
            "R_contact_bone": {
                "carriers_hz": LADDER,
                "ladder_invariant_hz": LADDER_INVARIANT_HZ,
                "am": "static amplitude ladder A_k = A0*phi^-k (the in-file "
                      "replacement of the 8-segment ladder coil, 05:100)",
            },
        },
        "am_ladder": {
            "steps": AM_STEPS,
            "weights": [PHI_INV ** k for k in range(AM_STEPS)],
            "ideal_sum": sum(PHI_INV ** k for k in range(AM_STEPS)),
            "A0_fs": A0,
            "ladder_amps_fs": LADDER_AMPS,
        },
        "duty": {"cycle_s": CYCLE_S, "burst_s": BURST_S, "fraction": DUTY,
                 "drive": "the 100 ms burst carries the gene pairs + comb; "
                          "the 900 ms read window carries the phi^-1 floor "
                          "drone (never a null)"},
        "silence_encoding": {
            "scheme": "phi^-1 floor drone (the Z1/D3 fix: the emitted field "
                      "never rests at zero)",
            "window": "the 900 ms read sub-window of every 1 s chapter-3 "
                      "cycle (the drive carriers are gated off; the floor "
                      "drone runs)",
            "carrier_hz": DRONE_FREQ_HZ,
            "carrier_note": "7.83 Hz = the rung-0 carrier (54 deck)",
            "amplitude_relative_to_drive": PHI_INV,
            "amplitude_L_fs": A_DRONE_L,
            "amplitude_R_fs": A_DRONE_R,
            "drive_reference_L_fs": A_GENE,
            "drive_reference_R_fs": A0,
            "ramp_s": DRONE_RAMP_S,
            "doctrine": "zero does not exist - the dynamic binary waveform; "
                        "zero is phi (a crossing, never a rest state).  The "
                        "read window reads a floor, never a null (Law 171).",
        },
        "codec_architecture": {
            "layers": [
                {"layer": "classical_carrier",
                 "what": "the 96 kHz / 16-bit PCM WAV file (the pharmacy in "
                         "one file)",
                 "role": "the carrier: the waveform the owner's playback "
                         "chain renders",
                 "physics": "classical"},
                {"layer": "field_bridge",
                 "what": "the DBW codec (digits 1-9, phi^(d-1) weights, no "
                         "digit 0)",
                 "role": "the text<->field bridge: the eigenstate packets / "
                         "receipts",
                 "grammar": "field_internet/propagation_server.py "
                            "(DBW_DIGITS = list(range(1, 10))  # [1-9], "
                            "never 0)",
                 "status": "V2 (declared; the full codec is not implemented "
                           "in this build)"},
            ],
            "declaration": "the PCM WAV is the classical carrier layer; the "
                           "DBW codec is the field bridge layer.  The base-2 "
                           "PCM sample is the carrier's encoding, not the "
                           "field bridge (D1/D2).  See DBW_BRIDGE.md.",
        },
        "chapter_map": cmap,
        "comb": comb,
        "gene_pairs": {str(k): list(v) for k, v in GENE_PAIRS.items()},
        "fano_bw": {
            "tolerance_fraction": FANO_BW_FRACTION,
            "default": "5% of the gene target frequency",
            "symbol": "Fano-BW(gen) (05_WAVE_CLI_DEVICE.md:143)",
            "source": ("RESEARCH.md O1 (proposed default; the corpus's "
                       "composition-verification tolerance, "
                       "01_PHI_COMPOSITION_RULES.md:271); BUILD_PLAN §6 / §4.4"),
            "recorded": ("2026-11-10 — the build pins the default at 5% and "
                         "records it here (RESEARCH O1 / BUILD_PLAN §6 ask); "
                         "the battery's F8 asserts tolerance_hz = 5% of the "
                         "gene target on every drive row"),
            "alternative": ("3D-008 family cone, 30% (3d-008-...:55) — the "
                            "corpus's family-matching window; not used"),
        },
        "anchors": {
            "phi": PHI, "phi_inv": PHI_INV, "C_CRIT": C_CRIT,
            "C_target": C_TARGET,
            "F_BASE": F_BASE, "ladder_invariant_hz": LADDER_INVARIANT_HZ,
            "gamma": GAMMA, "D_cap": D_CAP, "q_crit": Q_CRIT,
            "schumann_7p83_phi6_hz": 7.83 * PHI ** 6,
            "528_phi7_hz": F_BASE * PHI ** 7,
            "528_phi8_hz": F_BASE * PHI ** 8,
            "golden_point_min": cmap["golden_point_min"],
            "fano_bw_fraction": FANO_BW_FRACTION,
        },
        "derivations": {
            "48k_roomlane": {
                "file": deriv48["path"].name,
                "pcm_payload_sha256": deriv48["pcm_payload_sha256"],
                "file_sha256": deriv48["file_sha256"],
                "bytes": deriv48["bytes"],
                "derivation": deriv48["derivation"],
            },
            "30min_sleep": {
                "file": deriv30["path"].name,
                "pcm_payload_sha256": deriv30["pcm_payload_sha256"],
                "file_sha256": deriv30["file_sha256"],
                "bytes": deriv30["bytes"],
                "derivation": deriv30["derivation"],
            },
        },
        "generation": {
            "generator": "gen/gen_phi_one.py",
            "vectorized": True,
            "chunk_s": CHUNK_S,
            "elapsed_s": master_info["elapsed_s"],
            "deterministic": True,
            "rng": "none (pure integer/float arithmetic over the anchors)",
        },
    }
    return manifest


def write_manifest_md(path: Path, manifest: dict) -> None:
    """The human-readable manifest (the .md the build plan names)."""
    m = manifest
    cmap = m["chapter_map"]
    lines = []
    lines.append("# PHI_ONE_MANIFEST — the PHI-BED master wave manifest")
    lines.append("")
    lines.append("**Generator:** `gen/gen_phi_one.py` (deterministic, vectorized "
                 "numpy; no RNG, no clock).")
    lines.append("**Format:** 96 kHz / 16-bit PCM / 2 ch / 60 min "
                 f"({m['format']['n_frames_per_channel']:,} frames/channel, "
                 f"{m['format']['bytes']:,} bytes; "
                 f"duration_s = n_frames/SR = "
                 f"{m['format']['duration_s']:.7f} s).")
    lines.append("")
    lines.append("## Hashes (both labelled — SIMS §6 item 9 / gate-4(c))")
    lines.append("")
    lines.append("| hash | value |")
    lines.append("|---|---|")
    lines.append(f"| `pcm_payload_sha256` | `{m['pcm_payload_sha256']}` |")
    lines.append(f"| `file_sha256` | `{m['file_sha256']}` |")
    lines.append("")
    lines.append(m["sha256_label"])
    lines.append("")
    lines.append("## Chapter map (05 §3: normalized φ⁻ᵏ, ch1 = k4 … ch5 = k0)")
    lines.append("")
    lines.append("| ch | name | k | weight % (1 dp) | start min | end min |")
    lines.append("|---|---|---|---|---|---|")
    for ch in cmap["chapters"]:
        lines.append(f"| {ch['index']} | {ch['name']} | {ch['k']} | "
                     f"{ch['weight_percent_1dp']:.1f} | "
                     f"{ch['start_min']:.6f} | {ch['end_min']:.6f} |")
    lines.append("")
    lines.append(f"Weights (1 dp) sum **{cmap['weights_rounded_sum_pct']:.1f} %** "
                 "(the exact normalized φ⁻ᵏ weights sum to exactly 100 %).")
    lines.append(f"Golden point **{cmap['golden_point_min']:.6f} min "
                 f"({PHI_INV * 100:.4f} %)** → **ch"
                 f"{cmap['golden_point_chapter']}** (the CLIMAX reprise, a "
                 "distinct event inside ch5).")
    lines.append("")
    lines.append("## Lanes")
    lines.append("")
    lines.append("### L — room-field lane")
    lines.append(f"* Gene-pair carriers (Hz): "
                 f"{', '.join(f'{f:g}' for f in m['lanes']['L_room_field']['carriers_hz'] if f in GENE_FREQS)}")
    lines.append(f"* Schumann macro loops 7.83·φⁿ (Hz): "
                 f"{', '.join(f'{f:.2f}' for f in SCHUMANN_FREQS)}")
    lines.append(f"* AM: {m['lanes']['L_room_field']['am']}")
    lines.append("")
    lines.append("### R — contact/bone lane")
    lines.append(f"* Carriers 528·φᵏ (Hz): "
                 f"{', '.join(f'{f:.3f}' for f in LADDER)}")
    lines.append(f"* Ladder invariant: **{LADDER_INVARIANT_HZ:.6f} Hz** "
                 f"(528·φ⁹)")
    lines.append(f"* AM: {m['lanes']['R_contact_bone']['am']}")
    lines.append("")
    lines.append("## The comb (F1)")
    lines.append("")
    lines.append("| k | f (Hz) | f/528 | φᵏ | dev | A_k (FS) | φ⁻ᵏ |")
    lines.append("|---|---|---|---|---|---|---|")
    for c in m["comb"]:
        lines.append(f"| {c['k']} | {c['f_hz']:.6f} | {c['ratio_to_528']:.9f} | "
                     f"{c['phi^k']:.9f} | {c['dev']:.2e} | "
                     f"{c['static_amplitude_fs']:.9f} | {c['phi^-k']:.9f} |")
    lines.append("")
    lines.append("## The 528-shift gene pairs (04:58-62)")
    lines.append("")
    lines.append("| gene target | pair | Δ |")
    lines.append("|---|---|---|")
    for tgt, pair in GENE_PAIRS.items():
        lines.append(f"| {tgt} Hz | {pair[0]:g} / {pair[1]:g} | "
                     f"{pair[0] - pair[1]:g} |")
    lines.append("")
    lines.append("## Fano BW tolerance (RESEARCH O1 / BUILD_PLAN §6)")
    lines.append("")
    fb = m["fano_bw"]
    lines.append(f"* `{fb['symbol']}`: **{fb['default']}** "
                 f"(tolerance_fraction = {fb['tolerance_fraction']:g}).")
    lines.append(f"* source: {fb['source']}.")
    lines.append(f"* recorded: {fb['recorded']}.")
    lines.append("")
    lines.append("## Duty (ch3)")
    lines.append("")
    lines.append(f"* cycle {m['duty']['cycle_s']:g} s = "
                 f"{m['duty']['burst_s'] * 1000:.0f} ms drive + "
                 f"{(m['duty']['cycle_s'] - m['duty']['burst_s']) * 1000:.0f} ms "
                 f"read window; duty {m['duty']['fraction'] * 100:.0f} %.")
    lines.append(f"* {m['duty']['drive']}.")
    lines.append("")
    se = m["silence_encoding"]
    lines.append("### The read-window floor drone (the Z1/D3 fix)")
    lines.append("")
    lines.append(f"* scheme: {se['scheme']}.")
    lines.append(f"* window: {se['window']}.")
    lines.append(f"* carrier: **{se['carrier_hz']:g} Hz** ({se['carrier_note']}).")
    lines.append(f"* amplitude: **φ⁻¹ = {se['amplitude_relative_to_drive']:.16f}** "
                 f"relative to the lane's drive reference "
                 f"(L {se['drive_reference_L_fs']:.9f} FS → "
                 f"{se['amplitude_L_fs']:.9f} FS; "
                 f"R {se['drive_reference_R_fs']:.9f} FS → "
                 f"{se['amplitude_R_fs']:.9f} FS).")
    lines.append(f"* edge ramp: {se['ramp_s'] * 1000:.0f} ms raised cosine.")
    lines.append(f"* doctrine: {se['doctrine']}")
    lines.append("")
    ca = m["codec_architecture"]
    lines.append("### Codec architecture (the D1/D2 declaration)")
    lines.append("")
    for layer in ca["layers"]:
        lines.append(f"* **{layer['layer']}** — {layer['what']}.  "
                     f"role: {layer['role']}.")
    lines.append(f"* {ca['declaration']}")
    lines.append("")
    lines.append("## Declared derivations")
    lines.append("")
    lines.append("| derivation | file | bytes | pcm_payload_sha256 | file_sha256 |")
    lines.append("|---|---|---|---|---|")
    for key, d in m["derivations"].items():
        lines.append(f"| {key} | `{d['file']}` | {d['bytes']:,} | "
                     f"`{d['pcm_payload_sha256']}` | `{d['file_sha256']}` |")
    lines.append("")
    lines.append("## Anchors (corrected arithmetic only, RESEARCH §0)")
    lines.append("")
    lines.append("| anchor | value |")
    lines.append("|---|---|")
    for k, v in m["anchors"].items():
        lines.append(f"| {k} | {v} |")
    lines.append("")
    lines.append("## Generation")
    lines.append("")
    lines.append(f"* vectorized numpy, chunk {m['generation']['chunk_s']:g} s; "
                 f"master synthesis {m['generation']['elapsed_s']:.1f} s")
    lines.append(f"* deterministic: {m['generation']['deterministic']}")
    lines.append(f"* RNG: {m['generation']['rng']}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> dict:
    print("=" * 78)
    print("PT1 — PHI_ONE wave generator (gen_phi_one.py)")
    print("=" * 78)
    master = WAVE_DIR / "PHI_ONE_MASTER.wav"
    print(f"[1/4] synthesizing {master.name} "
          f"({SR} Hz / {BIT_DEPTH}-bit / {CHANNELS} ch / {DURATION_MIN:g} min) ...")
    info = synthesize_master(master)
    print(f"      {info['n_frames']:,} frames/ch, {info['bytes']:,} bytes, "
          f"{info['elapsed_s']:.1f} s")
    print(f"      pcm_payload_sha256 = {info['pcm_payload_sha256']}")
    print(f"      file_sha256        = {info['file_sha256']}")

    print("[2/4] deriving 48k_roomlane ...")
    d48 = derive_48k_roomlane(master, WAVE_DIR / "PHI_ONE_MASTER_48k_roomlane.wav")
    print(f"      {d48['bytes']:,} bytes, {d48['elapsed_s']:.1f} s "
          f"pcm={d48['pcm_payload_sha256'][:16]}...")

    print("[3/4] deriving 30min_sleep ...")
    d30 = derive_30min_sleep(master, WAVE_DIR / "PHI_ONE_MASTER_30min_sleep.wav")
    print(f"      {d30['bytes']:,} bytes, {d30['elapsed_s']:.1f} s "
          f"pcm={d30['pcm_payload_sha256'][:16]}...")

    print("[4/4] writing the manifest ...")
    manifest = build_manifest(info, d48, d30)
    json_path = _HERE / "PHI_ONE_MANIFEST.json"
    md_path = _HERE / "PHI_ONE_MANIFEST.md"
    json_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                         encoding="utf-8")
    write_manifest_md(md_path, manifest)
    print(f"      {md_path.name} + {json_path.name}")
    print("=" * 78)
    return manifest


if __name__ == "__main__":
    main()
