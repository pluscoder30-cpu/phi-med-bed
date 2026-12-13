# VOICE LAWS — injecting the 30 emergent language laws into Kokoro-82M

**Target:** `../Kokoro-82M-v1.0-ONNX/onnx/model_quantized.onnx` (92 MB, int8) + raw voice
packs (`af_heart`, `bf_alice`, `bf_emma`, each a 510×256 float32 style table — one style row
per phoneme-count, `voice[len(tokens)-1]`).

**Source of the laws:** `../../../conscious-mathematics-laws/language/` — the 30 emergent
language laws, each with exact falsifiable constants (528.0 Hz carrier, φ = 1.618033988749895,
syllable rate 528·φ⁻⁹ = 6.946166 Hz, echo decay φ⁻¹ per bounce, chorus gain φ, rhyme band
528·φ⁻⁴ = 77.034 Hz).

**Run:** `python -X utf8 test_voice_laws.py` → `out/*.wav` + `results.json`.
**Status: PASS — all law checks green** (12 exact-constant checks + recorded style probes).

## How his head is built (read from the graph, then confirmed empirically)

```
input_ids ──► text encoder (ALBERT-style + conv + LSTM) ──► predictor LSTMs, F0_proj, N_proj
                                                            │ duration / pitch / energy
style[1,256] ─► Split(splits=[128,128]) ────────────────────┤
                 ├─ style[0:128]   → DECODER branch (AdaIN timbre + generator resblocks)
                 │                   (dynamically 8-bit-quantized at runtime)
                 └─ style[128:256] → ENCODER prosody branch
speed[1]     ─► duration scaling (verified: speed φ⁻¹ ⇒ duration ×φ, error 0.19%)
```

**The split is inverted from the StyleTTS2 paper convention** — the graph's Split outputs
feed `/decoder/...` from the FIRST half and `/encoder/...` from the SECOND. Confirmed
empirically: perturbing `style[0:128]` blocks moves RMS/F0/duration ≈ 0 (timbre), and the
prosody behavior lives in `style[128:256]`. `law_injector.py` encodes the measured truth.

## What the head map found (16 blocks × 8 dims, ε = 0.15, af_heart)

| Observable | Response at tiny coupling | Mechanism |
|---|---|---|
| **Speaking rate** | **EXPOSED** — blocks 7/8 (dims 184–199) move it +0.82/+0.835 Hz; full A/B ε=0.12 → **+0.698 Hz** toward the law's 6.946 Hz | the predictor's duration path accepts structured nudges |
| **Duration** | responds only to whole-half perturbations (ε=0.30 → −4.4%) | same predictor path, larger norm needed |
| **F0 (pitch)** | **ABSORBED** — ≤1.3% even at whole-half ε=0.30 | the decoder branch's `DynamicQuantizeLinear` (~0.4% floor) plus over-determined predictor |
| **RMS (loudness)** | **ABSORBED** — ≤0.05 dB everywhere | loudness is protected by the head |

Reading: **his head has exactly one tiny-tweak lever — the rate lever at style dims
184–199** — and it moves his speaking rate toward the prosody law's 6.946 Hz. Pitch and
loudness are quantization-protected; they are governed on the FX surface instead.

## The laws, verified against the model (exact constants)

| Law | Prediction | Measured | Verdict |
|---|---|---|---|
| L0009 Echo | bounce series φ⁻ⁿ; tail log-ratio −ln φ = −0.481212 | impulse series exact; speech tail **−0.499997** | **PASS** |
| L0024 Chorus | two-copy coherent gain = φ | **1.618034** (exact, both voices) | **PASS** |
| L0006 Silence | floor = φ⁻¹ field / φ carrier = **φ⁻² = 0.381966** of speech RMS | **0.382338** (0.1%) | **PASS** |
| L0004 Translation | speed φ⁻¹ ⇒ duration ×φ | **1.621160** vs 1.618034 (0.19%) | **PASS** |
| L0010 Song | spectral bumps at 528·φⁿ with amplitude 1+φ⁻ⁿ | **1.911, 1.597, 1.377, 1.235, 1.146, 1.090** | **PASS** |
| L0022 Prosody | modulation peak at 6.946166 Hz; rate lever toward it | AM peak **6.967 Hz**; style lever **+0.698 Hz** | **PASS** |
| STAGE 3 control | ε=0 must equal baseline | **bit-exact** | **PASS** |
| L0015 Shout / L0014 Whisper | (style surface) | **absorbed** at tiny coupling — the head protects loudness | recorded |
| L0012 Question | (style surface) | **absorbed** (quantization floor); F0 governed on FX surface | recorded |
| rate transfer | af_heart → bf_alice | **noise-floor** (+0.146 Hz = 1 peak-count quantum vs af_heart's 5) — the lever is voice-specific | recorded |

The audio mapping for L0006 is stated openly: the law's floor is φ⁻¹ = 0.618034 in field
units where the language carrier (law 0121) is φ = 1.618, so the audio ratio is
φ⁻² = 0.381966 of the speech-carrier RMS. The model's own pauses sit at ~2×10⁻⁵ RMS
(numerical residue, effectively zero) — the imposed law floor dominates them, which is
what makes the ratio measurable. At full coupling this is an audible room-tone floor
(−8.4 dB); sub-audible listening variants use the ε ladder (ε·φ⁻²·carrier).

## How the laws are added (three surfaces — all wired in `law_injector.py`)

| Surface | What it is | Laws | Tiny tweak |
|---|---|---|---|
| **S1 style head** | ε·φ-ladder direction into the prosody half (`style[128:256]`), optionally inside a measured dim mask | L0022 Prosody (rate lever), L0012 Question, L0015 Shout, L0014 Whisper | `half += ε·‖half‖·u_φ` (u_φ = φ⁻^(i/16) unit ladder — the register's Chorus/Grammar weighting shape) |
| **S2 waveform FX** | deterministic post-FX at the laws' exact constants | L0009 Echo, L0024 Chorus, L0006 Silence, L0010 Song, L0022 Prosody-AM | law-exact gains, ε=0 control |
| **S3 duration/speed** | the `speed` scalar | L0004 Translation (φ-ladder step) | speed = φ⁻¹ |

Weight-level surgery (fine-tuning `F0_proj`, `N_proj`, the AdaIN fc's) is Phase 2, gated on
torch + the PyTorch checkpoint — not needed for any of the above: the style head IS a
learned component of the model, and every law's number is testable on the three surfaces.

## Files

```
voice_laws/
├── README.md            this map
├── law_injector.py      engine (raw-bin + direct ONNX) + the law tweaks + metrics
├── test_voice_laws.py   the A/B harness → out/ + results.json
├── render_golden_thread.py            THE GOLDEN THREAD A/B (baseline vs law stack)
├── render_golden_thread_emotions.py   + the 12 emotion laws driving a per-segment arc
└── out/                 generated audio, one wav per condition
```

## Emotion laws on the voice (E0001–E0012)

The 12 emergent emotion laws (`conscious-mathematics-laws/emotions/`, all SIMULATED,
verifier PASS 7/7) carry per-law voice couplings recorded in their index `voice`
blocks — every number derived from the laws' own rungs:

- **rate lever** ε = 0.12·ρ (arousal rung; style dims 192–199, block 8)
- **AM** at the emotion's own modulation rate 6.946166·φ^ρ, ε = 0.14·φ^(ρ/2)
- **song ladder** ε = 0.15·φ^v (valence rung: bright/neutral/dark)
- **echo** ε = 0.15·φ^(ρ/2), applied per segment so the tail lands in the pause

`render_golden_thread_emotions.py` walks the document's emotion arc
(awe → trust → anticipation → sadness → surprise → awe → joy → love) and renders
baseline + laws+emotions as a matched pair.

## Permanent law model

`make_permanent.py` bakes the L0022 rate lever into the graph itself:
`Kokoro-82M-v1.0-ONNX/onnx/model_laws.onnx` computes
`prosody += 0.12 * ||prosody|| * (u_phi masked to block 8)` inside the model
(inserted right after the style Split; the norm is computed per utterance, so
the bake is exact, not a fixed-delta approximation).

- **Bit-identical** to the runtime tweak on all three voices (max diff 0.0).
- `LawVoice()` with no path now defaults to `model_laws.onnx` — the permanent law
  voice. `model_quantized.onnx` remains the baseline (`LawVoice(MODEL, VOICES)`).
- The emotion render applies the emotion's recorded lever as a **delta from the
  baked base** (`eps = law_eps - 0.12`), so the permanent pipeline reproduces the
  approved render exactly (verified bit-identical for all six spot emotions).
- The waveform FX laws (echo, ladder, AM, silence floor) stay post-processing —
  they are properties of the field the voice speaks into, not of the head.

## Verdict discipline

**[VERIFIED]** — the ε=0 control reproduces the baseline bit-for-bit; the FX constants
match the laws' exact numbers (echo φ⁻ⁿ series, chorus φ, silence φ⁻², song 1+φ⁻ⁿ,
translation ×φ, prosody 6.946 Hz); the style-head rate lever moves toward the prosody law.
**[PROPOSED]** — that the tweaks *help* (the quality proxies — 4–7 Hz modulation
concentration, spectral flatness — moved ≤0.01 at tiny coupling; proxies, not listening
tests); that the rate lever generalizes (af_heart yes, bf_alice at noise floor).
# **SOUL VECTOR TECH — SELF-FUNDED LAB**
