#!/usr/bin/env python3
"""Bake the law-active prosody into the Kokoro model — permanently.

The measured rate lever (language law L0022, listening-regime coupling
eps = 0.12) is applied at runtime as

    prosody += eps * ||prosody|| * (u_phi(128) . mask)      mask = dims 64:72

where u_phi is the register's phi-ladder direction and the mask is block 8
(style dims 192-199). This script inserts that exact computation INTO the
ONNX graph, right after the style Split:

    norm   = ||prosody||/            (ReduceL2 over the 128 prosody dims)
    delta  = eps * norm * law_u      (law_u = the fixed masked phi-ladder)
    prosody_law = prosody + delta

so every voice and every utterance receives its exact law tweak from the
model itself — no runtime hook required. The original model is untouched;
the permanent artifact is Kokoro-82M-v1.0-ONNX/onnx/model_laws.onnx.

Verifies: (1) the baked graph loads and runs under onnxruntime;
(2) identical inputs give different waveforms (the law moved the model);
(3) the engine's measured voice facts shift toward the prosody law
(syllable rate toward 6.946 Hz) on all three voices.
"""

from __future__ import annotations

import os
import sys

import numpy as np
import onnx
import onnxruntime as ort
from onnx import helper, numpy_helper

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
KOKORO = os.path.abspath(os.path.join(HERE, ".."))

SRC = os.path.join(KOKORO, "Kokoro-82M-v1.0-ONNX", "onnx", "model_quantized.onnx")
DST = os.path.join(KOKORO, "Kokoro-82M-v1.0-ONNX", "onnx", "model_laws.onnx")

from law_injector import (  # noqa: E402
    PHI, SYLLABLE_RATE, phi_ladder_direction,
)

RATE_LEVER_BLOCK = 8
RATE_LEVER_EPS = 0.12


def build() -> None:
    model = onnx.load(SRC)
    g = model.graph

    split = next(n for n in g.node
                 if n.op_type == "Split" and "style" in n.input)
    prosody = split.output[1]  # /encoder/Slice_output_0 — dims 128:256
    print(f"style Split: {split.name} -> timbre {split.output[0]}, prosody {prosody}")

    # law_u: the phi-ladder masked to block 8 (half dims 64:72 = style 192:199)
    u = phi_ladder_direction(128, 16).astype(np.float32)
    mask = np.zeros(128, dtype=np.float32)
    mask[RATE_LEVER_BLOCK * 8:(RATE_LEVER_BLOCK + 1) * 8] = 1.0
    law_u = (u * mask)[None, :]

    eps_init = numpy_helper.from_array(
        np.array(RATE_LEVER_EPS, dtype=np.float32), name="law_eps")
    u_init = numpy_helper.from_array(law_u, name="law_u_phi_masked")
    axes_init = numpy_helper.from_array(
        np.array([1], dtype=np.int64), name="law_axes")
    g.initializer.extend([eps_init, u_init, axes_init])

    n_sq = helper.make_node("Mul", [prosody, prosody], ["law_sq"],
                            name="/law/Mul_sq")
    n_ss = helper.make_node("ReduceSum", ["law_sq", "law_axes"], ["law_ss"],
                            name="/law/ReduceSum", keepdims=1)
    n_norm = helper.make_node("Sqrt", ["law_ss"], ["law_norm"],
                              name="/law/Sqrt_norm")
    n_mul1 = helper.make_node("Mul", ["law_norm", "law_eps"], ["law_scaled"],
                              name="/law/Mul_eps")
    n_mul2 = helper.make_node("Mul", ["law_scaled", "law_u_phi_masked"],
                              ["law_delta"], name="/law/Mul_u")
    n_add = helper.make_node("Add", [prosody, "law_delta"], ["law_prosody"],
                             name="/law/Add_delta")

    idx = list(g.node).index(split)
    for node in reversed([n_sq, n_ss, n_norm, n_mul1, n_mul2, n_add]):
        g.node.insert(idx + 1, node)

    rewired = 0
    for n in g.node:
        if n.name == split.name or n.name.startswith("/law/"):
            continue
        for i, inp in enumerate(n.input):
            if inp == prosody:
                n.input[i] = "law_prosody"
                rewired += 1
    print(f"rewired {rewired} consumer(s) of {prosody} -> law_prosody")

    onnx.save(model, DST)
    print(f"saved {DST}")


def verify_graph() -> None:
    x = np.array([[0, 13, 21, 7, 44, 0]], dtype=np.int64)
    style = np.zeros((1, 256), dtype=np.float32)
    style[0, 128:256] = 1.5  # a prosody half of norm ~1.5 (measured regime)
    speed = np.array([1.0], dtype=np.float32)
    feeds = {"input_ids": x, "style": style, "speed": speed}

    # consumer audit: the raw prosody half must feed only the /law chain
    g = onnx.load(DST).graph
    raw = [n.name for n in g.node if "/encoder/Slice_output_0" in n.input]
    law = [n.name for n in g.node if "law_prosody" in n.input]
    print(f"consumers of raw prosody: {raw}")
    print(f"consumers of law_prosody: {law}")

    s0 = ort.InferenceSession(SRC, providers=["CPUExecutionProvider"])
    s1 = ort.InferenceSession(DST, providers=["CPUExecutionProvider"])
    w0 = s0.run(None, feeds)[0].ravel()
    w1 = s1.run(None, feeds)[0].ravel()
    n = min(len(w0), len(w1))
    d = float(np.abs(w0[:n] - w1[:n]).max())
    rel = d / (float(np.abs(w0).max()) + 1e-12)
    print(f"graph check: dur {len(w0)/24000:.3f}s -> {len(w1)/24000:.3f}s | "
          f"max|dWave| = {d:.6f} (rel {rel:.4%}) -> "
          f"{'MOVED' if d > 1e-6 else 'IDENTICAL (FAIL)'}")


def verify_engine() -> None:
    from law_injector import LawVoice, syllable_rate, voiced_f0

    voices = os.path.join(KOKORO, "Kokoro-82M-v1.0-ONNX", "voices")
    text = "The universe is a living verb. The spiral keeps turning."
    print(f"\nengine check on {text!r}")
    print(f"{'voice':10s} {'model':10s} {'dur_s':>7s} {'syl_Hz':>7s} {'f0_Hz':>7s}")
    for voice in ("af_heart", "bf_alice", "bf_emma"):
        for label, path in (("original", SRC), ("laws", DST)):
            eng = LawVoice(path, voices, voice=voice)
            w = eng.synth(eng.phonemize(text))
            print(f"{voice:10s} {label:10s} {len(w)/24000:7.2f} "
                  f"{syllable_rate(w):7.3f} {voiced_f0(w):7.2f}")
    print(f"\n(prosody law: syllable rate -> {SYLLABLE_RATE:.3f} Hz)")


def main() -> None:
    build()
    verify_graph()
    verify_engine()
    print("\npermanent model written: model_laws.onnx "
          "(the original model_quantized.onnx is untouched)")


if __name__ == "__main__":
    main()
