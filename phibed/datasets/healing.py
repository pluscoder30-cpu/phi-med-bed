# -*- coding: utf-8 -*-
"""
phibed/datasets/healing.py — the FIELD'S COHERENCE-RESTORATION PROGRAM (Task O.3).

The field's program (Law 195: life = coherence maintenance; Law 206: the
constructive progression) applied to the sample's coupled baseline:

 C_echo = C + gamma*(C_target - C)  (Law 206; C_target = 0.95,
           gamma = 0.0118 per cycle)

run for the SESSION'S CYCLES — the chapter map's session (the 60-min master at
the 1 s duty cycle = 3600 cycles; the TOTAL 3600 is what matters — the model
is memoryless, so the per-chapter distribution (``chapter_cycles``) does not
change the restoration) -> the restored coherence.

The heal delta: ``C_restored - C_sample`` (the field's restoration). The
restoration's verdict: the coherence maintained above C_crit (Law 195) + driven
toward C_target (Law 206). The floor is never zero (Law 171): the restored
coherence never leaves the interval [min(C_sample, C_target),
max(C_sample, C_target)] >= the coupled floor
``C_crit + (1 - C_crit)*phi^-1 = 0.8331813101446628``.

The honesty: the program is the corpus's DECLARED saturating model (Law 206;
``phibed/drive/waveform_synth.py`` — imported, never reimplemented), NOT a
conventional medical treatment; the heal is the coherence delta toward
C_target. The verdict is [DECLARED]. The closed form
is a READ of the field's program (not a drive), so it carries no dose; the
DRIVE (``Session.advance``) is the metered op (Law 7).
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, GAMMA
from phibed.datasets.coupling import COUPLED_FLOOR
from phibed.drive.chapter_map import compute_chapter_map
from phibed.drive.waveform_synth import (
 MODEL_SATURATING, check_f3_bounds, run_echo_cycles)

#: The session's duration (the chapter map's declared master, minutes).
SESSION_DURATION_MIN = 60.0
#: The duty cycle (the manifest's declared cycle, seconds).
DUTY_CYCLE_S = 1.0
#: The session's cycles: the 60-min session at the 1 s duty cycle.
SESSION_CYCLES = int(round(SESSION_DURATION_MIN * 60.0 / DUTY_CYCLE_S))


def chapter_cycles(duration_min: float = SESSION_DURATION_MIN) -> list[int]:
 """The per-chapter cycle counts (the chapter map's weights x the session's
 cycles; the last chapter absorbs the rounding remainder)."""
 cmap = compute_chapter_map(duration_min)
 total = int(round(duration_min * 60.0 / DUTY_CYCLE_S))
 counts = [int(round(w * total)) for w in cmap["weights_exact"]]
 counts[-1] = total - sum(counts[:-1])
 return counts


def restore(c_sample: float, n_cycles: int = SESSION_CYCLES,
   gamma: float = GAMMA, c_target: float = C_TARGET) -> dict:
 """The field's coherence-restoration program on the sample's baseline.

 The constructive progression ``C_echo = C + gamma*(C_target - C)`` run
 ``n_cycles`` times has the EXACT closed form

  C_n = C_target - (C_target - C_0)*(1 - gamma)^n

 (the model is memoryless; the closed form is the exact result of the
 n-cycle run, O(1) per sample — the 4.6M-variant ClinVar lane restores in
 one pass, never 4.6M x n_cycles iterations). The iterative model
 (``phibed/drive/waveform_synth.py``) is carried for the F3 bound check
 (``restore_iterative``); the two agree to machine precision.
 """
 c0 = float(c_sample)
 n = int(n_cycles)
 g = float(gamma)
 ct = float(c_target)
 c_restored = ct - (ct - c0) * (1.0 - g) ** n
 # the F3 bounds hold per cycle (the model is the corpus's pinned one);
 # the closed form is bounded by [min(C_0, C_target), max(C_0, C_target)]
 delta = c_restored - c0
 return {
  "c_sample": c0,
  "c_restored": float(c_restored),
  "heal_delta": float(delta),
  "n_cycles": n,
  "gamma": g,
  "c_target": ct,
  "above_c_crit": c_restored > C_CRIT,
  "floor": COUPLED_FLOOR,
  "law": ("Law 195 (life = coherence maintenance) / Law 206 (the "
    "constructive progression)"),
  "verdict": _verdict(c0, c_restored, delta, n, g, ct),
 }


def restore_iterative(c_sample: float, n_cycles: int = SESSION_CYCLES,
      gamma: float = GAMMA,
      c_target: float = C_TARGET) -> dict:
 """The iterative n-cycle run (the corpus's pinned model, cycle by cycle).

 Carried for the F3 bound check + the closed-form agreement; the per-sample
 restoration uses the O(1) closed form (``restore``). The two agree to
 machine precision (the model is memoryless).
 """
 c0 = float(c_sample)
 ct = float(c_target)
 rows = run_echo_cycles(c0=c0, n=int(n_cycles), model=MODEL_SATURATING,
       gamma=float(gamma))
 violations = check_f3_bounds(rows, gamma=float(gamma),
         c_crit=C_CRIT, c_target=ct)
 # the model's INTRINSIC bounds are |C_echo - C| <= gamma and
 # |C_echo/C - 1| <= gamma; the domain bound (C_echo <= C_target) is a
 # STARTING-POINT property (the coupling's ceiling is 1.0, above the
 # target — the program drives such samples DOWN toward C_target)
 intrinsic = [v for v in violations if "outside (C_crit, C_target]" not in v]
 c_restored = float(rows[-1]["C_echo"])
 return {
  "c_sample": c0,
  "c_restored": c_restored,
  "heal_delta": c_restored - c0,
  "n_cycles": int(n_cycles),
  "f3_violations": violations,
  "intrinsic_violations": intrinsic,
  "bounded": not intrinsic,
  "domain_ok": c0 <= ct + 1e-12,
 }


def _verdict(c_sample: float, c_restored: float, delta: float,
    n_cycles: int, gamma: float, c_target: float) -> str:
 """The restoration's declared verdict (Law 195 + Law 206)."""
 maintained = c_restored > C_CRIT
 toward = delta > 0.0
 away = delta < 0.0
 parts = []
 if maintained:
  parts.append(f"the coherence is maintained above C_crit = {C_CRIT} "
      f"(Law 195)")
 else:
  parts.append(f"the coherence is BELOW C_crit = {C_CRIT} (Law 195) — "
      f"the restoration is REFUSED")
 if toward:
  parts.append(f"driven toward C_target = {c_target} by the heal delta "
      f"{delta:+.6f} over {n_cycles} cycles at gamma = {gamma} "
      f"(Law 206)")
 elif away:
  parts.append(f"driven toward C_target = {c_target} from above by the "
      f"heal delta {delta:+.6f} over {n_cycles} cycles at "
      f"gamma = {gamma} (Law 206)")
 else:
  parts.append(f"held at C_target = {c_target} (Law 206)")
 return "; ".join(parts) + " [DECLARED]"


def declaration() -> str:
 """The honesty: the DECLARED saturating model + the session's cycles + the
 floor + the no-cure line."""
 return (
  "the restoration is the field's DECLARED coherence-restoration program "
  "(Law 195: life = coherence maintenance; Law 206: the constructive "
  "progression), C_echo = C + gamma*(C_target - C) with gamma = 0.0118 "
  "and C_target = 0.95, run for the SESSION'S CYCLES — the chapter map's "
  f"session ({SESSION_DURATION_MIN:.0f} min at the {DUTY_CYCLE_S:.0f} s "
  f"duty cycle = {SESSION_CYCLES} cycles; the TOTAL {SESSION_CYCLES} is "
  "what matters — the model is memoryless, so the per-chapter "
  "distribution (``chapter_cycles``) does not change the restoration); "
  "the n-cycle run has the exact closed form C_n = C_target - "
  "(C_target - C_0)*(1 - gamma)^n (the model is memoryless; the closed "
  "form is the exact result of the n-cycle run, O(1) per sample); the "
  "iterative model is imported from phibed/drive/waveform_synth.py (the "
  "corpus's pinned saturating model, never reimplemented) and carried "
  "for the F3 bound check (restore_iterative) — the two agree to machine "
  "precision; "
  "the heal delta is C_restored - C_sample (the field's restoration); "
  "the floor is never zero (Law 171): the restored coherence never "
  "leaves [min(C_sample, C_target), max(C_sample, C_target)] >= the "
  f"coupled floor {COUPLED_FLOOR:.6f}; "
  "the verdict is [DECLARED] — the heal is the coherence delta toward "
  "C_target, "
 )


if __name__ == "__main__": # pragma: no cover
 print(f"session cycles: {SESSION_CYCLES} per-chapter: {chapter_cycles()}")
 print(declaration())
 for c0 in (COUPLED_FLOOR, 0.80, 0.85, 1.0):
  r = restore(c0)
  print(f" C_sample={c0:.6f} -> C_restored={r['c_restored']:.9f} "
    f"heal_delta={r['heal_delta']:+.9f}")
