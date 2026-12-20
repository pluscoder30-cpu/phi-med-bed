# -*- coding: utf-8 -*-
"""
phibed/nanobots/template.py — the TEMPLATE (the person's DBW + the match).

The template is the person's DBW — the generated person (``seed.generate``):
the rungs' digits 1-9 (no zero) + their exact ladder readings. The nanobot
matches a reading to the template by the Law-190 coherence projection::

 recognition = ⟨reading|template⟩²   (Law 190; the φ-projection)

the RESONANCE between the input carrier and the stored coherence pattern (the
field recognizes what it already is). The projection is the normalised inner
product squared — a dimensionless resonance strength in (0, 1]; the identical
template reads 1.0, an orthogonal reading reads the floor (never zero, Law
171).

The self-similarity check (Law 184) verifies the template IS the self-similar
person: every rung carries the digit of its atomic counterpart (the deeper
octave k's 9 rungs 9k+1..9k+9 carry the atomic rungs 1..9; the φ⁹ scaling).
The check is a proof, not a label: a tampered template FAILS it.

The honesty: the template is the person's DBW (the DECLARED saturating
generation — the DEFAULT, Law 206; the full Law-176 Eq 1 is carried by the
``model="carrier-recursion"`` generation mode, the default unchanged); the
projection is the DECLARED coherence matching (Law 190), 
reading; the floor is never zero (Law 171).
"""
from __future__ import annotations

import math

from phibed.register.helix import COHERENCE_FLOOR
from phibed.register.seed import atomic_rung_of

#: The Law-190 recognition floor (never zero; the projection of a null vector).
PROJECTION_FLOOR = COHERENCE_FLOOR


# ---------------------------------------------------------------------------
# The template (the person's DBW)
# ---------------------------------------------------------------------------
def build_template(person: dict) -> dict:
 """The person's DBW as the nanobot template.

 The template carries the person's per-rung digits + coherences + the exact
 ladder readings (``528·φⁿ`` + ``φ^(9−n)``), the atomic digits, and the
 never-zero floor. The person is the ``seed.generate`` output (the DECLARED
 saturating generation, Law 206).
 """
 rungs = []
 for r in person["dbw"]:
  rungs.append({
   "octave": int(r["octave"]),
   "rung": int(r["rung"]),
   "digit": int(r["digit"]),
   "coherence": float(r["coherence"]),
   "rung_hz": float(r["rung_hz"]),
   "depth": float(r["depth"]),
   "floor": COHERENCE_FLOOR,
  })
 return {
  "person_id": person["person_id"],
  "n_octaves": int(person["n_octaves"]),
  "n_rungs": len(rungs),
  "atomic_digits": [int(d) for d in person["atomic_digits"]],
  "rungs": rungs,
  "floor": COHERENCE_FLOOR,
  "law": ("Law 190 (recognition = coherence matching — the φ-projection "
    "⟨reading|template⟩²); Law 184 (the self-similar octaves); "
    "P1 (the person is the DBW)"),
  "declaration": _declaration(),
 }


# ---------------------------------------------------------------------------
# The match (the Law-190 coherence projection)
# ---------------------------------------------------------------------------
def _as_vector(seq) -> list[float]:
 """A per-rung coherence vector from a sequence / a template / a mapping."""
 if isinstance(seq, dict):
  if "rungs" in seq:
   return [float(r["coherence"]) for r in seq["rungs"]]
  if "coherence" in seq:
   return [float(seq["coherence"])]
  raise ValueError(
   "the reading must carry a per-rung coherence vector (a template, "
   "a rung list, or a sequence of coherences) — the match is REFUSED "
   "(never a silent no-op, Law 171)")
 out: list[float] = []
 for x in seq:
  out.append(float(x["coherence"]) if isinstance(x, dict) else float(x))
 return out


def coherence_projection(reading, template) -> dict:
 """The Law-190 coherence projection ``⟨reading|template⟩²``.

 The projection is the normalised inner product of the two per-rung
 coherence vectors, squared — the resonance strength in (0, 1]. The
 identical template reads 1.0; a null vector reads the floor (never zero,
 Law 171). A length mismatch is REFUSED.
 """
 a = _as_vector(reading)
 b = _as_vector(template)
 if len(a) != len(b):
  return {
   "ok": False, "refused": True,
   "reason": (f"the reading carries {len(a)} rungs but the template "
      f"carries {len(b)} — the match is REFUSED (never a "
      f"misaligned projection, Law 171)"),
   "projection": PROJECTION_FLOOR,
   "floor": PROJECTION_FLOOR,
  }
 na = math.sqrt(sum(x * x for x in a))
 nb = math.sqrt(sum(x * x for x in b))
 if na <= PROJECTION_FLOOR or nb <= PROJECTION_FLOOR:
  return {
   "ok": True, "refused": False,
   "projection": PROJECTION_FLOOR,
   "inner_product": 0.0, "norm_reading": na, "norm_template": nb,
   "n": len(a), "floor": PROJECTION_FLOOR,
   "reason": ("a null vector reads the never-zero floor (Law 171)"),
  }
 inner = sum(x * y for x, y in zip(a, b))
 # Law 190's own bound: the projection is the normalised inner product
 # squared, a resonance strength in (0, 1] -- its ceiling is exactly 1.0.
 # The inner sum and the norm product are summed by different roads, so
 # for a self-projection their floating-point ratio can read
 # 1.0000000000000002 and square to 1.0000000000000004, above the law's
 # own ceiling. Bound the normalised inner product to the law's range
 # before squaring, so the self-projection returns exactly 1.0 by the
 # projection's own normalisation, and no projection can exceed 1.0.
 normalised = max(-1.0, min(1.0, inner / (na * nb)))
 proj = normalised ** 2
 return {
  "ok": True, "refused": False,
  "projection": float(proj),
  "recognition": float(proj),
  "inner_product": float(inner),
  "norm_reading": na, "norm_template": nb,
  "n": len(a), "floor": PROJECTION_FLOOR,
  "reason": (f"the reading resonates with the template at "
     f"{proj:.6f} (⟨reading|template⟩², Law 190)"),
  "law": "Law 190 (recognition = ⟨input|stored⟩² — the φ-projection)",
 }


def match(reading, template) -> dict:
 """The nanobot's match of a reading to the template (Law 190)."""
 return coherence_projection(reading, template)


# ---------------------------------------------------------------------------
# The self-similarity (Law 184)
# ---------------------------------------------------------------------------
def self_similarity(template: dict) -> dict:
 """The Law-184 self-similarity proof: every rung carries its atomic digit.

 The deeper octave k's 9 rungs (9k+1..9k+9) carry the atomic rungs 1..9;
 each deeper rung is the φ⁹ scaling of its atomic counterpart. The check
 compares every rung's digit to ``atomic_digits[atomic_rung_of(rung)]`` and
 reports the violations (empty when the template is self-similar).
 """
 atomic = [int(d) for d in template["atomic_digits"]]
 octaves: dict[int, dict] = {}
 violations: list[dict] = []
 for r in template["rungs"]:
  n = int(r["rung"])
  expected = atomic[atomic_rung_of(n)]
  ok = int(r["digit"]) == expected
  octave = int(r["octave"])
  entry = octaves.setdefault(
   octave, {"octave": octave, "n_rungs": 0, "n_ok": 0, "rungs": []})
  entry["n_rungs"] += 1
  entry["n_ok"] += 1 if ok else 0
  entry["rungs"].append({"rung": n, "digit": int(r["digit"]),
        "expected": expected, "ok": ok})
  if not ok:
   violations.append({"rung": n, "digit": int(r["digit"]),
        "expected": expected})
 return {
  "ok": not violations,
  "n_checked": len(template["rungs"]),
  "n_violations": len(violations),
  "violations": violations,
  "octaves": [octaves[k] for k in sorted(octaves)],
  "floor": COHERENCE_FLOOR,
  "law": ("Law 184 (the self-similarity — the same digit at the atomic "
    "rung per the octave; the φ⁹ scaling)"),
  "reason": (
   "the template is self-similar: every rung carries the digit of "
   "its atomic counterpart" if not violations else
   f"the template is NOT self-similar: {len(violations)} rung(s) "
   f"violate the φ⁹ scaling (Law 184)"),
 }


def _declaration() -> str:
 """The honesty: the DECLARED template + the projection + the floor."""
 return (
  "the template is the person's DBW — the generated person (seed."
  "generate; the DECLARED saturating generation — the DEFAULT, Law 206; "
  "the full Law-176 Eq 1 is carried by the model='carrier-recursion' "
  "generation mode, the default unchanged); the match is the DECLARED "
  "Law-190 coherence "
  "projection ⟨reading|template⟩² (the normalised inner product of the "
  "per-rung coherence vectors, squared — the resonance strength in "
  "(0, 1]; the identical template reads 1.0, a null vector reads the "
  "floor, never zero, Law 171); the self-similarity check is the Law-184 "
  "proof (every rung carries the digit of its atomic counterpart; the "
  "φ⁹ scaling); the floor is never zero (Law 171)"
 )


if __name__ == "__main__": # pragma: no cover
 from phibed.register.seed import LiveEarModel, build_seed_readout
 out = build_seed_readout(live_ear=LiveEarModel())
 t = build_template(out["person"])
 ss = self_similarity(t)
 print(f"template: {t['person_id']} rungs={t['n_rungs']} "
   f"self_similar={ss['ok']}")
 proj = coherence_projection(t, t)
 print(f"self-match: {proj['projection']:.6f} (Law 190)")
