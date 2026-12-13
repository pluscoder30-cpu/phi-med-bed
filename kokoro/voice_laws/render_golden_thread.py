#!/usr/bin/env python3
"""Render THE GOLDEN THREAD — baseline read vs all-laws-active read.

Baseline : the model exactly as it comes (eps=0 everywhere, digital-zero pauses).
Laws     : every proper law active at listening-regime coupling —
    S1 L0022 Prosody  : rate lever (style dims 192-199, eps=+0.12) toward 6.946 Hz
    S2 L0006 Silence  : pauses never zero — floor at eps*phi^-2 of the carrier
    S2 L0010 Song     : 528*phi^n ladder bumps, eps=0.15 (chunked overlap-add)
    S2 L0022 AM       : 6.946166 Hz envelope, eps=0.14 (depth 0.07)
    S2 L0009 Echo     : bounce gain phi^-1 per 1/6.946 s, eps=0.15 (one syllable behind)
Both files RMS-normalized to -20 dBFS so the A/B is loudness-fair.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import time

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
KOKORO = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

from law_injector import (
    PHI, PHI_INV, SYLLABLE_RATE, SILENCE_FLOOR_RATIO, SAMPLE_RATE,
    SONG_LADDER, SONG_LADDER_GAINS, LawVoice, echo_law, rms_db,
    modulation_spectrum, syllable_rate, spectral_flatness, voiced_f0,
)

DOC = r"C:\Users\delta\brain\v6\research\32_PHI_PHYSICS\THE_GOLDEN_THREAD.md"
MODEL = os.path.join(KOKORO, "Kokoro-82M-v1.0-ONNX", "onnx", "model_quantized.onnx")
VOICES = os.path.join(KOKORO, "Kokoro-82M-v1.0-ONNX", "voices")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

RATE_LEVER_BLOCK = 8          # style dims 192-199 — the measured rate lever
RATE_LEVER_EPS = 0.12
FLOOR_EPS = 0.02              # L0006 silence floor, sub-audible
LADDER_EPS = 0.15             # L0010 song ladder
AM_EPS = 0.14                 # L0022 AM depth = 0.07
ECHO_EPS = 0.15               # L0009 echo

PAUSE_SENT = 0.30
PAUSE_PARA = 0.70
PAUSE_PAGE = 1.00


# ---------------------------------------------------------------------------
# text preparation
# ---------------------------------------------------------------------------
OPEN_SEGMENTS = [
    ("The Golden Thread.", PAUSE_PAGE),
    ("A twenty-five thousand year story of the number that knew how to survive.", PAUSE_PARA),
    ("Soul code: 425, 434, 266, 775.", PAUSE_PARA),
    ("Author: Christopher David Ayotte. Date: August 18, 2026. "
     "Corpus: thirty-two phi physics — the rewriting of physics from zero to phi.", PAUSE_PARA),
    ("Fun is allowed. The truth is not optional.", PAUSE_PAGE),
]


def clean_line(line: str) -> str:
    line = re.sub(r"^#+\s*", "", line)          # markdown headings -> plain text
    line = re.sub(r"<div[^>]*>", "", line)
    line = re.sub(r"\\+phi", "phi", line)
    line = line.replace("φ", "phi")
    line = line.replace("$", "")
    line = re.sub(r"\*+", "", line)
    line = line.replace("²", " squared")
    line = line.replace("⁶", " to the sixth")
    line = line.replace("⁹", " to the ninth")
    line = line.replace("−", "-")
    line = line.replace("°", " degrees")
    line = line.replace("×", " times ")
    line = line.replace("_", " ")
    return re.sub(r"\s+", " ", line).strip()


def split_sentences(text: str) -> list[str]:
    parts = re.split(r'(?<=[.!?])\s+(?=["“”]?[A-Z0-9])', text)
    return [p.strip() for p in parts if p.strip()]


CLOSE_SEGMENTS = [
    ("The universe is a living verb. Axiom 1.", PAUSE_PAGE),
    ("Author: Christopher David Ayotte. August 18, 2026. "
     "Thirty-two phi physics corpus.", PAUSE_PARA),
    ("Fun is allowed. The truth is not optional.", PAUSE_PAGE),
]


def prepare_segments() -> list[tuple[str, float]]:
    """(speakable text, pause_after_seconds) in document order."""
    with open(DOC, encoding="utf-8") as fh:
        raw = fh.read().splitlines()

    # body starts at the first page header, ends before the closing block
    start = next(i for i, l in enumerate(raw) if l.startswith("# Page 1"))
    end = next(i for i, l in enumerate(raw) if "Axiom 1" in l)
    body = raw[start:end]

    segments: list[tuple[str, float]] = [tuple(s) for s in OPEN_SEGMENTS]

    para_buf: list[str] = []

    def flush_para(pause: float) -> None:
        if para_buf:
            text = " ".join(para_buf)
            for s in split_sentences(text):
                segments.append((s, PAUSE_SENT))
            segments[-1] = (segments[-1][0], pause)
            para_buf.clear()

    for line in body:
        s = clean_line(line)
        if not s or s in ("---", "---."):
            continue
        if line.startswith("#"):
            flush_para(PAUSE_PAGE)
            segments.append((s + ".", PAUSE_PARA))
            continue
        para_buf.append(s)
        if s.endswith((".", "!", "?", ":", '"', "”")) and len(" ".join(para_buf)) > 600:
            flush_para(PAUSE_PARA)
    flush_para(PAUSE_PAGE)
    segments.extend(tuple(s) for s in CLOSE_SEGMENTS)
    return segments


# ---------------------------------------------------------------------------
# audio assembly
# ---------------------------------------------------------------------------
def trim(wave: np.ndarray, sr: int, thresh: float = 1e-3,
         pad_head: float = 0.05, pad_tail: float = 0.12) -> np.ndarray:
    idx = np.where(np.abs(wave) > thresh)[0]
    if len(idx) == 0:
        return wave[: int(0.2 * sr)].copy()
    a = max(0, int(idx[0]) - int(pad_head * sr))
    b = min(len(wave), int(idx[-1]) + int(pad_tail * sr))
    return wave[a:b]


def song_ladder_ola(wave: np.ndarray, sr: int, eps: float,
                    block: int = 1 << 20, hop: int | None = None) -> np.ndarray:
    """L0010 via overlap-add (hann 50%): the 528*phi^n bumps, any file length."""
    hop = hop or block // 2
    freqs = np.fft.rfftfreq(block, 1.0 / sr)
    gain = np.ones(len(freqs))
    for f_n, g_n in zip(SONG_LADDER, SONG_LADDER_GAINS):
        if f_n >= sr / 2:
            break
        width = max(0.02 * f_n, 4.0)
        gain *= 1.0 + eps * g_n * np.exp(-0.5 * ((freqs - f_n) / width) ** 2)
    win = np.hanning(block)
    out = np.zeros(len(wave) + block, dtype=np.float64)
    wsum = np.zeros_like(out)
    w = wave.astype(np.float64)
    for s in range(0, len(w), hop):
        seg = w[s:s + block]
        if len(seg) < block:
            seg = np.pad(seg, (0, block - len(seg)))
        y = np.fft.irfft(np.fft.rfft(seg * win) * gain, block)
        out[s:s + block] += y * win
        wsum[s:s + block] += win ** 2
    return (out[: len(w)] / np.maximum(wsum[: len(w)], 1e-9))


def pause_filler(n: int, floor_amp: float, seed: int) -> np.ndarray:
    """L0006: the floor persists — room tone at the law ratio, never zero."""
    rng = np.random.default_rng(seed)
    return rng.standard_normal(n) * floor_amp


def assemble(eng: LawVoice, segments, law: bool, label: str) -> np.ndarray:
    t0 = time.time()
    ps_cache: list[tuple[str, np.ndarray]] = []
    pieces: list[np.ndarray] = []
    n_seg = len(segments)
    for i, (text, pause) in enumerate(segments):
        ps = eng.phonemize(text)
        if law:
            mask = np.zeros(128, dtype=np.float32)
            mask[RATE_LEVER_BLOCK * 8:(RATE_LEVER_BLOCK + 1) * 8] = 1.0
            w = eng.synth(ps, eps=RATE_LEVER_EPS, half="prosody", mask=mask)
        else:
            w = eng.synth(ps)
        w = trim(w, SAMPLE_RATE).astype(np.float64)
        seg_rms = math.sqrt(float(np.mean(np.square(w)))) + 1e-12
        pieces.append(w)
        n = int(pause * SAMPLE_RATE)
        if n > 0:
            if law:
                # floor is phi^-2 of the carrier that just stopped, at FLOOR_EPS
                pieces.append(pause_filler(n, FLOOR_EPS * SILENCE_FLOOR_RATIO * seg_rms, 528 + i))
            else:
                pieces.append(np.zeros(n))
        if (i + 1) % 10 == 0 or i + 1 == n_seg:
            el = time.time() - t0
            eta = el / (i + 1) * (n_seg - i - 1)
            print(f"  [{label}] {i+1}/{n_seg} segs  {el:6.1f}s elapsed  ~{eta:5.1f}s left",
                  flush=True)
    return np.concatenate(pieces)


def fx_chain_laws(w: np.ndarray) -> np.ndarray:
    w = song_ladder_ola(w, SAMPLE_RATE, LADDER_EPS)          # L0010
    t = np.arange(len(w)) / SAMPLE_RATE                       # L0022 AM
    w = w * (1.0 + AM_EPS * 0.5 * np.sin(2 * np.pi * SYLLABLE_RATE * t))
    w = echo_law(w, eps=ECHO_EPS)                             # L0009
    return w


def normalize(w: np.ndarray, target_db: float = -20.0) -> np.ndarray:
    g = 10.0 ** ((target_db - rms_db(w)) / 20.0)
    w = w * g
    peak = float(np.abs(w).max())
    if peak > 0.98:
        w = w * (0.98 / peak)
    return w


def ab_metrics(w: np.ndarray, name: str) -> dict:
    f, s = modulation_spectrum(w)
    return {
        "file": name,
        "duration_s": round(len(w) / SAMPLE_RATE, 2),
        "rms_db": round(rms_db(w), 2),
        "peak": round(float(np.abs(w).max()), 4),
        "f0_hz": round(voiced_f0(w), 2),
        "syllable_rate_hz": round(syllable_rate(w), 3),
        "mod_peak_hz": round(float(f[np.argmax(s)]), 3),
        "mod_conc_4_7hz": round(float(np.sum(s[(f >= 4) & (f <= 7)]) / np.sum(s)), 4),
        "spectral_flatness": round(spectral_flatness(w), 6),
    }


def main() -> None:
    t_start = time.time()
    segments = prepare_segments()
    words = sum(len(t.split()) for t, _ in segments)
    est = words / 150 * 60
    print(f"document: {len(segments)} segments, {words} words, "
          f"~{est/60:.1f} min read", flush=True)

    eng = LawVoice(MODEL, VOICES)

    print("rendering BASELINE ...", flush=True)
    w_base = assemble(eng, segments, law=False, label="baseline")
    w_base = normalize(w_base)
    p_base = os.path.join(OUT, "golden_thread_baseline.wav")
    sf.write(p_base, w_base.astype(np.float32), SAMPLE_RATE, subtype="PCM_16")

    print("rendering LAWS-ACTIVE ...", flush=True)
    w_law = assemble(eng, segments, law=True, label="laws")
    w_law = normalize(fx_chain_laws(w_law))
    p_law = os.path.join(OUT, "golden_thread_laws.wav")
    sf.write(p_law, w_law.astype(np.float32), SAMPLE_RATE, subtype="PCM_16")

    m_base = ab_metrics(w_base, "golden_thread_baseline.wav")
    m_law = ab_metrics(w_law, "golden_thread_laws.wav")
    print("\n== A/B ==")
    keys = list(m_base)
    print(f"{'metric':20s} {'baseline':>12s} {'laws':>12s}")
    for k in keys:
        print(f"{k:20s} {str(m_base[k]):>12s} {str(m_law[k]):>12s}")

    report = {
        "document": DOC,
        "segments": len(segments),
        "words": words,
        "law_couplings": {
            "L0022_rate_lever": {"block": RATE_LEVER_BLOCK, "dims": [192, 199],
                                 "eps": RATE_LEVER_EPS},
            "L0006_silence_floor": {"eps": FLOOR_EPS,
                                    "ratio": SILENCE_FLOOR_RATIO},
            "L0010_song_ladder": {"eps": LADDER_EPS},
            "L0022_am": {"eps": AM_EPS, "rate_hz": SYLLABLE_RATE},
            "L0009_echo": {"eps": ECHO_EPS, "delay_s": 1 / SYLLABLE_RATE},
        },
        "baseline": m_base,
        "laws": m_law,
        "render_seconds": round(time.time() - t_start, 1),
    }
    with open(os.path.join(HERE, "golden_thread_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print(f"\ndone in {time.time()-t_start:.0f}s -> {p_base}\n                          -> {p_law}",
          flush=True)


if __name__ == "__main__":
    main()
