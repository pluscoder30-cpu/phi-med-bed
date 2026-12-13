# -*- coding: utf-8 -*-
"""
phibed/voice/ — THE BED'S VOICE (T18b): narration + Kokoro read-back.

Two faces, one law:

  * ``narrator`` — THE MAPPING (pure): a lane report becomes SPEAKABLE
    lines with ZERO bare digits (the owner's no-word-salad law); every
    number becomes English words WITH CONTEXT, verdicts are spoken in
    words, absent faces are spoken.  No IO, no clock, no onnx.
  * ``speaker`` — THE VOICE FACE: the narration goes out loud through the
    estate's permanent law-baked Kokoro build (``model_laws.onnx``, the
    L0022 prosody lever baked in-graph) via the bootstrapped
    ``law_injector.LawVoice`` engine.

THE CROSS-TREE DEPENDENCY (declared, per the directive): the voice estate
lives OUTSIDE the phibed tree at
``32_PHI_PHYSICS\\website\\assets\\kokoro\\`` — the speaker bootstraps its
``voice_laws`` directory onto ``sys.path`` (the same pattern
``phibed/__init__.py`` uses for em-feild + XRF) and REUSES ``LawVoice``
verbatim; nothing here re-implements synthesis.

Env surfaces (all read at call time):
  ``PHIBED_VOICE_MODEL``   — the ONNX model path (default: model_laws.onnx)
  ``PHIBED_VOICE_NAME``    — the voice table (default: af_heart)
  ``PHIBED_VOICE_NARRATE`` — "1" turns the narrate-beat hook ON
                             (default OFF; nothing changes without it)
  ``PHIBED_VOICE_SPEAK``   — "1" lets a beat also RENDER the wav
"""
from phibed.voice.narrator import (  # noqa: F401
    R2_VOICE_KIND_UNKNOWN_REFUSED, SUPPORTED_KINDS, narrate)
from phibed.voice.speaker import (  # noqa: F401
    DEFAULT_VOICE, R2_VOICE_MODEL_ABSENT_REFUSED, SPEAKER_MODEL,
    narrate_and_speak, narrate_beat, speak)

__all__ = [
    "narrate", "SUPPORTED_KINDS", "R2_VOICE_KIND_UNKNOWN_REFUSED",
    "speak", "narrate_and_speak", "narrate_beat",
    "SPEAKER_MODEL", "DEFAULT_VOICE", "R2_VOICE_MODEL_ABSENT_REFUSED",
]
