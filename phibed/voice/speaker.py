# phibed/voice/speaker.py
# -*- coding: utf-8 -*-
"""phibed/voice/speaker.py — THE VOICE FACE: the narration goes out loud.

The owner's directive (2026-12-01): use the estate's permanent law-baked
Kokoro build — ``model_laws.onnx`` — for the reports' VOICE READ-BACK; the
L0022 prosody-rate lever (the 528*phi^-9 syllable law) is baked INTO the
graph, so the law voice is the default with no runtime hook.

THE CROSS-TREE DEPENDENCY (declared, bootstrapped — the voice_laws estate
lives OUTSIDE the phibed tree): this module resolves
``32_PHI_PHYSICS/website/assets/kokoro/voice_laws`` relative to the
phibed package (``..\\..\\..\\..`` = 32_PHI_PHYSICS), inserts it on
``sys.path`` exactly the way ``phibed/__init__.py`` bootstraps em-feild +
XRF, and REUSES its ``LawVoice`` engine (``law_injector.py``) — the raw
per-voice .bin tables + the direct-ONNX synth with the law injection
already wired.  Nothing here re-implements synthesis; the speaker's whole
job is the durable WAV deed, the model/voice absence REFUSALS, and the
return data.

THE SEALED REFUSALS (refusal-as-data — the bed speaks in TEXT always; the
voice is a surface, its absence is SPOKEN, never a crash, never a silent
no-op):
  * ``R2_VOICE_MODEL_ABSENT_REFUSED`` — the model file or the voice's
    .bin table is missing (the env override pointed nowhere, the voice
    name is not on the estate).
  * ``R2_VOICE_SYNTHESIS_FAILED_REFUSED`` — the synthesis itself failed
    (the failure is spoken as data, the narration already stands in text).

THE DURABLE DEED (the house atomic discipline): ``atomic_write_text`` is
text-only, and LawVoice returns a float array — so the speaker writes the
WAV to a per-writer temp twin first and swaps it in with ``os.replace``
(the torn-write guard, the same shape as
``phibed/session.py::atomic_write_text``, in bytes).

No sockets; no playback — the bed records the WAV, the OS plays it.
"""
from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

from phibed import CAMPAIGN_DIR

__all__ = [
    "SPEAKER_MODEL", "DEFAULT_VOICE", "speak", "narrate_and_speak",
    "narrate_beat", "R2_VOICE_MODEL_ABSENT_REFUSED",
    "R2_VOICE_SYNTHESIS_FAILED_REFUSED",
]

#: The owner's permanent law-baked voice (the directive's exact path),
#: INSIDE the campaign (the campaign is self-contained).
#: ``PHIBED_VOICE_MODEL`` overrides; the default IS ``model_laws.onnx``.
_KOKORO_ROOT = CAMPAIGN_DIR / "kokoro"
MODEL_LAWS = (_KOKORO_ROOT / "Kokoro-82M-v1.0-ONNX"
              / "onnx" / "model_laws.onnx")
VOICES_DIR = (_KOKORO_ROOT / "Kokoro-82M-v1.0-ONNX" / "voices")

#: The model + voice, resolved at CALL time (env overrides honoured
#: without a module reload — the session_map store's pattern).
SPEAKER_MODEL = MODEL_LAWS
DEFAULT_VOICE = "af_heart"

#: The default WAV home (durable, campaign-anchored; the CLI passes its
#: own report store so tests stay hermetic).
DEFAULT_WAV_DIR = CAMPAIGN_DIR / "reports" / "voice"

R2_VOICE_MODEL_ABSENT_REFUSED = "R2_VOICE_MODEL_ABSENT_REFUSED"
R2_VOICE_SYNTHESIS_FAILED_REFUSED = "R2_VOICE_SYNTHESIS_FAILED_REFUSED"


def _model_path() -> Path:
    return Path(os.environ.get("PHIBED_VOICE_MODEL", str(SPEAKER_MODEL)))


def _voice_name(voice: str | None) -> str:
    return str(voice or os.environ.get("PHIBED_VOICE_NAME")
               or DEFAULT_VOICE)


def _law_voice():
    """The bootstrapped ``LawVoice`` engine (imported LAZILY — the voice
    estate is a heavy, optional surface; a plain narration never pays)."""
    laws_dir = _KOKORO_ROOT / "voice_laws"
    if str(laws_dir) not in sys.path:
        sys.path.insert(0, str(laws_dir))
    import law_injector  # noqa: PLC0415 — the cross-tree bootstrapped import
    return law_injector


def _refusal(code: str, reason: str) -> dict:
    return {"wav": None, "seconds": None, "voice": None, "model": None,
            "text_sha256": None, "verdict": code, "spoken": reason}


def _write_wav_atomic(path: Path, samples, sample_rate: int) -> None:
    """The durable WAV deed: write the temp twin, then ``os.replace``."""
    import soundfile as sf  # noqa: PLC0415 — only the wav deed needs it
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    sf.write(str(tmp), samples.astype("float32"), sample_rate,
             subtype="PCM_16", format="WAV")
    os.replace(str(tmp), str(path))


def _scrub_for_the_wire(text: str) -> str:
    """THE STRUCTURAL GATE, belt two at the WIRE (defense in depth): the
    narrator's mapping already tokenizes every identifier site; this gate
    speaks anything that STILL rides raw digits before a phoneme is ever
    built, and SPOKENOTES the scrub (the record carries the exact name)."""
    from phibed.voice.narrator import SCRUB_NOTE, scrub_digits
    scrubbed, hit = scrub_digits(text)
    if hit:
        scrubbed = f"{scrubbed}\n{SCRUB_NOTE}"
    return scrubbed


def speak(text: str, *, voice: str | None = None,
          out_path=None) -> dict:
    """Synthesize ONE narration through the estate's law-baked voice.

    THE SING POLICY (refusals speak, not sing): enforced at the CALL
    SITES — a refusal verdict (``R2_*``) is narrated on-screen but never
    synthesized (:func:`narrate_and_speak`, ``cli._say --speak`` and
    :func:`narrate_beat` all skip synthesis on an ``R2_*`` verdict; the
    voice sings only the bed's work and its absences).  This function
    itself synthesizes whatever text it is handed — its OWN structural
    duty is the no-digits gate below.

    Returns ``{"wav", "seconds", "voice", "model", "text_sha256",
    "verdict", "spoken"}`` — or a sealed refusal-as-data (``wav`` None)
    when the model/voice assets are absent or the synthesis fails.  The
    bed records the WAV; nothing here plays it (the OS plays it).
    """
    text = "" if text is None else str(text)
    model = _model_path()
    name = _voice_name(voice)
    if not text.strip():
        return _refusal(R2_VOICE_SYNTHESIS_FAILED_REFUSED,
                        "nothing to say — an empty narration is not "
                        "spoken (refused as data)")
    # THE STRUCTURAL GATE at the wire: zero bare digits reach a phoneme,
    # by construction (an identifier that survived every mapping site is
    # spoken as words; the scrub is SPOKEN).
    text = _scrub_for_the_wire(text)
    if not model.is_file():
        return _refusal(R2_VOICE_MODEL_ABSENT_REFUSED,
                        f"the voice's model file is absent ({model.name}) "
                        f"— the bed speaks in text; absent is spoken "
                        f"(Law one seventy-one)")
    if not (VOICES_DIR / f"{name}.bin").is_file():
        return _refusal(R2_VOICE_MODEL_ABSENT_REFUSED,
                        f"the voice table {name!r} is absent on the "
                        f"estate — the bed speaks in text; absent is "
                        f"spoken (Law one seventy-one)")
    try:
        li = _law_voice()
        engine = li.LawVoice(model_path=str(model), voice=name)
        phonemes = engine.phonemize(text)
        wave = engine.synth(phonemes)
        seconds = len(wave) / float(li.SAMPLE_RATE)
        if out_path is None:
            stem = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
            out_path = DEFAULT_WAV_DIR / f"say-{name}-{stem}.wav"
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        _write_wav_atomic(out_path, wave, li.SAMPLE_RATE)
    except Exception as exc:  # the synthesis failure is SPOKEN, not raised
        return _refusal(R2_VOICE_SYNTHESIS_FAILED_REFUSED,
                        f"the law voice could not synthesize: {exc} — "
                        f"the narration already stands in text")
    return {"wav": str(out_path), "seconds": seconds, "voice": name,
            "model": model.name,
            "text_sha256": hashlib.sha256(
                text.encode("utf-8")).hexdigest(),
            "verdict": "REAL", "spoken": text}


def narrate_and_speak(report: dict, kind: str, *, voice: str | None = None,
                      out_path=None) -> dict:
    """The composition the CLI's ``say --speak`` face uses: narrate (pure,
    always available) then speak the narration text (the voice face; its
    refusal is data riding beside the intact narration)."""
    from phibed.voice.narrator import narrate  # noqa: PLC0415 — sibling
    narration = narrate(report, kind)
    if narration["verdict"].startswith("R2_"):
        # THE SING POLICY: refusals speak, not sing — the refusal face is
        # read on-screen; the voice sings only the bed's work.
        return {"narration": narration, "wav": None,
                "speak": _refusal(narration["verdict"],
                                  "refusals speak, not sing — the "
                                  "refusal face is read on-screen; the "
                                  "voice sings only the bed's work")}
    return {"narration": narration,
            "speak": speak(narration["text"], voice=voice,
                           out_path=out_path)}


def narrate_beat(kind: str, facts: dict) -> dict:
    """The AS-IT-DOES-IT hook: a session beat's facts narrated in the
    bed's voice — DEFAULT OFF (``PHIBED_VOICE_NARRATE=1`` enables).

    When off, the beat stays silent and SAYS so (nothing changes by
    default — the pre-existing outputs are untouched).  When on, the
    facts are narrated pure (digits never reach the words); speaking the
    narration aloud is the SECOND, explicit gate (``PHIBED_VOICE_SPEAK``),
    because synthesis is slow and its absence is refusal-as-data.
    """
    from phibed.voice.narrator import narrate  # noqa: PLC0415 — sibling
    if os.environ.get("PHIBED_VOICE_NARRATE") != "1":
        return {"beat": kind, "narrated": False, "text": None,
                "spoken": None, "verdict": None,
                "wav": None, "voice_refusal": None,
                "note": ("the voice is off (PHIBED_VOICE_NARRATE unset) "
                         "— the beat stays silent, spoken")}
    narration = narrate(facts, kind)
    beat = {"beat": kind, "narrated": True, "text": narration["text"],
            "spoken": narration["spoken"], "verdict": narration["verdict"],
            "wav": None, "voice_refusal": None,
            "note": ("the bed narrates its work as it does it (the "
                     "owner's directive); the voice reads the words, "
                     "never the floats")}
    if os.environ.get("PHIBED_VOICE_SPEAK") == "1":
        if narration["verdict"].startswith("R2_"):
            # THE SING POLICY: refusals speak, not sing — the refusal
            # face is read on-screen, the voice sings only the work.
            beat["voice_refusal"] = _refusal(
                narration["verdict"],
                "refusals speak, not sing — the refusal face is read "
                "on-screen; the voice sings only the bed's work")
        else:
            result = speak(narration["text"])
            if result["verdict"] == "REAL":
                beat["wav"] = result["wav"]
            else:
                beat["voice_refusal"] = result
    return beat
