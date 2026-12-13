# phibed/tests/test_session_identity.py
# -*- coding: utf-8 -*-
"""THE SESSION-ID CONTRACT (LC-17 ruling): the minted id is DETERMINISTIC.

The controller ruled (upheld by the Judge): DETERMINISM WINS.  The session id
names the WAV-bound session-grammar -- a pure function of the WAV hash + a
frozen salt, never wall-clock and never per-instance noise.  In-process
collisions are the POINT:

 - two beds playing the same master ARE the same session (the campaign
   records repeat one id for the master-wav sessions,
   ``reports/2026-11-21-PHI-BED-FINAL-ARTIFACT.md``:
   ``PHIBED-DF312D2C2265``);
 - ``_derive_seed`` chains ``wav_sha|session_id``, so a deterministic mint
   yields a deterministic seed (the physics must re-run identically);
 - the F5 rebuild re-mints the id and looks the persisted anchor UP by it --
   a volatile id would orphan every anchor on every restart.

The falsifiers here: (a) two Sessions over the same WAV mint the same id;
(b) a different WAV mints a different id (identity is wav-bound, not
instance-bound); (c) the master-WAV id stays byte-identical to the recorded
campaign artifact; (d) the salt literal is EXACTLY the history-bearing
constant (hermetic -- runs on every checkout, assets or none, so the salt
cannot drift or vanish behind a green asset-less suite); (e) a synthetic
master built by INTEGER waveform construction mints its PINNED absolute id
(the mint pipeline proven end to end with zero campaign assets).
"""
from __future__ import annotations

import struct
import wave
from pathlib import Path

import pytest

from phibed.session import DEFAULT_WAV, SESSION_ID_SALT, Session

#: The session id the campaign records carry for master-WAV sessions (the
#: FINAL ARTIFACT and every D9 anchored to it).  Byte-identity with this
#: record is the requirement: it proves a re-mint reproduces history.
RECORDED_MASTER_SESSION_ID = "PHIBED-DF312D2C2265"

#: The absolute id of the synthetic integer-tone master below (440 Hz,
#: 1 s, 8 kHz, 16-bit).  PLATFORM-INDEPENDENT BY INTEGER WAVEFORM
#: CONSTRUCTION: fixed-point phase-accumulator arithmetic only, no libm
#: transcendentals in the PCM path, so the WAV DATA-chunk bytes (the only
#: thing ``pcm_payload_sha256`` hashes) are identical on every machine and
#: every run -- this pin holds on any checkout, no campaign asset required.
PINNED_INTEGER_TONE_440_ID = "PHIBED-BC0668985DBD"

_master_needed = pytest.mark.skipif(
 not DEFAULT_WAV.exists(),
 reason="the master WAV is absent (spoken): the default-mint pins need it")


def _write_integer_tone_wav(path: Path, freq_hz: int) -> Path:
 """A tiny lossless 1 s / 8 kHz / 16-bit mono tone (an R6-legal master).

 Built by INTEGER phase accumulation (fixed-point turns, a signed
 half-turn fold, one multiply/divide pair) -- no ``math.sin`` anywhere in
 the PCM path, so the emitted frames are bit-identical across platforms,
 interpreters and runs.
 """
 rate = 8000
 amp = 12000
 inc = (freq_hz << 32) // rate  # the phase increment: u32-turns / sample
 frames = bytearray()
 phase = 0
 for _ in range(rate):
  m = (phase >> 17) - 32768  # the signed half-turn position
  v = (2 * abs(m) * amp // 32768) - amp  # the triangle amplitude
  frames += struct.pack("<h", v)
  phase = (phase + inc) & 0xFFFFFFFF
 with wave.open(str(path), "wb") as w:
  w.setnchannels(1)
  w.setsampwidth(2)
  w.setframerate(rate)
  w.writeframes(bytes(frames))
 return path


@_master_needed
def test_session_id_is_deterministic_from_the_wav():
 """Two Sessions over the SAME wav mint the SAME id (the declared grammar).

 In-process collisions are the point: the id names the wav-bound session
 grammar, not the instance (LC-17 ruling).  Were this mint ever allowed to
 swallow wall-clock or instance noise, a rebuilt session would re-mint a
 foreign id and orphan its own F5 anchor.
 """
 a = Session().session_id
 b = Session().session_id
 assert a == b
 assert a.startswith("PHIBED-")


def test_session_id_changes_with_the_wav(tmp_path):
 """Identity is WAV-bound, not instance-bound, and AB-SOLUTE for the
 synthetic master: a different wav, a new name -- and the 440 Hz integer
 tone mints exactly its PINNED id on any machine, any run.

 Hermetic on purpose (no campaign assets): both tones are minted fresh in
 the tmp dir; the pinned constant is the mint itself computed once and
 frozen (stable across two independent runs -- integer math leaves
 nothing to chance).
 """
 wav_a = _write_integer_tone_wav(tmp_path / "tone_a_440hz.wav", 440)
 wav_b = _write_integer_tone_wav(tmp_path / "tone_b_660hz.wav", 660)
 assert wav_a.read_bytes() != wav_b.read_bytes()

 id_a_first = Session(wav_path=wav_a).session_id
 id_a_again = Session(wav_path=wav_a).session_id
 id_b = Session(wav_path=wav_b).session_id

 assert id_a_first == id_a_again  # the same tone re-mints itself
 assert id_a_first == PINNED_INTEGER_TONE_440_ID  # the absolute pin
 assert PINNED_INTEGER_TONE_440_ID == id_a_again  # ...held on the re-mint
 assert id_b != id_a_first  # a different tone mints a different id


def test_the_salt_literal_is_history_bearing():
 # LC-17 ruling: this frozen literal reproduces the pre-ruling mint's payload
 # (str() of the uncalled time.time_ns builtin). Changing it drifts every
 # recorded campaign session id. Hermetic by construction — runs everywhere.
 assert SESSION_ID_SALT == "<built-in function time_ns>"


@_master_needed
def test_session_id_byte_matches_the_campaign_record():
 """The mint stays byte-identical to the campaign's recorded session id.

 ``reports/2026-11-21-PHI-BED-FINAL-ARTIFACT.md`` (and every D9 anchored to
 it) names ``PHIBED-DF312D2C2265`` for master-WAV sessions.  The id is part
 of the bed's reproducibility guarantee: if this ever drifts, the physics
 records no longer re-mint their own history -- treat it as a break, not a
 rename.
 """
 assert Session().session_id == RECORDED_MASTER_SESSION_ID
