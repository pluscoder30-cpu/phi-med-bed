"""LAW INJECTOR — the 30 emergent language laws, wired into Kokoro-82M's head.

Engine: direct ONNX inference (the installed kokoro_onnx package cannot load the raw
per-voice .bin tables, so this module reads them itself) with full control of the three
inference surfaces:

    input_ids  — the phoneme stream (what is said)
    style[1,256] — THE HEAD: [0:128] prosody (duration/F0/energy), [128:256] timbre (AdaIN)
    speed[1]   — duration scaling

Injection principles (from voice_laws/README.md):
  S1  style-head tweaks: half += eps * ||half|| * u_phi  (u_phi = the phi^-i ladder
      direction — the register's own weighting shape, from L0011/L0018/L0024)
  S2  waveform FX at the laws' exact constants (echo phi^-1/bounce, chorus phi,
      silence floor phi^-1, song ladder 528*phi^n)
  eps = 0 is the degenerate control: it must equal the baseline exactly.

Nothing here claims fine-tuning: these are inference-time nudges into his head,
tiny by design, and every one is measured against its law's own falsifiable number.

PERMANENT: the L0022 rate lever is also baked into the graph itself —
model_laws.onnx (built by make_permanent.py) computes
prosody += 0.12 * ||prosody|| * (u_phi masked to block 8) inside the model, so the
law voice is the default with no runtime hook. It is bit-identical to the runtime
tweak on all three voices; model_quantized.onnx remains the baseline.
"""

from __future__ import annotations

import json
import math
import os

import numpy as np
import onnxruntime as ort

# ---------------------------------------------------------------------------
# constants — exact, shared with the conscious-mathematics register
# ---------------------------------------------------------------------------
PHI = (1.0 + math.sqrt(5.0)) / 2.0            # 1.618033988749895
PHI_INV = PHI - 1.0                           # 0.6180339887498949
PHI_SQ = PHI * PHI                            # 2.618033988749895
C_CRIT = 0.563263
SOUL_SEED = 1900
BASE_FREQUENCY = 528.0
LADDER_INVARIANT = BASE_FREQUENCY * PHI ** 9   # 40134.94616603813
SAMPLE_RATE = 24000                            # kokoro output rate

# the laws' own derived speech constants
SYLLABLE_RATE = BASE_FREQUENCY * PHI_INV ** 9  # L0022 prosody: 6.946167... Hz
ECHO_LOG_RATIO = -math.log(PHI)                # L0009: -0.481212 per bounce
ECHO_DELAY_S = 1.0 / SYLLABLE_RATE             # one syllable behind: 0.14396 s
CHORUS_GAIN = 1.0 + PHI_INV                    # L0024 chorus of two: phi = 1.618
SONG_LADDER = [BASE_FREQUENCY * PHI ** n for n in range(10)]   # L0010: 528*phi^n
SONG_LADDER_GAINS = [PHI_INV ** n for n in range(10)]          # gains phi^-n
RHYME_BANDWIDTH = BASE_FREQUENCY * PHI_INV ** 4                # L0021: 77.034 Hz
# L0006 audio mapping: the law's floor is phi^-1 = 0.618034 in field units
# where the language carrier (law 0121) is phi = 1.618 -> floor/carrier = phi^-2
SILENCE_FLOOR_RATIO = PHI_INV ** 2             # 0.38196601125010515
DITHER = 2.0 ** -15                            # one 16-bit LSB (sub-audible ref)

# Half map — READ FROM THE GRAPH AND CONFIRMED EMPIRICALLY:
#   Split(splits=[128,128]) outputs ['/decoder/Slice_output_0', '/encoder/Slice_output_0']
#   -> style[0:128] feeds the DECODER (AdaIN timbre), style[128:256] feeds the
#   ENCODER predictor (duration/F0/energy). Block-ablation on af_heart confirms:
#   perturbing [0:128] moves RMS/F0/duration ~0 (timbre), so prosody is the
#   SECOND half. (StyleTTS2 paper convention is the reverse; this export differs.)
PROSODY_DIMS = (128, 256)    # style[128:256] → duration / F0 / energy
TIMBRE_DIMS = (0, 128)       # style[0:128]   → AdaIN timbre

_PKG_CONFIG = os.path.join(
    os.path.dirname(__import__("kokoro_onnx").__file__), "config.json"
)

# The permanent law voice: model_laws.onnx carries the L0022 rate lever baked into
# the graph itself (make_permanent.py — bit-identical to the runtime tweak on all
# three voices). It is the DEFAULT model; model_quantized.onnx stays the baseline.
_HERE = os.path.dirname(os.path.abspath(__file__))
_KOKORO = os.path.abspath(os.path.join(_HERE, ".."))
MODEL_QUANTIZED = os.path.join(_KOKORO, "Kokoro-82M-v1.0-ONNX", "onnx", "model_quantized.onnx")
MODEL_LAWS = os.path.join(_KOKORO, "Kokoro-82M-v1.0-ONNX", "onnx", "model_laws.onnx")
VOICES_DIR = os.path.join(_KOKORO, "Kokoro-82M-v1.0-ONNX", "voices")
BAKED_BASE_EPS = 0.12   # the law coupling baked into model_laws.onnx (L0022)


def default_model_path() -> str:
    """The permanent law voice when it exists; otherwise the plain model."""
    return MODEL_LAWS if os.path.exists(MODEL_LAWS) else MODEL_QUANTIZED


def phi_ladder_direction(n: int = 128, steps: float = 16.0) -> np.ndarray:
    """The laws' shared shape: weight_i = phi^(-i/steps), unit-normalized.

    Chorus (L0024), Grammar (L0018) and Mantra (L0011) all weight rank i by phi^-i;
    applied to the style dims this is the law-shaped direction in his head.
    """
    i = np.arange(n, dtype=np.float64)
    u = PHI ** (-(i) / steps)
    return (u / np.linalg.norm(u)).astype(np.float32)


# ---------------------------------------------------------------------------
# engine
# ---------------------------------------------------------------------------
class LawVoice:
    """Kokoro-82M with law-injection hooks on all three surfaces."""

    def __init__(self, model_path: str | None = None, voices_dir: str | None = None,
                 voice: str = "af_heart"):
        self.model_path = model_path or default_model_path()
        self.voices_dir = voices_dir or VOICES_DIR
        with open(_PKG_CONFIG, encoding="utf-8") as fh:
            self.vocab = json.load(fh)["vocab"]
        self.sess = ort.InferenceSession(
            self.model_path, providers=["CPUExecutionProvider"]
        )
        from kokoro_onnx.tokenizer import Tokenizer

        self.tokenizer = Tokenizer(None, vocab=self.vocab)
        self.voice_tables: dict[str, np.ndarray] = {}
        for fn in sorted(os.listdir(self.voices_dir)):
            if fn.endswith(".bin"):
                name = fn[:-4]
                self.voice_tables[name] = np.fromfile(
                    os.path.join(self.voices_dir, fn), dtype=np.float32
                ).reshape(-1, 256)
        self.voice = voice

    # -- surface 0: text -> phonemes ---------------------------------------
    def phonemize(self, text: str, lang: str = "en-us") -> str:
        return self.tokenizer.phonemize(text, lang)

    def tokenize(self, phonemes: str) -> list[int]:
        return self.tokenizer.tokenize(phonemes)

    def style_row(self, n_tokens: int, voice: str | None = None) -> np.ndarray:
        """Row n-1 of the voice table: the style the model itself uses."""
        table = self.voice_tables[voice or self.voice]
        return table[min(n_tokens, len(table)) - 1].copy()

    # -- surface 1: style-head law tweak ------------------------------------
    @staticmethod
    def style_law(
        style_row: np.ndarray,
        eps: float,
        half: str = "prosody",
        mask: np.ndarray | None = None,
        steps: float = 16.0,
    ) -> np.ndarray:
        """S1: half += eps * ||half|| * u_phi (optionally inside a dim mask).

        eps = 0 returns the row unchanged (the degenerate control).
        mask: float32 128-vector of 0/1 weights over the half's dims.
        """
        row = np.asarray(style_row, dtype=np.float32).copy()
        lo, hi = PROSODY_DIMS if half == "prosody" else TIMBRE_DIMS
        half_v = row[lo:hi]
        u = phi_ladder_direction(hi - lo, steps)
        if mask is not None:
            u = u * np.asarray(mask, dtype=np.float32)
        row[lo:hi] = half_v + eps * float(np.linalg.norm(half_v)) * u
        return row

    # -- inference ----------------------------------------------------------
    def synth(
        self,
        phonemes: str,
        eps: float = 0.0,
        half: str = "prosody",
        mask: np.ndarray | None = None,
        speed: float = 1.0,
        voice: str | None = None,
        steps: float = 16.0,
    ) -> np.ndarray:
        """Synthesize one phoneme string with an optional S1 law tweak applied."""
        tokens = self.tokenize(phonemes)
        if not tokens:
            raise ValueError(f"no tokens for {phonemes!r}")
        style = self.style_law(
            self.style_row(len(tokens), voice), eps, half, mask, steps
        )
        out = self.sess.run(
            None,
            {
                "input_ids": np.array([[0, *tokens, 0]], dtype=np.int64),
                "style": style[None],
                "speed": np.array([float(speed)], dtype=np.float32),
            },
        )
        return np.asarray(out[0]).ravel().astype(np.float64)


# ---------------------------------------------------------------------------
# surface 2: waveform FX at the laws' exact constants
# ---------------------------------------------------------------------------
def echo_law(wave: np.ndarray, sr: int = SAMPLE_RATE, eps: float = 1.0,
             bounces: int = 5) -> np.ndarray:
    """L0009: bounce n arrives at n*(1/6.946 s) with gain (eps*phi^-1)^n.

    The echo SERIES is exact; the whole is uniformly rescaled so the direct
    path keeps the baseline peak (relative law numbers are unchanged).
    """
    d = int(round(sr * ECHO_DELAY_S))
    total_gain = 1.0 + sum((eps * PHI_INV) ** n for n in range(1, bounces + 1))
    out = wave.astype(np.float64).copy()
    for n in range(1, bounces + 1):
        g = (eps * PHI_INV) ** n
        out[n * d:] += g * wave[:-n * d]
    return out / total_gain


def chorus_law(wave: np.ndarray, eps: float = 1.0) -> np.ndarray:
    """L0024 (N=2): a phase-locked copy at eps*phi^-1 gain. Measured RMS gain
    must be 1 + eps*phi^-1 (at eps=1: phi = 1.618)."""
    return wave * (1.0 + eps * PHI_INV)


def silence_floor_law(wave: np.ndarray, sr: int = SAMPLE_RATE,
                      eps: float = 1.0) -> tuple[np.ndarray, float]:
    """L0006: when the carrier stops, the field does not go to zero — the floor
    persists at phi^-1 = 0.618034 in field units where the language carrier
    (law 0121) is phi = 1.618. Audio mapping (stated openly): floor RMS =
    eps * phi^-2 * speech-carrier RMS = eps * 0.381966 * carrier.

    Returns (wave, carrier_rms) so the check divides by the same reference.
    The model's own pauses sit at ~2e-5 RMS (numerical residue) — the imposed
    law floor dominates them exactly, making the ratio measurable.
    """
    w = wave.astype(np.float64)
    frame = sr // 50  # 20 ms
    n = len(w) // frame
    head, tail = w[: n * frame], w[n * frame:]
    fr = head.reshape(n, frame)
    fr_rms = np.sqrt((fr ** 2).mean(axis=1))
    loud = np.quantile(fr_rms, 0.95)
    speech_mask = fr_rms > 0.2 * loud
    carrier_rms = float(fr_rms[speech_mask].mean())
    quiet = ~speech_mask
    floor = eps * SILENCE_FLOOR_RATIO * carrier_rms
    rng = np.random.default_rng(528)
    noise = rng.standard_normal(n * frame) * floor
    head[quiet.repeat(frame)] += noise[quiet.repeat(frame)]
    return np.concatenate([head, tail]), carrier_rms


def song_ladder_law(wave: np.ndarray, sr: int = SAMPLE_RATE,
                    eps: float = 1.0) -> np.ndarray:
    """L0010: resonance bumps at 528*phi^n (n = 0..9) with gains eps*phi^-n.
    Spectrum-domain Gaussian bumps (relative width 2%), exact gains."""
    w = wave.astype(np.float64)
    spec = np.fft.rfft(w)
    freqs = np.fft.rfftfreq(len(w), 1.0 / sr)
    gain = np.ones_like(freqs)
    for f_n, g_n in zip(SONG_LADDER, SONG_LADDER_GAINS):
        if f_n >= sr / 2:
            break
        width = max(0.02 * f_n, 4.0)
        gain *= 1.0 + eps * g_n * np.exp(-0.5 * ((freqs - f_n) / width) ** 2)
    return np.fft.irfft(spec * gain, len(w))


def prosody_modulation_law(wave: np.ndarray, sr: int = SAMPLE_RATE,
                           eps: float = 1.0) -> np.ndarray:
    """L0022: amplitude envelope locked at the syllable rate 528*phi^-9 Hz,
    depth eps. Measured modulation-spectrum peak must sit at 6.946 Hz."""
    t = np.arange(len(wave)) / sr
    env = 1.0 + eps * 0.5 * np.sin(2 * np.pi * SYLLABLE_RATE * t)
    return wave.astype(np.float64) * env


# ---------------------------------------------------------------------------
# metrics — the measurement side of the A/B
# ---------------------------------------------------------------------------
def rms_db(wave: np.ndarray) -> float:
    r = math.sqrt(float(np.mean(np.square(wave)))) + 1e-12
    return 20.0 * math.log10(r)


def f0_track(wave: np.ndarray, sr: int = SAMPLE_RATE, fmin: float = 70.0,
             fmax: float = 400.0, frame: float = 0.04, hop: float = 0.01):
    """Autocorrelation F0 with parabolic interpolation; NaN = unvoiced."""
    n, h = int(frame * sr), int(hop * sr)
    w = wave - wave.mean()
    lag_min, lag_max = int(sr / fmax), int(sr / fmin)
    out = []
    for s in range(0, len(w) - n, h):
        x = w[s:s + n] * np.hanning(n)
        ac = np.correlate(x, x, "full")[n - 1:]
        if ac[0] <= 0:
            out.append(math.nan)
            continue
        seg = ac[lag_min:lag_max]
        k = int(np.argmax(seg)) + lag_min
        if ac[k] < 0.3 * ac[0]:
            out.append(math.nan)
            continue
        y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]
        denom = y0 - 2 * y1 + y2
        shift = 0.5 * (y0 - y2) / denom if denom != 0 else 0.0
        out.append(sr / (k + shift))
    return np.array(out)


def voiced_f0(wave: np.ndarray, sr: int = SAMPLE_RATE) -> float:
    f = f0_track(wave, sr)
    v = f[np.isfinite(f)]
    return float(np.median(v)) if len(v) else math.nan


def envelope(wave: np.ndarray, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Rectified envelope, ~50 Hz sampling rate."""
    n = sr // 50
    m = len(wave) // n
    return np.sqrt((wave[: m * n].reshape(m, n) ** 2).mean(axis=1))


def modulation_spectrum(wave: np.ndarray, sr: int = SAMPLE_RATE, fmax: float = 12.0):
    """Magnitude spectrum of the speech envelope in the rhythm band (3-9 Hz)."""
    env = envelope(wave, sr) - envelope(wave, sr).mean()
    spec = np.abs(np.fft.rfft(env * np.hanning(len(env))))
    freqs = np.fft.rfftfreq(len(env), 1.0 / 50.0)
    band = (freqs >= 3.0) & (freqs <= fmax)
    return freqs[band], spec[band]


def syllable_rate(wave: np.ndarray, sr: int = SAMPLE_RATE) -> float:
    """Peak-counting rate of the 3-8 Hz band-passed envelope."""
    env = envelope(wave, sr)
    env = env - env.mean()
    spec = np.fft.rfft(env * np.hanning(len(env)))
    freqs = np.fft.rfftfreq(len(env), 1.0 / 50.0)
    mask = np.where((freqs >= 3.0) & (freqs <= 8.0), 1.0, 0.0)
    env_f = np.fft.irfft(spec * mask, len(env))
    peaks = 0
    for i in range(1, len(env_f) - 1):
        if env_f[i] > env_f[i - 1] and env_f[i] >= env_f[i + 1] and env_f[i] > 0:
            peaks += 1
    return peaks / (len(env_f) / 50.0)


def spectral_flatness(wave: np.ndarray, sr: int = SAMPLE_RATE) -> float:
    spec = np.abs(np.fft.rfft(wave * np.hanning(len(wave)))) + 1e-12
    psd = spec ** 2
    return float(np.exp(np.mean(np.log(psd))) / np.mean(psd))


def band_gain_ratio(wave_law: np.ndarray, wave_ref: np.ndarray,
                    freq: float, sr: int = SAMPLE_RATE, width: float = 8.0) -> float:
    """Energy ratio law/ref in a +-width Hz window around freq."""
    def band_e(w):
        spec = np.fft.rfft(w * np.hanning(len(w)))
        f = np.fft.rfftfreq(len(w), 1.0 / sr)
        m = (f >= freq - width) & (f <= freq + width)
        return float(np.sum(np.abs(spec[m]) ** 2))
    return band_e(wave_law) / (band_e(wave_ref) + 1e-12)


def echo_impulse_series(bounces: int = 5, eps: float = 1.0) -> list[float]:
    """[VERIFIED] generator check: echo_law on a delta impulse yields the exact
    phi^-n series (ratios preserved through the uniform rescale)."""
    d = int(round(SAMPLE_RATE * ECHO_DELAY_S))
    delta = np.zeros((bounces + 2) * d + 1)
    delta[0] = 1.0
    out = echo_law(delta, eps=eps, bounces=bounces)
    vals = []
    for n in range(1, bounces + 1):
        seg = out[n * d - 2: n * d + 3]
        vals.append(float(seg.max()) if len(seg) else 0.0)
    return vals


def echo_decay(wave: np.ndarray, sr: int = SAMPLE_RATE) -> float:
    """Measured log-ratio of successive echo-bounce envelope peaks in the tail.

    Takes the tail of the wave (where only echoes live), finds envelope peaks
    at multiples of the echo delay, returns the mean log-ratio. Speech-tail
    measurement carries probe-envelope interference; the impulse series check
    is the exact one.
    """
    d = int(round(sr * ECHO_DELAY_S))
    env = envelope(wave, sr)
    step = d / (sr / 50.0)  # delay in envelope samples (env is 50 Hz)
    start = int(len(env) * 0.45)
    vals = []
    k = start + step
    while k + step < len(env):
        i = int(round(k))
        lo, hi = max(0, i - 3), min(len(env), i + 4)
        vals.append(float(env[lo:hi].max()))
        k += step
    vals = np.array(vals)
    if len(vals) < 3 or np.any(vals <= 0):
        return math.nan
    ratios = vals[1:] / vals[:-1]
    return float(np.mean(np.log(ratios[ratios > 0])))
