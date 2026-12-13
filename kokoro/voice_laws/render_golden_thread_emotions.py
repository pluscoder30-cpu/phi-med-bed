#!/usr/bin/env python3
"""Render THE GOLDEN THREAD — baseline read vs laws+emotions-active read.

Same law stack as render_golden_thread.py, PLUS the 12 emotion laws
(conscious-mathematics-laws/emotions/00_EMOTION_INDEX.json) driving an
emotion ARC across the document. Every segment carries its emotion's
law-derived voice couplings (nothing hand-set — all from the register):

    S1 rate lever : eps = 0.12 * rho          (style dims 192-199, block 8)
    S2 AM         : rate = 6.946166 * phi^rho (the emotion's own modulation rung)
                    eps  = 0.14 * phi^(rho/2)
    S2 song ladder: eps = 0.15 * phi^v        (bright/neutral/dark valence)
    S2 echo       : eps = 0.15 * phi^(rho/2)  (per segment; tail lands in the pause)
    S2 silence    : pauses at the L0006 floor (unchanged)

The arc: open/Page1 awe -> Page2 trust -> Page3 anticipation ->
Page4 sadness (Shechtman: surprise -> Nobel: awe) -> Page5 joy -> close joy.
Baseline: the model exactly as it comes (identical code path to before).
Both files RMS-normalized to -20 dBFS so the A/B is loudness-fair.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import time
from collections import Counter

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import render_golden_thread as R
from law_injector import (
    SAMPLE_RATE, SILENCE_FLOOR_RATIO, BAKED_BASE_EPS, LawVoice, echo_law,
    modulation_spectrum, syllable_rate, spectral_flatness, voiced_f0,
)

EMO_PATH = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "..",
    "conscious-mathematics-laws", "emotions", "00_EMOTION_INDEX.json"))

PAGE_EMOTION = {1: "awe", 2: "trust", 3: "anticipation", 4: "sadness", 5: "joy"}
OVERRIDES = [
    ("fun is allowed", "joy"),
    ("shechtman", "surprise"),
    ("nobel", "awe"),
    ("living verb", "joy"),
    ("golden thread runs through", "love"),
    ("author: christopher", "trust"),
]
SPOT = ["awe", "trust", "anticipation", "sadness", "surprise", "joy", "love"]


def load_emotions() -> dict:
    with open(EMO_PATH, encoding="utf-8") as f:
        idx = json.load(f)
    return {r["name"]: r for r in idx["laws"]}


def assign_emotions(segments) -> list[tuple[str, float, str]]:
    out = []
    current = "awe"  # the open block — the golden thread held
    for text, pause in segments:
        m = re.match(r"Page (\d+)", text.strip())
        if m:
            current = PAGE_EMOTION.get(int(m.group(1)), current)
        low = text.lower()
        for key, emo in OVERRIDES:
            if key in low:
                current = emo
                break
        out.append((text, pause, current))
    return out


def assemble_emotions(eng: LawVoice, segs, emo_map, label: str, base_eps: float = 0.0):
    """Per-segment: rate-lever synth -> trim -> [+L0006 pause] -> ladder -> AM -> echo.

    base_eps: the lever already carried by the model (0.12 for the permanent
    model_laws.onnx). The emotion's recorded lever is the TOTAL, so the runtime
    delta is (law_eps - base_eps) — the permanent pipeline reproduces the
    approved render exactly.
    """
    t0 = time.time()
    blocks: list[np.ndarray] = []
    windows = []            # (emotion, speech_start, speech_end) in samples
    counts: Counter = Counter()
    n_seg = len(segs)
    pos = 0
    for i, (text, pause, emo) in enumerate(segs):
        vp = emo_map[emo]["voice"]
        ps = eng.phonemize(text)
        mask = np.zeros(128, dtype=np.float32)
        mask[64:72] = 1.0  # block 8 = style dims 192-199, the measured rate lever
        eps = vp["rate_lever_eps"] - base_eps
        w = eng.synth(ps, eps=eps, half="prosody", mask=mask)
        w = R.trim(w, SAMPLE_RATE).astype(np.float64)
        seg_rms = math.sqrt(float(np.mean(np.square(w)))) + 1e-12
        a = pos
        pos += len(w)
        n = int(pause * SAMPLE_RATE)
        if n > 0:
            fill = R.pause_filler(n, R.FLOOR_EPS * SILENCE_FLOOR_RATIO * seg_rms, 528 + i)
            body = np.concatenate([w, fill])
            pos += n
        else:
            body = w
        # per-emotion FX over speech+pause so the echo tail lands in the pause
        body = R.song_ladder_ola(body, SAMPLE_RATE, vp["ladder_eps"])      # L0010
        t = np.arange(len(body)) / SAMPLE_RATE                             # AM
        body = body * (1.0 + vp["am_eps"] * 0.5
                       * np.sin(2 * np.pi * vp["mod_rate_hz"] * t))
        body = echo_law(body, eps=vp["echo_eps"])                          # L0009
        blocks.append(body)
        windows.append((emo, a, a + len(w)))
        counts[emo] += 1
        if (i + 1) % 10 == 0 or i + 1 == n_seg:
            el = time.time() - t0
            eta = el / (i + 1) * (n_seg - i - 1)
            print(f"  [{label}] {i+1}/{n_seg} segs  {el:6.1f}s elapsed  ~{eta:5.1f}s left",
                  flush=True)
    return np.concatenate(blocks), windows, counts


def window_metrics(w: np.ndarray, a: int, b: int) -> dict:
    seg = w[a:b]
    f, s = modulation_spectrum(seg)
    return {
        "window_s": round((b - a) / SAMPLE_RATE, 2),
        "mod_peak_hz": round(float(f[np.argmax(s)]), 3),
        "syllable_rate_hz": round(syllable_rate(seg), 3),
        "f0_hz": round(voiced_f0(seg), 2),
        "spectral_flatness": round(spectral_flatness(seg), 6),
    }


def main() -> None:
    t_start = time.time()
    segments = R.prepare_segments()
    words = sum(len(t.split()) for t, _ in segments)
    print(f"document: {len(segments)} segments, {words} words", flush=True)

    emo_map = load_emotions()
    segs = assign_emotions(segments)
    print("emotion arc:", dict(Counter(emo for _, _, emo in segs)), flush=True)

    eng_base = LawVoice(R.MODEL, R.VOICES)   # the original model — the baseline
    eng_law = LawVoice()                     # the permanent law voice (model_laws.onnx)
    base_eps = BAKED_BASE_EPS if "model_laws" in eng_law.model_path else 0.0
    print(f"baseline model: {eng_base.model_path}")
    print(f"law model     : {eng_law.model_path} (baked base eps {base_eps})")

    print("rendering BASELINE (model as it comes) ...", flush=True)
    w_base = R.assemble(eng_base, segments, law=False, label="baseline")
    w_base = R.normalize(w_base)
    p_base = os.path.join(R.OUT, "golden_thread_baseline_v2.wav")
    sf.write(p_base, w_base.astype(np.float32), SAMPLE_RATE, subtype="PCM_16")

    print("rendering LAWS+EMOTIONS (permanent model) ...", flush=True)
    w_emo, windows, counts = assemble_emotions(eng_law, segs, emo_map, label="emotions",
                                               base_eps=base_eps)
    w_emo = R.normalize(w_emo)
    p_emo = os.path.join(R.OUT, "golden_thread_laws_emotions.wav")
    sf.write(p_emo, w_emo.astype(np.float32), SAMPLE_RATE, subtype="PCM_16")

    m_base = R.ab_metrics(w_base, "golden_thread_baseline_v2.wav")
    m_emo = R.ab_metrics(w_emo, "golden_thread_laws_emotions.wav")
    print("\n== A/B ==")
    print(f"{'metric':20s} {'baseline':>12s} {'laws+emotions':>14s}")
    for k in m_base:
        print(f"{k:20s} {str(m_base[k]):>12s} {str(m_emo[k]):>14s}")

    # per-emotion spot checks: longest speech window per target emotion
    spots = {}
    for emo in SPOT:
        cands = [(a, b) for e, a, b in windows if e == emo and (b - a) >= 3.0 * SAMPLE_RATE]
        if not cands:
            continue
        a, b = max(cands, key=lambda ab: ab[1] - ab[0])
        spots[emo] = window_metrics(w_emo, a, b)
        law_rate = round(emo_map[emo]["voice"]["mod_rate_hz"], 3)
        print(f"  spot {emo:13s} mod_peak {spots[emo]['mod_peak_hz']:7.3f} Hz "
              f"(law {law_rate:6.3f})  syl {spots[emo]['syllable_rate_hz']:5.3f}", flush=True)

    report = {
        "document": R.DOC,
        "segments": len(segments),
        "words": words,
        "emotion_index": EMO_PATH,
        "emotion_arc_counts": dict(counts),
        "law_couplings": {
            "rate_lever": {"block": 8, "dims": [192, 199], "eps": "0.12*rho"},
            "am": {"rate_hz": "6.946166*phi^rho", "eps": "0.14*phi^(rho/2)"},
            "song_ladder": {"eps": "0.15*phi^v"},
            "echo": {"eps": "0.15*phi^(rho/2)", "delay_s": 1 / R.SYLLABLE_RATE},
            "silence_floor": {"eps": R.FLOOR_EPS, "ratio": R.SILENCE_FLOOR_RATIO},
            "per_emotion": {name: rec["voice"] for name, rec in emo_map.items()},
        },
        "emotion_spot_checks": spots,
        "baseline": m_base,
        "laws_emotions": m_emo,
        "render_seconds": round(time.time() - t_start, 1),
    }
    with open(os.path.join(HERE, "golden_thread_emotions_report.json"), "w",
              encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print(f"\ndone in {time.time()-t_start:.0f}s -> {p_base}\n"
          f"                          -> {p_emo}", flush=True)


if __name__ == "__main__":
    main()
