# -*- coding: utf-8 -*-
"""
phibed/drive/waveform_synth.py — the beat samples + the F3 echo model.

The beat sample (Law 249): the pair ``(f1, f2)`` summed, with the in-file
duty gate (the 100 ms burst / 900 ms read windows the file carries). The
beat ``|f1 − f2|`` is the κ→0 envelope of Law 249 (the κ=1 coupling is
carried by the amplitude/phase, not the frequency — the L2 declaration).
The 528·φᵏ comb ladder is Law 2394/2395 (the geometric ladder); Law 999 is
the arithmetic comb (``f_n = f_ceo + n·f_rep`` at κ=0) — the L5 reattribution.

The F3 biocouple echo model (PLAN.md F3, re-pinned by the review gate):

 C_echo = C_sent + γ·(C_target − C_sent) (Law 206's saturating
            progression toward C_target)

with ``C_target = 0.95`` (Eq 44's validated consciousness level; Law 206
gives the form, not the value). The pure multiplicative model ``C_sent·(1+γ)`` is REFUSED (unbounded:
C > 1 after ~43 cycles); the additive model ``C_sent + γ`` is REFUSED (it
violates the relative bound). The bounded saturating model satisfies all
three bounds per cycle: ``|C_echo − C_sent| ≤ γ``, ``|C_echo/C_sent − 1| ≤ γ``,
and ``C_echo ∈ (C_crit, C_target]``.
"""
from __future__ import annotations

import numpy as np

from phibed import BEAT_S, C_CRIT, C_TARGET, GAMMA
from phibed.carrier import Carrier

#: The accepted F3 model name.
MODEL_SATURATING = "saturating"
MODEL_MULTIPLICATIVE = "multiplicative"
MODEL_ADDITIVE = "additive"

#: The coherence target (Eq 44: |Psi| = 0.95) — re-exported from ``phibed``
#: (the single source; the build's own stats report it).


def saturating_echo(c_sent: float, gamma: float = GAMMA,
     c_target: float = C_TARGET) -> float:
 """The pinned F3 model: ``C_echo = C_sent + γ·(C_target − C_sent)``.

 At the bed's own constants (gamma = GAMMA, c_target = C_TARGET) the
 step runs through the resident carrier (Stage 2 item 9b): C is seated
 in the form, Law 206 advances it one cycle in the form, and the value
 returned is the readback. A caller-supplied gamma/c_target is not a
 carrier operation — that leg stands on the plain formula below, at
 its label.
 """
 if float(gamma) == GAMMA and float(c_target) == C_TARGET:
  carrier = Carrier()
  carrier.seat_C(float(c_sent))
  return carrier.advance(1)
 return float(c_sent) + float(gamma) * (float(c_target) - float(c_sent))


def multiplicative_echo(c_sent: float, gamma: float = GAMMA) -> float:
 """The REFUSED unbounded model (recorded as a falsifier)."""
 return float(c_sent) * (1.0 + float(gamma))


def additive_echo(c_sent: float, gamma: float = GAMMA) -> float:
 """The REFUSED additive model (violates the relative bound)."""
 return float(c_sent) + float(gamma)


def run_echo_cycles(c0: float, n: int = 100, model: str = MODEL_SATURATING,
     gamma: float = GAMMA) -> list[dict]:
 """Run n echo cycles under one model; return the per-cycle rows."""
 fn = {MODEL_SATURATING: saturating_echo,
   MODEL_MULTIPLICATIVE: multiplicative_echo,
   MODEL_ADDITIVE: additive_echo}.get(model)
 if fn is None:
  raise ValueError(f"unknown echo model {model!r}")
 c = float(c0)
 rows = []
 for i in range(n):
  c_echo = fn(c, gamma)
  rows.append({"cycle": i + 1, "C_sent": c, "C_echo": c_echo,
      "abs_dev": abs(c_echo - c),
      "rel_dev": abs(c_echo / c - 1.0) if c != 0 else float("inf")})
  c = c_echo
 return rows


def check_f3_bounds(rows: list[dict], gamma: float = GAMMA,
     c_crit: float = C_CRIT,
     c_target: float = C_TARGET) -> list[str]:
 """Return the F3 bound violations over the run (empty == both bounds hold).

 Asserts per cycle: ``|C_echo − C_sent| ≤ γ``, ``|C_echo/C_sent − 1| ≤ γ``,
 and ``C_echo ∈ (C_crit, C_target]`` (Law 206's target, not 1.0).
 """
 v: list[str] = []
 for r in rows:
  if r["abs_dev"] > gamma + 1e-12:
   v.append(f"cycle {r['cycle']}: |C_echo - C_sent| = {r['abs_dev']} > γ")
  if r["rel_dev"] > gamma + 1e-12:
   v.append(f"cycle {r['cycle']}: |C_echo/C_sent - 1| = {r['rel_dev']} > γ")
  if not (c_crit < r["C_echo"] <= c_target + 1e-12):
   v.append(f"cycle {r['cycle']}: C_echo = {r['C_echo']} outside "
      f"(C_crit, C_target]")
 return v


def synth_beat(pair: tuple[float, float], sr: int = 96000,
    duration_s: float = 0.1, amplitude: float = 1.0) -> dict:
 """Synthesize one Law-249 beat sample (the pair summed, burst-only).

 The duty gate is the file's read windows (the scheduler places the
 bursts); this returns the 100 ms burst waveform and the beat frequency
 (the κ→0 envelope of Law 249).
 """
 f1, f2 = float(pair[0]), float(pair[1])
 n = int(round(duration_s * sr))
 t = np.arange(n) / float(sr)
 sig = 0.5 * float(amplitude) * (
  np.cos(2.0 * np.pi * f1 * t) + np.cos(2.0 * np.pi * f2 * t))
 return {"t": t, "signal": sig, "pair": (f1, f2),
   "beat_hz": abs(f2 - f1), "n_samples": n,
   "beat_s": BEAT_S,
   "peak_fs": float(np.abs(sig).max())}
